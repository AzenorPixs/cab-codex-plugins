"""Projection PostgreSQL du catalogue des licences embarquées."""

from hashlib import sha256
import json

from django.db import connection, transaction

from .action_catalog import WORD
from .core.models import License
from .license_catalogue_metadata import HISTORY, METADATA
from .project_templates import license_names, public_template_root, read_license_bytes

CATEGORIES = frozenset({
    'conditions', 'contenus', 'copyleft', 'domaine-public',
    'donnees', 'materiel', 'permissives', 'polices',
})
COLUMNS = ('name', 'version', 'year', 'year_label', 'word_count', 'token_count',
           'site_url', 'site_kind')
METADATA_DIGEST = sha256(json.dumps([METADATA, HISTORY], sort_keys=True).encode()).hexdigest()


def catalogue_snapshot():
    root = public_template_root()
    files = []
    fingerprints = []
    for name in license_names(root):
        raw = read_license_bytes(name, root)
        digest = sha256(raw).hexdigest()
        files.append((name, raw, digest))
        fingerprints.append((name, digest))
    revision = sha256(json.dumps([str(root), METADATA_DIGEST, fingerprints]).encode()).hexdigest()
    return files, revision


def catalogue_entry(name, raw, digest, revision):
    content = raw.decode('utf-8')
    category, version, year, site, kind = METADATA.get(name, (None,) * 5)
    evidence = HISTORY.get(name, {})
    year = year or evidence.get('year')
    return License(name=name, category=category, version=version or evidence.get('version'),
                   year=year, year_label=None if year else evidence.get('year_label'),
                   content_sha256=digest, word_count=sum(1 for _ in WORD.finditer(content)),
                   token_count=(len(raw) + 3) // 4, site_url=site, site_kind=kind,
                   source_revision=revision)


@transaction.atomic
def catalogue_rows(category=None):
    if category is not None and category not in CATEGORIES:
        raise KeyError(category)
    # Sérialise le remplacement de ce catalogue public et reconstruisible.
    with connection.cursor() as cursor:
        cursor.execute('SELECT pg_advisory_xact_lock(%s, %s)', [7348601, 1])
    try:
        files, revision = catalogue_snapshot()
        matches = License.objects.filter(source_revision=revision, content_sha256__isnull=False)
        if matches.count() != len(files) or License.objects.exclude(source_revision=revision).exists():
            rows = [catalogue_entry(name, raw, digest, revision) for name, raw, digest in files]
            if catalogue_snapshot()[1] != revision:
                raise OSError('licence-catalogue-source-changed')
            License.objects.bulk_create(
                rows, update_conflicts=True, unique_fields=['name'],
                update_fields=[*COLUMNS[1:], 'category', 'content_sha256', 'source_revision'],
            )
            License.objects.exclude(name__in=[row.name for row in rows]).delete()
    except KeyError as error:
        raise OSError('licence-catalogue-source-changed') from error

    selected = License.objects.filter(category=category) if category else License.objects.all()
    return list(selected.order_by('name').values(*COLUMNS))
