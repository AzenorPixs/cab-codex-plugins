
import sys, os, tempfile, subprocess, hashlib, json
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
root_source=Path.cwd()
sys.path[:0] = [str(root_source/'src'),'/usr/lib/cab/python-vendor']
binary='/home/devops/.local/npm/bin/openspec'
active=root_source/'openspec/changes/preserve-attested-cicdf-changelog-on-restart'
env_openspec={**os.environ,'OPENSPEC_TELEMETRY':'0'}
if active.is_dir():
    subprocess.run([binary,'validate',active.name,'--strict'],cwd=root_source,env=env_openspec,check=True)
else:
    result=subprocess.run([binary,'validate','publication-cycle','--type','spec','--strict','--json'],
                          cwd=root_source,env=env_openspec,capture_output=True,text=True)
    spec,=json.loads(result.stdout)['items']
    assert spec['id']=='publication-cycle' and all(i['level']=='WARNING' for i in spec['issues'])


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    cluster, socket = root/'pg', root/'s'
    socket.mkdir()
    pg = Path('/usr/lib/postgresql/17/bin')
    subprocess.run([pg/'initdb','-D',cluster,'-A','trust','--no-locale','-E','UTF8'],check=True,capture_output=True)
    subprocess.run([pg/'pg_ctl','-D',cluster,'-l',root/'pg.log','-o',f"-k {socket} -h ''",'-w','start'],check=True,capture_output=True)
    try:
        from django.conf import settings
        settings.configure(SECRET_KEY='recette-fixture', USE_TZ=True,
            INSTALLED_APPS=['django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','cab_platform.core'],
            DATABASES={'default': {'ENGINE':'django.db.backends.postgresql','NAME':'postgres','HOST':str(socket)}},
            DEFAULT_AUTO_FIELD='django.db.models.BigAutoField')
        import django
        django.setup()
        from django.db import connection
        from django.core.management import call_command
        with connection.cursor() as cursor:
            cursor.execute('CREATE ROLE cab_app; CREATE ROLE cab_electric')
        call_command('migrate',interactive=False,verbosity=0)
        from cab_platform.core import commands as c
        from cab_platform.core.models import Actor, Change, CodingSession, EvidenceProducer, Event, FinalizationPlan, GitDelivery, GitSessionIndex, Operation, Project, Run
        from cab_platform import publication_changelog as journal, stage_protocol as stages, session_git, unborn_index_recovery, publication_boundary
        from cab_platform import session_delivery as d, undispatched_delivery_recovery as recovery
        from cab_platform.git_commit_remove import context
        from cab_platform.stage_substeps import phase


        repo, remote = root/'project', root/'forge.git'
        repo.mkdir()
        def git(*args, env=None, cwd=repo):
            return subprocess.check_output(['/usr/bin/git','-C',str(cwd),*args],env=env,stderr=subprocess.PIPE).decode().strip()
        git('init','--initial-branch=main')
        git('init','--bare',str(remote))
        (repo/'source.py').write_text('revision = 0\n')
        (repo/'CHANGELOG.md').write_text('# Historique des versions\n\n')
        git('add','source.py','CHANGELOG.md')
        git('-c','user.name=CAB','-c','user.email=cab@example.invalid','commit','-m','Initialisation')
        head=git('rev-parse','HEAD')
        values={'PROJECT_DEBIAN_PACKAGE':'no','PROJECT_DOCKERED':'no','GIT_USER_NAME':'CAB','GIT_USER_EMAIL':'cab@example.invalid','REMOTE_GITHUB_OWNER':'test',
                'REMOTE_GITHUB_REPOSITORY':'forge','REMOTE_GITHUB_BRANCH':'main'}
        project=Project.objects.create(id='project',identifier='project',root=str(repo),owner_uid=os.getuid(),
                                       owner_gid=os.getgid(),public_metadata={'values':values})
        actor=Actor.objects.create(id='coder',uid=os.getuid(),agent='codex',role='coder',token_hash='1'*64)
        actor.projects.add(project)
        admin=Actor.objects.create(id='system-admin',uid=0,agent='cab',role='admin',token_hash='2'*64)
        collector=Actor.objects.create(id='collector',uid=0,agent='cab',role='collector',token_hash='3'*64)
        producer=EvidenceProducer.objects.create(id='producer',project=project,actor=collector,kinds=['publication'])
        change=Change.objects.create(id='chg',project=project,identifier='example')
        session=CodingSession.objects.create(id='sid',project=project,native_id='fixture',agent='codex',uid=os.getuid())
        run=Run.objects.create(project=project,run_id='fixture-cicdf',session_id='fixture',actor=actor,mode='direct',
            change='example',coding_session=session,change_record=change,cycle_steps=12,stage=11,phase='PUBLICATION',
            mandate={'paths':['source.py'],'mandates':['CAB','CICDF']})
        creator=Run.objects.create(project=project,run_id='creator',session_id='fixture',actor=actor,mode='direct',
            change='example',coding_session=session,change_record=change)
        (repo/'source.py').write_text('revision = 1\n')
        index_dir=repo/'.git'/'cab-session-index'
        index_dir.mkdir(mode=0o700)
        token=hashlib.sha256(b'chg:sid').hexdigest()
        private=str(index_dir/(token+'.index'))
        git_env={**os.environ,'GIT_INDEX_FILE':private}
        git('read-tree',head,env=git_env)
        git('add','source.py',env=git_env)
        keep=git('write-tree',env=git_env)
        keep_ref='refs/cab/session-index/'+token
        git('update-ref',keep_ref,keep)
        git('update-ref','refs/cab/session-base/'+token,head)
        index=GitSessionIndex.objects.create(change=change,session=session,initial_run=creator,state='OPEN',
            index_path=private,base_head=head,keep_ref=keep_ref,keep_oid=keep,origin={'staged_sources':['source.py']})
        revision=c.revision(run)
        def set_attempt(attempt):
            entry={'stage':11,'attempt':attempt,'validated':False,'cab':{'state':'ADMITTED','version':'0.0.1','scope':'project',
                   'reference':f'publication-stage-{attempt}','execution_finished':True,'source_revision':revision}}
            run.configuration={'stage_protocol':{'version':stages.VERSION,'sequence':attempt,'current':entry,'active':{'11':entry}},
                               'cycle_profile':'publication-12-v1','publication_changelog':True}
            run.save(update_fields=['configuration'])
            phase(run,'publication',f'publication-stage-{attempt}','RUNNING')
        set_attempt(15)
        FinalizationPlan.objects.create(run=run,policy={'nature':'delivery','requirements':[
            {'kind':'publication','producer':producer.pk,'artifact_group':'git'}]})
        Operation.objects.create(run=run,request_id='qualification',input_digest='0'*64,state='COMPLETED',
            request={'phase':'test'},receipt={'exit_code':0},source_revision=revision,dispatch_nonce='fixture')
        options,env=context(project)
        signature={'owner':'test','repository':'forge','branch':'main'}
        native_plan={'forges':[{'name':'GITHUB','branch':'main','remote':'','signature':signature}],
                     'debian':False,'docker':False,'env_sha256':'a'*64,'version':'0.0.1'}
        def run_remote(project,forge,owner,group,options,env,*args,timeout=30):
            return d._git(project,options,env,*args,timeout=timeout)
        def start():
            return d.start_delivery(actor,run,'0.0.1',None,complete=True,stage_authorized=True)
        with ExitStack() as stack:
            def mock(name, **kwargs):
                return stack.enter_context(patch(name,**kwargs))
            mock('cab_platform.forge_push.context',return_value=(values,'test','main',str(remote),os.getgid(),options,env))
            mock('cab_platform.forge_push.remote_git',side_effect=run_remote)
            mock('cab_platform.forge_repository.identity',return_value=signature)
            mock('cab_platform.project_metadata.read_metadata',return_value={'state':'ready','values':values})
            mock('cab_platform.project_metadata.synchronize')
            mock('cab_platform.package_versions.require_aligned')
            mock('cab_platform.version_skill.require_versioned')
            mock('cab_platform.version_skill.require_acknowledged')
            mock('cab_platform.session_delivery.require_delivery_runtime')
            mock('cab_platform.session_delivery.version_policy',return_value={'current_version':'0.0.0','numeric_components':3})
            mock('cab_platform.session_delivery.delivery_version_selection',return_value={'previous_version':'0.0.0','policy':3})
            mock('cab_platform.session_delivery.delivery_preflight',side_effect=lambda *args,**kwargs: __import__('copy').deepcopy(native_plan))
            mock('cab_platform.session_delivery.file_operation',return_value={'digest':'a'*64})
            mock('cab_platform.session_delivery.ensure_delivery_producer',return_value=producer.pk)
            def boundary(rr, **kwargs):
                passage=rr.configuration['stage_protocol']['current']
                current=passage['cab'].get('reference', f"publication-stage-{passage['attempt']}")
                if kwargs.get('publication') is None:
                    rr.configuration[publication_boundary.KEY]={'state':'FROZEN','publication_ref':current}
                return {'publication_ref':current}
            mock('cab_platform.publication_boundary.prepare',side_effect=boundary)
            mock('cab_platform.change_stage_metrics.statistics_at_closure',return_value=True)
            mock('cab_platform.stage_protocol.statistics_at_closure',return_value=True)
            mock('cab_platform.core.connectors.lock_worker_binding')
            launcher=mock('cab_platform.session_delivery._launch_delivery')
            mock('cab_platform.session_delivery._publish_delivery')
            mock('cab_platform.session_delivery.attest_delivery')
            mock('cab_platform.ted_host.require_report')
            mock('cab_platform.ted_host.require_reported_sources')
            creator.delete()
            index.refresh_from_db()
            assert index.initial_run_id is None
            Event.objects.create(run=run,kind=unborn_index_recovery.RECEIPT,data={'previous_attempt':14})
            plan=journal.plan(run,'project','0.0.1','0.0.0')
            version,stamp=plan['heading']
            entry_stamp,slug=plan['change']
            changelog=repo/'CHANGELOG.md'
            changelog.write_text(f'# Historique des versions\n\n## {version} - {stamp}\n\n    - {entry_stamp} - {slug}\n        * Recette de reprise.\n')
            git('add','CHANGELOG.md',env=git_env)
            index.keep_oid=git('write-tree',env=git_env)
            git('update-ref',keep_ref,index.keep_oid)
            index.origin={'staged_sources':['source.py','CHANGELOG.md']}
            index.save(update_fields=['keep_oid','origin'])
            plan.update(state='COMPLETED',sha256=journal.validate_index(run,plan))
            run.configuration['stage_protocol']['current']['changelog']=plan
            run.save(update_fields=['configuration'])
            mock('cab_platform.project_git._refresh_status')
            mock('cab_platform.stage_protocol.require_git_publication_stage')
            mock('logging.Logger.error',side_effect=lambda *args,**kwargs: __import__('traceback').print_exc())
            try:
                start()
            except c.Refused as error:
                assert error.code=='session-delivery-worktree-version-unprepared', error.code
            else:
                raise AssertionError('Admission sans préparation')
            assert not GitDelivery.objects.filter(run=run).exists()
            # Reconstitue l'admission de l'ancienne version, puis lance le vrai worker.
            with patch.object(d,'prepared_version_event'):
                start()
            legacy=GitDelivery.objects.get(run=run,version='0.0.1')
            d._delivery_worker(legacy.pk)
            legacy.refresh_from_db()
            assert legacy.state=='FAILED',legacy.state
            assert legacy.steps.get(key='version').receipt=={'error':'session-delivery-worktree-version-unprepared'}
            assert git('rev-parse','HEAD')==head and not git('tag') and not git('ls-remote','--refs',str(remote))
            payload={'project_id':project.pk,'run_id':run.run_id,'delivery_id':legacy.pk}
            def prep(key,paths):
                c.event(run,'package-version-prepared',{'request_id':key,'receipt':{
                    'version':'0.0.1','aligned':True,'updated_paths':paths}})
            def inspect():
                return recovery.dispatch_before_effect(admin,{**payload,'action':'inspect_unstarted_delivery'})
            (repo/'source.py').write_text('revision = 2\n')
            prep('préparation-avec-change',['source.py'])
            assert inspect()['resume_stage']==7
            (repo/'source.py').write_text('revision = 1\n')
            prep('préparation-alignée',[])
            def refused(code):
                try:
                    inspect()
                except c.Refused as error:
                    assert error.code == code, error.code
                else:
                    raise AssertionError(code + ' attendu')
            before=Path(private).read_bytes()
            (repo/'extra.py').write_text('unknown = True\n')
            git('add','extra.py',env=git_env)
            refused('unstarted-delivery-index-divergent')
            Path(private).write_bytes(before)
            (repo/'extra.py').unlink()
            divergent = __import__('copy').deepcopy(native_plan)
            divergent['forges'][0]['remote']=head
            with patch.object(d,'delivery_preflight',return_value=divergent):
                refused('unstarted-delivery-forges-or-configuration-divergent')
            with patch('cab_platform.requested_effects.pending',return_value=True):
                refused('unstarted-delivery-effects-protected')
            run.refresh_from_db()
            expected_attempt=__import__('copy').deepcopy(run.configuration)
            run.configuration['stage_protocol']['current']['cab']['version']='0.0.2'
            run.save(update_fields=['configuration'])
            refused('unstarted-delivery-admission-divergent')
            run.configuration=expected_attempt
            run.save(update_fields=['configuration'])
            old=inspect()
            assert old['resume_stage']==11 and old['reason']=='missing-version-preparation'
            prep('préparation-alignée-confirmée',[])
            auth='Mandat de recette CICDF sur dépôt et forge jetables.'
            try:
                recovery.dispatch_before_effect(admin,{**payload,'action':'reconcile_unstarted_delivery',
                    'request_id':'stale','expected_digest':old['expected_digest'],'authorization':auth})
            except c.Refused as error:
                assert error.code=='unstarted-delivery-preview-stale',error.code
            else:
                raise AssertionError('Aperçu périmé accepté')
            request={**payload,'action':'reconcile_unstarted_delivery','request_id':'repair-version',
                     'expected_digest':inspect()['expected_digest'],'authorization':auth}
            receipt=recovery.dispatch_before_effect(admin,request)
            assert receipt['original_state']=='FAILED' and receipt['delivery_id']==legacy.pk
            assert recovery.dispatch_before_effect(admin,request)==receipt
            run.refresh_from_db()
            previous=run.configuration['stage_protocol']['current']
            current_plan=journal.plan(run,'project','0.0.1','0.0.0')
            assert unborn_index_recovery.reuse_changelog(run,previous,current_plan)['state']=='PENDING'
            data={'project_id':project.pk,'run_id':run.run_id,'request_id':'reopen-publication',
                  'stage':11,'restart':True,'scope':'project','version':'0.0.1',
                  'reservations':{'write_paths':[],'resources':[]},
                  'text':'Réouverture sur le même reçu de recette sans écriture du changelog.'}
            def reopen():
                with patch('cab_platform.stage_reservations.manifest',return_value=data['reservations']):
                    return stages.begin(actor,data)

            original=changelog.read_bytes()
            changelog.write_bytes(original.replace(b'Recette',b'Edition'))
            try:
                reopen()
            except c.Refused as error:
                assert error.code in {'session-git-release-unstaged','unstarted-delivery-changelog-divergent','changelog-publication-divergent'},error.code
            else:
                raise AssertionError('Changelog divergent admis')
            changelog.write_bytes(original)
            run.refresh_from_db()
            assert run.configuration['stage_protocol']['current']['attempt']==15
            reopened=reopen()
            assert reopened['attempt']==16 and reopened['changelog']['state']=='COMPLETED'
            assert reopened['changelog']['sha256']==plan['sha256'] and changelog.read_bytes()==original
            assert reopen()==reopened
            assert reopened['reservations']['write_paths']==[]
            assert session_git.reconciled_archive_owned(run,index,'CHANGELOG.md') is False
            from types import SimpleNamespace
            archive='openspec/changes/archive/2026-01-01-example'
            target=SimpleNamespace(project=project,change_record_id=change.pk,coding_session_id=session.pk,
                                   mandate={'archive_reconciliations':[{'archive_path':archive}]},change='example')
            try:
                session_git.reconciled_archive_owned(target,index,archive+'/tasks.md')
            except c.Refused as error:
                assert error.code=='session-git-archive-provenance-unverified'
            else:
                raise AssertionError('Attribution orpheline admise')
            run.refresh_from_db()
            launcher.side_effect=d._delivery_worker
            start()
            row=GitDelivery.objects.get(run=run,version='0.0.1')
            print('Reçu réadmis :', row.pk, row.state, flush=True)
            assert row.pk==legacy.pk and row.state=='COMPLETED'
            assert GitDelivery.objects.filter(run=run).count()==1
            assert git('ls-remote','--refs',str(remote)).splitlines()==[
                row.commit_oid+'\trefs/heads/main',row.tag_oid+'\trefs/tags/0.0.1']
            assert git('show',row.commit_oid+':source.py')=='revision = 1'
            start()
            assert GitDelivery.objects.filter(run=run).count()==1
            assert git('rev-list','--count','HEAD')=='2'
            print('Même reçu, un commit et un tag publiés une seule fois.',flush=True)
    finally:
        subprocess.run([pg/'pg_ctl','-D',cluster,'-w','-m','fast','stop'],capture_output=True)
