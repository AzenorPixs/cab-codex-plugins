"""Prévol et création contrôlée des dépôts de forge d'un projet."""
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
from urllib.parse import quote, urlsplit
from uuid import uuid4

import httpx
from django.db import connection, transaction
from django.utils import timezone

from .core.commands import Refused, require
from .core.models import Event, Project
from .forge_repository import FORGES, configured, get_json, identity
from .forge_settings import crypt, forge_client
from .forge_version import base_for

PENDING = {'RUNNING', 'UNKNOWN'}
ACCESS_ERRORS = (httpx.HTTPError, Refused, OSError, UnicodeError, ValueError, KeyError, TypeError)


@dataclass(frozen=True)
class Target:
    forge: str
    api: str
    owner: str
    name: str
    branch: str

    @property
    def path(self):
        return f'{self.owner}/{self.name}'

    @property
    def endpoint(self):
        if self.forge == 'GITLAB':
            return self.api + '/projects/' + quote(self.path, safe='')
        return self.api + '/repos/' + quote(self.owner, safe='') + '/' + quote(self.name, safe='')


def target(project, values, forge):
    require(forge in FORGES and configured(project, values, forge),
            'forge-push-configuration-missing', 409)
    prefix = 'REMOTE_' + forge + '_'
    owner, name, branch = (values.get(prefix + key, '') for key in ('OWNER', 'REPOSITORY', 'BRANCH'))
    path = owner.split('/') + [name] if isinstance(owner, str) else []
    require(all(isinstance(part, str) and part not in ('', '.', '..') for part in path)
            and bool(path) and '/' not in name and (forge == 'GITLAB' or '/' not in owner),
            'forge-bootstrap-namespace-invalid', 409)
    base = base_for(values, forge)
    if forge == 'GITHUB':
        parts = urlsplit(base)
        public = parts.hostname == 'github.com' and parts.port in (None, 443) and parts.path in ('', '/')
        api = 'https://api.github.com' if public else base + '/api/v3'
    else:
        api = base + ('/api/v4' if forge == 'GITLAB' else '/api/v1')
    return Target(forge, api, owner, name, branch)


@contextmanager
def client_for(project, dest):
    encrypted = project.configuration['forge_tokens_tpm'][dest.forge]
    token = crypt(project, dest.forge, encrypted.encode(), True).decode()
    require(bool(token) and not any(char in token for char in '\r\n\0'),
            'forge-push-credentials-invalid', 409)
    headers = {'Accept': 'application/json', 'User-Agent': 'CAB-forge-repository'}
    if dest.forge == 'GITLAB':
        headers['PRIVATE-TOKEN'] = token
    else:
        headers['Authorization'] = ('token ' if dest.forge == 'FORGEJO' else 'Bearer ') + token
    with forge_client(project=project, forge=dest.forge, timeout=8, headers=headers) as client:
        yield client


def same_name(left, right):
    return isinstance(left, str) and left.casefold() == right.casefold()


def repository(info, dest):
    if not isinstance(info, dict):
        return None
    path = info.get('path_with_namespace' if dest.forge == 'GITLAB' else 'full_name')
    identifier = info.get('id')
    if not same_name(path, dest.path) or type(identifier) is not int or identifier <= 0:
        return None
    visibility = info.get('visibility')
    if dest.forge != 'GITLAB' and visibility is None and type(info.get('private')) is bool:
        visibility = 'private' if info['private'] else 'public'
    if visibility not in ('private', 'public', 'internal'):
        return None
    return {'state': 'present', 'repository_id': identifier, 'visibility': visibility}


def namespace_for_creation(client, dest, headers):
    """Return a creation endpoint only with a positive private-namespace proof."""
    def read(path):
        value, _ = get_json(client, dest.api + path)
        require(isinstance(value, dict), 'forge-bootstrap-namespace-invalid', 409)
        return value

    user = read('/user')
    owner = quote(dest.owner, safe='')
    if dest.forge == 'GITHUB':
        scopes = set(headers.get('x-oauth-scopes', '').replace(',', ' ').split())
        if 'repo' not in scopes:
            return None
        if same_name(user.get('login'), dest.owner):
            return dest.api + '/user/repos', {}
        membership = read('/user/memberships/orgs/' + owner)
        org = membership.get('organization') or {}
        if membership.get('state') == 'active' and membership.get('role') == 'admin' and same_name(org.get('login'), dest.owner):
            return dest.api + '/orgs/' + owner + '/repos', {}
        return None
    if dest.forge == 'FORGEJO':
        # An authorized read of the owner's private settings is required as well
        # as an unfiltered repository token.
        scopes = set(headers.get('x-oauth-scopes', '').replace(',', ' ').split())
        if 'all' not in scopes:
            # GET /user excludes repository-restricted tokens. Seeing a private
            # repository additionally excludes public-only tokens.
            accessible, _ = get_json(client, dest.api + '/user/repos', params={'limit': 50})
            if not isinstance(accessible, list) or not any(
                    isinstance(item, dict) and item.get('private') is True for item in accessible):
                return None
        if same_name(user.get('login'), dest.owner):
            return dest.api + '/user/repos', {}
        permission = read('/users/' + quote(user['login'], safe='') + '/orgs/' + owner + '/permissions')
        if permission.get('is_owner') is True:
            return dest.api + '/orgs/' + owner + '/repos', {}
        return None

    token = read('/personal_access_tokens/self')
    if token.get('active') is not True or 'api' not in (token.get('scopes') or []):
        return None
    namespace = read('/namespaces/' + owner)
    namespace_id = namespace.get('id')
    if not same_name(namespace.get('full_path'), dest.owner) or type(namespace_id) is not int:
        return None
    if namespace.get('kind') == 'user' and same_name(user.get('username'), dest.owner):
        return dest.api + '/projects', {'namespace_id': namespace_id}
    if namespace.get('kind') == 'group' and type(user.get('id')) is int:
        member = read(f'/groups/{namespace_id}/members/all/{user["id"]}')
        if member.get('id') == user['id'] and member.get('access_level') == 50:
            return dest.api + '/projects', {'namespace_id': namespace_id}
    return None


def inspect_remote(client, dest):
    try:
        info, _ = get_json(client, dest.endpoint)
    except httpx.HTTPStatusError as error:
        status = error.response.status_code
        if status != 404:
            return {'state': 'unknown', 'diagnostic': 'rights' if status in (401, 403) else 'transport'}
        headers = dict(error.response.headers)
        try:
            namespace = namespace_for_creation(client, dest, headers)
        except ACCESS_ERRORS:
            namespace = None
        if namespace is None:
            return {'state': 'unknown', 'diagnostic': 'namespace-or-rights'}
        endpoint, namespace_arguments = namespace
        return {'state': 'absent', 'creation_endpoint': endpoint, 'namespace_arguments': namespace_arguments}
    return repository(info, dest) or {'state': 'unknown', 'diagnostic': 'identity'}


def observe(project, values, forge):
    try:
        dest = target(project, values, forge)
        with client_for(project, dest) as client:
            return inspect_remote(client, dest)
    except ACCESS_ERRORS:
        return {'state': 'unknown', 'diagnostic': 'namespace-or-rights'}


def all_refs(project, forge, owner, group, options, env, url, *, repository=True):
    from .forge_push import OID, remote_git
    result = remote_git(project, forge, owner, group, options, env, 'ls-remote', '--refs', url, repository=repository)
    require(result.returncode == 0 and len(result.stdout) <= 4194304,
            'forge-sync-preview-unavailable', 409)
    refs = {}
    try:
        for line in result.stdout.decode('utf-8').splitlines():
            oid, ref = line.split('\t')
            require(OID.fullmatch(oid) and ref.startswith('refs/') and ref not in refs,
                    'forge-sync-preview-unavailable', 409)
            refs[ref] = oid
    except (ValueError, UnicodeError):
        raise Refused('forge-sync-preview-unavailable', 409) from None
    return refs


def receipt(project, forge):
    return dict((project.configuration or {}).get('forge_bootstrap', {}).get(forge) or {})


def save_receipt(project, forge, record):
    config = dict(project.configuration or {})
    records = dict(config.get('forge_bootstrap') or {})
    records[forge] = record
    config['forge_bootstrap'] = records
    project.configuration = config
    project.save(update_fields=['configuration'])


def claim(project, values, dest, visibility, commit, sync_nonce):
    from .forge_push import transfer_receipts
    signature = identity(project, values, dest.forge)
    with transaction.atomic():
        current = Project.objects.select_for_update().get(pk=project.pk)
        require(identity(current, (current.public_metadata or {}).get('values', {}), dest.forge) == signature,
                'forge-push-configuration-changed', 409)
        for kind, active in transfer_receipts(current, dest.forge).items():
            owned_sync = kind == 'forge_sync' and sync_nonce and active.get('nonce') == sync_nonce
            require(owned_sync or active.get('state') not in PENDING, 'forge-push-pending', 409)
        record = {'id': uuid4().hex, 'state': 'RUNNING', 'signature': signature, 'branch': dest.branch,
                  'visibility': visibility, 'local_commit': commit, 'created_at': timezone.now().isoformat(),
                  'creation': 'RUNNING'}
        save_receipt(current, dest.forge, record)
        return record


def finish(project, dest, record, **result):
    with transaction.atomic():
        current = Project.objects.select_for_update().get(pk=project.pk)
        require(receipt(current, dest.forge) == record, 'forge-bootstrap-receipt-changed', 409)
        updated = {**record, **result}
        save_receipt(current, dest.forge, updated)
        Event.objects.create(project=current, kind='forge-repository-creation',
                             data={'forge': dest.forge, 'receipt': updated})
        return updated


@contextmanager
def operation_lock(project, forge):
    key = int.from_bytes(hashlib.blake2b(f'CAB:forge:{project.pk}:{forge}'.encode(),
                                       digest_size=8).digest(), signed=True)
    acquired = False
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT pg_try_advisory_lock(%s)', [key])
            acquired, = cursor.fetchone()
        require(acquired, 'forge-push-pending', 409)
        yield
    finally:
        if acquired:
            with connection.cursor() as cursor:
                cursor.execute('SELECT pg_advisory_unlock(%s)', [key])


def create(project, values, forge, visibility, commit, *, sync_nonce=None):
    require(visibility in ('private', 'public'), 'forge-bootstrap-visibility-invalid', 400)
    dest = target(project, values, forge)
    with operation_lock(project, forge), client_for(project, dest) as client:
        current = inspect_remote(client, dest)
        require(current['state'] == 'absent', 'forge-bootstrap-repository-changed', 409)
        record = claim(project, values, dest, visibility, commit, sync_nonce)
        if forge == 'GITLAB':
            payload = {'name': dest.name, 'path': dest.name, 'visibility': visibility,
                       'initialize_with_readme': False, **current['namespace_arguments']}
        else:
            payload = {'name': dest.name, 'private': visibility == 'private', 'auto_init': False}
        try:
            info, _ = get_json(client, current['creation_endpoint'], method='POST', json=payload)
            created = repository(info, dest)
        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            if status in (400, 401, 403, 404, 422):
                observed = observe(project, values, forge)
                if observed['state'] == 'absent':
                    return finish(project, dest, record, state='FAILED', creation='REJECTED',
                                  diagnostic='rights' if status in (401, 403) else 'namespace-or-visibility')
            created = None
        except ACCESS_ERRORS:
            created = None
        if not created:
            return finish(project, dest, record, state='UNKNOWN', creation='UNKNOWN',
                          diagnostic='creation-unconfirmed')
        if created['visibility'] != visibility:
            return finish(project, dest, record, state='UNKNOWN', creation='UNKNOWN',
                          repository_id=created['repository_id'], diagnostic='visibility')
        return finish(project, dest, record, state='COMPLETE', creation='COMPLETE',
                      repository_id=created['repository_id'])


def reconcile_creation(project, forge):
    with operation_lock(project, forge):
        project.refresh_from_db()
        values = (project.public_metadata or {}).get('values', {})
        dest = target(project, values, forge)
        record = receipt(project, forge)
        require(record.get('state') in PENDING, 'forge-reconcile-not-pending', 409)
        require(record['signature'] == identity(project, values, forge),
                'forge-push-configuration-changed', 409)
        observed = observe(project, values, forge)
        require(observed['state'] == 'present', 'forge-reconcile-observation-unavailable', 409)
        require(record.get('repository_id', observed['repository_id']) == observed['repository_id'],
                'forge-bootstrap-repository-changed', 409)
        require(record['visibility'] == observed['visibility'], 'forge-bootstrap-visibility-invalid', 409)
        updated = finish(project, dest, record, state='RECONCILED', creation='OBSERVED',
                         repository_id=observed['repository_id'])
        return {'reconciled': True, 'receipt_id': updated['id'], 'creation_observed': True}


def card_state(project, values, forge):
    from .forge_push import context

    observed = observe(project, values, forge)
    state = observed['state']
    if state == 'present':
        try:
            _, owner, _, url, group, options, env = context(project, forge, require_git=False)
            found = all_refs(project, forge, owner, group, options, env, url, repository=False)
            state = 'populated' if found else 'empty'
        except ACCESS_ERRORS:
            state = 'unknown'
    record = receipt(project, forge)
    creation = None
    if record.get('signature') == identity(project, values, forge):
        if record.get('state') in PENDING:
            creation = 'UNKNOWN'
        elif record.get('repository_id') is None or record['repository_id'] == observed.get('repository_id'):
            creation = record.get('creation')
    return {'state': state, 'diagnostic': observed.get('diagnostic') or
            ('rights' if state == 'unknown' else None), 'creation': creation}


def initialize_after_first_commit(project_id, commit, console=None):
    project = Project.objects.get(pk=project_id)
    result = {}
    for forge in FORGES:
        project.refresh_from_db()
        values = (project.public_metadata or {}).get('values', {})
        if not configured(project, values, forge):
            continue
        observed = observe(project, values, forge)
        entry = {'state': observed['state'], 'diagnostic': observed.get('diagnostic')}
        if observed['state'] == 'absent':
            try:
                operation = create(project, values, forge, 'private', commit)
                entry = {key: operation.get(key) for key in ('state', 'diagnostic', 'id')}
            except ACCESS_ERRORS:
                entry = {'state': 'unknown', 'diagnostic': 'creation-unconfirmed'}
        result[forge] = entry
        if console:
            messages = {'COMPLETE': 'dépôt privé créé.', 'present': 'dépôt déjà présent.',
                        'FAILED': 'création refusée. Vérifier le namespace, les droits et la visibilité.'}
            console(f"{forge} — " + messages.get(entry['state'], 'état non vérifiable. Vérifier le namespace, le jeton et ses droits.') + '\n')
    if result:
        from .forge_repository import enqueue
        enqueue(project_id, tuple(result), automatic=False)
    return result
