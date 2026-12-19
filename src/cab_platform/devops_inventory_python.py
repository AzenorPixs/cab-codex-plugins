"""Collecteur repris de DIU, modules/projects/template.sh, projects_template_devops_dependencies."""

from importlib import metadata
from pathlib import Path
import json
import os
import re
import signal
import subprocess
import sys
import time

SEARCH_BUDGET = 12.0
PROBE_TIMEOUT = 3.0
IGNORED_DIRECTORIES = {
    ".git", ".hg", ".svn", ".cache", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", ".npm", ".idea", ".vscode", ".stfolder", "node_modules",
    "__pycache__", "logs", "tmp", "output", "reports", "dist", "build",
    "PROMPTS", ".opencode", ".agents", "openspec", ".generated", ".history",
    ".output", ".tmp", "secrets", "credentials",
}
PROBE_PROGRAM = r'''
from importlib import metadata
from pathlib import Path
import json
import re
import site
import sys

root = Path(sys.argv[1]).resolve()
wanted = set(json.loads(sys.argv[2]))
python_dir = f"python{sys.version_info.major}.{sys.version_info.minor}"
candidates = [Path(p) for p in site.getsitepackages([str(root)])]
candidates.extend(root / lib / python_dir / "site-packages" for lib in ("lib", "lib64"))
observed_paths = {path.resolve() for path in candidates if path.is_dir()}
paths = sorted(str(path) for path in observed_paths if path.is_relative_to(root))
if not paths:
    sys.exit(3)
found = {}
try:
    for distribution in metadata.distributions(path=paths):
        name = re.sub(r"[-_.]+", "-", distribution.metadata.get("Name", "")).lower()
        if name in wanted:
            if name in found:
                found[name] = None
            else:
                found[name] = {
                    "version": distribution.version,
                    "location": str(Path(distribution.locate_file("")).resolve()),
                }
except (OSError, UnicodeError, ValueError):
    sys.exit(3)
print(json.dumps(found, sort_keys=True))
'''


def safe_text(value):
    return (isinstance(value, str) and 0 < len(value) <= 4096
            and not any(ord(char) < 32 or ord(char) == 127 for char in value))


def valid_observation(value):
    return (isinstance(value, dict) and set(value) == {"version", "location"}
            and isinstance(value["version"], str)
            and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.!+_-]{0,199}", value["version"]) is not None
            and safe_text(value["location"]) and Path(value["location"]).is_absolute())


def discover_environments(project_root, deadline):
    environments = []
    incomplete = False

    def on_error(_error):
        nonlocal incomplete
        incomplete = True

    for directory, directories, files in os.walk(project_root, followlinks=False, onerror=on_error):
        if time.monotonic() >= deadline:
            incomplete = True
            break
        path = Path(directory)
        if any(not safe_text(name) for name in directories):
            incomplete = True
        directories[:] = sorted(name for name in directories
                                if name not in IGNORED_DIRECTORIES
                                and safe_text(name) and not (path / name).is_symlink())
        if "pyvenv.cfg" in files:
            directories[:] = []
            marker = path / "pyvenv.cfg"
            if marker.is_file() and not marker.is_symlink():
                if safe_text(str(path)):
                    environments.append(path)
                else:
                    incomplete = True
            else:
                incomplete = True

    priority = {".venv": 0, "venv": 1, "env": 2}
    environments.sort(key=lambda p: (priority.get(str(p.relative_to(project_root)), 3),
                                     str(p.relative_to(project_root))))
    return environments, incomplete


def probe_environment(environment, names, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        return None
    interpreter = next((environment / "bin" / name for name in ("python3", "python")
                        if (environment / "bin" / name).is_file()
                        and os.access(environment / "bin" / name, os.X_OK)), None)
    if interpreter is None:
        return None
    try:
        with subprocess.Popen(
                [str(interpreter), "-I", "-B", "-S", "-", str(environment), json.dumps(sorted(names))],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, start_new_session=True) as process:
            try:
                output, _errors = process.communicate(PROBE_PROGRAM, timeout=min(PROBE_TIMEOUT, remaining))
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.communicate()
                return None
        if process.returncode != 0 or len(output) > 65536:
            return None
        result = json.loads(output)
        if not isinstance(result, dict) or not set(result).issubset(names):
            return None
        if any(value is not None and not valid_observation(value) for value in result.values()):
            return None
    except (OSError, UnicodeError, ValueError, subprocess.TimeoutExpired):
        return None
    return interpreter, result


def emit(label, version, interpreter, environment, location):
    print(f"  * {label} : {version} --> {interpreter}")
    print(f"    * Environnement : {environment}")
    print(f"    * Installation : {location}")


def main():
    compilation = sys.argv[4] == "compilation"
    compilers = {"cython": "Cython", "nuitka": "Nuitka"}
    try:
        import tomllib
    except ImportError:
        if compilation:
            print("  * Outils de compilation Python : déclaration non vérifiable (module tomllib absent)")
        else:
            print("  * Lecture non disponible : module tomllib absent du Python d'analyse")
        return
    try:
        manifest = Path(sys.argv[1])
        project_root = manifest.parent.resolve()
        document = tomllib.loads(manifest.read_text(encoding="utf-8"))
        if compilation:
            build_system = document.get("build-system", {})
            if not isinstance(build_system, dict):
                raise ValueError("construction invalide")
            dependencies = build_system.get("requires", [])
            dynamic = []
        else:
            project = document.get("project", {})
            if not isinstance(project, dict):
                raise ValueError("projet invalide")
            dependencies = project.get("dependencies", [])
            dynamic = project.get("dynamic", [])
        if (not isinstance(dependencies, list) or not all(isinstance(item, str) for item in dependencies)
                or not isinstance(dynamic, list) or not all(isinstance(item, str) for item in dynamic)):
            raise ValueError("dependances invalides")
        declarations = []
        for dependency in dependencies:
            match = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)", dependency)
            if not match or not safe_text(dependency):
                raise ValueError("dependance invalide")
            constraint = dependency[match.end():].strip()
            if "@" in constraint:
                constraint = "(référence directe déclarée dans pyproject.toml)"
            name = match[1]
            normalized = re.sub(r"[-_.]+", "-", name).lower()
            if not compilation or normalized in compilers:
                declarations.append((normalized, (name + " " + constraint).strip()))
    except (OSError, ValueError, UnicodeError):
        if compilation:
            print("  * Outils de compilation Python : déclaration non vérifiable (pyproject.toml illisible ou invalide)")
        else:
            print("  * pyproject.toml illisible ou invalide : dépendances non vérifiables")
        return

    if compilation and not declarations:
        return
    if "dependencies" in dynamic:
        print("  * Dépendances dynamiques : versions non vérifiables depuis pyproject.toml")
    elif not declarations:
        print("  * Aucune dépendance déclarée dans [project].dependencies")
    if not declarations:
        return

    wanted = {name for name, _label in declarations}
    selected = {}
    uncertain = set()
    verified_environments = []
    deadline = time.monotonic() + SEARCH_BUDGET
    environments, incomplete = discover_environments(project_root, deadline)
    for environment in environments:
        missing = wanted - selected.keys()
        if not missing:
            break
        if time.monotonic() >= deadline:
            incomplete = True
            break
        observation = probe_environment(environment, missing, deadline)
        if observation is None:
            uncertain.update(missing)
            continue
        interpreter, values = observation
        verified_environments.append(environment)
        for name, value in values.items():
            if value is None:
                uncertain.add(name)
            else:
                selected[name] = (str(interpreter), str(environment), value)

    if compilation:
        print("# Python - Outils de compilation\n")
        for name, title in compilers.items():
            if name not in wanted:
                continue
            if name in selected:
                interpreter, environment, value = selected[name]
                print(f"  * {title} : {value['version']}")
                print(f"    * Interpréteur : {interpreter}")
                print(f"    * Environnement : {environment}")
                print(f"    * Installation : {value['location']}")
            else:
                unknown = incomplete or name in uncertain or not environments
                status = "installation non vérifiable" if unknown else "non installé"
                print(f"  * {title} : {status}")
                for environment in verified_environments:
                    print(f"    * Environnement vérifié : {environment}")
                if not environments:
                    print("    * Diagnostic : aucun venv du projet détecté")
            for declared_name, label in declarations:
                if declared_name == name:
                    print(f"    * Déclaration : {label}")
            print("    * Source : pyproject.toml — [build-system].requires")
        if incomplete or uncertain:
            print("    * Diagnostic : recherche ou sonde des venv non vérifiable, inventaire partiel")
        return

    if incomplete or uncertain:
        print("  * Recherche ou sonde des venv du projet non vérifiable : inventaire partiel.")
    global_binary = sys.argv[2]
    global_available = sys.argv[3] == "1"
    for name, label in declarations:
        if name in selected:
            interpreter, environment, value = selected[name]
            emit(label, value["version"], interpreter, environment, value["location"])
            continue
        if not global_available:
            emit(label, "non vérifiable dans les venv du projet", "indisponible",
                 "venv du projet uniquement", "non observée")
            continue
        try:
            distribution = metadata.distribution(name)
            value = {"version": distribution.version,
                     "location": str(Path(distribution.locate_file("")).resolve())}
            if not valid_observation(value):
                raise ValueError("metadonnee invalide")
        except metadata.PackageNotFoundError:
            version = "non vérifiable" if incomplete or name in uncertain else "non installé"
            emit(label, version, global_binary, "Python DevOps (repli)", "non observée")
        except (OSError, UnicodeError, ValueError):
            emit(label, "non vérifiable", global_binary, "Python DevOps (repli)", "non observée")
        else:
            emit(label, value["version"], global_binary, "Python DevOps (repli)", value["location"])


if __name__ == "__main__":
    main()
