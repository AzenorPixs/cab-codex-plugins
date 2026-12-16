"""Recette HVP1 des plans CICDF et de la reprise avant effet."""

from contextlib import nullcontext
from hashlib import sha256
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
               if (path / "src/cab_platform/session_delivery.py").is_file())
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django
settings.configure(SECRET_KEY="qualification-locale",
                   INSTALLED_APPS=["django.contrib.auth","django.contrib.contenttypes","cab_platform.core"])
django.setup()

from cab_platform import delivery_scope, session_delivery as delivery, undispatched_delivery_recovery as recovery
from cab_platform.core import commands as c
from cab_platform import stage_protocol


class RealGitPlans(unittest.TestCase):
    def test_same_git_base_and_distinct_historical_options(self):
        with TemporaryDirectory(prefix="cab-cicdf-plan-") as directory:
            root = Path(directory)

            def git(*args, environment=None):
                return subprocess.run(
                    ["/usr/bin/git", "-C", str(root), *args],
                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    env=dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
                             **(environment or {})),
                ).stdout.strip()

            git("init","-b","main","--quiet")
            git("config","user.name","Recette CAB")
            git("config","user.email","qualification@example.invalid")
            (root/"app.py").write_text("print('base')\n")
            (root/"STATISTICS.md").write_text("# Rapport initial\n")
            git("add","app.py","STATISTICS.md")
            git("commit","-qm","Base de recette")
            head=git("rev-parse","HEAD")
            index_dir=root/".git/cab-session-index"
            index_dir.mkdir()
            token=sha256(b"change:session").hexdigest()
            index_path=str(index_dir/(token+".index"))
            git("read-tree",head,environment={"GIT_INDEX_FILE":index_path})
            (root/"app.py").write_text("print('version qualifiée')\n")
            (root/"STATISTICS.md").write_text("# Rapport de qualification\n")

            project=SimpleNamespace(root=str(root),creation_state="READY",owner_uid=os.geteuid(),owner_gid=os.getegid())
            index=SimpleNamespace(state="OPEN",base_head=head,change_id="change",session_id="session",
                                  index_path=index_path,pk=1,initial_run_id=None,origin={})
            run=SimpleNamespace(configuration={"cycle_profile":"publication-12-v1","statistics_at_closure":False})

            with (patch.object(delivery_scope.GitSessionEffect,"objects") as effects,
                  patch.object(delivery_scope.GitSessionIndex,"objects") as indexes,
                  patch.object(stage_protocol,"_publication_snapshot") as snapshot):
                effects.filter.return_value.exclude.return_value.exists.return_value=False
                indexes.filter.return_value.select_related.return_value.order_by.return_value=[index]

                def plan(**options):
                    return delivery.preflight_commit(project,index,"0.0.1",["app.py","STATISTICS.md"],
                                                     complete=True,**options)

                legacy=plan(include_reports=True)
                worker=plan(**delivery.publication_report_options(run))
                self.assertEqual(legacy["head"],worker["head"])
                self.assertEqual(legacy["index_digest"],worker["index_digest"])
                self.assertIn("STATISTICS.md",legacy["publication_reports"]["snapshot"]["paths"])
                self.assertNotIn("STATISTICS.md",worker["paths"])
                self.assertNotEqual(c.digest(legacy),c.digest(worker))
                admitted={"git_sha256":c.digest(legacy),"head":head,"index":1}
                canonical={"git_sha256":c.digest(worker),"head":head,"index":1}
                snapshot.return_value=admitted
                self.assertTrue(recovery.verify_late_admission(run,{},worker,admitted,canonical,requalify=False))
                snapshot.assert_called_once_with(run,{},legacy_reports=True)

                with self.assertRaisesRegex(c.Refused,"unstarted-delivery-admission-divergent"):
                    recovery.verify_late_admission(run,{},worker,admitted,canonical,requalify=True)
                stale={**admitted,"git_sha256":"a"*64}
                with self.assertRaisesRegex(c.Refused,"unstarted-delivery-admission-divergent"):
                    recovery.verify_late_admission(run,{},worker,stale,canonical,requalify=False)

                # Modifier le contenu sans changer HEAD ni l’index privé reste un refus.
                (root/"app.py").write_text("print('contenu différent')\n")
                altered={**canonical,"git_sha256":c.digest(plan(**delivery.publication_report_options(run)))}
                with self.assertRaisesRegex(c.Refused,"unstarted-delivery-admission-divergent"):
                    recovery.verify_late_admission(run,{},worker,admitted,altered,requalify=False)
                self.assertEqual(git("rev-parse","HEAD"),head)
                self.assertEqual(git("tag","--list"),"")

    def test_scoped_reconciliation_keeps_receipt_and_does_not_dispatch(self):
        actor=SimpleNamespace(active=True,pk="system-admin",uid=0,role="admin")
        entry={"stage":11,"cab":{"state":"ADMITTED"}}
        run=SimpleNamespace(run_id="recette",configuration={stage_protocol.KEY:{"current":entry,"active":{}}})
        class Receipt:
            pk=2
            state="FAILED"
            plan={"git":{"head":"base"}}
            def save(self, **kwargs):
                pass
        row=Receipt()
        proof={"state":"FAILED","ready":True,"resume_stage":11,
               "reason":"missing-version-preparation","preparation":{"event":7}}
        payload={"project_id":"document","run_id":"recette","delivery_id":2}
        with (patch.object(recovery,"git_guard",side_effect=nullcontext),
              patch.object(recovery.transaction,"atomic",side_effect=nullcontext),
              patch.object(recovery.GitDelivery,"objects") as deliveries,
              patch.object(recovery.Event,"objects") as events,
              patch.object(recovery.c,"run_scope",return_value=run),
              patch.object(recovery.c,"event") as record,
              patch.object(stage_protocol,"_save") as save,
              patch.object(recovery,"before_effect_snapshot",return_value=proof),
              patch.object(delivery,"start_delivery") as start,
              patch.object(delivery,"commit_session") as commit):
            deliveries.select_for_update.return_value.filter.return_value.first.return_value=row
            events.filter.return_value.first.return_value=None
            preview=recovery.dispatch_before_effect(actor,{**payload,"action":"inspect_unstarted_delivery"})
            result=recovery.dispatch_before_effect(actor,{**payload,"action":"reconcile_unstarted_delivery",
                "expected_digest":preview["expected_digest"],"request_id":"reprise-recette",
                "authorization":"Qualification HVP1 sur le reçu de recette uniquement."})
            self.assertEqual(result["delivery_id"],2)
            self.assertEqual(result["state"],"FAILED_NO_EFFECTS")
            self.assertFalse(result["effects_issued"])
            self.assertEqual(result["resume_stage"],11)
            record.assert_called_once()
            save.assert_called_once()
            start.assert_not_called()
            commit.assert_not_called()


if __name__ == "__main__":
    change=PROJECT/"openspec/changes/align-cicdf-before-effect-git-plans"
    binary="/home/devops/.local/npm/bin/openspec"
    env=dict(os.environ,OPENSPEC_TELEMETRY="0")
    if change.is_dir():
        subprocess.run([binary,"validate",change.name,"--strict"],cwd=PROJECT,env=env,check=True)
    else:
        observed=subprocess.run([binary,"validate","publication-cycle","--type","spec","--strict","--json"],
                                cwd=PROJECT,env=env,capture_output=True,text=True)
        items=json.loads(observed.stdout)["items"]
        expected=[{"level":"WARNING","path":"requirements[37]","message":
                   "Requirement text is very long (>500 characters). Move examples and edge cases into scenarios, "
                   "or split it into separate requirements that each state one behavior."}]
        assert len(items)==1 and items[0]["id"]=="publication-cycle"
        assert observed.returncode==0 and not items[0]["issues"] or observed.returncode==1 and items[0]["issues"]==expected
    unittest.main()
