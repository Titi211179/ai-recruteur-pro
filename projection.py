"""Plan de pratique prospectif, pas de probabilité de réussite individuelle."""
import math, datetime, re, html
import transfert
from modeles import calibrate, stress, exercises

def simulate(tasks,weekly,availability,coaching,autonomy,delay,uncertainty,observations=(),variation=0):
    if not tasks or len(tasks)>40:raise ValueError('Prévoir de 1 à 40 objectifs.')
    if not (0<=weekly<=60 and 0<=availability<=100 and 0<=coaching<=weekly and 0<=autonomy<=100 and 0<=delay<=365 and 0<=uncertainty<=90):
        raise ValueError('Vérifier les hypothèses, notamment les heures accompagnées incluses dans le total.')
    calibration=calibrate(observations)
    factor=calibration['facteur']
    if not all(t['heures']>=0 and math.isfinite(t['heures']) for t in tasks):raise ValueError('Charges invalides.')
    load=sum(t['heures'] for t in tasks)*factor
    effective=(coaching+(weekly-coaching)*autonomy/100)*availability/100
    sensitivity,draws=stress(load,weekly,availability,coaching,autonomy,delay,uncertainty,variation)
    now=datetime.date.today()
    scenarios=[]
    for name,mult in [('Charge basse',1-uncertainty/100),('Centrale',1),('Charge haute',1+uncertainty/100)]:
        required=load*mult
        duration=(delay+math.ceil(7*required/effective)) if effective and required else (0 if not required else None)
        scenarios.append(dict(scenario=name,charge_h=round(required,2),jours=duration,
            echeance=str(now+datetime.timedelta(days=duration)) if duration is not None and duration<3653 else ('au-delà de 10 ans' if duration else 'indéterminée')))
    checkpoints=[]
    for d in (30,90,180,365):
        budget=effective*max(0,d-delay)/7
        checkpoints.append(dict(jalon='J+'+str(d),capacite_h=round(budget,1),reste_central_h=round(max(0,load-budget),1),
            objectifs_couverts=' · '.join(t['objectif'] for n,t in enumerate(tasks) if t['heures']==0 or sum(i['heures'] for i in tasks[:n+1])*factor<=budget) or 'aucun à ce stade'))
    return dict(date=str(now),sensibilité=sensitivity,simulations=draws,objectifs=tasks,hypotheses=dict(heures_par_semaine=weekly,disponibilite_pct=availability,
        heures_accompagnees=coaching,rendement_autonome_pct=autonomy,delai_j=delay,variation_charge_pct=uncertainty,
        exemples_comparables=calibration['exemples'],ratio_median_applique=round(factor,4),capacite_hebdomadaire_h=round(effective,3)),
        scenarios=scenarios,jalons=checkpoints,calibration=calibration)
def inputs(lines,report):
    tasks=[];seen=set()
    for line in lines.splitlines():
        if not line.strip():continue
        fields=line.split('|')
        if len(fields)!=3:raise ValueError('Format attendu : objectif | heures restantes | test de validation.')
        name,h,test=map(str.strip,fields)
        if not name or not test or name.casefold() in seen:raise ValueError('Chaque objectif doit être unique, avec un test concret.')
        try:hours=float(h.replace(',','.'))
        except ValueError:raise ValueError('Les heures sont à estimer explicitement.')
        if not 0<=hours<=10000:raise ValueError('Charge hors limites.')
        seen.add(name.casefold())
        refs=[v['ref']+' · '+v['statut'] for v in report.get('lexique',[]) if name.casefold()==v['libelle'].casefold()]
        tasks.append(dict(objectif=name,heures=hours,validation=test,mentions=' / '.join(refs[:8]) or 'à documenter'))
    return tasks
NOTE="La correction doit améliorer la majorité des écarts et rester utile sans son meilleur cas. Les quantiles simulent des variations triangulaires indépendantes de charge et de disponibilité autour des hypothèses saisies. Ce ne sont pas des délais garantis."
NOTE_TEST="Intervalle bayésien central à 90 % sur le taux de réussite du seul exercice, sous hypothèse de stabilité et a priori uniforme. Aucun score de recrutement."
def ui(report,token):
    import streamlit as st
    if report.get('passerelles'):
        with st.expander('Transferts à tester entre missions'):
            st.caption('Mentions communes sur le CV. Vérifier la délimitation des missions et le transfert par un exercice inédit.')
            st.dataframe(report['passerelles'],hide_index=True,width='stretch')
    transfert.ui(report,token)
    transfert.atelier(report,token)
    with st.expander('Suivi de mises en situation'):
        st.caption('Exercices comparables et indépendants, ordre chronologique. 1 = critère atteint, 0 = non atteint. Séparer les essais différés et les contextes différents.')
        trials=st.text_area('Nom du test | résultats',placeholder='Diagnostic | 0 1 0 1 1 0',key='trials60'+token,max_chars=3000)
        try:
            report['essais']=exercises(trials)
            if report['essais']:
                st.dataframe(report['essais'],hide_index=True,width='stretch')
                st.caption(NOTE_TEST)
        except ValueError as exc:st.warning(str(exc))
    with st.expander('Projection en poste · scénarios de pratique à 30, 90, 180 et 365 jours'):
        st.caption('Estimer la charge restante à partir d’une mise en situation. Les heures et le rendement sont des hypothèses modifiables. Les mentions du CV ne donnent aucun bonus.')
        lines=st.text_area('Un objectif par ligne, dans l’ordre de priorité',placeholder='Python | 24 | Automatiser un import avec gestion des erreurs\nSQL | 18 | Réussir trois jointures sur données inédites',key='plan59'+token,max_chars=4500)
        if not lines.strip():return
        a,b=st.columns(2)
        weekly=a.number_input('Heures de pratique prévues par semaine',0.,60.,5.,key='h59'+token)
        coach=b.number_input('Dont heures accompagnées',0.,60.,1.,key='c59'+token)
        avail=a.slider('Temps effectivement disponible (%)',0,100,80,key='a59'+token)
        auto=b.slider('Rendement supposé en autonomie (%)',0,100,75,key='s59'+token)
        delay=a.number_input('Jours avant le démarrage',0,365,0,key='d59'+token)
        spread=b.slider('Variation de charge à tester (± %)',0,90,25,key='v59'+token)
        variation=st.slider('Variation de disponibilité (± points)',0,90,0,key='var60'+token)
        data=st.text_area('Historique facultatif du plus ancien au plus récent · heures prévues | heures réelles, un exercice comparable par ligne',key='obs59'+token,max_chars=2500)
        try:
            obs=[]
            for row in data.splitlines():
                if row.strip():
                    plan,actual=map(float,row.replace(',','.').split('|'))
                    if not (0<plan<=10000 and 0<actual<=10000):raise ValueError()
                    obs.append((plan,actual))
        except ValueError:st.warning('Saisir deux durées positives par ligne, sans identité.');return
        try:
            p=simulate(inputs(lines,report),weekly,avail,coach,auto,delay,spread,obs,variation)
        except ValueError as e:st.warning(str(e));return
        report['projection']=p
        st.caption(NOTE)
        st.json(p['hypotheses'],expanded=False)
        if obs:st.json(p['calibration'])
        for k in ('objectifs','scenarios','jalons','sensibilité','simulations'):st.dataframe(p[k],hide_index=True,width='stretch')
        st.info('Couverture en heures uniquement. Vérifier chaque acquis avec le test indiqué et réviser la charge restante.')
def report_html(report):
    e=lambda v:html.escape(str(v),quote=True)
    s=''
    for term in report.get('recherches',[]):
        s+='<h3>Recherche · '+e(term['terme'])+'</h3>'
        if not term['sources']:s+='<p>Aucune référence attribuable.</p>'
        if term['indisponibles']:s+='<p>Indisponible · '+e(', '.join(term['indisponibles']))+'</p>'
        for r in term['sources']:s+='<p>'+e(' · '.join([r['source'],r['titre'],r['lien'],r['date'],r['url']]))+'</p>'
    for r in report.get('references',[]):
        s+='<p>Référence retenue · '+e(' · '.join([r['terme'],r['titre'],r['source'],r['url'],r['date']]))+(' · à réexaminer' if r['a_revoir'] else '')+'</p>'
    if s:s+='<p>Ces références renseignent le vocabulaire. Elles ne démontrent ni maîtrise ni expérience.</p>'
    for key,note in [('passerelles','Mentions communes à vérifier en situation.'),('essais',NOTE_TEST)]:
        if report.get(key):
            s+='<h3>'+key.capitalize()+'</h3><p>'+note+'</p>'
            for row in report[key]:
                s+='<p>'+e(' · '.join(f'{k} = {v}' for k,v in row.items()))+'</p>'
    s+=transfert.rapport(report.get('transfert'))
    s+=transfert.rapport_atelier(report.get('atelier'))
    p=report.get('projection')
    if not p:return s
    s+='<h2>Projection de pratique au '+e(p['date'])+'</h2><p>Scénarios conditionnels en heures. Vérifier les acquis par les tests indiqués. Aucune probabilité individuelle.</p>'
    s+='<p>'+e(' · '.join(k+' = '+str(v) for k,v in p['hypotheses'].items()))+'</p>'
    s+='<p>Évaluation chronologique · '+e(' · '.join(k+' = '+str(v) for k,v in p['calibration'].items()))+'</p>'
    s+='<p>'+NOTE+'</p>'
    for key in ('objectifs','scenarios','jalons','sensibilité','simulations'):
        if not p.get(key):continue
        rows=p[key];s+='<h3>'+key.capitalize()+'</h3><table style="width:100%;text-align:left;color:#162d40"><tr>'+''.join('<th>'+e(k)+'</th>' for k in rows[0])+'</tr>'
        for row in rows:s+='<tr>'+''.join('<td>'+e(v if v is not None else 'indéterminé')+'</td>' for v in row.values())+'</tr>'
        s+='</table>'
    return s
