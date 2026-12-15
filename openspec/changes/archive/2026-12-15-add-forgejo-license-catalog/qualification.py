"""Recette du catalogue de licences et de sa diffusion dans le portail."""

from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src" / "cab_platform").is_dir())
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

from django.conf import settings
import django

settings.configure(
    SECRET_KEY="qualification-locale",
    INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
    DEFAULT_AUTO_FIELD="django.db.models.BigAutoField",
)
django.setup()

from cab_platform import project_templates, web_views
from cab_platform.core import api

FILES = PROJECT / "integrations" / "templates"
MODELS = ("BUILD.md", "DEVELOPMENT_MAP.md", "PROJECT.md", "README.md", "TECHNICAL.md")
CATALOGUE_SHA256 = "75e21b6be7545cf050cd21e0fc54b63241c63a96959c6c9057aa4daab953b78a"


class LicencesTest(unittest.TestCase):
    def test_import_et_contenu_integral(self):
        names = {path.stem: path.read_text(encoding="utf-8")
                 for path in (FILES / "licences").glob("*.md")}
        self.assertEqual(len(names), 776)
        self.assertEqual(sha256(json.dumps(names, sort_keys=True).encode()).hexdigest(),
                         CATALOGUE_SHA256)
        self.assertIn("WTFPL", names)
        with patch.object(project_templates, "public_template_root", return_value=FILES):
            self.assertEqual(project_templates.license_names(), sorted(names))
            for name, text in names.items():
                self.assertEqual(project_templates.read_license(name), text)
            with self.assertRaises(KeyError):
                project_templates.read_license("../README")

    def test_api_reservee_et_catalogue_actif(self):
        active = project_templates.public_template_root()
        self.assertEqual(len(list((active / "licences").glob("*.md"))), 776)
        for name in MODELS:
            self.assertEqual((active / name).read_bytes(), (FILES / name).read_bytes())
        with patch.object(api, "principal") as authenticate:
            reply = api.project_license_catalogue(None)
            self.assertEqual(len(reply["licenses"]), 776)
            data = api.project_license_document(None, "WTFPL")
            self.assertEqual(data["content"], (FILES / "licences" / "WTFPL.md").read_text())
            self.assertEqual(authenticate.call_count, 2)
        with patch.object(web_views, "WEB", project_templates.WEB_ROOT):
            hidden = web_views.frontend(None, "_cab_template_assets/licences/WTFPL.md")
            self.assertEqual(hidden.status_code, 404)


if __name__ == "__main__":
    unittest.main()
