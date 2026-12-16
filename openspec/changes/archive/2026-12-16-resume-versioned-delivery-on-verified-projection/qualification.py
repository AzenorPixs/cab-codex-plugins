"""Recette ciblée sur un dépôt local isolé, sans publication sur une forge."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch


CHANGE = "resume-versioned-delivery-on-verified-projection"
CAPABILITY = "git-delivery-recovery"
WORKSHOP = Path.cwd()
PROJECT = Path(__file__).absolute().parents[3]
if not (PROJECT / "src/cab_platform").is_dir():
    PROJECT = WORKSHOP
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]


class ProjectionTest(unittest.TestCase):
    def setUp(self):
        from cab_platform import postcommit_delivery_recovery as recovery
        from cab_platform.preexisting_git import fingerprint

        self.recovery = recovery
        self.fingerprint = fingerprint
        self.root = Path(self.enterContext(TemporaryDirectory(prefix="cab-projection-")))
        self.git("init", "--quiet")
        self.git("config", "user.name", "Qualification CAB")
        self.git("config", "user.email", "qualification@example.invalid")
        self.path = self.root / "source.txt"
        base = "base\n1\n2\n3\n4\n5\n6\n7\n8\nfin\n"
        self.original = base.replace("base", "import local").encode()
        self.candidate = self.original.replace(b"fin", b"modification du change")
        self.path.write_text(base)
        self.git("add", self.path.name)
        self.git("commit", "--quiet", "-m", "Base")
        parent = self.git("rev-parse", "HEAD")
        self.path.write_bytes(self.original)
        captured = fingerprint(self.root, self.path.name)
        self.path.write_bytes(self.candidate)
        self.git("add", self.path.name)
        self.git("commit", "--quiet", "-m", "Change et import")
        commit = self.git("rev-parse", "HEAD")
        self.path.write_bytes(self.original)
        self.captured = fingerprint(self.root, self.path.name)
        self.assertEqual(self.captured["sha256"], captured["sha256"])
        before = ["100644", self.git("rev-parse", f"{parent}:{self.path.name}")]
        published = ["100644", self.git("rev-parse", f"{commit}:{self.path.name}")]
        self.conflict = {"path": self.path.name, "reason": "local-edits-protected",
                         "before": before, "published": published, "target": published}
        self.projection = {"state": "PENDING", "head": commit, "commit": commit, "parent": parent,
                           "paths": [self.path.name], "pending": [], "conflicts": [self.conflict]}
        project = SimpleNamespace(root=str(self.root))
        self.current = SimpleNamespace(
            pk=1, project=project, commit_oid=commit, tag_oid="tag",
            state="UNKNOWN", plan={
                "project_version_after_commit": True, "workspace_projection": self.projection,
                "worktree_cleanup": {"state": "RETAINED", "reason": "git-alignment-projection-unconfirmed"},
            }, run=SimpleNamespace(),
        )
        self.enterContext(patch.object(recovery, "context", return_value=({}, dict(os.environ))))

    def git(self, *args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(self.root), *args]).decode().strip()

    def observed(self, current):
        from cab_platform.git_workspaces import plan_projection

        return plan_projection(current.project, {}, dict(os.environ), self.projection["parent"],
                               current.commit_oid, current.commit_oid, [self.path.name])

    def boundary(self, current):
        item, _ = self.recovery.projection_file(current, self.conflict, self.captured)
        return {"event_id": 1, "cleanup_id": 2, "files": [item]}

    def test_reprise_apres_sauvegarde(self):
        from cab_platform import git_workspaces

        r = self.recovery
        self.assertTrue(r.versioned_projection_candidate(self.current))
        before = self.boundary(self.current)
        self.assertTrue(before["files"][0]["pending"])
        saved, _ = r.projection_file(self.current, self.conflict, self.captured, apply=True)
        self.assertIsNotNone(saved["backup_oid"])
        self.assertEqual(self.path.read_bytes(), self.original)
        # L'admission utilise le stockage réel Git et des doubles pour le
        # service et les forges. Le callback reste observable sans publication.
        plan = self.current.plan
        plan.update(source_revision="revision", publication_ref="passage")
        self.current.project_id = "projet"
        self.current.run.run_id = "RUN-qualification"
        self.current.save = lambda **kwargs: None
        self.current.refresh_from_db = lambda: None
        self.current.executor = {}
        request = {"project_id": "projet", "run_id": "RUN-qualification", "delivery_id": 1}
        events = []
        queued = []
        from contextlib import nullcontext
        from unittest.mock import Mock

        def record(run, kind, value):
            if kind in (r.RESUMED, r.PRESERVED_RESUMED, r.VERSIONED_PROJECTION_RESUMED):
                events.append(SimpleNamespace(data=value))

        def queryset(*args, **kwargs):
            return SimpleNamespace(first=lambda: events[0] if events else None)

        saved_row = Mock()
        saved_row.select_related.return_value.filter.return_value.first.return_value = self.current
        saved_row.select_for_update.return_value.select_related.return_value.get.return_value = self.current
        with (patch.object(r, "versioned_projection_boundary", side_effect=self.boundary),
              patch.object(git_workspaces, "projection_for_delivery", side_effect=self.observed),
              patch.object(r, "snapshot", side_effect=lambda row: {"versioned_projection_boundary": self.boundary(row)}),
              patch.object(r, "observe_forges", return_value={"forges": []}),
              patch.object(r, "admin"), patch.object(r, "git_guard", side_effect=nullcontext),
              patch.object(r, "identity", return_value={"pid": 1}),
              patch.object(r, "resume_observation", return_value="reprise"),
              patch.object(r.GitDelivery, "objects", saved_row),
              patch.object(r.Project, "objects"),
              patch.object(r.Event.objects, "filter", side_effect=queryset),
              patch.object(r.c, "run_scope", return_value=self.current.run),
              patch.object(r.c, "revision", return_value="revision"),
              patch.object(r.c, "event", side_effect=record),
              patch.object(r.transaction, "atomic", side_effect=nullcontext),
              patch.object(r.transaction, "on_commit", side_effect=queued.append),
              patch.object(r.delivery, "_delivery_view", return_value={}),
              patch.object(r.delivery, "_launch_delivery") as launch):
            self.current.run.project_id = "projet"
            actor = SimpleNamespace(pk="system-admin")
            preview = r.dispatch(actor, {**request, "action": r.ACTIONS[0]})
            apply = {**request, "action": r.ACTIONS[1], "request_id": "auto-test-1",
                     "expected_digest": preview["expected_digest"],
                     "authorization": "Qualification locale de la reprise attestée."}
            accepted = r.dispatch(actor, apply)
            repeated = r.dispatch(actor, apply)
            self.assertEqual(accepted["receipt"], repeated["receipt"])
            self.assertFalse(accepted["receipt"]["commit_replayed"])
            self.assertEqual(accepted["receipt"]["delivery_id"], 1)
            self.assertEqual(self.current.plan["workspace_projection"]["state"], "SYNCHRONIZED")
            self.assertEqual(len(queued), 1)
            queued[0]()
            launch.assert_called_once_with(1)
        proof = accepted["receipt"]["versioned_projection_boundary"]
        self.assertEqual(self.path.read_bytes(), self.candidate)
        self.assertEqual(self.git("rev-parse", saved["backup_ref"]), proof["files"][0]["backup_oid"])
        self.assertEqual(self.git("cat-file", "blob", saved["backup_ref"]), self.original.decode().strip())
        self.assertEqual(self.git("rev-parse", "HEAD"), self.current.commit_oid)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_divergence_protegee(self):
        r = self.recovery
        self.path.write_bytes(b"edition ulterieure\n")
        with self.assertRaisesRegex(r.c.Refused, "postcommit-local-projection-file-divergent"):
            r.projection_file(self.current, self.conflict, self.captured, apply=True)
        self.assertEqual(self.path.read_bytes(), b"edition ulterieure\n")
        self.assertEqual(self.git("for-each-ref", "refs/cab/projection-preimages"), "")
        with patch.object(r.delivery, "_delivery_keys", return_value=[
            "version", "version-projection", "commit", "project-version", "forge:FORGEJO",
        ]):
            steps = [{"key": key, "state": "COMPLETED", "receipt": {}} for key in r.LOCAL_STEPS]
            steps.append({"key": "forge:FORGEJO", "state": "UNKNOWN", "receipt": {}})
            with self.assertRaisesRegex(r.c.Refused, "postcommit-downstream-dispatched"):
                r.verify_steps(self.current, steps)


def openspec():
    executable = "/home/devops/.local/npm/bin/openspec"
    env = dict(os.environ, OPENSPEC_TELEMETRY="0")
    if (PROJECT / "openspec/changes" / CHANGE).is_dir():
        subprocess.run([executable, "validate", CHANGE, "--strict"], cwd=PROJECT, env=env, check=True)
        return
    spec = Path("openspec/specs") / CAPABILITY / "spec.md"
    raw = (PROJECT / spec).read_bytes()
    delta = (Path(__file__).resolve().parent / "specs" / CAPABILITY / "spec.md").read_text()
    assert delta.splitlines()[2] in raw.decode()
    with TemporaryDirectory(prefix="cab-projection-spec-") as directory:
        path = Path(directory) / spec
        path.parent.mkdir(parents=True)
        path.write_bytes(raw)
        subprocess.run([executable, "validate", CAPABILITY, "--type", "spec", "--strict"],
                       cwd=directory, env=env, check=True)


if __name__ == "__main__":
    from django.conf import settings
    import django

    settings.configure(
        SECRET_KEY="qualification-locale",
        INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
    )
    django.setup()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ProjectionTest)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    openspec()
