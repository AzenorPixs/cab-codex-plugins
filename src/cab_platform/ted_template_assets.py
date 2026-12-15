"""Charge utile des modèles publics pour la bascule Web TED."""

import os
import re
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

SOURCE = "integrations/templates"
PRIVATE_WEB = "_cab_template_assets"
MAX_MODELS = 2048
MODEL = re.compile(r"(?:licences/)?[A-Za-z0-9][A-Za-z0-9_.+-]*[.]md")


def asset_paths(paths):
    from .ted_web import WebDeploymentError

    prefix = SOURCE + "/"
    if (not isinstance(paths, list) or not 1 <= len(paths) <= MAX_MODELS
            or any(not isinstance(path, str) or not path.startswith(prefix)
                   or not MODEL.fullmatch(path.removeprefix(prefix)) for path in paths)
            or len(paths) != len(set(paths))):
        raise WebDeploymentError("ted-template-assets-invalid")
    return sorted(paths)


@contextmanager
def snapshot(run, source, paths, parent):
    from .execution import prepare_active_web
    from .ted_web import WebDeploymentError, inventory

    paths = asset_paths(paths)
    with TemporaryDirectory(prefix="ted-modeles-", dir=parent) as location:
        directory = Path(location)
        if os.geteuid() != run.actor.uid:
            os.chown(directory, run.actor.uid, -1)
        candidate = directory / "snapshot"
        prepare_active_web(run, Path(source), candidate, paths, {})
        root = candidate / SOURCE
        manifest = {SOURCE + "/" + key: digest
                    for key, digest in inventory(root, owner=run.actor.uid).items()}
        if set(manifest) != set(paths):
            raise WebDeploymentError("ted-template-assets-divergent")
        yield root, manifest


def copy_snapshot(root, destination, manifest, owner):
    from .ted_web import WebDeploymentError, inventory

    destination.mkdir(mode=0o755)
    destination.chmod(0o755)
    copied = inventory(root, owner=owner, output=destination)
    if {SOURCE + "/" + name: digest for name, digest in copied.items()} != manifest:
        raise WebDeploymentError("ted-template-assets-divergent")
    return {PRIVATE_WEB + "/" + name: digest for name, digest in copied.items()}
