"""Preuves de compatibilité GitLab issues du build et de l’index Docker local."""
import hashlib
import json
import re
import subprocess
import tarfile
from threading import Timer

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
    with tarfile.open(fileobj=stream, mode='r|') as archive:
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


def inspect_index(docker, env, reference, digest):
    try:
        with subprocess.Popen([*docker, 'image', 'save', reference], env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL) as process:
            timer = Timer(180, process.kill)
            timer.start()
            try:
                documents = _documents(process.stdout)
                if process.wait(timeout=10) == 0:
                    return archive_platforms(documents, digest)
            finally:
                timer.cancel()
                if process.poll() is None:
                    process.kill()
    except (OSError, subprocess.SubprocessError, tarfile.TarError, ValueError):
        pass
    return None, None


def preflight(gitlab_version, builder, descriptor, inspect, platform_support, decision=None):
    gitlab = version_number(gitlab_version)
    builder = builder or {}
    buildkit = version_number(builder.get('buildkit_version'))
    engine = version_number(builder.get('build_engine_version'))
    evidence = {key: builder.get(key) for key in ('driver', 'buildkit_version', 'build_engine_version')}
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
