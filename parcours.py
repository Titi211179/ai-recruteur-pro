"""Dates abrégées françaises et rapprochements locaux de missions déclarées."""
import re
from collections import defaultdict
from itertools import combinations

MONTHS = ['janv(?:ier)?','f[ée]vr?(?:ier)?','mars','avr(?:il)?','mai','juin',
          'juil(?:let)?','ao[uû]t','sept?(?:embre)?','oct(?:obre)?','nov(?:embre)?','d[ée]c(?:embre)?']
M = r'('+'|'.join(MONTHS)+r')\.?'
DATES = re.compile(r'\b'+M+r'\s*((?:19|20)\d\d)?\s*(?:[-–—]|à|au)\s*'+M+r'\s*((?:19|20)\d\d)\b',re.I)
HEADER = re.compile(r'(?:expériences?(?: professionnelles?)?|parcours(?: professionnel)?|formations?)\s*[|:·–-]?\s*(?:19|20)\d\d\s*[-–—]\s*(?:19|20)\d\d',re.I)

def dates(line):
    def replace(m):
        a,y,b,z=m.groups()
        def number(s):
            return next(i for i,v in enumerate(MONTHS,1) if re.fullmatch(v,s,re.I))
        if not y and number(a)>number(b):
            return m[0]  # changement d'année ambigu
        return f'{number(a):02}/{y or z}–{number(b):02}/{z}'
    return DATES.sub(replace,line)

def bridges(report):
    """Associer seulement les mentions sur les lignes d'une mission délimitée."""
    terms=defaultdict(set)
    for row in report['lexique']:
        if row['statut']=='mention' and row['type'] in ('savoir','terme','ajout'):
            terms[row['ref']].add(row['libelle'])
    groups=defaultdict(list)
    for mission in report.get('missions',[]):
        labels=set().union(*(terms[r] for r in mission['lignes']))
        for label in sorted(labels):
            groups[label].append(mission)
    edges=[]
    for label,items in groups.items():
        seen=set()
        for a,b in combinations(items[:40],2):
            pair=(a['rôle'],b['rôle'])
            if pair[0].casefold()==pair[1].casefold() or pair in seen:continue
            seen.add(pair)
            edges.append(dict(mention=label,mission_A=a['ref']+' · '+pair[0],
                              mission_B=b['ref']+' · '+pair[1],
                              sens="Vérifier le sens métier dans chaque contexte" if label in ("Supervision","Maintenance","Reporting","Incendie","Ingénierie") else "À confirmer",
                              validation='Reproduire une tâche liée à '+label+' dans un troisième contexte et justifier les adaptations.'))
            if len(seen)>=3:break
        if len(edges)>=60:break
    return edges[:60]
