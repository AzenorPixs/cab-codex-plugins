"""Vérification du reçu, de la projection et du premier message de prévol TED."""

from datetime import datetime, timezone
import os
from pathlib import Path
import py_compile
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SOURCE = Path(os.environ.get("CAB_TEST_DEPLOYMENT", Path.cwd()))
sys.path[:0] = [str(SOURCE / "src"), "/usr/lib/cab/python-vendor"]

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=["cab_platform.core"], SECRET_KEY="recette-isolee")
django.setup()

from cab_platform import stage_actions, ted_host
from cab_platform.core import commands

MANDATES = ["CAB", "GIT", "TED", "NV"]
WHEN = datetime(2026, 12, 9, tzinfo=timezone.utc)
ROOT = "/usr/lib/cab"


def session(mode, prompt):
    return SimpleNamespace(
        pk=11, run_id="suivi-ted", project_id="projet", change_record_id=7,
        stage=1, cycle_steps=12, state="WORKING", mode=mode,
        actor=SimpleNamespace(pk="codeur"), actor_id="codeur",
        mandate={"mandates": MANDATES.copy(), "orchestrator_id": "orchestrateur"},
        configuration={
            "statistics_at_closure": True, "cleanup_at_stage_10": True,
            "catalog_actions": ([{"type": "prompt", "code": prompt}] if prompt else []),
        },
    )


class SuiviTed(unittest.TestCase):
    def invoke_preflight(self, run, verdict):
        actor_id = run.mandate["orchestrator_id"] if run.mode == "piloted" else run.actor.pk
        actor = SimpleNamespace(pk=actor_id)
        qualify = ({"side_effect": commands.Refused("ted-file-unavailable", 409)}
                   if verdict == "FALLBACK" else {"return_value": {"state": verdict}})
        with (
            patch.object(commands, "run_scope", return_value=run),
            patch.object(commands, "working"),
            patch.object(commands, "no_pending", return_value=True),
            patch.object(ted_host, "work_started", return_value=False),
            patch.object(ted_host, "qualify", **qualify),
            patch.object(ted_host, "save"),
            patch("cab_platform.resource_reservations.resource_guard"),
            patch("cab_platform.stage_protocol.authority", return_value=True),
            patch.object(commands, "event") as emit,
        ):
            receipt = ted_host.command.__wrapped__(actor, run, "preflight", {"deployment": {"root": ROOT}})
        event_run, kind, event_data = emit.call_args.args
        self.assertIs(event_run, run)
        self.assertEqual(kind, "ted-preflight")
        self.assertEqual(event_data["state"], verdict)
        return receipt, SimpleNamespace(pk=53, kind=kind, data=event_data, run_id=run.pk, created=WHEN)

    def test_premier_message_et_action_direct_pilote(self):
        for mode, prompt in (("direct", "SCM"), ("piloted", "SCMP")):
            for verdict in ("ACTIVE", "FALLBACK"):
                with self.subTest(mode=mode, verdict=verdict):
                    run = session(mode, prompt)
                    receipt, event = self.invoke_preflight(run, verdict)
                    if verdict == "ACTIVE":
                        prefix = f"✅ [{prompt} - CAB GIT TED NV]"
                        state = "COMPLETED"
                        self.assertEqual(receipt["effective_mandates"], MANDATES)
                    else:
                        prefix = f"⚠️ [{prompt} - CAB GIT NV]"
                        state = "FAILED"
                        self.assertEqual(receipt["effective_mandates"], ["CAB", "GIT", "NV"])
                        self.assertIn("Refusé · ted-file-unavailable · Essais en atelier", receipt["tracking_message"])
                        self.assertIn("Portail installé", receipt["tracking_message"])
                    self.assertTrue(receipt["tracking_message"].startswith(
                        prefix + " Étape 1/12 — Initialisation et Prévol · Prévol TED · "
                    ))
                    self.assertEqual(run.mandate["mandates"], MANDATES)
                    # Le message exposé par le prévol est celui à publier immédiatement.
                    print(receipt["tracking_message"], flush=True)
                    parent = object()
                    with (
                        patch.object(stage_actions.Run.objects, "select_for_update") as runs,
                        patch.object(stage_actions, "_parent", return_value=parent) as find_parent,
                        patch.object(stage_actions, "_capture") as capture,
                    ):
                        runs.return_value.get.return_value = run
                        stage_actions.observe_event.__wrapped__(event)
                    find_parent.assert_called_once_with(run, "initialization", WHEN)
                    capture.assert_called_once()
                    args = capture.call_args.args
                    self.assertEqual(args[:8], (run, parent, "ted-preflight", "Prévol TED", "cab", "53", WHEN, state))
                    public = stage_actions.ted_preflight_note(event.data)
                    self.assertEqual(args[8], {"event_id": 53, "state": verdict, "note": public})
                    self.assertTrue(receipt["tracking_message"].endswith(public))

    def test_aucun_verdict_ni_retrait_invente(self):
        run = session("direct", "SCM")
        for record in ({}, {"state": "UNKNOWN"}):
            self.assertNotIn("tracking_message", ted_host.view(record, run))
            self.assertNotIn("effective_mandates", ted_host.view(record, run))
        self.assertEqual(run.mandate["mandates"], MANDATES)
        with patch.object(stage_actions, "_capture") as capture:
            stage_actions._ted_preflight(run, SimpleNamespace(data={"state": "UNKNOWN"}))
            capture.assert_not_called()

    def test_relecture_reutilise_action_terminee(self):
        run = session("direct", None)
        receipt, event = self.invoke_preflight(run, "FALLBACK")
        self.assertTrue(receipt["tracking_message"].startswith("⚠️ [CAB GIT NV]"))
        action = SimpleNamespace(ended_at=WHEN)
        with (
            patch.object(stage_actions.ChangeStageIteration.objects, "filter") as rows,
            patch.object(stage_actions.ChangeStageIteration.objects, "create") as create,
        ):
            rows.return_value.first.return_value = action
            stage_actions._ted_preflight(run, event, parent=object())
            stage_actions._ted_preflight(run, event, parent=object())
        create.assert_not_called()
        key = commands.digest([run.pk, "observed-action", str(event.pk)])
        self.assertEqual([call.kwargs for call in rows.call_args_list], [
            {"run": run, "reference": key}, {"run": run, "reference": key},
        ])

    def test_verdict_precoce_rattache_a_initialisation(self):
        run = session("direct", "SCM")
        _, early = self.invoke_preflight(run, "FALLBACK")
        begin = SimpleNamespace(
            pk=54, kind="stage-agent-started", data={"result": {"stage": 1}},
            run_id=run.pk, created=WHEN,
        )
        parent = SimpleNamespace(started_at=WHEN)
        with (
            patch.object(stage_actions.Run.objects, "select_for_update") as runs,
            patch.object(stage_actions.Event.objects, "filter") as events,
            patch.object(stage_actions, "_parent", return_value=parent),
            patch.object(stage_actions, "_capture") as capture,
        ):
            runs.return_value.get.return_value = run
            events.return_value.order_by.return_value = [early]
            stage_actions.observe_event.__wrapped__(begin)
        self.assertIn("ted-preflight", events.call_args.kwargs["kind__in"])
        self.assertEqual(capture.call_args.args[1:4], (parent, "ted-preflight", "Prévol TED"))
        self.assertEqual(capture.call_args.args[5], "53")

    def test_protocole_impose_la_premiere_ligne(self):
        protocol = (SOURCE / "integrations/codex/cab/skills/cab/references/protocol-core.md").read_text()
        self.assertIn("`tracking_message` du reçu avant toute poursuite", protocol)
        self.assertIn("⚠️ [SCM - CAB GIT NV] Étape 1/12 — Initialisation et Prévol · Prévol TED", protocol)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as scratch:
        for relative in ("src/cab_platform/ted_host.py", "src/cab_platform/stage_actions.py"):
            file = Path(relative)
            py_compile.compile(str(SOURCE / file), cfile=str(Path(scratch) / (file.name + "c")), doraise=True)
    unittest.main(verbosity=2)
