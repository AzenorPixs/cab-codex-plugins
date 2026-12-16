"""Recette des références de remédiation sur dépôts et registre jetables."""

from contextlib import ExitStack, contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src/cab_platform/requested_effects.py").is_file())
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django
settings.configure(SECRET_KEY="qualification-locale",
                   INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"])
django.setup()

from cab_platform import closure_git, requested_effects, session_delivery
from cab_platform.core.commands import Refused


@contextmanager
def docker_artifact(root):
    """Le registre de recette écoute uniquement sur une adresse locale."""
    image = f"cab-reprise-recette:{root.name}"

    def docker(*args, check=True):
        return subprocess.run(["/usr/bin/docker", *args], cwd=root, check=check, capture_output=True, text=True)

    (root / "Dockerfile").write_text("FROM scratch\nCOPY entrypoint.sh /entrypoint.sh\n")
    try:
        failed = docker("build", "--network", "none", "-t", image, ".", check=False)
        assert failed.returncode and "entrypoint.sh" in failed.stderr, failed.stderr
        yield lambda: (root / "entrypoint.sh").write_text("#!/bin/sh\nexit 0\n")
    finally:
        docker("image", "rm", image, check=False)


def verify_registry(root):
    image = f"cab-reprise-recette:{root.name}"

    def docker(*args, check=True):
        return subprocess.run(["/usr/bin/docker", *args], cwd=root, check=check, capture_output=True, text=True)

    cid = docker("run", "-d", "--rm", "--pull", "never", "-p", "127.0.0.1::5000", "registry:3").stdout.strip()
    tag = None
    try:
        endpoint = docker("port", cid, "5000/tcp").stdout.strip()
        tag = endpoint + "/cab-recette:0.0.1"
        docker("build", "--network", "none", "-t", image, ".")
        docker("tag", image, tag)
        output = docker("push", tag).stdout
        request = Request(f"http://{endpoint}/v2/cab-recette/manifests/0.0.1",
                          headers={"Accept": "application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"})
        with urlopen(request, timeout=10) as response:
            digest = response.headers["Docker-Content-Digest"]
            assert digest == "sha256:" + hashlib.sha256(response.read()).hexdigest()
        assert digest in output
        print("Digest distant du registre jetable", digest, flush=True)
        return digest
    finally:
        docker("rm", "-f", cid, check=False)
        if tag:
            docker("image", "rm", tag, check=False)


class Steps(list):
    def filter(self, *, key__startswith):
        return [step for step in self if step.key.startswith(key__startswith)]


class ForgeRemediation(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory(prefix="cab-forges-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.names = ("FORGEJO", "GITHUB", "GITLAB")
        self.urls = {name: str(self.root / f"{name}.git") for name in self.names}
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Recette CAB")
        self.git("config", "user.email", "recette@example.invalid")
        for remote in self.urls.values():
            self.git("init", "--bare", "--initial-branch=fixture", "-q", remote)
        self.git("commit", "--allow-empty", "-qm", "Candidat initial")
        self.parent = self.sha("HEAD")
        self.git("tag", "0.0.1")
        self.values = {f"REMOTE_{name}_{key}": value
                       for name in self.names for key, value in (("OWNER", "recette"), ("REPOSITORY", name),
                                                                  ("BRANCH", "main"))}
        self.project = SimpleNamespace(root=str(self.root))
        self.row = SimpleNamespace(pk=2, project=self.project, commit_oid=self.parent,
                                   tag_oid=self.sha("refs/tags/0.0.1"), version="0.0.1",
                                   steps=Steps(SimpleNamespace(key="forge:" + name, state="PENDING", receipt={})
                                               for name in self.names),
                                   plan={"forges": [{"name": name, "branch": "main", "signature": name, "remote": ""}
                                                     for name in self.names]})
        stack = ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch("cab_platform.forge_push.context", side_effect=self.forge))
        stack.enter_context(patch("cab_platform.forge_repository.identity", side_effect=lambda _p, _v, name: name))
        stack.enter_context(patch("cab_platform.project_metadata.read_metadata",
                                  return_value={"state": "ready", "values": self.values}))
        stack.enter_context(patch("cab_platform.forge_push.remote_git", side_effect=self.remote_git))
        stack.enter_context(patch("cab_platform.forge_sync.remote_git", side_effect=self.remote_git))

    def git(self, *args):
        return subprocess.run(["/usr/bin/git", "-C", str(self.root), *args],
                              capture_output=True, text=True, check=True)

    def sha(self, rev):
        return self.git("rev-parse", rev).stdout.strip()

    def forge(self, project, name):
        return (self.values, "recette", "main", self.urls[name], os.getegid(), {}, os.environ.copy())

    def remote_git(self, _project, _forge, _owner, _group, _options, env, *args, timeout=30):
        result = subprocess.run(["/usr/bin/git", "-C", str(self.root), *args],
                                capture_output=True, env=env, timeout=timeout)
        return result

    def preview(self):
        return requested_effects.remediation_remote_plan(self.row, self.parent, preserve=False)

    def current(self, forge):
        return dict(line.split()[::-1] for line in self.git(
            "ls-remote", "--refs", self.urls[forge]).stdout.splitlines())

    def test_artifact_failure_then_one_publish_on_same_receipt(self):
        # Le worker de recette exécute les mêmes contrôles et les envois atomiques.
        for name in self.names:
            self.assertEqual(self.current(name), {})
        if os.environ.get("CAB_RECETTE_REGISTRE") == "1":
            with docker_artifact(self.root) as fix:
                fix()
                self.verify_candidate()
                self.publish_candidate(registry=True)
        else:
            (self.root / "entrypoint.sh").write_text("#!/bin/sh\nexit 0\n")
            self.verify_candidate()
            self.publish_candidate()

    def verify_candidate(self):
        self.git("add", "entrypoint.sh")
        self.git("commit", "-qm", "Candidat corrigé et qualifié")
        self.git("tag", "-f", "0.0.1")
        self.assertNotEqual(self.parent, self.sha("HEAD"))
        self.assertEqual(self.git("show", "HEAD:entrypoint.sh").stdout, "#!/bin/sh\nexit 0\n")

    def publish_candidate(self, *, registry=False):
        preview = self.preview()
        self.assertEqual(preview, self.preview())
        self.assertTrue(all(x["previous"] == "" and x["previous_tag"] == "" for x in preview))
        commit, tag = self.sha("HEAD"), self.sha("refs/tags/0.0.1")
        self.row.commit_oid, self.row.tag_oid = commit, tag
        self.row.run = SimpleNamespace()
        self.row.concurrent = False
        self.row.state = "PARTIAL"
        self.row.plan.update({"env_sha256": "fixture", "isolated_artifacts": True,
                             "docker": True, "debian": False, "workspace_projection": {},
                             "changelog_projection": {}, "scope": "project"})
        for target in self.row.plan["forges"]:
            target["previous_tag"] = ""
        for key in ["build:docker", *[f"{prefix}:{name}" for prefix in ("release", "verify") for name in self.names]]:
            self.row.steps.append(SimpleNamespace(key=key, state="PENDING", receipt={}))
        steps = {step.key: step for step in self.row.steps}
        self.row.steps = SimpleNamespace(
            get=lambda *, key: steps[key],
            filter=lambda *, key__startswith, state: [step for step in steps.values()
                                                       if step.key.startswith(key__startswith) and step.state == state])
        publications, digests = [], []

        def record(delivery_id, key, state, receipt=None):
            self.assertEqual(delivery_id, self.row.pk)
            steps[key].state = state
            if receipt is not None:
                steps[key].receipt.update(receipt)

        def reserve(row, key):
            record(row.pk, key, "RUNNING")
            return True

        def update(delivery_id, key, receipt):
            record(delivery_id, key, "RUNNING", receipt)

        def build(project, kind, version, before, **kwargs):
            self.assertEqual(kind, "docker")
            self.assertTrue(all(not self.current(name) for name in self.names))
            before({"kind": kind})
            return {"exit_code": 0, "artifact": {"reference": commit}}

        def publish(project, target, version, plan, before, *, delivery_id, artifacts):
            name = target["name"]
            self.assertEqual(delivery_id, self.row.pk)
            self.assertEqual(artifacts["docker"]["reference"], commit)
            self.assertEqual(self.current(name), {"refs/heads/main": commit, "refs/tags/0.0.1": tag})
            self.assertNotIn(name, publications)
            before({"version": version})
            publications.append(name)
            if not digests:
                digests.append(verify_registry(self.root) if registry else "fixture")
            return {"verified": True, "digest": digests[0]}

        from cab_platform.core.models import GitDelivery, Project
        with ExitStack() as stack:
            for name, effect in {
                "_set_step": record,
                "_start_reserved_step": reserve,
                "_update_step_receipt": update,
                "_set_delivery_state": lambda delivery_id, state: setattr(self.row, "state", state),
                "execute_native_build": build,
                "execute_native_publication": publish,
            }.items():
                stack.enter_context(patch.object(session_delivery, name, side_effect=effect))
            stack.enter_context(patch.object(session_delivery, "_retire_index"))
            stack.enter_context(patch.object(session_delivery, "attest_delivery"))
            stack.enter_context(patch.object(GitDelivery.objects, "select_related")).return_value.get.return_value = self.row
            stack.enter_context(patch.object(Project.objects, "get", return_value=self.project))
            stack.enter_context(patch("cab_platform.core.archive_retirement.scoped_worktree", return_value=None))
            stack.enter_context(patch("cab_platform.branch_alignment.complete_publication_cleanup", return_value=True))
            self.project.pk = "fixture"
            result = {"commit": commit, "tag_oid": tag}
            session_delivery._continue_after_commit(self.row.pk, result)
            self.assertEqual(self.row.state, "COMPLETED")
            session_delivery._continue_after_commit(self.row.pk, result)
        self.assertCountEqual(publications, self.names)
        for target in preview:
            self.assertTrue(closure_git.send(self.project, target, commit, tag)["reconciled"])
        self.assertEqual(self.row.pk, 2)

    def test_publication_passage_belongs_to_the_reconciled_receipt(self):
        from cab_platform.change_stage_metrics import PROFILE

        self.row.plan["publication_ref"] = "publication-stage-16"
        entry = {"stage": 11, "cab": {"state": "ADMITTED", "delivery_id": self.row.pk,
                                      "version": self.row.version, "reference": "publication-stage-23"}}
        run = SimpleNamespace(configuration={"cycle_profile": PROFILE, "stage_protocol": {"current": entry}})
        with patch("cab_platform.change_stage_metrics.statistics_at_closure", return_value=True):
            self.assertEqual(requested_effects.remediation_publication_reference(run, self.row),
                             "publication-stage-23")
            entry["cab"]["delivery_id"] = 3
            with self.assertRaisesRegex(Refused, "session-effect-publication-passage-divergent"):
                requested_effects.remediation_publication_reference(run, self.row)

    def test_mixed_receipts_and_divergences(self):
        initial = self.preview()
        closure_git.send(self.project, initial[0], self.parent, self.row.tag_oid)
        step = next(step for step in self.row.steps if step.key == "forge:" + initial[0]["forge"])
        step.state = "COMPLETED"
        step.receipt = {"commit": self.parent, "tag_oid": self.row.tag_oid, "verified": True}
        mixed = self.preview()
        self.assertEqual(mixed[0]["previous"], self.parent)
        self.assertEqual(mixed[0]["previous_tag"], self.row.tag_oid)
        self.assertTrue(all(not t["previous"] for t in mixed[1:]))

        other = mixed[1]["forge"]
        self.git("push", self.urls[other], "refs/tags/0.0.1")
        with self.assertRaisesRegex(Refused, "closure-git-remote-changed"):
            self.preview()
        self.git("push", self.urls[other], ":refs/tags/0.0.1", "HEAD:refs/heads/main")
        with self.assertRaisesRegex(Refused, "closure-git-unpublished-parent"):
            self.preview()
        self.git("push", self.urls[other], ":refs/heads/main")

        pending = next(item for item in self.row.steps if item.key == "forge:" + other)
        pending.state = "UNKNOWN"
        with self.assertRaisesRegex(Refused, "session-effect-forge-outcome-unconfirmed"):
            self.preview()
        pending.state = "PENDING"
        pending.receipt = {"commit": self.parent}
        with self.assertRaisesRegex(Refused, "session-effect-forge-outcome-unconfirmed"):
            self.preview()


if __name__ == "__main__":
    binary = "/home/devops/.local/npm/bin/openspec"
    change = PROJECT / "openspec/changes/recover-cicdf-before-first-forge-push"
    env = {**os.environ, "OPENSPEC_TELEMETRY": "0"}
    if change.is_dir():
        subprocess.run([binary, "validate", change.name, "--strict"], cwd=PROJECT, env=env, check=True)
    else:
        result = subprocess.run([binary, "validate", "publication-cycle", "--type", "spec", "--strict", "--json"],
                                cwd=PROJECT, env=env, capture_output=True, text=True)
        item, = json.loads(result.stdout)["items"]
        assert item["id"] == "publication-cycle" and all(issue["level"] == "WARNING" for issue in item["issues"])
    unittest.main(argv=[__file__])
