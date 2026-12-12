"""Reprise d'un journal local après une livraison attestée du projet."""

from hashlib import sha256
from pathlib import Path

from .core import commands as c
from .publication_changelog import MAX_BYTES, PATH, TITLE, git_blob, parse


KEY = 'shared_delivery_recovery'


def reconcile_journal(old: bytes, published: bytes, local: bytes,
                      draft_change: list[str], previous_sha256: str) -> dict:
    header = (TITLE + '\n\n').encode()
    c.require(all(item.startswith(header) for item in (old, published, local))
              and local.endswith(published[len(header):])
              and len(local) > len(published), 'stage-write-recovery-journal-conflict')
    addition = local[len(header):len(local) - len(published) + len(header)]
    original = header + addition + old[len(header):]
    c.require(sha256(original).hexdigest() == previous_sha256,
              'stage-write-recovery-journal-conflict')
    try:
        old_history, published_history, local_history = map(parse, (old, published, local))
    except ValueError as error:
        raise c.Refused('stage-write-recovery-journal-conflict') from error

    from .publication_history import _journal_contains

    pending = local_history[0][1]
    c.require(pending and pending[0][:2] == draft_change
              and _journal_contains(old, published), 'stage-write-recovery-journal-conflict')
    pending.pop(0)
    c.require(local_history == published_history and old_history, 'stage-write-recovery-journal-conflict')
    return {'draft_change': draft_change, 'draft_sha256': previous_sha256,
            'published_journal_sha256': sha256(published).hexdigest(),
            'reconciled_journal_sha256': sha256(local).hexdigest()}


def prove_local_advance(run, entry, before, now, options, env, head, index):
    from .core.models import GitDelivery
    from .core.run_lifecycle import terminal_proof
    from .session_delivery import _git, version_policy
    from .session_git import shared_entry_matches
    from .version_skill import rule

    c.require(entry['stage'] == 11 and rule(run)['mode'] == 'preserve'
              and index.state in ('PENDING', 'OPEN')
              and isinstance(before.get('file'), dict) and isinstance(now.get('file'), dict)
              and before['file']['mode'] == now['file']['mode']
              and before['file']['uid'] == now['file']['uid']
              and before['file']['gid'] == now['file']['gid']
              and shared_entry_matches(run.project, options, env, PATH, commit=head),
              'stage-write-recovery-upstream-conflict', details={'path': PATH})
    delivery = GitDelivery.objects.filter(
        project=run.project, commit_oid=head, state='COMPLETED', plan__scope='project', run__state='CLOSED',
    ).exclude(run=run).first()
    c.require(delivery is not None and delivery.version
              and delivery.version == version_policy(run)['current_version'],
              'stage-write-recovery-shared-delivery-unverified')
    receipt = terminal_proof(delivery.run)['receipt']
    c.require(receipt.get('delivered') is True
              and receipt.get('source_revision') == delivery.plan.get('source_revision'),
              'stage-write-recovery-shared-delivery-unverified')
    old = git_blob(_git, run.project, options, env, before['head'] + ':' + PATH, required=True)
    published = git_blob(_git, run.project, options, env, head + ':' + PATH, required=True)
    path = c.safe_path(Path(run.project.root), PATH)
    c.require(path.stat().st_size <= MAX_BYTES, 'changelog-file-invalid')
    local = path.read_bytes()
    c.require(sha256(local).hexdigest() == now['file']['sha256'], 'stage-write-recovery-preview-stale')
    proof = reconcile_journal(old, published, local, entry.get('changelog', {}).get('change'),
                              before['file']['sha256'])
    return {**proof, 'delivery_id': delivery.pk, 'head': head, 'version': delivery.version,
            'closure_receipt': receipt['receipt_id']}
