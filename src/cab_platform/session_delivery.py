"""Livraison d'une session : version locale et orchestration CAB."""
import base64
from contextlib import nullcontext
import hashlib
import re
from .core.commands import Refused, digest, require
from .forge_settings import file_operation
from .versioning import NUMERIC_VERSION, VersionError, inferred_policy, numeric_parts, parse_policy, timestamp_tag, version_order_key

ASSIGNMENT = re.compile(r'''^([ \t]*PROJECT_VERSION[ \t]*=[ \t]*)(?:("[vV]?[0-9]+(?:\.[0-9]+){0,6}")|('[vV]?[0-9]+(?:\.[0-9]+){0,6}')|([vV]?[0-9]+(?:\.[0-9]+){0,6}))([ \t]*(?:[ \t]\#[^\r\n]*)?)(\r?\n)?$''')
KEY = re.compile(r'^[ \t]*(?:export[ \t]+)?PROJECT_VERSION[ \t]*=')


def mandated_delivery_scope(run):
    """Return the mandatory scope and whether that scope publishes only Git."""
    from .stage_actions import mandates_for

    mandates = {code.upper() for code in mandates_for(run)}
    if 'CICDF' in mandates:
        return 'project', False
    if 'GITF' in mandates:
        return 'project', True
    if 'GIT' in mandates:
        return 'change', True
    return None, False


def git_only_scope(run):
    scope, git_only = mandated_delivery_scope(run)
    return scope if git_only else None


def delivery_behavior(run, scope, policy):
    from .version_skill import rule

    mandated_scope, git_only = mandated_delivery_scope(run)
    if mandated_scope:
        require(scope == mandated_scope, 'session-delivery-scope-conflict', 409)
    if git_only:
        require(not policy.get('post_close_cabu')
                and all(item.get('kind') not in ('installation', 'availability')
                        and item.get('artifact_group') in (None, '', 'git')
                        for item in policy.get('requirements', [])),
                'session-delivery-git-only-artifacts-forbidden', 409)
    preserve = rule(run, policy=policy)['mode'] == 'preserve'
    require(not preserve or git_only, 'session-version-preserved', 409)
    return {'git_only': git_only, 'preserve_version': preserve}


def publication_version(run, version, preserve_version):
    if preserve_version:
        from .version_skill import preserved_version
        current = preserved_version(run) or ''
        require(version in (None, '', current), 'session-version-preserved', 409)
        return current
    version_tuple(version)
    return version


def version_tuple(value):
    from .versioning import canonical_version
    try:canonical_version(value)
    except VersionError as error:raise Refused(str(error),400) from None
    try:return numeric_parts(value)
    except VersionError:raise Refused('session-delivery-version-invalid',400) from None


def delivery_version_order(value):
    version_tuple(value)
    return version_order_key(value)



def version_authority(actor,run):
    """L'orchestrateur choisit en piloté, le codeur choisit en direct."""
    expected=run.mandate.get('orchestrator_id') if run.mode=='piloted' else run.actor_id
    require(actor.active and actor.pk==expected,'session-delivery-version-authority-required',403)
    return expected


def version_policy(run):
    from .project_metadata import read_metadata
    values=read_metadata(run.project.root).get('values',{})
    current=values.get('PROJECT_VERSION','')
    configured=values.get('PROJECT_VERSION_POLICY')
    from .stage_actions import mandates_for
    mandates = mandates_for(run)
    if 'CICDF' in mandates or run.configuration.get('git_worktree') and 'CICD' in mandates:
        from django.db.models import Q
        from .core.models import GitDelivery
        releases = GitDelivery.objects.filter(project=run.project, state='COMPLETED').filter(
            Q(plan__worktree_version=True) | Q(plan__cicdf_prepared_version=True),
        ).values_list('version', flat=True)
        for released in releases:
            if not current or delivery_version_order(released) > delivery_version_order(current):
                current = released
    try:
        components=parse_policy(configured) if configured is not None else inferred_policy(current)
    except VersionError as error:
        raise Refused(str(error),409) from None
    if current:
        require(len(version_tuple(current))==components,'version-policy-mismatch',409)
    return {'current_version':current,'numeric_components':components,'configured':configured is not None,'selected_by':'orchestrator' if run.mode=='piloted' else 'coding-agent','authority':run.mandate.get('orchestrator_id') if run.mode=='piloted' else run.actor_id,'developer_version_overrides':True,'ask_developer_when_missing':False,'prefix':''}


def select_delivery_version(actor,data):
    from django.db import transaction
    from .core import commands as c
    from .core.models import Event,GitDelivery
    from .version_skill import require_versioned
    require(set(data)=={'project_id','run_id','version'},'session-delivery-fields-invalid',400)
    version_tuple(data['version'])
    with transaction.atomic():
        run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
        authority=version_authority(actor,run)
        previous=Event.objects.filter(run=run,kind='delivery-version-selected').order_by('-pk').first()
        if run.cycle_steps==11 and previous and previous.data['version']==data['version']:return previous.data
        c.working(run)
        require_versioned(run, data['version'])
        require(c.no_pending(run) and not GitDelivery.objects.filter(run=run).exists(),'session-delivery-version-selection-protected',409)
        policy=version_policy(run)
        current_version = policy['current_version']
        proposal=None
        if run.cycle_steps == 12:
            from .version_skill import require_acknowledged
            from .stage_reservations import enabled as staged_publication
            require_acknowledged(run)
            proposals=Event.objects.filter(run=run,kind='version-proposed',data__version=data['version'],
                data__coder=run.actor_id,data__policy=policy['numeric_components'],data__generation=run.generation)
            aligned = staged_publication(run) and current_version == data['version']
            if not aligned:
                proposals = proposals.filter(data__current_version=current_version)
            proposal=proposals.order_by('-pk').first()
            require(proposal is not None,'version-coder-proposal-required',409)
            if aligned:
                current_version = proposal.data['current_version']
        require(not policy['configured'] or len(version_tuple(data['version']))==policy['numeric_components'],'version-policy-mismatch',409)
        require(not current_version or delivery_version_order(data['version'])>delivery_version_order(current_version),'session-delivery-version-not-new',409)
        receipt={'version':data['version'],'previous_version':current_version,'authority':authority,'selected_by':policy['selected_by'],'mode':run.mode}
        if proposal:
            receipt.update({'proposal':proposal.pk,'coder':run.actor_id,'policy':policy['numeric_components']})
        if previous and previous.data==receipt:return previous.data
        c.event(run,'delivery-version-selected',receipt)
        return receipt


def delivery_version_selection(actor,run,version):
    if run.mode=='direct':return select_delivery_version(actor,{'project_id':run.project_id,'run_id':run.run_id,'version':version})
    from .core.models import Event
    selected=Event.objects.filter(run=run,kind='delivery-version-selected').order_by('-pk').first()
    require(selected is not None and selected.data.get('version')==version and selected.data.get('authority')==run.mandate.get('orchestrator_id'),'session-delivery-orchestrator-version-required',403)
    return selected.data


def replace_version(raw, version, *, allow_current=False):
    """Remplace seulement PROJECT_VERSION ; les autres octets sont conservés."""
    version_tuple(version)
    try:
        text = raw.decode('utf-8', 'strict')
    except UnicodeError as error:
        raise Refused('session-delivery-version-config-invalid', 409) from error
    lines = text.splitlines(keepends=True)
    matches = [(i, ASSIGNMENT.fullmatch(line)) for i, line in enumerate(lines) if KEY.match(line)]
    require(len(matches) <= 1 and all(match is not None for _, match in matches), 'session-delivery-version-config-invalid', 409)
    old = None
    if matches:
        position, match = matches[0]
        original = next(part for part in match.groups()[1:4] if part is not None)
        old = original.strip('\"\'')
        from .versioning import historical_version
        if allow_current and old == version:
            return raw, old
        old=historical_version(old)
        require(delivery_version_order(version) > delivery_version_order(old), 'session-delivery-version-not-new', 409)
        quote = original[0] if original[0] in ('\"', "'") else ''
        lines[position] = match.group(1) + quote + version + quote + match.group(5) + (match.group(6) or '')
    else:
        if lines and not lines[-1].endswith(('\n','\r')):
            lines[-1] += '\n'
        lines.append('PROJECT_VERSION=' + version + '\n')
    return ''.join(lines).encode('utf-8'), old


def update_version(project, version, expected_digest, *, allow_current=False):
    import os,stat
    from pathlib import Path
    try:
        info=os.stat(Path(project.root)/'project.env',follow_symlinks=False)
        require(stat.S_ISREG(info.st_mode) and info.st_uid==project.owner_uid and info.st_nlink==1,'session-delivery-version-config-invalid',409)
    except OSError as error:
        raise Refused('session-delivery-version-config-invalid',409) from error
    result = file_operation(project, {'op':'env-read'})
    require(result['digest']==expected_digest,'session-delivery-config-changed',409)
    raw = base64.b64decode(result['content'], validate=True)
    new, old = replace_version(raw, version, allow_current=allow_current)
    if new != raw:
        file_operation(project, {'op':'env-write', 'digest':result['digest'], 'content':base64.b64encode(new).decode('ascii')})
    return {'previous':old, 'version':version, 'before_sha256':result['digest'],
            'after_sha256':hashlib.sha256(new).hexdigest(), 'written':new != raw}


def _git(project, options, env, *args, data=None, timeout=30):
    import subprocess
    try:
        result = subprocess.run(['/usr/bin/git','-C',project.root,'-c','core.fsmonitor=false',*args], input=data, cwd='/', env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=timeout, **options)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Refused('session-delivery-result-unknown', 409) from error
    return result


def _head(project, options, env):
    from .git_commit_remove import OID
    branch = _git(project, options, env, 'symbolic-ref','--quiet','HEAD')
    head = _git(project, options, env, 'rev-parse','--verify','HEAD^{commit}')
    require(branch.returncode == 0 and head.returncode == 0, 'session-delivery-head-invalid', 409)
    try:
        ref = branch.stdout.decode('utf-8','strict').strip()
        commit = head.stdout.decode('ascii','strict').strip()
    except UnicodeError as error:
        raise Refused('session-delivery-head-invalid', 409) from error
    require(ref.startswith('refs/heads/') and OID.fullmatch(commit), 'session-delivery-head-invalid', 409)
    return ref, commit


def _changed_paths(project, options, env, base):
    result = _git(project, options, env, 'diff','--cached','--no-ext-diff','--no-textconv','--no-renames','--name-only','-z',base,'--')
    require(result.returncode == 0 and len(result.stdout) <= 4194304, 'session-delivery-index-invalid', 409)
    try:
        return [part.decode('utf-8','strict') for part in result.stdout.split(b'\0') if part]
    except UnicodeError as error:
        raise Refused('session-delivery-index-invalid', 409) from error


def _temp_index(directory, project):
    import os,tempfile
    fd,path=tempfile.mkstemp(prefix='delivery-',suffix='.index',dir=directory)
    try:
        if os.geteuid()==0:
            os.fchown(fd,project.owner_uid,project.owner_gid if project.owner_gid is not None else -1)
    except OSError:
        os.unlink(path)
        raise
    finally:
        os.close(fd)
    return path


def _copy_session_index(source, target, uid):
    import os,stat
    src=os.open(source,os.O_RDONLY|os.O_NOFOLLOW)
    try:
        srcinfo=os.fstat(src)
        require(stat.S_ISREG(srcinfo.st_mode) and srcinfo.st_uid==uid and srcinfo.st_nlink==1 and srcinfo.st_size<=67108864,'session-delivery-index-invalid',409)
        dst=os.open(target,os.O_WRONLY|os.O_TRUNC|os.O_NOFOLLOW)
        try:
            dstinfo=os.fstat(dst)
            require(stat.S_ISREG(dstinfo.st_mode) and dstinfo.st_uid==uid and dstinfo.st_nlink==1,'session-delivery-index-invalid',409)
            with os.fdopen(src,'rb') as source_stream,os.fdopen(dst,'wb') as target_stream:
                src=None;dst=None
                while True:
                    chunk=source_stream.read(1048576)
                    if not chunk:break
                    target_stream.write(chunk)
                after=os.fstat(source_stream.fileno())
                require((srcinfo.st_dev,srcinfo.st_ino,srcinfo.st_size,srcinfo.st_mtime_ns,srcinfo.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'session-delivery-index-changed',409)
        finally:
            if dst is not None:os.close(dst)
    finally:
        if src is not None:os.close(src)


def _gitdir(project, options, env):
    from pathlib import Path
    result=_git(project,options,env,'rev-parse','--absolute-git-dir')
    require(result.returncode==0,'session-delivery-index-invalid',409)
    try:
        path=Path(result.stdout.decode('utf-8','strict').rstrip('\n'))
        require(path.is_absolute() and path.resolve()==path,'session-delivery-index-invalid',409)
        return path
    except UnicodeError as error:
        raise Refused('session-delivery-index-invalid',409) from error


def _hooks_supported(project, options, env, gitdir):
    import os
    require(not any(os.path.lexists(gitdir/name) for name in ('MERGE_HEAD','CHERRY_PICK_HEAD','REVERT_HEAD','rebase-merge','rebase-apply','sequencer','BISECT_START')),'session-delivery-repository-busy',409)
    configured=_git(project,options,env,'config','--local','--get','core.hooksPath')
    require(configured.returncode in (0,1),'session-delivery-hooks-unknown',409)
    require(configured.returncode==1,'session-delivery-hooks-unsupported',409)
    for key in ('commit.gpgsign','tag.gpgsign','tag.forcesignannotated'):
        sign=_git(project,options,env,'config','--local','--bool','--get',key)
        require(sign.returncode in (0,1),'session-delivery-signing-unknown',409)
        require(sign.returncode==1 or sign.stdout.strip()==b'false','session-delivery-signing-unsupported',409)
    from pathlib import Path
    resolved=_git(project,options,env,'rev-parse','--path-format=absolute','--git-path','hooks')
    require(resolved.returncode==0,'session-delivery-hooks-unknown',409)
    try: hooks=Path(resolved.stdout.decode('utf-8','strict').rstrip('\n'))
    except UnicodeError as error: raise Refused('session-delivery-hooks-unknown',409) from error
    require(hooks.is_absolute(),'session-delivery-hooks-unknown',409)
    for name in ('pre-commit','prepare-commit-msg','commit-msg','post-commit','reference-transaction'):
        require(not os.access(hooks/name,os.X_OK),'session-delivery-hooks-unsupported',409)


def _index_digest(path, uid):
    import os,stat
    try:
        fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
        with os.fdopen(fd,'rb') as stream:
            before=os.fstat(stream.fileno())
            require(stat.S_ISREG(before.st_mode) and before.st_uid==uid and before.st_nlink==1 and before.st_size<=67108864,'session-delivery-index-invalid',409)
            fingerprint=hashlib.sha256()
            while True:
                chunk=stream.read(1048576)
                if not chunk:break
                fingerprint.update(chunk)
            after=os.fstat(stream.fileno())
        require((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'session-delivery-index-changed',409)
        return fingerprint.hexdigest()
    except OSError as error:
        raise Refused('session-delivery-index-invalid',409) from error


def managed_statistics_path(path):
    return path=='STATISTICS.md' or path.startswith('openspec/changes/') and path.rsplit('/',1)[-1]=='STATISTICS.md' or bool(re.fullmatch(r'statistics/runs/[a-f0-9]{64}/STATISTICS\.md',path))


def unstaged_code_paths(snapshot):
    return {entry['path'] for entry in snapshot['entries'] if not managed_statistics_path(entry['path']) and (entry['status']=='??' or len(entry['status'])>1 and entry['status'][1]!='.')}


def retired_statistics_snapshots(project,change_id,options,env):
    """Suppression du seul ancien rapport CAB lors d'un archivage."""
    from pathlib import Path
    from .core.models import Change,StatisticsJob
    from .session_git import shared_scope_digest
    change=Change.objects.get(pk=change_id,project=project)
    if not change.local_sources.filter(present=True,archived=True).exists():return []
    path='openspec/changes/'+change.identifier+'/STATISTICS.md'
    if (Path(project.root)/path).exists():return []
    previous=_git(project,options,env,'show',':'+path)
    if previous.returncode!=0:previous=_git(project,options,env,'show','HEAD:'+path)
    if previous.returncode!=0:return []
    sha=hashlib.sha256(previous.stdout).hexdigest()
    if not StatisticsJob.objects.filter(project=project,result__indexed_documents__contains={path:{'state':'COMPLETED','sha256':sha}}).exists():return []
    return [{'path':path,'sha256':None,'removed':True,'entry_digest':shared_scope_digest(project,options,env,[path])}]


def bundled_statistics_changes(project,index):
    """Le lot inclut seulement des archives validées de cette même session."""
    from .core.models import Run,ChangeSource
    from .core.run_lifecycle import archive_state
    from .git_commit_remove import context
    changes={index.change_id}
    if index.initial_run_id is None or index.session_id is None:return changes
    paths=set(index.reservations.filter(active=True).values_list('path',flat=True))
    candidates=Run.objects.filter(project=project,actor_id=index.initial_run.actor_id,coding_session_id=index.session_id,state='CLOSED',finalization_plan__isnull=False).exclude(finalization_plan__receipt={})
    options,env=context(project)
    for run in candidates:
        for source in ChangeSource.objects.filter(change_id=run.change_record_id,change__project=project,archived=True,present=True):
            documents=[source.path+'/proposal.md',source.path+'/tasks.md']
            if not set(documents).issubset(paths):continue
            archive,_=archive_state(run)
            require(archive==source.path,'session-delivery-bundled-archive-divergent',409)
            staged=_git(project,options,{**env,'GIT_INDEX_FILE':index.index_path},'ls-files','--error-unmatch','--',*documents)
            require(staged.returncode==0,'session-delivery-bundled-archive-not-staged',409)
            changes.add(source.change_id)
    return changes


def include_change_statistics(project,index,options,env,own_env):
    """Fige les rapports CAB du change sans absorber une réservation étrangère."""
    from pathlib import Path
    from .core.models import GitFileReservation,StatisticsDocument
    from .core.commands import safe_path
    from .statistics_documents import read_source
    from .git_commit_remove import OID
    reports=[];included=set();changes=bundled_statistics_changes(project,index)
    documents=StatisticsDocument.objects.filter(source__change_id__in=changes,source__present=True,status='ready',manual_override=False).exclude(generated_block_sha='').select_related('source')
    for document in documents:
        path=document.source.path+'/STATISTICS.md'
        if not path.startswith('openspec/changes/') or not managed_statistics_path(path):continue
        if GitFileReservation.objects.filter(project=project,active=True,path=path).exclude(git_index=index).exists():continue
        target=safe_path(Path(project.root),path,exists=False)
        try:raw,info=read_source(Path(project.root),target,64*1024*1024)
        except (OSError,ValueError):continue
        sha=hashlib.sha256(raw).hexdigest()
        if sha!=document.sha256:continue
        from .session_git import shared_scope_digest
        staged=_git(project,options,env,'show',':'+path)
        if staged.returncode==0:require(hashlib.sha256(staged.stdout).hexdigest()==sha,'session-delivery-shared-index-conflict',409)
        entry_digest=shared_scope_digest(project,options,env,[path])
        blob=_git(project,options,env,'hash-object','-w','--stdin',data=raw)
        require(blob.returncode==0,'session-delivery-statistics-unavailable',409)
        oid=blob.stdout.decode('ascii','strict').strip();require(OID.fullmatch(oid),'session-delivery-statistics-unavailable',409)
        mode='100755' if info.st_mode&0o111 else '100644'
        added=_git(project,options,own_env,'update-index','--add','--cacheinfo',mode+','+oid+','+path)
        require(added.returncode==0,'session-delivery-statistics-unavailable',409)
        reports.append({'path':path,'sha256':sha,'entry_digest':entry_digest});included.add(document.source.change_id)
    require((changes-{index.change_id}).issubset(included),'session-delivery-bundled-statistics-unavailable',409)
    for change_id in changes:
        for retired in retired_statistics_snapshots(project,change_id,options,env):
            require(_git(project,options,own_env,'update-index','--force-remove','--',retired['path']).returncode==0,'session-delivery-statistics-unavailable',409)
            reports.append(retired)
    return reports


def require_delivery_runtime():
    try:
        from .project_git import _refresh_status, change_commit_message
    except ImportError as error:
        raise Refused('session-delivery-runtime-incompatible', 409, details={
            'module': 'project_git',
        }) from error
    require(callable(_refresh_status) and callable(change_commit_message),
            'session-delivery-runtime-incompatible', 409)


def check_worktree_publication(project, index, options, env, branch, head, names, without_tag):
    """Accepte une avance qui laisse intact le diff Git qualifié sous NV."""
    from .git_workspaces import KEY, source_project
    from .publication_changelog import PATH
    from .stage_reservations import current

    run = index.initial_run
    isolated = run is not None and source_project(run).root != project.root
    if not isolated or head == index.base_head:
        return isolated, False
    details = {'base': index.base_head, 'target': head}
    require(without_tag, 'git-worktree-requalification-required', details=details)
    worktree = run.configuration[KEY]
    require(worktree['base'] == index.base_head and worktree['target'] == branch,
            'git-worktree-target-divergent', details=details)
    ancestor = _git(project, options, env, 'merge-base', '--is-ancestor', index.base_head, head)
    require(ancestor.returncode == 0, 'git-worktree-target-divergent', details=details)
    paths = sorted(set(names) - {PATH})
    if paths:
        difference = _git(project, options, {**env, 'GIT_LITERAL_PATHSPECS': '1'},
                          'diff', '--quiet', '--no-ext-diff', index.base_head, head, '--', *paths)
        require(difference.returncode == 0, 'git-worktree-requalification-required', details=details)
    if PATH in names:
        journal = current(run).get('changelog', {})
        require(journal.get('state') == 'COMPLETED' and journal.get('history_commit') == head,
                'git-worktree-changelog-base-changed', details=details)
    return isolated, True


def publication_report_options(run):
    from .change_stage_metrics import statistics_at_closure

    deferred = statistics_at_closure(run)
    return {
        'separate_reports': run.configuration.get('cycle_profile') == 'publication-12-v1' and not deferred,
        'include_reports': deferred,
    }


def preflight_commit(project,index,version,reservations,*,complete=False,existing_tag=None,separate_reports=False,include_reports=False,without_tag=False):
    """Vérifications Git en lecture seule avant toute mutation de version."""
    require_delivery_runtime()
    import os,stat
    from pathlib import Path
    from .git_commit_remove import context
    from .session_git import git_snapshot,test_file
    from .git_workspaces import source_project
    if not without_tag:
        version_tuple(version)
    require(index.state=='OPEN' and index.base_head,'session-delivery-index-invalid',409)
    options,env=context(project);gitdir=_gitdir(project,options,env);_hooks_supported(project,options,env,gitdir)
    token=hashlib.sha256((str(index.change_id)+':'+str(index.session_id)).encode()).hexdigest()
    expected=str(gitdir/'cab-session-index'/(token+'.index'))
    require(index.index_path==expected,'session-delivery-index-invalid',409)
    index_digest=_index_digest(expected,project.owner_uid)
    branch,head=_head(project,options,env)
    if not without_tag:
        tag_ref = 'refs/tags/' + version
        tag = _git(project, options, env, 'show-ref', '--verify', '--quiet', tag_ref)
        require(tag.returncode in (0, 1), 'session-delivery-tag-invalid', 409)
        require(tag.returncode == 1 if existing_tag is None else
                _git(project, options, env, 'rev-parse', tag_ref).stdout.decode().strip() == existing_tag,
                'session-delivery-tag-exists', 409)
    reports={}
    if include_reports:
        from .delivery_scope import capture_full, publication_report
        reports['publication_reports']={'snapshot':capture_full(project,index,options,env,head,gitdir,reports_only=True)}
    if complete:
        from .delivery_scope import capture_full
        selected=capture_full(project,index,options,env,head,gitdir,exclude_reports=separate_reports)
        from .archive_publication import require_staged
        require_staged(index, selected['paths'])
        return {'head':head,'branch':branch,'index_digest':index_digest,'paths':selected['paths'],'full':selected,**reports}
    workspace = source_project(index.initial_run) if index.initial_run_id else project
    snap=git_snapshot(workspace,expected)
    dirty=unstaged_code_paths(snap)
    if include_reports:dirty={path for path in dirty if not publication_report(path)}
    require(not (dirty & set(reservations)),'session-delivery-unstaged-session-files',409)
    names=_changed_paths(project,options,{**env,'GIT_INDEX_FILE':expected},index.base_head)
    from .archive_publication import require_staged
    require_staged(index, names)
    require(names and set(names).issubset(set(reservations)),'session-delivery-index-invalid',409)
    require(not any(test_file(path) for path in names),'session-git-test-file-excluded',409)
    if separate_reports:
        from .reports_git import report_path
        names=[path for path in names if not report_path(path)]
        require(names,'session-delivery-empty',409)
    isolated, _ = check_worktree_publication(project, index, options, env, branch, head, names, without_tag)
    staged=_changed_paths(project,options,env,head)
    from .session_git import require_git_writes_staged, shared_entry_matches, shared_index_allowed
    require_git_writes_staged(index)
    system_paths=set((reports.get('publication_reports',{}).get('snapshot') or {}).get('paths',[]))
    require(shared_index_allowed(project,options,env,[path for path in names if not managed_statistics_path(path) and path not in system_paths],staged,index.origin.get('adoption'),index.origin.get('git_write_capture'),
              equivalent=lambda path: (
                  shared_entry_matches(project, options, env, path, index_path=expected)
                  or isolated and shared_entry_matches(project, options, env, path, commit=head))),
            'session-delivery-shared-index-conflict',409)
    unmerged=_git(project,options,env,'ls-files','--unmerged','-z')
    require(unmerged.returncode==0 and not unmerged.stdout,'session-delivery-shared-index-conflict',409)
    require(_index_digest(expected,project.owner_uid)==index_digest,'session-delivery-index-changed',409)
    return {'head':head,'branch':branch,'index_digest':index_digest,'paths':names,**reports}


def include_global_statistics(project,options,env,own_env):
    """Inclut seulement un global indexé et confirmé par le service CAB."""
    from pathlib import Path
    from .core.models import StatisticsJob
    from .statistics_documents import read_source
    from .session_git import shared_scope_digest
    changed=_git(project,options,env,'diff','--cached','--name-only','-z','HEAD','--','STATISTICS.md')
    require(changed.returncode==0,'session-delivery-index-invalid',409)
    if not changed.stdout:return None
    listed=_git(project,options,env,'ls-files','--stage','-z','--','STATISTICS.md')
    require(listed.returncode==0,'session-delivery-index-invalid',409)
    entries=[item for item in listed.stdout.split(b'\0') if item]
    if len(entries)!=1:return None
    header,name=entries[0].split(b'\t',1);fields=header.split()
    from .git_commit_remove import OID
    if name!=b'STATISTICS.md' or len(fields)!=3 or fields[0] not in (b'100644',b'100755') or fields[2]!=b'0':return None
    oid=fields[1].decode('ascii','strict');require(OID.fullmatch(oid),'session-delivery-index-invalid',409)
    blob=_git(project,options,env,'show',':STATISTICS.md');require(blob.returncode==0,'session-delivery-index-invalid',409)
    sha=hashlib.sha256(blob.stdout).hexdigest()
    if not StatisticsJob.objects.filter(project=project,state='COMPLETED',result__global_index__state='COMPLETED',result__global_index__sha256=sha).exists():return None
    try:raw,_=read_source(Path(project.root),Path(project.root)/'STATISTICS.md',64*1024*1024)
    except (OSError,ValueError):return None
    if hashlib.sha256(raw).hexdigest()!=sha:return None
    snapshot=shared_scope_digest(project,options,env,['STATISTICS.md'])
    added=_git(project,options,own_env,'update-index','--add','--cacheinfo',fields[0].decode()+','+oid+',STATISTICS.md')
    require(added.returncode==0,'session-delivery-index-invalid',409)
    return {'sha256':sha,'entry_digest':snapshot}


def prepare_commit(project, index, version, reservations, *, full=None,tag_mode='create',expected_tag='',message='Mise à jour du projet',separate_reports=False,publication_reports=None):
    """Construit le commit et l'index commun temporaire sans déplacer de référence."""
    import os,stat
    from pathlib import Path
    from .git_commit_remove import context
    from .session_git import _index_path,git_snapshot,require_git_writes_staged
    from .package_versions import require_aligned
    from .git_workspaces import source_project
    workspace = source_project(index.initial_run) if index.initial_run_id else project
    if version is not None or tag_mode != 'none':
        version_tuple(version)
        require_aligned(project.root if tag_mode == 'none' and workspace.root != project.root else workspace.root, version)
    require(index.state in ('OPEN','COMMITTING') and index.base_head, 'session-delivery-index-invalid',409)
    options,env=context(project)
    expected=_index_path(project,index,options,env)
    require(index.index_path==expected,'session-delivery-index-invalid',409)
    info=os.lstat(expected)
    require(stat.S_ISREG(info.st_mode) and info.st_uid==project.owner_uid and info.st_nlink==1,'session-delivery-index-invalid',409)
    index_digest=_index_digest(expected,project.owner_uid)
    if full is None:
        require_git_writes_staged(index)
        dirty=unstaged_code_paths(git_snapshot(workspace,expected))
        if publication_reports is not None:
            from .delivery_scope import publication_report
            dirty={path for path in dirty if not publication_report(path)}
        require(not (dirty & set(reservations)),'session-delivery-unstaged-session-files',409)
    gitdir=_gitdir(project,options,env)
    _hooks_supported(project,options,env,gitdir)
    require(tag_mode in ('create','move','none'),'session-delivery-tag-mode-invalid')
    tagref = ''
    if tag_mode != 'none':
        tagref = 'refs/tags/' + version
        tag = _git(project, options, env, 'show-ref', '--verify', '--quiet', tagref)
        require(tag.returncode in (0, 1), 'session-delivery-tag-invalid', 409)
        if tag_mode == 'create':
            require(tag.returncode == 1, 'session-delivery-tag-exists', 409)
        else:
            require(tag.returncode == 0 and _git(project, options, env, 'rev-parse', tagref).stdout.decode().strip() == expected_tag,
                    'session-delivery-tag-changed', 409)
    branch,head=_head(project,options,env)
    source_env={**env,'GIT_INDEX_FILE':expected}
    if full is not None:
        require(head==full['head'] or separate_reports and reports_only_between(project,options,env,full['head'],head),'session-delivery-head-changed',409)
        require(re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}',full['tree']),'session-delivery-index-invalid',409)
        names=full['paths']
    else:
        names=_changed_paths(project,options,source_env,index.base_head)
        require(names and set(names).issubset(set(reservations)),'session-delivery-index-invalid',409)
    if full is None:
        from .session_git import test_file
        require(not any(test_file(path) for path in names),'session-git-test-file-excluded',409)
    report_paths=[]
    if separate_reports and full is None:
        from .reports_git import report_path
        report_paths=[path for path in names if report_path(path)]
        names=[path for path in names if path not in report_paths]
        require(names,'session-delivery-empty',409)
    isolated, late_rebase = ((False, False) if full is not None else
                            check_worktree_publication(project, index, options, env, branch, head, names, tag_mode == 'none'))
    own_index=expected
    temporary=[]
    try:
        if full is not None:
            own_index=_temp_index(os.path.dirname(expected),project);temporary.append(own_index);os.unlink(own_index)
            own_env={**env,'GIT_INDEX_FILE':own_index}
            require(_git(project,options,own_env,'read-tree',full['tree']).returncode==0,
                    'session-delivery-index-invalid',409)
        elif head!=index.base_head:
            own_index=_temp_index(os.path.dirname(expected),project);temporary.append(own_index);os.unlink(own_index)
            own_env={**env,'GIT_INDEX_FILE':own_index}
            read=_git(project,options,own_env,'read-tree',head)
            require(read.returncode==0,'session-delivery-rebase-unavailable',409)
            from .delivery_recovery import entry, rebase_index
            from .publication_changelog import PATH
            journal_rebased = late_rebase and PATH in names
            remaining = [name for name in names if name != PATH] if journal_rebased else names
            if remaining:
                rebase_index(project, options, env, source_env, own_env, index.base_head, head, remaining, version)
            if journal_rebased:
                journal = entry(project, options, source_env, ':', PATH)
                require(journal is not None, 'git-worktree-changelog-base-changed')
                applied = _git(project, options, own_env, 'update-index', '--add', '--cacheinfo',
                               journal['mode'] + ',' + journal['oid'] + ',' + PATH)
                require(applied.returncode == 0, 'session-delivery-rebase-conflict')
        else:
            own_index=_temp_index(os.path.dirname(expected),project);temporary.append(own_index)
            _copy_session_index(expected,own_index,project.owner_uid)
            own_env={**env,'GIT_INDEX_FILE':own_index}
            if report_paths:
                restored=_git(project,options,{**own_env,'GIT_LITERAL_PATHSPECS':'1'},'reset','--quiet',head,'--',*report_paths)
                require(restored.returncode==0,'session-delivery-index-invalid',409)
        if full is not None and head!=full['head']:
            require(_git(project,options,own_env,'read-tree',head).returncode==0,'session-delivery-index-invalid')
            for path in full['paths']:
                row=_git(project,options,env,'ls-tree','-z',full['tree'],'--',path)
                if row.stdout:
                    header,_=row.stdout.rstrip(b'\0').split(b'\t',1);mode,kind,oid=header.decode().split()
                    added=_git(project,options,own_env,'update-index','--add','--cacheinfo',mode+','+oid+','+path)
                else:added=_git(project,options,own_env,'update-index','--force-remove','--',path)
                require(added.returncode==0,'session-delivery-index-invalid')
        if publication_reports is not None:
            from .delivery_scope import capture_full, index_entries, write_entries
            snapshot=capture_full(project,index,options,env,head,gitdir,reports_only=True)
            require(snapshot==publication_reports['snapshot'],'session-delivery-reports-changed',409)
            system_reports=[]
            if snapshot:
                from .session_git import shared_scope_digest
                paths=snapshot['paths']
                report_env={**env,'GIT_INDEX_FILE':own_index}
                report_index=_temp_index(os.path.dirname(expected),project);temporary.append(report_index);os.unlink(report_index)
                report_env['GIT_INDEX_FILE']=report_index
                require(_git(project,options,report_env,'read-tree',snapshot['tree']).returncode==0,'session-delivery-index-invalid',409)
                contents=index_entries(_git,project,options,report_env,set(paths))
                write_entries(_git,project,options,own_env,{p:contents.get(p) for p in paths},len(head))
                system_reports=[{'path':p,'entry_digest':shared_scope_digest(project,options,env,[p])} for p in paths]
        else:
            system_reports=[] if separate_reports else include_change_statistics(project,index,options,env,own_env)
        names=list(dict.fromkeys([*names,*[report['path'] for report in system_reports]]))
        global_statistics=None if separate_reports or publication_reports is not None else include_global_statistics(project,options,env,own_env)
        if global_statistics and 'STATISTICS.md' not in names:names=[*names,'STATISTICS.md']
        from .git_commit_remove import OID
        tree=_git(project,options,own_env,'write-tree')
        require(tree.returncode==0 and OID.fullmatch(tree.stdout.decode('ascii','strict').strip()),'session-delivery-index-invalid',409)
        validate_publication_tree(project,options,own_env,tree.stdout.decode('ascii').strip())
        values=(project.public_metadata or {}).get('values',{})
        name,email=values.get('GIT_USER_NAME',''),values.get('GIT_USER_EMAIL','')
        require(isinstance(name,str) and isinstance(email,str) and name and email and '\n' not in name+email and '\0' not in name+email,'project-git-identity-missing',409)
        identity={**own_env,'GIT_AUTHOR_NAME':name,'GIT_AUTHOR_EMAIL':email,'GIT_COMMITTER_NAME':name,'GIT_COMMITTER_EMAIL':email}
        commit=_git(project,options,identity,'commit-tree',tree.stdout.decode('ascii','strict').strip(),'-p',head,'-m',message)
        require(commit.returncode==0,'session-delivery-commit-unavailable',409)
        commit_id=commit.stdout.decode('ascii','strict').strip()
        require(OID.fullmatch(commit_id),'session-delivery-commit-unavailable',409)
        tag_id = None
        if tag_mode != 'none':
            ident=_git(project,options,identity,'var','GIT_COMMITTER_IDENT')
            require(ident.returncode==0 and b'\n' not in ident.stdout.strip(),'session-delivery-tag-invalid',409)
            tag_body=b'object '+commit_id.encode('ascii')+b'\ntype commit\ntag '+version.encode('ascii')+b'\ntagger '+ident.stdout.strip()+b'\n\n'+version.encode('ascii')+b'\n'
            tag_obj=_git(project,options,identity,'mktag',data=tag_body)
            require(tag_obj.returncode==0,'session-delivery-tag-invalid',409)
            tag_id=tag_obj.stdout.decode('ascii','strict').strip()
            require(OID.fullmatch(tag_id),'session-delivery-tag-invalid',409)
        require(_index_digest(expected,project.owner_uid)==index_digest,'session-delivery-index-changed',409)
        return {'branch':branch,'head':head,'commit':commit_id,'tree':tree.stdout.decode('ascii').strip(),'tag':tag_id,'tagref':tagref,'paths':names,'gitdir':str(gitdir),'index_digest':index_digest,'temporary':temporary,'adoption':full['adoption'] if full is not None else index.origin.get('adoption'),'git_capture':None if full is not None else index.origin.get('git_write_capture'),'global_statistics':global_statistics,'system_reports':system_reports,'isolated_worktree':isolated}
    except Exception:
        for path in temporary:
            try:os.unlink(path)
            except FileNotFoundError:pass
        raise


def validate_publication_tree(project, options, env, reference):
    from .artifact_paths import test_artifact_path
    listing = _git(project, options, env, 'ls-tree', '-r', '-z', '--name-only', reference)
    require(listing.returncode==0,'session-delivery-index-invalid',409)
    require(not any(test_artifact_path(path.decode('utf-8','surrogateescape'))
                    for path in listing.stdout.split(b'\0') if path),
            'session-delivery-test-artifact-present',409)


def _prepare_shared_index(project, options, env, plan):
    """Construit sous index.lock un index ordinaire préservant les autres entrées."""
    import os,stat
    from pathlib import Path
    gitdir=Path(plan['gitdir'])
    located=_git(project,options,env,'rev-parse','--path-format=absolute','--git-path','index')
    require(located.returncode==0,'session-delivery-index-invalid',409)
    try: shared=Path(located.stdout.decode('utf-8','strict').rstrip('\n'))
    except UnicodeError as error: raise Refused('session-delivery-index-invalid',409) from error
    require(shared.is_absolute() and shared.parent==gitdir and shared.name=='index','session-delivery-index-invalid',409)
    lock=str(shared)+'.lock';fd=None;temp=None;owned_lock=False;owned_lock_identity=None;shared_digest=None;shared_identity=None
    try:
        fd=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        owned_lock=True
        created_lock=os.fstat(fd);owned_lock_identity=[created_lock.st_dev,created_lock.st_ino]
        require(_head(project,options,env)==(plan['branch'],plan['head']),'session-delivery-head-changed',409)
        if os.geteuid()==0:os.fchown(fd,project.owner_uid,project.owner_gid if project.owner_gid is not None else -1)
        report_only=plan.get('report_only') is True
        if report_only:
            from .reports_git import report_path
            require(all(report_path(path) for path in plan['paths']),'report-commit-path-invalid')
        unmerged=_git(project,options,env,'ls-files','--unmerged','-z',*(['--',*plan['paths']] if report_only else []))
        require(unmerged.returncode==0 and not unmerged.stdout,'session-delivery-shared-index-conflict',409)
        existing=_changed_paths(project,options,env,plan['head'])
        from .session_git import shared_entry_matches, shared_index_allowed
        require(report_only or shared_index_allowed(project,options,env,[path for path in plan['paths'] if path!='STATISTICS.md' and path not in {report['path'] for report in plan.get('system_reports',[])}],existing,plan.get('adoption'),plan.get('git_capture'),
                  equivalent=lambda path: (
                      shared_entry_matches(project, options, env, path, commit=plan['commit'])
                      or plan.get('isolated_worktree') and shared_entry_matches(
                          project, options, env, path, commit=plan['head']))),
                'session-delivery-shared-index-conflict',409)
        from .session_git import shared_scope_digest
        adoption=plan.get('adoption') or {}
        if adoption.get('complete'):
            require(shared_scope_digest(project,options,env,adoption['paths'])==adoption['shared_digest'],
                    'session-delivery-shared-index-conflict',409)
        for report in plan.get('system_reports',[]):
            require(shared_scope_digest(project,options,env,[report['path']])==report['entry_digest'],'session-delivery-shared-index-conflict',409)
        if plan.get('global_statistics'):
            from .session_git import shared_scope_digest
            require(shared_scope_digest(project,options,env,['STATISTICS.md'])==plan['global_statistics']['entry_digest'],'session-delivery-shared-index-conflict',409)
        temp=_temp_index(str(gitdir/'cab-session-index'),project)
        if os.path.lexists(shared):
            source=os.open(shared,os.O_RDONLY|os.O_NOFOLLOW)
            try:
                info=os.fstat(source)
                require(stat.S_ISREG(info.st_mode) and info.st_uid==project.owner_uid and info.st_nlink==1 and info.st_size<=67108864,'session-delivery-index-invalid',409)
                if os.geteuid()==0:os.fchown(fd,info.st_uid,info.st_gid)
                os.fchmod(fd,stat.S_IMODE(info.st_mode))
                for attribute in os.listxattr(source):os.setxattr(fd,attribute,os.getxattr(source,attribute))
                target=os.open(temp,os.O_WRONLY|os.O_TRUNC|os.O_NOFOLLOW)
                try:
                    target_info=os.fstat(target)
                    require(stat.S_ISREG(target_info.st_mode) and target_info.st_uid==project.owner_uid and target_info.st_nlink==1,'session-delivery-index-invalid',409)
                    with os.fdopen(source,'rb') as inp,os.fdopen(target,'wb') as out:
                        source=None;target=None
                        fingerprint=hashlib.sha256()
                        while True:
                            chunk=inp.read(1048576)
                            if not chunk:break
                            fingerprint.update(chunk);out.write(chunk)
                        after=os.fstat(inp.fileno())
                        require((info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'session-delivery-shared-index-conflict',409)
                        shared_digest=fingerprint.hexdigest()
                        shared_identity=[info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns]
                finally:
                    if target is not None:os.close(target)
            finally:
                if source is not None:os.close(source)
        else:
            os.unlink(temp)
            read=_git(project,options,{**env,'GIT_INDEX_FILE':temp},'read-tree',plan['head'])
            require(read.returncode==0,'session-delivery-index-invalid',409)
        temp_env={**env,'GIT_INDEX_FILE':temp,'GIT_LITERAL_PATHSPECS':'1'}
        paths=b'\0'.join(path.encode('utf-8') for path in plan['paths'])+b'\0'
        reset=_git(project,options,temp_env,'reset','--quiet',plan['commit'],'--pathspec-from-file=-','--pathspec-file-nul',data=paths)
        require(reset.returncode==0,'session-delivery-index-invalid',409)
        tempfd=os.open(temp,os.O_RDONLY|os.O_NOFOLLOW)
        tempinfo=os.fstat(tempfd)
        if not (stat.S_ISREG(tempinfo.st_mode) and tempinfo.st_uid==project.owner_uid and tempinfo.st_nlink==1):
            os.close(tempfd)
            raise Refused('session-delivery-index-invalid',409)
        prepared=hashlib.sha256()
        with os.fdopen(tempfd,'rb') as source:
            while True:
                chunk=source.read(1048576)
                if not chunk:break
                prepared.update(chunk)
                view=memoryview(chunk)
                while view:
                    written=os.write(fd,view)
                    require(written>0,'session-delivery-index-invalid',409)
                    view=view[written:]
        os.fsync(fd);lockinfo=os.fstat(fd);os.close(fd);fd=None
        return {'shared':str(shared),'lock':lock,'temp':temp,'shared_digest':shared_digest,'shared_identity':shared_identity,'lock_identity':[lockinfo.st_dev,lockinfo.st_ino],'lock_digest':prepared.hexdigest()}
    except (OSError,UnicodeError,Refused) as error:
        if fd is not None:os.close(fd)
        if temp:
            try:os.unlink(temp)
            except FileNotFoundError:pass
        if owned_lock:
            try:
                info=os.lstat(lock)
                if [info.st_dev,info.st_ino]==owned_lock_identity:os.unlink(lock)
            except FileNotFoundError:pass
        if isinstance(error,Refused):raise
        raise Refused('session-delivery-index-invalid',409) from error


def _verify_shared_index(shared):
    import os,stat
    try:
        lockfd=os.open(shared['lock'],os.O_RDONLY|os.O_NOFOLLOW)
        with os.fdopen(lockfd,'rb') as lockstream:
            lockinfo=os.fstat(lockstream.fileno());lockhash=hashlib.sha256()
            while True:
                chunk=lockstream.read(1048576)
                if not chunk:break
                lockhash.update(chunk)
            lockafter=os.fstat(lockstream.fileno())
        require(stat.S_ISREG(lockinfo.st_mode) and [lockinfo.st_dev,lockinfo.st_ino]==shared['lock_identity'] and (lockinfo.st_size,lockinfo.st_mtime_ns,lockinfo.st_ctime_ns)==(lockafter.st_size,lockafter.st_mtime_ns,lockafter.st_ctime_ns) and lockhash.hexdigest()==shared['lock_digest'],'session-delivery-shared-index-conflict',409)
        if shared['shared_digest'] is None:
            require(not os.path.lexists(shared['shared']),'session-delivery-shared-index-conflict',409)
            return
        fd=os.open(shared['shared'],os.O_RDONLY|os.O_NOFOLLOW)
        with os.fdopen(fd,'rb') as stream:
            before=os.fstat(stream.fileno());fingerprint=hashlib.sha256()
            while True:
                chunk=stream.read(1048576)
                if not chunk:break
                fingerprint.update(chunk)
            after=os.fstat(stream.fileno())
        identity=[before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns]
        require(identity==shared['shared_identity'] and identity==[after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns] and fingerprint.hexdigest()==shared['shared_digest'],'session-delivery-shared-index-conflict',409)
    except OSError as error:
        raise Refused('session-delivery-shared-index-conflict',409) from error


def _remove_own_lock(shared):
    import os
    try:
        info=os.lstat(shared['lock'])
        if [info.st_dev,info.st_ino]==shared['lock_identity']:
            os.unlink(shared['lock'])
    except FileNotFoundError:
        pass


def _finish_shared_index(shared):
    import os
    os.replace(shared['lock'],shared['shared'])
    fd=os.open(os.path.dirname(shared['shared']),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)


def _record_full_publication_workspace(project, options, env, delivery_id, commit_plan):
    from django.db import transaction

    from .core.models import GitDelivery
    from .git_workspaces import materialize_publication_workspace, publication_workspace

    with transaction.atomic():
        delivery = GitDelivery.objects.select_for_update().get(pk=delivery_id)
        if not delivery.plan.get('full_publication_worktree'):
            return
        require('publication_workspace' not in delivery.plan, 'publication-worktree-already-recorded')
        workspace = publication_workspace(project, options, env, delivery_id,
                                          commit_plan['commit'], commit_plan['tree'])
        workspace.update(state='CREATING', base=commit_plan['head'], target=commit_plan['branch'])
        delivery.plan = {**delivery.plan, 'publication_workspace': workspace}
        delivery.save(update_fields=['plan', 'updated'])
    try:
        workspace = materialize_publication_workspace(project, options, env, workspace)
    except (OSError, Refused) as error:
        raise Refused('session-delivery-result-unknown', 409) from error
    with transaction.atomic():
        delivery = GitDelivery.objects.select_for_update().get(pk=delivery_id)
        delivery.plan = {**delivery.plan, 'publication_workspace': {**workspace, 'state': 'PREPARED'}}
        delivery.save(update_fields=['plan', 'updated'])


def commit_session(actor, data, *, full=None,tag_mode='create',expected_tag='',message='Mise à jour du projet',separate_reports=False,publication_reports=None,delivery_id=None):
    """Crée commit et tag d'une session sans incorporer l'index des autres."""
    import os
    from django.db import DatabaseError,connection,transaction
    from .core.commands import digest,event,identifier,run_scope,working
    from .core.models import GitFileReservation,GitSessionEffect,GitSessionIndex
    from .git_commit_remove import context
    from .project_git import _refresh_status, change_commit_message
    require(not connection.in_atomic_block,'session-delivery-transaction-invalid',409)
    require({'project_id','run_id','request_id','version'}<=set(data)<= {'project_id','run_id','request_id','version','expected_index_digest'},'session-git-fields-invalid',400)
    request_id=identifier(data['request_id']);version=data['version']
    if version is not None or tag_mode != 'none':
        version_tuple(version)
    expected_digest=data.get('expected_index_digest','')
    require(isinstance(expected_digest,str) and (not expected_digest or re.fullmatch(r'[a-f0-9]{64}',expected_digest)),'session-delivery-index-invalid',400)
    fingerprint=digest({'operation':'commit','version':version,'expected_index_digest':expected_digest,**({'full':full} if full is not None else {}),**({'tag_mode':tag_mode,'expected_tag':expected_tag,'message':message} if tag_mode!='create' else {}),**({'publication_reports':publication_reports} if publication_reports is not None else {})})
    with connection.cursor() as cursor:cursor.execute('SELECT pg_advisory_lock(%s,%s)',[7348501,7348502])
    effect=None;plan=None;shared=None;dispatched=False
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:cursor.execute('SELECT id FROM projects WHERE id=%s FOR KEY SHARE',[data['project_id']])
            current=run_scope(actor,data['run_id'],data['project_id'],lock=True);working(current)
            prior=GitSessionEffect.objects.filter(run=current,request_id=request_id).first()
            if prior:
                require(prior.request_digest==fingerprint,'session-git-request-conflict',409)
                require(prior.state=='COMPLETED','session-git-effect-unresolved',409)
                return prior.receipt
            from .stage_protocol import require_git_publication_stage
            require_git_publication_stage(current)
            from .version_skill import preserved_version, rule
            if rule(current)['mode'] == 'preserve':
                require(tag_mode == 'none' and version == preserved_version(current),
                        'session-version-preserved', 409)
            else:
                require(version is not None, 'session-delivery-version-invalid', 400)
            index=GitSessionIndex.objects.select_for_update().filter(change_id=current.change_record_id,session_id=current.coding_session_id).first()
            require(index is not None and index.state=='OPEN','session-delivery-index-invalid',409)
            if expected_digest:require(_index_digest(index.index_path,current.project.owner_uid)==expected_digest,'session-delivery-index-changed',409)
            require(not index.effects.filter(state__in=('INTENT','RUNNING','UNKNOWN')).exists(),'session-git-effect-unresolved',409)
            from .session_git import delivery_files
            reservations=delivery_files(index)
            require(reservations or full is not None,'session-git-reservation-required',409)
            effect=GitSessionEffect.objects.create(run=current,git_index=index,origin={'run_id':current.run_id,'session_id':current.session_id},request_id=request_id,request_digest=fingerprint,state='RUNNING')
            index.state='COMMITTING';index.save(update_fields=['state','updated'])
            project=current.project
            event(current,'git-session-commit-started',{'request_id':request_id,'version':version})
        report_options={'publication_reports':publication_reports} if publication_reports is not None else {}
        plan=prepare_commit(project,index,version,reservations,full=full,tag_mode=tag_mode,expected_tag=expected_tag,message=change_commit_message(message, current.change),
                            separate_reports=separate_reports, **report_options)
        options,env=context(project)
        shared=_prepare_shared_index(project,options,env,plan)
        if full is not None and delivery_id is not None:
            _record_full_publication_workspace(project, options, env, delivery_id, plan)
        with transaction.atomic():
            effect=GitSessionEffect.objects.select_for_update().get(pk=effect.pk)
            require(effect.state=='RUNNING','session-git-effect-unresolved',409)
            effect.receipt={'branch':plan['branch'],'previous':plan['head'],'commit':plan['commit'],'tag':version if tag_mode!='none' else None,'tag_oid':plan['tag'],'index_lock':shared['lock'],'index_path':shared['shared'],'shared_digest':shared['shared_digest'],'shared_identity':shared['shared_identity'],'lock_identity':shared['lock_identity'],'lock_digest':shared['lock_digest'],'session_index_digest':plan['index_digest']}
            effect.save(update_fields=['receipt','updated'])
            if delivery_id is not None:
                from .delivery_reservations import record_dispatch
                record_dispatch(delivery_id, 'commit', effect.receipt)
        tag_command=('create '+plan['tagref']+' '+plan['tag']+'\n' if tag_mode=='create' else 'update '+plan['tagref']+' '+plan['tag']+' '+expected_tag+'\n' if tag_mode=='move' else '')
        commands=('start\nupdate '+plan['branch']+' '+plan['commit']+' '+plan['head']+'\n'+tag_command+'prepare\ncommit\n').encode('utf-8')
        _verify_shared_index(shared)
        require(_index_digest(index.index_path,project.owner_uid)==plan['index_digest'],'session-delivery-index-changed',409)
        require(_head(project,options,env)==(plan['branch'],plan['head']),'session-delivery-head-changed',409)
        dispatched=True
        result=_git(project,options,env,'update-ref','--stdin',data=commands)
        require(result.returncode==0,'session-delivery-result-unknown',409)
        _verify_shared_index(shared)
        _finish_shared_index(shared)
        _refresh_status(project.pk)
        with transaction.atomic():
            effect=GitSessionEffect.objects.select_for_update().get(pk=effect.pk)
            index=GitSessionIndex.objects.select_for_update().get(pk=index.pk)
            require(effect.state=='RUNNING','session-git-effect-unresolved',409)
            index.state='COMMITTED';index.save(update_fields=['state','updated'])
            from django.utils import timezone
            GitFileReservation.objects.filter(git_index=index,active=True).update(active=False,released=timezone.now())
            effect.state='COMPLETED';effect.receipt={'request_id':request_id,'state':'COMPLETED','commit':plan['commit'],'tag':version if tag_mode!='none' else None,'tag_oid':plan['tag'] if tag_mode!='none' else None,'branch':plan['branch'],'session_index_digest':plan['index_digest'],'system_paths':([report['path'] for report in plan.get('system_reports',[])]+(['STATISTICS.md'] if plan.get('global_statistics') else []))};effect.save(update_fields=['state','receipt','updated'])
            event(current,'git-session-commit-completed',{'request_id':request_id,'commit':plan['commit'],'tag':effect.receipt['tag']})
            return effect.receipt
    except (OSError,UnicodeError,Refused,DatabaseError) as error:
        if effect is not None:
            try:
                with transaction.atomic():
                    GitSessionEffect.objects.filter(pk=effect.pk,state='RUNNING').update(state='UNKNOWN' if dispatched else 'FAILED')
                    GitSessionIndex.objects.filter(pk=effect.git_index_id).update(state='UNKNOWN' if dispatched else 'OPEN')
            except DatabaseError:
                raise Refused('session-delivery-result-unknown',409) from error
        if dispatched:raise Refused('session-delivery-result-unknown',409) from error
        raise
    finally:
        try:
            if shared:
                try:os.unlink(shared['temp'])
                except FileNotFoundError:pass
                if not dispatched:_remove_own_lock(shared)
            if plan:
                for path in plan['temporary']:
                    try:os.unlink(path)
                    except FileNotFoundError:pass
        finally:
            with connection.cursor() as cursor:cursor.execute('SELECT pg_advisory_unlock(%s,%s)',[7348501,7348502])


def validate_remote_tags(version, tags):
    """Applique la priorité DIU sans supprimer ni modifier les autres tags."""
    requested=delivery_version_order(version)
    for ref in tags:
        require(ref.startswith('refs/tags/'),'session-delivery-remote-tags-invalid',409)
        name=ref[len('refs/tags/'):]
        value=name[1:] if name.startswith(('v','V')) and len(name)>1 and name[1].isdigit() else name
        if timestamp_tag(value):
            continue
        require(NUMERIC_VERSION.fullmatch(value) is not None,'session-delivery-remote-tag-incomparable',409)
        remote=delivery_version_order(value)
        require(remote<requested,'session-delivery-remote-tag-not-older',409)


def reports_only_between(project,options,env,older,newer):
    if older==newer:return True
    from .reports_git import report_path
    if _git(project,options,env,'merge-base','--is-ancestor',older,newer).returncode!=0:return False
    diff=_git(project,options,env,'diff','--name-only','-z',older,newer)
    return diff.returncode==0 and all(report_path(p.decode()) for p in diff.stdout.split(b'\0') if p)


def push_version(project, forge, version, expected_commit, expected_tag, before_push, expected_remote, expected_signature, expected_branch,*,allow_reports=False,tag_snapshot=None,predecessors=None):
    """Envoie la branche et, en mode versionné, son tag, avec leases explicites."""
    from .forge_push import context,local_git,remote_git
    from .forge_sync import refs
    from .forge_repository import identity
    from .project_metadata import read_metadata
    from .git_commit_remove import OID
    tagged = tag_snapshot is None
    require(isinstance(expected_commit, str) and OID.fullmatch(expected_commit), 'session-delivery-head-invalid', 400)
    if tagged:
        version_tuple(version)
        require(isinstance(expected_tag, str) and OID.fullmatch(expected_tag), 'session-delivery-head-invalid', 400)
    values,owner,branch,url,group,options,env=context(project,forge)
    validate_publication_tree(project,options,env,expected_commit)
    metadata=read_metadata(project.root,project=project)
    require(metadata['state']=='ready' and branch==expected_branch and identity(project,metadata['values'],forge)==expected_signature and identity(project,values,forge)==expected_signature,'session-delivery-config-changed',409)
    local_git(project,options,env,'check-ref-format','--branch',branch)
    head=local_git(project,options,env,'rev-parse','--verify','HEAD^{commit}').decode('ascii','strict').strip()
    advanced_local = predecessors is not None and _git(
        project, options, env, 'merge-base', '--is-ancestor', expected_commit, head,
    ).returncode == 0
    require(head==expected_commit or advanced_local or allow_reports and reports_only_between(project,options,env,expected_commit,head),'session-delivery-head-changed',409)
    remote,tags,_=refs(project,forge,owner,group,options,env,url,branch)
    require(remote==expected_remote or predecessors is not None and remote in predecessors,
            'session-delivery-remote-changed',409)
    if remote:
        ancestor = _git(project, options, env, 'merge-base', '--is-ancestor', remote, expected_commit)
        require(ancestor.returncode == 0, 'session-delivery-remote-not-ancestor', 409)
    branch_ref='refs/heads/'+branch
    leases = ['--force-with-lease='+branch_ref+':'+remote]
    refspecs = [expected_commit+':'+branch_ref]
    if tagged:
        tag_ref = 'refs/tags/' + version
        tag = local_git(project,options,env,'rev-parse','--verify',tag_ref).decode('ascii','strict').strip()
        require(tag == expected_tag, 'session-delivery-head-changed', 409)
        validate_remote_tags(version,tags)
        require(tag_ref not in tags,'session-delivery-remote-tag-not-older',409)
        leases.append('--force-with-lease='+tag_ref+':')
        refspecs.append(expected_tag+':'+tag_ref)
    else:
        require(digest(tags) == tag_snapshot, 'session-delivery-remote-changed', 409)
    before_push({'branch':branch,'previous':remote or None,'commit':expected_commit,'tag':version if tagged else None,'tag_oid':expected_tag})
    result=remote_git(project,forge,owner,group,options,env,'push','--atomic','--porcelain','--no-follow-tags',*leases,url,*refspecs,timeout=120)
    require(result.returncode==0,'session-delivery-result-unknown',409)
    final_head,final_tags,_=refs(project,forge,owner,group,options,env,url,branch)
    require(final_head == expected_commit and (final_tags.get(tag_ref) == expected_tag if tagged else digest(final_tags) == tag_snapshot),
            'session-delivery-result-unknown', 409)
    return {'branch':branch,'commit':expected_commit,'tag':version if tagged else None,'verified':True}


def uses_prepared_version(plan):
    return bool(plan.get('worktree_version') or plan.get('cicdf_prepared_version'))


def configuration_digest(content):
    """Compare la configuration en neutralisant uniquement la valeur de version."""
    raw = base64.b64decode(content, validate=True).decode('utf-8', 'strict')
    matches = [ASSIGNMENT.fullmatch(line) for line in raw.splitlines(keepends=True) if KEY.match(line)]
    require(len(matches) == 1 and matches[0], 'session-delivery-version-config-invalid', 409)
    lines = []
    for line in raw.splitlines(keepends=True):
        if KEY.match(line):
            match = matches[0]
            value = next(part for part in match.groups()[1:4] if part is not None)
            quote = value[0] if value.startswith(('"', "'")) else ''
            line = match.group(1) + quote + quote + match.group(5) + (match.group(6) or '')
        lines.append(line)
    return hashlib.sha256(''.join(lines).encode('utf-8')).hexdigest()


def artifact_source(project, version, *, worktree_env_digest=None, config_digest=None,
                    expected_source_digest=None):
    """Lit la configuration et applique la version qualifiée du worktree en mémoire."""
    from .project_metadata import read_metadata
    if config_digest is not None:
        snapshot = file_operation(project, {'op': 'env-read'})
        require(expected_source_digest is None or snapshot['digest'] == expected_source_digest,
                'session-delivery-config-changed', 409)
        require(configuration_digest(snapshot['content']) == config_digest, 'session-delivery-config-changed', 409)
        source = read_metadata(project.root, with_digest=True)
        require(snapshot['digest'] == source['source_digest'], 'session-delivery-config-changed', 409)
        return {**source, 'values': {**source['values'], 'PROJECT_VERSION': version}}
    if worktree_env_digest is None:
        return read_metadata(project.root, project=project)
    source = read_metadata(project.root, with_digest=True)
    require(source['source_digest'] == worktree_env_digest, 'session-delivery-config-changed', 409)
    return {**source, 'values': {**source['values'], 'PROJECT_VERSION': version}}


def execute_native_build(project,kind,version,before_execute,*,reference=None,worktree_env_digest=None,delivery_id=None,config_digest=None):
    import subprocess
    from .project_artifacts import BUILDERS, enabled, refresh
    require(worktree_env_digest is None and config_digest is None or reference, 'session-delivery-frozen-source-required', 409)
    source = artifact_source(project, version, worktree_env_digest=worktree_env_digest, config_digest=config_digest)
    metadata=source['values']
    require(source['state']=='ready' and enabled(metadata,kind) and metadata.get('PROJECT_VERSION')==version,
            'session-delivery-build-config-changed',409)
    started=False
    receipt={'kind':kind,'source_mode':'frozen-tree' if reference else 'isolated-working-copy','version':version,'builder':'cab'}
    if reference:
        receipt['source_commit'] = reference

    def mark(value):
        nonlocal started
        started=True
        if 'docker_builder' in value:
            receipt['docker_builder'] = value['docker_builder']
        before_execute({**receipt,'phase':'started',**value})

    try:
        from .build_workspace import DELIVERY_ID, REFERENCE
        token=REFERENCE.set(reference)
        owner = DELIVERY_ID.set(delivery_id)
        try:code=BUILDERS[kind](project,metadata,mark)
        finally:
            DELIVERY_ID.reset(owner)
            REFERENCE.reset(token)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise Refused('session-delivery-artifact-outcome-uncertain' if started else
                      'session-delivery-artifact-build-failed',409) from error
    if code==0:
        if delivery_id is not None:
            from .forge_publish_artifacts import local_plan, artifact_identity
            built = local_plan(project, metadata, version=version, delivery_id=delivery_id)
            require(kind in built, 'session-delivery-version-artifact-missing', 409)
            receipt['artifact'] = artifact_identity(kind, built[kind])
        try:
            refresh(project,kind)
        except (OSError,ValueError,Refused):
            # Une lecture indisponible sera reprise par l'inventaire périodique.
            pass
    return {**receipt,'exit_code':code,'executed':started}


def execute_native_publication(project,target,version,plan,before_execute,*,delivery_id=None,artifacts=None):
    from .forge_publish_artifacts import PUBLICATION_ERRORS, PUBLISHERS, PublicationProgress, artifact_identity, diagnostic, local_plan
    from .forge_repository import identity,refresh_one
    forge=target['name']
    kinds=[kind for kind in ('debian','docker') if plan[kind]]
    progress=PublicationProgress(kinds)
    receipt={'publisher':'cab','version':version,'tag':version}
    issued=False

    def mark():
        nonlocal issued
        if not issued:
            before_execute({**receipt,'executed':True,'progress':progress.snapshot()})
            issued=True

    try:
        with progress.step('configuration'):
            worktree_env_digest = plan['env_sha256'] if uses_prepared_version(plan) else None
            source = artifact_source(project, version, worktree_env_digest=worktree_env_digest,
                                     config_digest=plan.get('artifact_config_digest'),
                                     expected_source_digest=plan.get('expected_release_source'))
            values=source['values']
            require(source['state']=='ready' and values.get('PROJECT_VERSION')==version and
                    identity(project,values,forge)==target['signature'] and
                    (forge!='GITLAB' or values.get('REMOTE_GITLAB_REGISTRY','')==target.get('registry','')),
                    'session-delivery-config-changed',409)
        with progress.step('inventory'):
            selected=local_plan(project,values,version=version,delivery_id=delivery_id)
            require(all(kind in selected for kind in kinds),'session-delivery-version-artifact-missing',409)
            selected = {kind: selected[kind] for kind in kinds}
            if artifacts is not None:
                require(all(artifact_identity(kind, selected[kind]) == artifacts.get(kind) for kind in kinds),
                        'session-delivery-artifact-proof-divergent', 409)
            if plan.get('artifact_config_digest'):
                from .project_metadata import read_metadata
                current = read_metadata(project.root)['values'].get('PROJECT_VERSION')
                require(current is not None, 'session-delivery-config-changed', 409)
                selected['promote'] = delivery_version_order(current) == delivery_version_order(version)
        if plan.get('preserve_debian_assets'):
            selected['preserve_debian_assets'] = True
        PUBLISHERS[forge](project,values,selected,mark,progress)
    except PUBLICATION_ERRORS as error:
        code,details=diagnostic(error)
        if not isinstance(error,Refused):
            code=('session-delivery-artifact-publication-unconfirmed' if issued else
                  'session-delivery-artifact-publication-failed')
        raise Refused(code,error.status if isinstance(error,Refused) else 409,
                      details={**details,'progress':progress.snapshot(),'publication_issued':issued}) from error
    try:
        refresh_one(project.pk,forge,wait=True,automatic=False)
    except (OSError,Refused):
        pass
    return {**receipt,'exit_code':0,'executed':issued,'progress':progress.snapshot()}


def _artifact_flags(values, git_only):
    flags = {'debian': False, 'docker': False}
    if not git_only:
        for kind, key in (('debian', 'PROJECT_DEBIAN_PACKAGE'), ('docker', 'PROJECT_DOCKERED')):
            value = values.get(key, '').lower()
            require(value in ('yes', 'no', '1', '0'), 'session-delivery-config-invalid', 409)
            flags[kind] = value in ('yes', '1')
    return flags


def delivery_release_policy(run, version):
    from .core.models import Event

    return Event.objects.filter(run=run, kind='session-delivery-policy',
                                data__version=version).order_by('-pk').first()


def publishes_artifacts(plan):
    return bool(not plan.get('git_only') and not plan.get('defer_releases')
                and plan['forges'] and (plan['debian'] or plan['docker']))


def planned_artifact_publication(run, publication):
    from .forge_push import FORGES
    from .forge_repository import configured
    from .project_metadata import read_metadata

    if not publication.get('version') or publication.get('git_only'):
        return False
    policy = delivery_release_policy(run, publication['version'])
    if policy and policy.data.get('defer_releases') is True:
        return False
    metadata = read_metadata(run.project.root, project=run.project)
    require(metadata['state'] == 'ready', 'session-delivery-config-invalid', 409)
    values = metadata['values']
    forges = [forge for forge in FORGES
              if configured(run.project, values, forge) and values.get(f'REMOTE_{forge}_BRANCH')]
    return publishes_artifacts({**_artifact_flags(values, git_only=False), 'forges': forges})


def delivery_preflight(project, version, *, defer_releases=False, git_only=False, preserve_version=False,
                       allow_current_version=False, concurrent=False):
    """Vérifie identité, version, forges et capacités sans publier ni écrire."""
    from pathlib import Path
    from .forge_push import FORGES,context
    from .forge_repository import configured, identity
    from .forge_sync import refs
    from .project_metadata import read_metadata
    require(not preserve_version or git_only, 'session-version-preserved', 409)
    if not preserve_version:
        version_tuple(version)
    metadata=read_metadata(project.root)
    require(metadata['state']=='ready','session-delivery-config-invalid',409)
    values=metadata['values'];project_id=values.get('PROJECT_ID','')
    require(project_id and project_id==project.identifier and Path(project.root).name==project_id,'session-delivery-project-mismatch',409)
    flags = _artifact_flags(values, git_only)
    original=file_operation(project,{'op':'env-read'})
    if preserve_version:
        require(values.get('PROJECT_VERSION', '') == version, 'session-version-preservation-stale', 409)
    else:
        replace_version(base64.b64decode(original['content'],validate=True), version,
                        allow_current=allow_current_version)
    forges=[]
    for forge in FORGES:
        prefix='REMOTE_'+forge+'_'
        if configured(project, values, forge):
            require(all(values.get(prefix+key) for key in ('OWNER','REPOSITORY','BRANCH')),'session-delivery-forge-incomplete',409)
            signature=identity(project,values,forge)
            require(signature==identity(project,(project.public_metadata or {}).get('values',{}),forge),'session-delivery-config-changed',409)
            _,owner,branch,url,group,options,env=context(project,forge)
            remote,tags,_=refs(project,forge,owner,group,options,env,url,branch)
            if not preserve_version:
                validate_remote_tags(version,tags)
            forges.append({'name':forge,'branch':branch,'remote':remote,'signature':signature,
                           **({'tag_snapshot':digest(tags)} if preserve_version else {}),
                           **({'registry':values.get('REMOTE_GITLAB_REGISTRY','')} if forge=='GITLAB' else {})})
    from .versioning import release_metadata
    return {'project_id':project_id,'forges':forges,'release_metadata':{} if git_only else release_metadata(version),**flags,'version':version,'env_sha256':original['digest'],'source_mode':'working-tree','builder':'cab','publisher':'cab','defer_releases':defer_releases,
            **({'artifact_config_digest': configuration_digest(original['content'])} if concurrent else {}),
            **({'git_only':True,'preserve_version':preserve_version} if git_only else {})}


def verify_version(project, forge, version, commit, tag_oid, expected_signature, expected_branch, *, tag_snapshot=None,
                   allow_descendant=False, readonly_metadata=None):
    """Relit la branche et le tag sans reproduire l'envoi."""
    from .forge_push import context
    from .forge_repository import identity
    from .forge_sync import refs
    from .project_metadata import read_metadata
    values,owner,branch,url,group,options,env=context(project,forge)
    metadata = (read_metadata(project.root, project=project) if readonly_metadata is None
                else {'state': 'ready', 'values': readonly_metadata})
    require(metadata['state']=='ready' and branch==expected_branch and identity(project,metadata['values'],forge)==expected_signature and identity(project,values,forge)==expected_signature,'session-delivery-config-changed',409)
    remote,tags,_=refs(project,forge,owner,group,options,env,url,branch)
    tagged = tag_snapshot is None
    advanced = allow_descendant and remote and _git(
        project, options, env, 'merge-base', '--is-ancestor', commit, remote,
    ).returncode == 0
    require((remote == commit or advanced) and (tags.get('refs/tags/'+version) == tag_oid if tagged else digest(tags) == tag_snapshot),
            'session-delivery-remote-changed', 409)
    return {'branch':branch,'commit':commit,'tag':version if tagged else None,'verified':True}


def ensure_delivery_producer(project):
    """Identité interne non connectable ; le service seul produit les reçus."""
    import secrets
    from django.db import transaction
    from .core.models import Actor,EvidenceProducer
    with transaction.atomic():
        actor,_=Actor.objects.get_or_create(pk='cab-delivery-service',defaults={'uid':0,'agent':'cab-service','role':'collector','token_hash':hashlib.sha256(secrets.token_bytes(32)).hexdigest(),'native':{'component':'session-delivery'}})
        require(actor.active and actor.uid==0 and actor.role=='collector' and actor.native.get('component')=='session-delivery','session-delivery-producer-invalid',409)
        actor.projects.add(project)
        producer,_=EvidenceProducer.objects.get_or_create(pk='cab-delivery:'+project.pk,defaults={'project':project,'actor':actor,'kinds':['publication']})
        require(producer.active and producer.actor_id==actor.pk and producer.project_id==project.pk and producer.kinds==['publication'],'session-delivery-producer-invalid',409)
    return producer.pk


def package_proof_required(plan, requirements):
    return bool(plan.get('debian') and any(rule.get('producer')=='cab-update' or
                rule.get('kind')=='publication' and rule.get('artifact_group')=='package' and
                rule.get('producer')==plan.get('evidence_producer') for rule in requirements))


def attest_delivery(delivery_id):
    """Atteste le tag réellement envoyé ; les releases différées restent exclues."""
    from .core.models import EvidenceProducer,FinalizationPlan,GitDelivery
    from .core.run_evidence import attest,identity
    from .core.commands import digest
    from .git_commit_remove import context
    delivery=GitDelivery.objects.select_related('run__actor','project').get(pk=delivery_id)
    require(delivery.run_id is not None and delivery.plan.get('forges'),'session-delivery-publication-missing',409)
    require(not delivery.steps.exclude(state__in=['COMPLETED','SKIPPED']).exists(),'session-delivery-not-finished',409)
    producer=EvidenceProducer.objects.select_related('actor').filter(pk=delivery.plan.get('evidence_producer'),project=delivery.project,active=True,actor__active=True,actor__uid=0,actor__role='collector').first()
    require(producer is not None and 'publication' in producer.kinds,'session-delivery-producer-invalid',409)
    plan=FinalizationPlan.objects.get(run=delivery.run)
    rules=[rule for rule in plan.policy.get('requirements',[]) if rule.get('producer')==producer.pk and rule.get('kind')=='publication']
    require(rules,'session-delivery-producer-rule-missing',409)
    options,env=context(delivery.project)
    if delivery.plan.get('preserve_version'):
        blob = _git(delivery.project, options, env, 'cat-file', 'commit', delivery.commit_oid)
        require(blob.returncode == 0, 'session-delivery-head-changed', 409)
    else:
        blob=_git(delivery.project,options,env,'cat-file','tag',delivery.tag_oid)
        require(blob.returncode==0 and blob.stdout.startswith(('object '+delivery.commit_oid+'\n').encode()),'session-delivery-tag-changed',409)
    artifact=hashlib.sha256(blob.stdout).hexdigest()
    package_step=delivery.steps.filter(key='verify:package',state='COMPLETED').first()
    if package_step:artifact=package_step.receipt['package_sha256']
    elif package_proof_required(delivery.plan,plan.policy['requirements']):
        from .publication_identity import verified_package
        package,_=verified_package(delivery,before_retire=True);artifact=package['sha256']
    for rule in rules:
        attest(producer.actor,{**identity(delivery.run),'producer_id':producer.pk,'evidence_id':digest(['delivery',delivery.pk,rule['id'],artifact]),'rule_id':rule['id'],'kind':'publication','result':'passed','source_revision':delivery.plan['source_revision'],'artifact_sha256':artifact,'reference':'cab-delivery-'+str(delivery.pk)})


def worktree_version_retry(delivery):
    return bool(delivery and delivery.state == 'FAILED' and delivery.plan.get('worktree_version')
                and delivery.plan.get('worktree_reconciliation'))


def before_effect_retry(delivery):
    return bool(delivery and delivery.state == 'FAILED' and not delivery.commit_oid and not delivery.tag_oid
                and delivery.plan.get('before_effect_reconciliation', {}).get('state') == 'FAILED_NO_EFFECTS')


def publication_retry(delivery):
    return worktree_version_retry(delivery) or before_effect_retry(delivery)


def reconcile_worktree_version(actor, data):
    """Conserve l'interruption et admet la seule requalification avant commit."""
    from django.db import transaction
    from .connector_process import alive
    from .core import commands as c
    from .core.models import Event, GitDelivery, GitSessionEffect, Operation, ProjectArtifactBuild
    from .core.models import ProjectForgeArtifactPublication
    from .preexisting_git import git_guard
    from .stage_protocol import KEY, _publication_snapshot

    inspect = data['action'] == 'inspect_worktree_version_interruption'
    fields = {'action', 'project_id', 'run_id', 'delivery_id'}
    if not inspect:
        fields |= {'request_id', 'expected_digest', 'authorization'}
    c.require(actor.role == 'admin' and set(data) == fields and type(data['delivery_id']) is int,
              'worktree-delivery-reconciliation-invalid', 403)
    with git_guard(), transaction.atomic():
        run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False, lock=True)
        delivery = GitDelivery.objects.select_for_update().get(pk=data['delivery_id'], run=run)
        if not inspect:
            request = c.identifier(data['request_id'])
            authorization = data['authorization']
            c.require(isinstance(authorization, str) and 20 <= len(authorization.strip()) <= 2000,
                      'worktree-delivery-reconciliation-authorization-required', 400)
            prior = Event.objects.filter(run=run, kind='worktree-version-interruption-reconciled',
                                         data__request_id=request).first()
            if prior:
                c.require(prior.data['request_digest'] == c.digest(data),
                          'worktree-delivery-reconciliation-request-conflict')
                return prior.data['receipt']
        stage = run.configuration[KEY].get('current', {})
        cab = stage.get('cab', {})
        c.require(stage.get('stage') == 11 and cab.get('state') == 'ADMITTED'
                  and cab.get('reference') == delivery.plan.get('publication_ref')
                  and cab.get('execution_finished') is True and not stage.get('validated'),
                  'worktree-delivery-reconciliation-stage-required')
        c.require(delivery.state == 'UNKNOWN' and delivery.plan.get('worktree_version')
                  and not delivery.commit_oid and not delivery.tag_oid and not alive(delivery.executor),
                  'worktree-delivery-reconciliation-effects-protected')
        steps = list(delivery.steps.order_by('pk').values('key', 'state', 'receipt'))
        version = worktree_version_receipt(run, delivery.plan, delivery.version)
        c.require(steps and steps[0] == {'key': 'version', 'state': 'COMPLETED', 'receipt': version}
                  and all(step['state'] == 'PENDING' and not step['receipt'] for step in steps[1:]),
                  'worktree-delivery-reconciliation-steps-divergent')
        c.require(not GitSessionEffect.objects.filter(run=run, request_id=f'delivery-{delivery.pk}-commit').exists()
                  and not GitSessionEffect.objects.filter(run__project_id=run.project_id,
                                                          state__in=('INTENT', 'RUNNING', 'UNKNOWN')).exists()
                  and not Operation.objects.filter(run__project_id=run.project_id).exclude(state__in=c.TERMINAL).exists()
                  and not ProjectArtifactBuild.objects.filter(project_id=run.project_id,
                                                               created__gte=delivery.created).exists()
                  and not ProjectForgeArtifactPublication.objects.filter(project_id=run.project_id,
                                                                          created__gte=delivery.created).exists(),
                  'worktree-delivery-reconciliation-effects-protected')
        snapshot = _publication_snapshot(run, cab)
        from .session_git import delivery_files
        prepared = delivery.plan['git']
        admitted = cab.get('admission_snapshot', {})
        current_git = preflight_commit(delivery.project, delivery.git_index, delivery.version,
                                       delivery_files(delivery.git_index), include_reports=True)
        source_plan = lambda git: {key: value for key, value in git.items() if key != 'publication_reports'}
        c.require(c.digest(prepared) == admitted.get('git_sha256')
                  and c.digest(current_git) == snapshot.get('git_sha256')
                  and source_plan(prepared) == source_plan(current_git)
                  and {key: value for key, value in snapshot.items() if key != 'git_sha256'}
                      == {key: value for key, value in admitted.items() if key != 'git_sha256'},
                  'worktree-delivery-reconciliation-snapshot-divergent')
        facts = {'delivery_id': delivery.pk, 'run_id': run.run_id, 'state': delivery.state,
                 'plan_digest': c.digest(delivery.plan), 'steps': steps, 'snapshot': snapshot}
        expected = c.digest(facts)
        if inspect:
            return {**facts, 'expected_digest': expected}
        c.require(data['expected_digest'] == expected, 'worktree-delivery-reconciliation-snapshot-divergent')
        receipt = {'delivery_id': delivery.pk, 'run_id': run.run_id, 'original_state': 'UNKNOWN',
                   'state': 'FAILED_NO_EFFECTS', 'proof_digest': expected, 'version_replayed': False}
        c.event(run, 'worktree-version-interruption-reconciled',
                {'request_id': request, 'request_digest': c.digest(data), 'authorization': authorization,
                 'snapshot': facts, 'receipt': receipt})
        delivery.state = 'FAILED'
        delivery.plan = {**delivery.plan, 'worktree_reconciliation': receipt}
        delivery.save(update_fields=['state', 'plan', 'updated'])
        transaction.on_commit(lambda: _publish_delivery(delivery.pk))
        return receipt


def configure_delivery_policy(actor,data):
    """Politique de publication et reprise administrative strictement bornée."""
    if isinstance(data,dict) and "action" in data:
        from .undispatched_delivery_recovery import BEFORE_EFFECT_ACTIONS, dispatch_before_effect
        if data['action'] in BEFORE_EFFECT_ACTIONS:
            return dispatch_before_effect(actor, data)
        if data['action'] == 'resume_project_version':
            return resume_project_version(actor, data)
        if data['action'] in ('inspect_worktree_version_interruption', 'reconcile_worktree_version_interruption'):
            return reconcile_worktree_version(actor, data)
        from .postcommit_delivery_recovery import ACTIONS, dispatch as postcommit
        if data['action'] in ACTIONS:
            return postcommit(actor, data)
        from .release_project_state_recovery import ACTIONS, dispatch as recover_release
        if data['action'] in ACTIONS:
            return recover_release(actor, data)
        from .core.debian_release_recovery import ACTIONS, dispatch as recover_debian_release
        if data['action'] in ACTIONS:
            return recover_debian_release(actor, data)
        from .delivery_recovery import dispatch
        return dispatch(actor,data)
    from django.db import transaction
    from .core import commands as c
    from .core.models import Event,EvidenceProducer
    c.require(actor.role=='admin','session-delivery-admin-required',403)
    c.require({'project_id','run_id','version','defer_releases','request_id','authorization'}<=set(data)<={'project_id','run_id','version','defer_releases','request_id','authorization','evidence_producer','diu_release_version'},'session-delivery-fields-invalid',400)
    version_tuple(data['version']);request_id=c.identifier(data['request_id'])
    deferred=data['defer_releases']
    c.require(type(deferred) is bool,'session-delivery-release-policy-unavailable',409)
    c.require(isinstance(data['authorization'],str) and 0<len(data['authorization'])<=4000,'session-delivery-authorization-required',400)
    with transaction.atomic():
        run=c.run_scope(actor,data['run_id'],data['project_id'],lock=True,owner=False)
        previous=Event.objects.filter(run=run,kind='session-delivery-policy',data__request_id=request_id).first()
        fingerprint=c.digest(data)
        if previous:
            c.require(previous.data.get('request_digest')==fingerprint,'session-delivery-request-conflict',409)
            return {'configured':True,'version':data['version'],'defer_releases':deferred}
        c.working(run);c.require(c.no_pending(run),'session-git-effect-unresolved',409)
        producer_id=data.get('evidence_producer') or ensure_delivery_producer(run.project)
        c.require(EvidenceProducer.objects.filter(pk=producer_id,project=run.project,active=True,actor__active=True,actor__uid=0,actor__role='collector',kinds__contains=['publication']).exists(),'session-delivery-producer-invalid',409)
        c.event(run,'session-delivery-policy',{'request_id':request_id,'request_digest':fingerprint,'version':data['version'],'defer_releases':deferred,'evidence_producer':producer_id,'authorization':data['authorization'],'authority':actor.pk})
    return {'configured':True,'version':data['version'],'defer_releases':deferred}


BUILD_STRATEGY = 'working-tree'


def _delivery_keys(plan):
    forges=[item['name'] for item in plan['forges']]
    require(len(forges)==len(set(forges)) and all(name in ('FORGEJO','GITHUB','GITLAB') for name in forges),'session-delivery-plan-invalid',409)
    keys=['version','version-projection','commit']+['forge:'+name for name in forges]
    if plan.get('project_version_after_commit'):
        keys.insert(3, 'project-version')
    if plan['docker']:keys.append('build:docker')
    if plan['debian']:keys.append('build:debian')
    if plan['docker'] or plan['debian']:keys += ['release:'+name for name in forges]
    keys += ['verify:'+name for name in forges]
    if plan.get('package_identity'):keys.append('verify:package')
    return keys+['retire']


def _delivery_view(delivery):
    public={'error','commit','branch','tag','version','exit_code','verified','reason','source_mode','source_commit','executed','kind','builder','publisher','progress','details','written','blocked_by'}
    return {'version':delivery.version or None,'state':delivery.state,'scope':delivery.plan.get('scope','change'),'commit':delivery.commit_oid or None,
            'git_only':delivery.plan.get('git_only',False),'preserve_version':delivery.plan.get('preserve_version',False),
            **({'publication_workspace': delivery.plan['publication_workspace']} if 'publication_workspace' in delivery.plan else {}),
            **({'changelog_projection': delivery.plan['changelog_projection']} if 'changelog_projection' in delivery.plan else {}),
            'steps':[{'key':step.key,'state':step.state,'receipt':{key:value for key,value in step.receipt.items() if key in public}} for step in delivery.steps.order_by('pk')]}


def _publish_delivery(delivery_id):
    from django.db import transaction
    from .core.models import GitDelivery,Project,ProjectMetadataProjection
    project_id=GitDelivery.objects.values_list('project_id',flat=True).get(pk=delivery_id)
    with transaction.atomic():
        project=Project.objects.select_for_update().get(pk=project_id)
        delivery=GitDelivery.objects.get(pk=delivery_id)
        view=_delivery_view(delivery)
        from .notifications import delivery_notification
        delivery_notification(delivery,view)
        if GitDelivery.objects.filter(project=project, pk__gt=delivery.pk).exists():
            return
        snapshot=dict(project.public_metadata or {})
        if snapshot.get('git_delivery')!=view:
            snapshot['git_delivery']=view
            snapshot['revision']=int(snapshot.get('revision',0))+1
            project.public_metadata=snapshot
            project.save(update_fields=['public_metadata'])
            ProjectMetadataProjection.objects.update_or_create(pk=project.pk,defaults={'public_metadata':snapshot})


def _observed_delivery_step(step):
    delivery = step.delivery
    if reference := delivery.plan.get('recovery_publication_ref'):
        delivery.plan = {**delivery.plan, 'publication_ref': reference, 'recovery_intent': reference}
    return delivery


def _record_step(delivery_id, key, state, receipt):
    from django.db import transaction
    from .core.models import GitDeliveryStep
    from .delivery_reservations import claim, release_step
    with transaction.atomic():
        step=GitDeliveryStep.objects.select_for_update().get(delivery_id=delivery_id,key=key)
        allowed={'PENDING':('RUNNING','SKIPPED'),'RUNNING':('COMPLETED','FAILED','UNKNOWN')}
        require(state in allowed.get(step.state,()),'session-delivery-step-state-invalid',409)
        if state == 'RUNNING':
            claim(step.delivery, key)
        step.state=state
        if receipt is not None:step.receipt={**step.receipt,**receipt}
        step.save(update_fields=['state','receipt','updated'])
        if state in ('COMPLETED', 'FAILED'):
            release_step(delivery_id, key)
        from .stage_substeps import delivery_step
        linked=delivery_step(_observed_delivery_step(step),key,state,step.receipt)
        if linked:step.stage_iteration=linked;step.save(update_fields=['stage_iteration'])


def _set_step(delivery_id, key, state, receipt=None):
    # La projection peut échouer après le commit de la transition. Les deux
    # transactions sont reprises séparément, sans repasser par l'envoi Git.
    _retry_initial_delivery_transaction(_record_step, delivery_id, key, state, receipt)
    _retry_initial_delivery_transaction(_publish_delivery, delivery_id)


def _update_step_receipt(delivery_id, key, receipt):
    _retry_initial_delivery_transaction(_record_step_dispatch, delivery_id, key, receipt)


def _record_step_dispatch(delivery_id, key, receipt):
    from django.db import transaction
    from .core.models import GitDeliveryStep
    from .delivery_reservations import record_dispatch
    with transaction.atomic():
        step=GitDeliveryStep.objects.select_for_update().get(delivery_id=delivery_id,key=key)
        require(step.state=='RUNNING','session-delivery-step-state-invalid',409)
        step.receipt=receipt;step.save(update_fields=['receipt','updated'])
        record_dispatch(delivery_id, key, receipt)
        from .stage_substeps import delivery_step
        delivery_step(_observed_delivery_step(step),key,step.state,receipt)


def _start_reserved_step(delivery, key):
    """Diffère une étape sans effet et garde l'intention sur le même reçu."""
    from django.db import transaction
    from .core.commands import event
    from .core.models import GitDelivery, GitDeliveryStep

    try:
        _set_step(delivery.pk, key, 'RUNNING', {'blocked_by': None} if delivery.concurrent else None)
    except Refused as error:
        if not delivery.concurrent or error.code != 'session-delivery-resource-held':
            raise
        with transaction.atomic():
            row = GitDelivery.objects.select_for_update().get(pk=delivery.pk, state='RUNNING')
            require(row.commit_oid and not row.steps.filter(state__in=('RUNNING', 'UNKNOWN')).exists(),
                    'session-delivery-wait-effects-protected')
            GitDeliveryStep.objects.filter(delivery=row, key=key, state='PENDING').update(
                receipt={'blocked_by': error.details},
            )
            row.plan = {**row.plan, 'waiting_step': key}
            row.state = 'PENDING'
            row.save(update_fields=['plan', 'state', 'updated'])
            event(row.run, 'delivery-resource-waiting', {'step': key, 'blocked_by': error.details})
        _retry_initial_delivery_transaction(_publish_delivery, delivery.pk)
        return False
    return True


def dispatch_waiting():
    """Le superviseur reprend uniquement des continuations attestées sans effet en vol."""
    import os
    from django.db import transaction
    from .connector_process import identity
    from .core.models import GitDelivery
    from .delivery_reservations import blocked_by
    from .core.debian_release_recovery import recover_pending

    recover_pending()
    candidates = GitDelivery.objects.filter(
        concurrent=True, state='PENDING', plan__has_key='waiting_step',
        run__state__in=('WORKING', 'FINALIZATION_PENDING'), run__suspension='',
    ).order_by('updated', 'pk').values_list('pk', flat=True)[:20]
    for delivery_id in list(candidates):
        dependency = None
        with transaction.atomic():
            row = GitDelivery.objects.select_for_update().filter(pk=delivery_id, state='PENDING').first()
            step = row.plan.get('waiting_step') if row else None
            if not step:
                continue
            block = blocked_by(row, step)
            if block:
                dependency = block.get('delivery_id')
                row.save(update_fields=['updated'])
            else:
                executor = identity(os.getpid())
                if executor is not None:
                    row.plan = {**row.plan, 'resume_committed': True}
                    del row.plan['waiting_step']
                    row.executor = executor
                    row.save(update_fields=['plan', 'executor', 'updated'])
                    transaction.on_commit(lambda key=delivery_id: _launch_delivery(key))
        if dependency is not None:
            _reconcile_forge_delivery(dependency)


def _reconcile_forge_delivery(delivery_id):
    """Adopte des effets Git observés et conserve les preuves du reçu initial."""
    import os
    from django.db import transaction
    from .connector_process import identity
    from .core.commands import event
    from .core.models import GitDelivery
    from .delivery_reservations import release_step

    row = GitDelivery.objects.filter(pk=delivery_id, concurrent=True, state='UNKNOWN',
                                     run__state__in=('WORKING', 'FINALIZATION_PENDING'),
                                     run__suspension='').select_related('project', 'run__actor').first()
    if row is None or not row.run.actor.active or not row.commit_oid or not row.tag_oid:
        return
    uncertain = list(row.steps.filter(state='UNKNOWN'))
    if not uncertain or any(not item.key.startswith('forge:') for item in uncertain):
        return
    observed = {}
    for step in uncertain:
        target = next((target for target in row.plan['forges'] if step.key == 'forge:' + target['name']), None)
        if target is None or step.receipt.get('commit') != row.commit_oid or step.receipt.get('tag_oid') != row.tag_oid:
            return
        try:
            observed[step.key] = verify_version(
                row.project, target['name'], row.version, row.commit_oid, row.tag_oid,
                target['signature'], target['branch'],
            )
        except Refused:
            return
    executor = identity(os.getpid())
    if executor is None:
        return
    with transaction.atomic():
        current = GitDelivery.objects.select_for_update().get(pk=row.pk)
        if current.state != 'UNKNOWN' or current.plan != row.plan or current.executor != row.executor:
            return
        steps = {step.key: step for step in current.steps.select_for_update().all()}
        if any(steps[prior.key].state != 'UNKNOWN' or steps[prior.key].receipt != prior.receipt for prior in uncertain):
            return
        if any(step.state in ('RUNNING', 'FAILED') or step.state == 'UNKNOWN' and step.key not in observed
               for step in steps.values()):
            return
        for key, proof in observed.items():
            step = steps[key]
            event(row.run, 'delivery-forge-effect-reconciled', {
                'delivery_id': row.pk, 'step': key, 'original_receipt': step.receipt, 'proof': proof,
            })
            step.state = 'COMPLETED'
            step.receipt = {**step.receipt, **proof, 'reconciled': True}
            step.save(update_fields=['state', 'receipt', 'updated'])
            from .stage_substeps import delivery_step
            delivery_step(current, key, step.state, step.receipt)
            release_step(current.pk, key)
        current.state = 'PENDING'
        current.plan = {**current.plan, 'resume_committed': True}
        current.executor = executor
        current.save(update_fields=['state', 'plan', 'executor', 'updated'])
        transaction.on_commit(lambda: _launch_delivery(current.pk))


def _set_delivery_state(delivery_id,state,*,worker_interruption=None):
    from django.db import transaction
    from .core.models import Event,GitDelivery
    with transaction.atomic():
        delivery=GitDelivery.objects.select_for_update().get(pk=delivery_id)
        if delivery.state=='COMPLETED' and state!='COMPLETED':return
        delivery.state=state;delivery.save(update_fields=['state','updated'])
        if state in ('COMPLETED', 'FAILED'):
            from .delivery_reservations import release_known_legacy
            release_known_legacy(delivery_id)
        if worker_interruption is not None:
            from .undispatched_delivery_recovery import WORKER_INTERRUPTED
            active = list(delivery.steps.filter(state='RUNNING').values_list('key', flat=True))
            if delivery.concurrent:
                for step in delivery.steps.select_for_update().filter(
                        state='RUNNING', key__startswith='forge:'):
                    step.state = 'UNKNOWN'
                    step.receipt = {**step.receipt, 'error': 'worker-interrupted'}
                    step.save(update_fields=['state', 'receipt', 'updated'])
            Event.objects.create(project=delivery.project, run=delivery.run, kind=WORKER_INTERRUPTED,
                                 data={**worker_interruption, 'delivery_id':delivery.pk,
                                       'executor':delivery.executor, 'plan_digest':digest(delivery.plan),
                                       'active_steps':active})
    if state in ('COMPLETED','PARTIAL','FAILED','UNKNOWN'):
        from .stage_substeps import phase
        reference=delivery.plan.get('recovery_publication_ref') or delivery.plan.get('publication_ref')
        if reference:
            phase(delivery.run,'publication',reference,'COMPLETED' if state=='COMPLETED' else 'UNKNOWN' if state=='UNKNOWN' else 'FAILED',{'delivery_id':delivery.pk,'state':state})
    _publish_delivery(delivery_id)


def _launch_delivery(delivery_id):
    import threading
    try:
        threading.Thread(target=_delivery_worker,args=(delivery_id,),name='cab-session-delivery',daemon=True).start()
    except RuntimeError:
        _set_delivery_state(delivery_id,'UNKNOWN')


def start_delivery(actor, run, version, connector_id, *, complete=False, stage_authorized=False):
    """Cadre une livraison ; aucune étape n'est rejouée pour une même version."""
    import os
    from django.db import IntegrityError,transaction
    from .connector_process import identity as process_identity
    from .core.commands import no_pending,revision,run_scope,working
    from .core.models import FinalizationPlan,GitDelivery,GitDeliveryStep,GitFileReservation,GitSessionIndex,Operation,Project
    from .project_metadata import synchronize
    from .preexisting_git import git_guard
    from .version_skill import require_versioned

    from .stage_protocol import enabled, require_git_publication_stage
    require(not enabled(run) or stage_authorized,'stage-use-publication-begin')
    require_git_publication_stage(run)
    scope = 'project' if complete else 'change'
    contract = FinalizationPlan.objects.filter(run=run).first()
    require(contract is not None and contract.policy.get('nature') == 'delivery', 'session-delivery-not-authorized', 403)
    behavior = delivery_behavior(run, scope, contract.policy)
    preserve = behavior['preserve_version']
    from .stage_reservations import current as current_stage, project_version_resource, require_uses
    update_project_version = current_stage(run).get('cab', {}).get('project_version_after_commit') is True
    require(not update_project_version or not preserve, 'session-version-preserved', 409)
    version = publication_version(run, version, preserve)
    existing=GitDelivery.objects.filter(run=run,version=version).first()
    retry = publication_retry(existing)
    if existing is not None and not retry:
        require((existing.plan.get('scope')=='project')==complete,'session-delivery-scope-conflict',409)
        require(all(existing.plan.get(key, False) == flag for key, flag in behavior.items()),
                'session-delivery-mandates-changed', 409)
        return delivery_status(actor,run,version,connector_id)
    from .ted_host import require_report, require_reported_sources, state as ted_state
    require_report(run)
    require_reported_sources(run, ted_state(run).get('files', ()))
    from .package_versions import require_aligned
    if version:
        from .git_workspaces import source_root
        require_aligned(run.project.root if preserve else source_root(run), version)
    if preserve:
        selection = {'version': version or None, 'selected_by': 'NV'}
    else:
        require_versioned(run, version, policy=contract.policy)
        selection = existing.plan['version_selection'] if retry else delivery_version_selection(actor,run,version)
    if run.cycle_steps == 12 and not preserve:
        from .version_skill import require_acknowledged
        require_acknowledged(run)
        active_policy=version_policy(run)
        require((selection.get('previous_version')==active_policy['current_version']
                 or update_project_version and active_policy['current_version'] == version)
                and selection.get('policy')==active_policy['numeric_components'],
                'session-delivery-version-selection-stale',409)
    if update_project_version:
        require_uses(run, resources=[project_version_resource(run)])
    working(run)
    require(no_pending(run),'session-git-effect-unresolved',409)
    index=GitSessionIndex.objects.filter(change_id=run.change_record_id,session_id=run.coding_session_id).first()
    require(index is not None and index.state=='OPEN','session-delivery-index-invalid',409)
    from .session_git import delivery_files
    reservations=delivery_files(index)
    require(reservations,'session-git-reservation-required',409)
    modern=run.configuration.get('cycle_profile')=='publication-12-v1'
    from .change_stage_metrics import statistics_at_closure
    deferred=statistics_at_closure(run)
    with (git_guard() if complete or deferred else nullcontext()):
        if index.origin.get('unborn_recovery'):
            from .unborn_index_recovery import require_publication_guard

            require_publication_guard(run, index, version)
        git_plan=preflight_commit(run.project,index,version,reservations,complete=complete,
                                  without_tag=preserve,**publication_report_options(run))
        from .publication_changelog import require_publication
        require_publication(run, run.configuration.get('stage_protocol', {}).get('active', {}).get('11'),
                            git_plan['paths'])
    current_revision=revision(run)
    validations=Operation.objects.filter(run=run,state='COMPLETED',source_revision=current_revision).order_by('-updated')[:50]
    from .core.run_evidence import all_checks_qualified
    require(any(op.receipt.get('exit_code')==0 and (op.request.get('phase') in ('test','verify','verification')
                or isinstance(op.request.get('host_authorization'),dict)) for op in validations)
            or all_checks_qualified(run, current_revision), 'session-git-validation-required', 409)
    from .stage_actions import mandates_for
    preserve_cicdf_config = (
        complete and modern and not behavior['git_only']
        and 'CICDF' in {code.upper() for code in mandates_for(run)}
    )
    if not preserve_cicdf_config:
        synchronize(run.project_id,include_forges=True,include_git=False)
    project=Project.objects.get(pk=run.project_id)
    policy = delivery_release_policy(run, version)
    concurrent = bool(preserve_cicdf_config and update_project_version)
    plan=delivery_preflight(project,version,defer_releases=bool(policy and policy.data.get('defer_releases') is True),
                            allow_current_version=update_project_version,concurrent=concurrent,**behavior)
    from .publication_changelog import require_artifact_publication
    require_artifact_publication(run.configuration.get('stage_protocol', {}).get('active', {}).get('11'),
                                 publishes_artifacts(plan))
    if behavior['git_only']:
        require(plan['forges'], 'session-delivery-publication-missing', 409)
        if preserve:
            plan['recover_attested_forges'] = True
    plan['evidence_producer']=(policy.data.get('evidence_producer') if policy else None) or ensure_delivery_producer(project)
    plan['package_identity']=package_proof_required(plan,contract.policy['requirements'])
    from .core.models import EvidenceProducer
    require(EvidenceProducer.objects.filter(pk=plan['evidence_producer'],project=project,active=True,actor__active=True,actor__uid=0,actor__role='collector',kinds__contains=['publication']).exists(),'session-delivery-producer-invalid',409)
    require(any(rule.get('kind')=='publication' and rule.get('producer')==plan['evidence_producer'] for rule in contract.policy.get('requirements',[])),'session-delivery-producer-rule-missing',409)
    if plan['debian'] or plan['docker']:
        require(BUILD_STRATEGY=='working-tree','session-delivery-build-policy-unavailable',409)
    plan['version_selection']=selection
    plan['source_revision']=current_revision
    plan['git']=git_plan
    plan['scope']=scope
    if modern and complete and (not retry or existing.plan.get('full_publication_worktree')):
        plan['full_publication_worktree'] = True
    executor=process_identity(os.getpid())
    require(executor is not None,'session-delivery-worker-unavailable',409)
    try:
        with (git_guard() if modern else nullcontext()), transaction.atomic():
            Project.objects.select_for_update(no_key=True).get(pk=run.project_id)
            from .delivery_reservations import check_admission
            check_admission(project, concurrent=concurrent, existing=existing if retry else None)
            from .project_artifacts import require_available
            if (plan['debian'] or plan['docker']) and not concurrent:
                require_available(project)
            current=run_scope(actor,run.run_id,run.project_id,lock=True);working(current)
            from .requested_effects import pending
            require(not pending(current), 'session-effect-unresolved', 409)
            require(delivery_behavior(current, scope, contract.policy) == behavior,
                    'session-delivery-mandates-changed', 409)
            from .core.connectors import lock_worker_binding
            lock_worker_binding(actor,connector_id,current)
            locked_index=GitSessionIndex.objects.select_for_update().get(pk=index.pk)
            require(locked_index.state=='OPEN' and not locked_index.effects.filter(state__in=['INTENT','RUNNING','UNKNOWN']).exists(),'session-git-effect-unresolved',409)
            require(_index_digest(locked_index.index_path,current.project.owner_uid)==git_plan['index_digest'],'session-delivery-index-changed',409)
            require(revision(current)==current_revision,'session-delivery-source-changed',409)
            if preserve_cicdf_config:
                plan['cicdf_prepared_version'] = True
                if concurrent:
                    plan['isolated_artifacts'] = True
            if modern and not preserve and not plan.get('git_only'):
                from pathlib import Path
                from .git_workspaces import source_root
                if source_root(current) != Path(current.project.root):
                    plan['worktree_version'] = True
            preparation = prepared_version_event(current, version) if uses_prepared_version(plan) else None
            if modern:
                from .publication_boundary import prepare
                boundary=prepare(current,commit_reports=not deferred)
                if not deferred:
                    plan['statistics_job']=boundary['statistics_job']
                    plan['separate_reports']=True
                plan['publication_ref']=boundary['publication_ref']
            if update_project_version:
                require_uses(current, resources=[project_version_resource(current)])
                plan['project_version_after_commit'] = True
            if retry:
                delivery = GitDelivery.objects.select_for_update().get(pk=existing.pk, run=current)
                old = delivery.plan
                require(publication_retry(delivery) and old == existing.plan
                        and locked_index.pk == delivery.git_index_id
                        and plan['publication_ref'] != old['publication_ref'],
                        'worktree-delivery-reconciliation-snapshot-divergent', 409)
                if before_effect_retry(delivery):
                    from .undispatched_delivery_recovery import missing_preparation_failure, unstarted_steps
                    steps = delivery.steps.values('key', 'state', 'receipt')
                    late_preparation = old['before_effect_reconciliation'].get('reason') == 'missing-version-preparation'
                    retryable_steps = missing_preparation_failure(delivery, list(steps)) if late_preparation else unstarted_steps(list(steps))
                    forge_identity = lambda value: [(item['name'], item['signature'], item['branch']) for item in value]
                    require(retryable_steps
                            and set(steps.values_list('key',flat=True)) == set(_delivery_keys(plan))
                            and plan['scope'] == old['scope']
                            and forge_identity(plan['forges']) == forge_identity(old['forges']),
                            'unstarted-delivery-retry-divergent', 409)
                    if late_preparation:
                        recovery = old['before_effect_reconciliation']
                        require(preparation is not None and preparation.pk == recovery['preparation_event'],
                                'unstarted-delivery-preparation-divergent', 409)
                        if recovery['resume_stage'] == 7:
                            require(any(op.created >= preparation.created and op.receipt.get('exit_code') == 0
                                        and (op.request.get('phase') in ('test', 'verify', 'verification')
                                             or isinstance(op.request.get('host_authorization'), dict))
                                        for op in validations), 'session-git-validation-required', 409)
                        else:
                            require(plan['source_revision'] == old['source_revision'] and digest(plan['git']) == digest(old['git']),
                                    'unstarted-delivery-retry-divergent', 409)
                        require(plan['git']['head'] == old['git']['head'] and plan['git']['branch'] == old['git']['branch']
                                and plan['forges'] == old['forges'] and plan['env_sha256'] == old['env_sha256'],
                                'unstarted-delivery-retry-divergent', 409)
                        version_step = delivery.steps.select_for_update().get(key='version', state='FAILED')
                        version_step.state, version_step.receipt = 'PENDING', {}
                        version_step.save(update_fields=['state', 'receipt', 'updated'])
                    receipt_key, event_kind = 'before_effect_reconciliation', 'unstarted-delivery-readmitted'
                else:
                    require(plan.get('worktree_version') and plan['env_sha256'] == old['env_sha256']
                            and plan['git']['head'] == old['git']['head']
                            and plan['git']['branch'] == old['git']['branch'] and plan['forges'] == old['forges'],
                            'worktree-delivery-reconciliation-snapshot-divergent', 409)
                    receipt_key, event_kind = 'worktree_reconciliation', 'worktree-version-delivery-readmitted'
                plan[receipt_key] = old[receipt_key]
                delivery.state, delivery.executor, delivery.plan = 'PENDING', executor, plan
                delivery.save(update_fields=['state', 'executor', 'plan', 'updated'])
                from .core.commands import event
                event(current, event_kind,
                      {'delivery_id':delivery.pk, 'preserved_receipt':old[receipt_key],
                       'publication_ref':plan['publication_ref'], 'source_revision':current_revision})
            else:
                prior_reconciled = GitDelivery.objects.filter(
                    run=current, state='FAILED', plan__before_effect_reconciliation__state='FAILED_NO_EFFECTS',
                ).exclude(version=version).order_by('-pk').first()
                if prior_reconciled is not None:
                    plan['prior_unstarted_delivery'] = prior_reconciled.plan['before_effect_reconciliation']
                delivery,created=GitDelivery.objects.get_or_create(project_id=current.project_id,run=current,version=version,defaults={'git_index':locked_index,'state':'PENDING','executor':executor,'plan':plan,'concurrent':concurrent,'origin':{'run_id':current.run_id,'session_id':current.session_id}})
                if not created:
                    return _delivery_view(delivery)
                keys=_delivery_keys(plan)
                GitDeliveryStep.objects.bulk_create([GitDeliveryStep(delivery=delivery,key=key,state='PENDING') for key in keys])
            transaction.on_commit(lambda:_launch_delivery(delivery.pk))
    except IntegrityError as error:
        raise Refused('session-delivery-active',409) from error
    _publish_delivery(delivery.pk)
    delivery.refresh_from_db()
    return _delivery_view(delivery)


def _retire_index(delivery_id, *, reconciled=False):
    from django.db import connection
    require(not connection.in_atomic_block,'session-delivery-transaction-invalid',409)
    with connection.cursor() as cursor:cursor.execute('SELECT pg_advisory_lock(%s,%s)',[7348501,7348502])
    try:return _retire_index_locked(delivery_id, reconciled=reconciled)
    finally:
        with connection.cursor() as cursor:cursor.execute('SELECT pg_advisory_unlock(%s,%s)',[7348501,7348502])


def _retire_index_locked(delivery_id, *, reconciled=False):
    """Conserve une copie de secours jusqu'au reçu durable de retrait."""
    import os,stat,subprocess
    from pathlib import Path
    from django.db import connection,transaction
    from .core.commands import digest,event
    from .core.models import GitDelivery,GitDeliveryStep,GitSessionEffect,GitSessionIndex
    from .git_commit_remove import context
    from .session_git import _index_path

    require(not connection.in_atomic_block,'session-delivery-transaction-invalid',409)
    with transaction.atomic():
        delivery=GitDelivery.objects.select_for_update(of=('self',)).select_related('run__actor','project').get(pk=delivery_id)
        require(delivery.state=='RUNNING' and delivery.run_id is not None,'session-delivery-step-state-invalid',409)
        preserve = delivery.plan.get('preserve_version', False)
        if not preserve:
            version_tuple(delivery.version)
        require(set(delivery.steps.values_list('key',flat=True))==set(_delivery_keys(delivery.plan)),'session-delivery-plan-invalid',409)
        require(not delivery.steps.exclude(key='retire').exclude(state__in=['COMPLETED','SKIPPED']).exists(),'session-delivery-not-finished',409)
        index=GitSessionIndex.objects.select_for_update().get(pk=delivery.git_index_id)
        require(index.state=='COMMITTED' and not index.effects.filter(state__in=['INTENT','RUNNING','UNKNOWN']).exists(),'session-git-effect-unresolved',409)
        from .git_commit_remove import OID
        require(index.keep_ref=='refs/cab/session-index/'+Path(index.index_path).stem and isinstance(index.keep_oid,str) and OID.fullmatch(index.keep_oid),'session-delivery-index-invalid',409)
        original_digest=delivery.steps.get(key='commit').receipt.get('session_index_digest','')
        require(isinstance(original_digest,str) and re.fullmatch(r'[a-f0-9]{64}',original_digest),'session-delivery-index-invalid',409)
        expected=original_digest
        if reconciled:
            options,env=context(delivery.project)
            kept=_git(delivery.project,options,env,'rev-parse','--verify',index.keep_ref)
            require(kept.returncode==0 and kept.stdout.decode().strip()==index.keep_oid
                    and _git(delivery.project,options,{**env,'GIT_INDEX_FILE':index.index_path,'GIT_OPTIONAL_LOCKS':'0'},
                             'diff','--cached','--quiet',index.keep_oid,'--').returncode==0,
                    'session-delivery-index-changed',409)
            expected=_index_digest(index.index_path,delivery.project.owner_uid)
        step=GitDeliveryStep.objects.select_for_update().get(delivery=delivery,key='retire')
        require(step.state=='PENDING','session-delivery-step-state-invalid',409)
        request_id='delivery-'+str(delivery.pk)+'-retire'
        effect=GitSessionEffect.objects.create(run=delivery.run,git_index=index,origin={'run_id':delivery.run.run_id,'session_id':delivery.run.session_id},request_id=request_id,request_digest=digest({'operation':'retire','digest':expected}),state='RUNNING')
        backup_name=Path(index.index_path).name+'.retired-'+str(effect.pk)
        effect.receipt={'backup_name':backup_name,'index_digest':expected,'commit_index_digest':original_digest,'keep_ref':index.keep_ref,'keep_oid':index.keep_oid,'base_ref':'refs/cab/session-base/'+Path(index.index_path).stem,'base_oid':index.base_head,'cleanup_pending':True};effect.save(update_fields=['receipt','updated'])
        step.state='RUNNING';step.save(update_fields=['state','updated'])
        index.state='RETIRING';index.save(update_fields=['state','updated'])
    parent=None;backup_identity=None;mutated=False
    try:
        options,env=context(delivery.project)
        from .session_git import _reference_hook_safe
        _reference_hook_safe(delivery.project,options,env)
        if preserve:
            ref, oid = _head(delivery.project, options, env)
            require(oid == delivery.commit_oid or delivery.plan.get('separate_reports') and
                    reports_only_between(delivery.project, options, env, delivery.commit_oid, oid),
                    'session-delivery-head-changed', 409)
        else:
            ref, oid = 'refs/tags/'+delivery.version, delivery.tag_oid
            tag = _git(delivery.project,options,env,'rev-parse','--verify',ref)
            target = _git(delivery.project,options,env,'rev-parse','--verify',ref+'^{commit}')
            require(tag.returncode==0 and target.returncode==0 and tag.stdout.decode('ascii','strict').strip()==oid and target.stdout.decode('ascii','strict').strip()==delivery.commit_oid,'session-delivery-tag-changed',409)
        path=_index_path(delivery.project,index,options,env)
        require(path==index.index_path and _index_digest(path,delivery.project.owner_uid)==expected,'session-delivery-index-changed',409)
        parent=Path(path).parent;name=Path(path).name
        dirfd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:
            info=os.stat(name,dir_fd=dirfd,follow_symlinks=False)
            require(stat.S_ISREG(info.st_mode) and info.st_uid==delivery.project.owner_uid and info.st_nlink==1,'session-delivery-index-invalid',409)
            require(_index_digest(path,delivery.project.owner_uid)==expected,'session-delivery-index-changed',409)
            again=os.stat(name,dir_fd=dirfd,follow_symlinks=False)
            require((info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns)==(again.st_dev,again.st_ino,again.st_size,again.st_mtime_ns,again.st_ctime_ns),'session-delivery-index-changed',409)
            mutated=True
            os.link(name,backup_name,src_dir_fd=dirfd,dst_dir_fd=dirfd,follow_symlinks=False)
            backup_identity=(info.st_dev,info.st_ino);os.fsync(dirfd)
            commands=['start',f'verify {ref} {oid}',f'delete {index.keep_ref} {index.keep_oid}']
            if index.base_head:commands.append(f'delete refs/cab/session-base/{Path(index.index_path).stem} {index.base_head}')
            commands.extend(['prepare','commit'])
            deleted=subprocess.run(['/usr/bin/git','-C',delivery.project.root,'update-ref','--stdin'],input=('\n'.join(commands)+'\n').encode('ascii'),cwd='/',env=env,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=120,**options)
            require(deleted.returncode==0,'session-git-effect-unresolved',409)
            os.unlink(name,dir_fd=dirfd);os.fsync(dirfd)
        finally:os.close(dirfd)
    except (OSError,UnicodeError,Refused) as error:
        code='session-git-effect-unresolved' if mutated else getattr(error,'code','session-delivery-index-invalid')
        with transaction.atomic():
            GitSessionEffect.objects.filter(pk=effect.pk,state='RUNNING').update(state='UNKNOWN' if mutated else 'FAILED')
            GitSessionIndex.objects.filter(pk=index.pk).update(state='UNKNOWN' if mutated else 'COMMITTED')
            GitDeliveryStep.objects.filter(pk=step.pk,state='RUNNING').update(state='UNKNOWN' if mutated else 'FAILED',receipt={'error':code})
        raise Refused(code,409) from error
    with transaction.atomic():
        index=GitSessionIndex.objects.select_for_update().get(pk=index.pk)
        index.state='RETIRED';index.save(update_fields=['state','updated'])
        effect=GitSessionEffect.objects.select_for_update().get(pk=effect.pk)
        effect.state='COMPLETED';effect.receipt={**effect.receipt,'state':'COMPLETED','request_id':request_id};effect.save(update_fields=['state','receipt','updated'])
        GitDeliveryStep.objects.filter(pk=step.pk,state='RUNNING').update(state='COMPLETED',receipt={'verified':True})
        event(delivery.run,'git-session-index-retired',{'request_id':request_id})
    try:
        backup=str(parent/backup_name)
        info=os.lstat(backup)
        require((info.st_dev,info.st_ino)==backup_identity and _index_digest(backup,delivery.project.owner_uid)==expected,'session-delivery-index-changed',409)
        os.unlink(backup)
        dirfd=os.open(parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(dirfd)
        finally:os.close(dirfd)
        with transaction.atomic():
            effect=GitSessionEffect.objects.select_for_update().get(pk=effect.pk)
            effect.receipt={**effect.receipt,'cleanup_pending':False};effect.save(update_fields=['receipt','updated'])
    except (OSError,Refused) as error:
        raise Refused('session-delivery-index-cleanup-pending',409) from error
    _publish_delivery(delivery_id)


def prepared_version_event(run, version):
    from .core.models import Event

    event = Event.objects.filter(run=run, kind='package-version-prepared',
                                 data__receipt__version=version,
                                 data__receipt__aligned=True).order_by('-pk').first()
    require(event is not None, 'session-delivery-worktree-version-unprepared', 409)
    require(not Event.objects.filter(run=run, kind='package-version-preparing', pk__gt=event.pk).exists(),
            'package-version-outcome-unknown', 409)
    return event


def worktree_version_receipt(run, plan, version):
    from pathlib import Path
    from .git_workspaces import source_root
    from .package_versions import require_aligned

    root = source_root(run)
    cicdf = plan.get('cicdf_prepared_version') is True and plan.get('scope') == 'project'
    require(cicdf or root != Path(run.project.root), 'session-delivery-worktree-version-required', 409)
    prepared_version_event(run, version)
    require_aligned(root, version)
    observed = file_operation(run.project, {'op': 'env-read'})['digest']
    require(observed == plan['env_sha256'], 'session-delivery-config-changed', 409)
    return {'version': version, 'previous': plan['version_selection']['previous_version'],
            'before_sha256': observed, 'after_sha256': observed,
            'source': 'prepared-project' if cicdf else 'worktree'}


def require_project_version_reservation(run):
    from .stage_reservations import current, project_version_resource, require_uses

    require(current(run).get('stage') == 11, 'project-version-publication-stage-required', 409)
    require_uses(run, resources=[project_version_resource(run)])


def align_committed_project_version(delivery):
    from .project_metadata import synchronize

    delivery_id = delivery.pk
    require(bool(delivery.commit_oid), 'project-version-local-commit-required', 409)
    step = delivery.steps.get(key='project-version')
    if step.state == 'COMPLETED':
        snapshot = file_operation(delivery.project, {'op': 'env-read'})
        if delivery.concurrent:
            require(configuration_digest(snapshot['content']) == delivery.plan['artifact_config_digest'],
                    'session-delivery-config-changed', 409)
            return snapshot['digest']
        observed = snapshot['digest']
        require(observed == step.receipt.get('after_sha256'), 'session-delivery-config-changed', 409)
        return observed

    _set_step(delivery_id, 'project-version', 'RUNNING')
    try:
        require_project_version_reservation(delivery.run)
        expected = step.receipt.get('after_sha256') or delivery.plan['env_sha256']
        receipt = update_version(delivery.project, delivery.version, expected, allow_current=True)
        if step.receipt.get('after_sha256'):
            receipt = {key: step.receipt[key] for key in receipt}
        _update_step_receipt(delivery_id, 'project-version', receipt)
        try:
            snapshot, observed, _ = synchronize(
                delivery.project_id, include_forges=False, include_git=False,
                verify_source=True, migrate_source=False)
        except Exception as error:
            raise Refused('version-projection-unavailable', 409) from error
        require(observed == receipt['after_sha256']
                and snapshot.get('values', {}).get('PROJECT_VERSION') == delivery.version,
                'version-projection-unavailable', 409)
    except Refused as error:
        uncertain = error.code in ('forge-file-outcome-uncertain', 'session-delivery-result-unknown')
        _set_step(delivery_id, 'project-version', 'UNKNOWN' if uncertain else 'FAILED',
                  {'error': error.code})
        _set_delivery_state(delivery_id, 'UNKNOWN' if uncertain else 'PARTIAL')
        return None

    _set_step(delivery_id, 'project-version', 'COMPLETED', {**receipt, 'verified': True})
    from .stage_reservations import release_project_version

    if not delivery.concurrent:
        release_project_version(delivery.run)
    return receipt['after_sha256']


def _resume_project_version_worker(delivery_id, commit_receipt):
    from django.db import close_old_connections

    close_old_connections()
    try:
        _continue_after_commit(delivery_id, commit_receipt)
    except Exception:
        _set_delivery_state(delivery_id, 'UNKNOWN')
    finally:
        close_old_connections()


def resume_project_version(actor, data):
    """Reprendre le seul alignement après un échec connu, sur le reçu d’origine."""
    import os
    import threading
    from django.db import transaction
    from .connector_process import identity
    from .core import commands as c
    from .core.models import Event, GitDelivery
    from .git_commit_remove import context
    from .preexisting_git import git_guard

    require(actor.active and actor.role == 'admin' and actor.uid == 0,
            'project-version-recovery-admin-required', 403)
    require(set(data) == {'action', 'project_id', 'run_id', 'delivery_id', 'request_id', 'authorization'}
            and type(data['delivery_id']) is int
            and isinstance(data['authorization'], str) and 20 <= len(data['authorization']) <= 4000,
            'project-version-recovery-input-invalid', 400)
    key = c.identifier(data['request_id'])
    with git_guard(), transaction.atomic():
        run = c.run_scope(actor, data['run_id'], data['project_id'], owner=False, lock=True)
        row = GitDelivery.objects.select_for_update().get(pk=data['delivery_id'], run=run)
        prior = Event.objects.filter(run=run, kind='project-version-resume-admitted', data__request_id=key).first()
        if prior:
            require(prior.data['fingerprint'] == c.digest(data), 'session-delivery-request-conflict', 409)
            return _delivery_view(row)
        c.working(run)
        require(row.state == 'PARTIAL' and row.plan.get('project_version_after_commit')
                and row.commit_oid and row.tag_oid, 'project-version-recovery-state-protected', 409)
        require_project_version_reservation(run)
        steps = {step.key: step for step in row.steps.select_for_update()}
        failed = steps['project-version']
        require(failed.state == 'FAILED' and steps['commit'].state == 'COMPLETED'
                and all(step.state == 'PENDING' for name, step in steps.items()
                        if name not in ('version', 'version-projection', 'commit', 'project-version')),
                'project-version-recovery-effects-protected', 409)
        require(not GitDelivery.objects.filter(project=run.project,
                    state__in=('PENDING', 'RUNNING', 'PARTIAL', 'UNKNOWN')).exclude(pk=row.pk).exists(),
                'session-delivery-active', 409)
        options, env = context(row.project)
        branch, head = _head(row.project, options, env)
        tag = _git(row.project, options, env, 'rev-parse', '--verify', 'refs/tags/' + row.version)
        require(branch == row.plan['git']['branch'] and head == row.commit_oid and tag.returncode == 0
                and tag.stdout.decode('ascii').strip() == row.tag_oid, 'session-delivery-head-changed', 409)
        expected = failed.receipt.get('after_sha256') or row.plan['env_sha256']
        require(file_operation(row.project, {'op': 'env-read'})['digest'] == expected,
                'session-delivery-config-changed', 409)
        original = dict(failed.receipt)
        c.event(run, 'project-version-resume-admitted', {
            'request_id': key, 'fingerprint': c.digest(data), 'delivery_id': row.pk,
            'authority': actor.pk, 'authorization': data['authorization'],
            'previous_receipt': original, 'commit': row.commit_oid,
        })
        failed.state = 'PENDING'
        failed.receipt = {name: value for name, value in original.items() if name != 'error'}
        failed.save(update_fields=['state', 'receipt', 'updated'])
        row.state = 'RUNNING'
        row.executor = identity(os.getpid())
        row.save(update_fields=['state', 'executor', 'updated'])
        commit_receipt = dict(steps['commit'].receipt)
        def launch():
            try:
                threading.Thread(target=_resume_project_version_worker,
                                 args=(row.pk, commit_receipt), daemon=True).start()
            except RuntimeError:
                _set_delivery_state(row.pk, 'UNKNOWN')
        transaction.on_commit(launch)
        return _delivery_view(row)


def _retry_initial_delivery_transaction(action, delivery_id, *args, **kwargs):
    from time import sleep
    from django.db import OperationalError

    for delay in (0.05, 0.1, 0.2, None):
        try:
            return action(delivery_id, *args, **kwargs)
        except OperationalError as error:
            sqlstate = getattr(error, 'sqlstate', None) or getattr(error.__cause__, 'sqlstate', None)
            if sqlstate != '40P01' or delay is None:
                raise
            sleep(delay)


def _claim_delivery_worker(delivery_id):
    from django.db import transaction
    from .core.models import GitDelivery

    with transaction.atomic():
        delivery = GitDelivery.objects.select_for_update(of=('self',)).select_related('run__actor', 'project').get(pk=delivery_id)
        if delivery.state != 'PENDING':
            return None
        delivery.state = 'RUNNING'
        delivery.save(update_fields=['state', 'updated'])
        return delivery


def _delivery_worker(delivery_id):
    """Exécute chaque effet au plus une fois ; UNKNOWN est conservé."""
    import logging
    from django.db import close_old_connections,transaction
    from .core.models import GitDelivery,Project
    from .project_metadata import synchronize
    log=logging.getLogger('cab.delivery')
    close_old_connections()
    try:
        delivery = _retry_initial_delivery_transaction(_claim_delivery_worker, delivery_id)
        if delivery is None:
            return
        _retry_initial_delivery_transaction(_publish_delivery, delivery_id)
        plan=delivery.plan;version=delivery.version;project=delivery.project;run=delivery.run
        if plan.get('debian_release_recovery'):
            from .core.debian_release_recovery import KEY, continue_retention, worker_input

            publication_plan = worker_input(delivery)
            if 'retention_recovery' in publication_plan:
                continue_retention(delivery, publication_plan['retention_recovery'])
                return
            receipt = delivery.steps.get(key='commit', state='COMPLETED').receipt
            _finish_after_artifacts(delivery, receipt, publication_plan, only_release=KEY)
            return
        if plan.get('release_project_state_recovery'):
            from .release_project_state_recovery import worker_input
            from .core.archive_retirement import scoped_worktree

            key, publication_plan = worker_input(delivery)
            receipt = delivery.steps.get(key='commit', state='COMPLETED').receipt
            debt = None if plan.get('worktree_cleanup', {}).get('state') == 'COMPLETED' else scoped_worktree(run)
            _finish_after_artifacts(delivery, receipt, publication_plan,
                                    deferred_projection=debt, only_release=key)
            return
        if plan.get('resume_committed'):
            receipt = delivery.steps.get(key='commit', state='COMPLETED').receipt
            require(delivery.commit_oid and receipt.get('commit') == delivery.commit_oid,
                    'session-delivery-commit-proof-divergent', 409)
            if progress := plan.get('verified_git_progress'):
                from .postcommit_delivery_recovery import attested_forge_steps, observe_forges, verify_steps

                steps = {step['key']: step for step in delivery.steps.values('key', 'state', 'receipt')}
                attested = attested_forge_steps(delivery, steps)
                verify_steps(delivery, list(steps.values()), completed=attested)
                require(set(progress) <= set(attested), 'postcommit-forge-receipt-divergent')
                observe_forges(delivery, attested)
            if boundary := plan.get('resume_worktree_projection'):
                from .postcommit_delivery_recovery import finish_projection

                finish_projection(delivery, boundary)
            _continue_after_commit(delivery_id, receipt)
            return
        preserve = plan.get('preserve_version', False)
        if plan.get('project_version_after_commit'):
            try:
                require_project_version_reservation(run)
                require(file_operation(project, {'op': 'env-read'})['digest'] == plan['env_sha256'],
                        'session-delivery-config-changed', 409)
            except Refused as error:
                _set_step(delivery_id, 'version', 'RUNNING')
                _set_step(delivery_id, 'version', 'FAILED', {'error': error.code})
                _set_delivery_state(delivery_id, 'FAILED')
                return
        if preserve:
            observed = file_operation(project, {'op':'env-read'})['digest']
            if observed != plan['env_sha256']:
                _set_step(delivery_id,'version','FAILED',{'error':'session-version-preservation-stale'})
                _set_delivery_state(delivery_id,'FAILED')
                return
            _set_step(delivery_id,'version','SKIPPED',{'reason':'NV','after_sha256':observed})
            _set_step(delivery_id,'version-projection','SKIPPED',{'reason':'NV'})
        elif uses_prepared_version(plan):
            resuming = bool(plan.get('worktree_reconciliation'))
            if not resuming:
                _set_step(delivery_id, 'version', 'RUNNING')
            try:
                receipt = worktree_version_receipt(run, plan, version)
                if resuming:
                    observed = delivery.steps.get(key='version', state='COMPLETED')
                    require(observed.receipt == receipt, 'worktree-delivery-version-receipt-divergent', 409)
            except Refused as error:
                if not resuming:
                    _set_step(delivery_id, 'version', 'FAILED', {'error': error.code})
                _set_delivery_state(delivery_id, 'FAILED')
                return
            if not resuming:
                _set_step(delivery_id, 'version', 'COMPLETED', receipt)
            _set_step(delivery_id, 'version-projection', 'RUNNING')
            _set_step(delivery_id, 'version-projection', 'COMPLETED', {'verified': True, 'source': receipt['source']})
        elif plan.get('project_version_after_commit'):
            _set_step(delivery_id, 'version', 'RUNNING')
            _set_step(delivery_id, 'version', 'COMPLETED', {
                'version': version, 'previous': plan['version_selection']['previous_version'],
                'before_sha256': plan['env_sha256'], 'after_sha256': plan['env_sha256'],
                'source': 'publication-plan',
            })
            _set_step(delivery_id, 'version-projection', 'SKIPPED', {'reason': 'project-version-after-commit'})
        elif not plan.get('prepublication'):
            _set_step(delivery_id,'version','RUNNING')
            try:
                receipt=update_version(project,version,plan['env_sha256'])
            except Refused as error:
                uncertain=error.code in ('forge-file-outcome-uncertain','session-delivery-result-unknown')
                _set_step(delivery_id,'version','UNKNOWN' if uncertain else 'FAILED',{'error':error.code})
                _set_delivery_state(delivery_id,'UNKNOWN' if uncertain else 'FAILED')
                return
            _set_step(delivery_id,'version','COMPLETED',receipt)
            _set_step(delivery_id,'version-projection','RUNNING')
            try:synchronize(project.pk,include_forges=False,include_git=False)
            except Exception as error:
                log.error('Projection de version indisponible',extra={'code':type(error).__name__})
                _set_step(delivery_id,'version-projection','FAILED',{'error':'version-projection-unavailable'})
                _set_delivery_state(delivery_id,'PARTIAL');return
            _set_step(delivery_id,'version-projection','COMPLETED',{'verified':True})
        _set_step(delivery_id,'commit','RUNNING')
        try:
            commit_request={'project_id':project.pk,'run_id':run.run_id,'request_id':'delivery-'+str(delivery_id)+'-commit','version':version or None,'expected_index_digest':plan['git']['index_digest']}
            report_options={key:plan['git'][key] for key in ('publication_reports',) if key in plan['git']}
            if preserve:
                report_options['tag_mode'] = 'none'
            if plan.get('scope')=='project':
                receipt=commit_session(run.actor,commit_request,full=plan['git']['full'],separate_reports=plan.get('separate_reports',False),delivery_id=delivery_id,**report_options)
            else:
                receipt=commit_session(run.actor,commit_request,separate_reports=plan.get('separate_reports',False),delivery_id=delivery_id,**report_options)
        except Refused as error:
            uncertain=error.code in ('session-delivery-result-unknown','session-git-effect-unresolved')
            _set_step(delivery_id,'commit','UNKNOWN' if uncertain else 'FAILED',{'error':error.code})
            _set_delivery_state(delivery_id,'UNKNOWN' if uncertain else 'PARTIAL')
            return
        with transaction.atomic():
            row=GitDelivery.objects.select_for_update().get(pk=delivery_id)
            row.commit_oid=receipt['commit'];row.tag_oid=receipt['tag_oid'] or '';row.save(update_fields=['commit_oid','tag_oid','updated'])
        _set_step(delivery_id,'commit','COMPLETED',receipt)
        _continue_after_commit(delivery_id,receipt)
    except Exception as error:
        diagnostic = {'code':type(error).__name__}
        if isinstance(error, Refused):
            diagnostic['reason'] = error.code
        sqlstate = getattr(error, 'sqlstate', None) or getattr(error.__cause__, 'sqlstate', None)
        if isinstance(sqlstate, str) and len(sqlstate) == 5 and sqlstate.isascii() and sqlstate.isalnum():
            diagnostic['sqlstate'] = sqlstate
        log.error('Livraison interrompue',extra=diagnostic)
        try:
            close_old_connections()
            _set_delivery_state(delivery_id,'UNKNOWN',worker_interruption=diagnostic)
        except Exception:
            log.error('État de livraison non actualisé')
    finally:
        close_old_connections()


def delivery_status(actor, run, version, connector_id, *, administrator=None):
    """Lit le même reçu et protège un worker disparu sans rejouer ses effets."""
    from django.db import connection,transaction
    from .connector_process import alive
    from .core.commands import run_scope
    from .core.connectors import lock_worker_binding
    from .core.models import GitDelivery,GitDeliveryStep
    if version != '':
        version_tuple(version)
    changed=False
    with transaction.atomic():
        with connection.cursor() as cursor:cursor.execute('SELECT id FROM projects WHERE id=%s FOR KEY SHARE',[run.project_id])
        if administrator is None:
            current=run_scope(actor,run.run_id,run.project_id,lock=True)
            lock_worker_binding(actor,connector_id,current)
        else:
            require(administrator.active and administrator.role=='admin','session-git-administrator-required',403)
            current=run_scope(administrator,run.run_id,run.project_id,lock=True,owner=False)
        delivery=GitDelivery.objects.select_for_update().filter(run=current,version=version).first()
        require(delivery is not None,'session-delivery-not-found',404)
        require(version or delivery.plan.get('preserve_version'), 'session-delivery-version-invalid', 400)
        if administrator is not None:require(bool(delivery.git_index.origin.get('adoption')),'session-git-adoption-required',403)
        if delivery.state in ('PENDING','RUNNING') and not delivery.plan.get('waiting_step') and not alive(delivery.executor):
            delivery.state='UNKNOWN';delivery.save(update_fields=['state','updated'])
            for step in GitDeliveryStep.objects.select_for_update().filter(delivery=delivery,state='RUNNING'):
                step.state = 'UNKNOWN'
                step.receipt = {**step.receipt, 'error': 'worker-disappeared'}
                step.save(update_fields=['state','receipt','updated'])
            changed=True
    _publish_delivery(delivery.pk)
    return _delivery_view(delivery)


def _build_delivery_artifacts(delivery, commit, version_digest):
    plan = delivery.plan
    for kind in ('docker', 'debian'):
        if not plan[kind]:
            continue
        key = 'build:' + kind
        if delivery.steps.get(key=key).state == 'COMPLETED':
            continue
        if not _start_reserved_step(delivery, key):
            return False

        def before_build(value):
            _update_step_receipt(delivery.pk, key, value)

        options = {'reference': commit} if plan.get('publication_ref') else {}
        if plan.get('isolated_artifacts'):
            options['delivery_id'] = delivery.pk
        if uses_prepared_version(plan):
            options['worktree_env_digest'] = version_digest
        if delivery.concurrent:
            options['config_digest'] = plan['artifact_config_digest']
        try:
            built = execute_native_build(delivery.project, kind, delivery.version, before_build, **options)
        except Refused as error:
            uncertain = error.code == 'session-delivery-artifact-outcome-uncertain'
            _set_step(delivery.pk, key, 'UNKNOWN' if uncertain else 'FAILED', {'error': error.code})
            _set_delivery_state(delivery.pk, 'UNKNOWN' if uncertain else 'PARTIAL')
            return False
        if built['exit_code'] != 0:
            _set_step(delivery.pk, key, 'FAILED', built)
            _set_delivery_state(delivery.pk, 'PARTIAL')
            return False
        _set_step(delivery.pk, key, 'COMPLETED', built)
    return True


def _complete_full_publication_cleanup(delivery_id, commit):
    import os

    from django.db import transaction

    from .branch_alignment import _record_cleanup
    from .core.models import GitDelivery
    from .git_commit_remove import context
    from .git_workspaces import retire_publication_workspace
    from .preexisting_git import git_guard

    with git_guard():
        with transaction.atomic():
            delivery = GitDelivery.objects.select_for_update(of=('self',)).select_related('run', 'project').get(pk=delivery_id)
            if not delivery.plan.get('full_publication_worktree'):
                return True
            workspace = delivery.plan.get('publication_workspace', {})
            require(workspace.get('commit') == commit and workspace.get('state') in
                    ('PREPARED', 'CLEANING', 'RETAINED', 'RETIRED'),
                    'publication-worktree-proof-divergent', 409)
            already_retired = workspace['state'] == 'RETIRED'
            if not already_retired:
                delivery.plan = {**delivery.plan, 'publication_workspace': {**workspace, 'state': 'CLEANING'}}
                delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'RUNNING', workspace)
        options, env = context(delivery.project)
        try:
            if already_retired:
                require(not os.path.lexists(workspace['root']) and not os.path.lexists(workspace['registration']),
                        'publication-worktree-retirement-divergent', 409)
            retire_publication_workspace(delivery.project, options, env, workspace, workspace['target'])
        except (OSError, Refused) as error:
            retained = {**workspace, 'state': 'RETAINED', 'reason': getattr(error, 'code', type(error).__name__)}
            with transaction.atomic():
                delivery.refresh_from_db(fields=['plan'])
                delivery.plan = {**delivery.plan, 'publication_workspace': retained}
                delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'FAILED', retained)
            _set_delivery_state(delivery_id, 'PARTIAL')
            return False
        if not already_retired:
            retired = {key: value for key, value in workspace.items() if key != 'reason'}
            retired['state'] = 'RETIRED'
            with transaction.atomic():
                delivery.refresh_from_db(fields=['plan'])
                delivery.plan = {**delivery.plan, 'publication_workspace': retired}
                delivery.save(update_fields=['plan', 'updated'])
                _record_cleanup(delivery, 'COMPLETED', retired)
        return True


def _continue_after_commit(delivery_id,receipt):
    from .core.models import GitDelivery,Project
    from django.db import transaction
    delivery=GitDelivery.objects.select_related('project','run').get(pk=delivery_id)
    project=delivery.project;run=delivery.run;version=delivery.version;plan=delivery.plan
    version_digest = plan['env_sha256']
    if plan.get('project_version_after_commit'):
        version_digest = align_committed_project_version(delivery)
        if version_digest is None:
            return
    publication_plan = {**plan, 'env_sha256': version_digest} if plan.get('project_version_after_commit') else plan
    from .core.archive_retirement import scoped_worktree

    deferred_projection = None if plan.get('worktree_cleanup', {}).get('state') == 'COMPLETED' else scoped_worktree(run)
    if 'workspace_projection' not in plan and not deferred_projection:
        from .git_workspaces import project_published_tree, projection_for_delivery, projection_scope_required
        if projection_scope_required(run, plan.get('scope')):
            projection = projection_for_delivery(delivery, apply=True)
        elif delivery.concurrent and run.configuration.get('git_worktree'):
            projection = project_published_tree(run, receipt['commit'], verify_delta=True)
            require(projection is not None and projection['state'] == 'SYNCHRONIZED',
                    'session-delivery-worktree-projection-unconfirmed', 409)
        elif plan.get('worktree_version'):
            projection = {'state': 'PENDING', 'reason': 'git-worktree-published-without-projection',
                          'commit': receipt['commit']}
        else:
            projection = project_published_tree(run, receipt['commit'])
        if projection is not None:
            with transaction.atomic():
                completed = GitDelivery.objects.select_for_update().get(pk=delivery_id)
                completed.plan = {**completed.plan, 'workspace_projection': projection}
                completed.save(update_fields=['plan', 'updated'])
                from .core.commands import event
                event(run, 'git-worktree-projection-observed', projection)
    from .branch_alignment import complete_publication_cleanup

    if not _retry_initial_delivery_transaction(
            complete_publication_cleanup, delivery_id, receipt['commit'],
            retention='archive-retirement-forge-proof-required' if deferred_projection else None):
        return
    if plan.get('full_publication_worktree') and not _complete_full_publication_cleanup(delivery_id, receipt['commit']):
        return
    if delivery.concurrent:
        from .stage_reservations import release_project_version
        release_project_version(run)
    if plan.get('isolated_artifacts') and not _build_delivery_artifacts(delivery, receipt['commit'], version_digest):
        return
    failures=[]
    for target in plan['forges']:
        key='forge:'+target['name']
        if delivery.steps.get(key=key).state=='COMPLETED':continue
        if not _start_reserved_step(delivery, key):
            return
        prepared=[]
        def before_push(value):
            _update_step_receipt(delivery_id,key,value)
            prepared.append(True)
        try:
            current=Project.objects.get(pk=project.pk)
            if 'previous_tag' in target:
                from .closure_git import send
                before_push({'commit':receipt['commit'],'previous':target['remote'],'previous_tag':target['previous_tag']})
                sent=send(current,{'forge':target['name'],'branch':target['branch'],'signature':target['signature'],'previous':target['remote'],'tag':version,'previous_tag':target['previous_tag']},receipt['commit'],receipt['tag_oid'])
            else:
                push_options={'allow_reports':True} if plan.get('separate_reports') else {}
                if plan.get('preserve_version'):
                    push_options['tag_snapshot'] = target['tag_snapshot']
                if delivery.concurrent:
                    from .delivery_reservations import verified_predecessors
                    push_options['predecessors'] = verified_predecessors(delivery, target)
                sent=push_version(current,target['name'],version,receipt['commit'],receipt['tag_oid'],before_push,target['remote'],target['signature'],target['branch'],**push_options)
        except Refused as error:
            state='UNKNOWN' if prepared else 'FAILED'
            _set_step(delivery_id,key,state,{'error':error.code});failures.append(state)
        else:
            _set_step(delivery_id,key,'COMPLETED',sent)
    if failures:
        _set_delivery_state(delivery_id,'UNKNOWN' if 'UNKNOWN' in failures else 'PARTIAL')
        return
    if not plan.get('isolated_artifacts') and not _build_delivery_artifacts(delivery, receipt['commit'], version_digest):
        return
    _finish_after_artifacts(delivery, receipt, publication_plan, deferred_projection=deferred_projection)


def _finish_after_artifacts(delivery, receipt, publication_plan, *, deferred_projection=None, only_release=None):
    from django.db import transaction
    from .core.models import GitDelivery, Project

    delivery_id = delivery.pk
    project, run, version, plan = delivery.project, delivery.run, delivery.version, delivery.plan
    failures = []
    if plan['docker'] or plan['debian']:
        for target in plan['forges']:
            key='release:'+target['name']
            if only_release is not None and key != only_release:
                require(delivery.steps.get(key=key).state == 'COMPLETED',
                        'release-project-state-step-divergent', 409)
                continue
            if delivery.steps.get(key=key).state in ('COMPLETED','SKIPPED'):continue
            if plan.get('defer_releases') is True:
                _set_step(delivery_id,key,'SKIPPED',{'reason':'developer-deferred','publisher':'cab','executed':False,'version':version,'tag':version})
                continue
            if not _start_reserved_step(delivery, key):
                return
            started=[]
            def mark_release(value):
                _update_step_receipt(delivery_id,key,value);started.append(True)
            publication_options = {}
            if plan.get('isolated_artifacts'):
                publication_options = {'delivery_id': delivery_id, 'artifacts': {
                    step.key.partition(':')[2]: step.receipt.get('artifact')
                    for step in delivery.steps.filter(key__startswith='build:', state='COMPLETED')
                }}
            try:published=execute_native_publication(Project.objects.get(pk=project.pk),target,version,
                                                    publication_plan,mark_release,**publication_options)
            except Refused as error:
                state='UNKNOWN' if started else 'FAILED'
                _set_step(delivery_id,key,state,{'publisher':'cab','error':error.code,
                      **({'progress':error.details['progress']} if isinstance(error.details,dict) and 'progress' in error.details else {})})
                _set_delivery_state(delivery_id,'UNKNOWN' if started else 'PARTIAL');return
            _set_step(delivery_id,key,'COMPLETED',published)
    for target in plan['forges']:
        key='verify:'+target['name']
        if delivery.steps.get(key=key).state=='COMPLETED':continue
        _set_step(delivery_id,key,'RUNNING')
        try:
            current=Project.objects.get(pk=project.pk)
            verify_options = {'tag_snapshot': target['tag_snapshot']} if plan.get('preserve_version') else {}
            if delivery.concurrent:
                verify_options['allow_descendant'] = True
            verified=verify_version(current,target['name'],version,receipt['commit'],receipt['tag_oid'],target['signature'],target['branch'],**verify_options)
        except Refused as error:
            state='FAILED' if error.code in ('session-delivery-remote-changed','session-delivery-config-changed') else 'UNKNOWN'
            _set_step(delivery_id,key,state,{'error':error.code});failures.append(state)
        else:
            _set_step(delivery_id,key,'COMPLETED',verified)
    if failures:
        _set_delivery_state(delivery_id,'UNKNOWN' if 'UNKNOWN' in failures else 'PARTIAL')
        return
    if plan.get('package_identity'):
        _set_step(delivery_id,'verify:package','RUNNING')
        try:
            from .publication_identity import verified_package,ProofError
            package,forges=verified_package(GitDelivery.objects.select_related('project').get(pk=delivery_id),before_retire=True)
            _set_step(delivery_id,'verify:package','COMPLETED',{'package_sha256':package['sha256'],'forges':forges,'verified':True})
        except (ProofError,OSError,ValueError) as error:
            _set_step(delivery_id,'verify:package','FAILED',{'error':str(error) if isinstance(error,ProofError) else 'publication-package-verification-failed'})
            _set_delivery_state(delivery_id,'PARTIAL');return
    if deferred_projection:
        from .core.archive_retirement import reconcile_scoped_publication

        reconcile_scoped_publication(delivery)
        from .git_workspaces import projection_for_delivery, projection_scope_required
        if projection_scope_required(run, plan.get('scope')):
            projection = projection_for_delivery(delivery, apply=True)
            with transaction.atomic():
                delivery = GitDelivery.objects.select_for_update().get(pk=delivery_id)
                delivery.plan = {**delivery.plan, 'workspace_projection': projection}
                delivery.save(update_fields=['plan', 'updated'])
                from .core.commands import event
                event(run, 'git-worktree-projection-observed', projection)
    if 'changelog_projection' not in plan:
        from .publication_changelog import project_changelog
        changelog_projection = project_changelog(run, receipt['commit'])
        if changelog_projection is not None:
            with transaction.atomic():
                delivery = GitDelivery.objects.select_for_update().get(pk=delivery_id)
                delivery.plan = {**delivery.plan, 'changelog_projection': changelog_projection}
                delivery.save(update_fields=['plan', 'updated'])
                from .core.commands import event
                event(run, 'changelog-projection-observed', changelog_projection)
    _retire_index(delivery_id)
    attest_delivery(delivery_id)
    _set_delivery_state(delivery_id,'COMPLETED')
