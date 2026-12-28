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
