import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
import tempfile
from threading import Thread
import unittest

sys.path.insert(0,str(Path.cwd()/'src'))

from cab_platform.ted_live_evidence import ActiveRevision, Consumer, LiveEvidenceError, require_reportable, verify


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class LiveEvidenceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.page = self.root / 'index.html'
        self.page.write_bytes(b'Portail initial')
        self.incarnation = 'service-1'
        self.rotate = False
        state = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                content = state.page.read_bytes()
                if self.path == '/revision':
                    content = json.dumps({
                        'consumer': 'test-portal', 'incarnation': state.incarnation,
                        'deployment_root': str(state.root), 'digest': digest(content),
                    }).encode()
                if state.rotate and self.path == '/':
                    state.incarnation = 'service-2'
                self.send_response(200)
                self.end_headers()
                self.wfile.write(content)

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        Thread(target=server.serve_forever, daemon=True).start()
        self.consumer = Consumer(f'http://127.0.0.1:{server.server_port}',
                                 '/revision', 'test-portal', str(self.root))

    def test_serves_changed_bytes(self):
        new = b'Portail modifie'
        self.page.write_bytes(new)
        receipt = verify(self.consumer, digest(new), {'/': digest(new)})
        self.assertEqual(receipt['digest'], digest(new))

    def test_rejects_stale_load(self):
        new = digest(b'Portail modifie')
        with self.assertRaisesRegex(LiveEvidenceError, 'ted-live-revision-divergent'):
            verify(self.consumer, new, {'/': new})

    def test_rejects_different_functional_response(self):
        with self.assertRaisesRegex(LiveEvidenceError, 'ted-live-functional-check-failed'):
            verify(self.consumer, digest(self.page.read_bytes()), {'/': digest(b'autre')})

    def test_rejects_restarted_consumer(self):
        self.rotate = True
        value = digest(self.page.read_bytes())
        with self.assertRaisesRegex(LiveEvidenceError, 'ted-live-revision-changed'):
            verify(self.consumer, value, {'/': value})

    def test_report_requires_live_receipt_and_matching_scope(self):
        value = digest(self.page.read_bytes())
        revision = ActiveRevision(self.consumer.name, self.incarnation, str(self.root), value)
        checks = {'/': value}
        with self.assertRaisesRegex(LiveEvidenceError, 'ted-live-evidence-required'):
            require_reportable(self.consumer, revision, None, checks)
        receipt = verify(self.consumer, value, checks)
        require_reportable(self.consumer, revision, receipt, checks)
        with self.assertRaisesRegex(LiveEvidenceError, 'ted-live-evidence-incomplete'):
            require_reportable(self.consumer, revision, receipt, {'/other': value})
        restarted = ActiveRevision(self.consumer.name, 'service-2', str(self.root), value)
        with self.assertRaisesRegex(LiveEvidenceError, 'ted-live-evidence-stale'):
            require_reportable(self.consumer, restarted, receipt, checks)

    def test_rejects_other_origin(self):
        other = Consumer('http://192.0.2.3:8790', self.consumer.witness_path,
                         self.consumer.name, self.consumer.deployment_root)
        value = digest(self.page.read_bytes())
        with self.assertRaisesRegex(LiveEvidenceError, 'ted-live-origin-invalid'):
            verify(other, value, {'/': value})


class MandateGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import sys
        sys.path.insert(0,str(Path.cwd()/'src'))
        from django.conf import settings
        settings.configure(SECRET_KEY='recette',
                           INSTALLED_APPS=['django.contrib.auth','django.contrib.contenttypes','cab_platform.core'],
                           DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3','NAME': ':memory:'}})
        import django
        django.setup()

    def test_isolated_preflight_is_refused_under_current_mandate(self):
        from types import SimpleNamespace
        from cab_platform import ted_host
        from cab_platform.core.commands import Refused
        run=SimpleNamespace(configuration={'catalog_actions':[{'type':'mandat','code':'TED','version':'0.2.0'}]})
        for profile in ('project-worktree', 'cab-actions'):
            with self.subTest(profile=profile), self.assertRaisesRegex(Refused, 'ted-active-consumer-required'):
                ted_host.qualify(run,{'profile':profile})

    def test_obsolete_mandate_keeps_recorded_policy(self):
        from types import SimpleNamespace
        from cab_platform import ted_host
        run=SimpleNamespace(configuration={'catalog_actions':[{'type':'mandat','code':'TED','version':'0.1.5'}]})
        self.assertFalse(ted_host.live_contract(run))

    def test_package_authorization_requires_local_administrator(self):
        from types import SimpleNamespace
        from cab_platform import ted_host
        from cab_platform.core.commands import Refused
        with self.assertRaisesRegex(Refused, 'ted-active-package-administrator-required'):
            ted_host.authorize_active_package(SimpleNamespace(active=True,role='coder',uid=1000),{})

    def test_live_and_historical_verdicts(self):
        from cab_platform import stage_actions,ted_host
        self.assertIn('déploiement actif',stage_actions.ted_preflight_note({'state':'ACTIVE','test_target':'active-host'}))
        self.assertIn('candidat',stage_actions.ted_preflight_note({'state':'ACTIVE'}))
        self.assertIn('TED suspendu',stage_actions.ted_preflight_note({'state':'REFUSED','reason':'test'}))
        self.assertIn('RESTORE_PENDING',ted_host.OPEN)


if __name__ == '__main__':
    unittest.main(verbosity=2)
