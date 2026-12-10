"""Preuves de compatibilité GitLab issues du build et de l’index Docker local."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile
from threading import Timer
from time import monotonic, time

DIGEST = re.compile(r'sha256:[a-f0-9]{64}')
PLATFORM = re.compile(r'[a-z0-9]+/[a-z0-9_]+(?:/[a-z0-9_.-]+)?')
INDEX = 'application/vnd.oci.image.index.v1+json'
MANIFEST = 'application/vnd.oci.image.manifest.v1+json'
ATTESTATION = 'application/vnd.docker.attestation.manifest.v1+json'
MAX_DOCUMENT = 1024 * 1024
MAX_METADATA = 16 * MAX_DOCUMENT


def version_number(value):
    if not isinstance(value, str):
        return None
    match = re.fullmatch(r'v?(\d{1,6})\.(\d{1,6})(?:\.(\d{1,6}))?(?:(?:-ee|-ce)(?:\.\d+)?)?(?:\+[a-zA-Z0-9.-]+)?', value)
    return tuple(int(part or 0) for part in match.groups()) if match else None


def docker_output(args, env, options=None):
    try:
        result = subprocess.run(args, env=env, capture_output=True, timeout=15, **(options or {}))
    except (OSError, subprocess.SubprocessError):
        return None
    if not result.returncode and len(result.stdout) <= MAX_DOCUMENT:
        return result.stdout.decode('utf-8', errors='replace').strip()
    return None


def builder_observation(docker, env, options, builder):
    """Observe le driver et le nœud qui pourront être liés au reçu de build."""
    output = docker_output([*docker, 'buildx', 'inspect', builder], env, options)
    if not output:
        return None
    header, separator, nodes = output.partition('\nNodes:')
    driver = re.search(r'^Driver:\s+(\S+)$', header, re.MULTILINE)
    names = re.findall(r'^Name:\s+(\S+)$', nodes, re.MULTILINE)
    versions = re.findall(r'^BuildKit version:\s+(\S+)$', nodes, re.MULTILINE)
    if not separator or not driver or len(names) != 1 or len(versions) != 1:
        return None
    engine = docker_output([*docker, 'version', '--format', '{{.Server.Version}}'], env, options)
    source = {'driver': driver[1], 'builder': builder, 'node': names[0],
              'buildkit_version': versions[0] if version_number(versions[0]) else None,
              'build_engine_version': engine if version_number(engine) else None}
    return source


def bind_builder(metadata, observation, reference_digest):
    if not isinstance(metadata, dict) or not observation or not DIGEST.fullmatch(reference_digest or ''):
        return None
    reference = metadata.get('buildx.build.ref')
    expected = f"{observation['builder']}/{observation['node']}/"
    if (metadata.get('containerimage.digest') != reference_digest or not isinstance(reference, str)
            or not reference.startswith(expected) or not re.fullmatch(r'[a-z0-9]+', reference[len(expected):])):
        return None
    return {**observation, 'source_digest': reference_digest, 'build_reference': reference}


def image_descriptor(docker, env, reference, options=None):
    output = docker_output([*docker, 'image', 'inspect', '--format', '{{json .Descriptor}}', reference], env, options)
    try:
        descriptor = json.loads(output) if output else None
    except ValueError:
        return None
    if isinstance(descriptor, dict) and isinstance(descriptor.get('digest'), str) and DIGEST.fullmatch(descriptor['digest']):
        return descriptor
    return None


def supports_platform_push(docker, env):
    help_text = docker_output([*docker, 'image', 'push', '--help'], env)
    api = docker_output([*docker, 'version', '--format', '{{.Client.APIVersion}} {{.Server.APIVersion}}'], env)
    versions = [version_number(value) for value in (api or '').split()]
    return bool(help_text and '--platform ' in help_text and len(versions) == 2
                and all(version and version >= (1, 46, 0) for version in versions))


def _documents(stream):
    """Lit les JSON d’un export OCI sans extraire d’archive ni stocker les couches."""
    documents = {}
    total = 0
    with tarfile.open(fileobj=stream, mode='r|*') as archive:
        for entry in archive:
            if not entry.isfile() or not 0 < entry.size <= MAX_DOCUMENT:
                continue
            match = re.fullmatch(r'blobs/sha256/([a-f0-9]{64})', entry.name)
            if not match:
                continue
            member = archive.extractfile(entry)
            if member is None or member.read(1) != b'{':
                continue
            raw = b'{' + member.read()
            if hashlib.sha256(raw).hexdigest() != match[1]:
                continue
            try:
                document = json.loads(raw)
            except ValueError:
                continue
            if isinstance(document, dict):
                total += len(raw)
                if total > MAX_METADATA:
                    raise ValueError('Métadonnées OCI trop volumineuses')
                documents['sha256:' + match[1]] = document
    return documents


def archive_platforms(documents, source_digest):
    index = documents.get(source_digest)
    if not index or index.get('mediaType') != INDEX or not isinstance(index.get('manifests'), list):
        return None, None
    platforms = {}
    artifacts = []
    for descriptor in index['manifests']:
        if not isinstance(descriptor, dict):
            return None, None
        digest = descriptor.get('digest')
        if not isinstance(digest, str) or not DIGEST.fullmatch(digest):
            return None, None
        annotations = descriptor.get('annotations') or {}
        platform = descriptor.get('platform') or {}
        manifest = documents.get(digest)
        if not isinstance(annotations, dict) or not isinstance(platform, dict) or manifest is None:
            return None, None
        if (annotations.get('vnd.docker.reference.type') == 'attestation-manifest'
                or manifest.get('artifactType') == ATTESTATION):
            artifacts.append(manifest)
            continue
        if descriptor.get('mediaType') not in (MANIFEST, 'application/vnd.docker.distribution.manifest.v2+json'):
            return None, None
        os_name, architecture, variant = (platform.get(key, '') for key in ('os', 'architecture', 'variant'))
        if not all(isinstance(part, str) for part in (os_name, architecture, variant)):
            return None, None
        if not os_name or not architecture or 'unknown' in (os_name, architecture):
            return None, None
        name = f'{os_name}/{architecture}' + (f'/{variant}' if variant else '')
        if name in platforms or not PLATFORM.fullmatch(name):
            return None, None
        platforms[name] = digest
    if not platforms:
        return None, None
    attestation = any(
        item.get('mediaType') == MANIFEST and item.get('artifactType') == ATTESTATION
        and isinstance(item.get('subject'), dict)
        and item['subject'].get('digest') in platforms.values()
        for item in artifacts
    )
    return platforms, attestation


def _docker_archive(args, env, timeout):
    try:
        with subprocess.Popen(args, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            timer = Timer(timeout, process.kill)
            timer.start()
            try:
                documents = _documents(process.stdout)
                if process.wait(timeout=timeout) == 0:
                    return documents
            finally:
                timer.cancel()
                if process.poll() is None:
                    process.kill()
    except (OSError, subprocess.SubprocessError, tarfile.TarError, ValueError):
        pass
    return {}


def inspect_index(docker, env, reference, digest):
    documents = _docker_archive([*docker, 'image', 'save', reference], env, 180)
    return archive_platforms(documents, digest)


def _service_properties(env, unit, *properties):
    output = docker_output(['/usr/bin/systemctl', 'show', '--timestamp=unix', unit,
                            *('-p' + name for name in properties)], env)
    return dict(line.split('=', 1) for line in (output or '').splitlines() if '=' in line)


def _docker_service(docker, env):
    """Observe l’invocation qui possède officiellement le socket interrogé."""
    if len(docker) != 3 or docker[1] != '--host' or not docker[2].startswith('unix:///'):
        return None
    socket = _service_properties(env, 'docker.socket', 'ActiveState', 'Triggers', 'Listen')
    listen = socket.get('Listen', '').removesuffix(' (Stream)')
    if socket.get('ActiveState') != 'active' or socket.get('Triggers') != 'docker.service' or not listen.startswith('/'):
        return None
    if Path(listen).resolve() != Path(docker[2].removeprefix('unix://')).resolve():
        return None
    service = _service_properties(env, 'docker.service', 'ActiveState', 'MainPID',
                                  'InvocationID', 'ExecMainStartTimestamp')
    invocation = service.get('InvocationID', '')
    started = service.get('ExecMainStartTimestamp', '')
    pid = service.get('MainPID', '')
    if (service.get('ActiveState') != 'active' or not re.fullmatch(r'[1-9][0-9]{0,9}', pid)
            or not re.fullmatch(r'[a-f0-9]{32}', invocation) or not re.fullmatch(r'@[0-9]{1,14}', started)):
        return None
    return invocation, int(started[1:]), int(pid)


def _historical_build(documents, reference, source_digest, daemon_started, now):
    if documents.get(source_digest, {}).get('mediaType') != INDEX:
        return None
    raw_ref = reference.rsplit('/', 1)[-1]
    matches = [
        document for document in documents.values()
        if document.get('Ref') == raw_ref and 'Result' in document
    ]
    if len(matches) != 1:
        return None
    record = matches[0]
    if record.get('error') or record.get('externalError'):
        return None
    start, end = (record.get(field) for field in ('CreatedAt', 'CompletedAt'))
    if not isinstance(start, dict) or not isinstance(end, dict):
        return None
    start, end = start.get('seconds'), end.get('seconds')
    # Le début arrondi à la seconde doit suivre strictement le démarrage du moteur.
    if type(start) is not int or type(end) is not int or not daemon_started < start <= end <= now:
        return None
    result = record['Result']
    if not isinstance(result, dict):
        return None
    outputs = result.get('Results') or {}
    if not isinstance(outputs, dict):
        return None
    if not any(isinstance(item, dict) and item.get('media_type') == INDEX
               and item.get('digest') == source_digest
               for item in [result.get('ResultDeprecated'), *outputs.values()]):
        return None
    return end


def historical_builder(docker, env, source_digest):
    if not DIGEST.fullmatch(source_digest):
        return None
    service = _docker_service(docker, env)
    if service is None:
        return None
    builder = builder_observation(docker, env, None, 'default')
    if not builder or builder['driver'] != 'docker':
        return None
    prefix = f"default/{builder['node']}/"
    history = docker_output([*docker, 'buildx', 'history', 'ls', '--builder', 'default', '--no-trunc',
                             '--filter', 'status=completed', '--format', '{{json .}}'], env)
    if not history:
        return None
    invocation, started, _ = service
    deadline = monotonic() + 20
    for line in history.splitlines()[:16]:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        reference = row.get('ref', '') if isinstance(row, dict) else ''
        if (not isinstance(reference, str) or not reference.startswith(prefix)
                or not re.fullmatch(r'[a-z0-9]{1,128}', reference[len(prefix):])):
            continue
        remaining = deadline - monotonic()
        if remaining <= 0:
            break
        documents = _docker_archive([*docker, 'buildx', 'history', 'export', '--builder', 'default',
                                     reference[len(prefix):]], env, min(5, remaining))
        completed = _historical_build(documents, reference, source_digest, started, time())
        if completed is not None:
            current_builder = builder_observation(docker, env, None, 'default')
            if current_builder == builder and _docker_service(docker, env) == service:
                return {**builder, 'source_digest': source_digest, 'build_reference': reference,
                        'proof': 'buildx-docker-invocation', 'engine_invocation': invocation,
                        'build_completed_at': completed}
            return None
    return None


def preflight(gitlab_version, builder, descriptor, inspect, platform_support, decision=None):
    gitlab = version_number(gitlab_version)
    builder = builder or {}
    buildkit = version_number(builder.get('buildkit_version'))
    engine = version_number(builder.get('build_engine_version'))
    evidence = {key: builder.get(key) for key in ('driver', 'buildkit_version', 'build_engine_version')}
    if builder.get('proof') == 'buildx-docker-invocation':
        evidence['builder_evidence'] = {key: builder[key] for key in (
            'proof', 'build_reference', 'engine_invocation', 'build_completed_at',
        )}
    evidence.update(gitlab_version=gitlab_version, mode='standard',
                    source_digest=descriptor.get('digest') if descriptor else None)
    if gitlab is None:
        return {**evidence, 'reason': 'gitlab-version-unknown'}
    if gitlab >= (19, 6, 0):
        return {**evidence, 'reason': 'gitlab-version-compatible'}
    if buildkit is not None and buildkit < (0, 32, 0):
        return {**evidence, 'reason': 'buildkit-version-below-threshold'}
    if buildkit is None and not (builder.get('driver') == 'docker' and engine and engine >= (29, 7, 0)):
        return {**evidence, 'reason': 'buildkit-version-unknown'}
    if not descriptor or descriptor.get('mediaType') != INDEX:
        reason = 'oci-attestation-absent' if descriptor else 'oci-index-unverified'
        return {**evidence, 'reason': reason}
    platforms, attestation = inspect()
    if not attestation:
        return {**evidence, 'reason': 'oci-attestation-absent' if attestation is False else 'oci-index-unverified'}

    evidence.update(reason='gitlab-oci-attestation-incompatible', platforms=sorted(platforms))
    if decision:
        selected = decision['platform']
        if decision['source_digest'] != evidence['source_digest'] or selected not in platforms:
            return {**evidence, 'mode': 'blocked', 'reason': 'platform-decision-stale'}
    elif len(platforms) == 1:
        selected = next(iter(platforms))
    else:
        return {**evidence, 'mode': 'blocked', 'reason': 'platform-decision-required'}
    if not platform_support():
        return {**evidence, 'mode': 'blocked', 'reason': 'platform-push-unsupported'}
    return {**evidence, 'mode': 'platform', 'platform': selected, 'expected_digest': platforms[selected]}
