"""Contrôles locaux sans clé ni envoi de CV. Python 3.11+."""
from pathlib import Path
import ast, re, csv
from datetime import datetime
root=Path(__file__).parent
src=(root/'AI-Recruteur-Pro-v80-full_V59.py').read_text(encoding='utf8')
tree=ast.parse(src)
names={'CVSkillEvidence','V80PostProcessor','calculate_job_match_score','calculate_matching_percentages','v80_apply_patches'}
nodes=[n for n in tree.body if getattr(n,'name',None) in names]
# Sortie neuro indépendante, sans poids dans le calcul descriptif.
class NeuroProfilerAlgorithm:
    def __init__(self,cv): pass
    def analyze(self): return {}
exec(compile(ast.Module(body=nodes,type_ignores=[]),'V59','exec'))
S='section_4_competences'
def check(cv,req):
    obj=V80PostProcessor(cv,{'metrics':{'technologies':[req]},'readiness':{'hard_skills':{'matched':[req]}}})
    return obj.process({S:{'hard_skills':[req]}})[S]
rows=list(csv.reader((root/'competences.csv').read_text(encoding='utf-8-sig').splitlines(),delimiter=';'))[1:]
assert len(rows)==48
for _,cv,req,want,*_ in rows:
    d=check(cv,req)
    assert bool(d['hard_skills'])==bool(int(want)),(cv,req,d)
    assert bool(calculate_job_match_score({S:{'hard_skills':[cv]}},{'competences':[{'libelle':req}]})['matches'])==bool(int(want))
print('48/48 paires de référence, filtre et offres structurées')
cases=[
('Aucune expérience en Python','Python',0),('Je ne maîtrise pas Java','Java',0),
('Sans expérience en PHP ni SQL','SQL',0),('Je souhaite apprendre Rust','Rust',0),
('Python non maîtrisé','Python',0),('No experience with React','React',0),
('Docker: not used','Docker',0),('Pas de Java mais Python','Python',1),
('Python, pas de Java','Python',1),('Développement C++','C',0),('C#','C',0),
('Python et C++','C++',1),('R&D, C#','C#',1),('C++, C# et .NET','.NET',1),
('Node.js','JavaScript',0),('JavaScript','Java',0),('PostgreSQL','SQL',0),
('Python. Jamais utilisé Python','Python',0),('Bureau CAO','Conception assistée par ordinateur',1),
('J’utilise POWER BI','PowerBI',1),('MS Excel','Excel',1),('GitHub','Git',0),
('Sans SCADA ni PLC','PLC',0),('Élagage et taille','Élagage',1),
('Développement logiciel','Développement logiciel embarqué',0),
('Maîtrise du langage R','R',1),('Pas de formation en Java. Python confirmé','Python',1),
('Expérience en JS','JavaScript',1),('','Python',0),('Compétences requises : SAP','SAP',0)]
for cv,req,want in cases:
    d=check(cv,req)
    assert bool(d['hard_skills'])==bool(want),(cv,req,d)
    for it in d['_v80_skills_validation']['evidence']:
        assert it['quote'] in cv
print(len(cases),'contrôles de contexte et extraits OK')
for cv in ('Sans SCADA ni PLC','JavaScript'):
    data={S:{'hard_skills':[]}}
    v80_apply_patches(data,{'executed':True,'patches':{'hard_skills_manquantes':['Java','PLC'],'hard_skills_manquants':['Java','PLC'],'patches':[{'target':S+'.hard_skills','action':'APPEND','value':'Java'}]}},cv)
    assert not data[S]['hard_skills']
assert not check('Sans SCADA ni PLC','Java')[ 'hard_skills']
assert set(check('SCADA et PLC','Java')['hard_skills'])=={'scada','plc'}
def score(cv,req=None):return calculate_matching_percentages(cv,req)
for cv,years in [('2010 - 2012 puis 2022 - 2024',4),('2010 - 2015 et 2012 - 2016',6),('2010 - 2012 et 2010 - 2012',2),("5 ans d'expérience",5)]:
    assert score(cv)['experience']['years']==years
assert len({score(f'Alex Martin | {age} ans\nPython, SQL')['global'] for age in (25,45,55)})==1
assert not score('Aucune expérience en Python')['hard_skills']['matched']
jobs=['Python, Java, SQL','AutoCAD, SolidWorks, CATIA','Élagage, Tonte, Arrosage','Paie, Recrutement, Formation','Cuisson, Pâtisserie, HACCP','Maçonnerie, Coffrage, Ferraillage']
for cv in jobs:
    for job in jobs:
        assert score(cv,job.split(', '))['global']==(100 if job==cv else 0)
print('Contrôles des corrections IA, des périodes, de l’âge et 36 couples CV/poste OK')
