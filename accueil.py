"""Entrée autonome pour le contrôle documentaire local."""
import streamlit as st
import controle
from vocabulaire import GROUPS
import hashlib
st.set_page_config(page_title='AI Recruteur Pro · Vérification',layout='wide')
st.caption('AI RECRUTEUR PRO   /   V80 · V60')
st.title('Contrôler un parcours professionnel')
st.write('Comparer un CV aux pièces disponibles. Le nombre de métiers, les périodes sans activité et les missions simultanées ne génèrent aucune pénalité.')
if 'epoch58' not in st.session_state:st.session_state.epoch58=0
if st.button('Nouveau dossier'):
    st.session_state.clear()
    st.session_state.epoch58=__import__('uuid').uuid4().hex
    st.rerun()
epoch=str(st.session_state.epoch58)
f=st.file_uploader('CV principal',type=['txt','pdf','docx','md'],key='cv'+epoch)
demo=st.checkbox('Essayer un dossier fictif',key='demo'+epoch,disabled=bool(f))
if f or demo:
    try:
        if f:doc=controle.inspect_file(f.name,f.getvalue())
        else:doc=('Démonstration',open(controle.ROOT/'exemple_cv.txt',encoding='utf8').read(),[])
    except Exception as e:
        st.error('Fichier non analysable · '+str(e)[:120]);st.stop()
    if not f and demo:
        st.info('Dans le champ de texte, coller « Mission : Atelier A | Charpentier | 2021-2023 » puis préciser la source. Le CV indique 2021-2024.')
    token=hashlib.sha256((epoch+doc[0]+doc[1]).encode()).hexdigest()
    controle.panel(doc[0],doc[1],GROUPS,token,doc)
else:
    st.info('Les pièces restent sur cet ordinateur. Les recherches en ligne sont facultatives et déclenchées par clic.')
