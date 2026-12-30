"""Clôture documentaire explicite ; aucune acceptation de tests rétroactive."""
import re
from datetime import date
from pathlib import Path
from django.db import transaction
from django.utils import timezone
from cab_platform.statistics_documents import read_source,sha
from . import commands as c,monitor
from .models import Lease,MeasurementPeriod,Operation


def scoped(actor,data,lock=False):
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=lock,owner=False)
    c.require(actor.pk==run.actor_id or actor.role=='admin','historical-authority-required',403)
    return run


def _archive_target(run, archive, root):
    c.require(isinstance(archive,str) and re.fullmatch(r'openspec/changes/archive/\d{4}-\d{2}-\d{2}-'+re.escape(run.change),archive),'historical-archive-invalid',400)
    try:date.fromisoformat(Path(archive).name[:10])
    except ValueError:raise c.Refused('historical-archive-invalid',400) from None
    active=c.safe_path(root,'openspec/changes/'+run.change,exists=False)
    c.require(not active.exists(),'historical-source-active')
    target=c.safe_path(root,archive)
    candidates=list((root/'openspec/changes/archive').glob('????-??-??-'+run.change))
    c.require(candidates==[target],'historical-archive-ambiguous')
    return target


def inspect_run(run,archive: str) -> dict:
    c.require(run.mode=='direct','historical-direct-required')
    c.working(run)
    c.require(c.no_pending(run) and not Lease.objects.filter(run=run,state='HELD').exists(),'historical-effects-protected')
    c.require(not MeasurementPeriod.objects.filter(run=run,ended__isnull=True).exists(),'historical-measurement-open')
    root = Path(run.project.root)
    target = _archive_target(run, archive, root)
    proofs={}
    try:
        for name in ('proposal.md','tasks.md','review.md','STATISTICS.md'):
            raw,_=read_source(root,target/name,1024*1024 if name!='STATISTICS.md' else 8*1024*1024)
            c.require(raw.strip(),'historical-proof-empty')
            proofs[name]={'path':archive+'/'+name,'sha256':sha(raw)}
    except (OSError,ValueError,UnicodeError) as error:
        raise c.Refused('historical-proof-unavailable') from error
    # L'observateur existant exclut les cases d'exemples dans les blocs de code.
    from types import SimpleNamespace
    observed=monitor.observe_tasks(SimpleNamespace(project=run.project,identifier=run.change,source_path=archive+'/tasks.md'))
    c.require(observed.get('source_state')=='archived' and observed.get('tasks_total',0)>0 and observed['tasks_done']==observed['tasks_total'],'historical-tasks-incomplete')
    c.require(observed['tasks_sha256']==proofs['tasks.md']['sha256'],'historical-proof-changed')
    snapshot={'project_id':run.project_id,'run_id':run.run_id,'session_id':run.session_id,'generation':run.generation,'archive_path':archive,'framing_digest':run.mandate.get('framing_digest'),'review_digest':c.digest(run.review),'tasks_done':observed['tasks_done'],'tasks_total':observed['tasks_total'],'proofs':proofs,'operations':list(Operation.objects.filter(run=run).order_by('pk').values('request_id','state','receipt_digest','dispatched'))}
    return {**snapshot,'evidence_digest':c.digest(snapshot),'kind':'historical','qualification':'documentary-only','tests_replayed':False,'normal_acceptance':False}



def _related_delivery(run, delivery_id):
    from .models import GitDelivery, SystemUpdate
    from .run_lifecycle import terminal_proof

    c.require(type(delivery_id) is int and delivery_id > 0, 'historical-delivery-invalid', 400)
    delivery = GitDelivery.objects.filter(pk=delivery_id, project=run.project, state='COMPLETED',
                                          run__state='CLOSED').select_related('run').first()
    c.require(delivery is not None and delivery.run_id != run.pk and delivery.run.created > run.created
              and delivery.run.actor_id == run.actor_id and delivery.run.session_id == run.session_id
              and re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', delivery.commit_oid) and delivery.tag_oid,
              'historical-delivery-unproven')
    terminal = terminal_proof(delivery.run)
    official = terminal.get('receipt', {})
    c.require(terminal['kind'] == 'normal' and official.get('delivered') is True
              and official.get('source_revision') == delivery.plan.get('source_revision'),
              'historical-delivery-unproven')
    steps = {step.key: step for step in delivery.steps.all()}
    forges = {forge['name'] for forge in delivery.plan.get('forges', ())}
    c.require(forges and all(
        (step := steps.get('verify:' + forge)) is not None and step.state == 'COMPLETED'
        and step.receipt.get('verified') is True and step.receipt.get('commit') == delivery.commit_oid
        and step.receipt.get('tag') == delivery.version for forge in forges
    ), 'historical-delivery-forges-unproven')
    package = steps.get('verify:package')
    package_sha = package.receipt.get('package_sha256', '') if package else ''
    update_id = delivery.run.configuration.get('post_close_update', {}).get('request_id')
    proof = {'delivery_id': delivery.pk, 'package_sha256': package_sha, 'closure_receipt': official['receipt_id']}
    c.require(package is not None and package.state == 'COMPLETED' and package.receipt.get('verified') is True
              and re.fullmatch(r'[a-f0-9]{64}', package_sha)
              and official.get('artifact_groups', {}).get('package') == package_sha
              and SystemUpdate.objects.filter(pk=update_id, state='OK', target_version=delivery.version,
                                              result__verified=True, result__delivery_proof=proof).exists(),
              'historical-delivery-package-unproven')
    return delivery, {**proof, 'commit': delivery.commit_oid, 'version': delivery.version,
                      'run_id': delivery.run.run_id, 'update_request_id': update_id, 'forges': sorted(forges)}


def _worktree_coverage(run, root, target, delivery, options, env):
    from cab_platform.git_commit_remove import run as git
    from .models import GitSessionIndex

    index = GitSessionIndex.objects.filter(initial_run=run, change_id=run.change_record_id,
                                           session_id=run.coding_session_id, state__in=('PENDING', 'RELEASED')).first()
    written = index.origin.get('finished_writes', {}) if index else {}
    c.require(0 < len(written) <= 128 and all(isinstance(item, dict) for item in written.values()),
              'historical-worktree-writes-unproven')
    documents, coverage = {}, {}
    archive_prefix = 'openspec/changes/' + run.change + '/'
    for name, witness in sorted(written.items()):
        c.require(any(name == path or name.startswith(path + '/') for path in run.mandate['paths']),
                  'historical-worktree-writes-unproven')
        size, expected = witness.get('size'), witness.get('sha256', '')
        c.require(type(size) is int and 0 <= size <= 4 * 1024 * 1024 and re.fullmatch(r'[0-9a-f]{64}', expected),
                  'historical-worktree-writes-unproven')
        if name.startswith(archive_prefix):
            relative = name.removeprefix(archive_prefix)
            try:
                raw, _ = read_source(root, c.safe_path(root, str((target / relative).relative_to(root))), 4 * 1024 * 1024)
            except (OSError, ValueError, UnicodeError) as error:
                raise c.Refused('historical-proof-unavailable') from error
            documents[relative] = raw
        else:
            c.safe_path(Path(run.project.root), name, exists=False)
            spec = delivery.commit_oid + ':' + name
            measured = git(run.project, options, env, 'cat-file', '-s', spec)
            c.require(measured.returncode == 0 and measured.stdout.strip() == str(size).encode('ascii'),
                      'historical-worktree-file-divergent', details={'path': name})
            result = git(run.project, options, env, 'cat-file', 'blob', spec)
            c.require(result.returncode == 0, 'historical-worktree-file-divergent', details={'path': name})
            raw = result.stdout
        c.require(len(raw) == size and sha(raw) == expected,
                  'historical-worktree-file-divergent', details={'path': name})
        coverage[name] = expected
    c.require({'proposal.md', 'tasks.md'} <= documents.keys()
              and documents['proposal.md'].strip() and len(coverage) > len(documents),
              'historical-worktree-archive-incomplete')
    tasks = monitor.parse_tasks(documents['tasks.md'])
    c.require(tasks and all(task['completed'] for task in tasks), 'historical-tasks-incomplete')
    return coverage, len(tasks)


def _worktree_qualifications(run):
    from .models import FinalizationPlan

    plan = FinalizationPlan.objects.filter(run=run).first()
    c.require(plan is not None and plan.digest == c.digest(plan.policy) and not plan.receipt,
              'historical-worktree-run-protected')
    operations = []
    for check in plan.policy.get('checks', ()):
        operation = run.operation_set.filter(state='COMPLETED', receipt__exit_code=0,
                                             request__argv=check['argv']).order_by('-pk').first()
        c.require(operation is not None and operation.receipt_digest == c.digest(operation.receipt),
                  'historical-worktree-check-unproven')
        operations.append({'request_id': operation.request_id, 'receipt_digest': operation.receipt_digest,
                           'source_revision': operation.source_revision})
    c.require(operations, 'historical-worktree-check-unproven')
    return plan.digest, operations


def inspect_worktree_delivery(run, archive, worktree_root, delivery_id):
    """Observe une preuve historique sans attribuer une livraison au RUN couvert."""
    import os
    from cab_platform.git_commit_remove import context, run as git
    from cab_platform.git_workspaces import identity
    from .models import GitDelivery, GitFileReservation, ResourceReservation
    from .run_lifecycle import guard

    c.require(run.mode == 'direct' and not run.suspension and not run.review.get('closure')
              and not run.configuration.get('git_worktree'), 'historical-worktree-run-protected')
    c.working(run)
    guard(run)
    c.require(not ResourceReservation.objects.filter(run=run, expires__gt=timezone.now()).exists()
              and not GitFileReservation.objects.filter(stage_run=run, active=True).exists()
              and not GitFileReservation.objects.filter(git_index__initial_run=run, active=True).exists()
              and not GitDelivery.objects.filter(run=run).exists(), 'historical-effects-protected')
    observed = identity(run, worktree_root) if isinstance(worktree_root, str) else None
    c.require(observed is not None and worktree_root != run.project.root, 'historical-worktree-invalid')
    root = Path(worktree_root)
    target = _archive_target(run, archive, root)
    delivery, reused = _related_delivery(run, delivery_id)
    options, env = context(run.project)
    listed = git(run.project, options, env, 'worktree', 'list', '--porcelain', '-z')
    entry = b'worktree ' + os.fsencode(worktree_root)
    matches = [row.split(b'\0') for row in listed.stdout.split(b'\0\0') if row.split(b'\0', 1)[0] == entry]
    c.require(listed.returncode == 0 and len(matches) == 1 and b'detached' in matches[0]
              and ('HEAD ' + delivery.commit_oid).encode('ascii') in matches[0],
              'historical-worktree-head-divergent')
    coverage, total = _worktree_coverage(run, root, target, delivery, options, env)
    policy_digest, operations = _worktree_qualifications(run)
    worktree = {'root': worktree_root, 'identity': observed, 'branch': '',
                'base': delivery.commit_oid, 'target': delivery.plan['git']['branch'], 'run_id': run.run_id}
    snapshot = {
        'project_id': run.project_id, 'run_id': run.run_id, 'session_id': run.session_id,
        'generation': run.generation, 'archive_path': archive, 'worktree': worktree,
        'framing_digest': run.mandate['framing_digest'], 'review_digest': c.digest(run.review),
        'policy_digest': policy_digest, 'tasks_done': total, 'tasks_total': total,
        'coverage': coverage, 'operations': operations, 'reused_delivery': reused,
    }
    return {**snapshot, 'evidence_digest': c.digest(snapshot), 'kind': 'historical',
            'qualification': 'documentary-only', 'tests_replayed': False, 'normal_acceptance': False}


def _worktree_fields(actor, data, fields):
    keys = {'worktree_root', 'delivery_id'}
    if not keys.intersection(data):
        return {}
    c.require(actor.pk == 'system-admin' and actor.uid == 0 and set(data) == fields | keys,
              'historical-worktree-authority-required', 403)
    return {key: data[key] for key in keys}


def inspect(actor,data) -> dict:
    run = scoped(actor,data)
    worktree = _worktree_fields(actor, data, {'project_id','run_id','archive_path'})
    if worktree:
        return inspect_worktree_delivery(run, data['archive_path'], **worktree)
    return inspect_run(run,data['archive_path'])


def close(actor,data) -> dict:
    if 'worktree_root' in data or 'delivery_id' in data:
        from cab_platform.preexisting_git import git_guard

        with git_guard():
            return _close(actor,data)
    return _close(actor,data)


@transaction.atomic
def _close(actor,data) -> dict:
    run=scoped(actor,data,lock=True)
    receipt_id=c.identifier(data['receipt_id'])
    reason=data.get('reason');authorization=data.get('authorization')
    c.require(isinstance(reason,str) and 10<=len(reason.strip())<=4000,'historical-reason-required',400)
    c.require(isinstance(authorization,str) and 10<=len(authorization.strip())<=2000 and data.get('developer_authorized') is True,'historical-authorization-required',400)
    request={key:data[key] for key in ('archive_path','evidence_digest','reason','authorization','developer_authorized')}
    worktree = _worktree_fields(actor, data, set(request) | {'project_id','run_id','receipt_id'})
    request.update(worktree)
    request_digest=c.digest(request)
    previous=run.review.get('closure')
    if previous:
        c.require(previous.get('kind')=='historical' and previous.get('receipt_id')==receipt_id and previous.get('request_digest')==request_digest,'closure-receipt-conflict')
        return previous
    if worktree:
        evidence = inspect_worktree_delivery(run, data['archive_path'], **worktree)
    else:
        evidence = inspect_run(run,data['archive_path'])
    c.require(evidence['evidence_digest']==data['evidence_digest'],'historical-evidence-stale')
    from cab_platform.session_stage_progress import require_complete_archive
    require_complete_archive(run)
    receipt={'receipt_id':receipt_id,'kind':'historical','branch':'HISTORIQUE','actor':actor.pk,'at':timezone.now().isoformat(),'authorization':authorization,'reason':reason,'request_digest':request_digest,'evidence':evidence,'normal_acceptance':False,'tests_replayed':False,'limits':['Les preuves de tests et de livraison sont documentaires ; aucun résultat courant reconstruit.']}
    update_fields = ['review','state','stage','phase','updated']
    if worktree:
        plan = run.finalization_plan
        receipt.update(archive_path=evidence['archive_path'], policy_digest=plan.digest,
                       reused_delivery=evidence['reused_delivery'], delivered=False,
                       limits=["Clôture documentaire. Les sources couvertes ont été publiées par un autre RUN.",
                               "L’archive documentaire a été conservée dans un worktree."])
        run.configuration = {**run.configuration, 'git_worktree': evidence['worktree']}
        update_fields.append('configuration')
        plan.receipt, plan.phase, plan.missing = receipt, 'CLOSED', []
        plan.save(update_fields=['receipt','phase','missing','updated'])
    run.review={**run.review,'closure':receipt};run.state='CLOSED';run.stage=11;run.phase='HISTORICAL'
    run.save(update_fields=update_fields)
    c.event(run,'run-closed',receipt)
    return receipt
