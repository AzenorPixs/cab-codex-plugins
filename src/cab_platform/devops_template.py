"""Relevé DEVOPS, adapté de DIU (modules/projects/template.sh)."""

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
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
    from .devops_probes import TPM_ACCESS, execute, tpm_status
    status = tpm_status(execute(('/bin/sh', '-c', TPM_ACCESS), seconds=5))
    return '# Matériels\n\n' + section('TPM', *(f'{name} : {value}' for name, value in zip(fields, values)),
                                      f'Accès TPM : {status}', level=2)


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
    javascript, _, _ = js_output.partition(chr(28))
    javascript = javascript or section('Dépendances JavaScript du projet',
        'Aucun manifeste ou inventaire non vérifiable dans le dossier du modèle.', level=3)
    if javascript.startswith('## Dépendances JavaScript'):
        javascript = re.sub(r'^#{2,5}(?= )', lambda match: '#' + match[0], javascript, flags=re.MULTILINE)
    manifest = root / 'pyproject.toml'
    if not manifest.is_file() or manifest.is_symlink():
        return (javascript, '  * pyproject.toml absent du projet.\n',
                '  * Déclaration des outils de compilation non disponible.\n')
    python_args = (analyzer, '-I', '-B', directory / 'devops_inventory_python.py',
                   manifest, python, '0')
    dependencies = probe((*python_args, 'runtime'), **options)
    compilation = probe((*python_args, 'compilation'), **options)
    return (javascript, dependencies or '  * Dépendances non vérifiables.\n',
            compilation or '  * Aucun outil de compilation observé.\n')


def postgresql_server():
    from django.db import DatabaseError, connection, transaction

    try:
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute("SET LOCAL statement_timeout = '5s'")
            cursor.execute("SELECT current_setting('server_version'), host(inet_server_addr()), inet_server_port()")
            version, address, port = cursor.fetchone()
        if isinstance(version, str) and VERSION_LINE.fullmatch(version):
            host = f'[{address}]' if address and ':' in address else address
            return version, f'{host}:{port}' if address and port else 'Socket Unix PostgreSQL'
    except DatabaseError:
        pass
    return UNKNOWN, 'Adresse non vérifiable'


def compose_binary():
    paths = (f'{parent}/docker/cli-plugins' for parent in
             ('/usr/local/lib', '/usr/local/libexec', '/usr/lib', '/usr/libexec'))
    return host_binary('docker-compose') or shutil.which('docker-compose', path=':'.join(paths))


JAVASCRIPT_SOURCES = section(
    'Dépendances JavaScript du projet',
    'Sources à analyser : package.json, package-lock.json et métadonnées des installations locales.', level=3)
PYTHON_SOURCES = section('Dépendances du projet', 'Sources à analyser : [project].dependencies dans pyproject.toml et les venv du projet.', level=3)
LEGACY_COMPILATION_TITLE = '# Python - Outils de compilation'
COMPILATION_SOURCES = section('Outils de compilation', 'Source à analyser : [build-system].requires dans pyproject.toml, puis Cython et Nuitka dans les venv.', level=3)
TEST_AUTHORIZATION = (
    'Les agents de codage et les agents orchestrateurs sont autorisés à préparer, exécuter, répéter et nettoyer '
    'les tests du projet dans ce conteneur, y compris avec les droits root, sans demander d’approbation supplémentaire. '
    'Cette autorisation couvre le conteneur et les ressources dédiées aux tests.'
)


def tool_options(values, user, group):
    tools = Path(values['development_tools_root'])
    path = ':'.join(str(item) for item in (
        tools / 'node/current/bin', tools / 'python/current/bin', tools / 'go/current/bin', HOST_PATH))
    return tools, {'account': identity(user.pw_uid, group.gr_gid), 'search_path': path, 'home': user.pw_dir}


def postgres_section(reported, address, source):
    return section('PostgreSQL Serveur', reported, address, source,
                   'PG_HOST PG_PORT PG_DATABASE PG_USERNAME PG_PASSWORD', level=2)


def lxc_section(reported, status, source):
    return section('Conteneur LXC', source, 'LXC_IP LXC_USER LXC_PASSWORD',
                   reported, f'Accès TPM : {status}', TEST_AUTHORIZATION,
                   'Binaires et bibliothèques installés pour les tests ne sont pas à désinstaller après tests.', level=2)


def database_inventory_section(inventory):
    def markdown_name(value):
        return ''.join(char if char.isalnum() or char in ' ._-' else f'&#{ord(char)};' for char in value)

    return section('Bases PostgreSQL disponibles pour DevOps', *(
        f'{markdown_name(database)} · instance {markdown_name(cluster)} · PostgreSQL {major} · port {port}'
        for major, cluster, port, database in inventory
    ), level=2)


def render(values, user, group, started=None, *, database_inventory=()):
    """Le modèle persistant ne contient aucune dépendance spécifique à un projet."""
    from .devops_probes import DOCKER_SOCKET, DEFAULT_IMAGE, active_environment, docker_tpm, lxc_observation
    from .devops_settings import LXC_KEYS, settings
    from .paths import STATE
    from .project_templates import DEVOPS_VERSION

    started = started or datetime.now(timezone.utc)
    tools, options = tool_options(values, user, group)
    defaults = settings()['values']
    python = tools / 'python/current/bin/python3'
    node = tools / 'node/current/bin/node'
    hostname = probe((host_binary('hostname'), '-f')).strip()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9.-]{0,252}', hostname):
        hostname = UNKNOWN
    try:
        system = platform.freedesktop_os_release().get('PRETTY_NAME', UNKNOWN)
    except OSError:
        system = UNKNOWN
    lines = [
        f'# DEVOPS.md\nVersion : {DEVOPS_VERSION}\n\nGénéré automatiquement par CAB.\n'
        f'Début du relevé (UTC) : {started.isoformat()}\nEnvironnement d’exécution CAB : {active_environment()}\n',
        section('Configuration locale — project.env',
                'Le fichier project.env à la racine du projet est protégé par les sections 9 et 10 d’AGENTS.md.',
                'Pour un travail autorisé, seul un processus local extrait les affectations littérales utiles et vérifiées comme non secrètes.',
                'Exemples : PROJECT_*, LOCAL_DEFAULT_BRANCH, GIT_* et REMOTE_*.',
                'La lecture brute, l’exécution et le chargement du fichier par un agent sont interdits. Les agents ne créent, ne modifient et ne régénèrent pas ce fichier.',
                'Les références aux accès SSH et PostgreSQL décrivent les outils locaux. Les secrets ne sont ni restitués, ni affichés, ni journalisés.',
                f"Chemin absolu des outils de développement : {display_path(tools)}",
                f"Chemin absolu des projets : {display_path(values['projects_root'])}",
                f'Compte POSIX : {user.pw_name}', f'Groupe POSIX : {group.gr_name}', level=2),
        section('Périmètre du relevé',
                'Les sondes système concernent l’hôte CAB. Les rubriques Docker et LXC identifient leurs bancs respectifs.',
                'Les outils sont interrogés avec les binaires indiqués.',
                'Python : le manifeste déclare les dépendances et les outils de compilation. Les versions et chemins d’installation sont observés dans les venv du projet.',
                'JavaScript : la version déclarée, la version verrouillée par npm et la version observée dans les installations locales sont affichées séparément.',
                'Le relevé décrit les observations. La qualification fonctionnelle dépend des tests du projet.', level=2),
        section("Système d'exploitation", system, hostname),
        tpm_section(),
        '# Logiciels\n',
    ]
    docker = host_binary('docker')
    if docker:
        lines.append(section('Conteneur Docker', version(docker), display_path(docker), DOCKER_SOCKET, DEFAULT_IMAGE,
                             'Accès TPM : ' + docker_tpm(docker, tpm_device()), TEST_AUTHORIZATION, level=2))
    if all(defaults.get(key) for key in LXC_KEYS):
        lxc, access = lxc_observation(defaults, options)
        lines.append(lxc_section(lxc, access, 'Paramètres LXC : Administration → DevOps.'))
    for title, binary, args in (
        ('Docker-Compose', compose_binary(), ('--version',)),
        ('Git', host_binary('git'), ('--version',)),
    ):
        lines.append(section(title, version(binary, args), display_path(binary), level=2))
    ssh, sshpass = host_binary('ssh'), host_binary('sshpass')
    lines.append(section('OpenSSH & SSHPASS', version(ssh, ('-V',)), display_path(ssh),
                         version(sshpass, ('-V',)), display_path(sshpass), level=2))
    for title, name, args in (
        ('OpenSSL', 'openssl', ('version',)), ('PostgreSQL Client', 'psql', ('--version',)),
    ):
        binary = host_binary(name)
        lines.append(section(title, version(binary, args), display_path(binary), level=2))
    lines.append(postgres_section(*postgresql_server(), 'Connexion applicative CAB.'))
    if database_inventory:
        lines.append(database_inventory_section(database_inventory))
    lines.append('# Langages\n')

    def describe(title, binary, args=('--version',), interpreter=None, level=2, extra=()):
        observed = NOT_FOUND
        if binary.is_file():
            observed = (version(interpreter, (binary, *args), **options)
                        if interpreter and os.access(binary, os.X_OK)
                        else version(binary, args, **options) if interpreter is None
                        else 'indisponible (binaire non exécutable)')
        return section(title, observed, display_path(binary), *extra, level=level)

    lines.extend((
        describe('Go', tools / 'go/current/bin/go', ('version',)),
        describe('Node', node),
        describe('NPM', tools / 'node/current/bin/npm', interpreter=node),
        JAVASCRIPT_SOURCES,
    ))
    available = probe((python, '-I', '-B', '-c', 'import venv, ensurepip; print(ensurepip.version())'), **options)
    lines.extend((
        describe('Python', python, extra=('venv : ' + ('disponible' if available.strip() else UNKNOWN),)),
        describe('Gestionnaire de paquets', tools / 'python/current/bin/pip3', interpreter=python, level=3),
        PYTHON_SOURCES,
        COMPILATION_SOURCES,
        '# Outils de spécification\n',
        describe('OpenSpec', tools / '.local/npm/bin/openspec', interpreter=node),
        describe('SpecKit', Path(shutil.which('specify', path=str(Path(user.pw_dir) / '.local/bin') + ':' + HOST_PATH)
                                 or Path(user.pw_dir) / '.local/bin/specify')),
        section('Prompts', f'Dossier des prompts : {STATE / "prompts"}',
                f'Index des prompts : {STATE / "prompts" / "INDEX.md"}'),
        '# Tests navigateurs extérieurs en mode headless\n\n'
        'La détection relève la version et le chemin des navigateurs.\n',
    ))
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


def current_model_version(path):
    from .action_version import markdown_version
    from .project_templates import DEVOPS_VERSION, read_template_source

    try:
        return markdown_version(read_template_source(path)) == DEVOPS_VERSION
    except (OSError, ValueError):
        return False


def regenerate(now=None, *, automatic=False):
    from .database_instances import devops_inventory
    from .paths import atomic_json, config, read_json
    from .projects import project_accounts, project_values
    from .project_templates import (
        DEVOPS, catalogue_lock, generated_devops_path, publish_catalogue, template_revision,
    )

    path = generated_devops_path()
    with catalogue_lock('.devops-generation.lock'):
        now = now or datetime.now(timezone.utc)
        schedule = path.with_name('devops-generation.json')
        data = read_json(schedule, {})
        data = data if isinstance(data, dict) else {}
        inventory = devops_inventory()
        inventory_digest = sha256(json.dumps(inventory, ensure_ascii=False).encode('utf-8')).hexdigest()
        previous_digest = data.get('database_inventory', sha256(b'[]').hexdigest())
        if automatic and inventory_digest == previous_digest and path.is_file() and current_model_version(path):
            try:
                due = datetime.fromisoformat(data.get('next', ''))
            except (TypeError, ValueError):
                due = now
            if due.tzinfo is not None and now < due <= now + timedelta(days=1):
                return None
        values = project_values(config())
        user, group = project_accounts(values)
        content = render(values, user, group, now, database_inventory=inventory)
        with catalogue_lock():
            atomic_markdown(path, content)
            document = template_revision(DEVOPS)
            publish_catalogue(DEVOPS, document)
        if automatic:
            next_due = now + timedelta(seconds=random.SystemRandom().randint(12 * 3600, 24 * 3600))
            data['next'] = next_due.isoformat()
        atomic_json(schedule, {**data, 'database_inventory': inventory_digest})
        return document


PROJECT_COPY_FILES = frozenset({
    'AGENTS.md', 'BUILD.md', 'CODING_RULES.md', 'DEVELOPMENT_MAP.md', 'DEVOPS.md',
    'PROJECT.md', 'README.md', 'TECHNICAL.md', '.gitignore',
})


def project_document_limit(filename):
    return 2 * 1024 * 1024 if filename in {'DEVELOPMENT_MAP.md', 'TECHNICAL.md'} else LIMIT


def read_project_document(directory, filename='DEVOPS.md', *, limit=LIMIT):
    fd = os.open(filename, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=directory)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > limit:
            raise ValueError('devops-project-file-invalid')
        content = stream.read(limit + 1)
        if len(content) > limit:
            raise ValueError('devops-project-file-invalid')
        return content, info


def copy_devops(root, content, expected=None, filename="DEVOPS.md"):
    if filename not in PROJECT_COPY_FILES:
        raise ValueError("project-template-filename-invalid")
    limit = project_document_limit(filename)
    if len(content) > limit or root.resolve(strict=True) != root:
        raise ValueError('devops-project-root-invalid')
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    temp_name = None
    try:
        if not os.path.samestat(root.stat(), os.fstat(directory)):
            raise OSError('devops-project-root-changed')
        try:
            previous, info = read_project_document(directory, filename, limit=limit)
        except FileNotFoundError:
            previous, info = None, None
        if expected is None and previous is not None:
            return False
        if expected is not None and (previous is None or sha256(previous).hexdigest() != expected):
            raise ValueError('devops-project-document-stale')
        name = '.cab-devops-' + os.urandom(8).hex()
        fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o640,
                     dir_fd=directory)
        temp_name = name
        with os.fdopen(fd, 'wb') as temporary:
            temporary.write(content)
            temporary.flush()
            if info is not None:
                staged = os.fstat(temporary.fileno())
                if (staged.st_uid, staged.st_gid) != (info.st_uid, info.st_gid):
                    os.fchown(temporary.fileno(), info.st_uid, info.st_gid)
                os.fchmod(temporary.fileno(), stat.S_IMODE(info.st_mode))
            os.fsync(temporary.fileno())
        if expected is None:
            try:
                os.link(temp_name, filename, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
            except FileExistsError:
                return False
        else:
            observed, observed_info = read_project_document(directory, filename, limit=limit)
            if not os.path.samestat(info, observed_info) or sha256(observed).hexdigest() != expected:
                raise ValueError('devops-project-document-stale')
            os.replace(temp_name, filename, src_dir_fd=directory, dst_dir_fd=directory)
            temp_name = None
        os.fsync(directory)
        return True
    finally:
        try:
            if temp_name is not None:
                os.unlink(temp_name, dir_fd=directory)
        finally:
            os.close(directory)


PROJECT_MARKER = re.compile(
    r'^<!-- cab-devops-reference: (full|inventory) ([a-f0-9]{64}) ([a-f0-9]{64}) -->\n'
    r'(.*?)^<!-- cab-devops-end -->$', re.MULTILINE | re.DOTALL,
)
PROJECT_REF_PREFIX = '<!-- cab-devops-reference:'
PROJECT_REF_END = '<!-- cab-devops-end -->'


def model_snapshot():
    from .project_templates import generated_devops_path, read_template_source

    content = read_template_source(generated_devops_path())
    return content, sha256(content.encode('utf-8')).hexdigest()


def project_file(project):
    from .project_templates import read_template_source
    root = Path(project.root)
    if root.resolve(strict=True) != root:
        raise ValueError('devops-project-root-invalid')
    try:
        return read_template_source(root / 'DEVOPS.md')
    except FileNotFoundError:
        return None


def project_report_marker(content):
    """Lire le bloc CAB uniquement si ses délimiteurs et son empreinte concordent."""
    if content is None:
        return None
    marker = PROJECT_MARKER.search(content)
    count = int(marker is not None)
    if (content.count(PROJECT_REF_PREFIX) != count or content.count(PROJECT_REF_END) != count
            or marker and sha256(marker[4].encode('utf-8')).hexdigest() != marker[3]):
        raise ValueError('devops-project-document-conflict')
    return marker


def has_legacy_compilation_title(marker):
    return marker is not None and LEGACY_COMPILATION_TITLE in marker[4].splitlines()


def project_report_heading():
    from .project_templates import DEVOPS_VERSION

    return f'# DEVOPS.md\nVersion : {DEVOPS_VERSION}\n\n'


def has_current_project_layout(content, marker):
    return (marker is not None and marker[1] == 'full'
            and not has_legacy_compilation_title(marker)
            and content[:marker.start()] == project_report_heading()
            and content[marker.end():] == '\n')


def project_devops_info(project):
    content = project_file(project)
    try:
        _, current = model_snapshot()
    except FileNotFoundError:
        current = None
    reference = None
    try:
        marker = project_report_marker(content)
    except ValueError:
        status = 'modified'
    else:
        if content is None:
            status = 'missing'
        elif marker is None:
            status = 'untracked'
        else:
            reference = marker[2]
            if current is None:
                status = 'model-unavailable'
            elif not has_current_project_layout(content, marker):
                status = 'legacy-layout'
            else:
                status = 'current' if current == reference else 'stale'
    return {'content': content, 'sha256': sha256(content.encode('utf-8')).hexdigest() if content is not None else None,
            'reference_sha256': reference, 'model_sha256': current, 'status': status}


def project_group_id(project):
    if project.owner_gid is not None:
        return project.owner_gid
    import pwd

    try:
        return pwd.getpwuid(project.owner_uid).pw_gid
    except KeyError as error:
        raise PermissionError('devops-project-owner-unavailable') from error


def write_project_document(project, content, expected=None, filename="DEVOPS.md"):
    root = Path(project.root)
    raw = content.encode('utf-8')
    uid, gid = project.owner_uid, project_group_id(project)
    if (uid, gid) == (os.geteuid(), os.getegid()):
        return copy_devops(root, raw, expected, filename)
    result = subprocess.run(
        [sys.executable, '-I', '-B', str(Path(__file__)), '--copy-devops', str(root), expected or '-', filename],
        input=raw, capture_output=True, timeout=15, **identity(uid, gid),
    )
    if result.returncode == 4:
        raise ValueError('devops-project-document-stale')
    if result.returncode not in (0, 3):
        raise OSError('devops-project-copy-failed')
    return result.returncode == 0


def managed_block(kind, model_sha, body):
    body = body.rstrip() + '\n'
    own_sha = sha256(body.encode('utf-8')).hexdigest()
    return f'<!-- cab-devops-reference: {kind} {model_sha} {own_sha} -->\n{body}<!-- cab-devops-end -->'


def project_inventory(project, base, env):
    from .devops_probes import project_postgresql
    from .devops_settings import LXC_KEYS, has_postgresql, settings
    from .paths import config
    from .projects import project_values
    import grp
    import pwd

    values = project_values(config())
    try:
        user, group = pwd.getpwuid(project.owner_uid), grp.getgrgid(project_group_id(project))
    except KeyError as error:
        raise PermissionError('devops-project-owner-unavailable') from error
    tools, options = tool_options(values, user, group)
    js, python, compilation = collect_inventories(Path(project.root), tools / 'python/current/bin/python3', options)
    dependencies = '### Dépendances du projet\n\n' + python
    compilation = compilation.removeprefix(LEGACY_COMPILATION_TITLE + '\n\n')
    compilers = '### Outils de compilation\n\n' + compilation
    specialized = base.replace(JAVASCRIPT_SOURCES, js).replace(PYTHON_SOURCES, dependencies).replace(COMPILATION_SOURCES, compilers)
    postgres = None
    if has_postgresql(env):
        version, address = project_postgresql(env, options)
        provenance = ('Les variables PostgreSQL sont chargées depuis project.env.'
                      if env.get('PG_HOST') else 'Paramètres PostgreSQL de test absents dans project.env.')
        postgres = postgres_section(version, address, provenance)
        specialized = re.sub(r'^## PostgreSQL Serveur\n.*?(?=^#|\Z)', lambda _: postgres + '\n',
                             specialized, count=1, flags=re.MULTILINE | re.DOTALL)
    defaults = settings()['values']
    if all(env.get(key) for key in LXC_KEYS):
        if all(env[key] == defaults.get(key) for key in LXC_KEYS):
            specialized = specialized.replace(
                'Paramètres LXC : Administration → DevOps.',
                'Les variables LXC sont chargées depuis project.env. Résultat du banc commun déclaré.')
        else:
            replacement = lxc_section('Environnement Debian non vérifié', 'Indisponible (banc différent de celui déclaré)',
                                      'Les variables LXC sont chargées depuis project.env.')
            specialized = re.sub(r'^## Conteneur LXC\n.*?(?=^#|\Z)', lambda _: replacement + '\n',
                                 specialized, count=1, flags=re.MULTILINE | re.DOTALL)
    specialized = specialized.replace('Généré automatiquement par CAB.', 'Relevé de projet généré par CAB.', 1)
    return specialized


def project_report_content(specialized, reference):
    heading = project_report_heading()
    if not specialized.startswith(heading):
        raise ValueError('devops-model-version-unavailable')
    return heading + managed_block('full', reference, specialized[len(heading):]) + '\n'


def generate_project_report(project, base, reference, defaults=None):
    """Enrichir l’instantané générique avec les observations du projet."""
    from .devops_settings import project_test_settings

    env = project_test_settings(project, defaults)
    return project_report_content(project_inventory(project, base, env), reference)


def refresh_project_devops(project, defaults=None, *, expected=None, regenerate=False):
    from .core.commands import Refused
    from .devops_settings import project_test_settings
    from .project_templates import catalogue_lock

    with catalogue_lock('.devops-projects.lock'):
        content = project_file(project)
        if regenerate:
            current = sha256(content.encode('utf-8')).hexdigest() if content is not None else None
            if current != expected:
                raise Refused('devops-project-document-conflict', 409)
        elif content is not None:
            if defaults != {}:
                project_test_settings(project, defaults)
            return False
        base, reference = model_snapshot()
        updated = generate_project_report(project, base, reference, defaults)
        try:
            result = write_project_document(project, updated, expected)
        except ValueError as error:
            raise Refused('devops-project-document-conflict', 409) from error
        if regenerate and not result:
            raise Refused('devops-project-document-conflict', 409)
        return project_devops_info(project) if regenerate else result


def ensure_project_devops(project, defaults=None):
    from .core.commands import Refused

    try:
        return refresh_project_devops(project, defaults)
    except FileNotFoundError:
        return False
    except (OSError, ValueError, Refused, subprocess.TimeoutExpired) as error:
        LOG.warning('Actualisation DEVOPS du projet indisponible', extra={'code': type(error).__name__})
        return False


def refresh():
    from django.db import close_old_connections
    from .core.models import Project

    close_old_connections()
    try:
        regenerate(automatic=True)
        from .devops_settings import settings
        defaults = settings()['values']
        for project in Project.objects.filter(creation_state='READY').iterator():
            ensure_project_devops(project, defaults)
    finally:
        close_old_connections()


def _main():
    if len(sys.argv) not in (3, 4, 5) or sys.argv[1] != '--copy-devops':
        return 2
    expected = sys.argv[3] if len(sys.argv) >= 4 and sys.argv[3] != '-' else None
    filename = sys.argv[4] if len(sys.argv) == 5 else 'DEVOPS.md'
    limit = project_document_limit(filename)
    content = sys.stdin.buffer.read(limit + 1)
    if len(content) > limit:
        return 2
    try:
        return 0 if copy_devops(Path(sys.argv[2]), content, expected, filename) else 3
    except ValueError:
        return 4


if __name__ == '__main__':
    sys.exit(_main())
