from django.db import transaction
from django.db.models import Q

from .core.commands import Refused, require, run_scope, scope
from .core.models import Project, Run, SessionPinProjection


@transaction.atomic
def set_pin(actor, project_id, run_id, pinned):
    run = run_scope(actor, run_id, project_id, lock=True, owner=False)
    record_pin(run, actor.pk, pinned)
    return {'pinned': pinned}


def record_pin(run, actor_id, pinned, projection_model=SessionPinProjection):
    """Persiste l’épingle sous le verrou du RUN détenu par l’appelant."""
    members = set(run.pinned_by)
    if pinned != (actor_id in members):
        if pinned:
            members.add(actor_id)
        else:
            members.remove(actor_id)
        run.pinned_by = sorted(members)
        run.save(update_fields=['pinned_by'])

    projection = projection_model.objects.filter(actor_id=actor_id, run_id=run.pk)
    if pinned:
        projection.get_or_create(defaults={'project_id': run.project_id, 'run_key': run.run_id},
                                 actor_id=actor_id, run_id=run.pk)
    else:
        projection.delete()


def pinned_page(actor, project_id, page, page_size, search):
    require(actor.active, 'project-not-authorized', 403)
    require(1 <= page <= 1000000 and 1 <= page_size <= 100, 'session-archives-page-invalid', 400)
    runs = Run.objects.filter(sessionpinprojection__actor=actor)
    if project_id:
        project = Project.objects.filter(pk=project_id).first()
        if project is None:
            raise Refused('project-not-authorized', 403)
        scope(actor, project)
        runs = runs.filter(project=project)
    elif actor.role != 'admin':
        runs = runs.filter(project__in=actor.projects.all())

    for term in search.split():
        runs = runs.filter(
            Q(run_id__icontains=term) | Q(session_id__icontains=term)
            | Q(change__icontains=term) | Q(state__icontains=term)
            | Q(project__identifier__icontains=term) | Q(project__name__icontains=term)
        )
    total = runs.count()
    pages = max(1, (total + page_size - 1) // page_size)
    current = min(page, pages)
    offset = (current - 1) * page_size
    rows = runs.select_related('change_record', 'session_archive', 'sessionprojection')
    return rows.order_by('-updated', '-pk')[offset:offset + page_size], {
        'total': total, 'total_pages': pages, 'page': current,
    }


@transaction.atomic
def set_change_pin(actor, project_id, change_id, source, pinned):
    from django.db import connection
    from .core.models import Change

    project = Project.objects.select_for_update().filter(pk=project_id).first()
    require(project is not None, 'project-not-authorized', 403)
    scope(actor, project)
    change = Change.objects.filter(pk=change_id, project=project).first()
    require(change is not None, 'change-not-found', 404)
    selected = next((row for row in change.catalogue if row.get('source') == source), None)
    require(selected is not None, 'change-source-not-found', 404)
    pin_identity = selected.get('pin_identity') or source
    with connection.cursor() as cursor:
        if pinned:
            cursor.execute(
                """INSERT INTO change_pin_projection (actor_id, project_id, change_id, source)
                   VALUES (%s, %s, %s, %s) ON CONFLICT (actor_id, change_id, source) DO NOTHING""",
                (actor.pk, project.pk, change.pk, pin_identity),
            )
        else:
            cursor.execute(
                """DELETE FROM change_pin_projection
                   WHERE actor_id=%s AND project_id=%s AND change_id=%s AND source=%s""",
                (actor.pk, project.pk, change.pk, pin_identity),
            )
    return {'pinned': pinned}
