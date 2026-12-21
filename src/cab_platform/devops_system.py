"""Collecte locale périodique des paquets système."""

import logging
from pathlib import Path
import re
import subprocess

from django.db import DatabaseError, close_old_connections, transaction
from django.utils import timezone

from .core.models import DevOpsInventory

log = logging.getLogger(__name__)

SOURCES = {
    'apt': 'dpkg',
    'github': 'DIU',
    'flatpak': 'Flatpak système',
}
# Installations système gérées par le catalogue GitHub de DIU.
DIU_GITHUB = (
    ('codex-cli', 'codex'),
    ('opencode', 'opencode'),
)


def inventory_command(*argv):
    return subprocess.run(
        argv, check=True, capture_output=True, encoding='utf-8', timeout=10,
        env={'LANG': 'C.UTF-8', 'PATH': '/usr/bin:/bin'},
    ).stdout


def installed_apt():
    result = inventory_command(
        '/usr/bin/dpkg-query', '-W',
        '-f=${db:Status-Status}\t${Package}:${Architecture}\t${Version}\n',
    )
    items = []
    for line in result.splitlines():
        status, name, version = line.split('\t')
        if status == 'installed':
            items.append({'name': name, 'version': version})
    return items


def installed_github():
    items = []
    for name, binary in DIU_GITHUB:
        link = Path('/usr/local/bin') / binary
        root = Path('/usr/local/lib') / binary / 'packages'
        try:
            target = link.resolve(strict=True)
        except FileNotFoundError:
            if link.is_symlink():
                raise
            continue
        if not target.is_relative_to(root) or not target.is_file():
            continue
        output = inventory_command(str(link), '--version').strip()
        match = re.fullmatch(r'(?:codex-cli )?v?(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.+-]+)?)', output)
        if not match:
            raise ValueError('diu-version-unavailable')
        items.append({'name': name, 'version': match[1]})
    return items


def installed_flatpak():
    result = inventory_command(
        '/usr/bin/flatpak', 'list', '--system', '--app',
        '--columns=application,arch,branch,version',
    )
    items = []
    for line in result.splitlines():
        application, arch, branch, version = line.split('\t')
        items.append({'name': f'{application}/{arch}/{branch}', 'version': version or None})
    return items


@transaction.atomic
def record_attempt(category, attempted_at, items):
    row, _ = DevOpsInventory.objects.select_for_update().get_or_create(category=category)
    if row.attempted_at and attempted_at < row.attempted_at:
        return
    row.attempted_at = attempted_at
    row.unavailable = items is None
    if items is not None:
        row.source = SOURCES[category]
        row.inventory = sorted(items, key=lambda item: item['name'])
        row.collected_at = attempted_at
    row.save(update_fields=['attempted_at', 'unavailable', 'source', 'inventory', 'collected_at'])


def refresh():
    close_old_connections()
    try:
        for category, collect in (
            ('apt', installed_apt), ('github', installed_github), ('flatpak', installed_flatpak),
        ):
            attempted_at = timezone.now()
            try:
                items = collect()
            except (OSError, ValueError, subprocess.SubprocessError) as error:
                log.info('Source de paquets indisponible', extra={
                    'category': category, 'code': type(error).__name__,
                })
                items = None
            try:
                record_attempt(category, attempted_at, items)
            except DatabaseError as error:
                log.warning('Inventaire des paquets indisponible', extra={
                    'category': category, 'code': type(error).__name__,
                })
    finally:
        close_old_connections()
