"""Recette PostgreSQL isolée des réservations de livraison et de leur reprise."""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import patch


ROOT = next(parent for parent in Path(__file__).resolve().parents
            if (parent / 'src' / 'cab_platform').is_dir())
PG = Path('/usr/lib/postgresql/17/bin')
BEFORE = ('cab_core', '0084_codex_web_project_access')
AFTER = ('cab_core', '0085_git_delivery_reservations')
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']


@contextmanager
def database():
    with TemporaryDirectory(prefix='cab-recette-pg-') as name:
        root = Path(name)
        data = root / 'pgdata'
        subprocess.run([PG / 'initdb', '-D', data, '-A', 'trust', '--no-locale', '--nosync'],
                       stdout=subprocess.DEVNULL, check=True, timeout=30)
        with (data / 'postgresql.conf').open('a', encoding='utf-8') as config:
            config.write(f"\nlisten_addresses = ''\nunix_socket_directories = '{root}'\n")
        try:
            subprocess.run([PG / 'pg_ctl', '-D', data, '-l', root / 'postgres.log', '-w', 'start'],
                           stdout=subprocess.DEVNULL, check=True, timeout=30)
            yield {'ENGINE': 'django.db.backends.postgresql', 'NAME': 'postgres', 'HOST': name}
        finally:
            subprocess.run([PG / 'pg_ctl', '-D', data, '-m', 'fast', '-w', 'stop'],
                           stdout=subprocess.DEVNULL, check=True, timeout=30)


def fixture(apps):
    models = [apps.get_model('cab_core', name)
              for name in ('Project', 'Change', 'GitSessionIndex', 'GitDelivery')]
    project_model, change_model, index_model, delivery_model = models
    project = project_model.objects.create(id='recette', root='/virtual/recette', owner_uid=os.getuid())
    change = change_model.objects.create(id='ancien-change', project=project, identifier='ancien-change')
    index = index_model.objects.create(change=change)
    old = delivery_model.objects.create(project=project, git_index=index, version='4.4.2', state='UNKNOWN')
    return project.pk, old.pk


def check_reservations(project_id, legacy_id):
    from django.db import connections, transaction
    from cab_platform.core.commands import Refused
    from cab_platform.core.models import GitDelivery, GitDeliveryStep, ProjectForgeArtifactPublication
    from cab_platform.delivery_reservations import (
        blocked_by, check_admission, claim, record_dispatch, release_step,
    )

    legacy = GitDelivery.objects.get(pk=legacy_id)
    assert legacy.effect_reservations.get().resource == 'project'
    assert legacy.state == 'UNKNOWN' and not legacy.concurrent
    try:
        check_admission(legacy.project, concurrent=True)
    except Refused as error:
        assert error.details['delivery_id'] == legacy_id
    else:
        raise AssertionError('La protection conservatoire doit bloquer les nouveaux candidats.')

    legacy.state = 'COMPLETED'
    legacy.save(update_fields=['state'])
    first = GitDelivery.objects.create(project_id=project_id, git_index=legacy.git_index,
                                       version='4.8.0', concurrent=True, state='RUNNING')
    with transaction.atomic():
        check_admission(legacy.project, concurrent=True)
        second = GitDelivery.objects.create(project_id=project_id, git_index=legacy.git_index,
                                            version='4.9.0', concurrent=True, state='RUNNING')
        claim(first, 'forge:GITHUB')
        record_dispatch(first.pk, 'forge:GITHUB', {'previous': 'a', 'expected': 'b'})
        claim(second, 'forge:FORGEJO')
    again = Barrier(2)

    def build_slot(delivery_id):
        try:
            again.wait(timeout=10)
            with transaction.atomic():
                claim(GitDelivery.objects.get(pk=delivery_id), 'build:debian')
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as builders:
        jobs = [builders.submit(build_slot, key) for key in (first.pk, second.pk)]
        for job in jobs:
            job.result(timeout=15)
    step = GitDeliveryStep.objects.create(delivery=first, key='forge:GITHUB', state='UNKNOWN')
    first.state = 'UNKNOWN'
    first.save(update_fields=['state'])
    assert blocked_by(second, 'forge:GITHUB')['delivery_id'] == first.pk
    manual = ProjectForgeArtifactPublication.objects.create(
        pk='recette-fabrique', project=legacy.project, forge='FORGEJO', state='UNKNOWN',
    )
    assert blocked_by(second, 'release:FORGEJO')['factory_receipt'] == manual.pk
    assert blocked_by(second, 'release:GITLAB') is None
    assert first.effect_reservations.get(step='forge:GITHUB').intent['expected'] == 'b'
    step.state = 'COMPLETED'
    step.save(update_fields=['state'])
    release_step(first.pk, 'forge:GITHUB')
    with transaction.atomic():
        claim(second, 'forge:GITHUB')
    assert second.effect_reservations.filter(released__isnull=True).count() == 3


def check_waiting_dispatch():
    from django.db import transaction
    from cab_platform.core.models import Actor, Change, Event, GitDelivery, GitDeliveryStep, GitSessionIndex, Project, Run
    from cab_platform.delivery_reservations import claim
    from cab_platform.session_delivery import _start_reserved_step, dispatch_waiting

    project = Project.objects.create(id='reprise', root='/virtual/reprise', owner_uid=os.getuid())
    actor = Actor.objects.create(id='recette', agent='codex', uid=os.getuid(), token_hash='x' * 64)
    target = {'name': 'GITHUB', 'branch': 'main', 'signature': 'preuve'}

    def delivery(name, version, commit, tag):
        change = Change.objects.create(id=name, identifier=name, project=project)
        run = Run.objects.create(project=project, actor=actor, run_id=name, session_id=name,
                                 change=name, change_record=change, mode='direct')
        index = GitSessionIndex.objects.create(change=change)
        return GitDelivery.objects.create(project=project, run=run, git_index=index, concurrent=True,
                                          state='RUNNING', version=version, commit_oid=commit, tag_oid=tag,
                                          plan={'forges': [target]})

    first = delivery('premier', '4.8.0', 'a' * 40, 'b' * 40)
    second = delivery('second', '4.9.0', 'c' * 40, 'd' * 40)
    initial = {'commit': first.commit_oid, 'tag_oid': first.tag_oid, 'previous': 'e' * 40}
    GitDeliveryStep.objects.create(delivery=first, key='forge:GITHUB', state='UNKNOWN', receipt=initial)
    GitDeliveryStep.objects.create(delivery=second, key='forge:GITHUB')
    with transaction.atomic():
        claim(first, 'forge:GITHUB')
    first.state = 'UNKNOWN'
    first.save(update_fields=['state'])
    with patch('cab_platform.session_delivery._publish_delivery'):
        assert not _start_reserved_step(second, 'forge:GITHUB')
    second.refresh_from_db()
    assert second.state == 'PENDING' and second.plan['waiting_step'] == 'forge:GITHUB'
    proof = {'branch': 'main', 'commit': first.commit_oid, 'tag': first.version, 'verified': True}
    with (patch('cab_platform.session_delivery.verify_version', return_value=proof) as observe,
          patch('cab_platform.session_delivery._launch_delivery') as launch):
        dispatch_waiting()
        observe.assert_called_once()
        launch.assert_called_once_with(first.pk)
        dispatch_waiting()
        assert launch.call_args.args == (second.pk,)
    assert Event.objects.get(run=first.run, kind='delivery-forge-effect-reconciled').data['original_receipt'] == initial
    assert first.steps.get(key='forge:GITHUB').receipt['reconciled']


def check_configuration_and_activation():
    from cab_platform.session_delivery import configuration_digest
    from cab_platform.system_updates import newer_verified_installation

    before = b'PROJECT_VERSION="4.8.0"\nPROJECT_ID=recette\n'
    after = before.replace(b'4.8.0', b'4.9.0')
    assert configuration_digest(base64.b64encode(before)) == configuration_digest(base64.b64encode(after))
    changed = after.replace(b'PROJECT_ID=recette', b'PROJECT_ID=autre')
    assert configuration_digest(base64.b64encode(before)) != configuration_digest(base64.b64encode(changed))
    with (patch('cab_platform.system_updates.read_json', return_value={'version': '4.9.0'}),
          patch('cab_platform.system_updates.verified_local_installation', return_value={'verified': True}) as verify):
        assert newer_verified_installation('4.8.0') == {'verified': True}
        verify.assert_called_once_with('4.9.0')
        assert newer_verified_installation('4.9.0') is None


def check_publication_proof():
    from cab_platform.core.commands import Refused
    from cab_platform.session_delivery import execute_native_publication

    project = SimpleNamespace(pk='recette', root='/virtual/recette')
    version = '4.8.0'
    image = {'tag': version, 'image_id': 'sha256:' + 'a' * 64}
    target = {'name': 'GITHUB', 'signature': 'preuve'}
    plan = {'docker': True, 'debian': False, 'artifact_config_digest': 'digest'}
    writes = []

    def publish(_project, _values, candidate, mark, _progress):
        assert candidate == {'docker': image, 'promote': False}
        mark()

    with (patch('cab_platform.session_delivery.artifact_source',
                return_value={'state': 'ready', 'values': {'PROJECT_VERSION': version}}),
          patch('cab_platform.project_metadata.read_metadata',
                return_value={'values': {'PROJECT_VERSION': '4.9.0'}}),
          patch('cab_platform.forge_repository.identity', return_value=target['signature']),
          patch('cab_platform.forge_repository.refresh_one'),
          patch('cab_platform.forge_publish_artifacts.local_plan', return_value={'docker': image}),
          patch.dict('cab_platform.forge_publish_artifacts.PUBLISHERS', {'GITHUB': publish})):
        execute_native_publication(project, target, version, plan, writes.append, delivery_id=1,
                                   artifacts={'docker': image})
        assert len(writes) == 1
        wrong = {**image, 'image_id': 'sha256:' + 'b' * 64}
        try:
            execute_native_publication(project, target, version, plan, writes.append, delivery_id=1,
                                       artifacts={'docker': wrong})
        except Refused as error:
            assert error.code == 'session-delivery-artifact-proof-divergent'
        else:
            raise AssertionError('Une empreinte divergente ne doit pas atteindre la forge.')
        assert len(writes) == 1


def check_git_send():
    from cab_platform.core.commands import Refused
    from cab_platform.session_delivery import push_version, verify_version

    with TemporaryDirectory(prefix='cab-recette-git-') as name:
        root = Path(name)
        work, remote = root / 'work', root / 'remote'
        environment = {**os.environ, 'GIT_AUTHOR_NAME': 'Recette CAB', 'GIT_AUTHOR_EMAIL': 'recette@example.test',
                       'GIT_COMMITTER_NAME': 'Recette CAB', 'GIT_COMMITTER_EMAIL': 'recette@example.test'}

        def git(*args):
            return subprocess.check_output(['/usr/bin/git', '-C', work, *args], env=environment,
                                           stderr=subprocess.DEVNULL, text=True, timeout=20).strip()

        work.mkdir()
        git('init', '-b', 'main')
        git('init', '--bare', str(remote))

        def commit(label):
            (work / 'source').write_text(label, encoding='utf-8')
            git('add', 'source')
            git('commit', '-m', label)
            return git('rev-parse', 'HEAD')

        base = commit('socle')
        git('push', str(remote), 'main')
        first = commit('premier')
        git('tag', '-a', '4.8.0', '-m', 'premier')
        first_tag = git('rev-parse', 'refs/tags/4.8.0')
        second = commit('second')
        git('tag', '-a', '4.9.0', '-m', 'second')
        second_tag = git('rev-parse', 'refs/tags/4.9.0')
        project = SimpleNamespace(root=str(work))
        intents = []

        def refs(*_args):
            rows = dict(line.split('\t', 1)[::-1] for line in git('ls-remote', str(remote)).splitlines())
            return rows['refs/heads/main'], {ref: oid for ref, oid in rows.items()
                                            if ref.startswith('refs/tags/') and not ref.endswith('^{}')}, None

        def push_then_lose_reply(_project, _forge, _owner, _group, _options, _env, *args, **_kwargs):
            git(*args)
            return SimpleNamespace(returncode=1)

        with (patch('cab_platform.forge_push.context',
                    return_value=({}, 'recette', 'main', str(remote), None, {}, environment)),
              patch('cab_platform.forge_push.local_git', side_effect=lambda *args: git(*args[3:]).encode()),
              patch('cab_platform.forge_repository.identity', return_value='preuve'),
              patch('cab_platform.project_metadata.read_metadata', return_value={'state': 'ready', 'values': {}}),
              patch('cab_platform.session_delivery.validate_publication_tree'),
              patch('cab_platform.forge_sync.refs', side_effect=refs),
              patch('cab_platform.forge_push.remote_git', side_effect=push_then_lose_reply) as transport):
            try:
                push_version(project, 'GITHUB', '4.8.0', first, first_tag, intents.append, base,
                             'preuve', 'main', predecessors=set())
            except Refused as error:
                assert error.code == 'session-delivery-result-unknown'
            else:
                raise AssertionError('La réponse Git perdue doit être indéterminée.')
            assert verify_version(project, 'GITHUB', '4.8.0', first, first_tag, 'preuve', 'main')['verified']
            transport.side_effect = lambda *args, **_kwargs: SimpleNamespace(
                returncode=0 if git(*args[6:]) is not None else 1)
            assert push_version(project, 'GITHUB', '4.9.0', second, second_tag, intents.append, base,
                                'preuve', 'main', predecessors={first})['verified']
            assert verify_version(project, 'GITHUB', '4.8.0', first, first_tag, 'preuve', 'main',
                                  allow_descendant=True)['verified']
    assert [item['previous'] for item in intents] == [base, first]


def main():
    from django.conf import settings
    with database() as connection_options:
        settings.configure(
            INSTALLED_APPS=['django.contrib.auth', 'django.contrib.contenttypes',
                            'django.contrib.sessions', 'cab_platform.core'],
            DEFAULT_AUTO_FIELD='django.db.models.BigAutoField', SECRET_KEY='recette',
            DATABASES={'default': connection_options},
        )
        import django
        django.setup()
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor
        executor = MigrationExecutor(connection)
        executor.migrate([BEFORE])
        project_id, legacy_id = fixture(executor.loader.project_state([BEFORE]).apps)
        MigrationExecutor(connection).migrate([AFTER])
        check_reservations(project_id, legacy_id)
        check_waiting_dispatch()
        check_configuration_and_activation()
        check_publication_proof()
        check_git_send()
        connection.close()
    print('Migration, réservations concurrentes, reprise sur preuve et garde CABU vérifiées.')


if __name__ == '__main__':
    main()
