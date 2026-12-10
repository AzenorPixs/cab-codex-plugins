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
