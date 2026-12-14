'''Contrôles techniques des tableaux Sessions, sans navigateur.'''

import ast
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).absolute().parents[1] / 'candidate'


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


class SessionTables(unittest.TestCase):
    def test_shared_headers_and_both_row_kinds(self):
        tables = read('frontend/src/SessionLifecycle.tsx')
        main = read('frontend/src/main.tsx')
        match = re.search(r'const sessionColumns=\[(.*?)\n\]', tables, re.S)
        columns = ast.literal_eval('[' + match[1] + ']')
        self.assertEqual(columns, [
            ['RUN', 'Session'], ['Lot'], ['Change'], ['Profil'], ['État'],
            ['Étapes', 'validées'], ['Tâches', 'validées'], ['Horodatage'],
            ['Durée'], ['Coût'], ['Actions'],
        ])
        self.assertIn('second&&<><br/>{second}</>', tables)
        self.assertIn('sessionColumns.length+1+Number(showProject)', tables)
        self.assertEqual(main.count('<SessionTableHeader'), 2)
        self.assertEqual(tables.count('<SessionTableHeader'), 1)
        self.assertIn('SessionTimestampCell value={row.updated}', main)
        self.assertIn('SessionTimestampCell value={row.archived_at}', tables)
        date, time = tables.index("toLocaleDateString('fr-FR'"), tables.index("toLocaleTimeString('fr-FR'")
        self.assertIn('<br/>', tables[date:time])
        self.assertIn("second:'2-digit'", tables[time:])
        self.assertIn('project-archives', main)
        self.assertIn('metrics?metrics.lotCode:row.lot_code', tables)

    def test_attested_lot_source(self):
        module = ast.parse(read('src/cab_platform/session_lot_codes.py'))
        names = {'FENCE', 'HEADING', 'LOT'}
        parser = [node for node in module.body if
                  isinstance(node, ast.Assign) and node.targets[0].id in names or
                  isinstance(node, ast.FunctionDef) and node.name == 'parse_lot']
        namespace = {'re': re}
        exec(compile(ast.Module(body=parser, type_ignores=[]), '<lot>', 'exec'), namespace)
        parse = namespace['parse_lot']
        for document, expected in (
            ('# C08 — Mise à jour', 'C08'), ('# L1', 'L1'),
            ('~~~md\n# C08\n~~~\n# PA01 — Projet', 'PA01'),
            ('# Le projet\n# C08 — Annexes', None), ('# C08 dans le texte', None),
        ):
            with self.subTest(document=document):
                self.assertEqual(parse(document.encode()), expected)

    def test_postgresql_and_electric_contract(self):
        models = read('src/cab_platform/core/models.py')
        migration = read('src/cab_platform/core/migrations/0089_session_lot_codes.py')
        self.assertIn('lot_codes=models.JSONField(null=True)', models)
        self.assertIn('lot_code=models.TextField(null=True)', models)
        self.assertIn("AddField('codingsession', 'lot_codes', models.JSONField(null=True))", migration)
        self.assertIn('GRANT SELECT (lot_code)', migration)
        self.assertIn("stored[current.run_id] = code", read('src/cab_platform/session_lot_codes.py'))
        self.assertIn("'lot_code':projection.lot_code", read('src/cab_platform/core/api.py'))
        self.assertIn('archived,change,lot_code,generation', read('src/cab_platform/web_views.py'))


if __name__ == '__main__':
    unittest.main()
