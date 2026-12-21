"""Contrôles des documents locaux et du signal de réconciliation."""
from contextlib import contextmanager, nullcontext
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
                                       owner_uid=os.geteuid(), owner_gid=os.getegid(), identifier='lab',
                                       template_hashes={}, save=Mock())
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

    def test_external_devops_write_is_regenerated_once_without_backup(self):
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
        self.assertNotIn('Révision DIU', on_disk)
        self.assertFalse(any((self.base / 'state').glob('project-template-revisions/*/DEVOPS.md')))

    def test_model_change_and_local_inputs_rebuild_the_report(self):
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Initial\n'
        old_sha = sync.digest(base)
        initial = sync.devops.project_report_content(base, old_sha) + '\nNotes du projet\n'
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
        self.assertNotIn('Notes du projet', report)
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
            self.assertNotIn('Notes locales', on_disk)
            self.assertNotIn('Texte local', on_disk)
            self.assertNotIn('Inventaires obsolètes', on_disk)
            self.assertEqual(sync.reconcile_devops(self.project, generic, on_disk, tracking, False), tracking)
        inventory.assert_called_once()
        self.assertFalse(any((self.base / 'state').glob('project-template-revisions/*/DEVOPS.md')))
        rows = sync.catalogue_rows(self.project, {'devops.md': 'DEVOPS.md'}, tracking)
        self.assertEqual(rows['devops.md']['sha256'], sync.digest(on_disk))
        self.assertEqual(rows['devops.md']['reference_sha256'], reference)

    def test_large_project_documents_use_the_same_limit_in_catalogue_and_reader(self):
        content = 'é' * (sync.devops.project_document_limit('TECHNICAL.md') // 2)
        names = {name.casefold(): name for name in ('DEVELOPMENT_MAP.md', 'TECHNICAL.md', 'README.md')}
        for filename in names.values():
            (self.root / filename).write_text(content, encoding='utf-8')
        rows = sync.catalogue_rows(self.project, names, {})
        self.assertEqual(set(rows), {'development_map.md', 'technical.md'})
        for filename in ('DEVELOPMENT_MAP.md', 'TECHNICAL.md'):
            self.assertEqual(sync.read_document(self.project, filename)[0], content)
            self.assertEqual(rows[filename.casefold()]['sha256'], sync.digest(content))
        (self.root / 'TECHNICAL.md').write_text(content + 'x', encoding='utf-8')
        with self.assertRaises(ValueError):
            sync.read_document(self.project, 'TECHNICAL.md')
        self.assertNotIn('technical.md', sync.catalogue_rows(self.project, names, {}))
        (self.root / 'TECHNICAL.md').unlink()
        (self.root / 'TECHNICAL.md').symlink_to(self.root / 'DEVELOPMENT_MAP.md')
        with self.assertRaises(OSError):
            sync.read_document(self.project, 'TECHNICAL.md')
        self.assertNotIn('technical.md', sync.catalogue_rows(self.project, names, {}))

    def test_compilation_title_and_notes_are_replaced_without_backup(self):
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Langages\n\n## Python\n\n### Outils de compilation\n'
        legacy = base + '\n# Python - Outils de compilation\n\n  * Cython\n'
        updated = base + '\n  * Cython\n'
        reference = sync.digest(base)
        notes = '\n\n# Notes locales\n\n~~~\n# Python - Outils de compilation\nNote conservée.\n~~~\n'
        initial = sync.devops.project_report_content(legacy, reference).rstrip('\n') + notes
        (self.root / 'DEVOPS.md').write_text(initial, encoding='utf-8')
        generic = {'content': base, 'sha256': reference}
        tracking = {'cab_sha256': sync.digest(initial), 'reference_sha256': reference}
        with patch.object(devops_settings, 'project_test_settings', return_value={}), \
                patch.object(sync.devops, 'project_inventory', return_value=updated) as inventory:
            tracking = sync.reconcile_devops(self.project, generic, initial, tracking, False)
            on_disk = (self.root / 'DEVOPS.md').read_text(encoding='utf-8')
            self.assertFalse(sync.devops.has_legacy_compilation_title(sync.devops.project_report_marker(on_disk)))
            self.assertNotIn('Notes locales', on_disk)
            self.assertNotIn('Note conservée', on_disk)
            self.assertEqual(tracking['cab_sha256'], sync.digest(on_disk))
            self.assertEqual(sync.reconcile_devops(self.project, generic, on_disk, tracking, False), tracking)
        inventory.assert_called_once()
        self.assertFalse(any((self.base / 'state').glob('project-template-revisions/*/DEVOPS.md')))

    def test_tracked_full_report_with_notes_is_replaced_even_when_hashes_match(self):
        path = self.root / 'DEVOPS.md'
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Langages\n'
        reference = sync.digest(base)
        initial = sync.devops.project_report_content(base, reference) + '\n# Notes locales\nAnciens détails.\n'
        path.write_text(initial)
        tracking = {'cab_sha256': sync.digest(initial), 'reference_sha256': reference}
        with patch.object(devops_settings, 'project_test_settings', return_value={}), \
                patch.object(sync.devops, 'project_inventory', return_value=base) as inventory:
            tracking = sync.reconcile_devops(self.project, {'content': base, 'sha256': reference},
                                            initial, tracking, False)
            current = path.read_text()
            self.assertEqual(current, sync.devops.project_report_content(base, reference))
            self.assertEqual(tracking['cab_sha256'], sync.digest(current))
            self.assertEqual(sync.reconcile_devops(self.project, {'content': base, 'sha256': reference},
                                                  current, tracking, False), tracking)
        inventory.assert_called_once()
        self.assertFalse(any((self.base / 'state').glob('project-template-revisions/*/DEVOPS.md')))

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

    def test_project_local_templates_are_independent_and_bookkeeping_preserves_mode(self):
        ignore = self.root / '.gitignore'
        agents = self.root / 'AGENTS.md'
        ignore.write_text('local\n')
        agents.write_text('# Old AGENTS\n')
        self.assertTrue(sync.synchronization_enabled(self.project, ignore.name))
        self.project.template_hashes['synchronization'] = {ignore.name: False}
        revision = {'content': '# AGENTS\nProjet : ' + '`' + 'Template' + chr(96)
                    + '. Racine : ' + '`' + '/tmp/template' + '`' + '.\n'}
        documents = {'agents.md': revision, '.gitignore': {'content': 'new generic\n'}}
        with patch.object(sync.Project.objects, 'select_for_update') as manager, \
                patch.object(sync, 'read_metadata', return_value={'state': 'missing', 'values': {}}), \
                patch.object(sync, 'generic_names', return_value={'.gitignore': ignore.name}), \
                patch.object(sync.ProjectTemplateProjection.objects, 'get_or_create',
                             return_value=(None, True)) as projection:
            manager.return_value.filter.return_value.first.return_value = self.project
            sync.reconcile_project.__wrapped__(self.project.pk, documents)
            ignore.unlink()
            rows = sync.reconcile_project.__wrapped__(self.project.pk, documents)
        self.assertFalse(ignore.exists())
        self.assertEqual(agents.read_text(), sync.render_agents(revision['content'], self.project))
        self.assertEqual(self.project.template_hashes['synchronization'], {ignore.name: False})
        self.assertEqual(rows[ignore.name], {'label': ignore.name, 'synchronization': False})
        self.assertEqual(projection.call_args.kwargs['defaults']['data'], rows)

    def test_local_edit_and_return_to_general_model_require_current_revisions(self):
        change_mode = sync.set_project_template_sync.__wrapped__
        save_local = sync.save_project_template.__wrapped__
        for filename, model in (
            ('.gitignore', 'generic\n'),
            ('AGENTS.md', '# AGENTS\nProjet : ' + '`' + 'Template' + chr(96)
             + '. Racine : ' + '`' + '/tmp/template' + '`' + '.\n'),
        ):
            with self.subTest(filename=filename), \
                    patch.object(sync.Project.objects, 'select_for_update') as manager, \
                    patch.object(sync.generic, 'template_revision', return_value={'content': model}), \
                    patch.object(sync.generic, 'catalogue_lock', return_value=nullcontext()), \
                    patch.object(sync, 'publish_project_catalogue'):
                manager.return_value.get.return_value = self.project
                path = self.root / filename
                effective = sync.effective_model(self.project, filename, model)
                original = sync.digest(effective)
                path.write_text(effective)
                with self.assertRaisesRegex(sync.Refused, 'template-synchronization-enabled'):
                    save_local(self.project.pk, filename, original, 'local\n')
                change_mode(self.project.pk, filename, original, False, None, False)
                result = save_local(self.project.pk, filename, original, 'local\r\n')
                current = result['sha256']
                self.assertEqual(path.read_text(), 'local\n')
                with self.assertRaisesRegex(sync.Refused, 'template-conflict'):
                    save_local(self.project.pk, filename, original, 'stale\n')
                with self.assertRaisesRegex(sync.Refused, 'template-synchronization-confirmation-required'):
                    change_mode(self.project.pk, filename, current, True, original, False)
                with self.assertRaisesRegex(sync.Refused, 'template-conflict'):
                    change_mode(self.project.pk, filename, current, True, sync.digest('old model'), True)
                with self.assertRaisesRegex(sync.Refused, 'template-conflict'):
                    change_mode(self.project.pk, filename, original, True, original, True)
                self.assertEqual(path.read_text(), 'local\n')
                self.assertFalse(sync.synchronization_enabled(self.project, filename))
                with patch.object(sync.GitFileReservation.objects, 'filter') as held:
                    held.return_value.exists.return_value = True
                    with self.assertRaisesRegex(sync.Refused, 'template-conflict'):
                        change_mode(self.project.pk, filename, current, True, original, True)
                change_mode(self.project.pk, filename, current, True, original, True)
                self.assertEqual(path.read_text(), effective)
                self.assertTrue(sync.synchronization_enabled(self.project, filename))
                change_mode(self.project.pk, filename, original, False, None, False)
                change_mode(self.project.pk, filename, original, True, original, False)
                self.assertFalse((self.base / 'state' / 'project-template-revisions').exists())

    def test_editable_starters_preserve_project_revision_and_authority(self):
        save = sync.save_project_template.__wrapped__
        (self.root / 'project.env').write_text('PROJECT_VERSION=2.3.4.5\n')
        with patch.object(sync.Project.objects, 'select_for_update') as manager, \
                patch.object(sync, 'publish_project_catalogue') as publish:
            manager.return_value.get.return_value = self.project
            for filename in sorted(sync.EDITABLE_STARTERS):
                with self.subTest(filename=filename):
                    path = self.root / filename
                    original = '# Document\n\nVersion : \n\nInitial\n'
                    path.write_text(original)
                    opened = sync.template_document(self.project, filename, editable=True)
                    self.assertTrue(opened['editable'])
                    self.assertFalse(sync.template_document(self.project, filename)['editable'])
                    self.assertNotIn('synchronization', opened)
                    edited = original.replace('Initial', 'Local')
                    if filename == 'TECHNICAL.md':
                        edited += 'x' * sync.devops.LIMIT
                    result = save(self.project.pk, filename, opened['sha256'], edited)
                    expected = edited.replace('Version : ', 'Version : 2.3.4.5')
                    self.assertEqual(path.read_text(), expected)
                    self.assertEqual(result['sha256'], sync.digest(expected))
                    publish.assert_called_with(self.project, {})
                    with self.assertRaisesRegex(sync.Refused, 'template-conflict'):
                        save(self.project.pk, filename, opened['sha256'], edited)
                    with patch.object(sync.GitFileReservation.objects, 'filter') as held:
                        held.return_value.exists.return_value = True
                        with self.assertRaisesRegex(sync.Refused, 'template-conflict'):
                            save(self.project.pk, filename, result['sha256'], edited)
                    self.assertEqual(path.read_text(), expected)
            with self.assertRaisesRegex(sync.Refused, 'template-not-found'):
                save(self.project.pk, 'DEVELOPMENT_MAP.md', None, '# Carte\n')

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
