import unittest
from itertools import permutations
from transfert import cas, bilan, CONTEXTES, INEDIT, AIDE
from projection import report_html

class Transfert(unittest.TestCase):
    def setUp(self):
        self.items=cas('Production industrielle','Archives',21)
        self.answers=[item['attendu'] for item in self.items]

    def run_case(self,novel=INEDIT,helped=AIDE[2]):
        return bilan(self.items,self.answers,novel,helped,'<script>')

    def test_domains(self):
        for a,b in permutations(CONTEXTES,2):
            for seed in range(100):
                items=cas(a,b,seed)
                self.assertEqual(items,cas(a,b,seed))
                self.assertNotEqual(items[0]['attendu'],items[1]['attendu'])
                for item in items:
                    numbers={}
                    for row in item['données']:
                        key,val=row.split(' = ')
                        numbers[key]=int(val.split()[0])*(int(val.split()[3]) if 'lots' in val else 1)
                    self.assertEqual(item['attendu'],numbers['Fin relevée']-numbers['Début de période']
                         -numbers['Unités '+CONTEXTES[item['contexte']][1]]+numbers['Unités '+CONTEXTES[item['contexte']][2]])
    def test_same(self):
        self.assertRaises(ValueError,cas,'Archives','Archives',21)
    def test_invalid(self):
        for value in ('','0.5','nan','1e9','2+2','-'):
            self.answers[1]=value
            self.assertRaises(ValueError,self.run_case)
    def test_missing(self):
        self.answers.pop()
        self.assertRaises(ValueError,self.run_case)
    def test_known(self):
        for v in ['Déjà pratiqué','Inconnu']:
            self.assertIn('non établie',self.run_case(v)['constat'])
    def test_aided(self):
        for v in AIDE[:2]:
            self.assertIn('Autonomie non établie',self.run_case(helped=v)['constat'])
    def test_reference(self):
        self.answers[0]+=1
        self.assertIn('non interprétable',self.run_case()['constat'])
    def test_target(self):
        self.answers[1]+=1
        self.assertIn('non reproduit',self.run_case()['constat'])
    def test_adapt(self):
        self.answers[2]+=1
        self.assertIn('conversion',self.run_case()['constat'])
    def test_export(self):
        result=self.run_case()
        self.assertIn('Trois écarts exacts',result['constat'])
        page=report_html({'transfert':result})
        self.assertNotIn('<script>',page)
        self.assertIn('&lt;script&gt;',page)
        self.assertIn('Archives',page)
        self.assertFalse(report_html({}))

class Atelier(unittest.TestCase):
    def test_suivi(self):
        from transfert import ETATS,synthese
        rows=[(ETATS[1],'résultat consigné')]*3
        self.assertIn('différé',synthese(rows+[(ETATS[0],'')],INEDIT))
        self.assertIn('quatre tâches',synthese(rows+rows[:1],INEDIT))
        self.assertIn('avec aide',synthese(rows+[(ETATS[2],'indice')],INEDIT))
        self.assertRaises(ValueError,synthese,rows+[(ETATS[1],'')],INEDIT)
        self.assertIn('non établie',synthese(rows+rows[:1],'Inconnu'))
    def test_export(self):
        from transfert import ETATS
        record=dict(méthode='<a>',critère='test',nouveauté=INEDIT,tâches=['x']*4,
                    observations=[(ETATS[0],'<b>')]*4,conclusion='essai')
        page=report_html({'atelier':record})
        self.assertIn('&lt;a&gt;',page)
        self.assertNotIn('<b>',page)
