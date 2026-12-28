"""Régressions sur les réponses JSON partielles, sans accès réseau."""
import ast
import json
import re
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

source = Path(__file__).with_name('AI-Recruteur-Pro-v80-full_V61.py')
names = {'_normalize_profiler_data', '_profiler_cache_key', '_professional_only',
         'analyze_profiler_predictif', 'safe_json_parse'}
nodes = [n for n in ast.parse(source.read_text(encoding='utf8')).body
         if isinstance(n, ast.FunctionDef) and n.name in names]
code = compile(ast.Module(body=nodes, type_ignores=[]), str(source), 'exec')


class ProfilerFlux(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.scope = dict(anthropic=SimpleNamespace(Anthropic=Mock()),
                          _v80_retry_api_stream=self.api,
                          get_plan_param=lambda key, default: default,
                          _check_llm_truncation=lambda *args: False, json=json, re=re)
        exec(code, self.scope)

    def simulate(self, base, extra):
        self.api.side_effect = [(json.dumps(x), None) for x in (base, extra)]
        return self.scope['analyze_profiler_predictif']('simulation', 'CV fictif', 'test')

    def test_partial(self):
        result = self.simulate({'identite': None, 'section_4_competences': None,
                                'metiers_actuels': None}, {'metiers_futur': None})
        self.assertNotIn('error', result)
        self.assertEqual(self.api.call_count, 2)
        self.assertNotIn('metiers_futur', result)

    def test_wrong_types(self):
        result = self.simulate({
            'section_4_competences': {'hard_skills': 'SQL', 'soft_skills': None},
            'metiers_actuels': {'metiers_parfaits': [None, 'Chef', {'titre': None}]}
        }, {'section_4_competences': None,
            'metiers_futur': {'metiers_ia_augmentes': [{'titre': 'Test', 'compatibilite': '0%'}]}})
        self.assertEqual(result['section_4_competences']['hard_skills'], ['SQL'])
        self.assertEqual(result['metiers_actuels']['metiers_parfaits'], [{'titre':'Chef'}])
        self.assertEqual(result['metiers_futur']['metiers_ia_augmentes'][0]['compatibilite'],'0%')

    def test_bad_extension(self):
        result = self.simulate({'identite': {'nom_detecte':'Exemple'}}, {'error':'indisponible'})
        self.assertIn('_split_warning', result)
        self.assertEqual(result['identite']['nom_detecte'], 'Exemple')

    def test_cache(self):
        key = self.scope['_profiler_cache_key']
        item = {'cv_name':'CV.pdf','data':{'nom':'A'}}
        old = key([item], {}, '')
        self.assertEqual(old, key([item], {}, ''))
        self.assertNotEqual(old, key([item], {'name':'Entreprise'}, ''))
        item['data']['nom'] = 'B'
        self.assertNotEqual(old, key([item], {}, ''))
