"""Qualifier sur deux arbres Git la reprise d'un index ouvert interrompu."""

from contextlib import ExitStack
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import py_compile
import subprocess
import sys
from tempfile import TemporaryDirectory, gettempdir
from types import SimpleNamespace
import unittest
from unittest.mock import patch

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src/cab_platform/git_workspaces.py").is_file())
sys.path[:0] = ["/usr/lib/cab/python", "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django

settings.configure(
    SECRET_KEY="qualification-locale",
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
)
django.setup()

import cab_platform

SOURCE_SHA256 = {
    'git_workspaces.py':
        'eea6a0a3f402ddf4dfce3657fdd143a7d32a67507656bb8b170c26ad46397c10',
    'core/api.py':
        '9f98abd740129be8f0082c3aafe2f4eb7e8938a9fa238cb12e298b4dfdc9db80',
}


def candidate(name):
    source = PROJECT / "src/cab_platform" / name
    if not os.access(source, os.R_OK):
        source = Path(gettempdir()) / ("index1452-" + Path(name).name)
    assert sha256(source.read_bytes()).hexdigest() == SOURCE_SHA256[name]
    return source


key = "cab_platform.git_workspaces"
spec = spec_from_file_location(key, candidate("git_workspaces.py"))
module = module_from_spec(spec)
sys.modules[key] = module
cab_platform.git_workspaces = module
spec.loader.exec_module(module)

from cab_platform.core.commands import Refused
from cab_platform.git_workspaces import interrupted_open_index_proof


def run_git(root, *args, index=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="Recette CAB", GIT_AUTHOR_EMAIL="cab@example.invalid",
               GIT_COMMITTER_NAME="Recette CAB", GIT_COMMITTER_EMAIL="cab@example.invalid",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
    env.pop("GIT_INDEX_FILE", None)
    if index is not None:
        env["GIT_INDEX_FILE"] = str(index)
    return subprocess.check_output(["/usr/bin/git", "-C", root, *args], env=env,
                                   stderr=subprocess.PIPE, text=True).strip()


class OpenIndexRecoveryTest(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        root = Path(stack.enter_context(TemporaryDirectory(prefix="cab-index-recovery-")))
        self.root, self.worktree = root / "repo", root / "worktree"
        self.root.mkdir()
        run_git(self.root, "init", "-b", "main")
        (self.root / "shared.md").write_text("ancienne base\n")
        run_git(self.root, "add", "shared.md")
        run_git(self.root, "commit", "-m", "Base")
        previous = run_git(self.root, "rev-parse", "HEAD")
        (self.root / "shared.md").write_text("nouvelle base\n")
        run_git(self.root, "commit", "-am", "Cible")
        target = run_git(self.root, "rev-parse", "HEAD")
        run_git(self.root, "worktree", "add", "-b", "cab/change/test", self.worktree, target)
        index = root / "private.index"
        backup = Path(str(index) + ".reconciliation-7")
        (self.worktree / "licence.md").write_text("changement qualifié\n")
        for path, base in ((index, target), (backup, previous)):
            run_git(self.worktree, "read-tree", base, index=path)
            run_git(self.worktree, "add", "licence.md", index=path)
        candidate = run_git(self.worktree, "write-tree", index=index)
        keep_oid = run_git(self.worktree, "write-tree", index=backup)
        keep_ref = "refs/cab/session-index/private"
        backup_ref = "refs/cab/session-reconciliation/private/7"
        for name, value in ((keep_ref, candidate), (backup_ref, keep_oid),
                            ("refs/cab/session-base/private", target)):
            run_git(self.root, "update-ref", name, value)
        project = SimpleNamespace(root=str(self.root), owner_uid=os.getuid(), owner_gid=os.getgid())
        source = SimpleNamespace(root=str(self.worktree), owner_uid=os.getuid(), owner_gid=os.getgid())
        self.run = SimpleNamespace(project=project, run_id="RUN-RECETTE", session_id="SID-RECETTE")
        self.index = SimpleNamespace(pk=6, state="OPEN", base_head=previous, keep_oid=keep_oid,
                                     keep_ref=keep_ref, index_path=str(index))
        self.effect = SimpleNamespace(pk=7, state="UNKNOWN", origin={"run_id": self.run.run_id,
                                                                    "session_id": self.run.session_id},
                                      receipt={"index": 6, "phase": "prepared", "previous": previous,
                                               "target": target, "tree": candidate, "keep_oid": keep_oid,
                                               "backup": str(backup), "backup_ref": backup_ref,
                                               "index_sha256_before": sha256(backup.read_bytes()).hexdigest()})
        self.backup = backup
        stack.enter_context(patch("cab_platform.git_workspaces.view", return_value={
            "state": "PREPARED", "base": previous, "target": "refs/heads/main", "branch": "cab/change/test"}))
        stack.enter_context(patch("cab_platform.git_workspaces.source_project", return_value=source))
        stack.enter_context(patch("cab_platform.git_commit_remove.context", return_value=({}, os.environ.copy())))
        stack.enter_context(patch("cab_platform.session_git._index_path", return_value=str(index)))

    def test_candidate_agrees_and_preview_is_read_only(self):
        original_hash = sha256(Path(self.index.index_path).read_bytes()).hexdigest()
        first = interrupted_open_index_proof(self.run, self.index, self.effect)
        self.assertEqual(first["index_sha256"], original_hash)
        second = interrupted_open_index_proof(self.run, self.index, self.effect)
        self.assertEqual(first, second)
        self.assertEqual(first["written"]["licence.md"]["sha256"],
                         sha256((self.worktree / "licence.md").read_bytes()).hexdigest())
        self.assertEqual(self.effect.state, "UNKNOWN")
        self.assertEqual(self.index.base_head, self.effect.receipt["previous"])

    def test_worktree_edit_is_refused(self):
        (self.worktree / "licence.md").write_text("édition indépendante\n")
        with self.assertRaisesRegex(Refused, "git-open-index-recovery-worktree-divergent"):
            interrupted_open_index_proof(self.run, self.index, self.effect)

    def test_changed_backup_is_refused(self):
        with self.backup.open("ab") as stream:
            stream.write(b"alteration")
        with self.assertRaisesRegex(Refused, "git-open-index-recovery-index-divergent"):
            interrupted_open_index_proof(self.run, self.index, self.effect)

    def test_changed_reference_is_refused(self):
        run_git(self.root, "update-ref", "refs/cab/session-base/private", self.index.base_head)
        with self.assertRaisesRegex(Refused, "git-open-index-recovery-reference-divergent"):
            interrupted_open_index_proof(self.run, self.index, self.effect)


if __name__ == "__main__":
    with TemporaryDirectory(prefix="cab-index-syntax-") as directory:
        for name in ("git_workspaces.py", "core/api.py"):
            py_compile.compile(str(candidate(name)),
                               cfile=str(Path(directory) / (Path(name).stem + ".pyc")), doraise=True)
    unittest.main()
