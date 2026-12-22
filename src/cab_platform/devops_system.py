"""Identité de l’hôte et collecte locale des paquets système."""

import logging
import platform
import subprocess

from django.db import DatabaseError, close_old_connections, transaction
from django.utils import timezone

from .core.models import DevOpsInventory

log = logging.getLogger(__name__)

SOURCES = {
    'apt': 'dpkg',
    'flatpak': 'Flatpak système',
}


def host_identity():
    try:
        release = platform.freedesktop_os_release()
    except OSError:
        release = {}
    kernel = platform.uname()
    kernel_name = ' '.join(filter(None, (kernel.system, kernel.release)))
    return {
        'id': release.get('ID') or None,
        'name': release.get('NAME') or kernel.system or None,
        'version': release.get('VERSION_ID') or release.get('VERSION') or None,
        'codename': release.get('VERSION_CODENAME') or None,
        'kernel': kernel_name or None,
        'architecture': kernel.machine or None,
    }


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
            ('apt', installed_apt), ('flatpak', installed_flatpak),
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
