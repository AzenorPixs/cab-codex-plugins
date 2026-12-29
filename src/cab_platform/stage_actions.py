"""Matérialisation des seules actions observées sur un passage d’étape."""

from django.db import transaction
from django.utils import timezone

from .change_stage_metrics import keys_for, finish_iteration, refresh_total
from .core import commands as c
from .core.models import ChangeStage, ChangeStageIteration, Event, Operation, Run
from .logging import redact

AGENT_ACTIONS = {
    'initialization': {'mandats': 'Validation des mandats de la session', 'prevol': 'Prévol validé'},
    'analysis': {'constat': 'Constat validé', 'cause': 'Cause confirmée', 'impact': 'Impact vérifié'},
    'framing': {'perimetre': 'Périmètre validé', 'decision': 'Décision de cadrage confirmée'},
    'specification': {'specification': 'Spécification validée', 'criteres': 'Critères vérifiés'},
    'version-skill': {'version': 'Version contrôlée'},
    'implementation': {'unite': 'Travaux validés', 'integrite': 'Intégrité vérifiée'},
    'verification': {'resultat': 'Résultats de vérification contrôlés'},
    'review': {'revue': 'Revue effectuée', 'ecart': 'Écart vérifié'},
    'archival': {'archive': 'Archive contrôlée'},
    'cleanup': {'inventaire': 'Inventaire du projet examiné',
                'preparer-requalification': 'Atelier de requalification préparé',
                'requalifier': 'Contrôles après retrait en file'},
    'statistics': {'rapport': 'Rapport statistique contrôlé'},
    'publication': {'publication': 'Publication contrôlée', 'artefact': 'Artefact contrôlé'},
    'closure': {'dossier': 'Dossier de clôture contrôlé',
                'preparer-cloture': 'Atelier de requalification préparé en clôture',
                'requalifier-cloture': 'Contrôle de clôture remis en file'},
}

# Clé, libellé et étape fixe. None désigne le passage actif au moment du reçu.
CAB_EVENTS = {
    'run-created': ('run-ouvert', 'RUN enregistré', 'initialization'),
    'native-source-bound': ('liaison-native', 'Source native rattachée', 'initialization'),
    'git-files-reserved': ('reservation', 'Fichiers réservés', None),
    'git-stage-completed': ('indexation', 'Index CAB validé', None),
    'finalization-configured': ('contrat', 'Contrat de preuves enregistré', None),
    'package-version-prepared': ('alignement', 'Versions publiques alignées', 'version-skill'),
    'review-requested': ('revue-demandee', 'Dossier de revue remis', None),
    'mandate-archive-reconciled': ('rattachement', 'Archive rattachée au RUN', 'archival'),
    'statistics-inputs-frozen': ('gel', 'Données des statistiques figées', 'statistics'),
    'statistics-phase-validated': ('rapport-valide', 'Rapports statistiques validés', 'statistics'),
    'statistics-phase-failed': ('rapport-echec', 'Rapports statistiques en échec', 'statistics'),
    'run-cleanup-workshop-removed': ('atelier', 'Atelier du RUN nettoyé', 'cleanup'),
    'run-cleanup-resources': ('restitution', 'Ressources du RUN restituées', 'cleanup'),
    'stage-cab-publication-admitted': ('livraison-admise', 'Livraison prise en charge', 'publication'),
    'finalization-started': ('preuves', 'Preuves de clôture validées', 'closure'),
    'run-closed': ('sceau', 'Reçu de clôture enregistré', 'closure'),
}

AGENT_EVENTS = {
    'version-skill-acknowledged': ('lecture-version', 'Lecture du skill Version confirmée', 'version-skill'),
    'version-proposed': ('version-proposee', 'Version proposée', 'version-skill'),
    'version-retained': ('version-conservee', 'Version courante conservée', 'version-skill'),
    'delivery-version-selected': ('version-retenue', 'Version de livraison retenue', None),
    'review-decided': ('decision-revue', 'Décision de revue enregistrée', None),
    'exception-decided': ('decision-exception', 'Décision sur une exception enregistrée', None),
}


def normalize_mandates(values, *, limit=32):
    import re
    c.require(isinstance(values,list) and 0 < len(values) <= limit
              and all(isinstance(value,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}',value)
                      for value in values) and len(set(values))==len(values),
              'stage-mandates-invalid',400)
    return values


def mandates_for(run):
    return [*(run.mandate.get('mandates') or ['CAB']), *run.configuration.get('added_mandates', [])]


@transaction.atomic
def add_mandates(actor, data):
    from .stage_protocol import authority, enabled
    from .publication_boundary import frozen
    c.require(set(data)=={'project_id','run_id','request_id','mandates','authorization'},
              'stage-mandate-add-fields-invalid',400)
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.require(enabled(run) and authority(actor,run),'stage-agent-authority-required',403)
    key=c.identifier(data['request_id'])
    fingerprint=c.digest(data)
    prior=Event.objects.filter(run=run,kind='run-mandates-added',data__request_id=key).first()
    if prior:
        c.require(prior.data['fingerprint']==fingerprint,'stage-mandate-add-request-conflict')
        return prior.data['result']
    c.require(run.state=='WORKING' and not run.suspension and not frozen(run)
              and not run.review and c.no_pending(run),'stage-mandate-add-protected')
    authorization=data['authorization']
    c.require(isinstance(authorization,str) and 20<=len(authorization.strip())<=1000,
              'stage-mandate-authorization-required',400)
    requested=normalize_mandates(data['mandates'])
    from .ted_recipe import enabled as private_recipe
    c.require(not private_recipe(run), 'ted-recipe-mandates-frozen', 403)
    if run.configuration.get('archive_revalidation'):
        c.validate_revalidation_mandates(requested)
    if run.configuration.get('refactoring'):
        from .core.change_refactoring import MANDATES
        c.require(set(requested) <= MANDATES, 'refactoring-profile-invalid', 400)
    before=mandates_for(run)
    names=[name.casefold() for name in requested]
    c.require('cabu' not in names,'host-update-outside-change-cycle',400)
    if 'ted' in names:
        from .ted_host import work_started
        c.require('TED' in requested and run.stage == 1 and not work_started(run)
                  and not (_current(run) or {}).get('validated')
                  and not run.configuration.get('ted'),'ted-initialization-required',409)
    if 'nv' in names:
        from .change_stage_metrics import PROFILE, number_for
        from .version_skill import rule
        if rule(run, mandates=[*before, *requested])['mode'] == 'preserve':
            c.require(rule(run)['mode'] in ('explicit', 'preserve') or (
                run.configuration.get('cycle_profile') == PROFILE and run.stage < number_for(run, 'version-skill')
                and not Event.objects.filter(run=run, kind__in=(
                    'version-proposed', 'delivery-version-selected', 'package-version-preparing')).exists()),
                'session-nv-framing-required', 409)
    c.require(len(before)+len(requested)<=32 and len(set(names))==len(names)
              and not set(names)&{name.casefold() for name in before},'stage-mandates-divergent',409)
    current=_current(run)
    at=timezone.now()
    name=_stage_name(run)
    parent=_parent(run,name,at,latest=True) if current and name else None
    c.require(parent is not None,'stage-parent-not-observed')
    note=redact(authorization.strip())
    run.configuration={**run.configuration,'added_mandates':[*run.configuration.get('added_mandates',[]),*requested]}
    from .git_workspaces import FULL_DELIVERY_MANDATES
    full_mandates = {name.upper() for name in requested} & FULL_DELIVERY_MANDATES
    if full_mandates:
        run.configuration['worktree_required'] = False
        if 'CICDF' in full_mandates and run.configuration.get('stage_reservations'):
            run.configuration['concurrent_delivery'] = True
    if 'catalog_actions' in run.configuration:
        from .action_catalog import selection
        run.configuration['catalog_actions'] += selection([], requested, require_prompt=False)
    run.save(update_fields=['configuration','updated'])
    receipt={'attempt':current['attempt'],'request_id':key,'actor':actor.pk,'mandates':requested,'note':note}
    row=_capture(run,parent,'mandats-ajoutes','Mandats ajoutés à la session','agent','mandate-add:'+key,at,'COMPLETED',receipt)
    result={'id':row.pk,'added':requested,'mandates':mandates_for(run),'at':at.isoformat()}
    if 'catalog_actions' in run.configuration:
        result['catalog_actions'] = run.configuration['catalog_actions']
    c.event(run,'run-mandates-added',{'request_id':key,'fingerprint':fingerprint,'actor':actor.pk,
                                    'before':before,'authorization':note,'result':result})
    return result


def _current(run):
    return run.configuration.get('stage_protocol', {}).get('current') or {}


def _parent(run, name, when, *, latest=False):
    rows=ChangeStageIteration.objects.filter(run=run,stage__key=name,parent__isnull=True,
                                            started_at__isnull=False)
    if not latest:
        from django.db.models import Q
        rows=rows.filter(started_at__lte=when).filter(Q(ended_at__isnull=True)|Q(ended_at__gte=when))
    return rows.order_by('-started_at','-pk').first()


def _stage_name(run):
    from .change_stage_metrics import keys_for
    keys=keys_for(run)
    return keys[run.stage-1] if run.stage and 0 < run.stage <= len(keys) else None


def _capture(run, parent, key, label, source, reference, at, state, receipt):
    """Un point de validation n’invente pas une heure de début."""
    ref=c.digest([run.pk,'observed-action',reference])
    row=ChangeStageIteration.objects.filter(run=run,reference=ref).first()
    if row and row.ended_at is not None:
        return row
    if row is None:
        if parent is None:
            return None
        stage,_=ChangeStage.objects.get_or_create(change_id=parent.stage.change_id,
                       key=f'{parent.stage.key}.action-{key}',defaults={'parent':parent.stage})
        row=ChangeStageIteration.objects.create(run=run,stage=stage,parent=parent,cycle=parent.cycle,
            reference=ref,state=state,description=label,description_source=source,
            started_at=at,
            iteration_number=stage.iterations.filter(run=run).count()+1,receipt=receipt)
    elif state!='RUNNING':
        row.receipt={**row.receipt,**receipt}
        row.save(update_fields=['receipt'])
    if state in ('COMPLETED','FAILED','CANCELLED'):
        finish_iteration(row,at,'action-receipt',state)
    elif state!='RUNNING':
        row.state=state
        row.save(update_fields=['state'])
        refresh_total(row.stage_id)
    else:
        refresh_total(row.stage_id)
    return row


def _simple(run,event,definition,source,*,parent=None,latest=False):
    key,label,fixed=definition
    name=fixed or _stage_name(run)
    parent=parent or (_parent(run,name,event.created,latest=latest) if name else None)
    receipt={'event_id':event.pk}
    if event.data.get('decision') in ('accept','changes-requested','allow','deny','reject'):
        receipt['decision']=event.data['decision']
    if isinstance(event.data.get('receipt_id'),str):
        receipt['receipt_id']=event.data['receipt_id']
    rejected=receipt.get('decision') in ('changes-requested','deny','reject')
    return _capture(run,parent,key,label,source,str(event.pk),event.created,
                    'FAILED' if rejected or key=='rapport-echec' else 'COMPLETED',receipt)


def ted_preflight_note(record):
    if record.get('state') == 'ACTIVE':
        if record.get('test_target') == 'active-host':
            return 'Accepté · Essais sur le déploiement actif'
        return 'Accepté · Essais sur le candidat'
    if record.get('state') == 'REFUSED':
        return f"Refusé · {record.get('reason') or 'Motif indisponible'} · TED suspendu"
    if record.get('state') == 'FALLBACK':
        reason = record.get('reason') or 'Motif indisponible'
        note = f'Refusé · {reason} · Essais en atelier'
        if record.get('installed_version'):
            note += f" · Portail installé {record['installed_version']}"
        return note
    return None


def _ted_preflight(run, event, *, parent=None):
    note = ted_preflight_note(event.data)
    if note is None:
        return
    parent = parent or _parent(run, 'initialization', event.created)
    _capture(run, parent, 'ted-preflight', 'Prévol TED', 'cab', str(event.pk),
             event.created, 'FAILED' if event.data['state'] in ('REFUSED', 'FALLBACK') else 'COMPLETED',
             {'event_id': event.pk, 'state': event.data['state'], 'note': note})


def _operation(run,event):
    request_id=event.data.get('request_id')
    if not isinstance(request_id,str) or not request_id:
        return
    receipt={'event_id':event.pk,'request_id':request_id}
    if event.kind=='operation-dispatched':
        name=_stage_name(run)
        operation=Operation.objects.filter(run=run,request_id=request_id).first()
        if operation:
            from django.db.models import Q
            parent=ChangeStageIteration.objects.filter(run=run,parent__isnull=True,started_at__lte=operation.created).filter(
                Q(ended_at__isnull=True)|Q(ended_at__gte=operation.created)).order_by('-started_at','-pk').first()
        else:
            parent=_parent(run,name,event.created) if name else None
        is_check=operation and operation.request.get('phase') in ('test','verify','verification')
        return _capture(run,parent,'execution','Contrôle exécuté par CAB' if is_check else 'Opération exécutée par CAB','cab',
                        'operation:'+request_id,event.created,'RUNNING',receipt)
    receipt['exit_code']=event.data.get('exit_code')
    raw=event.data.get('state')
    state='COMPLETED' if raw=='COMPLETED' and receipt['exit_code']==0 else raw if raw in ('UNKNOWN','CANCELLED') else 'FAILED'
    _capture(run,None,'execution','Retour CAB','cab','operation:'+request_id,event.created,state,receipt)


TRACKED = set(CAB_EVENTS)|set(AGENT_EVENTS)|{
    'operation-dispatched','operation-terminal','stage-agent-validated','stage-agent-started','ted-preflight'
}


@transaction.atomic
def observe_event(event):
    if event.kind not in TRACKED or not event.run_id:
        return
    run=Run.objects.select_for_update().get(pk=event.run_id)
    if not run.change_record_id:
        return
    if event.kind.startswith('operation-'):
        _operation(run,event)
    elif event.kind == 'ted-preflight':
        _ted_preflight(run, event)
    elif event.kind=='stage-agent-started':
        if event.data.get('result',{}).get('stage')==1:
            parent=_parent(run,'initialization',event.created)
            if parent:
                for earlier in Event.objects.filter(run=run,created__lt=parent.started_at,
                                          kind__in=('run-created','native-source-bound','ted-preflight')).order_by('pk'):
                    if earlier.kind == 'ted-preflight':
                        _ted_preflight(run, earlier, parent=parent)
                    else:
                        _simple(run,earlier,CAB_EVENTS[earlier.kind],'cab',parent=parent)
    elif event.kind=='stage-agent-validated':
        result=event.data.get('result',{})
        current=_current(run)
        if result.get('attempt')==current.get('attempt') and current.get('stage'):
            name=keys_for(run)[current['stage']-1]
            if name=='vacant':return
            _simple(run,event,('validation-agent','Étape validée par l’agent',name),'agent',latest=True)
    else:
        definition=CAB_EVENTS.get(event.kind) or AGENT_EVENTS[event.kind]
        parent=None
        if event.kind in ('statistics-phase-validated','statistics-phase-failed'):
            reference=c.digest([run.pk,'phase','statistics-'+str(event.data.get('job_id'))])
            parent=ChangeStageIteration.objects.filter(run=run,reference=reference).first()
            if parent is None:
                return
        _simple(run,event,definition,'cab' if event.kind in CAB_EVENTS else 'agent',
                parent=parent,latest=event.kind=='run-closed')


def track_changelog(run, entry, parent):
    at = timezone.now()
    proof = entry['changelog']
    state = 'RUNNING' if proof['state'] == 'PENDING' else 'COMPLETED'
    c.require(parent is not None, 'stage-parent-not-observed')
    return _capture(run, parent, 'changelog', 'Changelog', 'cab',
                    'changelog:' + str(entry['attempt']), at, state,
                    {'attempt': entry['attempt'], **proof})


def declare(actor, data):
    if data.get('action') == 'changelog':
        from .preexisting_git import git_guard
        with git_guard():
            return _declare(actor, data)
    return _declare(actor, data)

@transaction.atomic
def _declare(actor,data):
    c.require({'project_id','run_id','request_id','attempt','action'}<=set(data)
              <= {'project_id','run_id','request_id','attempt','action','text','mandates','blocker_path'},
              'stage-action-fields-invalid',400)
    from .stage_protocol import authority, enabled
    from .stage_telemetry import CONFIRMATION, confirmation_evidence, confirmation_role, confirmation_roles, confirmed_roles
    run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
    c.require(enabled(run),'stage-agent-authority-required',403)
    action = data['action']
    roles = confirmation_roles(run)
    role = confirmation_role(actor, run)
    if action == CONFIRMATION:
        c.require(role in roles,'stage-agent-authority-required',403)
    elif action == 'changelog':
        c.require(actor.pk == run.actor_id, 'stage-agent-authority-required', 403)
    else:
        c.require(authority(actor,run),'stage-agent-authority-required',403)
    current=_current(run)
    key=c.identifier(data['request_id'])
    fingerprint=c.digest(data)
    old=Event.objects.filter(run=run,kind='stage-action-declared',data__request_id=key).first()
    if old:
        c.require(old.data['fingerprint']==fingerprint,'stage-action-request-conflict')
        return old.data['result']
    c.require(run.state in ('WORKING','FINALIZATION_PENDING','REVIEW_PENDING','ACCEPTED') and not run.suspension,
              'run-not-active')
    c.require(type(data['attempt']) is int and data['attempt']==current.get('attempt') and not current.get('validated'),
              'stage-attempt-not-current')
    name=keys_for(run)[current['stage']-1]
    c.require(isinstance(action,str) and (
        action == CONFIRMATION or name != 'vacant' and (action in AGENT_ACTIONS[name] or action == 'blocage')
        or action == 'changelog' and name == 'publication' and current.get('changelog', {}).get('state') == 'PENDING'
    ),'stage-action-not-allowed',400)
    confirmed = confirmed_roles(run, current['attempt']) if roles else set()
    if action not in (CONFIRMATION, 'blocage'):
        c.require(confirmed.issuperset(roles), 'stage-telemetry-confirmation-required')
    at=timezone.now()
    if action == 'changelog':
        from .stage_protocol import publication_passage
        parent = publication_passage(run, current['attempt'])
    else:
        parent = _parent(run, name, at, latest=True)
    c.require(parent is not None,'stage-parent-not-observed')
    receipt={'attempt':current['attempt'],'request_id':key,'actor':actor.pk}
    label=AGENT_ACTIONS.get(name,{}).get(action,'Bilan de blocage rédigé')
    if action == CONFIRMATION:
        c.require(role not in confirmed, 'stage-telemetry-already-confirmed')
        c.require(not ({'mandates', 'blocker_path'} & data.keys()), 'stage-action-fields-invalid', 400)
        evidence, missing = confirmation_evidence(run, role)
        if missing:
            return {'attempt':current['attempt'], 'action':action, 'role':role, 'state':'PENDING', 'missing':missing}
        receipt.update(evidence, action=action)
        label = 'Télémétrie native confirmée'
    if action == 'preparer-requalification':
        from .run_cleanup import prepare_retirement_qualification
        receipt.update(prepare_retirement_qualification(run))
    if action == 'requalifier':
        from .stage_protocol import requalify_retirement
        receipt['operations'] = requalify_retirement(run, current['attempt'])
    if action in ('preparer-cloture', 'requalifier-cloture'):
        from . import closure_requalification
        result = (closure_requalification.prepare(run) if action == 'preparer-cloture'
                  else closure_requalification.admit(run, current['attempt'], key))
        receipt.update(result)
    if action == 'inventaire':
        report = current.get('cab', {})
        inventory = report.get('inventory', {})
        c.require(report.get('state') == 'COMPLETED' and inventory.get('available')
                  and isinstance(data.get('text'), str) and data['text'].strip(),
                  'cleanup-inventory-review-not-ready')
        receipt['inventory_digest'] = inventory['digest']
    if action=='mandats':
        mandates = mandates_for(run)
        provided = normalize_mandates(data.get('mandates'), limit=max(32, len(mandates)))
        c.require(set(provided)==set(mandates),'stage-mandates-divergent')
        c.require(not mandates_validated(run,current['attempt']),'stage-mandates-already-confirmed')
        receipt['mandates'] = mandates
    else:
        c.require('mandates' not in data,'stage-action-fields-invalid',400)
    if action=='blocage':
        receipt.update(blocker_proof(run,data.get('blocker_path'),since=parent.started_at))
    else:
        c.require('blocker_path' not in data,'stage-action-fields-invalid',400)
    note=data.get('text','')
    c.require(isinstance(note,str) and len(note)<=1000,'stage-action-text-invalid',400)
    if note.strip():
        receipt['note']=redact(note.strip())
    if action == 'changelog':
        from .stage_protocol import complete_changelog
        proof = complete_changelog(run, current, receipt.get('note'), parent)
        result = {'attempt': current['attempt'], 'action': action, 'state': 'COMPLETED',
                  'sha256': proof['sha256']}
        c.event(run, 'stage-action-declared', {'request_id': key, 'fingerprint': fingerprint,
                                              'result': result})
        return result
    row=_capture(run,parent,action,label,'agent','agent:'+key,at,'COMPLETED',receipt)
    result={'id':row.pk,'attempt':current['attempt'],'action':action,'state':row.state,'at':at.isoformat(),
            **({'mandates':receipt['mandates']} if 'mandates' in receipt else {})}
    if action == CONFIRMATION:
        result['evidence'] = evidence
    if action == 'inventaire':
        result['inventory_digest'] = receipt['inventory_digest']
    if action == 'preparer-requalification':
        result.update(source_revision=receipt['source_revision'], workshop=receipt['workshop'])
    if action == 'requalifier':
        result['operations'] = receipt['operations']
    if action in ('preparer-cloture', 'requalifier-cloture'):
        result.update({name: receipt[name] for name in
                       ('source_revision', 'delivery_id', 'commit', 'rules', 'workshop', 'operations')
                       if name in receipt})
    c.event(run,'stage-action-declared',{'request_id':key,'fingerprint':fingerprint,'result':result})
    return result


def catalogue(actor,data):
    run=c.run_scope(actor,data['run_id'],data['project_id'],owner=False)
    current=_current(run)
    name=_stage_name(run)
    options = {}
    if current.get('changelog', {}).get('state') == 'PENDING' and actor.pk == run.actor_id:
        options['changelog'] = 'Changelog'
    options.update(AGENT_ACTIONS.get(name, {}))
    if name and name!='vacant':options['blocage']='Bilan de blocage rédigé'
    from .stage_telemetry import CONFIRMATION, confirmation_role, confirmation_roles
    from .stage_protocol import enabled
    if name and enabled(run) and confirmation_role(actor, run) in confirmation_roles(run):
        options[CONFIRMATION] = 'Confirmer la télémétrie native de son rôle'
    return {'stage':name,'attempt':current.get('attempt'),'agent_actions':options,
            'mandates':mandates_for(run)}


def mandates_validated(run, attempt):
    return ChangeStageIteration.objects.filter(run=run,stage__key='initialization.action-mandats',
        description_source='agent',state='COMPLETED',receipt__attempt=attempt).exists()


def blocker_proof(run, relative, *, since=None):
    from datetime import datetime, timezone as utc
    from cab_platform.git_workspaces import source_root
    from cab_platform.statistics_documents import read_source, sha
    base=f'openspec/changes/{run.change}/'
    c.require(relative in (base+'BLOCKERS.md',base+'BLOCKER.md'),'stage-blocker-path-invalid',400)
    root=source_root(run)
    path=c.safe_path(root,relative,exists=False)
    try:
        raw,info=read_source(root,path,1024*1024)
    except (OSError,ValueError):
        raise c.Refused('stage-blocker-unavailable') from None
    c.require(raw.strip(),'stage-blocker-unavailable')
    if since is not None:
        c.require(datetime.fromtimestamp(info.st_mtime,utc.utc)>=since,'stage-blocker-not-produced-in-passage')
    return {'path':relative,'sha256':sha(raw)}


def blocker_observer(run, request_id):
    """Ancrer le rappel d’écriture avant la bascule vers BLOCKING."""
    name=_stage_name(run)
    parent=_parent(run,name,timezone.now()) if name else None

    @transaction.atomic
    def written(relative, sha256, started, ended):
        if parent is None:
            return
        current=Run.objects.select_for_update().get(pk=run.pk)
        receipt={'path':relative,'sha256':sha256,'request_id':request_id}
        reference='blocker:'+request_id
        _capture(current,parent,'blocage','Bilan de blocage créé par CAB','cab',reference,started,'RUNNING',receipt)
        _capture(current,parent,'blocage','Bilan de blocage créé par CAB','cab',reference,ended,'COMPLETED',receipt)
        Run.objects.filter(pk=run.pk).update(updated=timezone.now())

    return written
