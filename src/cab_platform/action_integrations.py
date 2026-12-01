"""Installations Codex dédiées aux mandats du catalogue CAB."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from tempfile import NamedTemporaryFile


MARKETPLACE = 'cab_codex_plugins'
PROTECTED_MANDATES = frozenset({'CAB', 'CABD', 'CABU', 'CCAB', 'PROMPT'})
CODEX_AGENTS = ('codex_desktop', 'codex')
BUNDLED = {code: code.lower() for code in ('CAB', 'CABD', 'CABU', 'CCAB', 'CICD', 'CICDF', 'PROMPT')}
MAX_FILE = 16 * 1024 * 1024


class IntegrationConflict(Exception):
    pass


def digest(data):
    return sha256(data).hexdigest()


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True) + '\n').encode()


def generated(code, version, markdown):
    name = 'cab-mandat-' + digest(code.encode())[:24]
    manifest = {'name': name, 'version': version, 'description': 'Mandat CAB ' + code}
    skill = '\n'.join([
        '---', 'name: ' + name, 'description: ' + json.dumps('Appliquer le mandat CAB ' + code),
        '---', '', markdown,
    ])
    command = '---\ndescription: ' + json.dumps('Appliquer le mandat CAB ' + code) + '\n---\n\nUtiliser le skill $' + name + '.\n'
    entry = {
        'name': name, 'source': {'source': 'local', 'path': './plugin'},
        'policy': {'installation': 'AVAILABLE', 'authentication': 'ON_INSTALL'},
        'category': 'Productivity',
    }
    return name, command.encode(), {
        '.codex-plugin/plugin.json': json_bytes(manifest),
        'skills/' + name + '/SKILL.md': skill.encode(),
    }, json_bytes({'name': name, 'plugins': [entry]})


def file_digest(path):
    if path.resolve() != path:
        raise IntegrationConflict('action-integration-path-unsafe')
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_FILE:
            raise IntegrationConflict('action-integration-path-unsafe')
        return digest(stream.read(MAX_FILE + 1))


def file_map(root):
    if root.resolve() != root or root.exists() and not root.is_dir():
        raise IntegrationConflict('action-integration-path-unsafe')
    files = {}
    for folder, dirs, names in os.walk(root, followlinks=False):
        for name in sorted(dirs + names):
            path = Path(folder, name)
            if path.is_symlink():
                raise IntegrationConflict('action-integration-path-unsafe')
            if name in names:
                files[path.relative_to(root).as_posix()] = file_digest(path)
    return files


def publish(path, raw):
    if path.resolve() != path:
        raise IntegrationConflict('action-integration-path-unsafe')
    current = file_digest(path)
    if current == digest(raw):
        return
    if current is not None:
        raise IntegrationConflict('action-integration-local-conflict')
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix='.cab-mandat-', delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
            os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def remove_files(root, files):
    for relative, expected in files.items():
        path = root / relative
        if file_digest(path) != expected:
            raise IntegrationConflict('action-integration-local-conflict')
        path.unlink()
    parents = {root}
    for relative in files:
        for directory in (root / relative).parents:
            if directory == root:
                break
            parents.add(directory)
    for directory in sorted(parents, key=lambda path: len(path.parts), reverse=True):
        if directory.is_dir():
            directory.rmdir()


def native_cli(executable, *args):
    result = subprocess.run([executable, 'plugin', *args, '--json'],
                            capture_output=True, timeout=15, check=False)
    if result.returncode:
        raise IntegrationConflict('action-integration-provider-refused')
    return json.loads(result.stdout)


def native_reconcile(request):
    home = Path(request['home'])
    if home.resolve() != home:
        raise IntegrationConflict('action-integration-path-unsafe')
    code, version, markdown = request['code'], request['version'], request['markdown']
    generated_source = code not in BUNDLED
    codex = home / '.codex'
    if codex.resolve() != codex:
        raise IntegrationConflict('action-integration-path-unsafe')
    if not codex.exists() and not request['active']:
        return {'attached': False, 'marketplace': False, 'command': None, 'source': {}, 'cache': {}}
    codex.mkdir(mode=0o700, exist_ok=True)
    if generated_source:
        name, command_bytes, plugin_files, marketplace_bytes = generated(code, version, markdown)
        marketplace = name
        root = codex / 'cab-mandates' / name
        plugin_source = root / 'plugin'
        source_files = {'.agents/plugins/marketplace.json': marketplace_bytes,
                        **{'plugin/' + path: raw for path, raw in plugin_files.items()}}
    else:
        name, marketplace = code, MARKETPLACE
        root = Path(request['package'])
        plugin_source = root / 'plugins' / BUNDLED[code]
        command_bytes = (root / 'commands' / (code + '.md')).read_bytes()
        plugin_files = {path: (plugin_source / path).read_bytes() for path in file_map(plugin_source)}
        version = json.loads(plugin_files['.codex-plugin/plugin.json'])['version']
        source_files = {}
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+){2,6}', version):
        raise IntegrationConflict('action-integration-payload-invalid')

    command = codex / 'commands' / (name + '.md')
    cache = codex / 'plugins' / 'cache' / marketplace / name
    identifier = name + '@' + marketplace
    expected = {
        'command': digest(command_bytes),
        'source': {path: digest(raw) for path, raw in source_files.items()},
        'cache': {version + '/' + path: digest(raw) for path, raw in plugin_files.items()},
    }

    def observe():
        local = native_cli(request['executable'], 'marketplace', 'list')['marketplaces']
        matching = [item for item in local if item.get('name') == marketplace]
        if matching and (len(matching) != 1 or matching[0].get('root') != str(root)):
            raise IntegrationConflict('action-integration-marketplace-conflict')
        plugins = native_cli(request['executable'], 'list', '--marketplace', marketplace)['installed'] if matching else []
        plugins = [item for item in plugins if item.get('pluginId') == identifier]
        if plugins and (len(plugins) != 1 or plugins[0].get('source', {}).get('path') != str(plugin_source)
                        or not plugins[0].get('installed')):
            raise IntegrationConflict('action-integration-marketplace-conflict')
        return {
            'attached': bool(plugins), 'marketplace': bool(matching),
            'command': file_digest(command),
            'source': file_map(root) if generated_source else {},
            'cache': file_map(cache),
        }

    current = observe()
    prior = request['observed']
    legacy = request.get('legacy', {})
    if (current['command'] not in (None, prior.get('command'), expected['command'], legacy.get(code + '.md'))
            or any(value not in (prior.get(group, {}).get(path), expected[group].get(path),
                                 legacy.get(code + '/' + path.partition('/')[2]) if group == 'cache' else None)
                   for group in ('source', 'cache') for path, value in current[group].items())):
        raise IntegrationConflict('action-integration-local-conflict')
    if current['attached'] and not current['cache']:
        raise IntegrationConflict('action-integration-unverified-plugin')

    active = request['active']
    cli = request['executable']
    if active and current['attached'] and all(current[key] == expected[key] for key in expected):
        return current

    if current['attached']:
        native_cli(cli, 'remove', identifier)
        if observe()['attached']:
            raise IntegrationConflict('action-integration-verification-failed')
        remaining = file_map(cache)
        if any(current['cache'].get(path) != value for path, value in remaining.items()):
            raise IntegrationConflict('action-integration-local-conflict')
        remove_files(cache, remaining)
    elif current['cache']:
        remove_files(cache, current['cache'])

    if current['command'] is not None and (not active or current['command'] != expected['command']):
        if file_digest(command) != current['command']:
            raise IntegrationConflict('action-integration-local-conflict')
        command.unlink()

    if generated_source and (not active or current['source'] != expected['source']):
        if current['marketplace']:
            native_cli(cli, 'marketplace', 'remove', marketplace)
        remove_files(root, current['source'])

    if active:
        for relative, raw in source_files.items():
            publish(root / relative, raw)
        if not observe()['marketplace']:
            native_cli(cli, 'marketplace', 'add', str(root))
        native_cli(cli, 'add', identifier)
        publish(command, command_bytes)

    result = observe()
    if active:
        correct = result['attached'] and all(result[key] == expected[key] for key in expected)
    else:
        correct = not any(result[key] for key in ('attached', 'command', 'source', 'cache'))
        correct = correct and (not generated_source or not result['marketplace'])
    if not correct:
        raise IntegrationConflict('action-integration-verification-failed')
    return result


def declared_accounts():
    from .core.models import AgentUser
    return {entry.uid: entry for entry in AgentUser.objects.filter(
        agent_id__in=CODEX_AGENTS, uid__gt=0,
    ).order_by('pk')}


def installations_ready_for_purge(row):
    from .core.commands import require
    if row.type != 'mandat':
        return []
    installations = list(row.installations.order_by('uid'))
    accounts = declared_accounts()
    name = row.code if row.code in BUNDLED else generated(row.code, '0.0.1', '')[0]
    marketplace = MARKETPLACE if row.code in BUNDLED else name
    require(set(accounts) <= {entry.uid for entry in installations}
            and all(entry.state == 'ABSENT' for entry in installations),
            'action-purge-integrations-pending', 409)
    for entry in installations:
        root = Path(entry.home) / '.codex'
        targets = [root / 'commands' / (name + '.md'),
                   root / 'plugins' / 'cache' / marketplace / name]
        if row.code not in BUNDLED:
            targets.append(root / 'cab-mandates' / name)
        require(all(not os.path.lexists(path) for path in targets),
                'action-purge-integrations-pending', 409)
    return [(entry.uid, entry.target, entry.updated.isoformat()) for entry in installations]


def reconcile_one():
    """Observe l’état avant chaque effet et traite un seul compte par passage."""
    from datetime import timedelta
    import pwd
    import shutil
    from django.db import close_old_connections
    from django.utils import timezone
    from . import __version__
    from .action_catalog import ACTIVE, locked
    from .core.models import ActionInstallation, CatalogAction
    from .integration import user_environment
    from .paths import STATE, config, read_json

    try:
        with locked():
            accounts = declared_accounts()
            candidates = CatalogAction.objects.filter(type='mandat').exclude(code__in=PROTECTED_MANDATES)
            for row in candidates.select_related('markdown').order_by('pk'):
                active = row.status == ACTIVE and row.markdown is not None
                version = row.version if re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', row.version) else '0.0.1'
                markdown = row.markdown.content if row.markdown is not None else ''
                target = digest(json_bytes([__version__, row.code, active, row.version,
                                            row.markdown.sha256 if row.markdown is not None else '']))
                for uid, account in accounts.items():
                    entry, _ = ActionInstallation.objects.get_or_create(
                        action=row, uid=uid, defaults={'username': account.username, 'home': account.home},
                    )
                    expected_state = 'INSTALLED' if active else 'ABSENT'
                    if entry.target == target and (
                            entry.state == 'INSTALLED' == expected_state
                            or entry.state in (expected_state, 'CONFLICT')
                            and entry.updated > timezone.now() - timedelta(seconds=60)):
                        continue
                    entry.target = target
                    try:
                        user = pwd.getpwuid(uid)
                        if (entry.username, entry.home) != (account.username, account.home) or (
                                user.pw_name, user.pw_dir) != (account.username, account.home):
                            raise IntegrationConflict('action-integration-account-conflict')
                        executable = config().get('codex_binary') or shutil.which('codex', path='/usr/local/bin:/usr/bin')
                        if not executable or not Path(executable).is_absolute():
                            raise IntegrationConflict('action-integration-provider-unavailable')
                        if os.getuid() not in (0, uid):
                            raise IntegrationConflict('action-integration-account-conflict')
                        options = {'user': uid, 'group': user.pw_gid,
                                   'extra_groups': os.getgrouplist(user.pw_name, user.pw_gid)} if os.getuid() == 0 else {}
                        legacy = {}
                        if row.code in BUNDLED:
                            for agent in ('codex', 'codex-cli'):
                                marker = read_json(STATE / 'integration-status' / f'{agent}-{uid}.json', {})
                                legacy.update(marker.get('legacy_files', marker.get('files', {})))
                        request = {
                            'home': account.home, 'executable': executable, 'code': row.code,
                            'version': version, 'markdown': markdown, 'active': active,
                            'observed': entry.observed, 'legacy': legacy, 'package': '/usr/lib/cab',
                        }
                        result = subprocess.run(
                            [sys.executable, '-I', '-B', str(Path(__file__).resolve())],
                            input=json_bytes(request), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            env=user_environment(user), cwd=user.pw_dir, timeout=120, **options,
                        )
                        reply = json.loads(result.stdout)
                        if result.returncode:
                            raise IntegrationConflict(reply['error'])
                        entry.observed, entry.state, entry.error = reply, expected_state, ''
                    except (IntegrationConflict, OSError, KeyError, ValueError, subprocess.SubprocessError) as error:
                        entry.state = 'CONFLICT'
                        reason = str(error) if isinstance(error, IntegrationConflict) else ''
                        entry.error = reason if re.fullmatch(r'action-integration-[a-z-]+', reason) else 'action-integration-unverified'
                    entry.save()
                    return
    finally:
        close_old_connections()


def work_one():
    from .agent_config_reconcile import work_one as reconcile_agent
    reconcile_agent()
    reconcile_one()


if __name__ == '__main__':
    try:
        print(json.dumps(native_reconcile(json.load(sys.stdin))))
    except IntegrationConflict as error:
        print(json.dumps({'error': str(error)}))
        raise SystemExit(1) from None
    except (OSError, KeyError, ValueError, subprocess.SubprocessError):
        print(json.dumps({'error': 'action-integration-unverified'}))
        raise SystemExit(1) from None
