"""Réouverture attestée d'une qualification bloquée avant publication."""

from django.db import transaction

from . import commands as c
from .models import Event, GitDelivery, GitFileReservation, Run, SessionArchive, TerminalGitCommit
from .run_lifecycle import blocked_archive_proof, guard
from .run_replacement import TERMINAL
from cab_platform.git_workspaces import view, worktree_required
from cab_platform.logging import redact
from cab_platform.publication_boundary import frozen
from cab_platform.resource_reservations import git_guard, resource_guard
from cab_platform.stage_protocol import keys_for
from cab_platform.stage_reservations import current


EVENT = 'blocked-verification-reopened'


def check_receipts(run, declared):
    rows = list(run.operation_set.filter(pk__in=declared).order_by('pk'))
    c.require(declared and len(rows) == len(declared), 'blocked-verification-checks-missing')
    receipts = {}
    failed = False
    for operation in rows:
        receipt = operation.receipt or {}
        exit_code = receipt.get('exit_code')
        c.require(operation.state == 'COMPLETED' and type(exit_code) is int
                  and operation.request.get('phase') == 'verification'
                  and operation.request.get('generation') == run.generation
                  and receipt.get('dispatched') is True
                  and receipt.get('source_revision') == operation.source_revision
                  and operation.receipt_digest == c.digest(receipt),
                  'blocked-verification-check-receipt-divergent')
        receipts[operation.request_id] = operation.receipt_digest
        failed |= exit_code != 0
    c.require(failed, 'blocked-verification-failed-check-required')
    return receipts


def recovery_proof(run):
    entry = current(run)
    c.require(run.mode == 'direct' and run.state == 'BLOCKED' and not run.suspension
              and run.stage == entry.get('stage') and run.stage
              and keys_for(run)[run.stage - 1] == 'verification'
              and not entry.get('validated') and entry.get('cab', {}).get('state') == 'ADMITTED'
              and set(run.review) == {'closure'} and not run.configuration.get('closed_recovery')
              and not run.mandate.get('native_frozen_at') and not run.mandate.get('legacy_snapshot_id')
              and not frozen(run), 'blocked-verification-stage-protected')
    guard(run)
    c.require(run.change_record_id and run.coding_session_id
              and not GitDelivery.objects.filter(run=run).exists()
              and not TerminalGitCommit.objects.filter(run=run).exists()
              and not SessionArchive.objects.filter(run=run).exists()
              and not run.git_effects.exists()
              and not GitFileReservation.objects.filter(git_index__change=run.change_record, active=True).exists(),
              'blocked-verification-effects-protected')
    peers = Run.objects.filter(change_record_id=run.change_record_id).exclude(pk=run.pk)
    c.require(not peers.exclude(state__in=TERMINAL).exists()
              and not GitDelivery.objects.filter(run__in=peers, run__created__gte=run.created).exists(),
              'blocked-verification-concurrent-run')
    native = run.mandate.get('native_source')
    c.require(isinstance(native, dict) and isinstance(native.get('source_file'), str)
              and native['source_file']
              and c.resolve_native(run.actor, run.project, run.session_id,
                                   {'source_file': native['source_file']}, run=run) == native,
              'blocked-verification-native-divergent')
    workspace = view(run)
    c.require(workspace['state'] == 'PREPARED' or
              (workspace['state'] == 'UNPREPARED' and not worktree_required(run)),
              'blocked-verification-worktree-protected')
    closure = blocked_archive_proof(run)['receipt']
    checks = check_receipts(run, entry['cab'].get('operations', []))
    return {
        'run_id': run.run_id, 'session_id': run.session_id, 'generation': run.generation,
        'stage': run.stage, 'attempt': entry['attempt'], 'framing_digest': run.mandate['framing_digest'],
        'mandates': run.mandate['mandates'], 'native': c.digest(native),
        'worktree': workspace.get('identity'), 'source_revision': c.revision(run),
        'closure': closure, 'checks': checks,
    }


@transaction.atomic
def command(actor, data, *, apply=False):
    c.require(actor.active and actor.role == 'admin' and actor.uid == 0,
              'blocked-verification-admin-required', 403)
    fields = {'project_id', 'run_id'}
    if apply:
        fields |= {'request_id', 'evidence_digest', 'authorization'}
    c.require(set(data) == fields, 'blocked-verification-fields-invalid', 400)
    git_guard()
    resource_guard()
    run = c.run_scope(actor, data['run_id'], data['project_id'], lock=True, owner=False)
    if not apply:
        proof = recovery_proof(run)
        return {**proof, 'evidence_digest': c.digest(proof), 'effects_issued': False}

    key = c.identifier(data['request_id'])
    fingerprint = c.digest(data)
    previous = Event.objects.filter(run=run, kind=EVENT, data__request_id=key).first()
    if previous:
        c.require(previous.data['fingerprint'] == fingerprint, 'blocked-verification-request-conflict')
        return previous.data['receipt']
    authorization = data['authorization']
    c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
              'blocked-verification-authorization-required', 400)
    proof = recovery_proof(run)
    c.require(c.digest(proof) == data['evidence_digest'], 'blocked-verification-preview-stale')
    closure = proof['closure']
    run.configuration = {**run.configuration, 'recovered_blocked_receipt': closure['receipt_id']}
    run.configuration.pop('blocked_closure', None)
    run.state = 'WORKING'
    run.review = {}
    run.save(update_fields=['state', 'review', 'configuration', 'updated'])
    receipt = {'state': run.state, 'run_id': run.run_id, 'session_id': run.session_id,
               'stage': run.stage, 'attempt': proof['attempt'], 'mandates': proof['mandates'],
               'original_closure': closure['receipt_id'], 'checks_started': False}
    c.event(run, EVENT, {'request_id': key, 'fingerprint': fingerprint, 'authority': actor.pk,
                         'authorization': redact(authorization.strip()), 'proof': proof, 'receipt': receipt})
    return receipt
