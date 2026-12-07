"""Attestation bornée d’une cible de publication GitHub historique."""

import re
from datetime import timedelta
from urllib.parse import quote

import httpx
from django.db import transaction

from .core.commands import Refused, digest, identifier, require, scope
from .core.models import Event, GitDelivery, GitDeliveryStep, Project
from .forge_artifacts import DEB, publication_date, source
from .forge_publish_artifacts import existing, release_assets, remote
from .forge_repository import identity
from .project_metadata import _read_project_state
from .project_progression import HISTORICAL_PACKAGE_TARGET, verified_package_receipts

FORGE = 'GITHUB'
OBJECT_ID = re.compile(r'[a-f0-9]{40}|[a-f0-9]{64}')
SHA256 = re.compile(r'sha256:[a-f0-9]{64}')


def _delivery_ids(values, minimum, maximum):
    require(isinstance(values, list) and minimum <= len(values) <= maximum
            and all(type(value) is int and value > 0 for value in values)
            and len(set(values)) == len(values), 'historical-package-delivery-list-invalid', 400)
    return sorted(values)


def _local_proof(project, packages, anchors):
    ids = packages + anchors
    deliveries = GitDelivery.objects.filter(project=project, state='COMPLETED', pk__in=ids).in_bulk()
    require(len(deliveries) == len(ids), 'historical-package-delivery-unverified', 409)
    signatures = set()
    local = {}
    for delivery_id in ids:
        row = deliveries[delivery_id]
        signature = next((target.get('signature') for target in row.plan.get('forges', ())
                          if target.get('name') == FORGE), None)
        require(isinstance(signature, str) and re.fullmatch(r'[a-f0-9]{64}', signature)
                and re.fullmatch(OBJECT_ID, row.tag_oid) and re.fullmatch(OBJECT_ID, row.commit_oid),
                'historical-package-signature-unavailable', 409)
        signatures.add(signature)
        steps = {step.key: step.receipt for step in GitDeliveryStep.objects.filter(
            delivery=row, key__in=('forge:GITHUB', 'release:GITHUB'), state='COMPLETED',
        )}
        pushed = steps.get('forge:GITHUB', {})
        released = steps.get('release:GITHUB', {})
        require(row.plan.get('debian') is True and pushed.get('verified') is True
                and pushed.get('tag', row.version) == row.version and pushed.get('commit') == row.commit_oid
                and pushed.get('tag_oid', row.tag_oid) == row.tag_oid
                and released.get('executed') is True and released.get('exit_code') == 0,
                'historical-package-publication-unverified', 409)
        local[delivery_id] = {'delivery_id':delivery_id, 'version':row.version,
                              'tag_oid':row.tag_oid, 'commit_oid':row.commit_oid,
                              'created':row.created.isoformat(), 'completed':row.updated.isoformat()}
    require(len(signatures) == 1, 'historical-package-signature-divergent', 409)
    receipts = {delivery_id: {} for delivery_id in packages}
    for proof in verified_package_receipts(project, packages):
        if proof['forge'] == FORGE:
            receipts[proof['delivery_id']][(proof['filename'], proof['sha256'])] = proof
    require(all(len(items) == 1 for items in receipts.values()),
            'historical-package-receipt-unverified', 409)
    return next(iter(signatures)), local, {key: next(iter(items.values())) for key, items in receipts.items()}


def _remote_proof(client, root, local, anchor, names, expected_asset=None):
    version = local['version']
    tag_path = quote(version, safe='')
    release = existing(client, root + '/releases/tags/' + tag_path)
    released = publication_date(release.get('published_at')) if release else None
    require(release and type(release.get('id')) is int and release.get('tag_name') == version
            and not release.get('draft') and released
            and publication_date(local['created']) - timedelta(seconds=1) <= released <= publication_date(local['completed']),
            'historical-package-release-unverified', 409)
    ref = existing(client, root + '/git/ref/tags/' + tag_path)
    ref_oid = (ref or {}).get('object', {}).get('sha')
    exact = ref_oid == local['tag_oid']
    require(isinstance(ref_oid, str) and re.fullmatch(OBJECT_ID, ref_oid) and (exact or not anchor),
            'historical-package-tag-unverified', 409)
    original = existing(client, root + '/git/tags/' + local['tag_oid'])
    require(original and original.get('sha') == local['tag_oid']
            and original.get('tag') == version
            and original.get('object', {}).get('sha') == local['commit_oid'],
            'historical-package-tag-object-unverified', 409)
    assets = {}
    for asset in release_assets(release, FORGE):
        name = asset.get('name') if isinstance(asset, dict) else None
        if isinstance(name, str) and DEB.fullmatch(name) and asset.get('state', 'uploaded') == 'uploaded':
            assets[name] = asset.get('digest')
    corroborated = sorted((name, fingerprint) for name, fingerprint in assets.items()
                          if name.split('_', 1)[0] in names and isinstance(fingerprint, str)
                          and SHA256.fullmatch(fingerprint))
    require(not anchor or {name.split('_', 1)[0] for name, _ in corroborated} == names,
            'historical-package-anchor-asset-unverified', 409)
    if expected_asset and (asset_digest := assets.get(expected_asset['filename'])):
        require(asset_digest == 'sha256:' + expected_asset['sha256'],
                'historical-package-asset-divergent', 409)
    return {'release_id':release['id'], 'published_at':released.isoformat(),
            'current_tag_exact':exact, 'historical_tag_oid':local['tag_oid'],
            'commit_oid':local['commit_oid'], 'assets':corroborated}


def bind_github(actor, data):
    require(set(data) == {'project_id','request_id','repository_id','delivery_ids','anchor_delivery_ids','authorization'},
            'historical-package-fields-invalid', 400)
    require(actor.active and actor.role == 'admin', 'historical-package-admin-required', 403)
    request_id = identifier(data['request_id'])
    authorization = identifier(data['authorization'])
    packages = _delivery_ids(data['delivery_ids'], 1, 100)
    anchors = _delivery_ids(data['anchor_delivery_ids'], 2, 10)
    repository_id = data['repository_id']
    require(type(repository_id) is int and repository_id > 0 and not set(packages) & set(anchors),
            'historical-package-target-invalid', 400)
    fingerprint = digest([repository_id, packages, anchors, authorization])
    project = Project.objects.get(pk=data['project_id'])
    scope(actor, project)

    def prior_receipt():
        existing_event = Event.objects.filter(project=project, kind=HISTORICAL_PACKAGE_TARGET,
                                              data__request_id=request_id).first()
        if existing_event:
            require(existing_event.data['request_digest'] == fingerprint,
                    'historical-package-request-conflict', 409)
            return existing_event.data

    if prior := prior_receipt():
        return prior
    snapshot = _read_project_state(project)
    require(snapshot['state'] in ('ready','partial') and not snapshot['issues'],
            'historical-package-configuration-unavailable', 409)
    values = snapshot['values']
    target_key = digest([FORGE, *source(values, FORGE)])
    configuration_signature = identity(project, values, FORGE)
    local = _local_proof(project, packages, anchors)
    historical_signature, deliveries, receipts = local
    names = {proof['package'] for proof in receipts.values()}
    try:
        with remote(project, values, FORGE) as (client, _, _, root, _, _, _, _):
            repository = existing(client, root)
            require(repository and repository.get('id') == repository_id
                    and isinstance(repository.get('full_name'), str),
                    'historical-package-repository-divergent', 409)
            anchor_proofs = [{'delivery_id':delivery_id, 'version':deliveries[delivery_id]['version'],
                              **_remote_proof(client, root, deliveries[delivery_id], True, names)}
                             for delivery_id in anchors]
            package_proofs = [{**receipts[delivery_id], **_remote_proof(
                client, root, deliveries[delivery_id], False, names, receipts[delivery_id],
            )} for delivery_id in packages]
    except httpx.HTTPError as error:
        raise Refused('historical-package-github-unavailable', 503) from error

    with transaction.atomic():
        project = Project.objects.select_for_update().get(pk=project.pk)
        if prior := prior_receipt():
            return prior
        current = _read_project_state(project)
        require(current['source_digest'] == snapshot['source_digest']
                and identity(project, current['values'], FORGE) == configuration_signature,
                'historical-package-configuration-changed', 409)
        require(_local_proof(project, packages, anchors) == local, 'historical-package-receipts-changed', 409)
        conflicting = Event.objects.filter(project=project, kind=HISTORICAL_PACKAGE_TARGET,
                                           data__historical_signature=historical_signature
                                           ).exclude(data__repository_id=repository_id)
        require(not conflicting.exists(), 'historical-package-repository-conflict', 409)
        receipt = {'request_id':request_id, 'request_digest':fingerprint, 'actor':actor.pk,
                   'authorization':authorization, 'repository_id':repository_id,
                   'repository':repository['full_name'], 'target_key':target_key,
                   'historical_signature':historical_signature, 'anchors':anchor_proofs,
                   'packages':package_proofs}
        Event.objects.create(project=project, kind=HISTORICAL_PACKAGE_TARGET, data=receipt)
        return receipt
