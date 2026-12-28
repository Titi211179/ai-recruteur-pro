"""Épreuve locale de transfert. Seules les réponses aux cas sont comparées."""
from random import Random
from secrets import randbits
import html
import re

CONTEXTES = {
    'Production industrielle': ('pièces en attente', 'produites', 'expédiées'),
    'Bibliothèque': ('livres en rayon', 'rendus', 'empruntés'),
    'Support informatique': ('tickets ouverts', 'créés', 'résolus'),
    'Pépinière': ('plants en stock', 'reçus', 'vendus'),
    'Logistique': ('articles en réserve', 'reçus', 'livrés'),
    'Archives': ('dossiers en attente', 'déposés', 'traités'),
}
INEDIT = 'Déclaré inédit'
NOVELTE = ('Inconnu', 'Déjà pratiqué', INEDIT)
AIDE = ('Non renseignée', 'Avec aide', 'Sans aide déclarée')
NOTE = ("Une réponse correcte documente cette tâche. La nouveauté et l’aide sont déclaratives. "
        "Trois exercices ne permettent pas de prédire une réussite professionnelle ni de prouver la cause du résultat.")

def cas(source, cible, graine):
    if source == cible or source not in CONTEXTES or cible not in CONTEXTES:
        raise ValueError('Choisir deux contextes différents.')
    rng = Random(graine)
    out = []
    for i, contexte in enumerate((source, cible, cible)):
        unité, entrée, sortie = CONTEXTES[contexte]
        début = rng.randint(55, 125)
        lots = rng.randint(3, 10)
        taille = rng.randint(2, 6) if i == 2 else 1
        entrées = lots * taille if i == 2 else rng.randint(12, 38)
        sorties = rng.randint(11, 42)
        écart = rng.choice([-7, -4, -2, 0, 2, 4, 7])
        if i and écart==out[-1]['attendu']:
            écart=-écart if écart else 3
        fin = début + entrées - sorties + écart
        reçu = f'{lots} lots de {taille} unités' if i == 2 else str(entrées)
        données = [f'Début de période = {début}', f'Unités {entrée} = {reçu}',
                   f'Unités {sortie} = {sorties}', f'Fin relevée = {fin}']
        if i:
            rng.shuffle(données)
        out.append(dict(contexte=contexte, unité=unité, données=données,
                        calcul=f'{fin} − ({début} + {entrées} − {sorties})', attendu=écart))
    return out

def bilan(exercices, réponses, nouveauté, aide, justification):
    if len(exercices)!=3 or len(réponses)!=3 or nouveauté not in NOVELTE or aide not in AIDE:
        raise ValueError('Protocole incomplet.')
    détail=[]
    for étape, exercice, réponse in zip(('Référence','Transfert','Adaptation'),exercices,réponses):
        valeur=str(réponse).strip().replace('−','-')
        if not re.fullmatch(r'[+-]?[0-9]{1,6}',valeur):
            raise ValueError('Chaque écart doit être un entier signé. Saisir 0 si le relevé est cohérent.')
        détail.append(dict(étape=étape, **exercice, réponse=int(valeur), exact=int(valeur)==exercice['attendu']))
    base, transfert, adaptation = [r['exact'] for r in détail]
    if nouveauté!=INEDIT:
        constat='Nouveauté non établie. Comparaison descriptive uniquement.'
    elif aide!=AIDE[2]:
        constat='Conditions d’aide à documenter. Autonomie non établie.'
    elif not base:
        constat='Référence non résolue. Transfert non interprétable.'
    elif not transfert:
        constat='Résultat non reproduit sur le deuxième cas. Examiner le raisonnement.'
    elif not adaptation:
        constat='Deux premiers écarts exacts. Vérifier la conversion des lots.'
    else:
        constat='Trois écarts exacts. Faire expliquer la méthode et son adaptation avant toute conclusion.'
    return dict(nouveauté=nouveauté, aide=aide, justification=justification.strip() or 'Non fournie',
                constat=constat, cas=détail, limites=NOTE)

def rapport(result):
    if not result:
        return ''
    esc=lambda s:html.escape(str(s),quote=True)
    rows=['<h3>Transfert entre contextes</h3>']
    for k in ('nouveauté','aide','justification','constat','limites'):
        rows.append(f'<p>{k.capitalize()} · {esc(result[k])}</p>')
    for item in result['cas']:
        rows.append('<p>'+esc(' · '.join([item['étape'], item['contexte'], item['unité'],
                    *item['données'], f"Réponse {item['réponse']}", f"{item['calcul']} = {item['attendu']}"]))+'</p>')
    return ''.join(rows)

def ui(report, token):
    import streamlit as st
    key='transfert61'+token
    with st.expander('Tester une méthode dans un domaine inédit'):
        st.caption("Épreuve de bilan de flux. Choisir avec la personne un domaine familier et un contexte cible. "
                   "Vérifier que la tâche est pertinente pour le poste. Le CV ne détermine aucune réponse.")
        if key not in st.session_state:
            source=st.selectbox('Contexte familier',list(CONTEXTES),key=key+'src')
            cible=st.selectbox('Contexte cible',[c for c in CONTEXTES if c!=source],key=key+'dst'+source)
            nouveau=st.radio('Expérience de la tâche dans le contexte cible',NOVELTE,key=key+'nov'+cible)
            if st.button('Préparer les trois cas',key=key+'go'):
                st.session_state[key]=dict(cas=cas(source,cible,randbits(64)),nouveauté=nouveau)
                st.rerun()
            return
        session=st.session_state[key]
        if st.button('Effacer cette épreuve et recommencer',key=key+'reset'):
            del st.session_state[key]
            st.rerun()
        st.text('Contexte cible · '+session['nouveauté'])
        if 'résultat' not in session:
            st.write("Pour chaque période, seuls les mouvements indiqués sont possibles. "
                     "Calculer l’écart en unités entre la fin relevée et la fin attendue. "
                     "Un surplus est positif, un manque négatif. Justifier les écarts et expliquer ce qui change.")
            with st.form(key+'form'):
                réponses=[]
                for i,item in enumerate(session['cas'],1):
                    st.text(f"{i}. {item['contexte']} · {item['unité']}")
                    st.text('  /  '.join(item['données']))
                    réponses.append(st.text_input(f'Écart du cas {i}',key=key+str(i),max_chars=8))
                motif=st.text_area('Méthode, adaptation et contrôle à effectuer',max_chars=1200,key=key+'raison')
                aide=st.radio('Aide pendant les exercices',AIDE,key=key+'aide')
                if st.form_submit_button('Valider les trois réponses'):
                    try:
                        session['résultat']=bilan(session['cas'],réponses,session['nouveauté'],aide,motif)
                    except ValueError as exc:
                        st.warning(str(exc))
                    else:
                        st.rerun()
            return
        result=session['résultat']
        report['transfert']=result
        st.info(result['constat'])
        for item in result['cas']:
            st.text(f"{item['étape']} · {item['contexte']} · réponse {item['réponse']} · correction {item['calcul']} = {item['attendu']}")
        st.text('Explication à relire · '+result['justification'])
        st.caption(NOTE)

ETAPES = ('Situation familière', 'Autre domaine', 'Contrainte modifiée', 'Nouvel essai différé')
ETATS = ('Non observé', 'Critère atteint sans aide déclarée', 'Critère atteint avec aide', 'Critère non atteint')

def synthese(observations, nouveau):
    if len(observations)!=4 or nouveau not in NOVELTE:
        raise ValueError('Protocole incomplet.')
    for état, trace in observations:
        if état not in ETATS or (état!=ETATS[0] and not trace.strip()):
            raise ValueError('Décrire le résultat observable de chaque essai renseigné.')
    états=[row[0] for row in observations]
    if nouveau!=INEDIT:
        return 'Nouveauté non établie. Conserver les observations séparées.'
    for étape,état in zip(ETAPES,états):
        if état!=ETATS[1]:
            return f'{étape} · {état}. Relire les observations avant toute extrapolation.'
    return 'Critère observé sur les quatre tâches selon l’évaluateur. Généralisation à vérifier ailleurs.'

def atelier(report,token):
    import streamlit as st
    key='atelier61'+token
    with st.expander('Construire une épreuve métier sur mesure'):
        st.caption("Choisir une méthode, conserver le même critère et changer le contexte. "
                   "Prévoir une contrainte qui oblige à adapter la méthode. Aucun bonus ou malus dans le Profiler.")
        if key not in st.session_state:
            propositions=['Saisie libre']+list(dict.fromkeys(x['mention'] for x in report.get('passerelles',[])))
            choix=st.selectbox('Point de départ possible dans le CV',propositions,key=key+'cv')
            with st.form(key+'plan'):
                méthode=st.text_input('Méthode à tester',value='' if choix==propositions[0] else choix,
                                      key=key+'m'+choix,max_chars=180)
                critère=st.text_input('Critère observable commun',placeholder='Identifier la cause et écarter une hypothèse concurrente',max_chars=300)
                tâches=[st.text_input(label,max_chars=300,key=key+'t'+str(i)) for i,label in enumerate(ETAPES)]
                nouveau=st.radio('Expérience déclarée de la tâche cible',NOVELTE,key=key+'n')
                if st.form_submit_button('Fixer les critères avant les essais'):
                    if not all(s.strip() for s in [méthode,critère,*tâches]) or len({s.strip().casefold() for s in tâches})<4:
                        st.warning('Préciser la méthode, le critère commun et quatre tâches distinctes.')
                    else:
                        st.session_state[key]=dict(méthode=méthode,critère=critère,tâches=tâches,nouveauté=nouveau)
                        st.rerun()
            return
        plan=st.session_state[key]
        if st.button('Réinitialiser le protocole métier',key=key+'reset'):
            del st.session_state[key]
            st.rerun()
        st.text(plan['méthode']+' · '+plan['critère']+' · '+plan['nouveauté'])
        observations=[]
        for i,(étape,tâche) in enumerate(zip(ETAPES,plan['tâches'])):
            st.text(étape+' · '+tâche)
            état=st.selectbox('Observation '+str(i+1),ETATS,key=key+'e'+str(i))
            trace=st.text_input('Date, résultat et aide éventuelle '+str(i+1),max_chars=400,key=key+'r'+str(i))
            observations.append((état,trace))
        try:
            conclusion=synthese(observations,plan['nouveauté'])
        except ValueError as exc:
            st.warning(str(exc))
            return
        st.info(conclusion)
        report['atelier']=dict(**plan,observations=observations,conclusion=conclusion)

def rapport_atelier(result):
    if not result:
        return ''
    lignes=[result['méthode'],result['critère'],result['nouveauté']]
    for étape,tâche,(état,trace) in zip(ETAPES,result['tâches'],result['observations']):
        lignes.append(' · '.join([étape,tâche,état,trace]))
    lignes.extend([result['conclusion'],NOTE.split('. ')[0]+'. Évaluation humaine, contexte déclaré.'])
    return '<h3>Épreuve métier sur mesure</h3>'+''.join('<p>'+html.escape(s)+'</p>' for s in lignes)
