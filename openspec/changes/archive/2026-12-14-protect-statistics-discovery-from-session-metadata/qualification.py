"""Recette PostgreSQL et Electric de l’inventaire et des rapports statistiques."""

from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request

ROOT = Path(__file__).absolute().parents[1]
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.apps import apps
from django.conf import settings
from django.db import connection

RECIPE = ROOT / 'openspec/changes/archive/2026-12-13-support-ted-stateful-deployments/qualification.py'
spec = importlib.util.spec_from_file_location('statistics_fixture', RECIPE)
fixture_module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(fixture_module)


class StatisticsDiscovery(unittest.TestCase):
    def test_inventory_reports_and_live_lot(self):
        project_path = fixture.path / 'project'
        project_path.mkdir()
        git_env = {**os.environ, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null'}
        subprocess.run(['/usr/bin/git', '-C', str(project_path), 'init', '--template='],
                       env=git_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        project = models.Project.objects.create(id='a' * 64, identifier='project-statistics',
                                                root=str(project_path), owner_uid=os.geteuid())

        slugs = {'coded-change': 'C08 — Avec lot', 'plain-change': 'Sans code de lot'}
        tasks = b'# Taches\n\n- [x] Valider une action\n- [ ] Suite\n'
        archives = {}
        for slug, title in slugs.items():
            archive = project_path / 'openspec/changes/archive' / ('2026-12-14-' + slug)
            archive.mkdir(parents=True)
            (archive / 'proposal.md').write_text('# ' + title + '\n', encoding='utf-8')
            (archive / 'tasks.md').write_bytes(tasks)
            archives[slug] = archive

        def observation(change):
            return {**monitor.observe_tasks(change), 'future_session_metadata': 'hors modèle Change'}

        token = statistics.STAGE_DOCUMENTS.set(False)
        try:
            with patch.object(statistics, 'observe_tasks', side_effect=observation):
                receipt = statistics.sync(project, request_id='statistics-lot-fixture', generate=slugs)
        finally:
            statistics.STAGE_DOCUMENTS.reset(token)

        self.assertEqual(receipt['state'], 'COMPLETED')
        self.assertEqual(receipt['result']['reports'], 2)
        global_report = project_path / 'STATISTICS.md'
        self.assertEqual(sha256(global_report.read_bytes()).hexdigest(), receipt['result']['global_sha256'])
        for slug, archive in archives.items():
            with self.subTest(change=slug):
                change = models.Change.objects.get(project=project, identifier=slug)
                self.assertEqual(change.source_path, str((archive / 'tasks.md').relative_to(project_path)))
                self.assertEqual((change.tasks_done, change.tasks_total), (1, 2))
                self.assertEqual(change.tasks_sha256, sha256(tasks).hexdigest())
                self.assertIn(slug, (archive / 'STATISTICS.md').read_text(encoding='utf-8'))
                self.assertIn(slug, global_report.read_text(encoding='utf-8'))
        coded = models.Change.objects.get(project=project, identifier='coded-change')
        plain = models.Change.objects.get(project=project, identifier='plain-change')
        self.assertEqual(monitor.observe_tasks(coded)['lot_code'], 'C08')
        self.assertIsNone(monitor.observe_tasks(plain)['lot_code'])
        self.check_lot_projection(project, coded)

    def check_lot_projection(self, project, change):
        actor = models.Actor.objects.create(id='fixture', agent='codex', uid=os.geteuid(),
                                            token_hash='fixture')
        session = models.CodingSession.objects.create(id='b' * 64, project=project, native_id='fixture',
                                                      agent='codex', uid=os.geteuid())
        run = models.Run.objects.create(project=project, actor=actor, run_id='fixture-run', session_id='fixture',
                                        mode='direct', change=change.identifier, change_record=change,
                                        coding_session=session)
        row = models.SessionProjection.objects.create(binding=run, project_id=project.pk, run_id=run.run_id,
                                                       session_id=run.session_id, mode='direct', state=run.state,
                                                       change=change.identifier, generation=run.generation)
        monitor.store_task_observation(change, monitor.observe_tasks(change))
        row.refresh_from_db()
        session.refresh_from_db()
        self.assertEqual(row.lot_code, 'C08')
        self.assertEqual(session.lot_codes, {run.run_id: 'C08'})

        fixture.sql('ALTER TABLE cab_core_sessionprojection REPLICA IDENTITY FULL; '
                    'ALTER PUBLICATION electric_publication_default ADD TABLE cab_core_sessionprojection')
        with fixture.electric() as (origin, secret):
            url = origin + '/v1/shape?offset=-1&table=cab_core_sessionprojection&secret=' + secret
            deadline = time.monotonic() + 12
            while True:
                try:
                    with urllib.request.urlopen(url, timeout=3) as response:
                        rows = json.load(response)
                    break
                except urllib.error.HTTPError as error:
                    if error.code != 503 or time.monotonic() >= deadline:
                        raise
                    time.sleep(0.1)
            self.assertTrue(any(event.get('value', {}).get('lot_code') == 'C08' for event in rows))


def main():
    global fixture, models, monitor, statistics
    with tempfile.TemporaryDirectory(prefix='sgs-lot-') as name:
        fixture = fixture_module.Fixture(Path(name))
        with fixture.postgres():
            settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale',
                               USE_TZ=True, DATABASES={'default': {
                                   'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres',
                                   'HOST': name, 'PORT': fixture.pg_port,
                               }})
            django.setup()
            from cab_platform.core import models, monitor, statistics_service as statistics

            try:
                with connection.schema_editor() as editor:
                    for model in apps.get_app_config('cab_core').get_models():
                        editor.create_model(model)
                unittest.main()
            finally:
                connection.close()


if __name__ == '__main__':
    main()
