"""Contrôles du catalogue et du relevé DEVOPS, sans service ni données hôte."""

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings
from django.db import connection, transaction

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=['cab_platform.core'],
        DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
        USE_TZ=True,
    )
    django.setup()

from cab_platform import devops_template, paths, project_templates, projects
from cab_platform.core.models import ProjectTemplate, ProjectTemplateCatalog
from cab_platform.devops_settings import DevopsDatabase



class TemplateCatalogueTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.templates = self.root / 'bundled'
        self.templates.mkdir()
        self.enterContext(patch.object(project_templates, 'TEMPLATE_ROOT', self.templates))
        self.enterContext(patch.object(project_templates, 'WEB_ROOT', self.root / 'web'))
        self.enterContext(patch.object(project_templates, 'STATE', self.root / 'state'))

    def test_distributed_gitignore_declares_its_version_on_line_three(self):
        path = Path(__file__).resolve().parents[3] / 'integrations/templates/.gitignore'
        content = path.read_text(encoding='utf-8')
        self.assertEqual(content.splitlines()[2], '# Version : 0.1')
        self.assertEqual(project_templates.model_version('.gitignore', content), '0.1')

    def test_inventory_and_versions(self):
        for name in project_templates.PROJECT_DOCUMENTS:
            (self.templates / name).write_text(f'# {name}\n\nVersion : \n', encoding='utf-8')
        (self.templates / '.gitignore').write_text('# ==== \n# Git Ignore\n# Version : 0.1\n')
        (self.templates / 'EXTRA.md').write_text('# Extra\nVersion : 1.2\n')
        (self.templates / 'DEVOPS.md').write_text('ancien relevé distribué\n')
        (self.templates / 'LICENSE.md').write_text('Licence\n')
        (self.templates / 'licences').mkdir()
        (self.templates / 'licences' / 'WTFPL.md').write_text('Licence\n')
        (self.templates / 'LINK.md').symlink_to(self.templates / 'EXTRA.md')
        files = project_templates.distributed_templates()
        self.assertEqual(set(files), {name.lower() for name in project_templates.PROJECT_DOCUMENTS}
                         | {'.gitignore', 'extra.md'})
        for name in project_templates.PROJECT_DOCUMENTS:
            self.assertEqual(project_templates.model_version(name.lower(), files[name.lower()].read_text()), '')
        self.assertEqual(project_templates.model_version('.gitignore', files['.gitignore'].read_text()), '0.1')
        self.assertEqual(project_templates.model_version('extra.md', files['extra.md'].read_text()), '1.2')
        self.assertTrue(project_templates.template_route('templates/extra.md'))
        self.assertFalse(project_templates.template_route('templates/licences/extra.md'))
        self.assertEqual(project_templates.license_names(), ['WTFPL'])

    def test_direct_project_template_routes_use_the_catalogue_shell(self):
        for project in ('cab', 'OpenIAM', 'a' * 64):
            for filename in ('build.md', 'project.md', 'technical.md', 'readme.md', '.gitignore'):
                with self.subTest(project=project, filename=filename):
                    path = f'projects/{project}/templates/{filename}'
                    self.assertTrue(project_templates.template_route(path))
                    self.assertTrue(project_templates.template_route(path + '/'))
        for path in ('projects/../templates/build.md', 'projects/cab/templates/x.css',
                     'projects/cab/templates/nested/readme.md', 'projects/cab/build.md',
                     'api/v1/projects/cab/templates/build.md'):
            with self.subTest(path=path):
                self.assertFalse(project_templates.template_route(path))

    def test_generated_projection_replaces_legacy_licence_and_tracks_sha256(self):
        tables = set(connection.introspection.table_names())
        for model in (ProjectTemplate, ProjectTemplateCatalog):
            if model._meta.db_table not in tables:
                with connection.schema_editor() as editor:
                    editor.create_model(model)
        with transaction.atomic():
            ProjectTemplateCatalog.objects.update_or_create(name='license', defaults={'data': {}})
            self.assertEqual(project_templates.template_catalogue()['devops.md']['version'], '0.9')
            self.assertFalse(ProjectTemplateCatalog.objects.filter(name='license').exists())
            root = project_templates.generated_devops_path()
            devops_template.atomic_markdown(root, '# DEVOPS.md\nVersion : 0.9\n')
            initial = project_templates.template_catalogue()['devops.md']['sha256']
            devops_template.atomic_markdown(root, '# DEVOPS.md\nVersion : 0.9\n\nRelevé renouvelé.\n')
            expected = sha256(root.read_bytes()).hexdigest()
            self.assertNotEqual(initial, expected)
            self.assertEqual(project_templates.template_catalogue()['devops.md']['sha256'], expected)
            self.assertEqual(ProjectTemplate.objects.get(pk='devops.md').catalogue['sha256'], expected)
            transaction.set_rollback(True)

    def test_tpm_allocated_banks_follow_diu_format(self):
        report = 'selected-pcrs:\n  - sha1: []\n  - sha256: [0, 7, 23]\n'
        self.assertEqual(devops_template.tpm_pcrs(report),
                         'sha1: [] ; sha256: [0, 7, 23]')
        self.assertEqual(devops_template.tpm_pcrs(report.replace('0, 7, 23', '0, 0').replace('\\n', '\n')),
                         devops_template.UNKNOWN)

    def test_copy_exclusive_and_refuses_symlink_root(self):
        target = self.root / 'project'
        target.mkdir()
        self.assertTrue(devops_template.copy_devops(target, b'initial'))
        self.assertFalse(devops_template.copy_devops(target, b'other'))
        self.assertEqual((target / 'DEVOPS.md').read_bytes(), b'initial')
        self.assertEqual([entry.name for entry in target.iterdir()], ['DEVOPS.md'])
        link = self.root / 'symlink'
        link.symlink_to(target)
        with self.assertRaises(ValueError):
            devops_template.copy_devops(link, b'other')

    def test_atomic_generation_preserves_previous_content_on_invalid_replacement(self):
        path = project_templates.generated_devops_path()
        path.parent.mkdir(parents=True)
        devops_template.atomic_markdown(path, '# DEVOPS.md\nVersion : 0.9\n')
        raw = path.read_bytes()
        self.assertEqual(project_templates.template_revision('devops.md')['sha256'], sha256(raw).hexdigest())
        with self.assertRaises(ValueError):
            devops_template.atomic_markdown(path, 'x' * (devops_template.LIMIT + 1))
        self.assertEqual(path.read_bytes(), raw)

    def test_render_uses_account_and_keeps_unavailable_sections(self):
        values = {'development_tools_root': str(self.root / 'tools'), 'projects_root': str(self.root)}
        user = SimpleNamespace(pw_uid=os.geteuid(), pw_name='devops', pw_dir=str(self.root))
        group = SimpleNamespace(gr_gid=os.getegid(), gr_name='labdev')
        with patch.object(devops_template, 'host_binary', return_value=None), \
                patch.object(devops_template, 'compose_binary', return_value=None), \
                patch.object(devops_template, 'tpm_device', return_value=None), \
                patch.object(devops_template, 'probe', return_value=''), \
                patch('cab_platform.devops_settings.settings',return_value={'values':{}}), \
                patch('cab_platform.devops_probes.active_environment',return_value='Machine physique'), \
                patch('cab_platform.devops_probes.docker_tpm', return_value='Indisponible'), \
                patch.object(devops_template, 'collect_inventories') as load:
            inventory = [DevopsDatabase('18', 'cab', '5433', 'testing', '18.1', '/var/run/postgresql')]
            content = devops_template.render(values, user, group, datetime(2026, 12, 18, tzinfo=timezone.utc),
                                             database_inventory=inventory)
        self.assertEqual(content.splitlines()[1], 'Version : 0.9')
        self.assertIn('Compte POSIX : devops', content)
        self.assertIn('Groupe POSIX : labdev', content)
        self.assertIn('PostgreSQL Serveur\n\n  * 18.1', content)
        self.assertIn('Mode headless : --headless', content)
        load.assert_not_called()

    def test_manual_generation_and_automatic_schedule_share_the_same_revision(self):
        started = datetime(2026, 12, 18, tzinfo=timezone.utc)
        path = project_templates.generated_devops_path()
        values = {'development_tools_root': str(self.root), 'projects_root': str(self.root),
                  'projects_user': 'devops', 'projects_group': 'labdev'}
        with patch.object(paths, 'config', return_value=values), \
                patch.object(projects, 'project_accounts', return_value=(None, None)), \
                patch('cab_platform.database_instances.devops_inventory', return_value=[]), \
                patch.object(devops_template, 'render',
                             side_effect=lambda values, user, group, at, **kwargs: '# DEVOPS.md\nVersion : 0.9\n' + at.isoformat()), \
                patch.object(project_templates, 'publish_catalogue') as publish:
            initial = devops_template.regenerate(started, automatic=True)
            self.assertIsNone(devops_template.regenerate(started + timedelta(hours=1), automatic=True))
            manual = devops_template.regenerate(started + timedelta(hours=2))
            self.assertNotEqual(manual['sha256'], initial['sha256'])
            latest = devops_template.regenerate(started + timedelta(days=1, minutes=1), automatic=True)
        self.assertEqual(publish.call_count, 3)
        self.assertEqual(publish.call_args.args, ('devops.md', latest))
        self.assertEqual(latest['sha256'], sha256(path.read_bytes()).hexdigest())

    def test_diu_collectors_run_against_local_manifests(self):
        (self.templates / 'package.json').write_text('{"dependencies":{"example":"1.0.0"}}')
        (self.templates / 'pyproject.toml').write_text(
            '[project]\ndependencies = ["example==1.0.0"]\n[build-system]\nrequires = ["Cython"]\n')
        javascript, python, compilation = devops_template.collect_inventories(
            self.templates, Path(sys.executable), {})
        self.assertIn('example', javascript)
        self.assertNotIn('OpenCode', javascript)
        self.assertIn('example', python)
        self.assertIn('Cython', compilation)


if __name__ == '__main__':
    unittest.main()
