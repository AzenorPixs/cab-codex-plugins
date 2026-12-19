"""Protection de la préimage lors de la régénération manuelle d’un relevé."""

from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.append('/usr/lib/cab/python-vendor')

import django
from django.conf import settings

if not settings.configured:
    settings.configure(INSTALLED_APPS=['cab_platform.core'])
    django.setup()

from cab_platform import project_template_sync as sync
from cab_platform.core.commands import Refused


class ManualDevopsRecoveryTests(unittest.TestCase):
    def setUp(self):
        manager = self.enterContext(patch.object(sync.Project.objects, 'select_for_update'))
        self.project = manager.return_value.get.return_value
        self.actions = Mock()
        self.enterContext(patch.object(sync, 'preserve_revision', self.actions.backup))
        self.enterContext(patch.object(sync, 'publish_project_catalogue', self.actions.publish))
        self.enterContext(patch.object(sync.devops, 'refresh_project_devops', self.actions.regenerate))
        self.status = self.enterContext(patch.object(sync.devops, 'project_devops_info'))
        self.refresh = sync.regenerate_project_devops.__wrapped__

    def test_backup_precedes_conversion_of_the_requested_revision(self):
        self.status.return_value = {'status': 'legacy-layout', 'sha256': 'before', 'content': 'Notes exactes'}
        self.actions.regenerate.return_value = {'sha256': 'after', 'reference_sha256': 'model'}

        self.refresh('project', 'before')

        self.assertEqual(self.actions.mock_calls[0].args, (self.project, 'DEVOPS.md', 'Notes exactes'))
        self.assertEqual([call[0] for call in self.actions.mock_calls], ['backup', 'regenerate', 'publish'])
        self.actions.publish.assert_called_once_with(self.project, {'cab_sha256': 'after', 'reference_sha256': 'model'})

    def test_a_stale_request_does_not_replace_the_backup(self):
        self.status.return_value = {'status': 'legacy-layout', 'sha256': 'external', 'content': 'Nouvelle édition'}
        self.actions.regenerate.side_effect = Refused('devops-project-document-conflict', 409)

        with self.assertRaisesRegex(Refused, 'devops-project-document-conflict'):
            self.refresh('project', 'before')

        self.actions.backup.assert_not_called()
        self.actions.publish.assert_not_called()
