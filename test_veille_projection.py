import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from projection import simulate,inputs,calibrate,report_html
from veille import proposals,valid,lookup,memo
class Veille(unittest.TestCase):
    def test_isolation(self):
        self.assertEqual(proposals(['Jane Doe\nCompétences : SQL, QGIS, john@mail.fr, 0612345678\nOutils : QGIS, Kubernetes\nEntreprise : ABC'],['SQL']),['QGIS','Kubernetes'])
    def test_refus(self):
        for v in ['https://exemple.net','test@example.org','Nom : Jane','0600000000','Rue Test','sans Excel']:
            self.assertFalse(valid(v))
    def test_indisponible(self):
        def down(*args):raise TimeoutError()
        d=lookup('JamaisTrouve',down)
        self.assertFalse(d['sources']);self.assertTrue(d['indisponibles'])
    def test_ambiguite(self):
        def request(url,*a):
            if 'esco/api' in url:return {'_embedded':{'results':[dict(uri='http://data.europa.eu/esco/skill/ab-1',title='soudage industriel')]}}
            if 'pypi.org' in url:return {'info':dict(name='Soudage',summary='homonyme')}
            return {}
        d=lookup('Soudage',request)
        self.assertEqual(d['sources'][0]['lien'],'notion voisine')
        self.assertIn('homonyme',d['sources'][1]['source'])
    def test_memo(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'test.sqlite'
            row=dict(source='ESCO',url='https://data.europa.eu/esco/skill/abcd',titre='exemple')
            memo('save','SIG',row,path)
            self.assertFalse(memo(path=path)['sig']['a_revoir'])
            with patch('veille.time.time',return_value=9e10):
                self.assertTrue(memo(path=path)['sig']['a_revoir'])
            self.assertFalse(memo('delete','SIG',path=path))
class Projection(unittest.TestCase):
    def plan(self,weekly=5,auto=75,wait=0,examples=()):
        return simulate(inputs('Python | 24 | Importer un fichier\nSQL | 18 | Joindre deux tables',{}),weekly,80,1,auto,wait,25,examples)
    def test_scenarios(self):
        p=self.plan()
        self.assertEqual([x['jours'] for x in p['scenarios']],[69,92,115])
        self.assertEqual(p['jalons'][1]['reste_central_h'],.9)
    def test_zero(self):
        p=simulate(inputs('Test | 4 | Démo',{}),0,100,0,50,0,25)
        self.assertIsNone(p['scenarios'][1]['jours'])
    def test_variation(self):
        self.assertLess(self.plan(9)['scenarios'][1]['jours'],self.plan()['scenarios'][1]['jours'])
        self.assertGreater(self.plan(auto=0)['scenarios'][1]['jours'],self.plan()['scenarios'][1]['jours'])
        self.assertEqual(self.plan(wait=5)['scenarios'][1]['jours'],97)
    def test_amelioration(self):
        p=calibrate([(10,15)]*6)
        self.assertEqual(p['facteur'],1.5);self.assertEqual(p['erreur_corrigee_h'],0)
    def test_pas_de_gain(self):
        for pairs in [[(10,15)]*5,[(10,15)]*3+[(10,10)]*3,[]]:
            self.assertEqual(calibrate(pairs)['facteur'],1)
    def test_isolation(self):
        self.assertRaises(ValueError,inputs,'Docker | nan | Test',{})
        self.assertRaises(ValueError,inputs,'Docker | 2 | Test\nDocker | 4 | Test2',{})
        t=simulate(inputs('<script> | 2 | Test',{}),3,90,1,80,0,30)
        self.assertNotIn('<script>',report_html(dict(projection=t)))
if __name__=='__main__':unittest.main()
