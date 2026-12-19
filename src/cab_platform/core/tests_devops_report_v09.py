"""Contrôles du modèle DEVOPS 0.9 et de la provenance par projet."""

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

    def test_no_secret_is_returned_by_admin_or_added_to_a_foreign_destination(self):
        values={'PG_HOST':'database.example','PG_PORT':'5432','PG_DATABASE':'testing',
                'PG_USERNAME':'cab_test','PG_PASSWORD':'fixture-only','LXC_IP':'192.0.2.3',
                'LXC_USER':'test','LXC_PASSWORD':'other-fixture'}
        with patch.object(administration, 'configuration_lock', side_effect=nullcontext):
            view=defaults.save_settings('initial',values)
        self.assertEqual(view['configuration']['PG_PASSWORD'],defaults.MASK)
        self.assertEqual(view['configuration']['LXC_PASSWORD'],defaults.MASK)
        existing=defaults.project_env_values(b'PROJECT_DB=SQLite, PostgreSQL\nPG_HOST=elsewhere.example\n')
        additions=defaults.missing_defaults(existing, values)
        self.assertNotIn('PG_PASSWORD',additions)
        self.assertEqual(additions['LXC_IP'],'192.0.2.3')
        self.assertEqual(defaults.missing_defaults({'PROJECT_DB':'PostgreSQL'},values)['PG_PASSWORD'],'fixture-only')
        self.assertNotIn('PG_HOST',defaults.missing_defaults({'PROJECT_DB':'SQLite'},values))
        with self.assertRaises(ValueError):
            defaults.project_env_values(b'LXC_IP=a.example\nLXC_IP=b.example\n')

    def test_generic_report_hierarchy_and_provenance(self):
        user=SimpleNamespace(pw_uid=os.geteuid(),pw_name='devops',pw_dir=str(self.root))
        group=SimpleNamespace(gr_gid=os.getegid(),gr_name='labdev')
        values={'development_tools_root':str(self.root),'projects_root':str(self.root)}
        with patch.object(report,'host_binary',side_effect=lambda *names: '/usr/bin/docker' if names==('docker',) else None), patch.object(report,'probe',return_value=''), \
                patch.object(report,'compose_binary',return_value=None), patch.object(report,'tpm_section',return_value='# Matériels\n'), \
                patch.object(report,'postgresql_server',return_value=('17.12','127.0.0.1:5432')), \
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
        self.assertIn('## PostgreSQL Serveur\n\n  * 17.12\n  * 127.0.0.1:5432',content)

    def test_no_docker_or_lxc_section_without_a_detected_or_declared_context(self):
        values={'development_tools_root':str(self.root),'projects_root':str(self.root)}
        user=SimpleNamespace(pw_uid=os.geteuid(),pw_name='devops',pw_dir=str(self.root))
        group=SimpleNamespace(gr_gid=os.getegid(),gr_name='devops')
        with patch.object(report,'host_binary',return_value=None), patch.object(report,'compose_binary',return_value=None), \
                patch.object(report,'tpm_section',return_value='# Matériels\n'), \
                patch.object(report,'postgresql_server',return_value=('17','Socket Unix')), \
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
