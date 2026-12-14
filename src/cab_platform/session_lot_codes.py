"""Lecture des lots attestés d’OpenSpec et projection par RUN."""

from hashlib import sha256
import os
from pathlib import Path
import re
import stat

from django.db import transaction
from django.utils import timezone

from .core.models import CodingSession, SessionProjection


MAX_PROPOSAL = 1024 * 1024
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
HEADING = re.compile(r'^ {0,3}#[ \t]+(.+)$')
LOT = re.compile(r'([A-Z]{1,10}[0-9]{2,4}|L[12])(?:\s+[—–:-]\s+.+)?')


def parse_lot(raw):
    fence = None
    for line in raw.decode('utf-8').splitlines():
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        heading = HEADING.match(line)
        if heading:
            title = re.sub(r'\s+#+\s*$', '', heading[1]).strip()
            code = LOT.fullmatch(title)
            return code[1] if code else None
    return None


def proposal_lot(path: Path):
    try:
        if path.resolve(strict=True) != path:
            return {}
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_size > MAX_PROPOSAL:
                return {}
            raw = stream.read(MAX_PROPOSAL + 1)
            if len(raw) != before.st_size or os.fstat(stream.fileno()).st_ctime_ns != before.st_ctime_ns:
                return {}
        return {'lot_code': parse_lot(raw)}
    except (OSError, ValueError):
        return {}


def published_lot(project, item):
    from .git_commit_remove import context, run as git

    proof = item['manifest'].get('proposal.md')
    if not proof:
        return {}
    options, env = context(project)
    reference = item['commit'] + ':' + item['path'] + '/proposal.md'
    result = git(project, options, env, 'cat-file', 'blob', reference)
    data = result.stdout
    if result.returncode or len(data) > MAX_PROPOSAL or sha256(data).hexdigest() != proof['sha256']:
        return {}
    try:
        return {'lot_code': parse_lot(data)}
    except ValueError:
        return {}


def store_projection_lot(row, code):
    session_id = row.binding.coding_session_id
    if session_id is None or row.lot_code == code:
        return
    with transaction.atomic():
        session = CodingSession.objects.select_for_update().only('lot_codes').get(pk=session_id)
        current = SessionProjection.objects.select_for_update(of=('self',)).filter(
            pk=row.pk, generation=row.generation, binding__coding_session_id=session_id,
        ).first()
        if current is None or current.lot_code == code:
            return
        stored = dict(session.lot_codes or {})
        if code is None:
            stored.pop(current.run_id, None)
        else:
            stored[current.run_id] = code
        if stored != (session.lot_codes or {}):
            session.lot_codes = stored or None
            session.save(update_fields=['lot_codes'])
        current.lot_code = code
        current.updated = timezone.now()
        current.save(update_fields=['lot_code', 'updated'])


def store_shared_lot(change, code):
    from .git_workspaces import KEY

    rows = (SessionProjection.objects.filter(binding__change_record=change)
            .exclude(binding__configuration__has_key=KEY)
            .exclude(binding__state='CANCELLED_BEFORE_START')
            .exclude(lot_code=code).select_related('binding'))
    for row in rows.iterator():
        store_projection_lot(row, code)
