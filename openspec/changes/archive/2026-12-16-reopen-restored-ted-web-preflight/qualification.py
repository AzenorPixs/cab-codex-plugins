"""Vérifie la reprise TED après restauration et ses gardes."""

from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src/cab_platform/ted_host.py").is_file())
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django
settings.configure(SECRET_KEY="qualification-locale",
                   INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"])
django.setup()

from cab_platform import ted_host


class RestoreTest(unittest.TestCase):
    def setUp(self):
        self.run = SimpleNamespace(project_id="projet", run_id="run", generation=1)
        self.files = {"src/cab_platform/addition.py": {"baseline":None,"current":"ajout"}}
        self.record = {
            "profile":"active-web", "root":"/usr/lib/cab/web", "state":"ACTIVE",
            "web_active":"candidat", "web_baseline":"initial", "web_baseline_checks":{},
            "web_adapter":{"stateful":{"managed":True,"target":"cab"}},
            "stateful_baseline":{"runtime":"a"*64,"schema":"b"*64},
            "stateful_current":{"runtime":"c"*64,"schema":"d"*64},
            "files":self.files,
        }

    def test_restore_keeps_candidate_new_file(self):
        journal = {"candidate":"candidat", "stateful_operation":"effect"}
        with (patch.object(ted_host, "require_matching_versions"),
              patch.object(ted_host, "web_slot", return_value=Path("/fixture/slot")),
              patch.object(ted_host, "read_json", return_value=journal),
              patch.object(ted_host, "atomic_json"),
              patch.object(ted_host, "inspect_deployment"),
              patch.object(ted_host, "deployment_file") as write,
              patch.object(ted_host.ted_web, "restore") as restore,
              patch.object(ted_host.ted_web, "stateful_transition") as transition):
            result = ted_host.restore(self.run, self.record)
            restore.assert_called_once()
            transition.assert_called_once()
            write.assert_not_called()
            self.assertEqual(result["state"], "RESTORED")
            self.assertEqual(result["web_active"], "initial")
            self.assertEqual(result["files"], self.files)

    def test_requires_exact_controller_restoration(self):
        with TemporaryDirectory() as location:
            slot = Path(location)
            revision = ted_host.web_build_revision(self.record)
            operation = ted_host.c.digest({"project":"projet","run":"run","generation":1,
                                           "source":revision,"web":"candidat"})
            journal = {"root":self.record["root"],"baseline":"initial","candidate":"candidat",
                       "source_revision":revision,"stateful_operation":operation,
                       "restore_requested":True,"stateful_restore_issued":True}
            controller = {"operation":operation, "receipt":{"state":"RESTORED",**self.record["stateful_baseline"]}}
            def read(path, default=None):
                return journal if path.name == "intent.json" else controller
            with (patch("cab_platform.core.models.GitDelivery.objects") as deliveries,
                  patch.object(ted_host, "web_slot", return_value=slot),
                  patch.object(ted_host, "read_json", side_effect=read),
                  patch.object(ted_host.ted_web, "trusted"),
                  patch.object(ted_host.ted_web, "revision", return_value="candidat")):
                deliveries.filter.return_value.exists.return_value=False
                self.assertEqual(ted_host.restored_web_preflight(self.run,self.record)[2],operation)
                controller["receipt"]["state"]="PENDING"
                with self.assertRaises(ted_host.c.Refused):
                    ted_host.restored_web_preflight(self.run,self.record)
                controller["receipt"]["state"]="RESTORED"
                controller["receipt"]["schema"]="0"*64
                with self.assertRaises(ted_host.c.Refused):
                    ted_host.restored_web_preflight(self.run,self.record)


if __name__ == "__main__":
    change = PROJECT / "openspec/changes/reopen-restored-ted-web-preflight"
    target = change.name if change.is_dir() else "coding-session-autonomy"
    kind = [] if change.is_dir() else ["--type","spec"]
    subprocess.run(["/home/devops/.local/npm/bin/openspec","validate",target,*kind,"--strict"],
                   cwd=PROJECT,env=dict(os.environ,OPENSPEC_TELEMETRY="0"),check=True)
    unittest.main()
