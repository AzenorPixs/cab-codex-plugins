"""Paramètres privés des bancs DEVOPS et provisionnement des projets."""

import base64
import ipaddress
import re
import shlex
import uuid

from .core.commands import require
from .paths import STATE, atomic_json, read_json

LXC_KEYS = ('LXC_IP', 'LXC_USER', 'LXC_PASSWORD')
PG_KEYS = ('PG_HOST', 'PG_PORT', 'PG_DATABASE', 'PG_USERNAME', 'PG_PASSWORD')
DEVOPS_KEYS = (*LXC_KEYS, *PG_KEYS)
SECRET_KEYS = frozenset({'LXC_PASSWORD', 'PG_PASSWORD'})
MASK = '__SECRET_CONSERVE__'
VARIABLE = re.compile(r'^\s*(?:export[ \t]+)?([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)$')
HOST = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?')


def settings_path():
    return STATE / 'devops-settings.json'


def settings():
    record = read_json(settings_path(), {'revision': 'initial', 'values': {}})
    return record


def settings_view():
    record = settings()
    return {'revision': record['revision'], 'configuration': {
        key: MASK if key in SECRET_KEYS and value else value
        for key, value in record['values'].items()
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
    if key in ('LXC_IP', 'PG_HOST'):
        return valid_endpoint(value)
    if key == 'PG_PORT':
        return bool(re.fullmatch(r'[0-9]{1,5}', value)) and 0 < int(value) <= 65535
    if key in ('LXC_USER', 'PG_USERNAME', 'PG_DATABASE'):
        return bool(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,126}', value))
    return key in SECRET_KEYS


def save_settings(revision, changes):
    from .administration import configuration_lock

    require(set(changes) <= set(DEVOPS_KEYS), 'devops-settings-fields-invalid', 400)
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


def project_env_values(content):
    """Lire les affectations utiles, sans charger ni interpréter project.env."""
    keys = {*DEVOPS_KEYS, 'PROJECT_DB'}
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
    additions = {}
    groups = [LXC_KEYS]
    if has_postgresql(existing):
        groups.append(PG_KEYS)
    for group in groups:
        destination_keys = tuple(key for key in group if key not in SECRET_KEYS)
        compatible = all(
            (key == 'PG_PORT' or defaults.get(key))
            and existing.get(key, defaults.get(key)) == defaults.get(key)
            for key in destination_keys
        )
        for key in group:
            value = defaults.get(key)
            if key not in existing and value and (key not in SECRET_KEYS or compatible):
                additions[key] = value
    return additions


def project_test_settings(project, defaults=None):
    """Provisionner les valeurs manquantes sous l’identité du projet et retourner l’état effectif."""
    from .forge_settings import file_operation

    source = file_operation(project, {'op': 'env-read', 'allow_missing': True})
    if source['digest'] == 'missing':
        return {}
    raw = base64.b64decode(source['content'], validate=True)
    values = project_env_values(raw)
    additions = missing_defaults(values, settings()['values'] if defaults is None else defaults)
    if not additions:
        return values
    newline = b'' if not raw or raw.endswith(b'\n') else b'\n'
    rendered = '\n'.join(f'{key}={shlex.quote(value)}' for key, value in additions.items())
    content = raw + newline + (rendered + '\n').encode()
    file_operation(project, {
        'op': 'env-write', 'digest': source['digest'],
        'content': base64.b64encode(content).decode(),
    })
    return {**values, **additions}
