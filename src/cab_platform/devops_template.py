"""Relevé DEVOPS, adapté de DIU (modules/projects/template.sh)."""

from datetime import datetime, timedelta, timezone
import logging
import os
import platform
from pathlib import Path
import random
import re
import shutil
import stat
import subprocess
import sys
import tempfile

LIMIT = 512 * 1024
HOST_PATH = '/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin'
UNKNOWN = 'non vérifiable'
NOT_FOUND = 'indisponible (binaire absent)'
LOG = logging.getLogger(__name__)
VERSION_LINE = re.compile(r'[A-Za-z0-9][A-Za-z0-9 ._(),+:/~-]{0,179}')


def host_binary(*names):
    return next((found for name in names if (found := shutil.which(name, path=HOST_PATH))), None)


def identity(uid, gid):
    if os.geteuid() == 0:
        return {'user': uid, 'group': gid, 'extra_groups': ()}
    if (uid, gid) != (os.geteuid(), os.getegid()):
        raise PermissionError('devops-template-identity-unavailable')
    return {}


def probe(argv, *, seconds=15, account=None, search_path=HOST_PATH, home=None):
    if not argv[0]:
        return ''
    env = {'PATH': search_path, 'LC_ALL': 'C', 'GOTOOLCHAIN': 'local'}
    if home is not None:
        env['HOME'] = str(home)
    try:
        result = subprocess.run(
            ['/usr/bin/timeout', '--kill-after=1s', f'{seconds}s', *map(str, argv)],
            capture_output=True, text=True, encoding='utf-8', timeout=seconds + 2,
            cwd='/', env=env, **(account or {}),
        )
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return ''
    if result.returncode or len(result.stdout) + len(result.stderr) > LIMIT:
        return ''
    return result.stdout or result.stderr


def version(binary, arguments=('--version',), **options):
    if not binary:
        return NOT_FOUND
    if not os.access(binary, os.X_OK):
        return 'indisponible (binaire non exécutable)'
    for line in probe((binary, *arguments), **options).splitlines():
        line = line.strip()
        if VERSION_LINE.fullmatch(line) and re.search(r'\d+\.\d+', line):
            return line
    return UNKNOWN


def tpm_device(directory=Path('/dev')):
    for prefix in ('tpmrm', 'tpm'):
        for path in sorted(directory.glob(prefix + '[0-9]*')):
            try:
                mode = path.lstat().st_mode
            except FileNotFoundError:
                continue
            if re.fullmatch(prefix + r'[0-9]+', path.name) and stat.S_ISCHR(mode):
                return path
    return None


def tpm_property(output, key, field, pattern):
    values = []
    matches = 0
    active = False
    for line in output.splitlines():
        if line and not line[0].isspace():
            active = line.strip() == key + ':'
            matches += int(active)
        elif active:
            match = re.fullmatch(r'\s+' + field + r':\s*(.*?)\s*', line)
            if match:
                values.append(match[1].strip('"\''))
    if matches == 1 and len(values) == 1 and re.fullmatch(pattern, values[0]):
        return values[0]
    return UNKNOWN


def tpm_pcrs(output):
    lines = [line for line in output.splitlines() if line.strip()]
    if not lines or lines[0] != 'selected-pcrs:':
        return UNKNOWN
    banks = {}
    for line in lines[1:]:
        match = re.fullmatch(r'\s*-\s+([a-z][a-z0-9_]{0,31}):\s*\[\s*([0-9,\s]*)\s*]\s*', line)
        if not match or match[1] in banks:
            return UNKNOWN
        selection = match[2].strip()
        if selection and not re.fullmatch(r'[0-9]{1,3}(?:\s*,\s*[0-9]{1,3})*', selection):
            return UNKNOWN
        indexes = [int(item.strip()) for item in selection.split(',')] if selection else []
        if len(set(indexes)) != len(indexes) or any(index > 255 for index in indexes):
            return UNKNOWN
        banks[match[1]] = ', '.join(map(str, indexes))
    return ' ; '.join(f'{name}: [{indexes}]' for name, indexes in banks.items()) or UNKNOWN


def tpm_section():
    device = tpm_device()
    major = None
    details = (UNKNOWN,) * 4
    if device:
        index = device.name.removeprefix('tpm').removeprefix('rm')
        try:
            major = (Path('/sys/class/tpm') / f'tpm{index}' / 'tpm_version_major').read_text().strip()
        except OSError:
            pass
        binary = host_binary('tpm2_getcap')
        if major != '1' and binary and os.access(device, os.R_OK | os.W_OK):
            prefix = (binary, '-T', f'device:{device}')
            properties = probe((*prefix, 'properties-fixed'), seconds=5)
            if major != '2' and tpm_property(properties, 'TPM2_PT_FAMILY_INDICATOR', 'value', r'2\.0') == '2.0':
                major = '2'
            details = (
                tpm_property(properties, 'TPM2_PT_MANUFACTURER', 'value', r'[A-Za-z0-9][A-Za-z0-9 ._-]{0,31}'),
                tpm_property(properties, 'TPM2_PT_MANUFACTURER', 'raw', r'0[xX][0-9A-Fa-f]{1,8}'),
                tpm_property(properties, 'TPM2_PT_REVISION', 'value', r'[0-9]{1,3}\.[0-9]{2}'),
                tpm_pcrs(probe((*prefix, 'pcrs'), seconds=5)),
            )
    fields = ('Chemin', 'Version', 'Fabricant', 'Identifiant fournisseur',
              'Révision de spécification', 'Registres PCR')
    values = (device or 'indisponible', {'1': '1.2', '2': '2.0'}.get(major, UNKNOWN), *details)
    return '# Matériel\n\n' + section('TPM', *(f'{name} : {value}' for name, value in zip(fields, values)), level=2)


def section(title, *items, level=1):
    return '#' * level + ' ' + title + '\n\n' + '\n'.join(f'  * {item}' for item in items) + '\n'


def display_path(path):
    if not path:
        return 'binaire introuvable'
    return str(path).replace(chr(96), '&#96;').replace('\n', ' ').replace('\r', ' ')


def collect_inventories(root, python, options):
    directory = Path(__file__).parent
    analyzer = python if os.access(python, os.X_OK) else Path('/usr/bin/python3')
    js_output = probe((analyzer, '-I', '-B', '-S', directory / 'devops_inventory_javascript.py', root), **options)
    javascript, _, opencode = js_output.partition(chr(28))
    javascript = javascript or section('Dépendances JavaScript du projet',
        'Aucun manifeste ou inventaire non vérifiable dans le dossier du modèle.', level=3)
    opencode = opencode or section('OpenCode', 'Aucun manifeste OpenCode du modèle observé.', level=3)
    manifest = root / 'pyproject.toml'
    if not manifest.is_file() or manifest.is_symlink():
        return (javascript, opencode, '  * pyproject.toml absent du dossier du modèle.\n',
                '  * Aucun outil de compilation déclaré dans le dossier du modèle.\n')
    python_args = (analyzer, '-I', '-B', directory / 'devops_inventory_python.py',
                   manifest, python, str(int(analyzer == python)))
    dependencies = probe((*python_args, 'runtime'), **options)
    compilation = probe((*python_args, 'compilation'), **options)
    return (javascript, opencode, dependencies or '  * Dépendances non vérifiables.\n',
            compilation or '  * Aucun outil de compilation observé.\n')


def postgresql_version():
    from django.db import DatabaseError, connection, transaction

    try:
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute("SET LOCAL statement_timeout = '5s'")
            cursor.execute("SHOW server_version")
            value = cursor.fetchone()[0]
        if isinstance(value, str) and VERSION_LINE.fullmatch(value):
            return value
    except DatabaseError:
        pass
    return UNKNOWN


def compose_binary():
    paths = (f'{parent}/docker/cli-plugins' for parent in
             ('/usr/local/lib', '/usr/local/libexec', '/usr/lib', '/usr/libexec'))
    return host_binary('docker-compose') or shutil.which('docker-compose', path=':'.join(paths))


def render(values, user, group, started=None):
    """Le modèle inventorie son dossier et utilise les réglages POSIX de CAB."""
    from .project_templates import DEVOPS_VERSION, public_template_root

    started = started or datetime.now(timezone.utc)
    tools = Path(values['development_tools_root'])
    python = tools / 'python/current/bin/python3'
    node = tools / 'node/current/bin/node'
    account = identity(user.pw_uid, group.gr_gid)
    tool_path = ':'.join(str(path) for path in (
        tools / 'node/current/bin', tools / 'python/current/bin', tools / 'go/current/bin', HOST_PATH))
    options = {'account': account, 'search_path': tool_path, 'home': user.pw_dir}
    javascript, opencode, dependencies, compilation = collect_inventories(public_template_root(), python, options)
    hostname = probe((host_binary('hostname'), '-f')).strip()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]{0,252}', hostname):
        hostname = UNKNOWN
    context = probe((host_binary('systemd-detect-virt'),)).strip()
    if not re.fullmatch(r'[a-z0-9-]{1,32}', context):
        context = UNKNOWN
    try:
        system = platform.freedesktop_os_release().get('PRETTY_NAME', UNKNOWN)
    except OSError:
        system = UNKNOWN
    lines = [
        f'# DEVOPS.md\nVersion : {DEVOPS_VERSION}\n\nGénéré automatiquement par CAB.\n'
        f'Début du relevé (UTC) : {started.isoformat()}\nEnvironnement d’exécution CAB : {context}\n',
        section('Configuration locale — project.env',
                'Les lectures de project.env suivent AGENTS.md. Ce relevé ne publie aucun secret.',
                f"Chemin absolu des outils de développement : {display_path(tools)}",
                f"Chemin absolu des projets : {display_path(values['projects_root'])}",
                f'Compte POSIX : {user.pw_name}', f'Groupe POSIX : {group.gr_name}', level=2),
        section("Système d'exploitation", system, hostname),
        tpm_section(),
        '# Logiciel\n',
    ]
    ssh = host_binary('ssh')
    sshpass = host_binary('sshpass')
    lines.append(section('OpenSSH & SSHPASS', version(ssh, ('-V',)), display_path(ssh),
                         version(sshpass, ('-V',)), display_path(sshpass), level=2))
    for title, name, args in (
        ('OpenSSL', 'openssl', ('version',)), ('Docker', 'docker', ('--version',)),
        ('Docker-Compose', 'docker-compose', ('--version',)), ('Git', 'git', ('--version',)),
        ('PostgreSQL Client', 'psql', ('--version',)),
    ):
        binary = compose_binary() if title == 'Docker-Compose' else host_binary(name)
        lines.append(section(title, version(binary, args), display_path(binary), level=2))
    lines.append(section('LXC', 'Référence documentaire de test, aucune connexion distante effectuée.', level=2))
    lines.append(section('PostgreSQL Serveur', postgresql_version(), 'Connexion applicative CAB.', level=2))
    lines.append('# Langages\n')
    for title, binary, interpreter, args in (
        ('Go', tools / 'go/current/bin/go', None, ('version',)),
        ('Node', node, None, ('--version',)),
        ('NPM', tools / 'node/current/bin/npm', node, ('--version',)),
        ('OpenSpec', tools / '.local/npm/bin/openspec', node, ('--version',)),
        ('Python', python, None, ('--version',)),
        ('Python - Gestionnaire de paquets', tools / 'python/current/bin/pip3', python, ('--version',)),
    ):
        reported = NOT_FOUND
        if binary.is_file():
            if interpreter is None:
                reported = version(binary, args, **options)
            elif os.access(binary, os.X_OK):
                reported = version(interpreter, (binary, *args), **options)
            else:
                reported = 'indisponible (binaire non exécutable)'
        extra = []
        if title == 'Python':
            available = probe((python, '-I', '-B', '-c', 'import venv, ensurepip; print(ensurepip.version())'), **options)
            extra.append('venv : ' + ('disponible' if available.strip() else UNKNOWN))
        lines.append(section(title, reported, display_path(binary), *extra, level=2))
        if title == 'NPM':
            lines.extend((javascript, opencode))
        if title == 'Python':
            lines.append('### Python - Dépendances du projet - Source de vérité pyproject.toml\n\n' + dependencies)
    lines.append('### Python - Outils de compilation\n\n' + compilation)
    lines.append(section('Prompts', 'Catalogue actif CAB : /actions/prompts',
                         'Résolution de l’index : cab prompt LIST'))
    lines.append('# Tests navigateurs extérieurs en mode headless\n\n'
                 'La détection relève la version et le chemin des navigateurs.\n')
    for title, names in (('Chromium', ('chromium', 'chromium-browser')), ('Firefox', ('firefox', 'firefox-esr'))):
        binary = host_binary(*names)
        lines.append(section(title, version(binary), display_path(binary), 'Mode headless : --headless', level=2))
    return '\n'.join(lines)


def atomic_markdown(path, content):
    raw = content.encode('utf-8')
    if len(raw) > LIMIT:
        raise ValueError('devops-template-too-large')
    fd, filename = tempfile.mkstemp(prefix='.devops-', dir=path.parent)
    temporary = Path(filename)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        temporary.unlink(missing_ok=True)


def regenerate(now=None, *, automatic=False):
    from .paths import atomic_json, config, read_json
    from .projects import project_accounts, project_values
    from .project_templates import (
        DEVOPS, catalogue_lock, generated_devops_path, publish_catalogue, template_revision,
    )

    path = generated_devops_path()
    with catalogue_lock('.devops-generation.lock'):
        now = now or datetime.now(timezone.utc)
        schedule = path.with_name('devops-generation.json')
        if automatic and path.is_file():
            data = read_json(schedule, {})
            try:
                due = datetime.fromisoformat(data.get('next', '') if isinstance(data, dict) else '')
            except (TypeError, ValueError):
                due = now
            if due.tzinfo is not None and now < due <= now + timedelta(days=1):
                return None
        values = project_values(config())
        user, group = project_accounts(values)
        content = render(values, user, group, now)
        with catalogue_lock():
            atomic_markdown(path, content)
            document = template_revision(DEVOPS)
            publish_catalogue(DEVOPS, document)
        if automatic:
            next_due = now + timedelta(seconds=random.SystemRandom().randint(12 * 3600, 24 * 3600))
            atomic_json(schedule, {'next': next_due.isoformat()})
        return document


def copy_devops(root, content):
    if root.resolve(strict=True) != root:
        raise ValueError('devops-project-root-invalid')
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    temp_name = None
    try:
        if not os.path.samestat(root.stat(), os.fstat(directory)):
            raise OSError('devops-project-root-changed')
        try:
            os.stat('DEVOPS.md', dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            return False
        name = '.cab-devops-' + os.urandom(8).hex()
        fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o640,
                     dir_fd=directory)
        temp_name = name
        with os.fdopen(fd, 'wb') as temporary:
            temporary.write(content)
            temporary.flush()
            os.fsync(temporary.fileno())
        try:
            os.link(temp_name, 'DEVOPS.md', src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
        except FileExistsError:
            return False
        os.fsync(directory)
        return True
    finally:
        try:
            if temp_name is not None:
                os.unlink(temp_name, dir_fd=directory)
        finally:
            os.close(directory)


def ensure_project_devops(project):
    from .project_templates import generated_devops_path, read_template_source

    try:
        root = Path(project.root)
        if (root / 'DEVOPS.md').exists() or (root / 'DEVOPS.md').is_symlink():
            return False
        content = read_template_source(generated_devops_path()).encode('utf-8')
        uid, gid = project.owner_uid, project.owner_gid
        if (uid, gid) == (os.geteuid(), os.getegid()):
            return copy_devops(root, content)
        result = subprocess.run(
            [sys.executable, '-I', '-B', str(Path(__file__)), '--copy-devops', str(root)],
            input=content, capture_output=True, timeout=15, **identity(uid, gid),
        )
        if result.returncode not in (0, 3):
            raise OSError('devops-project-copy-failed')
        return result.returncode == 0
    except FileNotFoundError:
        return False
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        LOG.warning('Copie du modèle DEVOPS indisponible', extra={'code': type(error).__name__})
        return False


def refresh():
    from django.db import close_old_connections
    from .core.models import Project

    close_old_connections()
    try:
        regenerate(automatic=True)
        for project in Project.objects.filter(creation_state='READY').iterator():
            ensure_project_devops(project)
    finally:
        close_old_connections()


def _main():
    if len(sys.argv) != 3 or sys.argv[1] != '--copy-devops':
        return 2
    content = sys.stdin.buffer.read(LIMIT + 1)
    if len(content) > LIMIT:
        return 2
    return 0 if copy_devops(Path(sys.argv[2]), content) else 3


if __name__ == '__main__':
    sys.exit(_main())
