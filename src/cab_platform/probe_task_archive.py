"""Archive documentaire d'une sonde clôturée, produite sur ses preuves natives."""
from pathlib import Path
import os
from tempfile import TemporaryDirectory

from django.utils import timezone

from . import canonical_statistics, statistics_documents as documents
from .core import commands as c
from .core.models import Event, GitFileReservation, Run
from .core.run_closure import TED_PROBE_COMPLETED, TED_PROBE_RECEIPT, guard_ted_probe_effects

ACTION = 'archive-attested-ted-probe-tasks'
ARCHIVED = 'ted-probe-tasks-archived'
FILES = ('proposal.md', 'tasks.md', 'STATISTICS.md')


def task_preview(run):
    from .core.run_lifecycle import active_change, terminal_proof

    c.require(run.mode == 'direct' and run.state == 'CLOSED'
              and run.review.get('closure', {}).get('kind') == TED_PROBE_RECEIPT,
              'ted-probe-task-archive-inadmissible')
    c.require(not Event.objects.filter(run=run, kind=ARCHIVED).exists(), 'ted-probe-tasks-already-archived')
    terminal = terminal_proof(run)['receipt']
    completed = Event.objects.filter(run=run, kind=TED_PROBE_COMPLETED).first()
    c.require(completed is not None, 'ted-probe-cycle-completion-required')
    proof = completed.data.get('proof', {})
    c.require(all(proof.get(key) == getattr(run, key)
                  for key in ('project_id', 'run_id', 'session_id', 'generation'))
              and proof.get('framing_digest') == run.mandate.get('framing_digest')
              and proof.get('closure_digest') == c.digest(terminal)
              and proof.get('refusal') == terminal['refusal']
              and completed.data.get('effects_issued') is False,
              'ted-probe-task-archive-proof-divergent')

    root = Path(run.project.root)
    source = active_change(run)
    c.require(not source.exists() and not Run.objects.filter(project=run.project, change=run.change)
              .exclude(pk=run.pk).exists(), 'ted-probe-task-source-conflict')
    archive = c.safe_path(root, 'openspec/changes/archive')
    candidates = sorted(archive.glob('????-??-??-' + run.change))
    c.require(len(candidates) <= 1, 'ted-probe-task-source-conflict')
    destination = candidates[0] if candidates else archive / (str(timezone.localdate()) + '-' + run.change)
    relative = destination.relative_to(root).as_posix()
    c.safe_path(root, relative, exists=False)
    guard_ted_probe_effects(run, allow_archived_source=True)
    c.require(not GitFileReservation.objects.filter(
        project=run.project, active=True, path__startswith=relative + '/',
    ).exists(), 'ted-probe-task-source-reserved')
    return {'action': ACTION, 'archive': relative, 'closure_receipt': terminal['receipt_id'],
            'closure_digest': c.digest(terminal), 'refusal': terminal['refusal'],
            'completion_event': completed.pk, 'completion_receipt': completed.data['receipt_id'],
            'completion_digest': c.digest(completed.data)}


def bundle(run, proof, request_id):
    from .core.monitor import parse_tasks

    refusal = proof['refusal']
    proposal = (
        '## Why\n\n'
        'La sonde vérifie le refus d’un accès exclusif à un déploiement déjà réservé.\n\n'
        '## What Changes\n\n'
        'Qualifier les preuves du prévol existant et archiver son dossier documentaire.\n\n'
        '## Impact\n\n'
        f'RUN `{run.run_id}`, SID `{run.session_id}`, génération {run.generation}.\n'
    )
    tasks = (
        '## 1. Vérifications du diagnostic\n\n'
        f'- [x] 1.1 Vérifier le refus `{refusal["reason"]}` par l’événement natif {refusal["event"]}'
        f' et le reçu de clôture `{proof["closure_receipt"]}`.\n'
        f'- [x] 1.2 Vérifier le complément `{proof["completion_receipt"]}`'
        ' et constater l’absence d’effets et de réservations.\n\n'
        '## 2. Archivage\n\n'
        f'- [x] 2.1 Constituer et vérifier le dossier OpenSpec et son rapport statistique'
        f' par la demande `{request_id}`.\n'
    ).encode()
    observed = parse_tasks(tasks)
    c.require(len(observed) == 3 and all(item['completed'] for item in observed),
              'ted-probe-task-document-invalid')
    report_data, partial = canonical_statistics.contribution(run, [])
    report_data['proof_ids'].extend([
        f'ted-preflight:{refusal["event"]}:{refusal["receipt_digest"]}',
        f'closure:{proof["closure_receipt"]}:{proof["closure_digest"]}',
        f'completion:{proof["completion_event"]}:{proof["completion_digest"]}',
        f'archive:{request_id}',
    ])
    report_data['metrics']['tasks'] = {
        'state': 'known', 'value': str(len(observed)), 'reason': None,
        'evidence': [{'line': 1, 'note': 'Tâches du dossier OpenSpec vérifiées par CAB.'}],
    }
    report, override = documents.render(run.change, 'archived', report_data, observations=partial)
    c.require(not override and documents.parse(report)['parse_error'] is None, 'ted-probe-task-report-invalid')
    return {'proposal.md': proposal.encode(), 'tasks.md': tasks, 'STATISTICS.md': report.encode()}


def hashes(root, target):
    return {name: documents.sha(documents.read_source(root, target / name)[0]) for name in FILES}


def execute(run, proof, request_id):
    from .core.monitor import store_task_observation
    from .core.run_lifecycle import archive_state

    root = Path(run.project.root)
    target = c.safe_path(root, proof['archive'], exists=False)
    content = bundle(run, proof, request_id)
    expected = {name: documents.sha(data) for name, data in content.items()}
    if not target.exists():
        with TemporaryDirectory(prefix='.cab-probe-tasks-', dir=target.parent) as temp:
            publish = Path(temp) / 'archive'
            publish.mkdir(mode=0o770)
            gid = target.parent.stat().st_gid
            for name, data in content.items():
                with (publish / name).open('xb') as stream:
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
                if os.getuid() == 0:
                    os.chown(publish / name, run.project.owner_uid, gid)
                (publish / name).chmod(0o660)
            if os.getuid() == 0:
                os.chown(publish, run.project.owner_uid, gid)
            c.require(hashes(root, publish) == expected and not target.exists(),
                      'ted-probe-task-archive-divergent')
            publish.rename(target)
    try:
        matching = hashes(root, target) == expected and set(item.name for item in target.iterdir()) == set(FILES)
    except (OSError, ValueError):
        matching = False
    c.require(matching, 'ted-probe-task-archive-divergent')
    archive, tasks = archive_state(run)
    c.require(archive == proof['archive'] and tasks['tasks_sha256'] == expected['tasks.md']
              and tasks['tasks_done'] == tasks['tasks_total'] == 3,
              'ted-probe-task-archive-divergent')
    receipt = {'receipt_id': request_id, 'proof': proof, 'archive': archive,
               'files': expected, 'tasks_done': tasks['tasks_done'], 'effects_issued': False}
    store_task_observation(run.change_record, tasks)
    run.change_record.refresh_from_db()
    c.event(run, ARCHIVED, receipt)
    return {'state': run.state, 'receipt': receipt}


def archive_proof(run, terminal):
    from .core.run_lifecycle import archive_state

    recorded = Event.objects.filter(run=run, kind=ARCHIVED).first()
    c.require(recorded is not None, 'ted-probe-task-archive-required')
    receipt = recorded.data
    proof = receipt['proof']
    c.require(proof['closure_digest'] == c.digest(terminal)
              and all(proof.get(key) == getattr(run, key)
                      for key in ('project_id', 'run_id', 'session_id', 'generation'))
              and receipt.get('effects_issued') is False,
              'ted-probe-task-archive-proof-divergent')
    guard_ted_probe_effects(run, allow_archived_source=True)
    archive, tasks = archive_state(run)
    root = Path(run.project.root)
    try:
        persisted = hashes(root, root / archive)
    except (OSError, ValueError):
        persisted = None
    c.require(archive == receipt['archive'] and persisted == receipt['files']
              and tasks['tasks_total'] == receipt['tasks_done'] == tasks['tasks_done'],
              'ted-probe-task-archive-divergent')
    return receipt
