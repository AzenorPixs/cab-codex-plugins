from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import TestCase

from cab_platform import project_templates as templates
from .commands import Refused
from .models import ProjectTemplate


class ProjectTemplateTests(TestCase):
    def setUp(self):
        state = self.enterContext(TemporaryDirectory())
        self.enterContext(patch.object(templates, 'STATE', Path(state)))
        self.editable = {'bash': 'Bash, Shell', 'html_css': 'CSS,HTML',
                         'javascript': 'JavaScript,TypeScript', 'postgresql': 'PostgreSQL',
                         'python': ''}

    def test_existing_customization_is_available_and_saved_in_postgresql(self):
        directory = templates.STATE / 'templates'
        directory.mkdir()
        legacy = directory / 'CODING_RULES.md.json'
        templates.atomic_json(legacy, '# Contenu existant\n')
        initial = templates.template_revision(templates.CODING_RULES)
        self.assertEqual(initial['content'], '# Contenu existant\n')
        self.assertEqual(initial['publication_variables']['html_css'], ['CSS', 'HTML'])
        self.assertFalse(ProjectTemplate.objects.exists())

        saved = templates.save_template(templates.CODING_RULES, initial['content'],
                                        initial['sha256'], self.editable)
        self.assertNotEqual(saved['sha256'], initial['sha256'])
        self.assertEqual(saved, templates.template_revision(templates.CODING_RULES))
        self.assertEqual(ProjectTemplate.objects.get().publication_variables['bash'], ['Bash', 'Shell'])
        self.assertEqual(saved['publication_variables']['python'], [])
        self.assertEqual(templates.read_json(legacy), '# Contenu existant\n')

        with self.assertRaises(Refused) as failure:
            templates.save_template(templates.CODING_RULES, '# Conflit', initial['sha256'], self.editable)
        self.assertEqual(failure.exception.code, 'template-conflict')
        self.assertEqual(saved, templates.template_revision(templates.CODING_RULES))

        updated = templates.save_template(templates.CODING_RULES, '# Depuis le document intégral',
                                          saved['sha256'])
        self.assertEqual(updated['publication_variables'], saved['publication_variables'])

    def test_invalid_lists_roll_back_first_save(self):
        initial = templates.template_revision(templates.CODING_RULES)
        with self.assertRaises(Refused) as failure:
            templates.save_template(templates.CODING_RULES, '# Invalide', initial['sha256'], {'bash': 'Bash'})
        self.assertEqual(failure.exception.code, 'template-publication-variables-invalid')
        self.assertFalse(ProjectTemplate.objects.exists())
