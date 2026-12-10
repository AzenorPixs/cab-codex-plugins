"""Association Web–Codex et réconciliation du droit de consultation."""
import hashlib
import secrets
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from . import commands as c
from .models import Actor, CodexProjectReadGrant, CodexProjectReadRevocation, CodexWebAssociation, Project
from .native_access import CODEX_AGENTS, manage_project_read


def _web_admin(actor):
    c.require(actor.active and actor.agent == 'web' and actor.role == 'admin',
              'web-administrator-required', 403)


def _registered_profiles():
    return Actor.objects.filter(agent__in=CODEX_AGENTS).exclude(role='admin')


def _profiles():
    return _registered_profiles().filter(active=True)


def _web_accounts():
    return Actor.objects.filter(active=True, agent='web', role='admin')


def _record_transition(association, actor, state):
    now = timezone.now()
    association.state = state
    association.changed_at = now
    association.changed_by = actor
    association.history = [*association.history, {'state': state, 'actor': actor.pk, 'at': now.isoformat()}]


def _created_ready_projects():
    return Project.objects.filter(creation_request_id__isnull=False, creation_state='READY').exclude(creation_request_id='')


@transaction.atomic
def reconcile_project(project_id):
    """Sérialise la réconciliation avec les attributions et révocations manuelles."""
    project = _created_ready_projects().select_for_update().filter(pk=project_id).first()
    if project is None or not project.web_creator_id:
        return
    revoked = CodexProjectReadRevocation.objects.filter(project=project).values('account_id')
    associations = CodexWebAssociation.objects.filter(
        web_account_id=project.web_creator_id, web_account__in=_web_accounts(),
        state='ACTIVE', profile__in=_profiles(),
    ).exclude(profile_id__in=revoked)
    CodexProjectReadGrant.objects.filter(project=project, web_association__isnull=False).exclude(
        web_association__in=associations,
    ).delete()
    for association in associations:
        CodexProjectReadGrant.objects.get_or_create(
            project=project, account_id=association.profile_id,
            defaults={'granted_by_id': association.changed_by_id, 'web_association': association},
        )


def reconcile_ready_projects(web_account_id=None):
    """Réutilisé à l’installation et après une modification d’association."""
    projects = _created_ready_projects().exclude(web_creator_id=None)
    if web_account_id is not None:
        projects = projects.filter(web_creator_id=web_account_id)
    for project_id in projects.order_by('pk').values_list('pk', flat=True).iterator():
        reconcile_project(project_id)


def administration_view(actor):
    _web_admin(actor)
    accounts = list(_web_accounts().order_by('pk').values_list('pk', flat=True))
    profiles = list(_profiles().order_by('pk').values_list('pk', flat=True))
    links = list(CodexWebAssociation.objects.order_by('web_account_id', 'profile_id').values(
        'id', 'web_account_id', 'profile_id', 'state', 'expires_at', 'confirmed_at',
    ))
    eligible_profiles = set(profiles)
    eligible_accounts = set(accounts)
    linked = {link['web_account_id'] for link in links if link['state'] == 'ACTIVE'
              and link['profile_id'] in eligible_profiles and link['web_account_id'] in eligible_accounts}
    unresolved = []
    for project in _created_ready_projects().order_by('identifier', 'pk').iterator():
        if project.web_creator_id in linked:
            continue
        unresolved.append({
            'id': project.pk, 'label': project.identifier or project.name or project.pk,
            'web_account_id': project.web_creator_id,
            'reason': 'creator-unverified' if not project.web_creator_id else 'association-missing',
        })
    registered_profiles = list(_registered_profiles().order_by('pk').values_list('pk', flat=True))
    return {'web_accounts': accounts, 'profiles': profiles, 'registered_profiles': registered_profiles,
            'associations': links, 'projects': unresolved}


@transaction.atomic
def request_association(actor, web_account_id, profile_id):
    _web_admin(actor)
    web_account = _web_accounts().select_for_update(no_key=True).filter(pk=c.identifier(web_account_id)).first()
    profile = _profiles().filter(pk=c.identifier(profile_id)).first()
    c.require(web_account is not None and profile is not None, 'codex-web-account-not-eligible', 409)
    association, _ = CodexWebAssociation.objects.select_for_update(no_key=True).get_or_create(
        web_account=web_account, profile=profile, defaults={'changed_by': actor},
    )
    c.require(association.state != 'ACTIVE', 'codex-web-association-already-active', 409)
    token = secrets.token_urlsafe(32)
    association.confirmation_digest = hashlib.sha256(token.encode()).hexdigest()
    association.expires_at = timezone.now() + timedelta(minutes=15)
    association.confirmed_at = None
    _record_transition(association, actor, 'PENDING')
    association.save()
    return {'id': association.pk, 'confirmation': token, 'expires_at': association.expires_at}


@transaction.atomic
def confirm_association(actor, data):
    c.require(set(data) == {'confirmation'} and isinstance(data['confirmation'], str)
              and 1 <= len(data['confirmation']) <= 128, 'codex-web-confirmation-invalid', 400)
    c.require(_profiles().filter(pk=actor.pk).exists(), 'codex-account-not-eligible', 403)
    now = timezone.now()
    association = CodexWebAssociation.objects.select_for_update().filter(
        confirmation_digest=hashlib.sha256(data['confirmation'].encode()).hexdigest(),
        profile=actor, web_account__in=_web_accounts(), state='PENDING', expires_at__gt=now,
    ).first()
    c.require(association is not None, 'codex-web-confirmation-unavailable', 404)
    association.confirmation_digest = None
    association.confirmed_at = now
    _record_transition(association, actor, 'CONFIRMED')
    association.save(update_fields=['confirmation_digest', 'confirmed_at', 'state', 'changed_by', 'changed_at', 'history'])
    return {'id': association.pk, 'web_account_id': association.web_account_id, 'state': association.state}


@transaction.atomic
def manage_association(actor, association_id, *, revoke):
    _web_admin(actor)
    association = CodexWebAssociation.objects.select_for_update(no_key=True).filter(pk=association_id).first()
    c.require(association is not None, 'codex-web-association-not-found', 404)
    if not revoke:
        c.require(association.state == 'CONFIRMED' and association.expires_at > timezone.now()
                  and _profiles().filter(pk=association.profile_id).exists()
                  and _web_accounts().filter(pk=association.web_account_id).exists(),
                  'codex-web-association-not-confirmed', 409)
    if revoke and association.state == 'REVOKED':
        return {'id': association.pk, 'state': association.state}
    _record_transition(association, actor, 'REVOKED' if revoke else 'ACTIVE')
    association.confirmation_digest = None
    association.save(update_fields=['state', 'confirmation_digest', 'changed_at', 'changed_by', 'history'])
    reconcile_ready_projects(association.web_account_id)
    return {'id': association.pk, 'state': association.state}


@transaction.atomic
def resolve_historical_creator(actor, project_id, web_account_id, evidence, revoked_profile_ids):
    _web_admin(actor)
    evidence = evidence.strip()
    c.require(10 <= len(evidence) <= 1000, 'codex-web-creation-evidence-required', 400)
    project = _created_ready_projects().select_for_update().filter(pk=c.identifier(project_id)).first()
    c.require(project is not None, 'project-not-found', 404)
    c.require(project.web_creator_id is None, 'codex-web-creator-already-verified', 409)
    web_account = _web_accounts().filter(pk=c.identifier(web_account_id)).first()
    c.require(web_account is not None, 'codex-web-account-not-eligible', 409)
    revoked_ids = {c.identifier(profile_id) for profile_id in revoked_profile_ids}
    c.require(_registered_profiles().filter(pk__in=revoked_ids).count() == len(revoked_ids),
              'codex-account-not-found', 404)
    for profile_id in sorted(revoked_ids):
        manage_project_read(actor, {'project_id': project.pk, 'actor_id': profile_id}, revoke=True)
    project.web_creator = web_account
    project.web_creator_verified_by = actor
    project.web_creator_verified_at = timezone.now()
    project.web_creator_evidence = evidence
    project.save(update_fields=['web_creator', 'web_creator_verified_by',
                                'web_creator_verified_at', 'web_creator_evidence'])
    reconcile_project(project.pk)
    return {'project_id': project.pk, 'web_account_id': web_account.pk}
