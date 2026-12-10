"""Réservations durables des écritures d'une livraison."""
from django.db import connection
from django.utils import timezone

from .core.commands import Refused, digest
from .core.models import GitDelivery, GitDeliveryReservation, GitDeliveryStep


TERMINAL = ('COMPLETED', 'FAILED')
ACTIVE = ('PENDING', 'RUNNING', 'UNKNOWN', 'PARTIAL')
LOCAL = frozenset({'version', 'version-projection', 'project-version', 'commit', 'retire'})


def check_admission(project, *, concurrent, existing=None):
    """Le projet est déjà verrouillé par la transaction d'admission."""
    active = GitDelivery.objects.filter(project=project, state__in=ACTIVE)
    if existing is not None:
        active = active.exclude(pk=existing.pk)
    if concurrent:
        active = active.filter(concurrent=False)
    blocker = active.order_by('pk').first()
    if blocker is not None:
        raise Refused('session-delivery-active', 409, details={
            'delivery_id': blocker.pk, 'resource': 'project',
        })


def step_resource(delivery, step):
    if step in LOCAL:
        return 'git:local'
    kind, separator, target = step.partition(':')
    if not separator:
        return None
    if kind == 'build':
        if target == 'docker' and not delivery.concurrent:
            return 'artifacts:docker'
        return 'build:' + digest([target, delivery.version])
    if kind == 'forge':
        return 'forge:refs:' + target
    if kind == 'release':
        return 'forge:artifacts:' + target
    return None


def earlier_forge_step(delivery, step):
    """Un candidat récent attend la preuve de son prédécesseur sur la même forge."""
    if not delivery.concurrent or not step.startswith(('forge:', 'release:')):
        return None
    from .session_delivery import delivery_version_order

    rank = delivery_version_order(delivery.version)
    candidates = GitDeliveryStep.objects.filter(
        delivery__project=delivery.project, delivery__concurrent=True,
        delivery__state__in=ACTIVE, key=step,
    ).exclude(delivery=delivery).exclude(state__in=('COMPLETED', 'SKIPPED')).select_related('delivery')
    return next((candidate for candidate in candidates.order_by('delivery_id')
                 if delivery_version_order(candidate.delivery.version) < rank), None)


def verified_predecessors(delivery, target):
    from .session_delivery import delivery_version_order

    rank = delivery_version_order(delivery.version)
    candidates = GitDeliveryStep.objects.filter(
        delivery__project=delivery.project, delivery__concurrent=True,
        key='forge:' + target['name'], state='COMPLETED', receipt__verified=True,
    ).exclude(delivery=delivery).select_related('delivery')
    return {
        candidate.delivery.commit_oid for candidate in candidates
        if candidate.delivery.commit_oid and delivery_version_order(candidate.delivery.version) < rank
        and any(all(other[field] == target[field] for field in ('name', 'branch', 'signature'))
                for other in candidate.delivery.plan['forges'])
    }


def blocked_by(delivery, step):
    resource = step_resource(delivery, step)
    if resource is None:
        return None
    held = GitDeliveryReservation.objects.filter(
        project_id=delivery.project_id, released__isnull=True, resource__in=('project', resource),
    ).exclude(resource='project', delivery__state__in=TERMINAL)
    blocker = held.exclude(delivery=delivery).order_by('pk').first()
    if blocker is not None:
        return {
            'delivery_id': blocker.delivery_id, 'step': blocker.step, 'resource': blocker.resource,
        }
    predecessor = earlier_forge_step(delivery, step)
    if predecessor is not None:
        return {
            'delivery_id': predecessor.delivery_id, 'step': step, 'resource': resource,
        }
    if delivery.concurrent:
        from .core.models import ProjectArtifactBuild, ProjectForgeArtifactPublication
        from .project_artifacts import ACTIVE as FACTORY_ACTIVE

        if step == 'build:docker':
            job = ProjectArtifactBuild.objects.filter(
                project=delivery.project, kind='docker', state__in=FACTORY_ACTIVE,
            ).order_by('pk').first()
        elif step.startswith('release:'):
            job = ProjectForgeArtifactPublication.objects.filter(
                project=delivery.project, forge=step.partition(':')[2], state__in=FACTORY_ACTIVE,
            ).order_by('pk').first()
        else:
            job = None
        if job is not None:
            return {'factory_receipt': job.pk, 'step': step, 'resource': resource}
    return None


def claim(delivery, step):
    """À appeler dans la transaction qui enregistre le début de l'étape."""
    resource = step_resource(delivery, step)
    if resource is None:
        return
    with connection.cursor() as cursor:
        cursor.execute('SELECT id FROM projects WHERE id=%s FOR NO KEY UPDATE', [delivery.project_id])
    blocker = blocked_by(delivery, step)
    if blocker is not None:
        raise Refused('session-delivery-resource-held', 409, details=blocker)
    GitDeliveryReservation.objects.get_or_create(
        project_id=delivery.project_id, delivery=delivery, step=step, resource=resource,
        released__isnull=True, defaults={'intent': {
            'version': delivery.version, 'plan_digest': digest(delivery.plan),
        }},
    )


def release_step(delivery_id, step):
    GitDeliveryReservation.objects.filter(
        delivery_id=delivery_id, step=step, released__isnull=True,
    ).update(released=timezone.now())


def record_dispatch(delivery_id, step, receipt):
    GitDeliveryReservation.objects.filter(
        delivery_id=delivery_id, step=step, released__isnull=True,
    ).update(intent=receipt)


def release_known_legacy(delivery_id):
    GitDeliveryReservation.objects.filter(
        delivery_id=delivery_id, resource='project', released__isnull=True,
        delivery__state__in=TERMINAL,
    ).update(released=timezone.now())
