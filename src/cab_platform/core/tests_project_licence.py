from base64 import b64decode, b64encode
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from cab_platform import project_configuration_edit as configuration
from cab_platform.core.commands import Refused
from cab_platform.project_metadata import PROJECT_LICENCE, public_value, read_metadata


class ProjectLicenceTests(TestCase):
    def setUp(self):
        self.project = SimpleNamespace(pk='project', root='/project', identifier='project',
                                       owner_uid=1000, public_metadata={})
        self.source = b'PROJECT_ID=project\n'
        self.enterContext(patch.object(configuration.transaction, 'atomic', nullcontext))
        self.enterContext(patch.object(configuration.Project.objects, 'select_for_update')).return_value.get.return_value = self.project
        self.enterContext(patch.object(configuration.Project.objects, 'exclude')).return_value.filter.return_value.exists.return_value = False
        self.enterContext(patch.object(configuration.VersionPolicyMigration.objects, 'filter')).return_value.exists.return_value = False
        self.enterContext(patch.object(configuration, 'require_configuration_revision'))
        self.enterContext(patch.object(configuration, 'file_operation', side_effect=self.file_operation))
        self.enterContext(patch.object(configuration, 'synchronize'))
        self.catalogue = self.enterContext(patch('cab_platform.administration.project_license_names',
                                                 return_value=['MIT', 'WTFPL', 'Apache-2.0']))

    def file_operation(self, _project, request):
        if request['op'] == 'env-write':
            self.source = b64decode(request['content'])
        return {'content': b64encode(self.source).decode(), 'digest': sha256(self.source).hexdigest()}

    def projected_values(self):
        with TemporaryDirectory() as root:
            (Path(root) / 'project.env').write_bytes(self.source)
            return read_metadata(Path(root))['values']

    def test_select_multiple_licences_then_restore_inheritance(self):
        with patch('cab_platform.administration.project_default_license_row') as default:
            default.return_value.settings = {'license': 'WTFPL'}
            configuration.edit(self.project.pk, {PROJECT_LICENCE: 'MIT,Apache-2.0'}, 'revision')
            projected = self.projected_values()
            self.assertEqual(projected[PROJECT_LICENCE], 'MIT,Apache-2.0')
            self.assertEqual(configuration.effective_project_licences(projected), ['MIT', 'Apache-2.0'])
            default.assert_not_called()

            configuration.edit(self.project.pk, {PROJECT_LICENCE: ''}, 'revision')
            projected = self.projected_values()
            self.assertNotIn(PROJECT_LICENCE, projected)
            self.assertEqual(configuration.effective_project_licences(projected), ['WTFPL'])
            default.return_value.settings = {'license': 'MIT'}
            self.assertEqual(configuration.effective_project_licences(projected), ['MIT'])

    def test_reject_unknown_repeated_and_invalid_licences_before_writing(self):
        for value in ('MIT,inconnue', 'MIT,MIT', 'MIT,', 'MIT\nWTFPL'):
            with self.subTest(value=value), self.assertRaises(Refused):
                configuration.edit(self.project.pk, {PROJECT_LICENCE: value}, 'revision')
            self.assertEqual(self.source, b'PROJECT_ID=project\n')

    def test_accept_and_project_a_selection_beyond_the_scalar_limit(self):
        names = [f'Licence-{number:04d}' for number in range(500)]
        value = ','.join(names)
        self.catalogue.return_value = names
        self.assertGreater(len(value), 4096)
        self.assertTrue(public_value(PROJECT_LICENCE, value))
        configuration.edit(self.project.pk, {PROJECT_LICENCE: value}, 'revision')
        self.assertEqual(self.projected_values()[PROJECT_LICENCE], value)
