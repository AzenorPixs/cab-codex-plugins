"""Qualify the APT catalogue, limited plans and signed sources in isolation."""

import hashlib
from contextlib import contextmanager
from importlib import import_module
import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from django.db import connection
from django.db.migrations.state import ProjectState

from cab_platform import apt_packages as engine
from cab_platform import apt_sources as source


class ContainerCatalogueDefaultsTests(unittest.TestCase):
    def test_candidate_from_flat_container_toolkit_is_kept_distinct_from_cuda(self):
        nvidia = 'https://nvidia.github.io/libnvidia-container/stable/deb/amd64'
        cuda = 'https://developer.download.nvidia.com/compute/cuda/repos/debian13/x86_64'
        debian = 'http://deb.debian.org/debian'
        repositories = {
            'toolkit': {'uri': nvidia, 'suite': '/', 'active': True},
            'cuda': {'uri': cuda, 'suite': '/', 'active': True},
            'debian': {'uri': debian, 'suite': 'trixie', 'active': True},
            'ineligible': {'uri': nvidia, 'suite': 'trixie', 'active': True},
        }
        policy = f"""nvidia-container-toolkit:
 *** 1.20.3-1 500
     500 {nvidia}  Packages
     100 /var/lib/dpkg/status
     1.20.2-1 500
     500 {cuda}  Packages
     1.20.1-1 500
     500 {debian} trixie/main amd64 Packages
"""
        with patch.object(engine.source, 'run', return_value=policy):
            self.assertEqual(engine.versions('nvidia-container-toolkit', repositories),
                             {'toolkit': '1.20.3-1', 'cuda': '1.20.2-1', 'debian': '1.20.1-1'})

    def test_seed_does_not_depend_on_an_unrelated_unknown_operation(self):
        def operation(state, kind, name):
            return {'state': state, 'intent': {'kind': kind, 'name': name}}

        self.assertFalse(engine.container_catalog_protected([operation('unknown', 'package', 'chatgpt')]))
        self.assertTrue(engine.container_catalog_protected([operation('unknown', 'package', 'docker-ce')]))
        self.assertTrue(engine.container_catalog_protected([operation('unknown', 'catalog', 'all')]))
        batch = operation('unknown', 'catalog', 'all')
        self.assertFalse(engine.container_catalog_protected([{**batch, 'expected_installed': {'chatgpt': '1'}}]))
        self.assertTrue(engine.container_catalog_protected([{**batch, 'expected_installed': {'docker-ce:amd64': '1'}}]))
        self.assertTrue(engine.container_catalog_protected([operation('pending', 'package', 'chatgpt')]))

    def test_seed_preserves_existing_entries_and_links_uidmap(self):
        docker_ce = {'name': 'Docker personnalisé', 'repository': 'docker', 'links': {'git': 'debian'},
                     'owned_links': ['git'], 'metadata_revision': 4}
        toolkit = {'name': 'Toolkit existant', 'repository': 'existing', 'links': {}}
        packages = {'docker-ce': docker_ce, 'nvidia-container-toolkit': toolkit}
        repositories = {
            'docker': {'id': 'docker', 'name': 'Docker', 'uri': 'https://download.docker.com/linux/debian'},
            'nvidia': {'id': 'nvidia', 'name': 'NVIDIA Container Toolkit',
                       'uri': 'https://nvidia.github.io/libnvidia-container/stable/deb/amd64'},
            'debian': {'id': 'debian', 'name': 'Debian', 'uri': 'http://deb.debian.org/debian'},
            'security': {'id': 'security', 'name': 'Debian Security',
                         'uri': 'http://security.debian.org/debian-security'},
        }
        with patch.object(engine, 'versions', return_value={'security': '1:4.17.5-0+deb13u1'}):
            engine.seed_container_packages(packages, repositories)
            engine.seed_container_packages(packages, repositories)
        self.assertEqual(len(packages), 7)
        self.assertEqual(packages['docker-ce'], {**docker_ce, 'links': {'git': 'debian', 'uidmap': 'security'},
                                                'metadata_revision': 5})
        self.assertIs(packages['nvidia-container-toolkit'], toolkit)
        for package in ('containerd.io', 'docker-ce-cli', 'docker-buildx-plugin',
                        'docker-compose-plugin', 'docker-ce-rootless-extras'):
            self.assertEqual(packages[package]['repository'], 'docker')
        fresh = {}
        with patch.object(engine, 'versions', return_value={}):
            engine.seed_container_packages(fresh, repositories)
        self.assertEqual(fresh['docker-ce']['links'], {'uidmap': 'debian'})
        self.assertEqual(fresh['nvidia-container-toolkit']['repository'], 'nvidia')


class AptPackageTests(unittest.TestCase):
    def setUp(self):
        migration = import_module('cab_platform.core.migrations.0098_apt_packages').Migration
        self.create, seed = migration.operations
        self.before = ProjectState()
        self.after = self.before.clone()
        self.create.state_forwards('cab_core', self.after)
        with connection.schema_editor() as editor:
            self.create.database_forwards('cab_core', editor, self.before, self.after)
            seed.database_forwards('cab_core', editor, self.after, self.after)
        self.addCleanup(self.reverse_migration)

    def reverse_migration(self):
        with connection.schema_editor() as editor:
            self.create.database_backwards('cab_core', editor, self.after, self.before)
        self.assertNotIn('devops_apt_catalog', connection.introspection.table_names())

    def test_postgresql_variants_share_the_local_server_and_track_client_updates(self):
        repos = {
            'debian': {'id': 'debian', 'name': 'Debian', 'suite': 'trixie', 'active': True},
            'security': {'id': 'security', 'name': 'Debian Security', 'suite': 'trixie-security', 'active': True},
            'pgdg': {'id': 'pgdg', 'name': 'PostgreSQL PGDG', 'suite': 'trixie-pgdg', 'active': True},
        }
        local = {'postgresql-17': '17.12-0+deb13u1', 'postgresql-client-17': '17.11-0+deb13u1'}
        candidates = {'security': '17.12-0+deb13u1', 'pgdg': '17.12-1.pgdg13+1'}
        with (patch.object(source, 'debian_codename', return_value='trixie'),
              patch.object(engine, 'versions', return_value=candidates)):
            variants, observation = engine.postgres_observation(repos, local, {})
            self.assertEqual({row['major'] for row in variants.values()}, {'16', '17', '18', '19'})
            self.assertEqual(len(variants), 5)
            data = {'postgresql': variants, 'observation': {'postgresql': observation}}
            debian, pgdg = [row for row in engine.public_postgres(data, repos, True, False)
                            if row['package'] == 'postgresql-17']
            with patch.object(engine, 'cab_postgres_clusters', return_value={('17', 'cab')}):
                protected = [row for row in engine.public_postgres(data, repos, True, False)
                             if row['package'] == 'postgresql-17']
        self.assertIn('uninstall', debian['actions'])
        self.assertTrue(all('uninstall' not in row['actions'] for row in protected))
        self.assertTrue(all(row['postgresql']['protected_clusters'] == ['cab'] for row in protected))
        self.assertEqual(debian['local'], pgdg['local'])
        self.assertEqual(pgdg['postgresql']['local_source'], 'debian')
        self.assertIn('update', debian['actions'])
        self.assertIn('switch-source', pgdg['actions'])
        self.assertEqual(pgdg['links'], ['postgresql-client-17'])

    def test_postgres_metadata_and_refresh_are_independent_for_the_two_variants(self):
        repos = {
            'debian': {'id': 'debian', 'name': 'Debian', 'suite': 'trixie', 'active': True},
            'pgdg': {'id': 'pgdg', 'name': 'PostgreSQL PGDG', 'suite': 'trixie-pgdg', 'active': False},
        }
        with (patch.object(source, 'scan', return_value=repos),
              patch.object(source, 'debian_codename', return_value='trixie'),
              patch.object(engine, 'installed', return_value={}),
              patch.object(engine, 'versions', return_value={})):
            client = 'postgresql-client-17'
            engine.update_postgres_metadata('postgresql-17--pgdg', 'Serveur PGDG', client, {}, 0)
            data = engine.catalog().data
            rows = {row['id']: row for row in engine.public_postgres(data, repos, True, False)}
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows['postgresql-17--debian']['name'], 'PostgreSQL 17')
            self.assertEqual(rows['postgresql-17--pgdg']['name'], 'Serveur PGDG')
            self.assertEqual(rows['postgresql-17--pgdg']['metadata_revision'], 1)
            self.assertEqual(rows['postgresql-17--pgdg']['actions'], ['refresh-package'])
            with self.assertRaisesRegex(engine.AptError, 'apt-package-metadata-changed'):
                engine.update_postgres_metadata('postgresql-17--pgdg', 'Obsolète', client, {}, 0)
            with self.assertRaisesRegex(engine.AptError, 'apt-postgresql-identity-fixed'):
                engine.update_postgres_metadata('postgresql-17--pgdg', 'Serveur PGDG', '', {}, 1)
            with self.assertRaisesRegex(engine.AptError, 'apt-postgresql-identity-fixed'):
                engine.update_postgres_metadata('postgresql-17--pgdg', 'Serveur PGDG', client,
                                                {client: 'debian'}, 1)
            receipt = engine.queue('postgresql', 'postgresql-17--pgdg', 'refresh-package',
                                   'postgres-refresh', True, None)
            self.assertEqual(receipt['state'], 'pending')
            with self.assertRaisesRegex(engine.AptError, 'apt-operation-pending'):
                engine.update_postgres_metadata('postgresql-17--debian', 'Nouveau', client, {}, 0)
            with (patch.object(engine, 'update_indexes') as update, patch.object(engine, 'refresh', return_value=True),
                  patch.object(source, 'write_source') as write, patch.object(engine, 'execute_package') as execute):
                engine.perform_postgres(engine.catalog().data['operations'][0], data)
                update.assert_called_once()
                write.assert_not_called()
                execute.assert_not_called()

    def test_obsolete_variant_is_not_exposed_or_admitted_from_a_cached_catalog(self):
        repos = {'pgdg': {'id': 'pgdg', 'name': 'PostgreSQL PGDG', 'suite': 'trixie-pgdg', 'active': True}}
        with (patch.object(source, 'scan', return_value=repos),
              patch.object(source, 'debian_codename', return_value='trixie')):
            variants = engine.postgres_variants(repos)
            self.assertEqual({item['major'] for item in variants.values()}, {'16', '17', '18', '19'})
            variants['postgresql-15--pgdg'] = {'major': '15', 'package': 'postgresql-15', 'family': 'pgdg',
                                               'repository': 'pgdg', 'links': {}}
            historic = {'id': 'historic', 'intent': {'kind': 'postgresql', 'name': 'postgresql-15--pgdg'}}
            data = {'postgresql': variants, 'operations': [historic]}
            rows = engine.public_postgres(data, repos, True, False)
            self.assertNotIn('postgresql-15', {row['package'] for row in rows})
            self.assertEqual(data['operations'], [historic])
            with self.assertRaisesRegex(engine.AptError, 'apt-package-not-registered'):
                engine.postgres_plan('postgresql-15--pgdg', 'install', data)

    def test_postgresql_source_change_requires_explicit_downgrade_and_is_idempotent(self):
        repos = {
            'debian': {'id': 'debian', 'name': 'Debian', 'suite': 'trixie', 'active': True, 'uri': 'http://deb.debian.org/debian'},
            'pgdg': {'id': 'pgdg', 'name': 'PostgreSQL PGDG', 'suite': 'trixie-pgdg', 'active': True,
                     'uri': 'https://apt.postgresql.org/pub/repos/apt'},
        }
        local = {'postgresql-17': '17.12-1.pgdg13+1', 'postgresql-client-17': '17.12-1.pgdg13+1'}
        versions = {'debian': '17.12-0+deb13u1', 'pgdg': '17.12-1.pgdg13+1'}
        with (patch.object(source, 'scan', return_value=repos),
              patch.object(source, 'debian_codename', return_value='trixie'),
              patch.object(engine, 'installed', return_value=local),
              patch.object(engine, 'postgres_clusters', return_value=[]),
              patch.object(engine, 'versions', return_value=versions),
              patch.object(engine, 'simulate', return_value=[])):
            with self.assertRaisesRegex(engine.AptError, 'apt-postgresql-downgrade-confirmation-required'):
                engine.postgres_plan('postgresql-17--debian', 'switch-source', {})
            plan = engine.postgres_plan('postgresql-17--debian', 'downgrade-source', {})
            self.assertIn('--allow-downgrades', engine.command_args(plan['action'], plan['targets']))
            self.assertEqual(set(plan['desired']), set(local))
            self.assertEqual(engine.postgres_plan('postgresql-17--pgdg', 'switch-source', {})['targets'], [])
            fingerprint = engine.hash_data(plan)
            receipt = engine.queue('postgresql', 'postgresql-17--debian', 'downgrade-source', 'pg-switch',
                                   True, fingerprint)
            self.assertEqual(engine.queue('postgresql', 'postgresql-17--debian', 'downgrade-source',
                                          'pg-switch', True, fingerprint), receipt)
            with self.assertRaisesRegex(engine.AptError, 'apt-request-conflict'):
                engine.queue('postgresql', 'postgresql-17--pgdg', 'switch-source', 'pg-switch', True, fingerprint)

    def test_creating_postgresql_instance_activates_and_installs_with_links(self):
        from cab_platform import database_instances

        name = 'postgresql-18--pgdg'
        requested = {'name': 'recette', 'server': '127.0.0.1', 'port': 5432}
        repository = {'id': 'pgdg', 'name': 'PostgreSQL PGDG', 'suite': 'trixie-pgdg',
                      'active': False, 'uri': 'https://apt.postgresql.org/pub/repos/apt'}
        version = '18.2-1.pgdg13+1'
        packages = {'postgresql-18': version, 'postgresql-client-18': version}
        installed = {}
        events = []
        cluster = {'major': '18', 'name': 'recette', 'status': 'online'}
        clusters = []

        def activate(action, row, values):
            events.append(action)
            row['active'] = True

        def install(candidate):
            events.append('install')
            self.assertEqual(candidate['desired'], packages)
            self.assertIn('--install-recommends', engine.command_args(candidate['action'], candidate['targets']))
            installed.update(candidate['desired'])

        def create(major, settings, *, allow_package_cluster):
            self.assertEqual((major, settings, allow_package_cluster), ('18', requested, True))
            events.append('create')
            clusters.append(cluster)

        changes = [{'action': 'Inst', 'package': package, 'version': version} for package in packages]
        with (patch.object(source, 'scan', return_value={'pgdg': repository}),
              patch.object(source, 'debian_codename', return_value='trixie'),
              patch.object(engine, 'installed', side_effect=lambda: dict(installed)),
              patch.object(engine, 'postgres_clusters', side_effect=lambda: list(clusters)),
              patch.object(engine, 'versions', return_value={'pgdg': version}),
              patch.object(engine, 'source_plan', return_value={'values': {}}),
              patch.object(source, 'write_source', side_effect=activate),
              patch.object(engine, 'update_indexes', side_effect=lambda: events.append('indexes')),
              patch.object(engine, 'simulate', return_value=changes),
              patch.object(engine, 'check_downloads'),
              patch.object(engine, 'execute_package', side_effect=install),
              patch.object(database_instances, 'validate_new_instance', return_value=requested),
              patch.object(database_instances, 'create_named_instance', side_effect=create)):
            plan = engine.plan('postgresql', name, 'create-instance', requested)
            self.assertIsNone(plan['plan']['packages'])
            receipt = engine.queue('postgresql', name, 'create-instance', 'instance-create', True,
                                   plan['digest'], requested)
            self.assertEqual(engine.queue('postgresql', name, 'create-instance', 'instance-create', True,
                                          plan['digest'], requested), receipt)
            data = engine.catalog().data
            engine.perform_postgres(data['operations'][0], data)
            self.assertEqual(engine.catalog().data['operations'][0]['state'], 'completed')
        self.assertEqual(events, ['activate', 'indexes', 'install', 'create'])

    def test_protected_major_cannot_switch_source(self):
        repos = {'pgdg': {'id': 'pgdg', 'name': 'PostgreSQL PGDG', 'suite': 'trixie-pgdg',
                         'active': True, 'uri': 'https://apt.postgresql.org/pub/repos/apt'}}
        with (patch.object(source, 'scan', return_value=repos),
              patch.object(source, 'debian_codename', return_value='trixie'),
              patch.object(engine, 'installed', return_value={'postgresql-17': '17.12-0+deb13u1'}),
              patch.object(engine, 'postgres_clusters', return_value=[]),
              patch.object(engine, 'cab_postgres_majors', return_value={'17'}),
              patch.object(engine, 'simulate') as simulate):
            for action in ('switch-source', 'downgrade-source'):
                with self.assertRaisesRegex(engine.AptError, 'apt-postgresql-used-by-cab'):
                    engine.postgres_plan('postgresql-17--pgdg', action, {})
        simulate.assert_not_called()

    def test_postgresql_removal_preserves_clients_and_protects_the_cab_cluster(self):
        from django.conf import settings
        from cab_platform import database_instances
        repos = {'debian': {'id': 'debian', 'name': 'Debian', 'suite': 'trixie', 'active': True}}
        local = {'postgresql-17': '17.12-0+deb13u1', 'postgresql-client-17': '17.12-0+deb13u1'}
        removed = [{'action': 'Remv', 'package': 'postgresql-17', 'version': None}]
        with (patch.object(source, 'scan', return_value=repos),
              patch.object(source, 'debian_codename', return_value='trixie'),
              patch.object(engine, 'installed', return_value=local),
              patch.object(engine, 'postgres_clusters', return_value=[]) as clusters,
              patch.object(engine, 'simulate', return_value=removed)):
            plan = engine.postgres_plan('postgresql-17--debian', 'uninstall', {})
            self.assertEqual(plan['targets'], ['postgresql-17'])
            self.assertIn('postgresql-client-17', plan['kept'])
            self.assertNotIn('purge', engine.command_args(plan['action'], plan['targets']))
            clusters.return_value = [{'major': '17', 'name': 'cab', 'port': '5433', 'status': 'down'}]
            with (patch.dict(settings.DATABASES['default'], HOST='127.0.0.1', PORT=5433),
                  patch.object(database_instances, 'configured_listen_addresses', return_value='localhost')):
                with self.assertRaisesRegex(engine.AptError, 'apt-postgresql-used-by-cab'):
                    engine.postgres_plan('postgresql-17--debian', 'uninstall', {})
                generic = {'packages': {'postgresql-17': {'repository': 'debian', 'links': {}}}}
                with self.assertRaisesRegex(engine.AptError, 'apt-postgresql-used-by-cab'):
                    engine.package_plan('postgresql-17', 'uninstall', generic)

    def test_seed_and_first_observation_adopt_codex(self):
        repo = source.source_id(source.OPENAI, 'stable')
        with patch.object(engine, 'installed', return_value={'chatgpt': '1.2'}), \
                patch.object(engine, 'versions', side_effect=lambda name, repos: {repo: '1.2'}
                             if name == 'chatgpt' and repo in repos else {}), \
                patch.object(source, 'scan', return_value={repo: {'id': repo, 'name': 'OpenAI', 'suite': 'stable'}}), \
                patch.object(source, 'index_targets', return_value=[]), \
                patch.object(source, 'public_source', side_effect=lambda row, state: row):
            engine.refresh()
        row, = engine.public_catalog(True)['packages']
        self.assertEqual((row['name'], row['package'], row['local'], row['repository']), ('Codex', 'chatgpt', '1.2', repo))
        self.assertEqual(row['actions'], ['refresh-package', 'uninstall'])
        self.assertNotIn('owned_links', engine.catalog().data['packages']['chatgpt'])

    def test_catalog_update_limits_targets_and_rejects_changed_plan(self):
        data = engine.catalog().data
        repo = data['packages']['chatgpt']['repository']
        with patch.object(engine, 'installed', return_value={'chatgpt': '1.0', 'unmanaged': '1.0'}), \
                patch.object(source, 'scan', return_value={repo: {'uri': source.OPENAI}}), \
                patch.object(engine, 'versions', return_value={repo: '2.0'}), \
                patch.object(engine, 'simulate', return_value=[
                    {'action': 'Inst', 'package': 'dependency', 'version': '2.0'},
                ]) as simulate:
            plan = engine.catalog_update_plan(data)
        simulate.assert_called_once_with('update', ['chatgpt=2.0'])
        self.assertEqual([item['id'] for item in plan['updates']], ['chatgpt'])
        self.assertFalse(engine.newer('1.0', '2.0'))
        receipt = engine.queue('catalog', 'all', 'update', 'batch-update', True, engine.hash_data(plan),
                               {'packages': ['chatgpt']})
        self.assertEqual(engine.receipts(engine.catalog().data, 'package', 'chatgpt'), [receipt])
        record = engine.catalog().data['operations'][0]
        with patch.object(engine, 'catalog_update_plan', return_value={**plan, 'changes': []}), \
                patch.object(engine, 'execute_package') as execute:
            with self.assertRaisesRegex(source.AptError, 'apt-state-changed'):
                engine.perform_catalog_update(record, data)
            execute.assert_not_called()

    def test_refresh_updates_indexes_before_reading_and_keeps_old_data_on_error(self):
        engine.queue('package', 'chatgpt', 'refresh-package', 'manual-refresh', True, None)
        with patch.object(engine, 'update_indexes', side_effect=source.AptError('apt-command-failed')), \
                patch.object(engine, 'refresh') as refresh:
            engine.run_catalog()
        refresh.assert_not_called()
        receipt = engine.catalog().data['operations'][0]
        self.assertEqual((receipt['state'], receipt['error']), ('failed', 'apt-command-failed'))

        calls = []
        engine.queue('package', 'chatgpt', 'refresh-package', 'manual-retry', True, None)
        with patch.object(engine, 'update_indexes', side_effect=lambda: calls.append('indexes')), \
                patch.object(engine, 'refresh', side_effect=lambda: not calls.append('observation')):
            engine.run_catalog()
        self.assertEqual(calls, ['indexes', 'observation'])
        self.assertEqual(engine.catalog().data['operations'][0]['state'], 'completed')

    def test_new_package_requires_real_index_and_explicit_choice(self):
        repositories = {'first': {'name': 'A'}, 'second': {'name': 'B'}}
        with patch.object(source, 'scan', return_value=repositories), patch.object(
                engine, 'versions', side_effect=lambda name, repos: {'first': '2', 'second': '1'}
                if name == 'example' else {'second': '1'} if name == 'linked' else {}):
            with self.assertRaisesRegex(source.AptError, 'apt-package-not-in-active-index'):
                engine.register('Example', 'example', 'missing', {})
            with self.assertRaisesRegex(source.AptError, 'apt-package-repository-required'):
                engine.register('Example', 'example', 'linked', {})
            engine.register('Example', 'example', 'linked', {'example': 'first'})
        self.assertEqual(engine.catalog().data['packages']['example']['links'], {'linked': 'second'})

    def test_edit_metadata_validates_provenance_preserves_receipts_and_refuses_stale_draft(self):
        row = engine.catalog()
        package = row.data['packages']['chatgpt']
        package.update(links={'old-link': 'first'}, owned_links=['old-link'])
        receipts = [{'id': 'earlier', 'state': 'completed'}]
        row.data['operations'] = receipts
        row.data['observation'] = {'installed': {'chatgpt': '1'}, 'candidates': {'chatgpt': '2'}}
        row.save(update_fields=['data'])
        repositories = {'first': {'name': 'A'}, 'second': {'name': 'B'}}
        with patch.object(source, 'scan', return_value=repositories), patch.object(
                engine, 'versions', return_value={'first': '2', 'second': '1'}):
            with self.assertRaisesRegex(source.AptError, 'apt-package-repository-changed'):
                engine.update_metadata('chatgpt', 'Codex bureau', 'new-link', {'chatgpt': 'missing'}, 0)
            engine.update_metadata('chatgpt', 'Codex bureau', 'new-link',
                                   {'chatgpt': 'second', 'new-link': 'first'}, 0)
        data = engine.catalog().data
        self.assertEqual(data['packages']['chatgpt'], {
            'name': 'Codex bureau', 'repository': 'second', 'links': {'new-link': 'first'},
            'owned_links': [], 'metadata_revision': 1,
        })
        self.assertEqual(data['observation']['installed'], {'chatgpt': '1'})
        self.assertEqual(data['operations'], receipts)
        with self.assertRaisesRegex(source.AptError, 'apt-package-metadata-changed'):
            engine.update_metadata('chatgpt', 'Ancien brouillon', '', {}, 0)
        engine.queue('package', 'chatgpt', 'refresh-package', 'refresh', True, None)
        with self.assertRaisesRegex(source.AptError, 'apt-operation-pending'):
            engine.update_metadata('chatgpt', 'Bloqué', 'new-link', {}, 1)

    def test_link_removal_respects_ownership_shared_use_and_solver(self):
        package = {'links': dict.fromkeys(('old', 'shared', 'needed', 'owned'), 'source'),
                   'owned_links': ['shared', 'needed', 'owned']}
        packages = {'primary': package, 'other': {'links': {'shared': 'source'}}}
        local = dict.fromkeys(('primary', 'other', 'old', 'shared', 'needed', 'owned'), '1')
        def simulation(action, targets):
            removed = list(targets)
            if 'needed' in removed:
                removed.append('other')
            return [{'action': 'Remv', 'package': name, 'version': None} for name in removed]
        with patch.object(engine, 'simulate', side_effect=simulation):
            targets, kept = engine.removal_plan('primary', package, packages, local)
        self.assertEqual(targets, ['primary', 'owned'])
        self.assertEqual(kept, {'old': 'already-installed', 'shared': 'shared', 'needed': 'required'})
        self.assertNotIn('autoremove', engine.command_args('uninstall', targets))
        self.assertIn('--install-recommends', engine.command_args('install', ['primary']))

    def test_stale_plan_and_replayed_receipt(self):
        row = engine.catalog()
        package = row.data['packages']['chatgpt']
        package['links'] = {'linked': 'source'}
        row.save(update_fields=['data'])
        candidate = {'action': 'install', 'package': 'chatgpt', 'targets': ['chatgpt=1', 'linked=1'],
                     'origins': {}, 'needs_uri': [], 'before': {'chatgpt': None, 'linked': None},
                     'desired': {'chatgpt': '1', 'linked': '1'}, 'changes': []}
        digest = engine.hash_data(candidate)
        self.assertRaises(source.AptError, engine.queue, 'package', 'chatgpt', 'install', 'one', False, digest)
        receipt = engine.queue('package', 'chatgpt', 'install', 'one', True, digest)
        self.assertEqual(engine.queue('package', 'chatgpt', 'install', 'one', True, digest), receipt)
        row = engine.catalog()
        operation = row.data['operations'][0]
        with patch.object(engine, 'package_plan', return_value={**candidate, 'targets': []}), \
                patch.object(engine, 'execute_package') as execute:
            with self.assertRaisesRegex(source.AptError, 'apt-state-changed'):
                engine.perform_package(operation, row.data)
            execute.assert_not_called()
        with patch.object(engine, 'package_plan', return_value=candidate), \
                patch.object(engine, 'execute_package'), patch.object(engine, 'check_downloads', return_value=True), \
                patch.object(engine, 'installed', return_value={'chatgpt': '1', 'linked': '1'}):
            engine.perform_package(operation, row.data)
        self.assertEqual(engine.catalog().data['packages']['chatgpt']['owned_links'], ['linked'])

    @contextmanager
    def package_observation(self, local, *, audit=''):
        def command(argv):
            if argv[0] == '/usr/bin/apt-config':
                return "status='/var/lib/dpkg/status'\n"
            if argv == ['/usr/bin/dpkg', '--audit']:
                return audit
            self.fail(f'Unexpected command: {argv}')

        with tempfile.TemporaryDirectory() as name:
            state = Path(name)
            for lock in ('lock-frontend', 'lock'):
                (state / lock).touch()
            with patch.object(engine, 'DPKG_STATE', state, create=True), \
                    patch.object(source, 'run', side_effect=command), \
                    patch.object(source, 'scan', return_value={}), \
                    patch.object(source, 'index_targets', return_value=[]), \
                    patch.object(engine, 'installed', return_value=local), \
                    patch.object(engine, 'versions', return_value={}):
                yield

    def test_interrupted_install_requires_full_plan_and_never_replays(self):
        row = engine.catalog()
        row.data['packages']['chatgpt']['links'] = {'linked': 'source'}
        row.save(update_fields=['data'])
        desired = {'chatgpt': '2', 'linked': '1'}
        candidate = {'action': 'install', 'targets': ['chatgpt=2', 'linked=1'], 'desired': desired,
                     'before': {'linked': None}, 'origins': {}, 'needs_uri': [],
                     'changes': [{'action': 'Inst', 'package': 'recommended', 'version': '3'}]}
        digest = engine.hash_data(candidate)
        expected = {**desired, 'recommended': '3'}
        engine.queue('package', 'chatgpt', 'install', 'original', True, digest)

        def interrupted(_):
            receipt = engine.catalog().data['operations'][0]
            self.assertEqual((receipt['state'], receipt.get('expected_installed')), ('running', expected))
            raise source.AptError('apt-command-failed')

        with self.package_observation(desired), patch.object(engine, 'package_plan', return_value=candidate), \
                patch.object(engine, 'check_downloads', return_value=True), \
                patch.object(engine, 'execute_package', side_effect=interrupted) as execute:
            engine.cycle()
            self.assertEqual(execute.call_count, 1)

        def assert_protected():
            duplicate = engine.queue('package', 'chatgpt', 'install', 'original', True, digest)
            self.assertEqual(duplicate['state'], 'unknown')
            self.assertTrue(engine.public_catalog(True)['busy'])
            with self.assertRaisesRegex(source.AptError, 'apt-operation-pending'):
                engine.queue('source', 'fixture-source', 'refresh', 'next', True, 'digest')

        assert_protected()
        with self.package_observation(expected, audit='unpacked dependency'):
            engine.refresh()
        assert_protected()
        with self.package_observation(expected), patch.object(engine.fcntl, 'lockf', side_effect=BlockingIOError):
            engine.refresh()
        assert_protected()
        with self.package_observation(expected):
            engine.refresh()
            engine.refresh()
        receipt = engine.queue('package', 'chatgpt', 'install', 'original', True, digest)
        self.assertEqual(receipt['state'], 'completed')
        row = engine.catalog()
        self.assertEqual(row.data['operations'][0]['resolution'], 'observed')
        self.assertNotIn('owned_links', row.data['packages']['chatgpt'])
        self.assertEqual(engine.queue('source', 'fixture-source', 'refresh', 'next', True, 'digest')['state'],
                         'pending')

    def test_interrupted_removal_respects_worker_lock_and_observed_absence(self):
        row = engine.catalog()
        row.data['packages']['chatgpt']['owned_links'] = ['linked', 'retained']
        row.save(update_fields=['data'])
        engine.queue('package', 'chatgpt', 'uninstall', 'original', True, 'digest')
        engine.progress('original', 'running', expected_installed={'chatgpt': None, 'linked': None})
        competing = connection.copy()
        self.addCleanup(competing.close)
        try:
            with competing.cursor() as cursor, self.package_observation({}):
                cursor.execute('SELECT pg_advisory_lock(%s)', [engine.WORKER_LOCK])
                engine.cycle()
                self.assertEqual(engine.catalog().data['operations'][0]['state'], 'running')
        finally:
            competing.close()
        with self.package_observation({'linked': '1'}):
            engine.cycle()
        self.assertEqual(engine.catalog().data['operations'][0]['state'], 'unknown')
        with self.package_observation({}):
            engine.refresh()
        row = engine.catalog()
        self.assertEqual(row.data['operations'][0]['state'], 'completed')
        self.assertEqual(row.data['packages']['chatgpt']['owned_links'], ['retained'])

    def test_legacy_and_repository_receipts_remain_protected(self):
        for kind, name, action in [('package', 'chatgpt', 'update'), ('source', 'fixture-source', 'activate')]:
            with self.subTest(kind=kind):
                row = engine.catalog()
                row.data['operations'] = []
                row.save(update_fields=['data'])
                engine.queue(kind, name, action, 'original', True, 'legacy')
                engine.progress('original', 'running')
                with self.package_observation({'chatgpt': '2'}):
                    engine.cycle()
                    engine.refresh()
                state = engine.queue(kind, name, action, 'original', True, 'legacy')['state']
                self.assertEqual(state, 'unknown')
                with self.assertRaisesRegex(source.AptError, 'apt-operation-pending'):
                    engine.queue('package', 'chatgpt', 'refresh-package', 'next', True, None)

    def test_source_scan_and_targeted_deactivation_preserve_other_suite(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            directory = root / 'sources.list.d'
            directory.mkdir()
            path = directory / 'existing.sources'
            path.write_text('Types: deb\nURIs: https://example.org/deb\nSuites: trixie trixie-updates\n'
                            'Components: main\nSigned-By: /usr/share/keyrings/debian-archive-keyring.gpg\n')
            repos = source.scan(root)
            primary = source.source_id('https://example.org/deb', 'trixie')
            updates = source.source_id('https://example.org/deb', 'trixie-updates')
            source.write_source('deactivate', repos[primary], {}, root=root)
            new = source.scan(root)
            self.assertFalse(new[primary]['active'])
            self.assertTrue(new[updates]['active'])
            self.assertEqual(new[primary]['signed_by'], new[updates]['signed_by'])

    def test_locked_dpkg_plan_hook_refuses_unapproved_removal(self):
        with tempfile.TemporaryDirectory() as name:
            expected = Path(name) / 'approved.json'
            expected.write_text(json.dumps([['Remv', 'primary', None]]), encoding='utf-8')
            argv = ['/usr/bin/python3', '-I', '-c', engine.PLAN_HOOK, str(expected)]
            packet = 'VERSION 2\nSome::Setting=1\n\nprimary 1 > - **REMOVE**\n'
            self.assertEqual(subprocess.run(argv, input=packet, text=True, check=False).returncode, 0)
            packet += 'other 1 > - **REMOVE**\n'
            self.assertEqual(subprocess.run(argv, input=packet, text=True, check=False).returncode, 1)

    def test_isolated_signed_index_and_key_metadata(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            root.chmod(0o755)
            keys = root / 'keygen'
            keys.mkdir(mode=0o700)
            gpg = [source.GPG, '--batch', '--homedir', str(keys)]
            source.run([*gpg, '--pinentry-mode', 'loopback', '--passphrase', '', '--quick-generate-key',
                        'CAB APT qualification', 'ed25519', 'sign', '1d'], timeout=30)
            key = root / 'repository.asc'
            public = source.run([*gpg, '--armor', '--export']).encode()
            key.write_bytes(public)
            key.chmod(0o644)
            metadata, = source.key_details(public)
            self.assertTrue(metadata['usable'])
            self.assertIsNotNone(metadata['expires'])
            repository = root / 'repo'
            repository.mkdir()
            entries = []
            for package, extra in (('cab-test-apt', 'Recommends: cab-test-recommended\n'),
                                   ('cab-test-recommended', '')):
                target = root / package / 'DEBIAN'
                target.mkdir(parents=True)
                target.chmod(0o755)
                target.parent.chmod(0o755)
                control = (f'Package: {package}\nVersion: 1.0\nArchitecture: all\n'
                           'Maintainer: CAB Tests <cab@example.org>\nDescription: APT fixture\n' + extra)
                (target / 'control').write_text(control, encoding='utf-8')
                artifact = repository / (package + '.deb')
                built = subprocess.run(
                    ['/usr/bin/dpkg-deb', '--root-owner-group', '--build', str(target.parent), str(artifact)],
                    capture_output=True, text=True, timeout=15, check=False,
                )
                self.assertEqual(built.returncode, 0, built.stdout + built.stderr)
                content = artifact.read_bytes()
                entries.append(control + f'Filename: ./{artifact.name}\nSize: {len(content)}\n'
                               f'SHA256: {hashlib.sha256(content).hexdigest()}\n')
            index = ('\n'.join(entries) + '\n').encode()
            (repository / 'Packages').write_bytes(index)
            release = repository / 'Release'
            release.write_text('Origin: CAB test\nSHA256:\n ' + hashlib.sha256(index).hexdigest()
                               + f' {len(index)} Packages\n')
            source.run([*gpg, '--clearsign', '--output', str(repository / 'InRelease'), str(release)])
            definition = source.source_text({'name': 'CAB test', 'uri': repository.as_uri(), 'suite': '/',
                                             'components': '', 'architectures': ''}, str(key))
            source.validate_index(definition)
            lists = root / 'lists'
            lists.mkdir()
            config = root / 'apt.conf'
            config.write_text('Dir::Etc::parts "-";\nDir::Etc::main "-";\n')
            sources = root / 'fixture.sources'
            sources.write_text(definition, encoding='utf-8')
            status = root / 'status'
            status.touch()
            options = ['-o', f'Dir::Etc::sourcelist={sources}', '-o', 'Dir::Etc::sourceparts=-',
                       '-o', f'Dir::State::lists={lists}', '-o', f'Dir::State::status={status}',
                       '-o', f'Dir::Cache={root}', '-o', 'APT::Install-Recommends=false']
            source.run([source.GET, *options, 'update'], config=config)
            fixture = subprocess.run(
                [source.GET, *options, '-s', *engine.command_args('install', ['cab-test-apt'])],
                env={'APT_CONFIG': str(config), 'PATH': '/usr/bin:/bin', 'LC_ALL': 'C.UTF-8'},
                capture_output=True, text=True, timeout=25, check=False,
            )
            self.assertEqual(fixture.returncode, 0, fixture.stdout + fixture.stderr)
            plan = fixture.stdout
            self.assertIn('Inst cab-test-apt ', plan)
            self.assertIn('Inst cab-test-recommended ', plan)
            self.assertRaises(source.AptError, source.validate_index,
                              definition.replace(str(key), str(root / 'missing.gpg')))

    def test_flatpak_removal_declares_required_integration_without_autoremove(self):
        changes = [{'action': 'Remv', 'package': name, 'version': None}
                   for name in ('flatpak', 'gnome-software-plugin-flatpak')]
        with patch.object(engine, 'installed', return_value={'flatpak': '1', 'bubblewrap': '1'}), \
                patch.object(engine.flatpak, 'engine_state', return_value=('active', {})), \
                patch.object(engine.flatpak, 'command', return_value='org.example.App\n'), \
                patch.object(engine, 'simulate', return_value=changes) as simulate:
            plan = engine.flatpak_engine_plan('uninstall', engine.catalog().data)
            simulate.assert_called_once_with('uninstall', ['flatpak'])
            self.assertEqual(plan['integrations'], ['gnome-software-plugin-flatpak'])
            self.assertEqual(plan['applications'], ['org.example.App'])
            self.assertEqual(plan['targets'], ['flatpak'])
            self.assertIn('APT::Get::AutomaticRemove=false', engine.command_args('uninstall', ['flatpak']))
            simulate.return_value = [*changes, {'action': 'Remv', 'package': 'unrelated', 'version': None}]
            with self.assertRaisesRegex(engine.AptError, 'apt-package-removal-outside-plan'):
                engine.flatpak_engine_plan('uninstall', engine.catalog().data)



class AptRepositorySuiteTests(unittest.TestCase):
    def test_predefined_sources_follow_supported_debian_release(self):
        for codename, expected in {
            'trixie': {
                'MongoDB 9.0': 'trixie/mongodb-org/9.0',
                'Proxmox VE': 'trixie',
                'Microsoft Packages (.NET, PowerShell)': 'trixie',
                'GitLab CE': 'trixie',
                'GitLab EE': 'trixie',
                'MariaDB Community 11.8': 'trixie',
            },
            'forky': {},
        }.items():
            with self.subTest(codename=codename), patch.object(source.platform, 'machine', return_value='x86_64'):
                common = {
                    'Debian': codename, 'Debian Updates': f'{codename}-updates',
                    'Debian Backports': f'{codename}-backports', 'Debian Security': f'{codename}-security',
                    'Tailscale': codename, 'Debian Multimedia': codename, 'PostgreSQL PGDG': f'{codename}-pgdg',
                    'GitLab Runner': codename, 'Kubernetes 1.38': '/', 'Caddy': 'any-version',
                    'Claude Code': 'stable',
                }
                seeds = {row[0]: row[2] for row in source.predefined_sources(codename)}
                for label, suite in (common | expected).items():
                    self.assertEqual(seeds[label], suite)
                self.assertNotIn('Webmin', seeds)
                for label in ('MongoDB 9.0', 'Proxmox VE', 'Microsoft Packages (.NET, PowerShell)',
                              'GitLab CE', 'GitLab EE', 'MariaDB Community 11.8'):
                    self.assertEqual(label in seeds, label in expected)

    def test_mongodb_server_is_seeded_only_for_published_architecture(self):
        with patch.object(source.platform, 'machine', return_value='aarch64'):
            arm = source.predefined_sources('trixie')
        self.assertNotIn('MongoDB 9.0', {row[0] for row in arm})
        with patch.object(source.platform, 'machine', return_value='x86_64'):
            amd = source.predefined_sources('trixie')
        mongo, = (row for row in amd if row[0] == 'MongoDB 9.0')
        self.assertEqual(mongo[4], 'amd64')

    def test_nodesource_seeds_only_the_maintained_branches_from_debian_13(self):
        for codename, version, machine, expected_arch in (
            ('trixie', '13', 'x86_64', 'amd64'), ('forky', '', 'aarch64', 'arm64'),
            (None, '15', 'x86_64', 'amd64'), (None, '12', 'x86_64', None),
        ):
            with self.subTest(codename=codename, version=version), \
                    patch.object(source.platform, 'machine', return_value=machine):
                rows = [row for row in source.predefined_sources(codename, version)
                        if row[1].startswith(source.NODESOURCE + '/')]
                expected = [('NodeSource 22.x', 'nodistro', expected_arch),
                            ('NodeSource 24.x', 'nodistro', expected_arch),
                            ('NodeSource 26.x', 'nodistro', expected_arch)] if expected_arch else []
                self.assertEqual([(row[0], row[2], row[4]) for row in rows], expected)

    def test_debian_identity_requires_a_supported_debian_codename(self):
        for identity, expected in (
            ({'ID': 'debian', 'VERSION_CODENAME': 'forky'}, 'forky'),
            ({'ID': 'debian', 'VERSION_CODENAME': 'trixie'}, 'trixie'),
            ({'ID': 'debian', 'VERSION_CODENAME': 'bookworm'}, None),
            ({'ID': 'ubuntu', 'VERSION_CODENAME': 'trixie'}, None),
        ):
            with self.subTest(identity=identity), patch.object(
                    source.platform, 'freedesktop_os_release', return_value=identity):
                self.assertEqual(source.debian_codename(), expected)

    def test_table_hides_other_releases_and_preserves_local_sources_and_provenance(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            sources = root / 'sources.list'
            original = (
                'deb https://deb.debian.org/debian trixie main\n'
                'deb http://deb.debian.org/debian forky main\n'
                'deb https://repo.mongodb.org/apt/debian bookworm/mongodb-org/8.0 main\n'
                'deb https://download.webmin.com/download/repository sarge contrib\n'
                'deb https://packages.microsoft.com/debian/13/prod trixie main\n'
                f'deb {source.KUBERNETES_PUBLIC} /\n'
                'deb https://deb.nodesource.com/node_24.x nodistro main\n'
                'deb https://deb.mariadb.org/11.8/debian trixie main\n'
            )
            sources.write_text(original)
            scan = source.scan
            trixie_id = source.source_id('https://deb.debian.org/debian', 'trixie')
            forky_id = source.source_id('http://deb.debian.org/debian', 'forky')
            for codename, expected, hidden in (
                ('trixie', trixie_id, forky_id), ('forky', forky_id, trixie_id),
            ):
                with (
                    self.subTest(codename=codename),
                    patch.object(source, 'debian_codename', return_value=codename),
                    patch.object(source, 'scan', side_effect=lambda: scan(root)),
                    patch.object(source, 'installed_keys', return_value=[]),
                ):
                    observed = [source.public_source(row, {}) for row in source.scan().values()]
                    data = {'packages': {'example': {'name': 'Example', 'repository': hidden}},
                            'observation': {'repositories': observed}}
                    with patch.object(engine, 'catalog', return_value=SimpleNamespace(data=data)):
                        table = engine.public_catalog(False)
                    rows = {row['id']: row for row in table['repositories']}
                    self.assertTrue(rows[expected]['active'])
                    self.assertEqual(rows[expected]['name'], 'Debian')
                    self.assertEqual(sum(row['name'] == 'Debian' for row in rows.values()), 1)
                    kubernetes = [row for row in rows.values() if row['name'] == 'Kubernetes 1.38']
                    self.assertEqual(len(kubernetes), 1)
                    self.assertEqual(kubernetes[0]['uri'], source.KUBERNETES_PUBLIC)
                    self.assertTrue(kubernetes[0]['active'])
                    node24 = source.source_id('https://deb.nodesource.com/node_24.x', 'nodistro')
                    self.assertTrue(rows[node24]['active'])
                    self.assertEqual(rows[node24]['name'], 'NodeSource 24.x')
                    mariadb = source.source_id('https://deb.mariadb.org/11.8/debian', 'trixie')
                    rows_maria = [row for row in rows.values() if row['name'] == 'MariaDB Community 11.8']
                    self.assertEqual([row['id'] for row in rows_maria], [mariadb] if codename == 'trixie' else [])
                    self.assertNotIn(hidden, rows)
                    self.assertNotIn('sarge', {row['suite'] for row in rows.values()})
                    self.assertFalse(any(row['suite'].startswith('bookworm/') for row in rows.values()))
                    self.assertEqual(table['packages'][0]['repository'], hidden)
                    self.assertTrue(table['packages'][0]['repository_name'])
                    self.assertIn(hidden, source.scan())
                    self.assertEqual(sources.read_text(), original)

    def test_cached_rows_from_other_release_are_hidden_when_local_scan_fails(self):
        observed = [
            {'id': 'old', 'name': 'Debian', 'uri': 'http://deb.debian.org/debian', 'suite': 'trixie'},
            {'id': 'webmin', 'name': 'Webmin', 'uri': 'http://download.webmin.com/download/repository', 'suite': 'sarge'},
            {'id': 'current', 'name': 'GitLab Runner',
             'uri': 'https://packages.gitlab.com/runner/gitlab-runner/debian', 'suite': 'forky'},
            {'id': 'independent', 'name': 'Example', 'uri': 'https://example.org/debian', 'suite': 'stable'},
        ]
        with patch.object(source, 'debian_codename', return_value='forky'), \
                patch.object(source, 'scan', side_effect=OSError):
            rows = source.catalogue_repositories(observed)
        self.assertEqual({row['id'] for row in rows}, {'current', 'independent'})
