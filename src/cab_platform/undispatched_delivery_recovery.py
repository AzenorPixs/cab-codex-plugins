"""Reprendre un commit dont le dispatch n’a produit aucun effet."""
import os
import threading

from django.db import close_old_connections, transaction
from django.db.models import Q

from . import session_delivery as delivery
from .connector_process import alive, identity
from .core import commands as c
from .core.models import Event, GitDelivery, GitDeliveryStep, GitSessionEffect, Lease, Maintenance, Operation, TerminalGitCommit
from .core.models import ProjectArtifactBuild, ProjectForgeArtifactPublication
from .preexisting_git import git_guard


def snapshot(current, admission=None):
    """Constat CAS avant le seul effet de commit, sous le verrou Git CAB."""
    from .stage_protocol import KEY, _publication_snapshot
    from .requested_effects import pending

    run = current.run
    c.working(run)
    c.require(not run.review and not run.mandate.get('native_frozen_at'),
              'undispatched-commit-run-protected')
    c.require(current.plan.get('scope') == 'project' and current.plan.get('cicdf_prepared_version')
              and not current.plan.get('git_only') and not current.plan.get('preserve_version'),
              'undispatched-commit-scope-invalid')
    c.require(current.state == ('RUNNING' if admission else 'UNKNOWN')
              and not current.commit_oid and not current.tag_oid and current.git_index.state == 'OPEN',
              'undispatched-commit-state-protected')
    c.require(bool(current.executor) and (admission or not alive(current.executor)),
              'undispatched-commit-executor-protected')
    cab = run.configuration.get(KEY, {}).get('current', {})
    publication = cab.get('cab', {})
    c.require(cab.get('stage') == 11 and publication.get('state') == 'ADMITTED'
              and publication.get('reference') == current.plan.get('publication_ref')
              and not cab.get('validated'), 'undispatched-commit-stage-required')
    steps = {step.key: {'state': step.state, 'receipt': step.receipt}
             for step in current.steps.all()}
    version = steps['version']
    projection = steps['version-projection']
    c.require(version['state'] == projection['state'] == 'COMPLETED'
              and version['receipt'] == delivery.worktree_version_receipt(run, current.plan, current.version)
              and projection['receipt'].get('verified') is True, 'undispatched-commit-version-protected')
    original = {'state': 'RUNNING', 'receipt': {}}
    expected = ({'state': 'RUNNING', 'receipt': {'recovery_event': admission.pk}}
                if admission else original)
    c.require(steps['commit'] == expected
              and all(value == {'state': 'PENDING', 'receipt': {}} for key, value in steps.items()
                      if key not in ('version', 'version-projection', 'commit')),
              'undispatched-commit-steps-protected')
    project_id = current.project_id
    c.require(not pending(run) and not TerminalGitCommit.objects.filter(run=run).exists()
              and not Maintenance.objects.filter(state__in=('PREPARED','INSTALLING')).exists()
              and not GitDelivery.objects.filter(project_id=project_id, state__in=('PENDING','RUNNING','PARTIAL','UNKNOWN')).exclude(pk=current.pk).exists()
              and not GitSessionEffect.objects.filter(run__project_id=project_id).filter(
                  Q(created__gte=current.created) | Q(state__in=('INTENT','RUNNING','UNKNOWN'))).exists()
              and not Operation.objects.filter(run__project_id=project_id).exclude(state__in=c.TERMINAL).exists()
              and not Lease.objects.filter(run__project_id=project_id,state='HELD').exists()
              and not ProjectArtifactBuild.objects.filter(project_id=project_id,created__gte=current.created).exists()
              and not ProjectForgeArtifactPublication.objects.filter(project_id=project_id,created__gte=current.created).exists(),
              'undispatched-commit-concurrent-effects')
    observed = _publication_snapshot(run, publication)
    admitted = publication.get('admission_snapshot')
    c.require(observed == admitted and c.digest(current.plan['git']) == observed['git_sha256']
              and current.plan['source_revision'] == observed['revision'],
              'undispatched-commit-snapshot-divergent')
    steps['commit'] = original
    return {'delivery_id':current.pk,'run_id':run.run_id,'version':current.version,
            'plan_digest':c.digest(current.plan),'steps':steps,'snapshot':observed}


def worker(delivery_id, event_id, request_id):
    from .stage_substeps import phase

    close_old_connections()
    try:
        with git_guard():
            row=GitDelivery.objects.select_related('run__actor','run__project','project','git_index').get(pk=delivery_id)
            event=Event.objects.get(pk=event_id,run=row.run,kind='undispatched-commit-recovery-admitted')
            c.require(c.digest(snapshot(row,event)) == event.data['proof_digest'],
                      'undispatched-commit-snapshot-divergent')
            git=row.plan['git']
            receipt=delivery.commit_session(row.run.actor,{'project_id':row.project_id,
                'run_id':row.run.run_id,'request_id':request_id,'version':row.version,
                'expected_index_digest':git['index_digest']},full=git['full'],
                separate_reports=row.plan.get('separate_reports',False),
                publication_reports=git.get('publication_reports'))
        with transaction.atomic():
            row=GitDelivery.objects.select_for_update().get(pk=delivery_id)
            reference=f'undispatched-commit-recovery-{event_id}'
            phase(row.run,'publication',reference,'RUNNING',{'delivery_id':row.pk,'recovery_event':event_id})
            row.commit_oid=receipt['commit'];row.tag_oid=receipt['tag_oid'] or ''
            row.plan={**row.plan,'publication_ref':reference,'recovery_intent':event_id}
            row.save(update_fields=['commit_oid','tag_oid','plan','updated'])
        delivery._set_step(delivery_id,'commit','COMPLETED',receipt)
        delivery._continue_after_commit(delivery_id,receipt)
    except Exception as error:
        row=GitDelivery.objects.select_related('run').get(pk=delivery_id)
        c.event(row.run,'undispatched-commit-recovery-interrupted',{
            'admission_event':event_id,'error':getattr(error,'code',type(error).__name__)})
        delivery._set_delivery_state(delivery_id,'UNKNOWN')
    finally:
        close_old_connections()


def dispatch(actor, data):
    inspect=data['action']=='inspect_undispatched_commit'
    keys={'action','project_id','run_id','delivery_id'}
    if not inspect:
        keys.update(('request_id','expected_digest','authorization'))
    c.require(set(data)==keys and actor.active and actor.role=='admin' and actor.uid==0
              and type(data['delivery_id']) is int,'undispatched-commit-authority-required',403)
    with git_guard(), transaction.atomic():
        row=GitDelivery.objects.select_for_update(of=('self',)).select_related(
            'run__actor','run__project','project','git_index').get(pk=data['delivery_id'])
        c.require(row.project_id==data['project_id'] and row.run.run_id==data['run_id'],
                  'undispatched-commit-identity-divergent')
        if not inspect:
            key=c.identifier(data['request_id'])
            authorization=data['authorization']
            c.require(isinstance(authorization,str) and 20<=len(authorization)<=4000,
                      'undispatched-commit-authorization-required',400)
            prior=Event.objects.filter(run=row.run,kind='undispatched-commit-recovery-admitted',data__request_id=key).first()
            if prior:
                c.require(prior.data['request_digest']==c.digest(data),'undispatched-commit-request-conflict')
                return prior.data['receipt']
        proof=snapshot(row)
        proof_digest=c.digest(proof)
        if inspect:
            return {**proof,'expected_digest':proof_digest,'effects_issued':False}
        c.require(data['expected_digest']==proof_digest,'undispatched-commit-snapshot-divergent')
        receipt={'delivery_id':row.pk,'version':row.version,'request_id':key,
                 'original_state':'UNKNOWN','state':'ADMITTED','version_replayed':False}
        old_executor=row.executor
        c.event(row.run,'undispatched-commit-recovery-admitted',{
            'request_id':key,'request_digest':c.digest(data),'authority':actor.pk,
            'authorization':authorization,'proof':proof,'proof_digest':proof_digest,
            'original_executor':old_executor,'receipt':receipt})
        event=Event.objects.get(run=row.run,kind='undispatched-commit-recovery-admitted',data__request_id=key)
        step=GitDeliveryStep.objects.select_for_update().get(delivery=row,key='commit')
        step.receipt={'recovery_event':event.pk}
        step.save(update_fields=['receipt','updated'])
        row.state='RUNNING';row.executor=identity(os.getpid())
        row.save(update_fields=['state','executor','updated'])
        operation='RECOVER-'+c.digest([row.pk,key,proof_digest])[:64]
        def launch():
            try:
                threading.Thread(target=worker,args=(row.pk,event.pk,operation),daemon=True).start()
            except RuntimeError:
                delivery._set_delivery_state(row.pk,'UNKNOWN')
        transaction.on_commit(launch)
        return receipt
