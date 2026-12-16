"""Projection PostgreSQL du catalogue des licences embarquées."""

from hashlib import sha256
import json

from django.db import connection, transaction

from .action_catalog import WORD
from .core.models import License
from .license_catalogue_metadata import METADATA
from .project_templates import license_names, public_template_root, read_license

CATEGORIES = frozenset({
    'conditions', 'contenus', 'copyleft', 'domaine-public',
    'donnees', 'materiel', 'permissives', 'polices',
})
COLUMNS = ('name', 'version', 'year', 'word_count', 'token_count', 'site_url', 'site_kind')
METADATA_DIGEST = sha256(json.dumps(METADATA, sort_keys=True).encode()).hexdigest()


def catalogue_snapshot():
    root = public_template_root() / 'licences'
    stamps = []
    for name in license_names():
        info = (root / (name + '.md')).stat()
        stamps.append((name, info.st_size, info.st_mtime_ns, info.st_ino))
    revision = sha256(json.dumps([str(root), METADATA_DIGEST, stamps]).encode()).hexdigest()
    return [stamp[0] for stamp in stamps], revision


def catalogue_entry(name, revision):
    content = read_license(name)
    category, version, year, site, kind = METADATA.get(name, (None,) * 5)
    return License(name=name, category=category, version=version, year=year,
                   word_count=sum(1 for _ in WORD.finditer(content)),
                   token_count=(len(content.encode('utf-8')) + 3) // 4,
                   site_url=site, site_kind=kind, source_revision=revision)


@transaction.atomic
def catalogue_rows(category=None):
    if category is not None and category not in CATEGORIES:
        raise KeyError(category)
    # Sérialise le remplacement de ce catalogue public et reconstruisible.
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(%s, %s)', [7348601, 1])
    try:
        names, revision = catalogue_snapshot()
        matches = License.objects.filter(source_revision=revision)
        if matches.count() != len(names) or License.objects.exclude(source_revision=revision).exists():
            rows = [catalogue_entry(name, revision) for name in names]
            if catalogue_snapshot() != (names, revision):
                raise OSError('licence-catalogue-source-changed')
            License.objects.bulk_create(
                rows, update_conflicts=True, unique_fields=['name'],
                update_fields=[*COLUMNS[1:], 'category', 'source_revision'],
            )
            License.objects.exclude(name__in=names).delete()
    except KeyError as error:
        raise OSError('licence-catalogue-source-changed') from error

    selected = License.objects.filter(category=category) if category else License.objects.all()
    return list(selected.order_by('name').values(*COLUMNS))
