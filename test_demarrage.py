"""Lancer avec python -m unittest test_demarrage dans l'environnement du projet."""
import shutil
import tempfile
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent

class Demarrage(unittest.TestCase):
    def test_copie_isolee(self):
        for name in ('AI-Recruteur-Pro-v80-full_V61.py', 'accueil.py'):
            with self.subTest(name=name), tempfile.TemporaryDirectory(prefix='Test API CV ') as tmp:
                script=Path(tmp)/name
                shutil.copyfile(ROOT/name,script)
                app=AppTest.from_file(str(script)).run(timeout=45)
                self.assertFalse(app.exception)
                self.assertIn('controle.py',app.error[0].value)
                self.assertIn('rome.csv',app.error[0].value)

    def test_exemple_facultatif(self):
        """Le panneau doit fonctionner même avec un ancien controle.py."""
        import ast
        import textwrap
        for name, alias in [('AI-Recruteur-Pro-v80-full_V61.py', 'controle58'),
                            ('accueil.py', 'controle')]:
            source = (ROOT/name).read_text(encoding='utf8')
            lines = source.splitlines()
            start = next(i for i, line in enumerate(lines) if line.strip().startswith('_exemple_public ='))
            block = textwrap.dedent('\n'.join(lines[start:start+6]))
            ast.parse(block)
            for legacy in (True, False):
                with self.subTest(name=name, legacy=legacy):
                    module = 'object()' if legacy else 'SimpleNamespace(exemple_profiler_public=lambda: st.text("PDF"))'
                    app = AppTest.from_string(
                        'from types import SimpleNamespace\nimport streamlit as st\n'
                        + alias + ' = ' + module + '\n' + block + '\nst.text("Profiler")'
                    ).run(timeout=30)
                    self.assertFalse(app.exception)
                    self.assertEqual([v.value for v in app.text], ['Profiler'] if legacy else ['PDF','Profiler'])
                    self.assertEqual(len(app.get('link_button')), int(legacy))
