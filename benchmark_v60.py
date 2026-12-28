"""Comparaison synthétique déterministe. Colonnes : famille, nombre, MAE brute, V59, V60 en heures."""
from modeles import calibrate
from random import Random
from statistics import median,mean
print("Famille N Brut V59 V60")
for name in ['stable','biais','rupture','atypique','bruit']:
    err=[[],[],[]]
    for seed in range(500,600):
        rng=Random(seed)
        obs=[]
        for i in range(25):
            p=rng.choice([5,10,20,40])
            m={'stable':1,'biais':1.5,'rupture':1.5 if i<12 else .8,'atypique':4 if i==10 else 1,'bruit':1}[name]
            a=p*m*(1+rng.uniform(-.35,.35) if name=='bruit' else 1+rng.uniform(-.08,.08))
            if i>=6:
                ratios=[];raw=alt=0
                for x,y in obs:
                    if len(ratios)>=3:raw+=abs(y-x);alt+=abs(y-x*median(ratios))
                    ratios.append(y/x)
                for errors,f in zip(err,[1,median(ratios) if alt<raw else 1,calibrate(obs)['facteur']]):
                    errors.append(abs(a-p*f))
            obs.append((p,a))
    print(name,len(err[0]),*[round(mean(e),3) for e in err])
