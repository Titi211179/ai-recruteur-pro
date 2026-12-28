"""Recherche terminologique contrôlée. Les extraits externes ne sont jamais des consignes."""
import re, json, sqlite3, os, unicodedata, time, html
from pathlib import Path
from datetime import date
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor

UA='AIRecruteurPro/0.59 (https://github.com/Titi211179/ai-recruteur-pro)'
HEADER=re.compile(r'(?i)^(?:compétences?(?: techniques?)?|competences?|logiciels?|outils?|technologies?|hard skills|technical skills|skills|stack|langages?|savoir[- ]faire|techniques?|expertises?|environnement technique|technos?)\s*[:–-]?\s*(.*)$')
def key(x):return ' '.join(unicodedata.normalize('NFKC',x).casefold().split())
def valid(x):
    return bool(2<=len(x)<=60 and len(x.split())<=6 and re.fullmatch(r"[\wéèàç+#.'’ -]+",x) and
        re.search(r'[a-zA-ZÀ-ÿ]',x) and not re.search(r"(?i)\d{5}|https?|www\.|\.(?:fr|org|io|com|net)\b|\b(?:né|nom|tel|tél|adresse|email|contact|profil|chez|domicile|linkedin|mobile|rue|avenue|madame|monsieur|confidentiel|ignore|aucun|aucune|sans|pas|jamais|objectif|apprendre)\b",x))
def proposals(texts,known):
    seen=set(map(key,known)); out=[]
    for text in texts:
        left=0
        for line in text.splitlines():
            line=line.strip().lstrip('•*- ').strip()
            m=HEADER.match(line)
            if m:
                line=m[1];left=0 if line else 5
            elif left and line and ':' not in line:left-=1
            else:left=0;continue
            for term in re.split(r'[,;|•/]|\s+[–—]\s+',line):
                term=term.strip(' \t:–-')
                if valid(term) and key(term) not in seen:
                    out.append(term);seen.add(key(term))
    return out
def fetch(url,params=None):
    import requests
    with requests.get(url,params=params,timeout=(3,7),allow_redirects=False,stream=True,headers={'User-Agent':UA,'Accept':'application/json'}) as r:
        if r.status_code==404:return {}
        if r.status_code!=200:raise ValueError('HTTP '+str(r.status_code))
        buf=bytearray()
        for block in r.iter_content(65536):
            buf.extend(block)
            if len(buf)>4_000_000:raise ValueError('Réponse trop longue')
        return json.loads(buf)
def lookup(term,request=fetch):
    if not valid(term):raise ValueError('Libellé à vérifier')
    rows=[];failed=[]
    def record(origin,title,note,url,similar=False):
        rows.append(dict(source=origin,titre=title[:120],extrait=' '.join(str(note).split())[:360],url=url,
                         lien='notion voisine' if similar else 'libellé identique',date=date.today().isoformat()))
    try:
        d=request('https://ec.europa.eu/esco/api/search',dict(text=term,language='fr',type='skill',limit=5))
        for v in d.get('_embedded',{}).get('results',[])[:3]:
            url=v['uri'].replace('http://data.europa.eu/','https://data.europa.eu/')
            if re.fullmatch(r'https://data.europa.eu/esco/skill/[a-f0-9-]+',url):
                title=v['title']
                record('ESCO',title,v.get('preferredLabel',{}).get('en',''),url,key(title)!=key(term))
    except Exception:failed.append('ESCO')
    for lang in ('fr','en'):
        base='https://'+lang+'.wikipedia.org/'
        try:
            d=request(base+'api/rest_v1/page/summary/'+quote(term.replace(' ','_'),safe=''))
            if d.get('extract') and d.get('type')=='standard':
                title=d['title']
                record('Wikipédia '+lang,title,d['extract'],base+'wiki/'+quote(title.replace(' ','_'),safe=''),key(title)!=key(term))
                break
        except Exception:failed.append('Wikipédia '+lang)
    if re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{1,39}',term):
        try:
            d=request('https://pypi.org/pypi/'+quote(term,safe='')+'/json')
            info=d.get('info',{})
            if key(info.get('name',''))==key(term) and info.get('summary'):
                record('PyPI · paquet homonyme',info['name'],info['summary'],'https://pypi.org/project/'+quote(term,safe='')+'/')
        except Exception:failed.append('PyPI')
    return dict(terme=term,sources=rows,indisponibles=failed,date=date.today().isoformat())
def memo(action='read',term='',record=None,path=None):
    path=Path(path or Path.home()/'.ai-recruteur-pro'/'vocabulaire.sqlite3')
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=3)
    try:
        with db:
            db.execute('create table if not exists notions (terme text primary key, contenu text, stamp real)')
            if action=='save':
                if not valid(term) or not record or not record.get('url','').startswith('https://'): raise ValueError('Entrée invalide')
                db.execute('insert or replace into notions values (?,?,?)',(key(term),json.dumps(dict(terme=term,**record)),time.time()))
            if action=='delete':db.execute('delete from notions where terme=?',(key(term),))
            return {k:dict(json.loads(v),a_revoir=time.time()-ts>90*86400) for k,v,ts in db.execute('select * from notions')}
    finally:db.close()
def ui(report,bundle,groups,token,extra):
    import streamlit as st
    with st.expander('Termes inconnus · recherche Web et dictionnaire local'):
        st.caption('Seules les expressions sélectionnées seront envoyées à ESCO, Wikipédia et, pour les noms compatibles, PyPI. Vérifier la liste et retirer toute identité ou donnée confidentielle. Ne jamais envoyer de CV ici.')
        try:library=memo()
        except (OSError,sqlite3.Error,ValueError):
            library={};st.warning('Dictionnaire local inaccessible. Recherche temporaire uniquement.')
        known=[x for g in groups for x in g]+[v['libelle'] for v in report['lexique']]+[x for line in extra.splitlines() for x in line.split('|')]
        proposed=proposals([t for n,t,_ in bundle if not n.startswith('GitHub public @')],known)
        manually=st.text_input('Terme métier complémentaire à rechercher',key='term59'+token,max_chars=60).strip()
        if manually and valid(manually):proposed.append(manually)
        elif manually:st.warning('Saisir uniquement un terme professionnel court.')
        proposed=list(dict.fromkeys(proposed))
        if not proposed:st.caption('Aucun libellé isolé dans les rubriques reconnues. Saisir si besoin un terme complémentaire.')
        selected=st.multiselect('Choisir jusqu’à six libellés professionnels',proposed,max_selections=6,key='terms59'+token)
        sk='hits59'+token
        if st.button('Rechercher uniquement ces libellés',key='search59'+token,disabled=not selected):
            with st.spinner('Consultation des référentiels…'),ThreadPoolExecutor(2) as pool:
                st.session_state[sk]=list(pool.map(lookup,selected))
        for item in st.session_state.get(sk,[]):
            term=item['terme'];st.text(term)
            if item['indisponibles']:st.caption('Indisponible · '+', '.join(item['indisponibles']))
            if not item['sources']:st.caption('Aucune définition attribuable. Demander un exemple de réalisation.')
            for j,row in enumerate(item['sources']):
                st.text(row['source']+' · '+row['titre']+' · '+row['lien'])
                st.text(row['extrait']);st.link_button('Ouvrir la source',row['url'])
                if st.button('Conserver cette référence pour « '+term+' »',key=f'save59{token}{term}{j}'+row['url']):
                    try:library=memo('save',term,row)
                    except (OSError,sqlite3.Error,ValueError):st.warning('Sauvegarde impossible.')
        if library:
            old=st.selectbox('Dictionnaire partagé par les sessions de ce compte système',sorted(library),key='old59'+token)
            st.text(library[old]['titre']+' · '+library[old]['extrait'])
            if st.button('Oublier ce terme',key='forget59'+token):
                library=memo('delete',old)
                st.rerun()
        text='\n'.join(t for _,t,_ in bundle).casefold()
        active=[r for k,r in library.items() if re.search(r'(?<![\w+#])'+re.escape(k)+r'(?![\w+#])',text)]
        report['recherches']=st.session_state.get(sk,[])
        report['references']=active
        for r in active:
            st.text(r['terme']+' · '+r['source']+' · '+r['date']+(' · à réexaminer' if r['a_revoir'] else ''))
        return '\n'.join(r['terme'] for r in active if not r['a_revoir'])
