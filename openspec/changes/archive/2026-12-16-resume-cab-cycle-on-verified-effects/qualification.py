"""Recette ciblée des reprises CAB sur un seul atelier Git/PostgreSQL."""
import asyncio
from contextlib import contextmanager, nullcontext
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory, gettempdir
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, Mock, patch

PROJECT = Path.cwd()
WORKSHOP = Path(gettempdir()) / "cab-protocol-inputs"
SOURCE = WORKSHOP / "src" if (WORKSHOP / "src/cab_platform/__init__.py").is_file() else PROJECT / "src"
sys.path[:0] = [str(SOURCE), "/usr/lib/cab/python-vendor"]
CHANGE = "resume-cab-cycle-on-verified-effects"
BIN = Path("/usr/lib/postgresql/17/bin")


@contextmanager
def postgres(root):
    data = root / "pg"
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    subprocess.run([BIN / "initdb", "-D", data, "-U", "postgres", "-A", "trust", "--no-locale", "-E", "UTF8"],
                   check=True, stdout=subprocess.DEVNULL)
    subprocess.run([BIN / "pg_ctl", "-D", data, "-l", root / "postgres.log", "-w", "start",
                    "-o", f"-h 127.0.0.1 -p {port} -k ''"], check=True, stdout=subprocess.DEVNULL)
    try:
        yield port
    finally:
        subprocess.run([BIN / "pg_ctl", "-D", data, "-m", "fast", "-w", "stop"],
                       check=True, stdout=subprocess.DEVNULL)


class ProtocolTest(unittest.TestCase):
    def test_expired_lookup_releases_only_its_request(self):
        from cab_platform.mcp_bridge import Bridge, READ_TIMEOUT, key

        bridge = Bridge("codex")
        bridge.output = AsyncMock()
        messages = [{"id": number, "method": "tools/call", "params": {"name": name}}
                    for number, name in ((1, "session_delivery_status"), (2, "session_delivery_start"))]
        with patch("cab_platform.mcp_bridge.time.monotonic", return_value=2):
            for message in messages:
                marker = key(message["id"])
                bridge.pending[marker] = message
                bridge.record_read(marker, message)
        asyncio.run(bridge.expire_reads(2 + READ_TIMEOUT))
        self.assertEqual(list(bridge.pending), [key(2)])
        self.assertEqual(bridge.expired_reads, {key(1)})
        self.assertFalse(bridge.quiet())
        bridge.output.assert_awaited_once()
        self.assertEqual(bridge.output.await_args.args[0]["id"], 1)
        self.assertFalse(bridge.uncertain)

    def test_confirmed_commit_can_keep_the_worktree_and_continue(self):
        from cab_platform import branch_alignment as alignment
        from cab_platform.core.commands import Refused
        from cab_platform.core.models import GitDelivery

        commit = "a" * 40
        run = SimpleNamespace(configuration={"git_worktree": {
            "branch": "cab/change/test", "root": "/worktree", "target": "refs/heads/main"}})
        delivery = SimpleNamespace(pk=514, run=run, save=Mock(), plan={
            "publication_ref": "publication-stage-11",
            "workspace_projection": {"state": "SYNCHRONIZED", "commit": commit}})
        with (patch.object(GitDelivery.objects, "select_related") as rows,
              patch.object(alignment, "git_guard", side_effect=nullcontext),
              patch.object(alignment, "_archived", return_value=True),
              patch.object(alignment, "_record_cleanup") as record,
              patch.object(alignment, "retire_workspace", side_effect=Refused("git-alignment-worktree-local-content")) as retire,
              patch("cab_platform.session_delivery._set_delivery_state") as fail):
            rows.return_value.get.return_value = delivery
            self.assertTrue(alignment.complete_publication_cleanup(514, commit))
            self.assertTrue(alignment.complete_publication_cleanup(514, commit))
            retire.assert_called_once()
            fail.assert_not_called()
            self.assertEqual(delivery.plan["worktree_cleanup"]["state"], "DEFERRED")
            self.assertEqual(record.call_args.args[1], "COMPLETED")
            with self.assertRaisesRegex(Refused, "git-alignment-delivery-proof-divergent"):
                alignment.complete_publication_cleanup(514, "b" * 40)
            delivery.plan.pop("worktree_cleanup")
            delivery.plan["workspace_projection"] = {"state": "PENDING", "head": commit, "commit": commit,
                                                      "conflicts": [{"path": "BUILD.md", "reason": "foreign-reservation"}]}
            self.assertTrue(alignment.complete_publication_cleanup(514, commit))
            self.assertEqual(delivery.plan["worktree_cleanup"]["reason"], "git-alignment-projection-reserved")
            delivery.plan.pop("worktree_cleanup")
            delivery.plan["workspace_projection"]["conflicts"][0]["reason"] = "local-edits-protected"
            self.assertFalse(alignment.complete_publication_cleanup(514, commit))
            fail.assert_called_once()

    def test_git_candidate_and_scoped_proof_and_journal(self):
        from cab_platform.core import commands, run_evidence
        from cab_platform import publication_changelog as journal
        with TemporaryDirectory(prefix="cab-protocole-git-") as directory:
            root = Path(directory)
            git_env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
                           GIT_AUTHOR_NAME="CAB", GIT_AUTHOR_EMAIL="cab@example.invalid",
                           GIT_COMMITTER_NAME="CAB", GIT_COMMITTER_EMAIL="cab@example.invalid")
            def git(*args):
                return subprocess.check_output(["/usr/bin/git", "-C", directory, *args], env=git_env,
                                               stderr=subprocess.PIPE).strip()
            git("init", "-b", "main")
            (root / "app.py").write_text("value = 1\n")
            (root / "tasks.md").write_text("- [ ] Étape\n")
            git("add", "app.py", "tasks.md")
            git("commit", "-m", "Candidat attesté")
            oid = git("rev-parse", "HEAD")
            run = SimpleNamespace(project=object(), change="catalogue", mandate={"paths": ["app.py", "tasks.md"]})
            check = {"inputs": ["app.py"]}
            with patch("cab_platform.git_workspaces.source_root", return_value=root):
                original = run_evidence.check_input_revision(run, check)
                self.assertIsNotNone(original)
                (root / "tasks.md").write_text("- [x] Étape\n")
                self.assertTrue(run_evidence.same_check_inputs(run, check, {"input_revision": original}))
                (root / "app.py").write_text("value = 2\n")
                self.assertFalse(run_evidence.same_check_inputs(run, check, {"input_revision": original}))
            self.assertEqual(git("rev-parse", "HEAD"), oid)
            history = b"# Historique des versions\n\n## 4.20.4 - 2026-12-16-12-00 - Publi\xc3\xa9\n"
            draft = b"# Historique des versions\n\n    - 2026-12-16-13-00 - catalogue\n        * Reprise.\n\n"
            previous = {"state": "PENDING", "change": ["2026-12-16-13-00", "catalogue"],
                        "history": commands.digest(journal.parse(history))}
            raw = draft + history.split(b"\n\n", 1)[1]
            self.assertEqual(journal.attested_draft_history(run, raw, previous), journal.parse(history))
            with (patch("cab_platform.git_commit_remove.context", return_value=({}, {})),
                  patch("cab_platform.session_delivery._head", return_value=("refs/heads/main", oid.decode())),
                  patch.object(journal, "git_blob", return_value=history)):
                divergent = raw.replace(b"4.20.4", b"4.20.3")
                self.assertIsNone(journal.attested_draft_history(run, divergent, previous))

    def test_recovery_adopts_only_a_confirmed_preview(self):
        from cab_platform import service, git_workspaces
        from cab_platform.core.models import Actor, GitSessionEffect
        actor = object()
        effect = SimpleNamespace(pk=1452, run=SimpleNamespace(project_id="projet", run_id="licences"))
        with (patch.object(Actor.objects, "filter") as actors, patch.object(GitSessionEffect.objects, "filter") as effects,
              patch.object(git_workspaces, "reconcile_interrupted_open_index",
                           side_effect=[{"expected_digest": "a" * 64}, {"state": "RECONCILED"}]) as reconcile):
            actors.return_value.first.return_value = actor
            effects.return_value.select_related.return_value.order_by.return_value = [effect]
            service.recover_completed_index_reconciliations()
        first, second = reconcile.call_args_list
        self.assertTrue(first.kwargs["preview"])
        self.assertFalse(second.kwargs["preview"])
        self.assertEqual(second.args[1]["expected_digest"], "a" * 64)
        self.assertEqual(second.args[1]["request_id"], "auto-open-index-1452")


def openspec():
    executable = "/home/devops/.local/npm/bin/openspec"
    env = dict(os.environ, OPENSPEC_TELEMETRY="0")
    if (PROJECT / "openspec/changes" / CHANGE).is_dir():
        subprocess.run([executable, "validate", CHANGE, "--strict"], env=env, check=True)
        return
    archive = Path(__file__).resolve().parent
    with TemporaryDirectory(prefix="cab-protocole-canon-") as directory:
        root = Path(directory)
        for capability in ("git-delivery-recovery", "publication-cycle", "resource-reservations"):
            rel = Path("openspec/specs") / capability / "spec.md"
            canon = PROJECT / rel
            if not os.access(canon, os.R_OK):
                canon = WORKSHOP / rel
            raw = canon.read_bytes()
            delta = (archive / "specs" / capability / "spec.md").read_text()
            titles = [line for line in delta.splitlines() if line.startswith("### Requirement: ")]
            assert titles and all(title in raw.decode() for title in titles), capability
            target = root / rel
            target.parent.mkdir(parents=True)
            target.write_bytes(raw)
            result = subprocess.run([executable, "validate", capability, "--type", "spec", "--strict", "--json"],
                                    cwd=root, env=env, text=True, capture_output=True)
            [item] = json.loads(result.stdout)["items"]
            baseline = [{"level": "WARNING", "path": "requirements[37]", "message":
                         "Requirement text is very long (>500 characters). Move examples and edge cases into scenarios, "
                         "or split it into separate requirements that each state one behavior."}]
            assert (result.returncode, item["issues"]) == (0, []) or (
                capability == "publication-cycle" and (result.returncode, item["issues"]) == (1, baseline)), item
    print("OpenSpec valide. Aucun nouvel avertissement du canon.")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="cab-protocole-") as directory:
        root = Path(directory)
        with postgres(root) as port:
            from django.conf import settings
            import django
            settings.configure(
                SECRET_KEY="qualification-locale",
                INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
                DATABASES={"default": {"ENGINE": "django.db.backends.postgresql", "NAME": "postgres",
                                       "USER": "postgres", "HOST": "127.0.0.1", "PORT": port}},
            )
            django.setup()
            from django.db import connection
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                assert cursor.fetchone() == (1,)
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(ProtocolTest)
            if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
                raise SystemExit(1)
        openspec()
