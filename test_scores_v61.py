"""Exports candidat V61 sans session Streamlit ni appel à Claude."""
import ast
import base64
import hashlib
import random
import unittest
import uuid
from datetime import datetime
from pathlib import Path

source = Path(__file__).with_name('AI-Recruteur-Pro-v80-full_V61.py')
names = {'_job_score', '_job_rows', '_job_percent', 'generate_obfuscated_css_classes',
         'generate_invisible_watermarks_candidate', 'fragment_text_with_spans',
         'score_to_visual_only', 'generate_candidate_html_v75_core'}
nodes = [n for n in ast.parse(source.read_text(encoding='utf8')).body
         if isinstance(n, ast.FunctionDef) and n.name in names]
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(source), 'exec'))


class ScoresV61(unittest.TestCase):
    def render(self, row, future=None):
        data = {'metiers_actuels': {'metiers_parfaits': [None, row]},
                'metiers_futur': future}
        return generate_candidate_html_v75_core({'data': data}, 'Test')

    def test_absence(self):
        for value in (None, '', 'N/A', False, [], -1, 101, float('nan'), float('inf')):
            with self.subTest(value=value):
                self.assertIsNone(_job_score(value))
                page = self.render({'titre': 'Test', 'match_score': value})
                self.assertIn('>Non évalué</span>', page)
                self.assertNotIn('Parfaitement adapté', page)
                self.assertIn('Aucune projection métier renseignée', page)
        self.assertIn('>Non évalué</span>', self.render({'titre': 'Test'}))

    def test_seuils(self):
        for score, text in [(0, 'À examiner'), (75, 'Très compatible'),
                            ('89,5 %', 'Très compatible'), ('90%', 'Parfaitement adapté'),
                            (100, 'Parfaitement adapté')]:
            with self.subTest(score=score):
                self.assertIn(text, self.render({'titre': 'Test', 'match_score': score}))
        self.assertEqual(_job_percent(_job_score('0%')), '0%')
        self.assertEqual(_job_percent(_job_score(None)), 'Non évalué')

    def test_horizons(self):
        page = self.render({'match_score': 92}, {
            'horizon_2025_2027': None,
            'horizon_2028_2030': [{'titre': 'Mission future', 'compatibilite': None}],
            'metiers_ia_augmentes': [{'titre': 'Mission IA', 'compatibilite': '83 %'}]})
        self.assertIn('Mission future', page)
        self.assertIn('Mission IA', page)
        self.assertNotIn('None%', page)
        self.assertNotIn('width:', score_to_visual_only(None))
        self.assertIn('width:0%', score_to_visual_only(0))


class ApercuStreamlit(unittest.TestCase):
    def preview(self, data):
        from streamlit.testing.v1 import AppTest
        text = source.read_text(encoding='utf8')
        helpers = text[text.index('def _job_score('):text.index('def generate_profiler_html(')]
        app = AppTest.from_string('import streamlit as st\n' + helpers +
                                  f'_render_job_preview({data!r})').run(timeout=30)
        self.assertFalse(app.exception)
        return '\n'.join(item.value for item in app.markdown)

    def test_mixte(self):
        result = self.preview({
            'metiers_actuels': {'metiers_parfaits': [
                {'titre': 'A', 'match_score': '85 %', 'justification': None},
                {'titre': 'B', 'match_score': None}]},
            'metiers_futur': {
                'horizon_2025_2027': [{'titre': 'C', 'compatibilite': '87,5 %'}],
                'horizon_2028_2030': [{'titre': 'D', 'compatibilite': 0}],
                'metiers_ia_augmentes': [
                    {'titre': 'E', 'compatibilite': '90%'},
                    {'titre': 'F', 'compatibilite': 'N/A'},
                    {'titre': 'G', 'compatibilite': '0'}]}})
        for expected in ('🟢 **A** (85%)', '⚪ **B** (Non évalué)', '**C** (87.5%)',
                         '**D** (0%)', '**E** (90%) - IA+', '**F** (Non évalué) - IA+',
                         '**G** (0%) - IA+'):
            self.assertIn(expected, result)

    def test_listes_incompletes(self):
        result = self.preview({'metiers_actuels': None, 'metiers_futur': {
            'horizon_2025_2027': None, 'horizon_2028_2030': 'inconnu',
            'metiers_ia_augmentes': [None, 'texte', {'titre': 'A'}]}})
        self.assertIn('**A** (Non évalué)', result)
