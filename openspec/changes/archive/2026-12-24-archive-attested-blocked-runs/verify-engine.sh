#!/usr/bin/env bash
set -euo pipefail

root=$PWD
pg=/usr/lib/postgresql/17/bin
tmp=$(mktemp -d)
cleanup() {
  if [[ -f "$tmp/data/postmaster.pid" ]]; then "$pg/pg_ctl" -D "$tmp/data" -m fast -w stop >/dev/null; fi
  /usr/bin/python3 -B -c 'from shutil import rmtree; import sys; rmtree(sys.argv[1])' "$tmp"
}
trap cleanup EXIT
"$pg/initdb" -D "$tmp/data" --auth=trust --no-locale --encoding=UTF8 >/dev/null
"$pg/pg_ctl" -D "$tmp/data" -l "$tmp/pg.log" -w start -o "-c listen_addresses= -k $tmp" >/dev/null
"$pg/psql" -X -v ON_ERROR_STOP=1 -h "$tmp" -d postgres \
  -c 'CREATE ROLE cab_app; CREATE ROLE cab_electric;' >/dev/null
cat > "$tmp/blocked_archive_settings.py" <<'PY'
import os
SECRET_KEY = 'isolated-blocked-archive-fixture'
INSTALLED_APPS = ['django.contrib.contenttypes','django.contrib.auth','cab_platform.core']
DATABASES = {'default':{'ENGINE':'django.db.backends.postgresql','NAME':'postgres',
                        'HOST':os.environ['CAB_BLOCKED_ARCHIVE_SOCKET']}}
USE_TZ = True
PY
export CAB_BLOCKED_ARCHIVE_SOCKET=$tmp
export DJANGO_SETTINGS_MODULE=blocked_archive_settings
export PYTHONPATH="$root/src:/usr/lib/cab/python-vendor:$tmp"
export PYTHONDONTWRITEBYTECODE=1
/usr/bin/python3 -B -m django migrate --noinput -v 0
/usr/bin/python3 -B - <<'PY'
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

import django
django.setup()
from django.db import connections
from django.utils import timezone
from cab_platform import git_workspaces
from cab_platform.change_stage_metrics import keys_for
from cab_platform.core import commands as c
from cab_platform.core.models import (
    Actor, Change, ChangeStage, ChangeStageIteration, CodingSession, Event, FinalizationPlan, GitSessionIndex, Operation,
    Project, Run, SessionArchive, SessionProjection,
)
from cab_platform.core.run_lifecycle import archive_session, evaluate


class BlockedArchiveTests(unittest.TestCase):
    def make_run(self, *, private=False):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        root = base / 'repo'
        root.mkdir()
        key = sha256(self._testMethodName.encode()).hexdigest()[:16]
        actor = Actor.objects.create(id=key+'-actor', uid=os.getuid(), agent='codex', token_hash=key)
        project = Project.objects.create(id=key+'-project', root=str(root), owner_uid=os.getuid())
        actor.projects.add(project)
        change = Change.objects.create(id=key+'-change', project=project, identifier='fixture')
        session = CodingSession.objects.create(id=key+'-sid', project=project, native_id='fixture',
                                              agent='codex', uid=os.getuid())
        run = Run.objects.create(project=project, actor=actor, run_id='fixture-run', session_id='fixture',
                                 coding_session=session, change_record=change, change='fixture',
                                 mode='direct', state='BLOCKED', stage=9, cycle_steps=12,
                                 configuration={'cycle_profile':'publication-12-v1'})
        source = root
        receipt = {'branch':'BLOQUÉ','receipt_id':'fixture-closure','terminal_git':None}
        if private:
            def git(*args):
                subprocess.run(['/usr/bin/git','-C',str(root),*args],check=True,capture_output=True)
            git('init','-q')
            git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid',
                'commit','--allow-empty','-qm','Initial fixture')
            source = base/'worktree'
            git('worktree','add','-qb','fixture-private',str(source),'HEAD')
            identity = git_workspaces.identity(run, source)
            self.assertIsNotNone(identity)
            receipt['source'] = {'root':str(source),'identity':identity}
            run.configuration['git_worktree'] = receipt['source']
        path = 'openspec/changes/fixture'
        (source/path).mkdir(parents=True)
        for name, body in [('STATISTICS.md',b'Statistics\n'),('BLOCKERS.md',b'Blocked\n')]:
            (source/path/name).write_bytes(body)
        receipt.update(report=path+'/STATISTICS.md',sha256=sha256(b'Statistics\n').hexdigest(),
                       blockers={'path':path+'/BLOCKERS.md','sha256':sha256(b'Blocked\n').hexdigest()})
        run.review = {'closure':receipt}
        run.save()
        Event.objects.create(project=project,run=run,kind='run-closed',data=receipt)
        now = timezone.now()
        for key in keys_for(run)[:8]:
            stage=ChangeStage.objects.create(change=change,key=key)
            ChangeStageIteration.objects.create(stage=stage,run=run,state='COMPLETED',started_at=now,
                                                ended_at=now,end_reason='agent-validated')
        c.projection(run, refresh_stage_progress=True)
        FinalizationPlan.objects.create(run=run,policy={'nature':'delivery'},digest='fixture')
        index=GitSessionIndex.objects.create(change=change,session=session,initial_run=run,state='PENDING')
        return run, source, index

    def request(self,run):
        evidence=evaluate(run)
        self.assertTrue(evidence['archive_allowed'],evidence)
        return {'project_id':run.project_id,'run_id':run.run_id,'request_id':'archive-fixture',
                'evaluation_digest':evidence['evaluation_digest']}

    def test_archives_private_run_and_preserves_history_on_concurrent_retry(self):
        run,root,index=self.make_run(private=True)
        data=self.request(run)
        barrier=Barrier(2)
        def submit():
            try:
                barrier.wait(timeout=10)
                return archive_session(run.actor,data)
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs=[pool.submit(submit) for _ in range(2)]
            first,second=[job.result(timeout=30) for job in jobs]
        self.assertEqual(first,second)
        self.assertTrue(first['archived'])
        run.refresh_from_db()
        index.refresh_from_db()
        self.assertEqual((run.state,run.stage,index.state),('BLOCKED',9,'PENDING'))
        self.assertEqual(SessionProjection.objects.get(binding=run).stage_progress['completed'],8)
        self.assertTrue((root/run.review['closure']['report']).is_file())
        self.assertEqual(SessionArchive.objects.filter(run=run).count(),1)
        self.assertEqual(evaluate(run)['action'],'archived')
        with self.assertRaisesRegex(c.Refused,'session-archive-receipt-conflict'):
            archive_session(run.actor,{**data,'evaluation_digest':'different'})

    def test_archives_non_worktree_run(self):
        run,_,_=self.make_run()
        self.assertTrue(archive_session(run.actor,self.request(run))['archived'])


    def test_rejects_stale_preview_and_modified_report(self):
        run,root,_=self.make_run()
        data=self.request(run)
        with self.assertRaisesRegex(c.Refused,'closure-evaluation-stale'):
            archive_session(run.actor,{**data,'evaluation_digest':'stale'})
        (root/run.review['closure']['report']).write_text('Changed\n')
        self.assertEqual(evaluate(run)['reasons'],['blocked-archive-documents-divergent'])
        self.assertFalse(SessionArchive.objects.filter(run=run).exists())

    def test_refuses_open_index_and_uncertain_effect(self):
        run,_,index=self.make_run()
        index.state='OPEN'
        index.save(update_fields=['state'])
        self.assertEqual(evaluate(run)['reasons'],['session-archive-index-open'])
        index.state='PENDING'
        index.save(update_fields=['state'])
        operation=Operation.objects.create(run=run,request_id='fixture-unknown',input_digest='fixture',
                                          state='UNKNOWN',source_revision='fixture',dispatch_nonce='fixture')
        self.assertEqual(evaluate(run)['reasons'],['closure-effects-protected'])
        operation.refresh_from_db()
        self.assertEqual(operation.state,'UNKNOWN')
        self.assertFalse(SessionArchive.objects.filter(run=run).exists())


suite=unittest.defaultTestLoader.loadTestsFromTestCase(BlockedArchiveTests)
raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
PY
