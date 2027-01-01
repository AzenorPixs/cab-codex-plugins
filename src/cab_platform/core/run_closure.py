"""Clôture normale partagée par l'API et le worker CAB."""
import hashlib
from pathlib import Path
from django.db import transaction
from . import commands
from .models import Lease


TED_PROBE_CLOSURE = 'close-ted-exclusive-preflight-probe'
TED_PROBE_RECEIPT = 'ted-preflight-probe'
TED_PROBE_COMPLETION = 'complete-ted-preflight-probe-cycle'
TED_PROBE_COMPLETED = 'ted-preflight-probe-cycle-completed'
TED_EXCLUSIVE_REFUSAL = 'ted-deployment-reserved'


def ted_probe_refusal(run):
    from cab_platform.ted_host import state
    from .models import Event

    observed = state(run)
    intent = observed.get('web_preflight_intent')
    commands.require(isinstance(intent, str) and len(intent) == 64
                     and all(char in '0123456789abcdef' for char in intent)
                     and observed == {'state': 'REFUSED', 'reason': TED_EXCLUSIVE_REFUSAL,
                                      'web_preflight_intent': intent},
                     'ted-probe-refusal-unproven')
    native = Event.objects.filter(run=run, kind='ted-preflight').order_by('-pk').first()
    digest = commands.digest(observed)
    commands.require(native is not None and native.data == {
        'state': 'REFUSED', 'reason': TED_EXCLUSIVE_REFUSAL, 'actor': run.actor_id, 'digest': digest,
    }, 'ted-probe-refusal-unproven')
    return {'event': native.pk, 'reason': TED_EXCLUSIVE_REFUSAL,
            'intent': intent, 'receipt_digest': digest}


def ted_probe_closure_preview(run):
    from cab_platform.stage_actions import mandates_for
    from cab_platform.stage_reservations import current

    passage = current(run)
    criteria = run.mandate.get('criteria', [])
    commands.require(run.mode == 'direct' and run.state in ('WORKING', 'FINALIZATION_PENDING')
                     and not run.suspension and run.stage == passage.get('stage') == 1
                     and not passage.get('validated') and not run.review and 'TED' in mandates_for(run)
                     and len(criteria) == 1 and TED_EXCLUSIVE_REFUSAL in criteria[0]
                     and run.mandate.get('native_source') and not run.mandate.get('native_frozen_at')
                     and not run.mandate.get('legacy_snapshot_id'), 'ted-probe-closure-inadmissible')
    guard_ted_probe_effects(run)
    return {'action': TED_PROBE_CLOSURE, 'stage': run.stage, 'attempt': passage['attempt'],
            'refusal': ted_probe_refusal(run)}


def guard_ted_probe_effects(run, *, allow_session_archive=False, allow_archived_source=False):
    from cab_platform.git_workspaces import KEY as WORKTREE
    from .models import (
        FinalizationPlan, GitDelivery, GitFileReservation, GitSessionEffect, GitSessionIndex,
        ResourceReservation, SessionArchive, TerminalGitCommit, Workshop,
    )
    from .run_lifecycle import active_change, guard

    guard(run)
    active = active_change(run)
    commands.require(not active.exists()
                     and (allow_archived_source or not any((active.parent / 'archive').glob('????-??-??-' + run.change))),
                     'ted-probe-source-change-present')
    commands.require(WORKTREE not in run.configuration and not run.operation_set.exists()
                     and not run.finalization_evidence.exists()
                     and not FinalizationPlan.objects.filter(run=run).exclude(policy={}).exists()
                     and not GitSessionIndex.objects.filter(initial_run=run).exists()
                     and not GitSessionEffect.objects.filter(run=run).exists()
                     and not GitFileReservation.objects.filter(stage_run=run).exists()
                     and not GitDelivery.objects.filter(run=run).exists()
                     and not TerminalGitCommit.objects.filter(run=run).exists()
                     and not ResourceReservation.objects.filter(run=run).exists()
                     and not Lease.objects.filter(run=run).exists()
                     and not Workshop.objects.filter(run=run).exists()
                     and (allow_session_archive or not SessionArchive.objects.filter(run=run).exists()),
                     'ted-probe-effects-protected')


def close_ted_probe(run, proof, request_id):
    receipt = {'receipt_id': request_id, 'kind': TED_PROBE_RECEIPT, 'branch': 'TERMINÉ',
               'project_id': run.project_id, 'run_id': run.run_id, 'session_id': run.session_id,
               'generation': run.generation, 'stage': proof['stage'], 'attempt': proof['attempt'],
               'refusal': proof['refusal'], 'delivered': False, 'effects_issued': False}
    run.state = 'CLOSED'
    run.phase = 'CLOSED'
    run.review = {'closure': receipt}
    run.save(update_fields=['state', 'phase', 'review', 'updated'])
    commands.event(run, 'run-closed', receipt)
    return {'state': 'CLOSED', 'receipt': receipt}


def verify_ted_probe_closure(run, receipt):
    commands.require(run.stage == receipt.get('stage') == 1
                     and all(getattr(run, field) == receipt.get(field)
                             for field in ('project_id', 'run_id', 'session_id', 'generation'))
                     and ted_probe_refusal(run) == receipt.get('refusal')
                     and receipt.get('effects_issued') is False
                     and receipt.get('delivered') is False, 'ted-probe-closure-proof-divergent')


def ted_probe_completion_preview(run):
    from cab_platform.change_stage_metrics import keys_for
    from cab_platform.stage_reservations import current
    from .models import Event

    closure = run.review.get('closure', {})
    commands.require(run.mode == 'direct' and run.state == 'CLOSED' and not run.suspension
                     and closure.get('kind') == TED_PROBE_RECEIPT
                     and closure.get('branch') == 'TERMINÉ'
                     and run.mandate.get('native_source') and not run.mandate.get('legacy_snapshot_id'),
                     'ted-probe-completion-inadmissible')
    commands.require(not Event.objects.filter(run=run, kind=TED_PROBE_COMPLETED).exists(),
                     'ted-probe-cycle-already-complete')
    verify_ted_probe_closure(run, closure)
    passage = current(run)
    terminal = Event.objects.filter(run=run, kind='run-closed').order_by('-pk').first()
    commands.require(terminal is not None and terminal.data == closure
                     and closure.get('receipt_id') and passage.get('stage') == 1
                     and closure.get('attempt') == passage.get('attempt')
                     and not Event.objects.filter(run=run, kind='stage-agent-validated',
                                                  data__result__validated=True).exists(),
                     'ted-probe-closure-proof-divergent')
    guard_ted_probe_effects(run, allow_session_archive=True)
    attained = {
        'initialization': 'native-preflight',
        'preflight': 'native-preflight',
        'verification': 'verified-original-receipts-and-no-effects',
        'closure': 'original-closure',
    }
    dispositions = [
        {'stage': number, 'key': key, 'status': 'ATTESTED' if key in attained else 'WAIVED',
         'reason': attained.get(key, 'outside-preflight-only-scope')}
        for number, key in enumerate(keys_for(run), 1)
    ]
    return {'action': TED_PROBE_COMPLETION, 'closure_event': terminal.pk,
            'closure_receipt': closure['receipt_id'], 'closure_digest': commands.digest(closure),
            'refusal': closure['refusal'], 'dispositions': dispositions}


def complete_ted_probe_cycle(run, proof, request_id):
    receipt = {'receipt_id': request_id, 'proof': proof, 'effects_issued': False}
    commands.event(run, TED_PROBE_COMPLETED, receipt)
    return {'state': run.state, 'receipt': receipt}


def blocker_document(run,dependencies):
    commands.require(isinstance(dependencies,list) and 0<len(dependencies)<=20
                     and all(isinstance(item,str) and 0<len(item.strip())<=500 and len(item.splitlines())==1
                             for item in dependencies),'closure-dependencies-required',400)
    return (f'# Dépendances non satisfaites\n\nRUN : {run.run_id}\n\n'
            + ''.join(f'- {item.strip()}\n' for item in dependencies))



def blocked_worktree_intent(data):
    return commands.digest([data['receipt_id'], data.get('dependencies')])


def blocked_worktree_receipt(run, data):
    previous = run.review.get('closure')
    if previous is None:
        return None
    commands.require(
        previous.get('receipt_id') == data['receipt_id']
        and previous.get('branch') == data.get('branch') == 'BLOQUÉ'
        and previous.get('intent_digest') == blocked_worktree_intent(data),
        'closure-receipt-conflict',
    )
    return previous


def close_blocked_worktree(actor, candidate, data):
    from cab_platform import git_workspaces, stage_reservations
    from cab_platform.statistics_documents import read_source
    from cab_platform.ted_host import state as ted_state
    from . import statistics_service
    from .measurements import end_if_open
    from .models import GitFileReservation
    from .run_lifecycle import active_change, guard

    request_id = commands.identifier(data['receipt_id'])
    intent = blocked_worktree_intent(data)
    scope = {'run_id': candidate.run_id, 'project_id': candidate.project_id}
    with transaction.atomic():
        candidate = commands.run_scope(actor, **scope, lock=True)
        if previous := blocked_worktree_receipt(candidate, data):
            return previous
        guard(candidate, allow_measurement=True)
        commands.require(not candidate.suspension and candidate.state in
                         ('WORKING', 'FINALIZATION_PENDING', 'REVIEW_PENDING', 'ACCEPTED', 'BLOCKING'),
                         'run-not-working')
        commands.require(ted_state(candidate).get('state') in (None, 'REFUSED', 'RESTORED'),
                         'closure-effects-protected')
        workspace = git_workspaces.view(candidate)
        commands.require(workspace['state'] == 'PREPARED', 'git-worktree-identity-changed')
        source = {'root': workspace['root'], 'identity': workspace['identity']}
        root = Path(source['root'])
        active = active_change(candidate)
        commands.require(active.is_dir(), 'blockers-active-change-required')
        blocker = (active / 'BLOCKERS.md').relative_to(root).as_posix()
        report = (active / 'STATISTICS.md').relative_to(root).as_posix()
        for relative in (blocker, report):
            commands.safe_path(root, relative, exists=False)
        foreign = GitFileReservation.objects.filter(
            project=candidate.project, path__in=(blocker, report), active=True,
        ).exclude(git_index__session_id=candidate.coding_session_id)
        commands.require(not foreign.exists(), 'closure-document-reserved')
        dependencies = data.get('dependencies')
        if 'dependencies' in data:
            content = blocker_document(candidate, dependencies)
        else:
            commands.require((root / blocker).is_file(), 'blockers-proof-required')
            raw, _ = read_source(root, root / blocker, 1024 * 1024)
            dependencies = [line[2:] for line in raw.decode().splitlines() if line.startswith('- ')]
            content = None
        entry = stage_reservations.current(candidate)
        if stage_reservations.enabled(candidate) and entry.get('reservations', {}).get('write_paths'):
            commands.require(not stage_reservations.expiry_only(dependencies), 'stage-write-retry-required')
        pending = candidate.configuration.get('blocked_closure')
        commands.require(not pending or pending == intent, 'closure-receipt-conflict')
        candidate.configuration = {**candidate.configuration, 'blocked_closure': intent}
        candidate.state = 'BLOCKING'
        candidate.save(update_fields=['configuration', 'state', 'updated'])

    end_if_open(actor, candidate)
    result = statistics_service.sync_blocked_worktree(candidate, 'CLOSE-' + request_id, source, blocker, report, content)
    commands.require(result['state'] == 'COMPLETED', 'closure-statistics-job-unconfirmed')
    with transaction.atomic():
        current = commands.run_scope(actor, **scope, lock=True)
        if previous := blocked_worktree_receipt(current, data):
            return previous
        guard(current)
        workspace = git_workspaces.view(current)
        commands.require(current.state == 'BLOCKING' and workspace['state'] == 'PREPARED'
                         and workspace['root'] == source['root'] and workspace['identity'] == source['identity']
                         and active_change(current) == (root / blocker).parent,
                         'blockers-active-change-required')
        proofs = result['result']['private_reports']
        for relative in (blocker, report):
            raw, _ = read_source(root, root / relative)
            commands.require(hashlib.sha256(raw).hexdigest() == proofs[relative], 'closure-report-stale')
        receipt = {'receipt_id': request_id, 'branch': 'BLOQUÉ', 'intent_digest': intent, 'source': source,
                   'report': report, 'sha256': proofs[report], 'terminal_git': None,
                   'blockers': {'path': blocker, 'sha256': proofs[blocker]}}
        current.review['closure'] = receipt
        current.state = 'BLOCKED'
        current.save(update_fields=['review', 'state', 'updated'])
        commands.event(current, 'run-closed', receipt)
        return receipt


def close_normal(actor,data,*,automatic=False):
    from .measurements import end_if_open
    from .run_lifecycle import active_change,archive_state,guard
    candidate=commands.run_scope(actor,data['run_id'],data['project_id'])
    from cab_platform.stage_protocol import enabled
    commands.require(data.get('branch')!='TERMINÉ' or not enabled(candidate),'stage-use-closure-validation')
    if automatic:
        from .run_lifecycle import normal_valid
        normal_valid(candidate)
    previous=candidate.review.get('closure')
    if previous and previous.get('intent_digest'):
        return blocked_worktree_receipt(candidate, data)
    if data.get('branch') == 'BLOQUÉ':
        from cab_platform.git_workspaces import source_root
        if source_root(candidate) != Path(candidate.project.root):
            return close_blocked_worktree(actor, candidate, data)
    if previous and previous.get('receipt_id')==data.get('receipt_id'):
        commands.require(previous.get('branch')==data.get('branch'),'closure-receipt-conflict')
        if previous['branch']=='TERMINÉ':archive_state(candidate)
        return previous
    commands.require(not previous,'closure-receipt-conflict')
    commands.require(commands.no_pending(candidate) and not Lease.objects.filter(run=candidate,state='HELD').exists(),'closure-effects-protected')
    commands.require(data['branch'] in ('TERMINÉ','BLOQUÉ'),'closure-branch-invalid',400)
    request_id=commands.identifier(data['receipt_id'])
    blocker=None
    blocker_written=None
    if data['branch']=='TERMINÉ':
        commands.require(candidate.state=='ACCEPTED','final-acceptance-required')
        archive_state(candidate)
    else:
        with transaction.atomic():
            candidate=commands.run_scope(actor,data['run_id'],data['project_id'],lock=True)
            guard(candidate,allow_measurement=True)
            commands.require(not candidate.review.get('closure') and not candidate.suspension
                             and candidate.state in ('WORKING','FINALIZATION_PENDING','REVIEW_PENDING','ACCEPTED','BLOCKING'),
                             'run-not-working')
            active=active_change(candidate)
            commands.require(active.is_dir(),'blockers-active-change-required')
            relative=str((active/'BLOCKERS.md').relative_to(candidate.project.root))
            commands.safe_path(Path(candidate.project.root),relative,exists=False)
            from cab_platform import stage_reservations
            entry = stage_reservations.current(candidate)
            if stage_reservations.enabled(candidate) and entry.get('reservations', {}).get('write_paths'):
                dependencies = data.get('dependencies')
                if dependencies is None and (active/'BLOCKERS.md').is_file():
                    from cab_platform.statistics_documents import read_source
                    content, _ = read_source(Path(candidate.project.root), active/'BLOCKERS.md', 1024*1024)
                    dependencies = [line[2:] for line in content.decode('utf-8').splitlines() if line.startswith('- ')]
                commands.require(not stage_reservations.expiry_only(dependencies),
                                 'stage-write-retry-required')
            from .models import GitFileReservation
            commands.require(not GitFileReservation.objects.filter(project=candidate.project,path=relative,active=True)
                             .exclude(git_index__session_id=candidate.coding_session_id).exists(),'closure-document-reserved')
            if 'dependencies' in data:
                blocker=(relative,blocker_document(candidate,data['dependencies']))
                from cab_platform.stage_actions import blocker_observer
                blocker_written=blocker_observer(candidate,request_id)
            else:
                commands.require((active/'BLOCKERS.md').is_file(),'blockers-proof-required')
            fingerprint=commands.digest([request_id,blocker])
            pending=candidate.configuration.get('blocked_closure')
            commands.require(not pending or pending==fingerprint,'closure-receipt-conflict')
            candidate.configuration={**candidate.configuration,'blocked_closure':fingerprint}
            candidate.state='BLOCKING'
            candidate.save(update_fields=['configuration','state','updated'])
    end_if_open(actor,candidate)
    from . import statistics_service
    result=statistics_service.sync(candidate.project,'CLOSE-'+request_id,generate=candidate.change,blocker=blocker,
                                   **({'blocker_written':blocker_written} if blocker_written else {}))
    commands.require(result['state']=='COMPLETED','closure-statistics-job-unconfirmed')
    candidate.change_record.refresh_from_db()
    source=candidate.change_record.local_sources.filter(present=True).order_by('archived','-path').first()
    commands.require(source is not None and (data['branch']!='TERMINÉ' or source.archived),'closure-archive-required')
    data={**data,'report':source.path+'/STATISTICS.md'}
    candidate_report=commands.safe_path(Path(candidate.project.root),data['report'])
    data['sha256']=hashlib.sha256(candidate_report.read_bytes()).hexdigest()
    commands.require(candidate_report.name=='STATISTICS.md' and candidate.change in candidate_report.parent.name,'closure-report-outside-change')
    commands.require(hashlib.sha256(candidate_report.read_bytes()).hexdigest()==data['sha256'],'closure-report-stale')
    if data['branch']=='BLOQUÉ':commands.require((candidate_report.parent/'BLOCKERS.md').is_file(),'blockers-proof-required')
    from cab_platform.closure_git import complete
    terminal=complete(candidate,data['branch'],source.path)
    if terminal:data={**data,'sha256':terminal['documents'][data['report']]['sha256']}
    with transaction.atomic():
        r=commands.run_scope(actor,data['run_id'],data['project_id'],lock=True)
        commands.require(commands.no_pending(r) and not Lease.objects.filter(run=r,state='HELD').exists(),'closure-effects-protected')
        if automatic:normal_valid(r)
        branch=data['branch'];commands.require(branch in ('TERMINÉ','BLOQUÉ'),'closure-branch-invalid',400)
        if branch=='TERMINÉ':
            commands.require(r.state=='ACCEPTED','final-acceptance-required')
            archive_state(r)
        report=commands.safe_path(Path(r.project.root),data['report'])
        commands.require(report.name=='STATISTICS.md' and r.change in report.parent.name,'closure-report-outside-change')
        if branch=='BLOQUÉ':
            commands.require(r.state=='BLOCKING' and active_change(r)==report.parent,'blockers-active-change-required')
            commands.require((report.parent/'BLOCKERS.md').is_file(),'blockers-proof-required')
        sha=data['sha256'] if terminal else hashlib.sha256(report.read_bytes()).hexdigest();commands.require(sha==data['sha256'],'closure-report-stale')
        receipt={'receipt_id':request_id,'branch':branch,'report':data['report'],'sha256':sha,'terminal_git':terminal}
        if branch=='BLOQUÉ':
            from cab_platform.statistics_documents import read_source
            raw,_=read_source(Path(r.project.root),report.parent/'BLOCKERS.md',1024*1024)
            commands.require(raw.strip(),'blockers-proof-required')
            receipt['blockers']={'path':str((report.parent/'BLOCKERS.md').relative_to(r.project.root)),
                                 'sha256':hashlib.sha256(raw).hexdigest()}
        previous=r.review.get('closure');commands.require(previous is None or previous==receipt,'closure-receipt-conflict')
        r.review['closure']=receipt;r.state='CLOSED' if branch=='TERMINÉ' else 'BLOCKED';r.stage=r.cycle_steps if branch=='TERMINÉ' else r.stage;r.suspension='';r.save();commands.event(r,'run-closed',receipt)
        return receipt
