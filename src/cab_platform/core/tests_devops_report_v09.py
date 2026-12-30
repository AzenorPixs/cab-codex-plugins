"""Contrôles du modèle DEVOPS 0.9 et de la provenance par projet."""

import base64
from contextlib import nullcontext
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

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import administration, devops_probes as probes, devops_settings as defaults
from cab_platform import devops_template as report, project_templates as templates
from cab_platform.core.commands import Refused


class DevopsReportTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(templates, 'STATE', self.root / 'state'))
        self.enterContext(patch.object(defaults, 'STATE', self.root / 'state'))
        self.enterContext(patch.object(probes, 'RUNTIME', self.root / 'runtime'))
        self.project = SimpleNamespace(root=str(self.root), owner_uid=os.geteuid(), owner_gid=os.getegid())

    def test_environment_is_written_at_startup(self):
        with patch.object(probes, 'execute', return_value=SimpleNamespace(stdout='none\n', stderr='', returncode=1)) as execute:
            probes.initialize_environment()
        execute.assert_called_once()
        self.assertEqual(probes.active_environment(), 'Machine physique')
        for raw, expected in [('kvm','Machine virtuelle'),('docker','Conteneur Docker'),('lxc','Conteneur LXC')]:
            self.assertEqual(probes.environment(SimpleNamespace(stdout=raw,stderr='',returncode=0)),expected)
        self.assertEqual(probes.environment(None), 'Non vérifiable')

    def test_administration_keeps_lxc_secrets_masked_and_removes_generic_pg_fields(self):
        values = {'LXC_IP': '192.0.2.3', 'LXC_USER': 'test', 'LXC_PASSWORD': 'fixture-only'}
        with patch.object(administration, 'configuration_lock', side_effect=nullcontext):
            view = defaults.save_settings('initial', values)
            with self.assertRaises(Refused):
                defaults.save_settings(view['revision'], {'PG_HOST': 'database.example'})
        self.assertEqual(view['configuration']['LXC_PASSWORD'], defaults.MASK)
        legacy = {'revision': 'initial', 'values': {**values, 'PG_PASSWORD': 'legacy-fixture'}}
        with patch.object(defaults, 'settings', return_value=legacy):
            self.assertNotIn('PG_PASSWORD', defaults.settings_view()['configuration'])
        self.assertEqual(defaults.missing_defaults({'LXC_IP': 'elsewhere.example'}, values),
                         {'LXC_USER': 'test'})
        with self.assertRaises(ValueError):
            defaults.project_env_values(b'LXC_IP=a.example\nLXC_IP=b.example\n')

    def test_project_env_adds_a_separate_section_and_keeps_legacy_values(self):
        entry = defaults.DevopsDatabase('17', 'cab', '5433', 'devops', '17.12', '127.0.0.1', 42)
        legacy = (b'PROJECT_DB=SQLite, PostgreSQL\nPG_HOST=127.0.0.1\nPG_PORT=5432\n'
                  b'PG_DATABASE=test\nPG_USERNAME=legacy-user\n'
                  b'export PG_PASSWORD="literal fixture" # conserve\nPROJECT_TYPE=Application\n')
        result = {}

        def handle(project, payload):
            if payload['op'] == 'env-read':
                return {'digest': 'fixture-revision',
                        'content': base64.b64encode(result.get('content', legacy)).decode()}
            result['content'] = base64.b64decode(payload['content'])
            return {'saved': True}

        with patch('cab_platform.database_instances.devops_inventory', return_value=[entry]), \
                patch('cab_platform.database_instances.devops_credentials',
                      return_value=('cab_test', 'fixture ! password')) as access, \
                patch('cab_platform.forge_settings.file_operation', side_effect=handle) as operation:
            values = defaults.project_test_settings(self.project, {})
            self.assertEqual(values['PG_DATABASE_CAB_DEVOPS'], 'devops')
            self.assertEqual(values['PG_USERNAME_CAB_DEVOPS'], 'cab_test')
            self.assertEqual(values['PG_PASSWORD_CAB_DEVOPS'], 'fixture ! password')
            self.assertTrue(result['content'].startswith(legacy + b'\n# PostgreSQL de tests\n'))
            self.assertEqual(defaults.project_test_settings(self.project, {}), values)
            access.assert_called_once_with(entry)
            self.assertEqual([call.args[1]['op'] for call in operation.call_args_list],
                             ['env-read', 'env-write', 'env-read'])

    def test_project_env_fills_blank_credentials_under_an_existing_header(self):
        entry = defaults.DevopsDatabase('17', 'cab', '5433', 'devops', '17.12', '127.0.0.1', 42)
        raw = (b'PROJECT_DB=PostgreSQL\n# PostgreSQL\nPG_USERNAME_CAB_DEVOPS=cab_test\n'
               b'PG_PASSWORD_CAB_DEVOPS=\n# Other\nOTHER=1\n')
        with patch('cab_platform.database_instances.devops_inventory', return_value=[entry]), \
                patch('cab_platform.database_instances.devops_credentials',
                      return_value=('cab_test', 'fixture password')), \
                patch('cab_platform.forge_settings.file_operation', return_value={
                    'digest': 'fixture-revision', 'content': base64.b64encode(raw).decode(),
                }) as operation:
            values = defaults.project_test_settings(self.project, {})
        updated = base64.b64decode(operation.call_args.args[1]['content'])
        self.assertEqual(updated.count(b'# PostgreSQL de tests\n'), 1)
        self.assertIn(b'PROJECT_DB=PostgreSQL\n\n# PostgreSQL de tests\n', updated)
        self.assertNotIn(b'# PostgreSQL\n', updated)
        self.assertIn(b"PG_USERNAME_CAB_DEVOPS=cab_test\nPG_PASSWORD_CAB_DEVOPS='fixture password'\n", updated)
        self.assertTrue(updated.endswith(b'# Other\nOTHER=1\n'))
        self.assertEqual(values['PG_PASSWORD_CAB_DEVOPS'], 'fixture password')

    def test_project_env_groups_preexisting_keys_below_the_heading(self):
        raw = (b'PG_HOST=127.0.0.1\nPG_HOST_CAB_DEVOPS=localhost\n'
               b'PG_PASSWORD_CAB_DEVOPS="fixture # value"\n\n# PostgreSQL de tests\n\n# Other\nOTHER=1\n')
        keys = {'PG_HOST_CAB_DEVOPS', 'PG_PASSWORD_CAB_DEVOPS'}
        updated = defaults.postgresql_section(raw, keys, {})
        self.assertIn(b'PG_HOST=127.0.0.1\n\n# PostgreSQL de tests\nPG_HOST_CAB_DEVOPS=localhost\n', updated)
        self.assertIn(b'PG_PASSWORD_CAB_DEVOPS="fixture # value"\n\n# Other\nOTHER=1\n', updated)
        self.assertEqual(defaults.postgresql_section(updated, keys, {}), updated)

    def test_project_env_never_reuses_cab_credentials_for_a_different_endpoint(self):
        entry = defaults.DevopsDatabase('17', 'cab', '5433', 'devops', '17.12', '127.0.0.1', 42)
        with patch('cab_platform.database_instances.devops_credentials') as access:
            values = defaults.postgresql_updates({'PG_HOST_CAB_DEVOPS': 'elsewhere.example'},
                                                defaults.database_variable_groups([entry]))
        access.assert_not_called()
        self.assertNotIn('PG_PASSWORD_CAB_DEVOPS', values)

    def test_devops_credentials_decrypt_the_record_for_the_same_oid_and_base(self):
        from cab_platform import database_instances

        entry = defaults.DevopsDatabase('17', 'cab', '5433', 'devops', '17.12', '127.0.0.1', 42)
        data = {'devops_databases': {'42': 'devops'},
                'created_databases': {'42': {'name': 'devops', 'identifier': 'cab_test', 'ciphertext': 'sealed'}}}
        with patch.object(database_instances.DatabaseInstance.objects, 'filter') as find, \
                patch('cab_platform.forge_settings.crypt_credential', return_value=b'fixture') as decrypt:
            find.return_value.values_list.return_value.first.return_value = data
            self.assertEqual(database_instances.devops_credentials(entry), ('cab_test', 'fixture'))
            self.assertEqual(database_instances.devops_credentials(entry._replace(oid=43)), ('', ''))
        find.assert_called_with(pk='postgresql-17/cab')
        decrypt.assert_called_once_with(database_instances.database_credential_name('17', 'cab', 'cab_test'),
                                        b'sealed', decrypt=True,
                                        failure='database-instance-password-storage-unavailable')

    def test_project_env_is_gated_by_project_db(self):
        entry = defaults.DevopsDatabase('17', 'cab', '5433', 'devops', '17.12', '127.0.0.1')
        for project_db in (b'SQLite', b'SQLite, postgresql'):
            with self.subTest(project_db=project_db), \
                    patch('cab_platform.database_instances.devops_inventory', return_value=[entry]) as inventory, \
                    patch('cab_platform.database_instances.devops_credentials', return_value=('', '')), \
                    patch('cab_platform.forge_settings.file_operation', return_value={
                        'digest': 'fixture-revision',
                        'content': base64.b64encode(b'PROJECT_DB=' + project_db + b'\n').decode(),
                    }) as operation:
                values = defaults.project_test_settings(self.project, {})
                if project_db == b'SQLite':
                    operation.assert_called_once()
                    inventory.assert_not_called()
                    self.assertNotIn('PG_HOST_CAB_DEVOPS', values)
                else:
                    inventory.assert_called_once()
                    self.assertEqual(operation.call_count, 2)
                    self.assertEqual(values['PG_HOST_CAB_DEVOPS'], '127.0.0.1')
                    self.assertEqual(values['PG_PASSWORD_CAB_DEVOPS'], '')

    def test_section_groups_bases_and_separates_instances(self):
        first = defaults.DevopsDatabase('17', 'cab', '5433', 'devops', '17.12 (Debian 17.12-0+deb13u1)', '127.0.0.1')
        second = first._replace(database='tests')
        third = defaults.DevopsDatabase('18', 'other', '5434', 'devops', '18.2', '::1')
        content = report.postgresql_section([first, second, third])
        self.assertEqual(content.count('127.0.0.1:5433'), 1)
        self.assertIn('PG_PASSWORD_CAB_TESTS\n\n  * 18.2\n  * [::1]:5434', content)
        self.assertIn('PG_HOST_OTHER_DEVOPS', content)
        with self.assertRaisesRegex(ValueError, 'variable-collision'):
            defaults.database_variable_groups([first, first._replace(major='18')])

    def test_project_sections_follow_project_db_and_show_only_variable_names(self):
        entry = defaults.DevopsDatabase('17', 'cab', '5433', 'devops', '17.12', '127.0.0.1')
        base = '## PostgreSQL Client\n\n  * psql\n\n' + report.postgresql_section([entry]) + '\n# Langages\n'
        settings = {'development_tools_root': str(self.root)}
        with patch('cab_platform.paths.config', return_value=settings), \
                patch('cab_platform.projects.project_values', return_value=settings), \
                patch.object(report, 'collect_inventories', return_value=('', '', '')):
            no_pg = report.project_inventory(self.project, base, {'PROJECT_DB': 'SQLite'})
            values = {**dict.fromkeys(entry.keys, ''), 'PROJECT_DB': 'SQLite, PostgreSQL',
                      'PG_PASSWORD_CAB_DEVOPS': 'credential-fixture'}
            pg = report.project_inventory(self.project, base, values)
        self.assertEqual(no_pg, '# Langages\n')
        self.assertIn('## PostgreSQL Client', pg)
        self.assertIn('## PostgreSQL Serveur', pg)
        self.assertIn('la base devops sont chargées depuis project.env.', pg)
        self.assertNotIn('credential-fixture', pg)

    def test_generic_report_hierarchy_and_provenance(self):
        user=SimpleNamespace(pw_uid=os.geteuid(),pw_name='devops',pw_dir=str(self.root))
        group=SimpleNamespace(gr_gid=os.getegid(),gr_name='labdev')
        values={'development_tools_root':str(self.root),'projects_root':str(self.root)}
        with patch.object(report,'host_binary',side_effect=lambda *names: '/usr/bin/docker' if names==('docker',) else None), patch.object(report,'probe',return_value=''), \
                patch.object(report,'compose_binary',return_value=None), patch.object(report,'tpm_section',return_value='# Matériels\n'), \
                patch.object(defaults,'settings',return_value={'values':{'LXC_IP':'192.0.2.3','LXC_USER':'test','LXC_PASSWORD':'test-only'}}), \
                patch.object(probes,'lxc_observation',return_value=('Debian 13','OK')), \
                patch.object(probes,'docker_tpm',return_value='NOK'), \
                patch.object(probes,'active_environment',return_value='Machine physique'):
            content=report.render(values,user,group)
        self.assertIn('Version : 0.9',content)
        self.assertIn('Environnement d’exécution CAB : Machine physique',content)
        self.assertIn('## Périmètre du relevé',content)
        self.assertIn('# Outils de spécification\n\n## OpenSpec',content)
        self.assertIn('## SpecKit',content)
        self.assertNotIn('OpenCode',content)
        self.assertLess(content.index('## Conteneur Docker'),content.index('## Conteneur LXC'))
        python=content.split('## Python\n',1)[1].split('# Outils de spécification',1)[0]
        self.assertIn('### Gestionnaire de paquets',python)
        self.assertIn('### Dépendances du projet',python)
        self.assertIn('### Outils de compilation',python)
        self.assertIn('## PostgreSQL Client', content)
        self.assertNotIn('## PostgreSQL Serveur', content)

    def test_no_docker_or_lxc_section_without_a_detected_or_declared_context(self):
        values={'development_tools_root':str(self.root),'projects_root':str(self.root)}
        user=SimpleNamespace(pw_uid=os.geteuid(),pw_name='devops',pw_dir=str(self.root))
        group=SimpleNamespace(gr_gid=os.getegid(),gr_name='devops')
        with patch.object(report,'host_binary',return_value=None), patch.object(report,'compose_binary',return_value=None), \
                patch.object(report,'tpm_section',return_value='# Matériels\n'), \
                patch.object(probes,'docker_tpm') as docker, patch.object(probes,'lxc_observation') as lxc:
            content=report.render(values,user,group)
        self.assertNotIn('## Conteneur Docker',content)
        self.assertNotIn('## Conteneur LXC',content)
        docker.assert_not_called()
        lxc.assert_not_called()

    def test_project_hash_tracks_exact_model(self):
        template=templates.generated_devops_path()
        template.parent.mkdir(parents=True)
        base='# DEVOPS.md\nVersion : 0.9\n\n# Modèle général\n'
        template.write_text(base)
        _, digest=report.model_snapshot()
        content=report.project_report_content(base+'## Inventaire projet\n',digest)
        self.assertTrue(report.copy_devops(self.root,content.encode()))
        self.assertFalse(report.copy_devops(self.root,b'new'))
        self.assertEqual(report.project_devops_info(self.project)['status'],'current')
        template.write_text(base+'\nNouvelle révision\n')
        self.assertEqual(report.project_devops_info(self.project)['status'],'stale')
        path=self.root/'DEVOPS.md'
        path.write_text(content+'\nNotes du projet.\n')
        _, new_digest=report.model_snapshot()
        revised=report.project_report_content(template.read_text(),new_digest)
        expected=sha256(path.read_bytes()).hexdigest()
        self.assertTrue(report.copy_devops(self.root,revised.encode(),expected))
        self.assertNotIn('Notes du projet.',path.read_text())
        self.assertEqual(report.project_devops_info(self.project)['reference_sha256'],new_digest)
        path.write_text(path.read_text().replace('Nouvelle révision','Changement manuel'))
        self.assertEqual(report.project_devops_info(self.project)['status'],'modified')
        with self.assertRaises(ValueError):
            report.copy_devops(self.root,b'overwrite',expected)

    def test_manual_generation_replaces_historical_content_and_is_reproducible(self):
        template = templates.generated_devops_path()
        template.parent.mkdir(parents=True)
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Matériels\n'
        template.write_text(base)
        path = self.root / 'DEVOPS.md'
        path.write_text('# Historique\n\n# Notes locales\nUne ancienne note.\n')
        expected = sha256(path.read_bytes()).hexdigest()
        specialized = base + '\n## TPM\n\n  * Accès constaté\n'
        with patch.object(defaults, 'project_test_settings', return_value={}), \
                patch.object(report, 'project_inventory', return_value=specialized):
            first = report.refresh_project_devops(self.project, expected=expected, regenerate=True)
            second = report.refresh_project_devops(self.project, expected=first['sha256'], regenerate=True)
        self.assertIn('Accès constaté', first['content'])
        self.assertNotIn('Notes locales', first['content'])
        self.assertNotIn('ancienne note', first['content'])
        self.assertEqual(second, first)
        self.assertEqual(first['status'], 'current')

    def test_project_inventories_keep_the_model_parents(self):
        base = ('# DEVOPS.md\nVersion : 0.9\n\n# Langages\n\n## NPM\n\n'
                + report.JAVASCRIPT_SOURCES + '\n## Python\n\n'
                + report.PYTHON_SOURCES + '\n' + report.COMPILATION_SOURCES)
        js = '### Dépendances JavaScript du projet\n\n#### app/package.json\n\n##### dependencies\n'
        compilation = '# Python - Outils de compilation\n\n  * Cython\n'
        with patch.object(report, 'collect_inventories', return_value=(js, '  * Django\n', compilation)), \
                patch.object(defaults, 'settings', return_value={'values': {}}), \
                patch.object(report, 'tool_options', return_value=(self.root, {})):
            specialized = report.project_inventory(self.project, base, {})
        titles = [line for line in specialized.splitlines() if line.startswith('#')]
        self.assertEqual(titles, [
            '# DEVOPS.md', '# Langages', '## NPM', '### Dépendances JavaScript du projet',
            '#### app/package.json', '##### dependencies', '## Python',
            '### Dépendances du projet', '### Outils de compilation',
        ])
        self.assertIn('### Outils de compilation\n\n  * Cython', specialized)

    def test_manual_generation_rejects_an_edit_during_collection(self):
        template = templates.generated_devops_path()
        template.parent.mkdir(parents=True)
        base = '# DEVOPS.md\nVersion : 0.9\n\n# Langages\n'
        template.write_text(base)
        path = self.root / 'DEVOPS.md'
        prior = report.project_report_content(base, 'a'*64)
        path.write_text(prior)
        current = sha256(path.read_bytes()).hexdigest()
        modified = prior.replace('# Langages', '# Langages modifié')

        def collect(*_args):
            path.write_text(modified)
            return base

        with patch.object(defaults, 'project_test_settings', return_value={}), \
                patch.object(report, 'project_inventory', side_effect=collect):
            with self.assertRaisesRegex(Refused, 'devops-project-document-conflict'):
                report.refresh_project_devops(self.project, expected=current, regenerate=True)
            self.assertEqual(path.read_text(), modified)
            self.assertEqual(report.project_devops_info(self.project)['status'], 'modified')
            replacement = report.refresh_project_devops(
                self.project, expected=sha256(path.read_bytes()).hexdigest(), regenerate=True)
        self.assertNotIn('modifié', replacement['content'])
        self.assertEqual(replacement['status'], 'current')

    def test_docker_and_lxc_tpm_outcomes_are_independent(self):
        with patch.object(probes.Path,'exists',return_value=True), \
                patch.object(probes,'execute',side_effect=[
                    SimpleNamespace(returncode=0,stdout='fixture'), SimpleNamespace(returncode=0,stdout='TPM_OK'),
                    SimpleNamespace(returncode=0,stdout='')]) as docker:
            self.assertEqual(probes.docker_tpm('/usr/bin/docker',Path('/dev/tpmrm0')),'OK')
            argv=docker.call_args_list[1].args[0]
            self.assertIn('--pull=never',argv)
            self.assertIn('/dev/tpmrm0:/dev/tpmrm0:rw',argv)
        with patch.object(probes,'execute',return_value=SimpleNamespace(returncode=0,stdout='Debian 13.2\nTPM_NOK\n')) as lxc:
            result=probes.lxc_observation({'LXC_IP':'192.0.2.3','LXC_USER':'tester','LXC_PASSWORD':'test-only'},
                                         {'home':'/home/tester','account':{}})
            self.assertEqual(result,('Debian 13.2','NOK (périphérique inaccessible)'))
            self.assertIn('StrictHostKeyChecking=yes',lxc.call_args.args[0])
            self.assertNotIn('test-only',lxc.call_args.args[0])
