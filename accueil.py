"""Entrée autonome pour le contrôle documentaire local."""
from pathlib import Path
import sys
import streamlit as st

# Le lancement par un autre répertoire ou un raccourci doit rester possible.
_APP_DIR = Path(__file__).resolve().parent
_REQUIRED = ("controle.py", "veille.py", "projection.py", "parcours.py",
             "modeles.py", "transfert.py", "vocabulaire.py", "rome.csv")
_MISSING = [name for name in _REQUIRED if not (_APP_DIR / name).is_file()]
if _MISSING:
    st.error("Installation V61 incomplète. Fichiers manquants : " + ", ".join(_MISSING))
    st.text("Dossier examiné : " + str(_APP_DIR))
    st.write("Téléchargez et extrayez le ZIP complet dans un nouveau dossier. "
             "Gardez tous les fichiers ensemble et lancez lancer_controle.bat sous Windows ou sh lancer_controle.sh sous macOS/Linux.")
    st.link_button("Télécharger le ZIP complet", "https://github.com/Titi211179/ai-recruteur-pro/archive/refs/heads/main.zip")
    st.stop()
if not sys.path or sys.path[0] != str(_APP_DIR):
    sys.path.insert(0, str(_APP_DIR))

import controle
from vocabulaire import GROUPS
import hashlib
st.set_page_config(page_title='AI Recruteur Pro · Vérification',layout='wide')
st.caption('AI RECRUTEUR PRO   /   V80 · V61')
st.title('Contrôler un parcours professionnel')
# Les premières installations V61 ne fournissent pas ce bouton facultatif.
_exemple_public = getattr(controle, "exemple_profiler_public", None)
if callable(_exemple_public):
    _exemple_public()
else:
    st.link_button("Consulter le rapport public de Thierry Djebouri (PDF)",
                   "https://titi211179.github.io/ai-recruteur-pro/Profiler_Thierry_Djebouri_V61.pdf")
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
