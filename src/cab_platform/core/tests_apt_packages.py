"""Qualify the APT catalogue, limited plans and signed sources in isolation."""

import hashlib
from contextlib import contextmanager
from importlib import import_module
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from django.db import connection
from django.db.migrations.state import ProjectState

from cab_platform import apt_packages as engine
from cab_platform import apt_sources as source


class AptPackageTests(unittest.TestCase):
    def setUp(self):
        migration = import_module('cab_platform.core.migrations.0098_apt_packages').Migration
        self.create, seed = migration.operations
        self.before = ProjectState()
        self.after = self.before.clone()
        self.create.state_forwards('cab_core', self.after)
        with connection.schema_editor() as editor:
            self.create.database_forwards('cab_core', editor, self.before, self.after)
            seed.database_forwards('cab_core', editor, self.after, self.after)
        self.addCleanup(self.reverse_migration)

    def reverse_migration(self):
        with connection.schema_editor() as editor:
            self.create.database_backwards('cab_core', editor, self.after, self.before)
        self.assertNotIn('devops_apt_catalog', connection.introspection.table_names())

    def test_seed_and_first_observation_adopt_codex(self):
        repo = source.source_id(source.OPENAI, 'stable')
        with patch.object(engine, 'installed', return_value={'chatgpt': '1.2'}), \
                patch.object(engine, 'versions', return_value={repo: '1.2'}), \
                patch.object(source, 'scan', return_value={repo: {'id': repo, 'name': 'OpenAI', 'suite': 'stable'}}), \
                patch.object(source, 'index_targets', return_value=[]), \
                patch.object(source, 'public_source', side_effect=lambda row, state: row):
            engine.refresh()
        row, = engine.public_catalog(True)['packages']
        self.assertEqual((row['name'], row['package'], row['local'], row['repository']), ('Codex', 'chatgpt', '1.2', repo))
        self.assertEqual(row['actions'], ['refresh-package', 'uninstall'])
        self.assertNotIn('owned_links', engine.catalog().data['packages']['chatgpt'])

    def test_catalog_update_limits_targets_and_rejects_changed_plan(self):
        data = engine.catalog().data
        repo = data['packages']['chatgpt']['repository']
        with patch.object(engine, 'installed', return_value={'chatgpt': '1.0', 'unmanaged': '1.0'}), \
                patch.object(source, 'scan', return_value={repo: {'uri': source.OPENAI}}), \
                patch.object(engine, 'versions', return_value={repo: '2.0'}), \
                patch.object(engine, 'simulate', return_value=[
                    {'action': 'Inst', 'package': 'dependency', 'version': '2.0'},
                ]) as simulate:
            plan = engine.catalog_update_plan(data)
        simulate.assert_called_once_with('update', ['chatgpt=2.0'])
        self.assertEqual([item['id'] for item in plan['updates']], ['chatgpt'])
        self.assertFalse(engine.newer('1.0', '2.0'))
        receipt = engine.queue('catalog', 'all', 'update', 'batch-update', True, engine.hash_data(plan),
                               {'packages': ['chatgpt']})
        self.assertEqual(engine.receipts(engine.catalog().data, 'package', 'chatgpt'), [receipt])
        record = engine.catalog().data['operations'][0]
        with patch.object(engine, 'catalog_update_plan', return_value={**plan, 'changes': []}), \
                patch.object(engine, 'execute_package') as execute:
            with self.assertRaisesRegex(source.AptError, 'apt-state-changed'):
                engine.perform_catalog_update(record, data)
            execute.assert_not_called()

    def test_refresh_updates_indexes_before_reading_and_keeps_old_data_on_error(self):
        engine.queue('package', 'chatgpt', 'refresh-package', 'manual-refresh', True, None)
        with patch.object(engine, 'update_indexes', side_effect=source.AptError('apt-command-failed')), \
                patch.object(engine, 'refresh') as refresh:
            engine.run_catalog()
        refresh.assert_not_called()
        receipt = engine.catalog().data['operations'][0]
        self.assertEqual((receipt['state'], receipt['error']), ('failed', 'apt-command-failed'))

        calls = []
        engine.queue('package', 'chatgpt', 'refresh-package', 'manual-retry', True, None)
        with patch.object(engine, 'update_indexes', side_effect=lambda: calls.append('indexes')), \
                patch.object(engine, 'refresh', side_effect=lambda: not calls.append('observation')):
            engine.run_catalog()
        self.assertEqual(calls, ['indexes', 'observation'])
        self.assertEqual(engine.catalog().data['operations'][0]['state'], 'completed')

    def test_new_package_requires_real_index_and_explicit_choice(self):
        repositories = {'first': {'name': 'A'}, 'second': {'name': 'B'}}
        with patch.object(source, 'scan', return_value=repositories), patch.object(
                engine, 'versions', side_effect=lambda name, repos: {'first': '2', 'second': '1'}
                if name == 'example' else {'second': '1'} if name == 'linked' else {}):
            with self.assertRaisesRegex(source.AptError, 'apt-package-not-in-active-index'):
                engine.register('Example', 'example', 'missing', {})
            with self.assertRaisesRegex(source.AptError, 'apt-package-repository-required'):
                engine.register('Example', 'example', 'linked', {})
            engine.register('Example', 'example', 'linked', {'example': 'first'})
        self.assertEqual(engine.catalog().data['packages']['example']['links'], {'linked': 'second'})

    def test_edit_metadata_validates_provenance_preserves_receipts_and_refuses_stale_draft(self):
        row = engine.catalog()
        package = row.data['packages']['chatgpt']
        package.update(links={'old-link': 'first'}, owned_links=['old-link'])
        receipts = [{'id': 'earlier', 'state': 'completed'}]
        row.data['operations'] = receipts
        row.data['observation'] = {'installed': {'chatgpt': '1'}, 'candidates': {'chatgpt': '2'}}
        row.save(update_fields=['data'])
        repositories = {'first': {'name': 'A'}, 'second': {'name': 'B'}}
        with patch.object(source, 'scan', return_value=repositories), patch.object(
                engine, 'versions', return_value={'first': '2', 'second': '1'}):
            with self.assertRaisesRegex(source.AptError, 'apt-package-repository-changed'):
                engine.update_metadata('chatgpt', 'Codex bureau', 'new-link', {'chatgpt': 'missing'}, 0)
            engine.update_metadata('chatgpt', 'Codex bureau', 'new-link',
                                   {'chatgpt': 'second', 'new-link': 'first'}, 0)
        data = engine.catalog().data
        self.assertEqual(data['packages']['chatgpt'], {
            'name': 'Codex bureau', 'repository': 'second', 'links': {'new-link': 'first'},
            'owned_links': [], 'metadata_revision': 1,
        })
        self.assertEqual(data['observation']['installed'], {'chatgpt': '1'})
        self.assertEqual(data['operations'], receipts)
        with self.assertRaisesRegex(source.AptError, 'apt-package-metadata-changed'):
            engine.update_metadata('chatgpt', 'Ancien brouillon', '', {}, 0)
        engine.queue('package', 'chatgpt', 'refresh-package', 'refresh', True, None)
        with self.assertRaisesRegex(source.AptError, 'apt-operation-pending'):
            engine.update_metadata('chatgpt', 'Bloqué', 'new-link', {}, 1)

    def test_link_removal_respects_ownership_shared_use_and_solver(self):
        package = {'links': dict.fromkeys(('old', 'shared', 'needed', 'owned'), 'source'),
                   'owned_links': ['shared', 'needed', 'owned']}
        packages = {'primary': package, 'other': {'links': {'shared': 'source'}}}
        local = dict.fromkeys(('primary', 'other', 'old', 'shared', 'needed', 'owned'), '1')
        def simulation(action, targets):
            removed = list(targets)
            if 'needed' in removed:
                removed.append('other')
            return [{'action': 'Remv', 'package': name, 'version': None} for name in removed]
        with patch.object(engine, 'simulate', side_effect=simulation):
            targets, kept = engine.removal_plan('primary', package, packages, local)
        self.assertEqual(targets, ['primary', 'owned'])
        self.assertEqual(kept, {'old': 'already-installed', 'shared': 'shared', 'needed': 'required'})
        self.assertNotIn('autoremove', engine.command_args('uninstall', targets))
        self.assertIn('--install-recommends', engine.command_args('install', ['primary']))

    def test_stale_plan_and_replayed_receipt(self):
        row = engine.catalog()
        package = row.data['packages']['chatgpt']
        package['links'] = {'linked': 'source'}
        row.save(update_fields=['data'])
        candidate = {'action': 'install', 'package': 'chatgpt', 'targets': ['chatgpt=1', 'linked=1'],
                     'origins': {}, 'needs_uri': [], 'before': {'chatgpt': None, 'linked': None},
                     'desired': {'chatgpt': '1', 'linked': '1'}, 'changes': []}
        digest = engine.hash_data(candidate)
        self.assertRaises(source.AptError, engine.queue, 'package', 'chatgpt', 'install', 'one', False, digest)
        receipt = engine.queue('package', 'chatgpt', 'install', 'one', True, digest)
        self.assertEqual(engine.queue('package', 'chatgpt', 'install', 'one', True, digest), receipt)
        row = engine.catalog()
        operation = row.data['operations'][0]
        with patch.object(engine, 'package_plan', return_value={**candidate, 'targets': []}), \
                patch.object(engine, 'execute_package') as execute:
            with self.assertRaisesRegex(source.AptError, 'apt-state-changed'):
                engine.perform_package(operation, row.data)
            execute.assert_not_called()
        with patch.object(engine, 'package_plan', return_value=candidate), \
                patch.object(engine, 'execute_package'), patch.object(engine, 'check_downloads', return_value=True), \
                patch.object(engine, 'installed', return_value={'chatgpt': '1', 'linked': '1'}):
            engine.perform_package(operation, row.data)
        self.assertEqual(engine.catalog().data['packages']['chatgpt']['owned_links'], ['linked'])

    @contextmanager
    def package_observation(self, local, *, audit=''):
        def command(argv):
            if argv[0] == '/usr/bin/apt-config':
                return "status='/var/lib/dpkg/status'\n"
            if argv == ['/usr/bin/dpkg', '--audit']:
                return audit
            self.fail(f'Unexpected command: {argv}')

        with tempfile.TemporaryDirectory() as name:
            state = Path(name)
            for lock in ('lock-frontend', 'lock'):
                (state / lock).touch()
            with patch.object(engine, 'DPKG_STATE', state, create=True), \
                    patch.object(source, 'run', side_effect=command), \
                    patch.object(source, 'scan', return_value={}), \
                    patch.object(source, 'index_targets', return_value=[]), \
                    patch.object(engine, 'installed', return_value=local), \
                    patch.object(engine, 'versions', return_value={}):
                yield

    def test_interrupted_install_requires_full_plan_and_never_replays(self):
        row = engine.catalog()
        row.data['packages']['chatgpt']['links'] = {'linked': 'source'}
        row.save(update_fields=['data'])
        desired = {'chatgpt': '2', 'linked': '1'}
        candidate = {'action': 'install', 'targets': ['chatgpt=2', 'linked=1'], 'desired': desired,
                     'before': {'linked': None}, 'origins': {}, 'needs_uri': [],
                     'changes': [{'action': 'Inst', 'package': 'recommended', 'version': '3'}]}
        digest = engine.hash_data(candidate)
        expected = {**desired, 'recommended': '3'}
        engine.queue('package', 'chatgpt', 'install', 'original', True, digest)

        def interrupted(_):
            receipt = engine.catalog().data['operations'][0]
            self.assertEqual((receipt['state'], receipt.get('expected_installed')), ('running', expected))
            raise source.AptError('apt-command-failed')

        with self.package_observation(desired), patch.object(engine, 'package_plan', return_value=candidate), \
                patch.object(engine, 'check_downloads', return_value=True), \
                patch.object(engine, 'execute_package', side_effect=interrupted) as execute:
            engine.cycle()
            self.assertEqual(execute.call_count, 1)

        def assert_protected():
            duplicate = engine.queue('package', 'chatgpt', 'install', 'original', True, digest)
            self.assertEqual(duplicate['state'], 'unknown')
            self.assertTrue(engine.public_catalog(True)['busy'])
            with self.assertRaisesRegex(source.AptError, 'apt-operation-pending'):
                engine.queue('source', 'fixture-source', 'refresh', 'next', True, 'digest')

        assert_protected()
        with self.package_observation(expected, audit='unpacked dependency'):
            engine.refresh()
        assert_protected()
        with self.package_observation(expected), patch.object(engine.fcntl, 'lockf', side_effect=BlockingIOError):
            engine.refresh()
        assert_protected()
        with self.package_observation(expected):
            engine.refresh()
            engine.refresh()
        receipt = engine.queue('package', 'chatgpt', 'install', 'original', True, digest)
        self.assertEqual(receipt['state'], 'completed')
        row = engine.catalog()
        self.assertEqual(row.data['operations'][0]['resolution'], 'observed')
        self.assertNotIn('owned_links', row.data['packages']['chatgpt'])
        self.assertEqual(engine.queue('source', 'fixture-source', 'refresh', 'next', True, 'digest')['state'],
                         'pending')

    def test_interrupted_removal_respects_worker_lock_and_observed_absence(self):
        row = engine.catalog()
        row.data['packages']['chatgpt']['owned_links'] = ['linked', 'retained']
        row.save(update_fields=['data'])
        engine.queue('package', 'chatgpt', 'uninstall', 'original', True, 'digest')
        engine.progress('original', 'running', expected_installed={'chatgpt': None, 'linked': None})
        competing = connection.copy()
        self.addCleanup(competing.close)
        try:
            with competing.cursor() as cursor, self.package_observation({}):
                cursor.execute('SELECT pg_advisory_lock(%s)', [engine.WORKER_LOCK])
                engine.cycle()
                self.assertEqual(engine.catalog().data['operations'][0]['state'], 'running')
        finally:
            competing.close()
        with self.package_observation({'linked': '1'}):
            engine.cycle()
        self.assertEqual(engine.catalog().data['operations'][0]['state'], 'unknown')
        with self.package_observation({}):
            engine.refresh()
        row = engine.catalog()
        self.assertEqual(row.data['operations'][0]['state'], 'completed')
        self.assertEqual(row.data['packages']['chatgpt']['owned_links'], ['retained'])

    def test_legacy_and_repository_receipts_remain_protected(self):
        for kind, name, action in [('package', 'chatgpt', 'update'), ('source', 'fixture-source', 'activate')]:
            with self.subTest(kind=kind):
                row = engine.catalog()
                row.data['operations'] = []
                row.save(update_fields=['data'])
                engine.queue(kind, name, action, 'original', True, 'legacy')
                engine.progress('original', 'running')
                with self.package_observation({'chatgpt': '2'}):
                    engine.cycle()
                    engine.refresh()
                state = engine.queue(kind, name, action, 'original', True, 'legacy')['state']
                self.assertEqual(state, 'unknown')
                with self.assertRaisesRegex(source.AptError, 'apt-operation-pending'):
                    engine.queue('package', 'chatgpt', 'refresh-package', 'next', True, None)

    def test_source_scan_and_targeted_deactivation_preserve_other_suite(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            directory = root / 'sources.list.d'
            directory.mkdir()
            path = directory / 'existing.sources'
            path.write_text('Types: deb\nURIs: https://example.org/deb\nSuites: trixie trixie-updates\n'
                            'Components: main\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\n')
            repos = source.scan(root)
            primary = source.source_id('https://example.org/deb', 'trixie')
            updates = source.source_id('https://example.org/deb', 'trixie-updates')
            source.write_source('deactivate', repos[primary], {}, root=root)
            new = source.scan(root)
            self.assertFalse(new[primary]['active'])
            self.assertTrue(new[updates]['active'])
            self.assertEqual(new[primary]['signed_by'], new[updates]['signed_by'])

    def test_locked_dpkg_plan_hook_refuses_unapproved_removal(self):
        with tempfile.TemporaryDirectory() as name:
            expected = Path(name) / 'approved.json'
            expected.write_text(json.dumps([['Remv', 'primary', None]]), encoding='utf-8')
            argv = ['/usr/bin/python3', '-I', '-c', engine.PLAN_HOOK, str(expected)]
            packet = 'VERSION 2\nSome::Setting=1\n\nprimary 1 > - **REMOVE**\n'
            self.assertEqual(subprocess.run(argv, input=packet, text=True, check=False).returncode, 0)
            packet += 'other 1 > - **REMOVE**\n'
            self.assertEqual(subprocess.run(argv, input=packet, text=True, check=False).returncode, 1)

    def test_isolated_signed_index_and_key_metadata(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            root.chmod(0o755)
            keys = root / 'keygen'
            keys.mkdir(mode=0o700)
            gpg = [source.GPG, '--batch', '--homedir', str(keys)]
            source.run([*gpg, '--pinentry-mode', 'loopback', '--passphrase', '', '--quick-generate-key',
                        'CAB APT qualification', 'ed25519', 'sign', '1d'], timeout=30)
            key = root / 'repository.asc'
            public = source.run([*gpg, '--armor', '--export']).encode()
            key.write_bytes(public)
            key.chmod(0o644)
            metadata, = source.key_details(public)
            self.assertTrue(metadata['usable'])
            self.assertIsNotNone(metadata['expires'])
            repository = root / 'repo'
            repository.mkdir()
            entries = []
            for package, extra in (('cab-test-apt', 'Recommends: cab-test-recommended\n'),
                                   ('cab-test-recommended', '')):
                target = root / package / 'DEBIAN'
                target.mkdir(parents=True)
                target.chmod(0o755)
                target.parent.chmod(0o755)
                control = (f'Package: {package}\nVersion: 1.0\nArchitecture: all\n'
                           'Maintainer: CAB Tests <cab@example.org>\nDescription: APT fixture\n' + extra)
                (target / 'control').write_text(control, encoding='utf-8')
                artifact = repository / (package + '.deb')
                built = subprocess.run(
                    ['/usr/bin/dpkg-deb', '--root-owner-group', '--build', str(target.parent), str(artifact)],
                    capture_output=True, text=True, timeout=15, check=False,
                )
                self.assertEqual(built.returncode, 0, built.stdout + built.stderr)
                content = artifact.read_bytes()
                entries.append(control + f'Filename: ./{artifact.name}\nSize: {len(content)}\n'
                               f'SHA256: {hashlib.sha256(content).hexdigest()}\n')
            index = ('\n'.join(entries) + '\n').encode()
            (repository / 'Packages').write_bytes(index)
            release = repository / 'Release'
            release.write_text('Origin: CAB test\nSHA256:\n ' + hashlib.sha256(index).hexdigest()
                               + f' {len(index)} Packages\n')
            source.run([*gpg, '--clearsign', '--output', str(repository / 'InRelease'), str(release)])
            definition = source.source_text({'name': 'CAB test', 'uri': repository.as_uri(), 'suite': '/',
                                             'components': '', 'architectures': ''}, str(key))
            source.validate_index(definition)
            lists = root / 'lists'
            lists.mkdir()
            config = root / 'apt.conf'
            config.write_text('Dir::Etc::parts "-";\nDir::Etc::main "-";\n')
            sources = root / 'fixture.sources'
            sources.write_text(definition, encoding='utf-8')
            status = root / 'status'
            status.touch()
            options = ['-o', f'Dir::Etc::sourcelist={sources}', '-o', 'Dir::Etc::sourceparts=-',
                       '-o', f'Dir::State::lists={lists}', '-o', f'Dir::State::status={status}',
                       '-o', f'Dir::Cache={root}', '-o', 'APT::Install-Recommends=false']
            source.run([source.GET, *options, 'update'], config=config)
            fixture = subprocess.run(
                [source.GET, *options, '-s', *engine.command_args('install', ['cab-test-apt'])],
                env={'APT_CONFIG': str(config), 'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8'},
                capture_output=True, text=True, timeout=25, check=False,
            )
            self.assertEqual(fixture.returncode, 0, fixture.stdout + fixture.stderr)
            plan = fixture.stdout
            self.assertIn('Inst cab-test-apt ', plan)
            self.assertIn('Inst cab-test-recommended ', plan)
            self.assertRaises(source.AptError, source.validate_index,
                              definition.replace(str(key), str(root / 'missing.gpg')))
