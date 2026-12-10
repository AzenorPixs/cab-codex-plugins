"""Recette sans réseau du premier commit et de l'amorçage des forges."""

from contextlib import nullcontext
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = next(parent for parent in Path(__file__).resolve().parents
            if (parent / 'src' / 'cab_platform' / 'forge_bootstrap.py').is_file())
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / 'src'), '/usr/lib/cab/python-vendor']

import django
from django.conf import settings
import httpx

settings.configure(INSTALLED_APPS=['cab_platform.core'], SECRET_KEY='recette-locale', USE_TZ=True)
django.setup()

from cab_platform import forge_bootstrap as bootstrap, forge_sync, project_git
from cab_platform.core.commands import Refused


COMMIT = 'a' * 40
OTHER = 'b' * 40
BRANCH = 'refs/heads/main'
TAG = 'refs/tags/1.0.0'


class OfficialApis(unittest.TestCase):
    def fixtures(self, forge, *, present=False, rights=True):
        base = 'https://forge.invalid'
        suffix = {'GITHUB': '/api/v3', 'FORGEJO': '/api/v1', 'GITLAB': '/api/v4'}
        target = bootstrap.Target(forge, base + suffix[forge], 'alice', 'project', 'main')
        info = {'id': 42, 'path_with_namespace': 'alice/project', 'full_name': 'alice/project',
                'private': True, 'visibility': 'private'}
        github = forge == 'GITHUB'
        gitlab = forge == 'GITLAB'
        endpoint = target.api + ('/projects' if gitlab else '/user/repos')

        def handler(request):
            self.assertEqual(request.url.host, 'forge.invalid')
            url = str(request.url).split('?')[0]
            if request.method == 'POST':
                self.assertEqual(url, endpoint)
                self.payload = json.loads(request.content)
                return httpx.Response(201, json=info)
            if url == target.endpoint and present:
                return httpx.Response(200, json=info)
            if url == target.endpoint:
                headers = {'X-OAuth-Scopes': 'repo'} if github and rights else {}
                return httpx.Response(404, headers=headers)
            if url == target.api + '/user':
                return httpx.Response(200, json={'id': 11, 'username': 'alice', 'login': 'alice'})
            if url == target.api + '/user/repos':
                return httpx.Response(200, json=[{'private': rights}])
            if url == target.api + '/personal_access_tokens/self':
                return httpx.Response(200, json={'active': True, 'scopes': ['api'] if rights else ['read_api']})
            if url == target.api + '/namespaces/alice':
                return httpx.Response(200, json={'kind': 'user', 'id': 17, 'full_path': 'alice'})
            self.fail(f'Requête simulée inattendue : {request.method} {url}')

        return target, httpx.Client(transport=httpx.MockTransport(handler))

    def test_absence_et_creation_vide_privee_des_trois_forges(self):
        for forge in bootstrap.FORGES:
            with self.subTest(forge=forge):
                target, client = self.fixtures(forge)
                claim = {'id': 'creation', 'state': 'RUNNING', 'visibility': 'private'}
                with (client, patch.object(bootstrap, 'target', return_value=target),
                      patch.object(bootstrap, 'client_for', return_value=nullcontext(client)),
                      patch.object(bootstrap, 'operation_lock', return_value=nullcontext()),
                      patch.object(bootstrap, 'claim', return_value=claim),
                      patch.object(bootstrap, 'finish', side_effect=lambda *args, **outcome: outcome)):
                    self.assertEqual(bootstrap.inspect_remote(client, target)['state'], 'absent')
                    result = bootstrap.create(Mock(), {}, forge, 'private', COMMIT)
                self.assertEqual(result['creation'], 'COMPLETE')
                self.assertEqual(result['repository_id'], 42)
                expected = (
                    {'name': 'project', 'path': 'project', 'namespace_id': 17,
                     'initialize_with_readme': False, 'visibility': 'private'}
                    if forge == 'GITLAB' else {'name': 'project', 'private': True, 'auto_init': False}
                )
                self.assertEqual(self.payload, expected)

    def test_404_ambigu_et_depot_existant(self):
        for forge in bootstrap.FORGES:
            with self.subTest(forge=forge):
                target, client = self.fixtures(forge, rights=False)
                with client:
                    self.assertEqual(bootstrap.inspect_remote(client, target),
                                     {'state': 'unknown', 'diagnostic': 'namespace-or-rights'})
                target, client = self.fixtures(forge, present=True)
                with client:
                    self.assertEqual(bootstrap.inspect_remote(client, target),
                                     {'state': 'present', 'repository_id': 42, 'visibility': 'private'})

    def test_perte_de_reponse_et_refus_de_visibilite(self):
        target, initial = self.fixtures('GITHUB')
        for status, diagnostic in [(None, 'creation-unconfirmed'), (422, 'namespace-or-visibility')]:
            with self.subTest(status=status):
                def handler(request):
                    if request.method != 'POST':
                        return initial._transport.handle_request(request)
                    if status is None:
                        raise httpx.ReadTimeout('Réponse simulée perdue', request=request)
                    return httpx.Response(status, json={'message': 'détail non projeté'})
                with (httpx.Client(transport=httpx.MockTransport(handler)) as client,
                      patch.object(bootstrap, 'target', return_value=target),
                      patch.object(bootstrap, 'client_for', return_value=nullcontext(client)),
                      patch.object(bootstrap, 'operation_lock', return_value=nullcontext()),
                      patch.object(bootstrap, 'claim', return_value={'id': 'creation'}),
                      patch.object(bootstrap, 'observe', return_value={'state': 'absent'}),
                      patch.object(bootstrap, 'finish', side_effect=lambda *args, **outcome: outcome)):
                    result = bootstrap.create(Mock(), {}, 'GITHUB', 'private', COMMIT)
                self.assertEqual(result['diagnostic'], diagnostic)
                self.assertEqual(result['state'], 'UNKNOWN' if status is None else 'FAILED')
        initial.close()


class PreparationTests(unittest.TestCase):
    def test_prevol_absent_vide_et_alimente_sur_les_trois_forges(self):
        for forge in bootstrap.FORGES:
            for state in ('absent', 'empty', 'populated'):
                with self.subTest(forge=forge, state=state):
                    project = Mock(pk='project', root='/sources', configuration={}, public_metadata={'values': {}})
                    observation = ({'state': 'absent'} if state == 'absent' else
                                   {'state': 'present', 'repository_id': 42, 'visibility': 'private'})
                    existing = {BRANCH: OTHER} if state == 'populated' else {}
                    dest = bootstrap.Target(forge, 'https://forge.invalid/api', 'alice', 'project', 'main')
                    with (
                        patch.object(forge_sync.Project.objects, 'get', return_value=project),
                        patch.object(forge_sync.Project.objects, 'select_for_update') as locked,
                        patch.object(forge_sync.transaction, 'atomic', return_value=nullcontext()),
                        patch.object(forge_sync, 'context', return_value=({}, 'alice', 'main', 'https://test', 0, {}, {})),
                        patch.object(forge_sync, 'local_position', return_value=('main', COMMIT)),
                        patch.object(forge_sync, 'local_git', return_value=b''),
                        patch.object(forge_sync, 'local_tags', return_value={TAG: COMMIT}),
                        patch.object(forge_sync, 'gitlab_sync_preflight'),
                        patch.object(forge_sync, 'refs', return_value=(OTHER, {}, {})) as existing_refs,
                        patch.object(bootstrap, 'observe', return_value=observation),
                        patch.object(bootstrap, 'all_refs', return_value=existing),
                        patch.object(bootstrap, 'target', return_value=dest),
                    ):
                        locked.return_value.get.return_value = project
                        preview = forge_sync.prepare('project', forge, 'admin')
                    self.assertEqual(preview['head'], COMMIT)
                    self.assertEqual(preview.get('first_push', False), state != 'populated')
                    self.assertEqual(preview.get('create_repository', False), state == 'absent')
                    self.assertEqual(preview.get('visibility'), 'private' if state != 'populated' else None)
                    self.assertEqual(preview['changes'][0]['ref'], TAG)
                    self.assertEqual(existing_refs.called, state == 'populated')


class PushTests(unittest.TestCase):
    def setUp(self):
        self.project = Mock(pk='project', root='/sources', public_metadata={'values': {}})
        self.record = {'first_push': True, 'create_repository': False, 'repository_id': 42,
                       'visibility': 'private', 'signature': 'config', 'nonce': 'prevol-123456789'}
        self.patch(forge_sync, 'context', return_value=({}, 'alice', 'main', 'https://test', 0, {}, {}))
        self.current = self.patch(forge_sync, 'local_position', return_value=('main', COMMIT))
        self.patch(forge_sync, 'local_tags', return_value={TAG: COMMIT})
        self.patch(forge_sync, 'claim_first', return_value=self.record.copy())
        self.patch(forge_sync, 'identity', return_value='config')
        self.saved = self.patch(forge_sync, 'save_first', side_effect=lambda project, forge, record, **outcome: {**record, **outcome})
        self.observe = self.patch(bootstrap, 'observe', return_value={'state': 'present', 'repository_id': 42, 'visibility': 'private'})
        self.refs = self.patch(bootstrap, 'all_refs')
        self.push = self.patch(forge_sync, 'remote_git', return_value=SimpleNamespace(returncode=0))
        self.create = self.patch(bootstrap, 'create', return_value={'state': 'COMPLETE', 'repository_id': 42, 'id': 'creation'})
        self.patch(bootstrap, 'receipt', return_value={'repository_id': 42, 'id': 'creation'})
        self.patch(sys.modules['cab_platform.forge_repository'], 'enqueue')

    def patch(self, obj, name, **kwargs):
        patcher = patch.object(obj, name, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def send(self):
        return forge_sync.first_push(self.project, 'GITLAB', 'admin', self.record['nonce'])

    def test_depot_vide_envoie_uniquement_le_sha_et_les_tags_confirmes(self):
        self.refs.side_effect = [{}, {BRANCH: COMMIT, TAG: COMMIT}]
        self.assertEqual(self.send()['head'], COMMIT)
        self.create.assert_not_called()
        args = self.push.call_args.args
        self.assertIn('--atomic', args)
        self.assertIn('--force-with-lease=' + BRANCH + ':', args)
        self.assertIn('--force-with-lease=' + TAG + ':', args)
        self.assertEqual(args[-2:], (COMMIT + ':' + BRANCH, COMMIT + ':' + TAG))
        self.assertEqual(self.saved.call_args.kwargs['verification'], 'MATCHED')

    def test_reference_distante_concurrente_arrete_le_push(self):
        self.refs.return_value = {'refs/heads/another-branch': OTHER}
        with self.assertRaisesRegex(Refused, 'forge-sync-refs-changed'):
            self.send()
        self.push.assert_not_called()

    def test_sha_local_modifie_arrete_le_push_apres_creation(self):
        self.record['create_repository'] = True
        self.record.pop('repository_id')
        forge_sync.claim_first.return_value = self.record
        self.current.side_effect = [('main', COMMIT), ('main', OTHER)]
        self.refs.return_value = {}
        with self.assertRaisesRegex(Refused, 'forge-push-head-changed'):
            self.send()
        self.create.assert_called_once()
        self.push.assert_not_called()
        self.assertEqual(self.saved.call_args.args[-1]['creation_id'], 'creation')

    def test_push_refuse_apres_creation_repris_sur_le_meme_depot(self):
        self.record['create_repository'] = True
        self.record.pop('repository_id')
        forge_sync.claim_first.return_value = self.record
        self.refs.side_effect = [{}, {}, {}, {BRANCH: COMMIT, TAG: COMMIT}]
        self.push.side_effect = [SimpleNamespace(returncode=1), SimpleNamespace(returncode=0)]
        self.patch(forge_sync, 'push_rejection', return_value=('forge-push-remote-rejected', True))
        with self.assertRaisesRegex(Refused, 'forge-push-remote-rejected'):
            self.send()
        self.assertEqual(self.saved.call_args.kwargs['verification'], 'EMPTY')
        forge_sync.claim_first.return_value = {**self.record, 'create_repository': False, 'repository_id': 42}
        self.assertTrue(self.send()['synchronized'])
        self.create.assert_called_once()

    def test_references_hors_envoi_signalees_par_la_verification(self):
        self.refs.side_effect = [{}, {BRANCH: COMMIT, TAG: COMMIT, 'refs/heads/extra': OTHER}]
        with self.assertRaisesRegex(Refused, 'forge-push-result-unknown'):
            self.send()
        self.assertEqual(self.saved.call_args.kwargs['state'], 'UNKNOWN')
        self.assertEqual(self.saved.call_args.kwargs['verification'], 'DIVERGED')

    def test_transport_inconnu_ne_devient_pas_un_succes(self):
        self.refs.return_value = {}
        self.push.side_effect = Refused('forge-push-transport-unknown', 409)
        with self.assertRaisesRegex(Refused, 'forge-push-result-unknown'):
            self.send()
        self.assertEqual(self.saved.call_args.kwargs['push'], 'UNKNOWN')


class LocalCommitTests(unittest.TestCase):
    def test_seul_le_premier_commit_declenche_la_creation(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = SimpleNamespace(pk='recette', root=temporary, creation_state='READY',
                                      owner_uid=os.getuid(), owner_gid=os.getgid(),
                                      public_metadata={'values': {'GIT_USER_NAME': 'Recette CAB',
                                                                  'GIT_USER_EMAIL': 'recette@example.invalid'}})
            subprocess.run(['/usr/bin/git', 'init', '--template=', temporary],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            content = Path(temporary) / 'contenu'
            with (patch.object(project_git.Project.objects, 'get', return_value=project),
                  patch.object(django.db, 'connection', Mock(cursor=Mock(return_value=nullcontext(Mock())))),
                  patch.object(project_git, 'commit_progress'),
                  patch.object(project_git, '_refresh_status'),
                  patch.object(bootstrap, 'initialize_after_first_commit', return_value={'GITHUB': {'state': 'COMPLETE'}}) as initialize):
                content.write_text('premier\n', encoding='utf-8')
                first = project_git.commit_local('recette', tag='', description='Commit saisi')
                self.assertTrue(first['created'])
                self.assertIn('GITHUB', first['forge_initialization'])
                self.assertRegex(initialize.call_args.args[1], r'^[0-9a-f]{40,64}$')
                content.write_text('deuxième\n', encoding='utf-8')
                self.assertEqual(project_git.commit_local('recette', tag=''), {'created': True})
                self.assertEqual(project_git.commit_local('recette', tag=''), {'created': False})
                initialize.assert_called_once()


if __name__ == '__main__':
    unittest.main(verbosity=2)
