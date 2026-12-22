"""Accusé du skill Version et propositions corrélées à un RUN."""

from django.db import transaction

from .change_stage_metrics import number_for
from .core import commands as c
from .core.models import Event, FinalizationPlan
from .core.monitor import task_source
from .versioning import VersionError, candidate, policy_parts, version_mode


REVISION = '1.2.0'
PUBLICATION_ONLY = 'publication-only-v1'
PUBLICATION_MANDATES = {'GIT', 'GITF', 'CICD', 'CICDF'}


def publication_only(run):
    return run.configuration.get('versioning_policy') == PUBLICATION_ONLY


def _authority(run):
    return run.mandate.get('orchestrator_id') if run.mode == 'piloted' else run.actor_id


def _retention_receipt(run):
    return Event.objects.filter(
        run=run, kind='version-retained', data__generation=run.generation,
    ).order_by('-pk').first()


def _aligned_without_version_write(run, target):
    events = Event.objects.filter(run=run)
    prepared = events.filter(kind='package-version-prepared').order_by('-pk').first()
    if not prepared:
        return False
    receipt = prepared.data.get('receipt', {})
    if (receipt.get('version') != target or receipt.get('aligned') is not True
            or receipt.get('updated_paths') != []):
        return False
    request_id = prepared.data.get('request_id')
    if not request_id or events.filter(kind='package-version-preparing', pk__gt=prepared.pk).exists():
        return False
    return events.filter(
        kind='package-version-preparing', pk__lt=prepared.pk,
        data__request_id=request_id, data__fingerprint=prepared.data.get('fingerprint'), data__before={},
    ).exists()


def _redundant_nv_target(run, target, mandates):
    from .git_workspaces import worktree_required
    from .session_delivery import version_policy
    from .versioning import version_order_key

    codes = {code.upper() for code in mandates}
    if not target or not codes.intersection({'GIT', 'GITF'}) or version_mode(codes) != 'preserve':
        return False
    current = version_policy(run)['current_version']
    if target == current:
        return True
    if not current or 'GITF' in codes or not worktree_required(run):
        return False
    if version_order_key(current) <= version_order_key(target):
        return False
    retention = _retention_receipt(run)
    return ((retention is not None and retention.data.get('current_version') == target)
            or _aligned_without_version_write(run, target))


def rule(run, *, policy=None, mandates=None):
    from .stage_actions import mandates_for
    if policy is None:
        plan = FinalizationPlan.objects.filter(run=run).first()
        policy = plan.policy if plan else {}
    if mandates is None:
        mandates = mandates_for(run)
    target = policy.get('target_version') if policy.get('nature') == 'delivery' else None
    if _redundant_nv_target(run, target, mandates):
        target = None
    mode = version_mode(mandates, target)
    if (mode == 'increment' and publication_only(run)
            and not PUBLICATION_MANDATES.intersection(code.upper() for code in mandates)
            and not any(item['kind'] == 'publication' for item in policy.get('requirements', ()))):
        from .requested_effects import identity

        approved = Event.objects.filter(
            run=run, kind='session-effect-authorized',
            data__receipt__kind__startswith='publish:', data__receipt__identity=identity(run),
        ).exists()
        if not approved:
            mode = 'preserve'
    return {'mode': mode, 'target_version': target}


def require_versioned(run, version=None, *, policy=None):
    active = rule(run, policy=policy)
    c.require(active['mode'] != 'preserve', 'session-version-preserved', 409)
    if active['target_version'] and version is not None:
        c.require(version == active['target_version'], 'session-version-developer-target-required', 409)
    return active


def preserve(run):
    from .session_delivery import version_policy
    data = {'current_version': version_policy(run)['current_version'] or None,
            'generation': run.generation}
    c.event(run, 'version-retained', data)
    return data['current_version']


def preserved_version(run):
    from .session_delivery import delivery_version_order, git_only_scope, version_policy
    from .git_workspaces import source_project

    version = version_policy(run)['current_version'] or None
    retention = _retention_receipt(run)
    if retention is None:
        from .stage_actions import mandates_for

        plan = FinalizationPlan.objects.filter(run=run).first()
        policy = plan.policy if plan else {}
        retained = policy.get('target_version') if policy.get('nature') == 'delivery' else None
        c.require(_redundant_nv_target(run, retained, mandates_for(run))
                  and _aligned_without_version_write(run, retained),
                  'session-version-preservation-stale', 409)
    else:
        retained = retention.data.get('current_version')
    if retained != version:
        c.require(retained and version and git_only_scope(run) == 'change'
                  and source_project(run).root != run.project.root
                  and delivery_version_order(version) > delivery_version_order(retained),
                  'session-version-preservation-stale', 409)
    return version


def preserved_version_at_closure(run):
    """Use the verified publication after the private worktree has been retired."""
    from .core.run_evidence import identity
    from .git_workspaces import KEY as WORKTREE, source_projection_delivery
    from .session_delivery import git_only_scope
    from .stage_protocol import KEY as STAGES, _compatible_delivery

    workspace = run.configuration.get(WORKTREE, {})
    if workspace.get('state') != 'RETIRED' or git_only_scope(run) != 'change':
        return preserved_version(run)

    publication = run.configuration.get(STAGES, {}).get('active', {}).get('11', {})
    cab = publication.get('cab', {})
    delivery = source_projection_delivery(run)
    code = 'session-version-preservation-stale'
    c.require(publication.get('validated') and delivery is not None
              and cab.get('state') == 'ADMITTED' and cab.get('reference')
              and cab.get('git_only') is True and cab.get('preserve_version') is True
              and _compatible_delivery(delivery, cab)
              and delivery.pk == workspace.get('retirement')
              and delivery.commit_oid and delivery.commit_oid == workspace.get('commit')
              and not delivery.tag_oid, code)

    steps = {step.key: step for step in delivery.steps.all()}
    c.require(all(step.state in ('COMPLETED', 'SKIPPED') for step in steps.values())
              and 'retire' in steps and steps['retire'].state == 'COMPLETED'
              and steps['retire'].receipt.get('verified') is True, code)
    forges = delivery.plan.get('forges', ())
    c.require(bool(forges), code)
    for forge in forges:
        verified = steps.get('verify:' + forge['name'])
        c.require(verified is not None and verified.state == 'COMPLETED'
                  and verified.receipt.get('verified') is True
                  and verified.receipt.get('branch') == forge['branch']
                  and verified.receipt.get('commit') == delivery.commit_oid
                  and 'tag' in verified.receipt and verified.receipt['tag'] is None, code)

    evidence = run.finalization_evidence.filter(
        source='producer:cab-delivery:' + run.project_id,
        payload__kind='publication', payload__result='passed', payload__scope=identity(run),
        payload__reference=f'cab-delivery-{delivery.pk}',
        payload__source_revision=cab['source_revision'],
    )
    c.require(any(row.digest == c.digest(row.payload) for row in evidence), code)
    return delivery.version or None


def status(run) -> dict:
    active = rule(run)
    required = run.cycle_steps == 12 and active['mode'] != 'preserve'
    acknowledged = required and Event.objects.filter(
        run=run, kind='version-skill-acknowledged', data__revision__in=('1.0.0', '1.1.0', REVISION),
        data__actor=_authority(run), data__change=run.change, data__generation=run.generation,
    ).exists()
    return {'skill': 'Version', 'revision': REVISION, 'required': required,
            'acknowledged': acknowledged, 'authority': _authority(run), **active}


def require_acknowledged(run, *, closing=False) -> None:
    gate = status(run)
    c.require(not gate['required'] or gate['acknowledged'], 'version-skill-ack-required', 409)
    if gate['mode'] == 'preserve':
        (preserved_version_at_closure if closing else preserved_version)(run)


@transaction.atomic
def acknowledge(actor, data) -> dict:
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    c.require(run.cycle_steps == 12 and actor.pk == _authority(run),
              'version-skill-reader-required', 403)
    require_versioned(run)
    c.require(data.get('confirmed') is True and data.get('revision') == REVISION,
              'version-skill-confirmation-required', 400)
    if status(run)['acknowledged']:
        return status(run)
    from .stage_protocol import enabled,KEY
    c.require(not enabled(run) or run.configuration[KEY].get('current',{}).get('stage')==number_for(run,'version-skill'),
              'stage-versioning-not-started')
    c.working(run)
    c.require(run.change_record_id is not None and (run.stage or 0) >= number_for(run, 'specification'),
              'version-skill-specification-required', 409)
    from types import SimpleNamespace
    from .git_workspaces import source_project

    project = source_project(run)
    change = SimpleNamespace(project=project, identifier=run.change_record.identifier,
                             source_path=run.change_record.source_path)
    path, source_state = task_source(change)
    c.require(path is not None and source_state in ('open', 'archived') and path.is_file(),
              'version-skill-specification-required', 409)
    run.stage = number_for(run, 'version-skill')
    run.phase = 'VERSION_SKILL'
    run.save(update_fields=['stage', 'phase', 'updated'])
    c.event(run, 'version-skill-acknowledged', {
        'change': run.change, 'actor': actor.pk, 'revision': REVISION,
        'generation': run.generation, 'source': str(path.relative_to(project.root)),
    })
    return status(run)


@transaction.atomic
def propose(actor, data) -> dict:
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True)
    c.require(run.cycle_steps == 12, 'version-skill-cycle-required', 409)
    c.working(run)
    active = require_versioned(run, data.get('explicit_version'))
    require_acknowledged(run)
    from .session_delivery import version_policy
    policy = version_policy(run)
    position = data['position']
    reason = data['reason']
    c.require(isinstance(reason, str) and 0 < len(reason.strip()) <= 2000,
              'version-choice-reason-required', 400)
    explicit = active['target_version'] or data.get('explicit_version')
    try:
        if explicit:
            policy_parts(explicit, policy['numeric_components'])
            version = explicit
        else:
            version = candidate(policy['current_version'], policy['numeric_components'], position)
    except VersionError as error:
        raise c.Refused(str(error), 400) from error
    receipt = {'version': version, 'current_version': policy['current_version'],
               'policy': policy['numeric_components'], 'position': None if explicit else position,
               'coder': actor.pk, 'reason': reason.strip(), 'generation': run.generation}
    from .package_versions import proposed_preparation

    preparation = proposed_preparation(run, actor, version)
    if preparation is not None:
        receipt['public_version_preparation'] = preparation
    if not Event.objects.filter(run=run, kind='version-proposed', data=receipt).exists():
        c.event(run, 'version-proposed', receipt)
    return receipt
