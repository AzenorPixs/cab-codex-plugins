"""Recette des prévols TED isolés, avec le lecteur et le build du candidat."""

import json
import os
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch


CANDIDATE = Path(os.environ.get("CAB_TEST_DEPLOYMENT", Path.cwd()))
WORKSHOP = Path.cwd()
sys.path[:0] = [str(CANDIDATE / "src"), "/usr/lib/cab/python-vendor"]
os.environ["PYTHONPATH"] = os.pathsep.join(sys.path[:2])

import django
from django.conf import settings

settings.configure(INSTALLED_APPS=["cab_platform.core"], SECRET_KEY="recette-isolee")
django.setup()

from cab_platform import __version__, ted_host, ted_package
from cab_platform.core.models import Lease
from cab_platform.reservation_file_view import FileRefused, edit_file


def run_for(identifier, root, paths):
    actor = SimpleNamespace(uid=os.geteuid())
    project = SimpleNamespace(identifier=identifier, root=str(root), owner_uid=actor.uid)
    return SimpleNamespace(project=project, actor=actor, mandate={"paths": paths})


def build(frontend, destination):
    subprocess.run(
        [
            "/usr/bin/node", str(frontend / "node_modules/vite/bin/vite.js"),
            "build", str(frontend), "--outDir", str(destination),
            "--emptyOutDir", "--logLevel", "error",
        ],
        check=True,
    )


def build_candidate(_run, target, build_id):
    directory = Path(target)
    build(directory / "frontend", directory.parent / (".ted-build-" + build_id))


class PrevolTed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.geteuid() == 0:
            raise RuntimeError("La recette exige un utilisateur sans privilège root.")
        if not WORKSHOP.is_relative_to("/tmp/cab"):
            raise RuntimeError("La recette doit s’exécuter dans l’atelier TED.")
        scratch = tempfile.TemporaryDirectory(prefix="recette-prevol-", dir=WORKSHOP)
        cls.addClassCleanup(scratch.cleanup)
        cls.root = Path(scratch.name)
        py_compile.compile(
            str(CANDIDATE / "src/cab_platform/reservation_file_view.py"),
            cfile=str(cls.root / "reservation_file_view.pyc"), doraise=True,
        )
        py_compile.compile(__file__, cfile=str(cls.root / "recette.pyc"), doraise=True)

        cls.front_source = cls.root / "cab-sources"
        frontend = cls.front_source / "frontend"
        shutil.copytree(CANDIDATE / "frontend", frontend, ignore=shutil.ignore_patterns("node_modules"))
        shutil.copytree("/cab-tmp/node_modules", frontend / "node_modules", symlinks=True)

        cls.package = cls.root / "paquet"
        runtime = cls.package / "python/cab_platform"
        runtime.mkdir(parents=True)
        cls.module = "src/cab_platform/reservation_file_view.py"
        source_module = cls.front_source / cls.module
        source_module.parent.mkdir(parents=True)
        shutil.copyfile(CANDIDATE / cls.module, source_module)
        shutil.copyfile(source_module, runtime / source_module.name)
        build(frontend, cls.package / "web")
        manifest = {
            "version": __version__,
            "payload_sha256": {
                "python": ted_package.payload_digest(ted_package.python_files(cls.package, trusted=False)),
                "web": ted_package.web_digest(cls.package / "web"),
            },
        }
        (cls.package / ted_package.MARKER).write_text(json.dumps(manifest), encoding="utf-8")

    def traversal(self, name):
        parent = self.root / name
        parent.mkdir()
        target = parent / "atelier"
        target.mkdir()
        parent.chmod(0o111)
        self.addCleanup(parent.chmod, 0o700)
        with self.assertRaises(PermissionError):
            os.open(parent, os.O_RDONLY | os.O_DIRECTORY)
        return target

    def qualify(self, run, deployment, workshop):
        with (
            patch.object(Lease.objects, "filter") as leases,
            patch("cab_platform.stage_reservations.deployment_conflict", return_value=False),
            patch.object(ted_host, "source_version", return_value=__version__),
            patch("cab_platform.version_skill.rule", return_value={"mode": "preserve"}),
            patch.object(ted_host, "backup_path", side_effect=lambda _run, name: workshop / (Path(name).name + ".json")),
            patch("cab_platform.workshops.workshop", return_value=workshop),
            patch("cab_platform.execution.build_ted_web", side_effect=build_candidate),
            patch.object(ted_package, "ROOT", self.package),
            patch.object(ted_package, "OWNER_UID", os.geteuid()),
            patch.object(ted_host, "package_worker", side_effect=lambda _run, operation, **args:
                  ted_package.worker({"operation": operation, **args})),
        ):
            leases.return_value.exclude.return_value.values_list.return_value = ()
            return ted_host.qualify(run, deployment)

    def test_frontend_cab_seul_et_mixte(self):
        front = "frontend/src/ProjectForges.tsx"
        cases = {
            "frontend-seul": {front: front},
            "frontend-et-python": {
                front: front,
                self.module: "python/cab_platform/reservation_file_view.py",
            },
        }
        for label, files in cases.items():
            with self.subTest(profil=label):
                workshop = self.traversal(label)
                run = run_for("cab", self.front_source, list(files))
                record = self.qualify(run, {
                    "root": str(self.package), "version_file": ted_package.MARKER, "files": files,
                }, workshop)
                self.assertEqual(record["state"], "ACTIVE")
                self.assertEqual(record["profile"], ted_package.PROFILE)
                self.assertEqual(set(record["files"]), files.keys())
                self.assertEqual(record["installed_web_digest"], record["build_digest"])
                print("Prévol CAB", label, "ACTIVE, empreinte Web concordante", flush=True)

    def test_projet_independant(self):
        source = self.root / "sources-independantes"
        source.mkdir()
        (source / "affichage.html").write_text("<p>Projet indépendant</p>", encoding="utf-8")
        workshop = self.traversal("projet-independant")
        deployment = workshop / "deploiement"
        deployment.mkdir()
        (deployment / "VERSION").write_text(__version__ + "\n", encoding="utf-8")
        shutil.copyfile(source / "affichage.html", deployment / "page.html")
        run = run_for("projet-independant", source, ["affichage.html"])
        record = self.qualify(run, {
            "root": str(deployment), "version_file": "VERSION",
            "files": {"affichage.html": "page.html"},
        }, workshop)
        self.assertEqual(record["state"], "ACTIVE")
        self.assertEqual(record["files"]["affichage.html"]["deployed"], "page.html")
        print("Prévol projet indépendant ACTIVE", flush=True)

    def test_controles_de_traversee_et_ecriture(self):
        folder = self.traversal("lecteur-commun")
        file = folder / "public.txt"
        file.write_text("avant", encoding="utf-8")
        request = {"directory": str(folder), "path": file.name}
        before = edit_file(request)
        self.assertTrue(before["editable"])
        edit_file({**request, "digest": before["digest"], "content": "après", "deadline": time.time() + 5})
        self.assertEqual(file.read_text(encoding="utf-8"), "après")
        file.chmod(0o444)
        self.assertFalse(edit_file(request)["editable"])
        with self.assertRaisesRegex(FileRefused, "reservation-file-write-forbidden"):
            edit_file({**request, "digest": before["digest"], "content": "refus", "deadline": time.time() + 5})
        (folder / "alias.txt").symlink_to(file)
        with self.assertRaises(OSError):
            edit_file({**request, "path": "alias.txt"})
        (folder / "repertoire-lie").symlink_to(folder, target_is_directory=True)
        with self.assertRaises(OSError):
            edit_file({**request, "path": "repertoire-lie/public.txt"})
        os.link(file, folder / "lien-physique.txt")
        with self.assertRaisesRegex(FileRefused, "reservation-file-unavailable"):
            edit_file(request)
        folder.parent.chmod(0)
        with self.assertRaises(PermissionError):
            edit_file(request)


if __name__ == "__main__":
    unittest.main(verbosity=2)
