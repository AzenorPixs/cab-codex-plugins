"""Qualifier le catalogue versionné dans PostgreSQL et les deux navigateurs."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import import_module
from importlib.util import module_from_spec, spec_from_file_location
import json
from mimetypes import guess_type
import os
from pathlib import Path
import py_compile
from queue import Queue
from shutil import copy2, copytree
import subprocess
import sys
from tempfile import TemporaryDirectory, gettempdir
from threading import Thread
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

PROJECT = next(path for path in Path(__file__).resolve().parents
               if (path / "src/cab_platform/project_templates.py").is_file())
FILES = PROJECT / "integrations/templates"
BIN = Path("/usr/lib/postgresql/17/bin")
sys.path[:0] = [str(PROJECT / "src"), "/usr/lib/cab/python-vendor"]

package = PROJECT / "src/cab_platform"
if not os.access(package / "__init__.py", os.R_OK):
    fixture = Path(gettempdir()) / "licences-cab-platform-init.py"
    assert sha256(fixture.read_bytes()).hexdigest() == "a330d6326f6d5b21e3d17f3c69f83497047a5c5abe4bf1b62561d149eee59e1a"
    spec = spec_from_file_location("cab_platform", fixture, submodule_search_locations=[str(package)])
    module = module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)



@contextmanager
def postgres(root):
    data = root / "pg"
    subprocess.run([BIN / "initdb", "-D", data, "-U", "postgres", "-A", "trust",
                    "--no-locale", "-E", "UTF8"], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([BIN / "pg_ctl", "-D", data, "-l", root / "postgres.log", "-w", "start",
                    "-o", f"-h '' -k {root}"], check=True, stdout=subprocess.DEVNULL)
    try:
        yield
    finally:
        subprocess.run([BIN / "pg_ctl", "-D", data, "-m", "fast", "-w", "stop"],
                       check=True, stdout=subprocess.DEVNULL)


def verify_catalogue(root):
    from django.conf import settings
    import django
    settings.configure(
        SECRET_KEY="qualification-locale",
        INSTALLED_APPS=["django.contrib.auth", "django.contrib.contenttypes", "cab_platform.core"],
        DATABASES={"default": {"ENGINE": "django.db.backends.postgresql", "NAME": "postgres",
                               "USER": "postgres", "HOST": str(root)}},
    )
    django.setup()
    from django.db import connection, connections
    from django.db.migrations.loader import MigrationLoader
    from django.db.migrations.state import ProjectState
    from cab_platform.core.models import License
    from cab_platform.license_catalogue import catalogue_rows
    from cab_platform.license_catalogue_metadata import HISTORY, METADATA, SPDX_SNAPSHOTS
    from cab_platform.project_templates import read_license

    def migration(name):
        return import_module("cab_platform.core.migrations." + name).Migration(name, "cab_core")

    upstream_name = "0093_project_default_license"
    upstream_path = PROJECT / "src/cab_platform/core/migrations" / (upstream_name + ".py")
    if not os.access(upstream_path, os.R_OK):
        fixture = Path(gettempdir()) / upstream_path.name
        assert sha256(fixture.read_bytes()).hexdigest() == "4e9d211dbc0d0ca6b1f3376bb6d5956fe3e31e59d56d683de40a0370ac5f2bd1"
        module_name = "cab_platform.core.migrations." + upstream_name
        spec = spec_from_file_location(module_name, fixture)
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        sys.modules[module_name] = module
    graph = MigrationLoader(None)
    assert not graph.detect_conflicts().get("cab_core")
    upstream = ("cab_core", "0093_project_default_license")
    target = ("cab_core", "0093_license_fingerprint_and_year_label")
    assert upstream in graph.graph.forwards_plan(target)
    print("Graphe Django : migrations des licences chaînées.")

    initial = migration("0092_license_catalogue")
    change = migration("0093_license_fingerprint_and_year_label")
    with connection.schema_editor() as editor:
        old_state = initial.apply(ProjectState(), editor)
    old_state.apps.get_model("cab_core", "License").objects.create(name="MIT")
    with connection.schema_editor() as editor:
        change.apply(old_state.clone(), editor)
    assert License.objects.get(pk="MIT").content_sha256 is None

    def fetch(category=None):
        try:
            return catalogue_rows(category)
        finally:
            connections.close_all()

    with patch("cab_platform.license_catalogue.public_template_root", return_value=FILES):
        with ThreadPoolExecutor(2) as pool:
            complete = pool.submit(fetch)
            filtered = pool.submit(fetch, "donnees")
            rows = {row["name"]: row for row in complete.result()}
            assert "ODbL-1.0" in {row["name"] for row in filtered.result()}
    fingerprints = {file.stem: sha256(file.read_bytes()).hexdigest()
                    for file in (FILES / "licences").glob("*.md")}
    assert len(rows) == len(fingerprints) == 776
    assert dict(License.objects.values_list("name", "content_sha256")) == fingerprints
    assert rows["PostgreSQL"]["year"] == 1996
    assert rows["MIT"]["year_label"] == "Années 1980"
    assert rows["Wsuipa"]["year_label"] == "Attestée en 2008"
    assert rows["libpng-1.6.35"]["version"] == "1"
    assert all(row["year"] or row["year_label"] for row in rows.values())
    assert set(HISTORY) == {name for name, metadata in METADATA.items() if None in metadata[1:3]}
    for name, evidence in HISTORY.items():
        assert evidence.get("date_source") or SPDX_SNAPSHOTS[evidence["spdx_snapshot"]]
        assert evidence["licensedb"].endswith(".html")
        lines = (FILES / "licences" / (name + ".md")).read_text().splitlines()
        assert all(str(year) in lines[line - 1] for year, line in evidence.get("markdown_dates", []))
    assert all("content_sha256" not in row for row in rows.values())

    fixture = root / "fixture"
    source = fixture / "licences/MIT.md"
    source.parent.mkdir(parents=True)
    source.write_bytes(b"Licence\r\nA\r\n")
    with patch("cab_platform.license_catalogue.public_template_root", return_value=fixture):
        with patch("cab_platform.project_templates.public_template_root", return_value=fixture):
            assert read_license("MIT") == "Licence\r\nA\r\n"
        assert len(fetch()) == 1
        old_digest = License.objects.get(pk="MIT").content_sha256
        stamp = source.stat()
        source.write_bytes(b"Licence\r\nB\r\n")
        os.utime(source, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        assert source.stat().st_mtime_ns == stamp.st_mtime_ns and source.stat().st_size == stamp.st_size
        assert fetch()[0]["name"] == "MIT"
        new_digest = License.objects.get(pk="MIT").content_sha256
        assert new_digest != old_digest and new_digest == sha256(source.read_bytes()).hexdigest()
        with patch("cab_platform.license_catalogue.METADATA_DIGEST", "correction-de-metadonnees"):
            fetch()
        assert License.objects.get(pk="MIT").content_sha256 == new_digest
    with connection.schema_editor() as editor:
        change.unapply(old_state.clone(), editor)
    assert old_state.apps.get_model("cab_core", "License").objects.count() == 1
    print("PostgreSQL : migration aller-retour, 776 SHA-256, concurrence et détection à taille/date identiques.")
    return rows


BROWSER_SCRIPT = """
(async () => {
  const wait = async (test) => {
    for (let attempt = 0; attempt < 160; attempt++) {
      const match = test();
      if (match) return match;
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    throw Error('Élément absent : ' + test);
  };
  const require = (condition, message) => { if (!condition) throw Error(message); };
  const result = {width: innerWidth};
  try {
    const table = await wait(() => document.querySelector('.template-license-table'));
    const button = table.querySelector('tbody button');
    require(table.querySelectorAll('th').length === 6, 'Colonnes inattendues');
    require(table.querySelector('[data-label="Année"]').textContent === 'Années 1980', 'Origine MIT');
    button.focus();
    button.click();
    const area = await wait(() => document.querySelector('dialog[open] .template-license-text'));
    const dialog = area.closest('dialog');
    const close = dialog.querySelector('.form-actions button');
    result.dialog = Math.round(dialog.getBoundingClientRect().height);
    result.text = Math.round(area.getBoundingClientRect().height);
    require(dialog.getBoundingClientRect().width >= innerWidth - 28, 'Dialogue trop étroit');
    require(result.dialog >= innerHeight - 28, 'Dialogue trop bas');
    require(result.text > 550 && result.text >= result.dialog * 0.8, 'Texte trop bas');
    require(area.scrollHeight > area.clientHeight && area.scrollWidth <= area.clientWidth + 1,
            'Défilement du texte');
    area.focus();
    require(document.activeElement === area, 'Défilement au clavier inaccessible');
    area.scrollTop = area.scrollHeight;
    require(area.scrollTop > 0 && close.getBoundingClientRect().bottom <= innerHeight,
            'Fin du texte ou fermeture inaccessible');
    close.click();
    await wait(() => !document.querySelector('dialog[open]') && document.activeElement === button);
    button.click();
    const again = await wait(() => document.querySelector('dialog[open]'));
    again.dispatchEvent(new Event('cancel', {cancelable: true}));
    await wait(() => !document.querySelector('dialog[open]') && document.activeElement === button);
  } catch (error) {
    result.error = String(error);
  }
  await fetch('/result', {method: 'POST', body: JSON.stringify(result)});
})();
"""


def verify_browser(root, row):
    build = root / "frontend"
    source = PROJECT / "frontend"
    workshop_inputs = Path(gettempdir()) / "licences-web-inputs"
    fingerprints = {
        'package.json':
            'f0c7f8d5459ca04c048bf163f68c60bb597a499559a11b4e7b9950aca28a7ec5',
        'package-lock.json':
            'cd6a57b8cbc14197f2fa2e636548de17220721d7b3c1cf03a48a789e41e060de',
        'src/Administration.tsx':
            '57a047f3cdd948a1d53a99fb06f63e21cf021eb1699cb13b163603d099278953',
        'src/style.css':
            '756e7d6983e499190f78ec85e499b17a518a81567f5e3e33cc89a70fbbe360fe',
    }

    def copy_input(path, destination):
        try:
            return copy2(path, destination)
        except PermissionError:
            name = Path(path).relative_to(source).as_posix()
            if name not in fingerprints:
                raise
            fixture = workshop_inputs / name
            assert sha256(fixture.read_bytes()).hexdigest() == fingerprints[name], name
            return copy2(fixture, destination)

    copytree(source, build, ignore=lambda _path, _files: ["node_modules"],
             copy_function=copy_input)
    dependencies = Path(gettempdir()) / "licences-node-modules"
    if not dependencies.is_dir():
        dependencies = Path("/home/devops/datas/cab/frontend/node_modules")
    assert (dependencies / ".bin/tsc").is_file(), "Dépendances frontend absentes de l’atelier"
    (build / "node_modules").symlink_to(dependencies)
    node = "/home/devops/node/current/bin/node"
    subprocess.run([node, build / "node_modules/.bin/tsc", "--noEmit"], cwd=build, check=True)
    public = root / "web"
    subprocess.run([node, build / "node_modules/vite/bin/vite.js", "build", "--logLevel", "error", "--outDir", public],
                   cwd=build, check=True)
    received = Queue()
    html = (public / "index.html").read_text()
    content = (FILES / "licences/Apache-2.0.md").read_text()

    class TestSite(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def send(self, body, mime):
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            target = urlsplit(self.path)
            path = target.path
            if path == "/harness":
                width = int(parse_qs(target.query)["width"][0])
                assert width in (505, 1188)
                frame = f'<iframe width="{width}" height="900" src="/templates/licenses"></iframe>'
                self.send(frame.encode(), "text/html")
            elif path.startswith("/api/v1/"):
                data = {
                    "/api/v1/health": {"state": "READY", "initialized": True, "version": "4.20.1", "csrf_token": "fixture"},
                    "/api/v1/templates/license-catalogue": {"licenses": [row]},
                    "/api/v1/templates/licenses/MIT": {"content": content},
                }.get(path, {})
                self.send(json.dumps(data).encode(), "application/json")
            elif path.startswith("/assets/") and (asset := public / path.lstrip("/")).is_file():
                self.send(asset.read_bytes(), guess_type(asset)[0] or "application/octet-stream")
            else:
                self.send(html.replace("</body>", f"<script>{BROWSER_SCRIPT}</script></body>").encode(),
                          "text/html; charset=utf-8")

        def do_POST(self):
            payload = self.rfile.read(int(self.headers["Content-Length"]))
            if self.path == "/result":
                received.put(json.loads(payload))
            self.send(b"{}", "application/json")

    with ThreadingHTTPServer(("127.0.0.1", 0), TestSite) as server:
        server_thread = Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        address = f"http://127.0.0.1:{server.server_port}/harness"
        try:
            for browser, flags in (
                ("chromium", ["--headless", "--no-sandbox", "--disable-dev-shm-usage",
                              f"--user-data-dir={root / 'chromium'}"]),
                ("firefox", ["--headless", "--no-remote", "--profile", str(root / "firefox")]),
            ):
                for width in (505, 1188):
                    (root / browser).mkdir(exist_ok=True)
                    with (root / f"{browser}.log").open("w+") as log:
                        with subprocess.Popen([f"/usr/bin/{browser}", *flags, f"{address}?width={width}"],
                                              stdout=log, stderr=log) as process:
                            try:
                                result = received.get(timeout=30)
                                assert result["width"] == width and "error" not in result, result
                                print(browser, result)
                            except Exception:
                                log.seek(0)
                                print(log.read()[-1600:], file=sys.stderr)
                                raise
                            finally:
                                process.terminate()
                                process.wait(timeout=10)
        finally:
            server.shutdown()
            server_thread.join()


if __name__ == "__main__":
    with TemporaryDirectory(prefix="licences-") as directory:
        root = Path(directory)
        for index, file in enumerate([
            Path(__file__),
            PROJECT / "src/cab_platform/license_catalogue.py",
            PROJECT / "src/cab_platform/license_catalogue_metadata.py",
            PROJECT / "src/cab_platform/project_templates.py",
            PROJECT / "src/cab_platform/core/models.py",
            PROJECT / "src/cab_platform/core/migrations/0093_license_fingerprint_and_year_label.py",
        ]):
            py_compile.compile(str(file), cfile=str(root / f"{index}.pyc"), doraise=True)
        with postgres(root):
            rows = verify_catalogue(root)
        verify_browser(root, rows["MIT"])
