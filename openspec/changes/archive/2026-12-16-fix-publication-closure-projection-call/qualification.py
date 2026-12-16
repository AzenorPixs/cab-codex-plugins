"""Contrôle ciblé des deux passages de clôture sur un RUN synthétique."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch


PROJECT = Path.cwd()
CHANGE = "fix-publication-closure-projection-call"
CAPABILITY = "publication-cycle"
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]


class ProjectionClosureTest(unittest.TestCase):
    def test_projection_synchronisee_et_divergente(self):
        from cab_platform import git_workspaces, stage_protocol, stage_reservations
        from cab_platform.core.commands import Refused

        run = SimpleNamespace(configuration={
            stage_protocol.KEY: {
                "active": {str(stage): {"validated": True} for stage in range(1, 12)},
                "current": {"stage": 12, "validated": True},
            },
        })
        delivery = SimpleNamespace(plan={"workspace_projection": {"state": "SYNCHRONIZED"}})
        after_projection = "qualification-controle-suivant"
        divergent = "publication-source-projection-pending"
        with (
            patch.object(stage_protocol, "_request", return_value=(run, "req", "empreinte", None)),
            patch.object(stage_protocol, "keys_for", return_value=["closure"] * 12),
            patch.object(stage_protocol, "enabled", return_value=True),
            patch.object(stage_protocol, "reports", return_value=[]),
            patch.object(stage_reservations, "manifest", side_effect=Refused(after_projection)),
            patch.object(git_workspaces, "source_projection_delivery", return_value=delivery),
            patch.object(git_workspaces, "projection_for_delivery") as projection,
        ):
            for state, expected_open, expected_close in (
                ("SYNCHRONIZED", after_projection, []),
                ("PENDING", divergent, [divergent]),
            ):
                with self.subTest(state=state):
                    projection.return_value = {"state": state}
                    with self.assertRaisesRegex(Refused, expected_open):
                        stage_protocol._begin(None, {"stage": 12, "text": "Qualification"})
                    self.assertEqual(stage_protocol.close_missing(run), expected_close)
            self.assertEqual(projection.call_count, 4)


def openspec():
    executable = "/home/devops/.local/npm/bin/openspec"
    env = dict(os.environ, OPENSPEC_TELEMETRY="0")
    if (PROJECT / "openspec/changes" / CHANGE).is_dir():
        subprocess.run([executable, "validate", CHANGE, "--strict"], cwd=PROJECT, env=env, check=True)
        return
    relative = Path("openspec/specs") / CAPABILITY / "spec.md"
    raw = (PROJECT / relative).read_bytes()
    delta = (Path(__file__).resolve().parent / "specs" / CAPABILITY / "spec.md").read_text()
    assert delta.splitlines()[2] in raw.decode()
    with TemporaryDirectory(prefix="cab-cloture-spec-") as directory:
        path = Path(directory) / relative
        path.parent.mkdir(parents=True)
        path.write_bytes(raw)
        result = subprocess.run(
            [executable, "validate", CAPABILITY, "--type", "spec", "--strict", "--json"],
            cwd=directory, env=env, capture_output=True, text=True,
        )
        [item] = json.loads(result.stdout)["items"]
        baseline = [{"level": "WARNING", "path": "requirements[37]", "message":
                     "Requirement text is very long (>500 characters). Move examples and edge cases into scenarios, "
                     "or split it into separate requirements that each state one behavior."}]
        assert (result.returncode, item["issues"]) in ((0, []), (1, baseline)), item
        print("OpenSpec strict vérifié. Aucun nouvel avertissement du canon.")


if __name__ == "__main__":
    from django.conf import settings
    import django

    settings.configure(
        SECRET_KEY="qualification-locale",
        INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    )
    django.setup()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ProjectionClosureTest)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    openspec()
