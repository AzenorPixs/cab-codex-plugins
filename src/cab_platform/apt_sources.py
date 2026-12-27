"""Observation and controlled administration of Debian APT sources."""

from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import os
from pathlib import Path
import platform
import re
import shlex
import subprocess
import tempfile
from urllib.parse import urlsplit


APT = Path('/etc/apt')
LISTS = Path('/var/lib/apt/lists')
GET = '/usr/bin/apt-get'
CACHE = '/usr/bin/apt-cache'
GPG = '/usr/bin/gpg'
CURL = '/usr/bin/curl'
APT_HELPER = '/usr/lib/apt/apt-helper'
TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9._+/-]*')
FINGERPRINT = re.compile(r'(?:[0-9A-F]{40}|[0-9A-F]{64})')
KEY_LIMIT = 1024 * 1024
OPENAI = 'https://persistent.oaistatic.com/codex-app-prod/linux/deb'
KUBERNETES_PUBLIC = 'https://pkgs.k8s.io/core:/stable:/v1.38/deb'
KUBERNETES = 'https://prod-cdn.packages.k8s.io/repositories/isv:/kubernetes:/core:/stable:/v1.38/deb'
CADDY = 'https://dl.cloudsmith.io/public/caddy/stable/deb/debian'
NODESOURCE = 'https://deb.nodesource.com'
MARIADB = 'https://mirrors.ircam.fr/pub/mariadb/repo/11.8/debian'
CLAUDE_CODE = 'https://downloads.claude.ai/claude-code/apt/stable'
NODE_BRANCHES = (22, 24, 26)
INDEPENDENT_SOURCES = (
    ('Kubernetes 1.38', KUBERNETES, '/', '', '', KUBERNETES + '/Release.key'),
    ('Caddy', CADDY, 'any-version', 'main', '', 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key'),
    ('Claude Code', CLAUDE_CODE, 'stable', 'main', '', 'https://downloads.claude.ai/keys/claude-code.asc'),
    ('CrowdSec', 'http://packagecloud.io/crowdsec/crowdsec/any', 'any', 'main', '',
     'https://packagecloud.io/crowdsec/crowdsec/gpgkey'),
    ('Docker', 'https://download.docker.com/linux/debian', 'trixie', 'stable', '',
     'https://download.docker.com/linux/debian/gpg'),
    ('LemonLDAP', 'https://lemonldap-ng.org/deb', '2.0', 'main', 'amd64',
     'https://lemonldap-ng.org/lemonldap-debian-packages-pub.gpg'),
    ('NVIDIA CUDA', 'https://developer.download.nvidia.com/compute/cuda/repos/debian13/x86_64', '/', '', 'amd64',
     'https://developer.download.nvidia.com/compute/cuda/repos/debian13/x86_64/8793F200.pub'),
    ('NVIDIA Container Toolkit', 'https://nvidia.github.io/libnvidia-container/stable/deb/amd64', '/', '', 'amd64',
     'https://nvidia.github.io/libnvidia-container/gpgkey'),
    ('VS Code', 'https://packages.microsoft.com/repos/code', 'stable', 'main', 'amd64',
     'https://packages.microsoft.com/keys/microsoft.asc'),
    ('Wazuh', 'https://packages.wazuh.com/4.x/apt', 'stable', 'main', 'amd64',
     'https://packages.wazuh.com/key/GPG-KEY-WAZUH'),
    ('OpenAI', OPENAI, 'stable', 'main', '', ''),
)
TRUSTED_KEYS = {
    'deb.debian.org': '/usr/share/keyrings/debian-archive-keyring.gpg',
    'security.debian.org': '/usr/share/keyrings/debian-archive-keyring.gpg',
    'www.deb-multimedia.org': '/usr/share/keyrings/deb-multimedia-keyring.pgp',
    'deb-multimedia.org': '/usr/share/keyrings/deb-multimedia-keyring.pgp',
    'persistent.oaistatic.com': '/usr/share/keyrings/chatgpt-archive-keyring.gpg',
}


DEBIAN_SUITES = ('trixie', 'forky')
RELEASE_REPOSITORIES = {
    ('repo.mongodb.org', '/apt/debian'): 'mongodb',
    ('repo.mongodb.com', '/apt/debian'): 'mongodb',
    ('download.proxmox.com', '/debian/pve'): 'direct',
    ('enterprise.proxmox.com', '/debian/pve'): 'direct',
    ('pkgs.tailscale.com', '/stable/debian'): 'direct',
    ('pkgs.tailscale.com', '/unstable/debian'): 'direct',
    ('www.deb-multimedia.org', ''): 'direct',
    ('deb-multimedia.org', ''): 'direct',
    ('apt.postgresql.org', '/pub/repos/apt'): 'pgdg',
    ('packages.gitlab.com', '/runner/gitlab-runner/debian'): 'direct',
    ('packages.gitlab.com', '/gitlab/gitlab-ce/debian'): 'direct',
    ('packages.gitlab.com', '/gitlab/gitlab-ee/debian'): 'direct',
    ('mirrors.ircam.fr', '/pub/mariadb/repo/11.8/debian'): 'mariadb-11.8',
}


def debian_release() -> dict[str, str]:
    try:
        release = platform.freedesktop_os_release()
    except OSError:
        return {}
    return release if release.get('ID') == 'debian' else {}


def debian_codename(release: dict[str, str] | None = None) -> str | None:
    if release is None:
        release = debian_release()
    codename = release.get('VERSION_CODENAME')
    return codename if codename in DEBIAN_SUITES else None


def debian_archive_suites(codename: str) -> tuple[str, ...]:
    return codename, f'{codename}-updates', f'{codename}-backports', f'{codename}-security'


def release_family(uri: str) -> str | None:
    address = urlsplit(uri)
    host = address.hostname or ''
    path = address.path.rstrip('/')
    if host.endswith('.debian.org') and path in ('/debian', '/debian-security'):
        return 'debian'
    if host == 'packages.microsoft.com' and re.fullmatch(r'/debian/[0-9]+/prod', path):
        return 'microsoft'
    if host in ('deb.mariadb.org', 'mirror.mariadb.org', 'dlm.mariadb.com'):
        series = re.search(r'/(\d+\.\d+)/', path)
        if series and path.endswith('/debian'):
            return 'mariadb-' + series[1]
    return RELEASE_REPOSITORIES.get((host, path))


def source_matches_release(row: dict, codename: str | None) -> bool:
    uri, suite = row.get('uri', ''), row['suite']
    if urlsplit(uri).hostname in ('download.webmin.com', 'www.webmin.com', 'webmin.com') and suite == 'sarge':
        return False
    if not codename:
        return True
    family = release_family(uri)
    if family == 'debian':
        return suite in debian_archive_suites(codename)
    if family == 'mongodb':
        return suite.partition('/')[0] == codename
    if family == 'pgdg':
        return suite == f'{codename}-pgdg'
    if family == 'microsoft':
        version = {'trixie': '13', 'forky': '14'}[codename]
        return suite == codename and urlsplit(uri).path.rstrip('/') == f'/debian/{version}/prod'
    if family and family.startswith('mariadb-'):
        return suite == codename
    return family != 'direct' or suite == codename


def predefined_sources(codename: str | None, debian_version: str = ''):
    independent = INDEPENDENT_SOURCES
    major = debian_version.partition('.')[0]
    architecture = {'x86_64': 'amd64', 'aarch64': 'arm64'}.get(platform.machine())
    if architecture and (codename or (major.isdecimal() and int(major) >= 13)):
        independent += tuple(
            (f'NodeSource {branch}.x', f'{NODESOURCE}/node_{branch}.x', 'nodistro', 'main',
             architecture, f'{NODESOURCE}/gpgkey/nodesource-repo.gpg.key')
            for branch in NODE_BRANCHES
        )
    if not codename:
        return independent
    base, updates, backports, security = debian_archive_suites(codename)
    sources = (
        ('Debian', 'http://deb.debian.org/debian', base, 'main contrib non-free non-free-firmware', '', ''),
        ('Debian Updates', 'http://deb.debian.org/debian', updates, 'main', '', ''),
        ('Debian Backports', 'http://deb.debian.org/debian', backports, 'main', '', ''),
        ('Debian Security', 'http://security.debian.org/debian-security', security, 'main', '', ''),
        ('Tailscale', 'https://pkgs.tailscale.com/stable/debian', codename, 'main', '',
         f'https://pkgs.tailscale.com/stable/debian/{codename}.noarmor.gpg'),
        ('Debian Multimedia', 'https://www.deb-multimedia.org', codename, 'main non-free', '', ''),
        ('PostgreSQL PGDG', 'https://apt.postgresql.org/pub/repos/apt', f'{codename}-pgdg', 'main', '',
         'https://www.postgresql.org/media/keys/ACCC4CF8.asc'),
        ('GitLab Runner', 'https://packages.gitlab.com/runner/gitlab-runner/debian', codename, 'main', '',
         'https://packages.gitlab.com/runner/gitlab-runner/gpgkey'),
    )
    if codename == 'trixie':
        sources += (
            ('Proxmox VE', 'http://download.proxmox.com/debian/pve', codename, 'pve-no-subscription', '',
             'https://enterprise.proxmox.com/debian/proxmox-release-trixie.gpg'),
            ('Microsoft Packages (.NET, PowerShell)', 'https://packages.microsoft.com/debian/13/prod',
             codename, 'main', '', 'https://packages.microsoft.com/keys/microsoft-2025.asc'),
            ('GitLab CE', 'https://packages.gitlab.com/gitlab/gitlab-ce/debian', codename, 'main', '',
             'https://packages.gitlab.com/gitlab/gitlab-ce/gpgkey'),
            ('GitLab EE', 'https://packages.gitlab.com/gitlab/gitlab-ee/debian', codename, 'main', '',
             'https://packages.gitlab.com/gitlab/gitlab-ee/gpgkey'),
            ('MariaDB Community 11.8', MARIADB, codename, 'main', '',
             'https://mariadb.org/mariadb_release_signing_key.asc'),
        )
        if platform.machine() == 'x86_64':
            sources += (('MongoDB 9.0', 'https://repo.mongodb.org/apt/debian', f'{codename}/mongodb-org/9.0',
                         'main', 'amd64', 'https://pgp.mongodb.com/server-9.asc'),)
    return independent + sources


def maintained_nodesource(uri: str) -> bool:
    address = urlsplit(uri)
    return address.hostname == 'deb.nodesource.com' and any(
        address.path.rstrip('/') == f'/node_{branch}.x' for branch in NODE_BRANCHES
    )


def release_source_key(uri: str, suite: str) -> tuple[str, str, str] | None:
    if maintained_nodesource(uri):
        return 'nodesource', urlsplit(uri).path.rstrip('/'), suite
    if uri in (KUBERNETES, KUBERNETES_PUBLIC):
        return 'kubernetes', '', suite
    family = release_family(uri)
    if family == 'debian' or (family and family.startswith('mariadb-')):
        return family, '', suite
    if family:
        address = urlsplit(uri)
        return address.hostname.removeprefix('www.'), address.path.rstrip('/'), suite
    return None


class AptError(RuntimeError):
    """Stable diagnostic with no command output or credentials."""


def run(argv, *, timeout=15, config=None):
    try:
        return subprocess.run(argv, check=True, capture_output=True, encoding='utf-8', timeout=timeout,
                              stdin=subprocess.DEVNULL, env={
                                  'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8', 'DEBIAN_FRONTEND': 'noninteractive',
                                  **({'APT_CONFIG': str(config)} if config else {}),
                              }).stdout
    except subprocess.TimeoutExpired as error:
        raise AptError('apt-timeout') from error
    except (OSError, UnicodeError, subprocess.CalledProcessError) as error:
        raise AptError('apt-command-failed') from error


def stamp(epoch):
    return datetime.fromtimestamp(int(epoch), timezone.utc).isoformat()


def url(value, *, key=False):
    if not isinstance(value, str) or not value or len(value) > 1024 or any(c.isspace() for c in value):
        raise AptError('apt-url-invalid')
    try:
        parsed = urlsplit(value)
        valid = (parsed.scheme in (('https',) if key else ('http', 'https', 'file'))
                 and (parsed.hostname or parsed.scheme == 'file' and parsed.path.startswith('/'))
                 and not (parsed.username or parsed.password or parsed.query or parsed.fragment))
    except ValueError as error:
        raise AptError('apt-url-invalid') from error
    if not valid or (not key and parsed.scheme == 'file' and parsed.netloc):
        raise AptError('apt-url-invalid')
    return value.rstrip('/') if not key else value


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def source_id(uri, suite):
    return digest(f'{uri.rstrip("/")} {suite}')[:24]


def paragraphs(text):
    return re.split(r'(?m)(\n[ \t]*\n(?:[ \t]*\n)*)', text)


def fields(text):
    result = {}
    current = None
    for line in text.splitlines():
        if line.startswith((' ', '\t')) and current:
            result[current] += '\n' + line
        elif line and not line.startswith('#'):
            key, separator, value = line.partition(':')
            current = key.lower() if separator else None
            if current:
                result[current] = value.strip()
    return result


def entries(raw, legacy):
    if not legacy:
        for index, block in enumerate(paragraphs(raw)[::2]):
            row = fields(block)
            if set(row.get('types', '').split()) & {'deb', 'deb-src'}:
                yield index, row
        return
    for index, line in enumerate(raw.splitlines(keepends=True)):
        value = line.strip()
        disabled = value.startswith('#')
        if disabled:
            value = value.removeprefix('#').strip()
        match = re.fullmatch(r'(deb(?:-src)?)\s+(?:\[([^]]*)\]\s+)?(\S+)\s+(\S+)(?:\s+(.*))?', value)
        if not match:
            continue
        kind, options, uri, suite, components = match.groups()
        try:
            settings = dict(x.split('=', 1) for x in shlex.split(options or '') if '=' in x)
        except ValueError:
            continue
        yield index, {'types': kind, 'uris': uri, 'suites': suite,
                      'components': (components or '').split('#', 1)[0].strip(),
                      'architectures': settings.get('arch', '').replace(',', ' '),
                      'signed-by': settings.get('signed-by', ''), 'enabled': 'no' if disabled else 'yes'}


def scan(root=APT):
    result = {}
    for path in [root / 'sources.list', *sorted((root / 'sources.list.d').glob('*.list')),
                 *sorted((root / 'sources.list.d').glob('*.sources'))]:
        if not path.is_file() or path.is_symlink() or path.stat().st_size > 256 * 1024:
            continue
        raw = path.read_text(encoding='utf-8', errors='replace')
        for index, entry in entries(raw, path.suffix == '.list'):
            uris = entry.get('uris', '').split()
            suites = entry.get('suites', '').split()
            seen = set()
            for uri in uris:
                try:
                    uri = url(uri)
                except AptError:
                    continue
                for suite in suites:
                    identifier = source_id(uri, suite)
                    if identifier in seen:
                        continue
                    seen.add(identifier)
                    active = entry.get('enabled', 'yes').lower() != 'no'
                    state = result.get(identifier)
                    reference = (path, index, digest(raw), len(uris) * len(suites))
                    if state:
                        state['active'] |= active
                        state['refs'].append(reference)
                        continue
                    hostname = urlsplit(uri).hostname
                    result[identifier] = {'id': identifier, 'name': entry.get('x-repolib-name') or hostname or uri,
                                          'uri': uri, 'suite': suite, 'active': active, 'refs': [reference],
                                          'components': entry.get('components', ''),
                                          'architectures': entry.get('architectures', ''),
                                          'signed_by': entry.get('signed-by', ''),
                                          'key_url': entry.get('x-cab-key-url', '')}
    release_sources = {}
    for row in result.values():
        release_key = release_source_key(row['uri'], row['suite'])
        if release_key:
            release_sources.setdefault(release_key, row['id'])
    release = debian_release()
    definitions = predefined_sources(debian_codename(release), release.get('VERSION_ID', ''))
    for name, uri, suite, components, arch, key_url in definitions:
        identifier = source_id(uri, suite)
        if identifier not in result:
            identifier = release_sources.get(release_source_key(uri, suite), identifier)
        if identifier in result:
            result[identifier].update(name=name, key_url=result[identifier]['key_url'] or key_url)
        else:
            result[identifier] = {'id': identifier, 'name': name, 'uri': uri, 'suite': suite, 'active': False,
                                  'refs': [], 'components': components, 'architectures': arch,
                                  'signed_by': TRUSTED_KEYS.get(urlsplit(uri).hostname, ''), 'key_url': key_url}
    return result


def index_targets():
    active = []
    for block in paragraphs(run([GET, 'indextargets', 'Created-By: Packages']))[::2]:
        props = fields(block)
        filename = Path(props.get('filename', ''))
        if filename.parent != LISTS or not filename.is_file() or filename.is_symlink():
            continue
        uri = props.get('repo-uri', '').rstrip('/')
        if uri:
            active.append((source_id(uri, props.get('release', '') or props.get('codename', '')), filename))
    return active


@lru_cache(maxsize=24)
def package_index(filename, mtime_ns, size):
    del mtime_ns, size
    text = run([APT_HELPER, 'cat-file', str(filename)], timeout=25)
    result = []
    for paragraph in text.split('\n\n'):
        values = {key: value for line in paragraph.splitlines()
                  if (key := line.partition(': ')[0]) in {'Package', 'Architecture', 'Version'}
                  and (value := line.partition(': ')[2])}
        if len(values) == 3:
            result.append(tuple(values[key] for key in ('Package', 'Architecture', 'Version')))
    return tuple(result)


def repository_packages(identifier, query, page):
    found = set()
    words = query.casefold().split()
    for repo, filename in index_targets():
        if repo == identifier:
            stat = filename.stat()
            found.update(item for item in package_index(filename, stat.st_mtime_ns, stat.st_size)
                         if all(word in ' '.join(item).casefold() for word in words))
    rows = sorted(found)
    page = max(1, min(page, (len(rows) + 9) // 10))
    return {'items': [{'package': name, 'architecture': arch, 'version': version}
                      for name, arch, version in rows[(page - 1) * 10:page * 10]],
            'total': len(rows), 'page': page}


def key_details(raw):
    with tempfile.TemporaryDirectory(prefix='cab-apt-key-') as name:
        home = Path(name)
        key = home / 'source.key'
        key.write_bytes(raw)
        output = run([GPG, '--batch', '--homedir', name, '--with-colons', '--show-keys', str(key)])
    result = []
    current = None
    for line in output.splitlines():
        parts = line.split(':')
        if parts[0] == 'pub' and len(parts) > 6:
            expiry = stamp(parts[6]) if parts[6] else None
            current = {'expires': expiry, 'usable': parts[1] not in {'e', 'r', 'd', 'i'}
                       and (expiry is None or expiry > datetime.now(timezone.utc).isoformat())}
        elif parts[0] == 'fpr' and len(parts) > 9 and current is not None:
            if FINGERPRINT.fullmatch(parts[9]):
                result.append({**current, 'fingerprint': parts[9]})
            current = None
    return result


@lru_cache(maxsize=48)
def file_keys(path, mtime_ns, size):
    del mtime_ns, size
    return key_details(path.read_bytes())


def installed_keys(row):
    signed = row['signed_by']
    if '-----BEGIN PGP PUBLIC KEY BLOCK-----' in signed:
        return key_details(signed.replace('\n .', '\n').replace('\n ', '\n').encode())
    result = []
    for value in signed.split():
        path = Path(value)
        if (any(path.is_relative_to(Path(folder)) for folder in
                ('/etc/apt/keyrings', '/usr/share/keyrings', '/etc/apt/trusted.gpg.d'))
                and path.is_file() and path.stat().st_size <= KEY_LIMIT):
            stat = path.stat()
            result.extend(file_keys(path, stat.st_mtime_ns, stat.st_size))
    return result


def public_source(row, state):
    result = {key: row[key] for key in ('id', 'name', 'uri', 'suite', 'active', 'components', 'architectures', 'key_url')}
    error = None
    try:
        keys = installed_keys(row)
    except (AptError, OSError, ValueError):
        keys = []
        error = 'apt-key-unavailable'
    result.update(keys=keys, configurable=len(row['refs']) <= 1, checked_at=state.get('checked_at'), operations=state.get('operations', []),
                  error=error or state.get('error'))
    return result


def catalogue_source(row: dict) -> bool:
    uri = row.get('uri', '')
    return (uri in (KUBERNETES, KUBERNETES_PUBLIC, CADDY, CLAUDE_CODE) or maintained_nodesource(uri)
            or release_family(uri) is not None)


def catalogue_repositories(observed):
    """Refresh release-specific rows for display without changing stored APT observations."""
    codename = debian_codename()
    visible = {row['id']: row for row in observed if source_matches_release(row, codename)}
    try:
        current = scan()
    except OSError:
        return sorted(visible.values(), key=lambda row: (row['name'].casefold(), row['suite']))
    rows = {identifier: row for identifier, row in visible.items() if not catalogue_source(row)}
    for identifier, row in current.items():
        if catalogue_source(row) and source_matches_release(row, codename):
            rows[identifier] = public_source(row, visible.get(identifier, {}))
    visible = rows
    return sorted(visible.values(), key=lambda row: (row['name'].casefold(), row['suite']))


def source_form(data):
    name = data.get('name', '').strip()
    if not name or len(name) > 120 or any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise AptError('apt-source-name-invalid')
    uri = url(data['uri'])
    if urlsplit(uri).scheme == 'file':
        raise AptError('apt-url-invalid')
    suite = data.get('suite', '').strip()
    components = data.get('components', '').split()
    architectures = data.get('architectures', '').split()
    if (suite != '/' and not TOKEN.fullmatch(suite)
            or any(not TOKEN.fullmatch(value) for value in [*components, *architectures])
            or bool(components) == suite.endswith('/')):
        raise AptError('apt-source-fields-invalid')
    key_url = url(data['key_url'], key=True) if data.get('key_url') else ''
    fingerprint = data.get('fingerprint', '').replace(' ', '').upper()
    if fingerprint and not FINGERPRINT.fullmatch(fingerprint):
        raise AptError('apt-key-invalid')
    return {'name': name, 'uri': uri, 'suite': suite, 'components': ' '.join(components),
            'architectures': ' '.join(architectures), 'key_url': key_url, 'fingerprint': fingerprint}


def source_text(values, key, *, enabled=True):
    lines = {'Types': 'deb', 'X-Repolib-Name': values['name'], 'URIs': values['uri'],
             'Suites': values['suite'], 'Components': values['components'],
             'Architectures': values['architectures'], 'Signed-By': key,
             'X-CAB-Key-URL': values.get('key_url', ''), 'Enabled': 'yes' if enabled else 'no'}
    return ''.join(f'{name}: {value}\n' for name, value in lines.items() if value)


def atomic_write(path, data, mode=0o644):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.cab-apt-', delete=False) as handle:
        temporary = Path(handle.name)
        try:
            os.fchmod(handle.fileno(), mode)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def validate_index(text, *, refresh=False):
    with tempfile.TemporaryDirectory(prefix='cab-apt-index-') as folder:
        root = Path(folder)
        root.chmod(0o755)
        config = root / 'validation.conf'
        config.write_text('Dir::Etc::parts "-";\nDir::Etc::main "-";\n', encoding='utf-8')
        source = root / 'selected.sources'
        source.write_text(text, encoding='utf-8')
        source.chmod(0o644)
        options = ['-o', f'Dir::Etc::sourcelist={source}', '-o', 'Dir::Etc::sourceparts=-',
                   '-o', 'APT::Get::List-Cleanup=false', '-o', 'APT::Update::Error-Mode=any',
                   '-o', 'Acquire::Retries=0', '-o', 'Acquire::AllowInsecureRepositories=false',
                   '-o', 'Acquire::https::AllowRedirect=false', '-o', 'Acquire::http::AllowRedirect=false']
        if not refresh:
            lists = root / 'lists'
            lists.mkdir(mode=0o755)
            options += ['-o', f'Dir::State::lists={lists}']
        run([GET, *options, 'update'], timeout=90, config=config)


def enabled_text(row, enabled):
    path, index, expected, count = row['refs'][0]
    if len(row['refs']) != 1 or path.is_symlink():
        raise AptError('apt-source-shared')
    before = path.read_text(encoding='utf-8')
    if digest(before) != expected:
        raise AptError('apt-source-changed')
    if path.suffix == '.list':
        lines = before.splitlines(keepends=True)
        line = lines[index]
        plain = line.lstrip().removeprefix('#').lstrip()
        lines[index] = plain if enabled else '# ' + plain
        return path, before, ''.join(lines)
    blocks = paragraphs(before)
    block = blocks[index * 2]
    if count > 1:
        row_fields = fields(block)
        groups = []
        for uri in row_fields['uris'].split():
            for suite in row_fields['suites'].split():
                selected = uri.rstrip('/') == row['uri'] and suite == row['suite']
                status = 'yes' if enabled else 'no'
                section = replace_field(replace_field(block, 'URIs', uri), 'Suites', suite)
                if selected:
                    section = replace_field(section, 'Enabled', status)
                groups.append(section.rstrip('\n'))
        blocks[index * 2] = '\n\n'.join(groups) + ('\n' if block.endswith('\n') else '')
    else:
        blocks[index * 2] = replace_field(block, 'Enabled', 'yes' if enabled else 'no')
    return path, before, ''.join(blocks)


def replace_field(block, name, value):
    expression = rf'(?im)^{re.escape(name)}:[^\n]*(?:\n[ \t][^\n]*)*'
    replacement = f'{name}: {value}'
    if re.search(expression, block):
        return re.sub(expression, lambda _: replacement, block, count=1)
    return block.rstrip('\n') + '\n' + replacement + ('\n' if block.endswith('\n') else '')


def key_material(values, existing):
    if not values['key_url']:
        current = existing.get('signed_by') if existing else TRUSTED_KEYS.get(urlsplit(values['uri']).hostname, '')
        if not current or not Path(current).is_absolute() or not Path(current).is_file():
            raise AptError('apt-key-required')
        return current, None
    with tempfile.TemporaryDirectory(prefix='cab-apt-key-') as name:
        download = Path(name) / 'repository.key'
        run([CURL, '-q', '--fail', '--silent', '--show-error', '--proto', '=https',
             '--max-time', '20', '--max-filesize', str(KEY_LIMIT), '--output', str(download), '--', values['key_url']],
            timeout=25)
        if download.stat().st_size > KEY_LIMIT:
            raise AptError('apt-key-invalid')
        raw = download.read_bytes()
    keys = [key for key in key_details(raw) if key['usable']]
    if len(keys) != 1 or values['fingerprint'] and keys[0]['fingerprint'] != values['fingerprint']:
        raise AptError('apt-key-invalid')
    extension = '.asc' if raw.lstrip().startswith(b'-----BEGIN PGP PUBLIC KEY BLOCK-----') else '.gpg'
    return str(APT / 'keyrings' / ('cab-' + digest(raw.hex())[:24] + extension)), raw


def write_source(action, row, values, *, root=APT):
    if action == 'deactivate':
        if row['refs']:
            path, before, changed = enabled_text(row, False)
            atomic_write(path, changed.encode(), path.stat().st_mode & 0o777)
        return
    if action == 'refresh':
        if not row['active']:
            raise AptError('apt-source-inactive')
        perform_refresh(row)
        return
    if action == 'activate' and row['refs']:
        path, before, changed = enabled_text(row, True)
        perform_refresh(row)
        if path.read_text(encoding='utf-8') != before:
            raise AptError('apt-source-changed')
        atomic_write(path, changed.encode(), path.stat().st_mode & 0o777)
        return

    active = action != 'edit' or row['active']
    key, material = key_material(values, row)
    identifier = source_id(values['uri'], values['suite'])
    target = root / 'sources.list.d' / ('cab-' + identifier + '.sources')
    previous = None
    if row and row['refs']:
        path, before, changed = enabled_text(row, False)
        if path == target:
            previous = (path, before, before)
        else:
            previous = (path, before, changed)
    if target.is_symlink() or (target.exists() and (not previous or previous[0] != target)):
        raise AptError('apt-source-changed')
    with tempfile.TemporaryDirectory(prefix='cab-apt-verify-') as name:
        verified_key = Path(key)
        if material is not None:
            Path(name).chmod(0o755)
            verified_key = Path(name) / Path(key).name
            verified_key.write_bytes(material)
            verified_key.chmod(0o644)
        validate_index(source_text(values, str(verified_key)))
    if previous and previous[0].read_text(encoding='utf-8') != previous[1]:
        raise AptError('apt-source-changed')
    key_path = Path(key)
    new_key = material is not None and not key_path.exists()
    if material is not None and key_path.exists() and (key_path.is_symlink() or key_path.read_bytes() != material):
        raise AptError('apt-key-invalid')
    prior_mode = previous[0].stat().st_mode & 0o777 if previous else 0o644
    if new_key:
        key_path.parent.mkdir(mode=0o755, exist_ok=True)
        atomic_write(key_path, material)
    try:
        if previous and previous[0] != target:
            atomic_write(previous[0], previous[2].encode(), prior_mode)
        atomic_write(target, source_text(values, key, enabled=active).encode())
        if active:
            validate_index(source_text(values, key), refresh=True)
    except (AptError, OSError):
        if not previous or previous[0] != target:
            target.unlink(missing_ok=True)
        if previous:
            atomic_write(previous[0], previous[1].encode(), prior_mode)
        if new_key:
            key_path.unlink(missing_ok=True)
        raise


def perform_refresh(row):
    signed = row['signed_by']
    if not signed:
        signed = TRUSTED_KEYS.get(urlsplit(row['uri']).hostname, '')
    if not signed or ('-----BEGIN' not in signed and not signed.startswith('/')):
        raise AptError('apt-key-required')
    validate_index(source_text(row, signed), refresh=True)
