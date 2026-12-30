"""Paramètres privés des bancs DEVOPS et provisionnement des projets."""

import base64
import ipaddress
import re
import shlex
from typing import NamedTuple
import uuid

from .core.commands import require
from .paths import STATE, atomic_json, read_json

LXC_KEYS = ('LXC_IP', 'LXC_USER', 'LXC_PASSWORD')
PG_KEYS = ('PG_HOST', 'PG_PORT', 'PG_DATABASE', 'PG_USERNAME', 'PG_PASSWORD')
SECRET_KEYS = frozenset({'LXC_PASSWORD'})
MASK = '__SECRET_CONSERVE__'
VARIABLE = re.compile(r'^\s*(?:export[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$')
HOST = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?')


class DevopsDatabase(NamedTuple):
    major: str
    instance: str
    port: str
    database: str
    version: str
    host: str
    oid: int | None = None

    @property
    def keys(self):
        suffix = '_'.join(re.sub(r'[^A-Z0-9_]', '_', part.upper())
                          for part in (self.instance, self.database))
        return tuple(f'{prefix}_{suffix}' for prefix in PG_KEYS)


def database_variable_groups(inventory):
    groups = {}
    for entry in inventory:
        keys = entry.keys
        if keys in groups:
            raise ValueError('devops-postgresql-variable-collision')
        groups[keys] = entry
    return groups


def settings_path():
    return STATE / 'devops-settings.json'


def settings():
    record = read_json(settings_path(), {'revision': 'initial', 'values': {}})
    return record


def settings_view():
    record = settings()
    return {'revision': record['revision'], 'configuration': {
        key: MASK if key in SECRET_KEYS and value else value
        for key, value in record['values'].items() if key in LXC_KEYS
    }, 'secret_placeholder': MASK}


def valid_endpoint(value):
    try:
        ipaddress.ip_address(value)
    except ValueError:
        return bool(HOST.fullmatch(value))
    return True


def valid_setting(key, value):
    if not isinstance(value, str) or len(value) > 1024 or any(c in value for c in '\r\n\0'):
        return False
    if not value:
        return True
    if key == 'LXC_IP':
        return valid_endpoint(value)
    if key == 'LXC_USER':
        return bool(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,126}', value))
    return key in SECRET_KEYS


def save_settings(revision, changes):
    from .administration import configuration_lock

    require(set(changes) <= set(LXC_KEYS), 'devops-settings-fields-invalid', 400)
    with configuration_lock():
        record = settings()
        require(record['revision'] == revision, 'configuration-revision-stale')
        values = dict(record['values'])
        for key, value in changes.items():
            if key in SECRET_KEYS and value == MASK:
                continue
            require(valid_setting(key, value), 'devops-setting-invalid', 400)
            if value:
                values[key] = value
            else:
                values.pop(key, None)
        if values != record['values']:
            atomic_json(settings_path(), {'revision': uuid.uuid4().hex, 'values': values})
        return settings_view()


def project_env_values(content, database_keys=()):
    """Lire les affectations utiles, sans charger ni interpréter project.env."""
    keys = {*LXC_KEYS, *database_keys, 'PROJECT_DB'}
    values = {}
    seen = set()
    for line in content.decode('utf-8').splitlines():
        match = VARIABLE.fullmatch(line)
        if not match or match[1] not in keys:
            continue
        key = match[1]
        if key in seen:
            raise ValueError('devops-project-env-ambiguous')
        seen.add(key)
        literal = match[2].strip()
        if key == 'PROJECT_DB' and not literal.startswith(("'", '"')):
            parsed = [literal.split(' #', 1)[0].strip()] if literal else []
        else:
            parsed = shlex.split(literal, comments=True, posix=True)
        if len(parsed) > 1:
            raise ValueError('devops-project-env-invalid')
        values[key] = parsed[0] if parsed else ''
    return values


def has_postgresql(project_values):
    return any(item.strip().casefold() == 'postgresql'
               for item in project_values.get('PROJECT_DB', '').split(','))


def missing_defaults(existing, defaults):
    compatible = all(defaults.get(key) and existing.get(key, defaults[key]) == defaults[key]
                     for key in ('LXC_IP', 'LXC_USER'))
    return {key: defaults[key] for key in LXC_KEYS
            if key not in existing and defaults.get(key) and (key not in SECRET_KEYS or compatible)}


def postgresql_updates(existing, groups):
    from .database_instances import devops_credentials

    additions = {}
    for keys, entry in groups.items():
        host_key, port_key, database_key, username_key, password_key = keys
        destination = {host_key: entry.host, port_key: entry.port, database_key: entry.database}
        for key, value in destination.items():
            if key not in existing:
                additions[key] = value
        credentials_needed = not existing.get(username_key) or not existing.get(password_key)
        same_destination = all(existing.get(key, value) == value for key, value in destination.items())
        if not (credentials_needed and same_destination):
            continue
        username, password = devops_credentials(entry)
        if existing.get(username_key) and existing[username_key] != username:
            continue
        for key, value in ((username_key, username), (password_key, password)):
            if not existing.get(key) and (value or key not in existing):
                additions[key] = value
    return additions


def env_assignments(values):
    return ''.join(f'{key}={shlex.quote(value)}\n' for key, value in values.items()).encode('utf-8')


def append_assignments(raw, values):
    newline = b'\n' if raw and not raw.endswith(b'\n') else b''
    return raw + newline + env_assignments(values)


def postgresql_section(raw, keys, additions):
    header = b'# PostgreSQL de tests'
    legacy_header = b'# PostgreSQL'
    lines = []
    grouped = {}
    heading = legacy_index = None
    for line in raw.splitlines(keepends=True):
        match = VARIABLE.fullmatch(line.decode('utf-8').rstrip('\r\n'))
        key = match[1] if match else None
        if key in keys:
            grouped[key] = line if line.endswith(b'\n') else line + b'\n'
            if heading is not None and lines[heading].strip() == legacy_header:
                legacy_index = heading
        else:
            if line.lstrip().startswith(b'# '):
                heading = len(lines)
            lines.append(line)
    grouped.update({key: env_assignments({key: value}) for key, value in additions.items()})
    if not grouped:
        return raw
    block = b''.join(grouped.values())
    index = next((i for i, line in enumerate(lines) if line.strip() == header), legacy_index)
    if index is not None:
        lines[index] = header + b'\n'
        if index and lines[index - 1].strip():
            lines.insert(index, b'\n')
            index += 1
        lines.insert(index + 1, block)
        return b''.join(lines)
    content = b''.join(lines)
    if content and not content.endswith(b'\n'):
        content += b'\n'
    separator = b'\n' if lines and lines[-1].strip() else b''
    return content + separator + header + b'\n' + block


def project_test_settings(project, defaults=None):
    """Provisionner les valeurs manquantes sous l’identité du projet et retourner l’état effectif."""
    from .forge_settings import file_operation

    source = file_operation(project, {'op': 'env-read', 'allow_missing': True})
    if source['digest'] == 'missing':
        return {}
    raw = base64.b64decode(source['content'], validate=True)
    values = project_env_values(raw)
    additions = missing_defaults(values, settings()['values'] if defaults is None else defaults)
    postgresql = {}
    database_keys = set()
    if has_postgresql(values):
        from .database_instances import devops_inventory

        groups = database_variable_groups(devops_inventory())
        database_keys = {key for keys in groups for key in keys}
        values = project_env_values(raw, database_keys)
        postgresql = postgresql_updates(values, groups)
    content = append_assignments(raw, additions) if additions else raw
    if database_keys:
        content = postgresql_section(content, database_keys, postgresql)
    if content == raw:
        return values
    file_operation(project, {
        'op': 'env-write', 'digest': source['digest'],
        'content': base64.b64encode(content).decode(),
    })
    return {**values, **additions, **postgresql}
