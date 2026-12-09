"""Installation hors réseau des runtimes publics vérifiés embarqués."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tarfile
import tempfile

def install(root=Path('/usr/lib/cab')):
    manifest=json.loads((root/'runtime-manifest.json').read_text())
    for name in ['python-vendor','electric']:
        item=manifest['archives'][name];source=root/item['file']
        if source.is_symlink() or hashlib.sha256(source.read_bytes()).hexdigest()!=item['sha256']:raise RuntimeError('runtime-archive-integrity-invalid')
        staging=root/('.'+name+'-install')
        if staging.exists():shutil.rmtree(staging)
        staging.mkdir(mode=0o755)
        with tarfile.open(source,'r:xz') as archive:
            # Le filtre data de Python refuse traversées, périphériques et liens
            # sortants ; l’archive est le runtime public identifié dans le SBOM.
            archive.extractall(staging,filter='data')
        # Ces archives ne contiennent que des runtimes publics. Les modes de
        # l'atelier de build et l'umask du service ne doivent pas les privatiser.
        for path in staging.rglob('*'):
            info=path.lstat()
            if stat.S_ISLNK(info.st_mode):continue
            if stat.S_ISDIR(info.st_mode):path.chmod(0o755)
            elif stat.S_ISREG(info.st_mode):path.chmod(0o755 if info.st_mode&0o111 else 0o644)
        staging.chmod(0o755)
        destination=root/name
        if destination.exists():shutil.rmtree(destination)
        os.replace(staging,destination)
    return {'installed':True,'manifest_version':manifest['version']}

def web_files(root, paths):
    """Sélectionne les fichiers Web du paquet sur la liste locale de dpkg."""
    web = root / 'web'
    if web.resolve() != web or not stat.S_ISDIR(web.lstat().st_mode):
        raise RuntimeError('package-web-directory-invalid')
    files = []
    for raw in paths:
        path = Path(raw)
        if path == web or not path.is_relative_to(web):
            continue
        if path.resolve() != path:
            raise RuntimeError('package-web-entry-unsafe')
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_uid != os.geteuid():
            raise RuntimeError('package-web-entry-unsafe')
        files.append(path)
    if web / 'index.html' not in files or len(files) != len(set(files)):
        raise RuntimeError('package-web-inventory-invalid')
    return files


def swap_web(staged, live):
    """Échange deux répertoires sur le même système de fichiers."""
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename.restype = ctypes.c_int
    if rename(-100, os.fsencode(staged), -100, os.fsencode(live), 2) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error))


def reconcile_web_payload(root=Path('/usr/lib/cab'), *, package_paths=None):
    """Vérifie le Web du paquet et le remplace par sa seule génération déclarée."""
    if root.resolve() != root or root.stat().st_uid != os.geteuid():
        raise RuntimeError('package-web-root-unsafe')
    if package_paths is None:
        package_paths = subprocess.check_output(['/usr/bin/dpkg-query', '-L', 'cab'], text=True).splitlines()
    paths = web_files(root, package_paths)
    web = root / 'web'
    manifest = json.loads((root / 'runtime-manifest.json').read_text(encoding='utf-8'))
    expected = manifest['payload_sha256']['web']
    before = web.lstat()
    with tempfile.TemporaryDirectory(prefix='.cab-web-install-', dir=root) as scratch:
        staged = Path(scratch) / 'web'
        staged.mkdir(mode=0o755)
        checksums = {}
        for path in sorted(paths):
            relative = path.relative_to(web)
            target = staged / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), 'rb') as source, target.open('xb') as destination:
                source_info = os.fstat(source.fileno())
                if (not stat.S_ISREG(source_info.st_mode) or source_info.st_nlink != 1
                        or source_info.st_uid != os.geteuid()):
                    raise RuntimeError('package-web-entry-unsafe')
                shutil.copyfileobj(source, destination)
            with target.open('rb') as stream:
                checksums[relative.as_posix()] = hashlib.file_digest(stream, 'sha256').hexdigest()
            target.chmod(0o644)
        for directory in [staged, *staged.rglob('*')]:
            if directory.is_dir():
                directory.chmod(0o755)
        actual = hashlib.sha256(json.dumps(checksums, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        if actual != expected:
            raise RuntimeError('package-web-integrity-invalid')
        current = web.lstat()
        if (current.st_dev, current.st_ino) != (before.st_dev, before.st_ino):
            raise RuntimeError('package-web-directory-changed')
        swap_web(staged, web)
    return {'web_files': len(checksums), 'web_sha256': actual}


if __name__ == '__main__':
    installed = install()
    installed.update(reconcile_web_payload())
    print(json.dumps(installed))

