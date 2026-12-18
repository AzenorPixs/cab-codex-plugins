"""Instantané public de project.env : liste fermée, aucune évaluation shell."""
import base64
import hashlib
import hmac
import os
from pathlib import Path
import re
import stat
from urllib.parse import urlsplit

FORGES=('FORGEJO','GITHUB','GITLAB')
DEBIAN_RETENTION = 'PROJECT_DEBIAN_RETENTION'
DOCKER_RETENTION = 'PROJECT_DOCKER_RETENTION'
RETENTION = re.compile(r'(?:(?P<count>[0-9]+)(?:,(?P<days>[0-9]+)D)?|(?P<duration>[0-9]+)D)')
LANGUAGES = 'PROJECT_LANGUAGES'
FRAMEWORKS = 'PROJECT_FRAMEWORKS'
DATABASES = 'PROJECT_DB'
SPECIFICATIONS = 'PROJECT_SPECIFICATIONS'
PROJECT_STATE = 'PROJECT_STATE'
PROJECT_LICENCE = 'PROJECT_LICENCE'
PROJECT_LICENCE_MAX_LENGTH = 32_768
PROJECT_STATES = (
    'intention', 'framing', 'framing_complete', 'specifying',
    'specification_complete', 'changes_declared', 'in_development',
    'released', 'operational', 'decommissioning', 'retired',
)
DEFAULT_SPECIFICATIONS = 'OpenSpec'
LEGACY_LANGUAGES = 'PROJECT_TYPE'
FORGE_IDENTITY_SUFFIXES = ('BASE_URL', 'OWNER', 'REPOSITORY', 'BRANCH')
SUFFIXES = (*FORGE_IDENTITY_SUFFIXES, 'NAME', 'ENABLED')
KEYS={DEBIAN_RETENTION,DOCKER_RETENTION,LANGUAGES,FRAMEWORKS,DATABASES,SPECIFICATIONS,PROJECT_STATE,PROJECT_LICENCE,'PROJECT_ID','PROJECT_NAME','PROJECT_VERSION','PROJECT_VERSION_POLICY','PROJECT_DOCKERED','PROJECT_DEBIAN_PACKAGE','REMOTE_GITLAB_REGISTRY','GIT_USER_NAME','GIT_USER_EMAIL','LOCAL_DEFAULT_BRANCH'}|{f'REMOTE_{forge}_{suffix}' for forge in FORGES for suffix in SUFFIXES}
ASSIGNMENT=re.compile(r'''\s*([A-Z][A-Z0-9_]*)\s*=\s*(?:'([^'\r\n]*)'|"([^"\r\n]*)"|([^'"\r\n]*?))\s*(?:\s+\#.*)?''')
PROJECT_STATE_KEY = re.compile(r'\s*(?:export\s+)?PROJECT_STATE(?=[\s:=#]|$)')
SCALAR_KEY = re.compile(r'\s*(?:export\s+)?([A-Z][A-Z0-9_]*)\s*=')
REGISTRY = re.compile(r'[a-zA-Z0-9](?:[a-zA-Z0-9.-]*[a-zA-Z0-9])?(?::[0-9]{1,5})?')

def artifact_retention(value: str) -> tuple[int, int | None]:
    if not value:
        return 0, None
    match = RETENTION.fullmatch(value)
    if not match or len(value)>500:
        raise ValueError('project-artifact-retention-invalid')
    days = match['days'] or match['duration']
    return int(match['count'] or 0), int(days) if days is not None else None


def public_value(key,value):
    if key == PROJECT_LICENCE:
        from .project_templates import LICENSE_NAME

        return len(value) <= PROJECT_LICENCE_MAX_LENGTH and all(
            LICENSE_NAME.fullmatch(name) for name in value.split(',')
        )
    if not value or len(value)>500 or any(ord(c)<32 for c in value) or any(c in value for c in '$`\\'):return False
    if key.endswith('_ENABLED') and key.startswith('REMOTE_'):
        return value in ('0', '1')
    if key.endswith('_BASE_URL'):
        try:
            url=urlsplit(value)
            return url.scheme in ('http','https') and bool(url.hostname) and url.username is None and url.password is None and not url.query and not url.fragment and url.port!=0 and not any(c.isspace() for c in value)
        except ValueError:return False
    if key in (DEBIAN_RETENTION,DOCKER_RETENTION):return RETENTION.fullmatch(value) is not None
    if key=='PROJECT_ID':
        from .project_ids import valid
        return valid(value)
    if key in ('PROJECT_DOCKERED','PROJECT_DEBIAN_PACKAGE'):return value.lower() in ('yes','no','true','false','1','0')
    if key=='PROJECT_NAME':return len(value)<=120 and bool(re.fullmatch(r'[\w .,+()&:/@-]+',value))
    if key=='GIT_USER_NAME':return len(value)<=120 and bool(re.fullmatch(r'[\w .,+()&/@-]+',value))
    if key==LANGUAGES:return bool(re.fullmatch(r'[\w .,+#()/-]+',value))
    if key in (FRAMEWORKS,DATABASES):
        return all(re.fullmatch(r'[\w .+#()/-]+',item.strip()) for item in value.split(','))
    if key==SPECIFICATIONS:
        return bool(re.fullmatch(r'[\w .+#()/-]+',value))
    if key==PROJECT_STATE:
        return value in PROJECT_STATES
    if key=='PROJECT_VERSION':
        from .versioning import canonical_version,VersionError
        try:canonical_version(value);return True
        except VersionError:return False
    if key=='PROJECT_VERSION_POLICY':
        return value in tuple('1234567')
    if key=='REMOTE_GITLAB_REGISTRY':
        return bool(REGISTRY.fullmatch(value))
    return bool(re.fullmatch(r'[\w./@+-]+',value))


def version_configuration(raw: bytes) -> dict[str, str]:
    from .versioning import VersionError, historical_version, inferred_policy, parse_policy
    values = {}
    for line in raw.decode('utf-8').splitlines():
        key = SCALAR_KEY.match(line)
        if not key or key[1] not in ('PROJECT_VERSION', 'PROJECT_VERSION_POLICY'):
            continue
        name = key[1]
        match = ASSIGNMENT.fullmatch(line) if len(line) <= 4096 else None
        if not match or name in values:
            raise VersionError('version-configuration-invalid')
        values[name] = next(part for part in match.groups()[1:] if part is not None).strip()
    version = values.get('PROJECT_VERSION')
    if version:
        version = historical_version(version)
    components = inferred_policy(version)
    if 'PROJECT_VERSION_POLICY' in values:
        policy = parse_policy(values['PROJECT_VERSION_POLICY'])
        if version and policy != components:
            raise VersionError('version-policy-mismatch')
    return values


def initialize_version_policy(raw: bytes) -> bytes:
    from .versioning import historical_version, inferred_policy
    values = version_configuration(raw)
    if 'PROJECT_VERSION_POLICY' in values:
        return raw
    version = values.get('PROJECT_VERSION')
    policy = inferred_policy(historical_version(version) if version else None)
    newline = b'' if not raw or raw.endswith(b'\n') else b'\n'
    return raw + newline + f'PROJECT_VERSION_POLICY={policy}\n'.encode('ascii')

def rename_project_languages(source: str) -> str:
    lines = source.splitlines(keepends=True)
    assignments = {}
    for index, line in enumerate(lines):
        key = SCALAR_KEY.match(line)
        if not key or key[1] not in (LANGUAGES, LEGACY_LANGUAGES):
            continue
        name = key[1]
        body = line.rstrip('\r\n')
        match = ASSIGNMENT.fullmatch(body) if len(body) <= 4096 else None
        if name in assignments or match is None:
            assignments[name] = None
            continue
        group = next(i for i in (2,3,4) if match.group(i) is not None)
        value = match[group].strip()
        suffix = body[match.end(group)+(group != 4):].lstrip()
        comment = suffix+line[len(body):] if suffix.startswith('#') else ''
        assignments[name] = index, key.span(1), value, comment
    if LEGACY_LANGUAGES not in assignments:
        return source
    legacy = assignments[LEGACY_LANGUAGES]
    if legacy is None or (legacy[2] and not public_value(LANGUAGES,legacy[2])):
        raise ValueError('project-languages-migration-conflict')
    index, (start,end), value, comment = legacy
    if LANGUAGES in assignments:
        current = assignments[LANGUAGES]
        if current is None or current[2] != value:
            raise ValueError('project-languages-migration-conflict')
        indentation = lines[index][:start]
        lines[index] = indentation+comment if comment else ''
    else:
        lines[index] = lines[index][:start]+LANGUAGES+lines[index][end:]
    return ''.join(lines)


def migrate_project_languages(project, before: bytes, after: bytes):
    from .core.commands import Refused
    from .forge_settings import file_operation
    digest = hashlib.sha256(after).hexdigest()
    try:
        file_operation(project, {'op':'env-write','digest':hashlib.sha256(before).hexdigest(),
                                  'content':base64.b64encode(after).decode('ascii')})
    except Refused:
        # Le reçu d’écriture peut être perdu après le remplacement.
        pass
    try:
        if file_operation(project, {'op':'env-read'})['digest']==digest:
            return
    except Refused:
        pass
    raise ValueError('project-languages-migration-unconfirmed')


def forge_selected(values, forge):
    return values.get(f'REMOTE_{forge}_ENABLED', '1') == '1'


def read_metadata(root, *, keys=KEYS, diagnostic=False, project=None, with_digest=False,
                  include_inactive_forges=False):
    issues=[]
    digest=None
    migration_error=None
    def result(state, values=None):
        snapshot={'state':state,'values':values or {}}
        if diagnostic:
            snapshot['issues']=issues
        if with_digest:
            snapshot['source_digest']=digest
        if migration_error:
            snapshot['language_migration_error']=migration_error
        return snapshot

    root=Path(root)
    if not root.is_absolute() or root.resolve()!=root:return result('unsafe')
    try:
        fd=os.open(root/'project.env',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
        with os.fdopen(fd,'rb') as stream:
            info=os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_size>1024*1024:return result('unsafe')
            raw=stream.read(1024*1024+1)
            if len(raw)>1024*1024:return result('unsafe')
        source = raw.decode('utf-8')
        if LANGUAGES in keys and LEGACY_LANGUAGES in source:
            try:
                changed = rename_project_languages(source)
                if changed != source:
                    migrated = changed.encode('utf-8')
                    if project is not None:
                        migrate_project_languages(project,raw,migrated)
                    raw,source = migrated,changed
            except ValueError as error:
                migration_error = str(error)
                issues.append({'key':LANGUAGES,'reason':migration_error})
        if with_digest:
            digest=hashlib.sha256(raw).hexdigest()
        lines=source.splitlines();values={};seen=set()
        for number,line in enumerate(lines,1):
            key_match=SCALAR_KEY.match(line)
            if not key_match:
                if PROJECT_STATE in keys and PROJECT_STATE_KEY.match(line):
                    issues.append({'key':PROJECT_STATE,'line':number,
                                   'reason':'duplicate' if PROJECT_STATE in seen else 'invalid-syntax'})
                    values.pop(PROJECT_STATE,None);seen.add(PROJECT_STATE)
                continue
            if key_match[1] not in keys:continue
            key=key_match[1]
            line_limit = PROJECT_LICENCE_MAX_LENGTH + 4096 if key == PROJECT_LICENCE else 4096
            match=ASSIGNMENT.fullmatch(line) if len(line)<=line_limit else None
            if key in seen or not match:
                issues.append({'key':key,'line':number,'reason':'duplicate' if key in seen else 'invalid-syntax'})
                values.pop(key,None);seen.add(key);continue
            seen.add(key);value=next(part for part in match.groups()[1:] if part is not None).strip()
            if not value:
                if key==PROJECT_STATE:issues.append({'key':key,'line':number,'reason':'invalid-value'})
                continue
            if key=='PROJECT_VERSION':
                from .versioning import historical_version,VersionError
                try:value=historical_version(value)
                except VersionError:
                    issues.append({'key':key,'line':number,'reason':'invalid-version'})
                    continue
            if public_value(key,value):values[key]=value
            else:issues.append({'key':key,'line':number,'reason':'invalid-value'})
        for forge in FORGES:
            prefix = f'REMOTE_{forge}_'
            flag = prefix + 'ENABLED'
            if flag in seen and flag not in values:
                values[flag] = '0'
            if not include_inactive_forges and not forge_selected(values, forge):
                values = {key: value for key, value in values.items() if not key.startswith(prefix)}
                issues[:] = [issue for issue in issues if not issue['key'].startswith(prefix)]
        return result('partial' if issues else 'ready',values)
    except FileNotFoundError:
        digest='missing'
        return result('missing')
    except (OSError,UnicodeError):return result('unavailable')

def synchronize(project_id,include_forges=True,include_git=True,verify_source=False,*,with_status=False,migrate_source=True):
    from django.db import transaction
    from .core.models import Project,ProjectMetadataProjection
    from .project_progression import display_counters
    # La lecture et la mise à jour sont sérialisées pour éviter qu'une sélection
    # retardée réinstalle un instantané antérieur à celui du watcher.
    with transaction.atomic():
        project=Project.objects.select_for_update().get(pk=project_id)
        snapshot=read_metadata(project.root,project=project if migrate_source else None,with_digest=verify_source,diagnostic=verify_source,include_inactive_forges=True)
        if (migrate_source and snapshot['state'] in ('ready','partial') and not snapshot.get('language_migration_error')
                and 'PROJECT_VERSION_POLICY' not in snapshot['values']):
            from .core.commands import Refused
            from .forge_settings import file_operation
            from .versioning import VersionError
            try:
                source=file_operation(project,{'op':'env-read'})
                raw=base64.b64decode(source['content'],validate=True)
                changed=initialize_version_policy(raw)
                if changed!=raw:
                    file_operation(project,{'op':'env-write','digest':source['digest'],'content':base64.b64encode(changed).decode('ascii')})
                    snapshot=read_metadata(project.root,project=project,with_digest=verify_source,diagnostic=verify_source,include_inactive_forges=True)
            except VersionError as error:
                snapshot['version_policy_error']=str(error)
            except (Refused,ValueError,OSError):
                snapshot['version_policy_error']='version-policy-file-unavailable'
        elif 'PROJECT_VERSION_POLICY' in snapshot['values']:
            from .versioning import VersionError, parse_policy, policy_parts
            values=snapshot['values']
            if values.get('PROJECT_VERSION'):
                try:policy_parts(values['PROJECT_VERSION'],parse_policy(values['PROJECT_VERSION_POLICY']))
                except VersionError as error:snapshot['version_policy_error']=str(error)
        if snapshot['state'] in ('ready','partial','missing'):
            snapshot['values'].setdefault(SPECIFICATIONS,DEFAULT_SPECIFICATIONS)
        source_digest = snapshot.pop('source_digest',None)
        source_issues = snapshot.pop('issues',[])
        snapshot['project_root']=project.root
        snapshot['project_counters']=display_counters(project)
        previous=project.public_metadata or {}
        tokens_changed=False;tokens_valid=True;git_available=True
        if include_forges:
            from .forge_settings import synchronize_tokens
            from .core.commands import Refused
            try:
                selected = (forge for forge in FORGES if forge_selected(snapshot['values'], forge))
                tokens_changed=synchronize_tokens(project, selected);tokens_valid=True
            except Refused:tokens_valid=False
        else:
            values=snapshot.get('values',{})
            snapshot['values']={**{key:value for key,value in values.items() if not key.startswith('REMOTE_')},**{key:value for key,value in previous.get('values',{}).items() if key.startswith('REMOTE_') and key in KEYS}}
        if include_git:
            from .project_git import probe
            observed_git=probe(project)
            git_available=observed_git is not None
            configuration=dict(project.configuration or {})
            if observed_git is not None:
                if configuration.get('git_initialized') != observed_git:
                    configuration['git_initialized']=observed_git
                    project.configuration=configuration;project.save(update_fields=['configuration'])
                snapshot['git_initialized']=observed_git
            elif configuration.get('git_initialized') in (0,1):
                snapshot['git_initialized']=configuration['git_initialized']
        elif 'git_initialized' in previous:snapshot['git_initialized']=previous['git_initialized']
        if 'git_status' in previous:snapshot['git_status']=previous['git_status']
        if 'git_commit_progress' in previous:snapshot['git_commit_progress']=previous['git_commit_progress']
        if 'git_delivery' in previous:snapshot['git_delivery']=previous['git_delivery']
        if 'forge_comparisons' in previous:snapshot['forge_comparisons']=previous['forge_comparisons']
        if 'forge_refresh' in previous:snapshot['forge_refresh']=previous['forge_refresh']
        from .forge_repository import configured, identity
        forge_values = snapshot.get('values', {})
        active = {forge: configured(project, forge_values, forge) for forge in FORGES}
        snapshot['forge_activation'] = active
        for key in ('forge_comparisons', 'forge_refresh'):
            if key in snapshot:
                snapshot[key] = {forge: value for forge, value in snapshot[key].items() if active.get(forge)}
        if include_forges:
            from .forge_version import cached
            snapshot['forge_versions']={forge: value for forge, value in cached(forge_values).items() if active.get(forge)}
            from .forge_auth import inputs
            auth=(project.configuration or {}).get('forge_auth',{})
            credentials={forge:inputs(project,snapshot.get('values',{}),forge) for forge in FORGES}
            changed_forges=tuple(forge for forge,(url,owner,token,signature) in credentials.items() if tokens_valid and active[forge] and url and owner and token and auth.get(forge,{}).get('signature')!=signature)
            snapshot['forge_auth']={forge:(auth.get(forge,{}).get('state') if tokens_valid and active[forge] and all(credentials[forge][:3]) and auth.get(forge,{}).get('signature')==credentials[forge][3] else None) for forge in FORGES}
            if changed_forges:
                from .forge_auth import enqueue
                transaction.on_commit(lambda:enqueue(project_id,changed_forges,changed=True))
        else:
            for key in ('forge_versions','forge_auth'):
                if key in previous:
                    snapshot[key] = {forge: value for forge, value in previous[key].items() if active.get(forge)}
        records=(project.configuration or {}).get('forge_repositories',{})
        cached=previous.get('forge_repositories',{})
        snapshot['forge_repositories']={forge:value for forge,value in cached.items() if active.get(forge) and isinstance(value,dict) and records.get(forge,{}).get('observed_signature')==identity(project,snapshot.get('values',{}),forge)}
        errors=('language_migration_error','version_policy_error')
        updated_fields=[]
        project_state=snapshot['values'].get(PROJECT_STATE)
        if project.project_state!=project_state:
            project.project_state=project_state
            updated_fields.append('project_state')
        if (tokens_changed or 'git_version' in previous
                or any(previous.get(key)!=value for key,value in snapshot.items())
                or any(key in previous and key not in snapshot for key in errors)):
            snapshot['revision']=int(previous.get('revision',0))+1
            project.public_metadata=snapshot
            updated_fields.append('public_metadata')
        if updated_fields:
            project.save(update_fields=updated_fields)
        projection,created=ProjectMetadataProjection.objects.get_or_create(pk=project.pk,defaults={'public_metadata':project.public_metadata})
        if not created and projection.public_metadata!=project.public_metadata:
            projection.public_metadata=project.public_metadata;projection.save(update_fields=['public_metadata'])
        if with_status:
            complete=(tokens_valid and git_available and snapshot['state']!='unavailable'
                      and not snapshot.get('version_policy_error'))
            return project.public_metadata,complete
        return (project.public_metadata,source_digest,source_issues) if verify_source else project.public_metadata


def _project_state_files(root):
    """Empreintes des seules sources publiques utilisées comme observations."""
    framing = ('PROJECT.md', 'TECHNICAL.md', 'BUILD.md')
    candidates = [root / name for name in (*framing, 'DEVELOPMENT_MAP.md')]
    for folder, filename in (('specs', 'spec.md'), ('changes', 'proposal.md')):
        directory = root / 'openspec' / folder
        if directory.resolve() == directory and directory.is_dir():
            candidates.extend(
                child / filename for child in directory.iterdir()
                if not child.name.startswith('.') and child.name != 'archive'
            )
    observations = {}
    for path in sorted(candidates):
        if path.resolve() != path or not path.is_file():
            continue
        with path.open('rb') as source:
            raw = source.read(1024 * 1024 + 1)
        content = raw.decode('utf-8')
        substantive = any(line.strip() and not line.lstrip().startswith('#') for line in content.splitlines())
        if substantive and len(raw) <= 1024 * 1024:
            observations[str(path.relative_to(root))] = hashlib.sha256(raw).hexdigest()
    return observations


def _implementation_evidence(project):
    from django.db.models import Exists, OuterRef, Q
    from .core.models import ChangeStageIteration, Event

    written = Event.objects.filter(run_id=OuterRef('run_id'), kind='git-writes-finished',
                                   created__gte=OuterRef('started_at'))
    return ChangeStageIteration.objects.filter(
        run__project=project, stage__key='implementation', started_at__isnull=False,
    ).filter(Q(state='COMPLETED') | (Q(ended_at__isnull=True) & Exists(written))
             ).order_by('started_at', 'pk').values_list('pk', flat=True).first()


def _project_state_observations(project, snapshot, inspect_documents):
    from . import __version__
    from .core.commands import Refused, digest
    from .core.models import Event, GitDelivery, RunEvidence, SystemUpdate
    from .project_progression import facts

    try:
        files = _project_state_files(Path(project.root)) if inspect_documents else {}
    except (OSError, RuntimeError, UnicodeError) as error:
        raise Refused('project-state-observation-unavailable', 409) from error
    development = _implementation_evidence(project)
    delivery = GitDelivery.objects.filter(
        project=project, state='COMPLETED', steps__key__startswith='verify:',
        steps__state='COMPLETED', steps__receipt__verified=True,
    ).order_by('-updated', '-pk').values_list('pk', flat=True).first()
    lifecycle = {}
    for kind in ('publication', 'availability', 'service_end'):
        evidence = RunEvidence.objects.filter(
            run__project=project, payload__kind=kind,
        ).order_by('-created', '-pk').values('pk', 'payload__result').first()
        if evidence and evidence['payload__result'] == 'passed':
            lifecycle[kind] = evidence['pk']
    activation = Event.objects.filter(
        project=project, kind='post-close-cabu-queued', data__version=__version__,
    ).order_by('-created', '-pk').values_list('data', flat=True).first()
    if activation and SystemUpdate.objects.filter(
        pk=activation['request_id'], state='OK', result__verified=True,
        result__version=__version__, result__package_sha256=activation['package_sha256'],
    ).exists():
        lifecycle['cab_activation'] = activation['request_id']
    observations = {'files': files, 'development': development, 'delivery': delivery,
                    'lifecycle': lifecycle, 'facts': facts(project, snapshot['values'], development)}
    return observations, digest([project.pk, project.root, snapshot['source_digest'], observations])


def _corroborated_states(observations, framework):
    from .project_progression import deterministic_state

    files = observations['files']
    lifecycle = observations['lifecycle']
    if lifecycle.get('service_end', 0) > lifecycle.get('availability', 0):
        return ['retired']
    if state := deterministic_state(observations['facts']):
        if state == 'operational' and 'PROJECT.md' in files and ('availability' in lifecycle or 'cab_activation' in lifecycle):
            return [state, 'decommissioning']
        return [state]
    if framework.casefold() != 'openspec':
        return []
    if any(observations['facts'][key] != 0 for key in ('open_change_count', 'archived_change_count')):
        return []
    if any(item['verified'] is None for item in observations['facts']['publications'].values()):
        return []
    specifications = any(path.startswith('openspec/specs/') for path in files)
    changes = any(path.startswith('openspec/changes/') for path in files)
    framed = all(path in files for path in ('PROJECT.md', 'TECHNICAL.md', 'BUILD.md'))
    if specifications:
        return ['specifying', 'specification_complete'] if framed else ['specifying']
    if not specifications and not changes and framed:
        return ['framing', 'framing_complete']
    if not specifications and not changes and files.keys() & {'PROJECT.md', 'TECHNICAL.md', 'BUILD.md'}:
        return ['framing']
    if not specifications and not changes and not files.keys() & {'PROJECT.md', 'TECHNICAL.md', 'BUILD.md'}:
        return ['intention']
    return []


def _read_project_state(project):
    observed_keys = {PROJECT_STATE, SPECIFICATIONS, 'PROJECT_DOCKERED', 'PROJECT_DEBIAN_PACKAGE'}
    observed_keys.update(f'REMOTE_{forge}_{suffix}' for forge in FORGES for suffix in FORGE_IDENTITY_SUFFIXES)
    return read_metadata(project.root, keys=observed_keys,
                         diagnostic=True, with_digest=True)


def _observe_project_state(project, snapshot, include_lower=False):
    current = snapshot['values'].get(PROJECT_STATE)
    result = {'state': current, 'candidates': [], 'revision': None}
    if snapshot['state'] not in ('ready', 'partial'):
        return {**result, 'initialization_reason': 'source-' + snapshot['state']}
    if snapshot['issues']:
        state_issues = [issue for issue in snapshot['issues'] if issue['key'] == PROJECT_STATE]
        return {**result, 'initialization_reason': 'assignment-invalid' if state_issues else 'source-invalid',
                'issues': snapshot['issues']}
    document_phase = not current or PROJECT_STATES.index(current) < PROJECT_STATES.index('changes_declared')
    observations, revision = _project_state_observations(project, snapshot, document_phase or include_lower)
    candidates = _corroborated_states(
        observations, snapshot['values'].get(SPECIFICATIONS, DEFAULT_SPECIFICATIONS),
    )
    if current and not include_lower:
        candidates = [state for state in candidates if PROJECT_STATES.index(state) >= PROJECT_STATES.index(current)]
    result.update(candidates=candidates, revision=revision, observations=observations)
    if current:
        reason = 'already-declared'
    elif len(candidates) > 1:
        reason = 'ambiguous-evidence'
    elif not candidates or candidates == ['intention']:
        # Le candidat d’intention se déduit ici d’une absence de sources.
        reason = 'insufficient-evidence'
    else:
        reason = 'eligible'
    return {**result, 'initialization_reason': reason}


def _require_project_state_proposal(observation, state, revision):
    from .core.commands import require

    current_revision = observation['revision']
    require(isinstance(revision, str) and re.fullmatch(r'[0-9a-f]{64}', revision) and current_revision
            and hmac.compare_digest(revision, current_revision),
            'project-state-observation-changed', 409)
    require(state in observation['candidates'], 'project-state-not-corroborated', 409)


def _project_state_edit(project, source_digest, previous, state):
    from .core.commands import Refused, require
    from .forge_settings import file_operation

    current = file_operation(project, {'op': 'env-read'})
    require(current['digest'] == source_digest, 'project-state-source-changed', 409)
    content = base64.b64decode(current['content'], validate=True)
    if previous is None:
        prefix = b'\n' if content and not content.endswith(b'\n') else b''
        return content + prefix + f'{PROJECT_STATE}={state}\n'.encode('ascii')
    lines = content.decode('utf-8').splitlines(keepends=True)
    for index, line in enumerate(lines):
        key = SCALAR_KEY.match(line)
        if not key or key[1] != PROJECT_STATE:
            continue
        match = ASSIGNMENT.fullmatch(line.rstrip('\r\n'))
        if not match:
            break
        group = next(i for i in (2, 3, 4) if match[i] is not None)
        start, end = match.span(group)
        value = match[group]
        if value.strip() != previous:
            break
        leading = len(value) - len(value.lstrip())
        trailing = len(value) - len(value.rstrip())
        lines[index] = line[:start + leading] + state + line[end - trailing:]
        return ''.join(lines).encode('utf-8')
    raise Refused('project-state-assignment-invalid', 409)


def _write_project_state(project, source_digest, updated):
    from .core.commands import Refused, require
    from .forge_settings import file_operation

    expected = hashlib.sha256(updated).hexdigest()
    try:
        file_operation(project, {'op': 'env-write', 'digest': source_digest,
                                 'content': base64.b64encode(updated).decode('ascii')})
    except Refused:
        # L’écriture peut avoir abouti malgré une réponse perdue.
        pass
    require(file_operation(project, {'op': 'env-read'})['digest'] == expected,
            'project-state-write-unconfirmed', 409)


def _project_state_projection(project, state):
    from .core.commands import require

    metadata = synchronize(project.pk, include_forges=False, include_git=False, migrate_source=False)
    require(metadata['values'].get(PROJECT_STATE) == state, 'project-state-source-changed', 409)
    return metadata


def _initialize_project_state(project, snapshot, state, revision, *, actor_id=None):
    from .core.models import Event

    source_digest = snapshot['source_digest']
    updated = _project_state_edit(project, source_digest, None, state)
    _write_project_state(project, source_digest, updated)
    data = {'state': state, 'observation': revision}
    if actor_id is None:
        data['automatic'] = True
    else:
        data['actor'] = actor_id
    Event.objects.create(project=project, kind='project-state-initialized', data=data)
    _project_state_projection(project, state)


def project_state_decision(actor, data, *, initialize=False, session_id=None, peer=None, mcp=False):
    """Observe le jalon du projet ou initialise une déclaration absente."""
    from django.db import transaction
    from .core.commands import require, scope
    from .core.models import Project

    if not initialize:
        from .core.native_access import consult_project

        project = consult_project(
            actor, Project.objects.filter(pk=data['project_id']), session_id,
            peer=peer, mcp=mcp, require_grant=False,
        )
        include_lower = data.get('include_lower', False)
        require(type(include_lower) is bool, 'project-state-observation-options-invalid', 400)
        return _observe_project_state(project, _read_project_state(project), include_lower)

    with transaction.atomic():
        project = Project.objects.select_for_update().get(pk=data['project_id'])
        scope(actor, project)
        require(actor.role in ('coder', 'orchestrator', 'admin'), 'project-state-write-forbidden', 403)
        snapshot = _read_project_state(project)
        observed = _observe_project_state(project, snapshot)
        require(observed['revision'] and not observed['state'], 'project-state-initialization-unavailable', 409)
        state = data.get('state')
        _require_project_state_proposal(observed, state, data.get('revision'))
        _initialize_project_state(project, snapshot, state, observed['revision'], actor_id=actor.pk)
        return {'state': state, 'initialized': True}


def project_state_transition(actor, data, *, authorize=False):
    """Lie une autorisation à une révision, puis applique la seule transition couverte."""
    from django.db import transaction
    from .core.commands import identifier, require, scope
    from .core.models import Actor, Event, Project

    fields = {'project_id', 'authorization_id'}
    if authorize:
        fields |= {'coder_id', 'state', 'revision', 'authorization'}
    optional = {'include_lower'} if authorize else set()
    require(fields <= set(data) <= fields | optional and type(data.get('include_lower', False)) is bool,
            'project-state-transition-fields-invalid', 400)
    authorization_id = identifier(data['authorization_id'])
    with transaction.atomic():
        project = Project.objects.select_for_update().get(pk=data['project_id'])
        scope(actor, project)
        grants = Event.objects.filter(project=project, kind='project-state-transition-authorized')
        prior = grants.filter(data__authorization_id=authorization_id).first()
        if authorize:
            require(actor.role == 'admin', 'project-state-transition-admin-required', 403)
            authorization = identifier(data['authorization'])
            request = {'authorization_id': authorization_id, 'coder': identifier(data['coder_id']),
                       'approver': actor.pk, 'state': data['state'],
                       'revision': data['revision'], 'authorization': authorization,
                       'include_lower': data.get('include_lower', False)}
            if prior:
                require(all(prior.data.get(key, False if key == 'include_lower' else None) == value
                            for key, value in request.items()),
                        'project-state-transition-authorization-conflict', 409)
                return {'authorization_id': authorization_id, 'authorized': True}
            coder = Actor.objects.filter(pk=request['coder'], role__in=('coder', 'orchestrator', 'admin')).first()
            require(coder is not None, 'project-state-write-forbidden', 403)
            scope(coder, project)
            snapshot = _read_project_state(project)
            observed = _observe_project_state(project, snapshot, data.get('include_lower', False))
            previous = observed['state']
            require(previous and previous != request['state'], 'project-state-transition-required', 409)
            _require_project_state_proposal(observed, request['state'], request['revision'])
            source_digest = snapshot['source_digest']
            updated = _project_state_edit(project, source_digest, previous, request['state'])
            Event.objects.create(project=project, kind='project-state-transition-authorized',
                                 data={**request, 'previous_state': previous, 'source_digest': source_digest,
                                       'target_digest': hashlib.sha256(updated).hexdigest()})
            return {'authorization_id': authorization_id, 'authorized': True}

        require(prior is not None and prior.data['coder'] == actor.pk
                and actor.role in ('coder', 'orchestrator', 'admin'),
                'project-state-transition-authorization-required', 403)
        recorded = Event.objects.filter(project=project, kind='project-state-transition-recorded',
                                        data__authorization_id=authorization_id).first()
        if recorded:
            return recorded.data
        grant = prior.data
        snapshot = _read_project_state(project)
        source_digest = snapshot['source_digest']
        state = grant['state']
        reconciled = source_digest == grant['target_digest'] and snapshot['values'].get(PROJECT_STATE) == state
        if not reconciled:
            require(source_digest == grant['source_digest'], 'project-state-source-changed', 409)
            observed = _observe_project_state(project, snapshot, grant.get('include_lower', False))
            require(observed['state'] == grant['previous_state'], 'project-state-source-changed', 409)
            _require_project_state_proposal(observed, state, grant['revision'])
            updated = _project_state_edit(project, source_digest, grant['previous_state'], state)
            require(hashlib.sha256(updated).hexdigest() == grant['target_digest'],
                    'project-state-transition-content-divergent', 409)
            _write_project_state(project, source_digest, updated)
        metadata = _project_state_projection(project, state)
        receipt = {'authorization_id': authorization_id, 'previous_state': grant['previous_state'],
                   'state': state, 'revision': metadata['revision'], 'reconciled': reconciled}
        Event.objects.create(project=project, kind='project-state-transition-recorded', data=receipt)
        return receipt
