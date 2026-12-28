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
         'analyze_profiler_predictif', 'safe_json_parse', '_report_values', '_report_section',
         '_market_report_html', 'analyze_market_positioning_france'}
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

    def test_professional_evidence(self):
        data = self.simulate({
            'section_2_psychometrique': {'organisation_travail': 'Planning', 'mbti_estime':'INTJ'},
            'section_3_audit_cognitif': {'score_qe_estime': 120, 'mise_en_situation':'Arbitrage'},
        }, {'section_5_profil_atypique': {'marqueurs_hpi':'Test', 'transferts':['Maintenance']}})
        self.assertEqual(data['section_2_psychometrique'], {'organisation_travail':'Planning'})
        self.assertEqual(data['section_3_audit_cognitif'], {'mise_en_situation':'Arbitrage'})
        self.assertEqual(data['section_5_profil_atypique'], {'transferts':['Maintenance']})
        self.assertIn('entretien', data['_missing_sections'])
        for call in self.api.call_args_list:
            self.assertNotIn('{{', call.kwargs['messages'][0]['content'])

    def test_extraits_test_associe(self):
        self.api.side_effect = [(json.dumps({'extraits_test':['Planning', 'Inventé']}), None),
                                ('{"synthese_profiler":{"valeur_ajoutee":"abc"}}', None)]
        result = self.scope['analyze_profiler_predictif']('simulation', 'CV', 'test', 'Planning partagé')
        self.assertEqual(result['section_2_psychometrique']['test_fourni'], ['Planning'])
        self.assertNotIn('Inventé', str(result))

    def test_market_partial(self):
        page = self.scope['_market_report_html']({
            'synthese_positionnement': {'note':0, 'verdict':'N/A'},
            'top_10_entreprises_matching':[{'nom':'A&B', 'action':'<script>'}, {'nom':'B', 'poste':'Chef'}, {'nom':'CibleTest', 'secteur':'N/A'}]})
        for item in ('CibleTest', 'A&amp;B', 'Chef', '&lt;script&gt;', '>0<'):
            self.assertIn(item, page)
        for item in ('N/A', '<script>', '50-70K'):
            self.assertNotIn(item, page)

    def test_marche_indisponible(self):
        from unittest.mock import patch
        with patch('anthropic.Anthropic', side_effect=RuntimeError('hors ligne')):
            data = self.scope['analyze_market_positioning_france']('test', {}, '')
        self.assertEqual(set(data), {'error'})

    def test_truncation(self):
        self.scope['_check_llm_truncation'] = lambda *args: True
        data = self.simulate({'identite':{}}, {'synthese_profiler':{'forces_cles':['A']}})
        self.assertIn('_source_warning', data)
        self.assertIn('_split_warning', data)
        self.assertEqual(data['synthese_profiler']['forces_cles'], ['A'])
