"""Recette de la reprise CICDF après rafraîchissement du cache de stat."""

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

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src/cab_platform/session_git.py").is_file())
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django
settings.configure(SECRET_KEY="qualification-locale",
                   INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"])
django.setup()

from cab_platform import session_git, stage_protocol, undispatched_delivery_recovery as recovery
from cab_platform.core import commands as c
from cab_platform.git_commit_remove import context


class PrivateIndexCache(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory(prefix="cab-cicdf-index-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.base_env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Recette CAB")
        self.git("config", "user.email", "recette@example.invalid")
        self.file = self.root / "CHANGELOG.md"
        self.file.write_text("Version préparée\n")
        self.git("add", "CHANGELOG.md")
        self.git("commit", "-qm", "Conservation")
        self.keep = "refs/cab/session-index/recette"
        self.git("update-ref", self.keep, "HEAD")
        private = self.root / ".git" / "recette.index"
        private.write_bytes((self.root / ".git" / "index").read_bytes())
        self.index = SimpleNamespace(index_path=str(private), keep_ref=self.keep, keep_oid=self.git("rev-parse", "HEAD"))
        self.project = SimpleNamespace(root=str(self.root), owner_uid=os.geteuid(), owner_gid=os.getegid(),
                                       creation_state="READY")
        self.options, self.env = context(self.project)
        self.historical = self.digest()
        os.utime(self.file, (self.file.stat().st_atime, self.file.stat().st_mtime - 15))

    def git(self, *args, private=False):
        env = self.base_env
        if private:
            env = {**env, "GIT_INDEX_FILE": self.index.index_path}
        return subprocess.check_output(["/usr/bin/git", "-C", str(self.root), *args], env=env, text=True).strip()

    def digest(self):
        return hashlib.sha256(Path(self.index.index_path).read_bytes()).hexdigest()

    def evidence(self, stored, *, allow_cache=True):
        return recovery.private_index_evidence(
            self.project, self.index, self.options, self.env, self.digest(), stored,
            {"index_sha256": self.historical}, allow_cache=allow_cache,
        )

    def test_read_only_then_stat_refresh(self):
        self.assertEqual(session_git.verify_releasable_index(
            self.project, self.index.index_path, ["CHANGELOG.md"]), self.historical)
        session_git.git_snapshot(self.project, self.index.index_path)
        self.assertEqual(self.digest(), self.historical)
        self.git("update-index", "--really-refresh", private=True)
        observed = self.digest()
        self.assertNotEqual(observed, self.historical)
        self.assertEqual(self.git("rev-parse", self.keep + "^{tree}"), self.git("write-tree", private=True))
        self.assertEqual(self.evidence(observed), {
            "admission_sha256": self.historical, "receipt_sha256": observed, "keep_oid": self.index.keep_oid,
        })
        self.assertEqual(self.digest(), observed)
        with self.assertRaisesRegex(c.Refused, "unstarted-delivery-index-divergent"):
            self.evidence(observed, allow_cache=False)
        self.file.write_text("Contenu divergent\n")
        self.git("add", "CHANGELOG.md", private=True)
        with self.assertRaisesRegex(c.Refused, "unstarted-delivery-index-divergent"):
            self.evidence(observed)
        with self.assertRaisesRegex(c.Refused, "unstarted-delivery-index-divergent"):
            self.evidence(self.digest())

    def test_reconstruct_both_plans_and_reject_other_differences(self):
        self.git("update-index", "--really-refresh", private=True)
        stored = {"index_digest": self.digest(), "head": self.index.keep_oid, "paths": ["CHANGELOG.md"]}
        candidate = {"git_sha256": c.digest(stored)}
        cache = self.evidence(self.digest())
        historical = {**stored, "index_digest": self.historical}
        canonical_admission = {"git_sha256": c.digest(historical), "revision": "qualifiée"}
        historic_with_reports = {"git_sha256": c.digest({**historical, "reports": True}), "revision": "qualifiée"}
        run, cab = object(), {}
        with patch.object(stage_protocol, "_publication_snapshot", side_effect=[canonical_admission]) as snapshot:
            self.assertFalse(recovery.verify_late_admission(run, cab, stored, canonical_admission, candidate,
                                                           requalify=False, private_cache=cache))
            snapshot.assert_called_once_with(run, cab, historical_index_digest=self.historical)
        with patch.object(stage_protocol, "_publication_snapshot", side_effect=[canonical_admission, historic_with_reports]):
            self.assertTrue(recovery.verify_late_admission(run, cab, stored, historic_with_reports, candidate,
                                                          requalify=False, private_cache=cache))
        with patch.object(stage_protocol, "_publication_snapshot", side_effect=[canonical_admission, historic_with_reports]):
            altered = {**historic_with_reports, "revision": "divergente"}
            with self.assertRaisesRegex(c.Refused, "unstarted-delivery-admission-divergent"):
                recovery.verify_late_admission(run, cab, stored, altered, candidate,
                                               requalify=False, private_cache=cache)
        with self.assertRaisesRegex(c.Refused, "unstarted-delivery-admission-divergent"):
            recovery.verify_late_admission(run, cab, stored, canonical_admission, candidate,
                                           requalify=True, private_cache=cache)


if __name__ == "__main__":
    binary = "/home/devops/.local/npm/bin/openspec"
    change = PROJECT / "openspec/changes/reconcile-cicdf-private-index-stat-cache"
    env = {**os.environ, "OPENSPEC_TELEMETRY": "0"}
    if change.is_dir():
        subprocess.run([binary, "validate", change.name, "--strict"], cwd=PROJECT, env=env, check=True)
    else:
        result = subprocess.run([binary, "validate", "publication-cycle", "--type", "spec", "--strict", "--json"],
                                cwd=PROJECT, env=env, capture_output=True, text=True)
        item, = json.loads(result.stdout)["items"]
        assert item["id"] == "publication-cycle"
        assert not item["issues"] or item["issues"] == [{
            "level": "WARNING", "path": "requirements[37]",
            "message": "Requirement text is very long (>500 characters). Move examples and edge cases into scenarios, "
                       "or split it into separate requirements that each state one behavior.",
        }]
    unittest.main()
