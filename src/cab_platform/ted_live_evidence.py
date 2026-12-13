"""Validation de l'identité et de la révision d'un consommateur HTTP local."""

from dataclasses import dataclass
from hashlib import sha256
from http import HTTPStatus
from ipaddress import ip_address
from pathlib import Path
from functools import lru_cache
import uuid
import json
import re
from urllib.parse import unquote, urlsplit

import httpx

MAX_PAYLOAD = 1 << 20
DIGEST = re.compile(r'[0-9a-f]{64}')
IDENTITY = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}')


_PROCESS = uuid.uuid4().hex


@lru_cache(maxsize=1)
def installed_consumer(root, *modules):
    files = {}
    for path in modules:
        if path.resolve() != path or not path.is_relative_to(root / 'python'):
            raise LiveEvidenceError('ted-live-runtime-outside-deployment')
        files[str(path.relative_to(root))] = sha256(path.read_bytes()).hexdigest()
    packet = json.dumps({'root': str(root), 'files': files}, sort_keys=True,
                        ensure_ascii=False, separators=(',', ':')).encode()
    return {'consumer': 'cab', 'incarnation': _PROCESS,
            'deployment_root': str(root), 'digest': sha256(packet).hexdigest()}


class LiveEvidenceError(ValueError):
    """Le service actif ne fournit pas la preuve attendue."""


@dataclass(frozen=True)
class Consumer:
    origin: str
    witness_path: str
    name: str
    deployment_root: str


@dataclass(frozen=True)
class ActiveRevision:
    consumer: str
    incarnation: str
    deployment_root: str
    digest: str
    runtime: str | None = None
    schema: str | None = None

    @property
    def components(self):
        return {'runtime': self.runtime, 'schema': self.schema}


def local_origin(value):
    try:
        parsed = urlsplit(value)
        address = ip_address(parsed.hostname)
        valid = (
            parsed.scheme in ('http', 'https')
            and address.is_loopback and parsed.port is not None
            and parsed.username is None and parsed.password is None
            and parsed.path in ('', '/') and not parsed.query and not parsed.fragment
            and '\\' not in value and not any(ch.isspace() for ch in value)
        )
    except (TypeError, ValueError):
        raise LiveEvidenceError('ted-live-origin-invalid') from None
    if not valid:
        raise LiveEvidenceError('ted-live-origin-invalid')
    return value.rstrip('/')


def absolute_route(path):
    if not isinstance(path, str) or not path.startswith('/'):
        raise LiveEvidenceError('ted-live-route-invalid')
    route = unquote(path)
    if (route.startswith('//') or '\\' in route or '?' in route or '#' in route
            or any(part in ('.', '..') for part in route.split('/'))
            or any(ord(char) < 32 or ord(char) == 127 for char in route)):
        raise LiveEvidenceError('ted-live-route-invalid')
    return path


def response(client, origin, path):
    try:
        with client.stream('GET', origin + absolute_route(path),
                           headers={'Cache-Control': 'no-cache'}) as result:
            if result.status_code != HTTPStatus.OK:
                raise LiveEvidenceError('ted-live-response-invalid')
            data = bytearray()
            for chunk in result.iter_bytes():
                if len(data) + len(chunk) > MAX_PAYLOAD:
                    raise LiveEvidenceError('ted-live-response-too-large')
                data.extend(chunk)
            return bytes(data)
    except httpx.HTTPError:
        raise LiveEvidenceError('ted-live-consumer-unavailable') from None


def witness(client, consumer):
    origin = local_origin(consumer.origin)
    try:
        payload = json.loads(response(client, origin, consumer.witness_path))
        found = ActiveRevision(
            consumer=payload['consumer'],
            incarnation=payload['incarnation'],
            deployment_root=payload['deployment_root'],
            digest=payload['digest'],
            runtime=payload.get('runtime'), schema=payload.get('schema'),
        )
    except (UnicodeError, ValueError, KeyError, TypeError) as error:
        if isinstance(error, LiveEvidenceError):
            raise
        raise LiveEvidenceError('ted-live-witness-invalid') from None
    if (found.consumer != consumer.name
            or found.deployment_root != consumer.deployment_root
            or not isinstance(found.incarnation, str) or not IDENTITY.fullmatch(found.incarnation)
            or not isinstance(found.digest, str) or not DIGEST.fullmatch(found.digest)
            or (found.runtime is None) != (found.schema is None)
            or any(value is not None and (not isinstance(value, str) or not DIGEST.fullmatch(value))
                   for value in (found.runtime, found.schema))):
        raise LiveEvidenceError('ted-live-witness-invalid')
    return found


def verify(consumer, expected_digest, routes, *, components=None):
    """Vérifie les réponses fonctionnelles entre deux observations identiques."""
    if not isinstance(expected_digest, str) or not DIGEST.fullmatch(expected_digest):
        raise LiveEvidenceError('ted-live-digest-invalid')
    if not isinstance(routes, dict) or not 1 <= len(routes) <= 16:
        raise LiveEvidenceError('ted-live-checks-required')
    origin = local_origin(consumer.origin)
    checks = {}
    with httpx.Client(trust_env=False, follow_redirects=False, timeout=5) as client:
        before = witness(client, consumer)
        if before.digest != expected_digest or (components is not None and before.components != components):
            raise LiveEvidenceError('ted-live-revision-divergent')
        for path, digest in sorted(routes.items()):
            if path == consumer.witness_path or not isinstance(digest, str) or not DIGEST.fullmatch(digest):
                raise LiveEvidenceError('ted-live-check-invalid')
            actual = sha256(response(client, origin, path)).hexdigest()
            if actual != digest:
                raise LiveEvidenceError('ted-live-functional-check-failed')
            checks[path] = actual
        if before != witness(client, consumer):
            raise LiveEvidenceError('ted-live-revision-changed')
    return {'consumer': before.consumer, 'incarnation': before.incarnation,
            'deployment_root': before.deployment_root, 'digest': before.digest,
            'checks': checks, **({'components': before.components} if components is not None else {})}


def require_reportable(consumer, revision, receipt, checks, *, components=None):
    fields = {'consumer', 'incarnation', 'deployment_root', 'digest', 'checks'}
    if components is not None:
        fields.add('components')
    if not isinstance(receipt, dict) or set(receipt) != fields:
        raise LiveEvidenceError('ted-live-evidence-required')
    if (receipt['consumer'] != consumer.name
            or receipt['deployment_root'] != consumer.deployment_root
            or receipt['incarnation'] != revision.incarnation
            or receipt['digest'] != revision.digest):
        raise LiveEvidenceError('ted-live-evidence-stale')
    if components is not None and (revision.components != components or receipt['components'] != components):
        raise LiveEvidenceError('ted-live-evidence-stale')
    if not checks or receipt['checks'] != checks:
        raise LiveEvidenceError('ted-live-evidence-incomplete')
