import unittest
from controle import analyze
from vocabulaire import GROUPS
from modeles import calibrate, exercises, stress
from projection import report_html

def audit(text):
    return analyze([('CV',text,[])],GROUPS)

class Documents(unittest.TestCase):
    def test_header(self):
        r=audit('PARCOURS | 2024–2017\nEXPÉRIENCE PROFESSIONNELLE | 2016–2012')
        self.assertFalse(r['questions'] or r['periodes'])
        self.assertTrue(audit('Atelier | Chef | 2023–2021')['questions'])
    def test_months(self):
        r=audit('sept.–nov. 2022\nnov. 2021–juin 2022\njanvier–février 2020')
        self.assertEqual([x['periode'] for x in r['periodes']],['09/2022–11/2022','11/2021–06/2022','01/2020–02/2020'])
        self.assertTrue(audit('mars 2021–août 2020')['questions'])
        self.assertFalse(audit('nov.–mars 2022')['questions'])
    def test_context(self):
        self.assertFalse(audit('Continuité sans interruption : Python\nPython')['questions'])
        self.assertTrue(audit('Sans expérience : Python\nPython')['questions'])
    def test_graph(self):
        a='A | Études | 2021\nHVAC\nB | Terrain | 2022\n'
        self.assertEqual(audit(a+'CVC')['passerelles'][0]['mention'],'CVC')
        self.assertFalse(audit(a+'Sans CVC')['passerelles'])
        self.assertFalse(audit(a+'COMPÉTENCES\nCVC')['passerelles'])
    def test_html(self):
        s=report_html({'essais':exercises('<script> | 0 1')})
        self.assertIn('&lt;script&gt;',s)
        self.assertNotIn('<script>',s)

class Models(unittest.TestCase):
    def test_leverage(self):
        obs=[(10,15)]*3+[(10,10),(10,10),(100,150)]
        self.assertEqual(calibrate(obs)['facteur'],1)
    def test_reversal(self):
        history=[(10,15)]*9+[(10,8)]*10
        self.assertEqual(calibrate(history)['facteur'],.8)
    def test_unstable(self):
        self.assertEqual(calibrate([(1,100)]*10)['facteur'],1)
        self.assertEqual(calibrate([(1,1.01)]*10)['facteur'],1)
    def test_forward(self):
        r=calibrate([(10,15)]*6+[(10,10)])
        self.assertEqual((r['essais_sélection'],r['erreur_sélection_h'],r['témoin_sélection_h']),(1,5,0))
    def test_deterministic(self):
        args=(40,5,80,2,70,0,20,10)
        a=stress(*args)
        self.assertEqual(a,stress(*args))
        p=a[1][0]
        self.assertLess(p['p10_j'],p['p50_j'])
        self.assertLess(p['p50_j'],p['p90_j'])
    def test_no_variance(self):
        p=stress(40,5,100,2,100,0,0,0)[1][0]
        self.assertEqual((p['p10_j'],p['p50_j'],p['p90_j']),(56,56,56))
        self.assertIn('état',stress(40,5,10,2,100,0,10,10)[1][0])
    def test_trials(self):
        series=exercises('A | 0 0 0 1 1 1\nB | 1 0\nC | 1 0 1 0 1 1')
        self.assertIn('Changement',series[0]['intervalle_modèle'])
        self.assertIn('Non calculé',series[1]['intervalle_modèle'])
        self.assertIn('%',series[2]['intervalle_modèle'])
        self.assertRaises(ValueError,exercises,'Test | 1 2')
