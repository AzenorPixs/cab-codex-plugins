"""Recette ciblée du renouvellement TED et du lot de modèles."""

from hashlib import sha256
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django

settings.configure(
    SECRET_KEY="qualification-locale",
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
    DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
)
django.setup()

from cab_platform import ted_host, ted_template_assets, ted_web


class TemplatesTest(unittest.TestCase):
    def test_prepare_switch_and_restore_781_models(self):
        with TemporaryDirectory(dir=os.environ.get("CAB_TEST_WORKSHOP")) as directory:
            base = Path(directory)
            host, built, assets, slot = (base / name for name in ("web", "built", "assets", "slot"))
            for path in (host, built, assets):
                path.mkdir()
            (host / "index.html").write_text("ancienne version")
            (built / "index.html").write_text("nouvelle version")
            names = [f"licences/Licence-{number}.md" for number in range(776)]
            names += [f"{name}.md" for name in ("BUILD", "DEVELOPMENT_MAP", "PROJECT", "README", "TECHNICAL")]
            manifest = {}
            for name in names:
                file = assets / name
                file.parent.mkdir(exist_ok=True)
                payload = (name + "\n") * 300
                file.write_text(payload, encoding="utf-8")
                manifest[ted_template_assets.SOURCE + "/" + name] = sha256(payload.encode()).hexdigest()
            self.assertGreater(sum(item.stat().st_size for item in assets.rglob("*.md")), 1 << 20)
            baseline = ted_web.revision(host)
            definition = {"routes": {"/": "index.html"}}
            record = ted_web.prepare(
                host, built, slot, owner=os.geteuid(), expected=baseline,
                definition=definition, source_revision="revision", template_assets=(assets, manifest),
            )
            self.assertEqual(ted_web.revision(host), baseline)
            ted_web.activate(host, slot, record)
            self.assertEqual(ted_web.revision(host), record["candidate"])
            self.assertEqual(len(list((host / ted_template_assets.PRIVATE_WEB).rglob("*.md"))), 781)
            ted_web.restore(host, slot, record)
            self.assertEqual(ted_web.revision(host), baseline)
            self.assertFalse((host / ted_template_assets.PRIVATE_WEB).exists())

    def test_manifest_rejects_path_escape_and_bytes_changed(self):
        with self.assertRaises(ted_web.WebDeploymentError):
            ted_template_assets.asset_paths(["integrations/templates/licences/../README.md"])
        with TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "source"
            root.mkdir()
            (root / "README.md").write_text("modifié")
            with self.assertRaises(ted_web.WebDeploymentError):
                ted_template_assets.copy_snapshot(
                    root, base / "destination",
                    {"integrations/templates/README.md": sha256(b"initial").hexdigest()}, os.geteuid(),
                )

    def test_refresh_preserves_edits_only_on_same_preimage(self):
        frontend = "frontend/src/Templates.tsx"
        backend = "src/cab_platform/project_templates.py"
        run = SimpleNamespace(project_id="projet")
        adapter = {"root": "/var/lib/exemple/web"}
        record = {
            "profile": "active-web", "root": adapter["root"], "version": "4.19.0",
            "marker_digest": "ancien", "web_active": "web", "web_baseline": "web",
            "state": "ACTIVE", "files": {
                frontend: {"deployed": frontend, "baseline": "original", "current": "edition"},
            },
            "web_adapter": adapter, "stateful_baseline": {"schema": "stable"},
            "stateful_current": {"schema": "stable"},
        }
        def candidate(given, deployment, **kwargs):
            self.assertIs(given, run)
            self.assertEqual(set(deployment["files"]), {frontend, backend})
            self.assertTrue(deployment["stateful"])
            return {**record, "version": "4.19.1", "marker_digest": "nouveau",
                    "files": {
                        frontend: {"deployed": frontend, "baseline": "original", "current": "original"},
                        backend: {"deployed": backend, "baseline": "API", "current": "API"},
                    }}

        with (
            TemporaryDirectory() as scratch,
            patch.object(ted_host, "live_contract", return_value=True),
            patch.object(ted_host, "work_started", return_value=False),
            patch.object(ted_host, "web_slot", return_value=Path(scratch) / "inexistant"),
            patch.object(ted_host, "resolve_web_adapter", return_value=adapter),
            patch.object(ted_host, "source_version", return_value="4.19.1"),
            patch.object(ted_web, "version", return_value=("4.19.1", "nouveau")),
            patch.object(ted_host, "qualify_web", side_effect=candidate),
            patch.object(ted_host, "deployment_file", side_effect=[
                {"digest": "edition", "text": "contenu"}, {"digest": "edition"},
            ]) as write,
            patch.object(ted_host.c, "event"),
            patch("cab_platform.version_skill.publication_only", return_value=True),
            patch("cab_platform.workshops.workshop", return_value=Path(scratch)),
        ):
            updated = ted_host.refresh_web_preflight(
                run, record, {"digest": ted_host.deployment_digest(record), "files": [backend]},
            )
            self.assertEqual(updated["files"][frontend]["current"], "edition")
            self.assertEqual(write.call_args.kwargs, {"expected": "original", "content": "contenu"})
            self.assertEqual(record["version"], "4.19.0")
            with self.assertRaises(ted_host.c.Refused):
                ted_host.refresh_web_preflight(run, record, {"digest": "hors révision"})

    def test_extracts_only_the_declared_source_files(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            models = root / ted_template_assets.SOURCE
            models.mkdir(parents=True)
            (models / "README.md").write_text("à inclure")
            (models / "PROJECT.md").write_text("hors lot")
            run = SimpleNamespace(actor=SimpleNamespace(uid=os.geteuid()),
                                  project=SimpleNamespace(owner_uid=os.geteuid()))
            selected = ted_template_assets.SOURCE + "/README.md"
            with ted_template_assets.snapshot(run, root, [selected], root) as (source, manifest):
                self.assertEqual(list(source.iterdir()), [source / "README.md"])
                self.assertEqual(manifest, {selected: sha256("à inclure".encode()).hexdigest()})
            (models / "LIEN.md").symlink_to(models / "README.md")
            with self.assertRaises(ted_host.c.Refused):
                with ted_template_assets.snapshot(run, root, [ted_template_assets.SOURCE + "/LIEN.md"], root):
                    self.fail("un lien symbolique a été accepté")



if __name__ == "__main__":
    unittest.main()
