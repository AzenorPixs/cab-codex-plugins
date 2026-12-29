"""Preuves propres aux recettes qui s'arrêtent au candidat TED privé."""

from .core import commands as c
from .core.models import Event, Operation


PROFILE = 'private_ted_recipe'
SEALED = 'ted-private-recipe-sealed'


def enabled(run):
    return run.configuration.get(PROFILE) is True


def sealed(run):
    return Event.objects.filter(run=run, kind=SEALED).order_by('-pk').first()


def passing_operations(run, plan, candidate):
    from .core.run_evidence import qualified_operations

    operations = qualified_operations(run)
    c.require(operations.keys() == {check['id'] for check in plan.policy['checks']},
              'ted-recipe-tests-unproven')
    rows = Operation.objects.filter(run=run, pk__in=operations.values()).in_bulk()
    evidence = {}
    for check, key in operations.items():
        operation = rows.get(key)
        c.require(operation and operation.request.get('ted_candidate') is True
                  and operation.request.get('ted_environment') == candidate
                  and operation.receipt.get('ted_environment') == candidate
                  and operation.receipt.get('execution_environment') == 'ted-candidate'
                  and operation.receipt_digest == c.digest(operation.receipt),
                  'ted-recipe-test-target-divergent')
        evidence[check] = {'operation': key, 'receipt_digest': operation.receipt_digest}
    return evidence


def seal(run):
    from . import ted_concurrent, ted_host

    c.require(enabled(run) and c.no_pending(run), 'ted-recipe-effects-protected')
    record = ted_host.state(run)
    c.require(ted_concurrent.private(record), 'ted-recipe-candidate-required')
    plan = run.finalization_plan
    candidate = ted_concurrent.prepared_revision(run, record)
    proof = {'candidate': candidate, 'source': c.revision(run), 'policy': plan.digest,
             'generation': run.generation, 'operations': passing_operations(run, plan, candidate)}
    previous = sealed(run)
    if previous:
        c.require(previous.data == proof, 'ted-recipe-proof-divergent')
    else:
        c.event(run, SEALED, proof)
    return proof


def verified_seal(run):
    event = sealed(run)
    c.require(event is not None, 'ted-recipe-seal-required')
    proof = event.data
    plan = run.finalization_plan
    c.require(proof['generation'] == run.generation and proof['policy'] == plan.digest
              and proof['source'] == c.revision(run)
              and proof['operations'] == passing_operations(run, plan, proof['candidate']),
              'ted-recipe-proof-divergent')
    return {'event': event.pk, 'sha256': c.digest(proof)}


def verify_archive(run, receipt):
    from pathlib import Path
    from .canonical_statistics import directory
    from .statistics_documents import read_source, sha

    event = sealed(run)
    expected = directory(run) + '/STATISTICS.md'
    c.require(event and receipt.get('private_ted_recipe') == {'event': event.pk, 'sha256': c.digest(event.data)}
              and receipt.get('report') == expected and receipt.get('delivered') is False,
              'ted-recipe-archive-proof-divergent')
    root = Path(run.project.root)
    raw, _ = read_source(root, c.safe_path(root, expected))
    c.require(bool(raw.strip()) and sha(raw) == receipt.get('sha256'), 'closure-report-stale')
