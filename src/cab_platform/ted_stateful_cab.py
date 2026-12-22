"""Adaptateur du portail CAB pour les migrations TED PostgreSQL réversibles."""

from hashlib import sha256
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile

from . import ted_package, ted_stateful, ted_stateful_plan
from .paths import CONFIG, STATE, atomic_json, private_dir, read_json, runtime_config
from .ted_live_evidence import DIGEST
from .ted_stateful_plan import approved_plan, name, require
from .ted_web import WebDeploymentError, trusted

ROOT = ted_package.ROOT
APPROVALS = CONFIG.parent / 'ted-stateful.d' / 'plans'
OPERATIONS = STATE / 'ted-stateful' / 'cab-postgresql'


class CabAdapter:
    @staticmethod
    def fingerprint():
        digest = sha256()
        for module in (ted_stateful, ted_stateful_plan):
            digest.update(Path(module.__file__).read_bytes())
        digest.update(Path(__file__).read_bytes())
        return digest.hexdigest()

    @staticmethod
    def witness():
        port = runtime_config().get('web_listen_port', 8790)
        client = HTTPConnection('127.0.0.1', port, timeout=3)
        try:
            client.request('GET', '/ted-actif/empreinte-migration/')
            response = client.getresponse()
            require(response.status == 200, 'ted-stateful-runtime-divergent')
            value = json.loads(response.read(16384))
            require(isinstance(value, dict) and value.get('consumer') == 'cab'
                    and value.get('deployment_root') == str(ROOT / 'web')
                    and all(name(value.get(key), DIGEST) for key in ('runtime', 'schema')),
                    'ted-stateful-runtime-divergent')
            return {key: value[key] for key in ('runtime', 'schema')}
        except (OSError, ValueError) as error:
            raise WebDeploymentError('ted-stateful-runtime-divergent') from error
        finally:
            client.close()

    @staticmethod
    def runtime_files():
        return {'python/' + path: digest
                for path, digest in ted_package.python_files(ROOT, trusted=True).items()}

    @staticmethod
    def database(mode, files, plan=None, expected=None, baseline_runtime=None, *, initial_schema=None):
        config = runtime_config()
        roles = {key: config.get(source) for key, source in (
            ('application_role', 'database_user'), ('migration_role', 'migrator_user'),
            ('electric_role', 'electric_user'))}
        port = config.get('database_port')
        database = config.get('database')
        require(config.get('database_host') in ('127.0.0.1', 'localhost', '::1')
                and type(port) is int and 1 <= port <= 65535 and name(database)
                and all(map(name, roles.values())), 'ted-stateful-database-unavailable')
        request = {'mode': mode, 'runtime': files, 'expected': expected,
                   'port': port, 'database': database, 'baseline_runtime': baseline_runtime,
                   'initial_schema': initial_schema, **roles}
        if plan is not None:
            request.update(migration=plan['migration'], operations=plan['operations'])
            if plan.get('applied_migrations'):
                request['applied_migrations'] = [
                    path.removeprefix(ted_stateful_plan.MIGRATION_PATH).removesuffix('.py')
                    for path in plan['applied_migrations']
                ]
        result = subprocess.run(
            ['/usr/sbin/runuser', '-u', 'postgres', '--', '/usr/bin/python3.13', '-B', '-m',
             'cab_platform.ted_stateful_plan'],
            input=json.dumps(request).encode(), stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, timeout=35, check=False,
            env={'PATH': '/usr/bin:/bin', 'LANG': 'C.UTF-8',
                 'PYTHONPATH': str(ROOT / 'python') + ':' + str(ROOT / 'python-vendor')},
        )
        require(result.returncode == 0 and len(result.stdout) <= 4096,
                'ted-stateful-database-unavailable')
        value = json.loads(result.stdout)
        if isinstance(value, dict) and 'error' in value:
            code = value['error']
            require(isinstance(code, str) and code in ted_stateful.PUBLIC_REFUSALS,
                    'ted-stateful-database-unavailable')
            raise WebDeploymentError(code)
        require(isinstance(value, dict) and set(value) == {'runtime', 'schema'}
                and all(name(item, DIGEST) for item in value.values()),
                'ted-stateful-database-unavailable')
        return value

    def preflight(self):
        files = self.runtime_files()
        baseline = self.database('observe', files)
        require(baseline == self.witness(), 'ted-stateful-runtime-divergent')
        return baseline, files

    @staticmethod
    def runtime_changes(offered, files):
        changes = {}
        for source, entry in sorted(offered.items()):
            if not source.startswith(ted_stateful_plan.PREFIX):
                continue
            relative = 'python/' + source.removeprefix('src/')
            target = ROOT / relative
            for parent in target.parents:
                if parent == ROOT.parent:
                    break
                ted_package.validate_path(parent, trusted=True, directory=True)
            before = None
            mode = 0o644
            if relative in files:
                ted_package.validate_path(target, trusted=True)
                before = target.read_text(encoding='utf-8')
                require(sha256(before.encode()).hexdigest() == files[relative],
                        'ted-stateful-runtime-divergent')
                mode = stat.S_IMODE(target.stat().st_mode)
            try:
                compile(entry['content'], relative, 'exec')
            except SyntaxError as error:
                raise WebDeploymentError('ted-stateful-plan-invalid') from error
            changes[relative] = {'before': before, 'after': entry['content'], 'mode': mode}
            files[relative] = entry['sha256']
        return changes

    def prepare(self, packet, journal):
        plan = approved_plan(APPROVALS, packet)
        baseline, files = self.preflight()
        require(baseline == packet['baseline'], 'ted-stateful-baseline-divergent')
        baseline_runtime = files.copy()
        changes = self.runtime_changes(packet['files'], files)
        if plan['migration'] is None:
            candidate = self.database('observe', files, plan)
            require(candidate['schema'] == baseline['schema'], 'ted-stateful-schema-divergent')
            require(candidate['runtime'] != baseline['runtime'], 'ted-stateful-plan-invalid')
        else:
            candidate = self.database('preview', files, plan, baseline, baseline_runtime)
            require(candidate['schema'] != baseline['schema'], 'ted-stateful-plan-invalid')
        atomic_json(journal, {'state': 'PREPARED', 'baseline': baseline, 'candidate': candidate,
                              'changes': changes, 'plan': plan})
        return candidate

    @staticmethod
    def write_runtime(relative, entry, restore):
        target = ROOT / relative
        ted_package.validate_path(target.parent, trusted=True, directory=True)
        before, after = entry['before'], entry['after']
        previous, desired = (after, before) if restore else (before, after)
        if os.path.lexists(target):
            ted_package.validate_path(target, trusted=True)
            observed = target.read_text(encoding='utf-8')
        else:
            observed = None
        require(observed == previous, 'ted-stateful-runtime-divergent')
        if desired is None:
            target.unlink()
            return
        with tempfile.NamedTemporaryFile(dir=target.parent, prefix='.cab-ted-', delete=False) as handle:
            scratch = Path(handle.name)
            try:
                handle.write(desired.encode('utf-8'))
                os.fchmod(handle.fileno(), entry['mode'])
                handle.flush()
                os.fsync(handle.fileno())
                os.replace(scratch, target)
            finally:
                scratch.unlink(missing_ok=True)

    @staticmethod
    def reload():
        subprocess.run(['/usr/bin/systemctl', '--no-block', 'restart', 'cab.service'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5, check=True)

    def transition(self, journal, data, restore):
        initial, desired = ('candidate', 'baseline') if restore else ('baseline', 'candidate')
        require(data['state'] == ('APPLIED' if restore else 'PREPARED')
                and self.preflight()[0] == data[initial], 'ted-stateful-runtime-divergent')
        data.update(state='RESTORING' if restore else 'APPLYING')
        atomic_json(journal, data)
        written = []
        migration = data['plan']['migration'] is not None
        try:
            for relative, entry in data['changes'].items():
                self.write_runtime(relative, entry, restore)
                written.append((relative, entry))
            files = self.runtime_files()
            if migration:
                self.database('restore' if restore else 'apply', files, data['plan'],
                              data[desired], initial_schema=data[initial]['schema'])
            else:
                observed = self.database('observe', files, data['plan'])
                require(observed['schema'] == data[desired]['schema'], 'ted-stateful-schema-divergent')
                require(observed['runtime'] == data[desired]['runtime'], 'ted-stateful-runtime-divergent')
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            if not migration or self.database('observe', self.runtime_files())['schema'] == data[initial]['schema']:
                for relative, entry in reversed(written):
                    self.write_runtime(relative, entry, not restore)
                if self.preflight()[0] == data[initial]:
                    code = str(error) if isinstance(error, WebDeploymentError) else None
                    if code in ted_stateful.PUBLIC_REFUSALS:
                        atomic_json(journal, {**data, 'failure': code})
            raise
        self.reload()
        return data[desired]

    def observe(self, journal, data):
        if 'failure' in data:
            raise WebDeploymentError(data['failure'])
        observed = self.preflight()[0]
        state = data['state']
        if state in ('APPLYING', 'RESTORING'):
            expected, final = ('baseline', 'RESTORED') if state == 'RESTORING' else ('candidate', 'APPLIED')
            if observed != data[expected]:
                return observed, 'PENDING'
            data.update(state=final)
            atomic_json(journal, data)
        return observed, data['state']

    def __call__(self, action, packet):
        if action == 'preflight':
            value, _ = self.preflight()
            return dict(value, state='BASELINE', migration=ted_stateful.MIGRATION)
        require(name(packet.get('operation'), DIGEST))
        private_dir(OPERATIONS)
        trusted(OPERATIONS)
        journal = OPERATIONS / (packet['operation'] + '.json')
        if action == 'prepare':
            # Une préparation répétée relit le brouillon de la même opération.
            if journal.exists():
                trusted(journal, directory=False)
                data = read_json(journal)
                require(data['state'] == 'PREPARED' and packet['baseline'] == data['baseline']
                        and approved_plan(APPROVALS, packet) == data['plan'],
                        'ted-stateful-plan-divergent')
                value = data['candidate']
            else:
                value = self.prepare(packet, journal)
            state = 'PREPARED'
        else:
            trusted(journal, directory=False)
            data = read_json(journal)
            if action == 'status':
                value, state = self.observe(journal, data)
            else:
                require(action in ('apply', 'restore'))
                value = self.transition(journal, data, action == 'restore')
                state = 'PENDING'
        return dict(value, state=state, migration=ted_stateful.MIGRATION)
