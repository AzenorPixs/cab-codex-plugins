"""Contrôles des documents locaux et du signal de réconciliation."""
from contextlib import contextmanager
import pwd
from pathlib import Path
from types import SimpleNamespace
import os
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import devops_settings
from cab_platform import project_template_sync as sync
from cab_platform import project_template_watch as watch


class LiveProjectTemplatesTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.base / 'workspace'
        self.root.mkdir()
        self.project = SimpleNamespace(pk='workspace', name='Atelier', root=str(self.root),
                                       owner_uid=os.geteuid(), owner_gid=os.getegid(), identifier='lab')
        self.enterContext(patch.object(sync, 'STATE', self.base / 'state'))
        held = self.enterContext(patch.object(sync.GitFileReservation.objects, 'filter'))
        held.return_value.exists.return_value = False

    def test_only_declared_publication_sections_are_rendered(self):
        template = {'content': '# Règles\nVersion : 0.1\n\nIntroduction.\n\n## Python\n\nTexte Python.\n\n'
                              '## JavaScript et TypeScript\n\nTexte TypeScript.\n',
                    'publication_variables': {'python': ['Python', 'Cython'], 'javascript': ['TypeScript']}}
        content = sync.render_coding_rules(template, 'cython, Rust')
        self.assertIn('Texte Python.', content)
        self.assertNotIn('Texte TypeScript.', content)
        self.assertEqual(sync.render_coding_rules(template, ''), '# Règles\nVersion : 0.1\n\nIntroduction.\n')

    def test_starter_creation_and_generic_gitignore_replacement(self):
        self.assertTrue(sync.write_document(self.project, 'DEVELOPMENT_MAP.md', '# Cartographie\n', None))
        self.assertFalse(sync.write_document(self.project, 'DEVELOPMENT_MAP.md', '# Autre\n', None))
        self.assertEqual((self.root / 'DEVELOPMENT_MAP.md').read_text(), '# Cartographie\n')
        ignore = self.root / '.gitignore'
        ignore.write_text('local\n')
        expected = '# Modèle\n\n# Version : 1.2\n'
        self.assertTrue(sync.write_document(self.project, ignore.name, expected, 'local\n', preserve=True))
        backup = next((self.base / 'state').glob('project-template-revisions/*/.gitignore/previous'))
        self.assertEqual(backup.read_text(), 'local\n')
        rows = sync.catalogue_rows(self.project, {'.gitignore': '.gitignore'}, {})
        self.assertEqual(rows['.gitignore']['version'], '1.2')
        self.assertEqual(rows['.gitignore']['sha256'], sync.digest(expected))

    def test_legacy_projects_use_the_owners_primary_group(self):
        self.project.owner_gid = None
        self.assertEqual(sync.devops.project_group_id(self.project), pwd.getpwuid(os.geteuid()).pw_gid)
        self.assertTrue(sync.write_document(self.project, 'README.md', '# Atelier\n', None))

    def test_agent_identity_is_rendered(self):
        source = '# AGENTS.md\n\nProjet : `Template`. Racine : `/tmp/template`.\n'
        rendered = sync.render_agents(source, self.project)
        self.assertIn(f'Projet : `Atelier`. Racine : `{self.root}`.', rendered)

    def test_external_devops_write_is_backed_up_and_regenerated_once(self):
        path = self.root / 'DEVOPS.md'
        external = '# DEVOPS.md\nVersion : 0.8\n\nRévision DIU\n'
        path.write_text(external)
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Modèle\n'
        generic = {'content': base, 'sha256': sync.digest(base)}
        previous = {'cab_sha256': sync.digest('dernière écriture CAB'), 'reference_sha256': generic['sha256']}
        with patch.object(devops_settings, 'project_test_settings', return_value={}), \
                patch.object(sync.devops, 'project_inventory', return_value=base+'Inventaire\n') as inventory:
            tracking = sync.reconcile_devops(self.project, generic, external, previous, False)
            on_disk = path.read_text()
            self.assertIn('Inventaire', on_disk)
            self.assertEqual(tracking['cab_sha256'], sync.digest(on_disk))
            self.assertEqual(tracking['reference_sha256'], generic['sha256'])
            self.assertEqual(sync.reconcile_devops(self.project, generic, on_disk, tracking, False), tracking)
        inventory.assert_called_once()
        backup = next((self.base / 'state').glob('project-template-revisions/*/DEVOPS.md/previous'))
        self.assertEqual(backup.read_text(), external)

    def test_model_change_and_local_inputs_preserve_free_content(self):
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Initial\n'
        old_sha = sync.digest(base)
        initial = sync.devops.project_report_content(None, base, old_sha) + '\nNotes du projet\n'
        (self.root / 'DEVOPS.md').write_text(initial)
        updated = base.replace('Initial', 'Actualisé')
        generic = {'content': updated, 'sha256': sync.digest(updated)}
        with patch.object(devops_settings, 'project_test_settings', return_value={}), \
                patch.object(sync.devops, 'project_inventory', side_effect=[
                    updated+'Première sonde\n', updated+'Nouvelle sonde\n']):
            tracking = sync.reconcile_devops(self.project, generic, initial,
                                            {'cab_sha256': sync.digest(initial), 'reference_sha256': old_sha}, False)
            report = (self.root / 'DEVOPS.md').read_text()
            tracking = sync.reconcile_devops(self.project, generic, report, tracking, True)
        report = (self.root / 'DEVOPS.md').read_text()
        self.assertIn('Notes du projet', report)
        self.assertIn('Nouvelle sonde', report)
        self.assertEqual(tracking['cab_sha256'], sync.digest(report))

    def test_legacy_layout_is_converted_even_when_both_hashes_match(self):
        path = self.root / 'DEVOPS.md'
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Matériels\n\n# Langages\n'
        reference = sync.digest(base)
        legacy = ('# Texte local\n\nConserver mon document.\n\n'
                  + sync.devops.managed_block('inventory', reference, '# Inventaires obsolètes') + '\n')
        path.write_text(legacy)
        previous = {'cab_sha256': sync.digest(legacy), 'reference_sha256': reference}
        generic = {'content': base, 'sha256': reference}
        with patch.object(devops_settings, 'project_test_settings', return_value={}), \
                patch.object(sync.devops, 'project_inventory', return_value=base) as inventory:
            tracking = sync.reconcile_devops(self.project, generic, legacy, previous, False)
            on_disk = path.read_text()
            self.assertIn('# Matériels\n', on_disk)
            self.assertIn('# Notes locales\n\n~~~\n# Texte local', on_disk)
            self.assertNotIn('Inventaires obsolètes', on_disk)
            self.assertEqual(sync.reconcile_devops(self.project, generic, on_disk, tracking, False), tracking)
        inventory.assert_called_once()
        backup = next((self.base / 'state').glob('project-template-revisions/*/DEVOPS.md/previous'))
        self.assertEqual(backup.read_text(), legacy)
        rows = sync.catalogue_rows(self.project, {'devops.md': 'DEVOPS.md'}, tracking)
        self.assertEqual(rows['devops.md']['sha256'], sync.digest(on_disk))
        self.assertEqual(rows['devops.md']['reference_sha256'], reference)

    def test_background_watch_observes_atomic_replacements_and_inputs(self):
        watcher = self.enterContext(_watcher())
        watcher.projects = {'workspace': self.root}
        watcher.names = frozenset({'DEVOPS.md'})
        wd = watcher.lib.inotify_add_watch(watcher.fd, os.fsencode(self.root), watch.WATCH_EVENTS)
        self.assertGreaterEqual(wd, 0)
        watcher.watches[wd] = (self.root, 'workspace', True)
        temporary = self.root / 'editor-temporary'
        temporary.write_text('Écriture externe\n')
        temporary.replace(self.root / 'DEVOPS.md')
        watcher.read_events(1)
        self.assertEqual(watcher.pending, {'workspace': (1.25, False)})
        (self.root / 'pyproject.toml').write_text('[project]\n')
        watcher.read_events(2)
        self.assertEqual(watcher.pending, {'workspace': (2.25, True)})

    def test_all_hashes_are_saved_to_project_before_projection(self):
        project = SimpleNamespace(pk=self.project.pk, template_hashes={}, save=Mock())
        row = {'build.md': {'sha256': 'a' * 64}, 'devops.md': {'sha256': 'b' * 64}}
        ref = {'cab_sha256': 'b' * 64, 'reference_sha256': 'c' * 64}
        with patch.object(sync, 'catalogue_rows', return_value=row), patch.object(sync, 'generic_names'), \
                patch.object(sync.ProjectTemplateProjection.objects, 'get_or_create',
                             return_value=(None, True)) as projection:
            sync.publish_project_catalogue(project, ref)
        self.assertEqual(project.template_hashes, {'files': {key: obj['sha256'] for key, obj in row.items()},
                                                  'devops': ref})
        project.save.assert_called_once_with(update_fields=['template_hashes'])
        projection.assert_called_once_with(project=project, defaults={'data': row})


@contextmanager
def _watcher():
    watcher = watch.Watcher()
    try:
        yield watcher
    finally:
        watcher.close()
