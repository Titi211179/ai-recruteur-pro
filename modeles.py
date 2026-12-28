"""Modèles de charge et de suivi d'exercices, locaux, sans attribut personnel."""
from statistics import median, mean
from math import ceil, isfinite
from random import Random

def factors(ratios):
    return {'brut':1.,'médiane':median(ratios),'récent':median(ratios[-5:])}

def select(history):
    """Le dernier gain doit résister à la suppression du meilleur résultat."""
    if len(history)<3:
        return 'brut'
    valid=[]
    for name in ('médiane','récent'):
        gains=[row['brut']-row[name] for row in history]
        if median(gains)>0 and sum(gains)-max(gains)>0 and sum(gains[-3:])>0:
            valid.append(name)
    return min(valid,key=lambda name:sum(row[name] for row in history),default='brut')

def choose(history,ratios,blind):
    name=select(history)
    if name=='brut':
        return name,1.,'Moins de six exercices.' if len(history)<3 else 'Gain insuffisant ou instable.'
    factor=factors(ratios)[name]
    sample=ratios if name=='médiane' else ratios[-5:]
    dispersion=median(abs(r-factor) for r in sample)
    if abs(factor-1)<=max(.05,dispersion):
        return 'brut',1.,'Écart faible ou dominé par la dispersion.'
    if not .25<=factor<=4 or (len(blind)>=3 and sum(b-a for a,b in blind[-5:])>0):
        return 'brut',1.,'Facteur extrême ou sélection récemment défavorable.'
    return name,factor,'Gain majoritaire résistant au retrait du meilleur écart.'


def calibrate(obs):
    ratios,history,blind=[],[],[]
    for planned,actual in obs:
        if not (0.001<=planned<=10000 and 0.001<=actual<=10000 and isfinite(actual/planned)):
            raise ValueError('Durées historiques invalides.')
        if len(ratios)>=3:
            models=factors(ratios)
            errors={k:abs(actual-planned*v) for k,v in models.items()}
            if len(history)>=3:
                prior=choose(history,ratios,blind)[0]
                blind.append((errors['brut'],errors[prior]))
            history.append(errors)
        ratios.append(actual/planned)
    name,factor,reason=choose(history,ratios,blind)
    def mae(key):
        return round(mean(r[key] for r in history),3) if history else None
    return dict(exemples=len(ratios),comparaisons=len(history),modèle=name,motif=reason,
                erreur_brute_h=mae('brut'),erreur_corrigee_h=mae(name),
                médiane_h=mae('médiane'),récent_h=mae('récent'),
                essais_sélection=len(blind),
                erreur_sélection_h=round(mean(b for a,b in blind),3) if blind else None,
                témoin_sélection_h=round(mean(a for a,b in blind),3) if blind else None,
                facteur=factor,correction_active=name!='brut')

def stress(load,weekly,availability,coaching,autonomy,delay,uncertainty,variation):
    if not 0<=variation<=90:
        raise ValueError('Variation de disponibilité hors limites.')
    def days(work=load,avail=availability,coach=coaching,eff=autonomy):
        capacity=(coach+(weekly-coach)*eff/100)*avail/100
        return 0 if work==0 else delay+ceil(7*work/capacity) if capacity else None
    low=max(0,availability-variation)
    high=min(100,availability+variation)
    limits=(load*(1-uncertainty/100),load*(1+uncertainty/100))
    changes={'Charge basse':days(limits[0]),'Charge haute':days(limits[1]),
             'Disponibilité basse':days(avail=low),'Disponibilité haute':days(avail=high),
             'Sans accompagnement':days(coach=0),
             'Une heure autonome remplacée par une heure accompagnée':days(coach=min(weekly,coaching+1)),
             'Rendement autonome réduit de 10 points':days(eff=max(0,autonomy-10))}
    result=[dict(hypothèse=k,jours=v,écart_j=v-days() if v is not None and days() is not None else None)
            for k,v in changes.items()]
    if days() is None or low==0 and load>0:
        return result,[{'état':'Pas de quantiles · capacité potentiellement nulle.'}]
    rng=Random(60)
    values=sorted(days(rng.triangular(*limits,load),rng.triangular(low,high,availability)) for _ in range(5000))
    return result,[dict(tirages=5000,variation_disponibilité_points=variation,
                        p10_j=values[499],p50_j=values[2499],p90_j=values[4499])]

def exercises(text):
    """Une ligne par série comparable. Aucun mélange entre exercices."""
    result=[]
    for line in text.splitlines():
        if not line.strip():continue
        try:
            label,values=line.split('|')
            attempts=[int(s) for s in values.split()]
            if not label.strip() or not attempts or not set(attempts)<={0,1}:raise ValueError()
        except ValueError:
            raise ValueError('Série attendue · nom du test | 0 1 1 …') from None
        n=len(attempts)
        hits=sum(attempts)
        row=dict(test=label.strip(),essais=n,réussites=hits,
                 évolution='Trop peu de mesures',intervalle_modèle='Non calculé')
        if n>=6:
            # Beta(1,1), épreuves binaires échangeables. Pas de prédiction d'embauche.
            delta=sum(attempts[-3:])-sum(attempts[:3])
            row['évolution']=f'{delta:+d} réussite(s) sur 3, fin moins début'
            if abs(delta)>=2:
                row['intervalle_modèle']='Changement possible · refaire une série stable'
            else:
                rng=Random(60)
                draws=sorted(rng.betavariate(1+hits,1+n-hits) for _ in range(4000))
                row['intervalle_modèle']=f'{draws[199]:.0%} à {draws[3799]:.0%} sur cet exercice'
        result.append(row)
    return result
