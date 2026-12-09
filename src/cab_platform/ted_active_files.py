"""Écriture d'un fichier du paquet actif sur empreinte explicitement admise."""

from hashlib import sha256
import os
from pathlib import Path
import stat
import tempfile

from .core import commands as c
from .ted_package import ROOT, validate_path


MAX_BYTES = 2 * 1024 * 1024


def deployed_name(source):
    c.require(isinstance(source, str) and source.startswith('src/cab_platform/')
              and source.endswith('.py'), 'ted-package-active-file-invalid', 400)
    relative = 'python/' + source.removeprefix('src/')
    c.safe_path(ROOT, relative, exists=False)
    return relative


def read(name):
    target = c.safe_path(ROOT, name)
    validate_path(target, trusted=True)
    with os.fdopen(os.open(target, os.O_RDONLY | os.O_NOFOLLOW), 'rb') as stream:
        before = os.fstat(stream.fileno())
        c.require(stat.S_ISREG(before.st_mode) and before.st_uid == 0
                  and before.st_nlink == 1 and not before.st_mode & 0o022,
                  'ted-package-active-file-untrusted')
        raw = stream.read(MAX_BYTES + 1)
        after = os.fstat(stream.fileno())
    c.require(len(raw) <= MAX_BYTES and before.st_ctime_ns == after.st_ctime_ns,
              'ted-package-active-file-changed')
    try:
        text = raw.decode('utf-8')
    except UnicodeError as error:
        raise c.Refused('ted-package-active-text-required') from error
    return {'text': text, 'digest': sha256(raw).hexdigest(),
            'editable': True, 'mode': stat.S_IMODE(before.st_mode)}


def replace(name, expected, content, *, approved):
    c.require(os.geteuid() == 0 and isinstance(content, str),
              'ted-package-active-write-forbidden', 403)
    target = c.safe_path(ROOT, name)
    validate_path(target.parent, trusted=True, directory=True)
    baseline = read(name)
    raw = content.encode('utf-8')
    desired = sha256(raw).hexdigest()
    c.require(desired in approved and len(raw) <= MAX_BYTES,
              'ted-package-active-content-unapproved', 403)
    c.require(baseline['digest'] == expected, 'ted-deployment-drift:' + name)
    if desired == expected:
        return baseline
    try:
        compile(raw, name, 'exec')
    except (SyntaxError, ValueError) as error:
        raise c.Refused('ted-package-active-python-invalid', 400) from error
    fd, temp = tempfile.mkstemp(prefix='.' + target.name + '.ted-', dir=target.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            os.fchmod(stream.fileno(), baseline['mode'])
            stream.flush()
            os.fsync(stream.fileno())
        c.require(read(name)['digest'] == expected, 'ted-deployment-drift:' + name)
        os.replace(temp, target)
        parent = os.open(target.parent, os.O_DIRECTORY)
        try:
            os.fsync(parent)
        finally:
            os.close(parent)
        updated = read(name)
        c.require(updated['digest'] == desired, 'ted-package-active-write-unconfirmed')
        return updated
    finally:
        Path(temp).unlink(missing_ok=True)
