"""Collecteur repris de DIU, modules/projects/template.sh, projects_template_devops_javascript."""

import fnmatch
from functools import lru_cache
import html
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import time

JS_SEARCH_BUDGET = 12.0
MAX_ENTRIES = 10000
MAX_MANIFESTS = 128
MAX_DEPENDENCIES = 1024
JSON_LIMIT = 1024 * 1024
LOCK_LIMIT = 8 * 1024 * 1024
TOTAL_LIMIT = 32 * 1024 * 1024
GROUPS = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
LOCK_NAMES = ("npm-shrinkwrap.json", "package-lock.json", "pnpm-lock.yaml",
              "yarn.lock", "bun.lock", "bun.lockb")
IGNORED = {
    ".git", ".hg", ".svn", ".cache", ".npm", ".pytest_cache", ".mypy_cache",
    ".ruff_cache", ".idea", ".vscode", ".stfolder", ".agents", ".opencode",
    "node_modules", "__pycache__", ".venv", "venv", "env", "logs", "tmp",
    "output", "reports", "dist", "build", "PROMPTS", "openspec", "secrets",
    "credentials", ".generated", ".history", ".output", ".tmp",
}
NAME = re.compile(r"(?:@[A-Za-z0-9._-]+/)?[A-Za-z0-9][A-Za-z0-9._-]{0,213}\Z")
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?(?:\+[A-Za-z0-9.-]+)?\Z")
CONSTRAINT = re.compile(r"[A-Za-z0-9.*+^~<>=| -]{1,200}\Z")
root = Path(sys.argv[1]).resolve()
deadline = time.monotonic() + JS_SEARCH_BUDGET
state = {"entries": 0, "bytes": 0, "dependencies": 0, "limits": set()}
root_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)


class InventoryError(Exception):
    pass


def time_check():
    if time.monotonic() >= deadline:
        state["limits"].add("délai de collecte dépassé")
        raise InventoryError("délai de collecte dépassé")


def safe_path(path):
    return len(str(path)) <= 4096 and not any(ord(c) < 32 or ord(c) == 127 for c in str(path))


def markdown(value):
    value = html.escape("".join(c if ord(c) >= 32 and ord(c) != 127 else "?"
                              for c in str(value)), quote=False)
    for character in ("\\", "*", "_", "[", "]", chr(96), "#", "|"):
        value = value.replace(character, "\\" + character)
    return value


def valid_name(value):
    return (type(value) is str and len(value) <= 214 and NAME.fullmatch(value)
            and all(part not in (".", "..") for part in value.split("/")))


def directory_fd(relative):
    if not safe_path(relative):
        raise InventoryError("chemin non restituable")
    current = os.dup(root_fd)
    try:
        for part in relative.parts:
            if part in ("", "."):
                continue
            if part == "..":
                raise InventoryError("chemin hors périmètre")
            following = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                dir_fd=current)
            os.close(current)
            current = following
        return current
    except (OSError, InventoryError):
        os.close(current)
        raise


def file_status(relative):
    try:
        parent = directory_fd(relative.parent)
        try:
            return os.stat(relative.name, dir_fd=parent, follow_symlinks=False)
        finally:
            os.close(parent)
    except FileNotFoundError:
        return None
    except OSError:
        raise InventoryError("chemin inaccessible ou symbolique") from None


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("clés JSON dupliquées")
        result[key] = value
    return result


def read_json(relative, limit):
    time_check()
    descriptor = None
    parent = None
    try:
        parent = directory_fd(relative.parent)
        descriptor = os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                             dir_fd=parent)
        observed = os.fstat(descriptor)
        if not stat.S_ISREG(observed.st_mode):
            raise InventoryError("fichier non ordinaire")
        if observed.st_size > limit:
            state["limits"].add("limite de taille JSON atteinte")
            raise InventoryError("fichier JSON trop volumineux")
        if state["bytes"] + observed.st_size > TOTAL_LIMIT:
            state["limits"].add("budget de lectures JSON atteint")
            raise InventoryError("budget de lectures JSON atteint")
        with os.fdopen(descriptor, "rb") as handle:
            descriptor = None
            raw = handle.read(limit + 1)
        state["bytes"] += len(raw)
        if len(raw) > limit or state["bytes"] > TOTAL_LIMIT:
            state["limits"].add("budget de lectures JSON atteint")
            raise InventoryError("budget de lectures JSON atteint")
        time_check()
        result = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
        if type(result) is not dict:
            raise InventoryError("objet JSON attendu")
        return result
    except (OSError, UnicodeError, ValueError, RecursionError):
        raise InventoryError("JSON invalide, illisible ou symbolique") from None
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if parent is not None:
            os.close(parent)


def discover():
    found = set()
    diagnostics = set()
    pending = [Path(".")]
    try:
        while pending:
            time_check()
            relative = pending.pop()
            if not safe_path(relative):
                diagnostics.add("chemin de découverte non restituable")
                continue
            descriptor = None
            try:
                descriptor = directory_fd(relative)
                if relative != Path("."):
                    try:
                        marker = os.stat("pyvenv.cfg", dir_fd=descriptor, follow_symlinks=False)
                    except FileNotFoundError:
                        marker = None
                    if marker is not None:
                        continue
                children = []
                with os.scandir(descriptor) as entries:
                    for entry in entries:
                        time_check()
                        state["entries"] += 1
                        if state["entries"] > MAX_ENTRIES:
                            state["limits"].add("limite d'entrées de découverte atteinte")
                            raise InventoryError("limite d'entrées de découverte atteinte")
                        child = relative / entry.name
                        if entry.name == "package.json":
                            found.add(child)
                            if len(found) > MAX_MANIFESTS:
                                state["limits"].add("limite de manifestes atteinte")
                                raise InventoryError("limite de manifestes atteinte")
                        elif entry.name not in IGNORED and entry.is_dir(follow_symlinks=False):
                            children.append(child)
                pending.extend(sorted(children, key=lambda p: p.as_posix(), reverse=True))
            except OSError:
                diagnostics.add("sous-dossier inaccessible ou modifié pendant la découverte")
            finally:
                if descriptor is not None:
                    os.close(descriptor)
    except InventoryError as error:
        diagnostics.add(str(error))
        # Un sous-ensemble dépendant de readdir ne doit pas devenir un inventaire stable.
        found.clear()
    for explicit in (Path("package.json"), Path(".opencode/package.json")):
        try:
            if file_status(explicit) is not None:
                found.add(explicit)
        except InventoryError:
            found.add(explicit)
    if len(found) > MAX_MANIFESTS:
        state["limits"].add("limite de manifestes atteinte")
        found.intersection_update((Path("package.json"), Path(".opencode/package.json")))
    return sorted(found, key=lambda p: p.as_posix()), diagnostics


def workspace_patterns(data, errors):
    value = data.get("workspaces", [])
    if type(value) is dict:
        value = value.get("packages")
    if type(value) is not list or len(value) > 128:
        errors.append("workspaces non vérifiables")
        return []
    patterns = []
    for pattern in value:
        if (type(pattern) is not str or not pattern or len(pattern) > 200
                or not safe_path(pattern) or pattern.startswith(("/", "!"))
                or ".." in PurePosixPath(pattern).parts):
            errors.append("motif de workspace non vérifiable")
            continue
        parts = tuple(p for p in pattern.split("/") if p not in ("", "."))
        if len(parts) > 32:
            errors.append("motif de workspace non vérifiable")
        elif parts:
            patterns.append(parts)
    return patterns


@lru_cache(maxsize=4096)
def glob_match(parts, pattern):
    time_check()
    if not pattern:
        return not parts
    if pattern[0] == "**":
        return glob_match(parts, pattern[1:]) or bool(parts and glob_match(parts[1:], pattern))
    return bool(parts and fnmatch.fnmatchcase(parts[0], pattern[0])
                and glob_match(parts[1:], pattern[1:]))


def declared(value):
    if type(value) is not str:
        return "non vérifiable (contrainte invalide)", None, False
    if CONSTRAINT.fullmatch(value):
        return value, None, True
    if value.startswith("workspace:") and CONSTRAINT.fullmatch(value[10:]):
        return value, None, True
    if value.startswith("npm:"):
        alias = value[4:]
        separator = alias.rfind("@")
        target, constraint = (alias[:separator], alias[separator + 1:]) if separator > 0 else (alias, "*")
        if valid_name(target) and CONSTRAINT.fullmatch(constraint):
            return "alias npm " + target + " " + constraint, target, True
    return "référence externe ou locale masquée", None, False


def source_manifest(relative):
    item = {"path": relative, "data": {}, "groups": {}, "errors": [], "patterns": []}
    try:
        if not safe_path(relative):
            raise InventoryError("chemin de manifeste non restituable")
        item["data"] = read_json(relative, JSON_LIMIT)
        for group in GROUPS:
            value = item["data"].get(group, {})
            if type(value) is not dict:
                item["errors"].append(group + " non vérifiables")
                value = {}
            item["groups"][group] = value
        item["patterns"] = workspace_patterns(item["data"], item["errors"])
    except InventoryError as error:
        item["errors"].append("manifeste non vérifiable : " + str(error))
    return item


lock_cache = {}


def local_lock(folder):
    if folder in lock_cache:
        return lock_cache[folder]
    result = {"folder": folder, "sources": [], "data": None, "error": "", "chosen": None,
              "inaccessible": False}
    for name in LOCK_NAMES:
        relative = folder / name
        try:
            present = file_status(relative) is not None
        except InventoryError:
            result["inaccessible"] = True
            present = False
        if present:
            result["sources"].append(relative)
    npm_sources = [p for p in result["sources"] if p.name in LOCK_NAMES[:2]]
    if npm_sources:
        result["chosen"] = npm_sources[0]
        try:
            data = read_json(result["chosen"], LOCK_LIMIT)
            if type(data.get("lockfileVersion")) is not int or data["lockfileVersion"] not in (2, 3):
                result["error"] = "format npm non analysé (formats 2 et 3 seulement)"
            elif type(data.get("packages")) is not dict:
                result["error"] = "verrou npm invalide"
            else:
                result["data"] = data
        except InventoryError as error:
            result["error"] = "verrou non vérifiable : " + str(error)
    elif result["sources"]:
        result["error"] = "format de verrou non analysé"
    elif result["inaccessible"]:
        result["error"] = "emplacement du verrou non vérifiable"
    else:
        result["error"] = "verrou absent"
    lock_cache[folder] = result
    return result


def choose_lock(item, owners):
    result = local_lock(item["path"].parent)
    if not result["sources"] and not result["inaccessible"]:
        for owner in owners:
            inherited = local_lock(owner["path"].parent)
            if inherited["sources"] or inherited["inaccessible"]:
                return inherited
    return result


def lock_version(lock, item, name):
    if lock["data"] is None:
        return "non vérifiable (" + lock["error"] + ")", None
    packages = lock["data"]["packages"]
    folder = item["path"].parent
    while True:
        relative = folder.relative_to(lock["folder"])
        key = (relative / "node_modules" / name).as_posix()
        entry = packages.get(key)
        if entry is not None:
            seen = set()
            for _ in range(8):
                if type(entry) is not dict:
                    break
                if entry.get("link") is not True:
                    value = entry.get("version")
                    if type(value) is str and len(value) <= 200 and VERSION.fullmatch(value):
                        return value, value
                    break
                target = entry.get("resolved")
                if (type(target) is not str or not safe_path(target)
                        or target.startswith("/") or ".." in PurePosixPath(target).parts
                        or target in seen):
                    break
                seen.add(target)
                entry = packages.get(PurePosixPath(target).as_posix())
            return "non vérifiable (entrée de verrou invalide)", None
        if folder == lock["folder"]:
            break
        folder = folder.parent
    return "non renseignée dans le verrou", None


def allowed_installation(path):
    try:
        relative = path.relative_to(root)
    except ValueError:
        return False
    if not safe_path(relative):
        return False
    denied = IGNORED - {"node_modules", ".opencode"}
    if any(part in denied for part in relative.parts):
        return False
    if ".opencode" in relative.parts:
        index = relative.parts.index(".opencode")
        if relative.parts[index + 1:index + 2] != ("node_modules",):
            return False
    return True


def installed(item, name, expected):
    folder = item["path"].parent
    while True:
        time_check()
        candidate = root / folder / "node_modules" / name
        try:
            resolved = candidate.resolve()
            if not allowed_installation(resolved):
                return "non vérifiable (cible hors périmètre)", None, None
            try:
                observed = candidate.lstat()
            except FileNotFoundError:
                observed = None
            if observed is not None:
                if not resolved.is_dir():
                    return "non vérifiable (installation incomplète)", None, None
                metadata = read_json(resolved.relative_to(root) / "package.json", JSON_LIMIT)
                actual_name = metadata.get("name")
                version = metadata.get("version")
                if (not valid_name(actual_name) or (expected and actual_name != expected)
                        or type(version) is not str or len(version) > 200
                        or not VERSION.fullmatch(version)):
                    return "non vérifiable (métadonnées incohérentes)", None, None
                return version, str(resolved), version
        except (OSError, RuntimeError, InventoryError):
            return "non vérifiable (métadonnées inaccessibles)", None, None
        if folder == Path("."):
            return "non observée localement", None, None
        folder = folder.parent


def render_manifest(item, owners):
    relative = item["path"]
    if not safe_path(relative) or not safe_path(root):
        return "### Manifeste au chemin non restituable\n\n  * Manifeste non vérifiable\n"
    lines = ["### " + markdown(relative.as_posix()), "",
             "  * Manifeste : " + markdown(root / relative)]
    data = item["data"]
    errors = list(item["errors"])
    manager = data.get("packageManager")
    if manager is not None:
        if (type(manager) is str and re.fullmatch(r"(?:npm|pnpm|yarn|bun)@[A-Za-z0-9.+_-]{1,200}", manager)):
            lines.append("  * Gestionnaire déclaré : " + markdown(manager))
        else:
            errors.append("packageManager non vérifiable")
    engines = data.get("engines", {})
    if type(engines) is not dict:
        errors.append("engines non vérifiables")
    else:
        for name in sorted(engines):
            if valid_name(name):
                value, _target, valid = declared(engines[name])
                lines.append("  * engines." + markdown(name) + " : "
                             + markdown(value if valid else "non vérifiable"))
            else:
                errors.append("nom engines non vérifiable")
    lock = choose_lock(item, owners)
    if lock["sources"]:
        lines.append("  * Verrous présents : " + ", ".join(markdown(root / p) for p in lock["sources"]))
    if lock["chosen"]:
        lines.append("  * Verrou npm retenu : " + markdown(root / lock["chosen"]))
    unsupported = [p for p in lock["sources"] if p.name not in LOCK_NAMES[:2]]
    if unsupported:
        lines.append("  * Autres verrous non analysés : " + ", ".join(markdown(root / p) for p in unsupported))
    if lock["error"]:
        lines.append("  * " + markdown(lock["error"]))
    if lock["data"] is not None:
        key = relative.parent.relative_to(lock["folder"]).as_posix()
        key = "" if key == "." else key
        entry = lock["data"]["packages"].get(key)
        if type(entry) is not dict or any(
                entry.get(group, {}) != values for group, values in item["groups"].items()):
            errors.append("déclarations différentes ou absentes dans le verrou")
    for error in sorted(set(errors)):
        lines.append("  * " + markdown(error))
    any_dependency = False
    for group in GROUPS:
        dependencies = item["groups"].get(group, {})
        if not dependencies:
            continue
        any_dependency = True
        lines.extend(["", "#### " + group, ""])
        for name in sorted(dependencies):
            time_check()
            if state["dependencies"] >= MAX_DEPENDENCIES:
                state["limits"].add("limite de dépendances restituées atteinte")
                return "\n".join(lines) + "\n"
            state["dependencies"] += 1
            if not valid_name(name):
                lines.append("  * Dépendance non vérifiable : nom invalide")
                continue
            value, target, _regular = declared(dependencies[name])
            locked, locked_version = lock_version(lock, item, name)
            observation, location, observed_version = installed(item, name, target or name)
            lines.append("  * " + markdown(name) + " : déclarée " + markdown(value)
                         + " ; verrouillée (npm) " + markdown(locked)
                         + " ; observée " + markdown(observation))
            lines.append("    * Installation : " + (markdown(location) if location else "non observée"))
            if locked_version and observed_version and locked_version != observed_version:
                lines.append("    * Écart entre version verrouillée et version observée")
    if not any_dependency and not errors:
        lines.append("  * Aucune dépendance directement déclarée")
    return "\n".join(lines) + "\n"


def collect():
    paths, diagnostics = discover()
    manifests = []
    for path in paths:
        time_check()
        manifests.append(source_manifest(path))
    owner_map = {}
    for item in manifests:
        owners = []
        for possible in manifests:
            if possible is item or not possible["patterns"]:
                continue
            try:
                relative = item["path"].parent.relative_to(possible["path"].parent)
            except ValueError:
                continue
            if relative != Path(".") and any(glob_match(relative.parts, p) for p in possible["patterns"]):
                owners.append(possible)
        owner_map[item["path"]] = sorted(owners, key=lambda x: len(x["path"].parts), reverse=True)
    general = []
    opencode = []
    skipped = 0
    for item in manifests:
        owners = owner_map[item["path"]]
        if (item["path"] not in (Path("package.json"), Path(".opencode/package.json"))
                and not item["errors"] and not item["patterns"] and not owners
                and not any(item["groups"].values())):
            skipped += 1
            continue
        try:
            target = opencode if item["path"] == Path(".opencode/package.json") else general
            target.append(render_manifest(item, owners))
        except InventoryError:
            diagnostics.add("collecte interrompue avant restitution complète")
            break
    diagnostics.update(state["limits"])
    if skipped:
        general.insert(0, "  * Manifestes sans dépendance non retenus : " + str(skipped) + "\n")
    if diagnostics:
        general.insert(0, "\n".join("  * Inventaire incomplet : " + markdown(d) for d in sorted(diagnostics)) + "\n")
    first = "## Dépendances JavaScript du projet\n\n" + "\n".join(general) + "\n" if general else ""
    second = "## Dépendances OpenCode du projet\n\n" + "\n".join(opencode) + "\n" if opencode else ""
    return first, second


try:
    try:
        general, opencode = collect()
    except InventoryError:
        general = "## Dépendances JavaScript du projet\n\n  * Inventaire incomplet : délai ou limite de collecte\n\n"
        opencode = ""
    sys.stdout.write(general + chr(28) + opencode)
finally:
    os.close(root_fd)
