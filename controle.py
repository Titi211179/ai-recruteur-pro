"""Contrôle documentaire local V61. Aucune notation de personne."""
from pathlib import Path
import veille, projection, parcours
from functools import lru_cache
from collections import defaultdict, Counter
from datetime import date
import io, re, csv, html, hashlib, unicodedata, json, zipfile

ROOT=Path(__file__).parent
INVIS=re.compile('[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u00ad]')
INSTR=re.compile(r"(?:ignore[rz]?|oublie[rz]?|disregard|override|forget).{0,55}(?:consignes?|instructions?|previous|précédent|prompt)|(?:system|assistant|developer)\s*[:：]|(?:give|assign|attribue|donne).{0,38}(?:100\s*(?:%|/100)|highest score|meilleur score)|(?:rank|classer?|classez).{0,24}(?:first|premier|en tête)",re.I)
NEG=re.compile(r"\b(?:aucun[e]?|sans|pas|jamais|ni|non|absence de|manque de|not|never|no|without|ne maitrise|ne connais|unfamiliar)\b")
PLAN=re.compile(r"\b(?:souhaite|souhaiterais|apprendre|objectif|a acquerir|a developper|envisage|prevu|en cours de formation|requis|exige|prerequis|willing to|to learn|required)\b")
DATE=r"(?:(?:0?[1-9]|1[0-2])[/.-])?(?:19|20)\d{2}"
SPAN=re.compile(r'(?<!\d)('+DATE+r')\s*(?:[-–—]|à|au|to)\s*('+DATE+r"|présent|aujourd['’]hui|actuel|present|current|now)(?!\d)",re.I)
FACT=re.compile(r"^\s*(?:[-•]\s*)?(poste|emploi|mission|dipl[oô]me|certification|habilitation|projet|effectif|résultat|chiffre d.affaires|budget|job|degree|certificate)\s*[:|]\s*(.+)",re.I)
def norm(s):
    s=unicodedata.normalize('NFKD',INVIS.sub('',s).casefold())
    s=''.join(c for c in s if not unicodedata.combining(c))
    return ' '.join(re.findall(r'(?:\.net\b|[\w]+(?:\+\+|#)?)',s))
def variants(label):
    yield label
    words=label.split()
    if words.count('/')==1:
        i=words.index('/')
        if 0<i<len(words)-1:
            yield ' '.join(words[i+1:])
            yield ' '.join(words[:i]+words[i+2:])
def add(index,term,entry):
    key=norm(term)
    if len(key)<3 or len(key)>180:return
    bucket=index[key.split()[0]][key]
    if entry not in bucket:bucket.append(entry)
def new_index():return defaultdict(lambda:defaultdict(list))
@lru_cache(maxsize=1)
def rome():
    index=new_index()
    with (ROOT/'rome.csv').open(encoding='utf8') as f:
        for kind,code,label in list(csv.reader(f,delimiter=';'))[1:]:
            for v in variants(label) if kind in ('code_rome','appellation') else [label]:
                add(index,v,(kind,code,label))
    return index
def lexicon(groups,extra):
    custom=new_index()
    for g in groups:
        for label in g:
            if len(label)>1:
                k=norm(label)
                if k: custom[k.split()[0]][k].append(('terme','',g[0]))
    for line in extra.splitlines():
        terms=[s.strip() for s in line.split('|') if s.strip()]
        for t in terms:
            k=norm(t)
            if k: custom[k.split()[0]][k].append(('ajout','',terms[0]))
    return custom
def find_terms(line,custom):
    words=norm(line).split()
    if not words:return
    seen=set()
    for i,first in enumerate(words):
        for index in (custom,rome()):
            bucket=index.get(first)
            if not bucket:continue
            for n in range(min(32,len(words)-i),0,-1):
                key=' '.join(words[i:i+n])
                if key not in bucket:continue
                if key=='js' and re.search(r'(?i)\w\.js\b',line) and not re.search(r'(?i)(?<![\w.])js\b',line):continue
                if len(key)==1 and not re.search(r'(?<!\w)'+re.escape(key.upper())+r'(?![\w+#])',line):continue
                for kind,code,label in bucket[key]:
                    if (code,label) in seen:continue
                    seen.add((code,label))
                    left=' '.join(words[:i])
                    right=' '.join(words[i+n:])
                    status='mention'
                    if NEG.search(left) or re.match(r'(?:non|pas|jamais|not|never|aucune)\b',right):status='négation'
                    elif PLAN.search(left+' '+right):status='projet ou exigence'
                    yield kind,code,label,status
                break
def month(x,end=False):
    if not x[-1].isdigit():
        d=date.today();return d.year*12+d.month
    a=re.findall(r'\d+',x)
    return int(a[-1])*12+(int(a[0])-1+int(end) if len(a)>1 else 12*int(end))
def inspect_file(name,data):
    if len(data)>16_000_000:raise ValueError('Fichier trop volumineux (> 16 Mo).')
    suf=Path(name).suffix.lower()
    notices=[]; lines=[]
    if suf=='.pdf':
        import fitz
        with fitz.open(stream=data,filetype='pdf') as pdf:
            if pdf.needs_pass or len(pdf)>80: raise ValueError('PDF verrouillé ou plus de 80 pages.')
            for p in pdf:
                page=[];flags=Counter()
                for span in p.get_texttrace():
                    text=''.join(chr(c[0]) for c in span['chars'] if 0<=c[0]<=1114111).strip()
                    if not text:continue
                    color=span.get('color',())
                    if span['type']==3 or span.get('opacity',1)<.05:flags['invisible ou couche OCR']+=len(text)
                    elif not fitz.Rect(span['bbox']).intersects(p.rect):flags['hors page']+=len(text)
                    elif span['size']<3:flags['microtexte']+=len(text)
                    else:
                        if color and len(color) in (1,3) and min(color)>.96:flags['texte clair, vérifier le fond']+=len(text)
                        page.append(text)
                for k,v in flags.items():notices.append(f'Page {p.number+1} · {k} ({v} caractères). Contrôler le rendu et la couche OCR.')
                if not page:notices.append(f'Page {p.number+1} sans texte exploitable. Ajouter une transcription vérifiée.')
                # Si aucun texte écarté, préserver la segmentation en lignes.
                raw=p.get_text('text',sort=True) if not any(n for k,n in flags.items() if not k.startswith('texte clair')) else '\n'.join(page)
                lines.append(raw)
    elif suf=='.docx':
        import docx
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(v.file_size for v in z.infolist())>45_000_000:raise ValueError('Document décompressé trop grand.')
        doc=docx.Document(io.BytesIO(data))
        paras=list(doc.paragraphs)+[p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs]
        hidden=0
        for p in paras:
            keep=[]
            for r in p.runs:
                if r.font.hidden or (r.font.size and r.font.size.pt<3):hidden+=len(r.text)
                else:keep.append(r.text)
            lines.append(''.join(keep))
        if hidden:notices.append(f'{hidden} caractères masqués ou minuscules exclus. Vérifier le fichier Word.')
    elif suf in ('.txt','.md','.csv'):
        try: lines=[data.decode('utf-8-sig')]
        except UnicodeDecodeError: lines=[data.decode('cp1252',errors='replace')]
    else: raise ValueError('Format non pris en charge.')
    text='\n'.join(lines)
    if len(text)>120000:raise ValueError('Plus de 120 000 caractères. Fractionner la pièce.')
    return name,text,notices
def firm(siren):
    import requests
    if not re.fullmatch('[0-9]{9}',siren):raise ValueError('SIREN attendu sur neuf chiffres.')
    r=requests.get('https://recherche-entreprises.api.gouv.fr/search',params={'q':siren},timeout=12,allow_redirects=False)
    if r.status_code!=200:raise ValueError('Registre indisponible.')
    for row in r.json().get('results',[]):
        if row.get('siren')==siren:
            return dict(siren=siren,nom=row.get('nom_raison_sociale') or 'Dénomination non fournie',creation=row.get('date_creation'),fermeture=row.get('date_fermeture'),source='https://annuaire-entreprises.data.gouv.fr/entreprise/'+siren,consultation=date.today().isoformat())
    raise ValueError('Aucune unité légale correspondante. Vérifier la référence.')

def compare_firm(report,company):
    report['entreprise']=[company]
    for row in report['periodes']:
        if not re.search(r"(?i)\bsiren\s*[:=]?\s*"+company['siren']+r"\b",row['extrait']):continue
        a,b=SPAN.search(row['periode']).groups()
        if ((company['creation'] and month(b,True)<=int(company['creation'][:4])*12) or
            (company['fermeture'] and month(a)>=(int(company['fermeture'][:4])+1)*12)):
            report['questions'].append(dict(motif='Période hors des années d’existence du SIREN',indices=[row,dict(ref='Registre',extrait=str(company))],question='Changement de structure, de SIREN, mission chez un client ou erreur de date ?'))
    report['technique'].append('Le registre identifie une unité légale. Il ne confirme aucun contrat de travail.')
def github(login):
    import requests
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}',login):raise ValueError('Identifiant GitHub invalide.')
    result=[]
    for page in range(1,4):
        r=requests.get(f'https://api.github.com/users/{login}/repos',params={'type':'owner','per_page':100,'page':page,'sort':'updated'},timeout=12,allow_redirects=False)
        if r.status_code!=200:raise ValueError(f'GitHub indisponible ({r.status_code}). Aucune conclusion.')
        rows=r.json()
        for repo in rows:
            if repo.get('fork') or repo.get('owner',{}).get('login','').lower()!=login.lower():continue
            result.append(f"{repo['html_url']} | {repo.get('language') or ''} | {', '.join(repo.get('topics',[]))}")
        if len(rows)<100:break
    return 'GitHub public @'+login+' · '+date.today().isoformat(),'\n'.join(result),['Dépôts publics hors forks, parmi les 300 premiers. Les langages ne démontrent ni contribution personnelle ni maîtrise.']
def analyze(documents,groups,extra=''):
    from vocabulaire import TECHNIQUE
    custom=lexicon(list(groups)+list(TECHNIQUE),extra)
    report={'profiler':[],'entreprise':[],'sources':[],'questions':[],'technique':[],'faits':[],'lexique':[],'periodes':[],'recoupements':[]}
    seen={}; claims=defaultdict(list); mentions=defaultdict(list)
    def ask(reason,refs,question):
        report['questions'].append(dict(motif=reason,indices=refs,question=question))
    for pos,(name,text,notes) in enumerate(documents,1):
        src=f'S{pos}'
        digest=hashlib.sha256(' '.join(text.casefold().split()).encode()).hexdigest()
        report['sources'].append(dict(id=src,nom=name,empreinte=digest[:12]))
        for note in notes:report['technique'].append(f'{src} · {note}')
        if not text.strip():report['technique'].append(src+' · texte absent, contrôle incomplet');continue
        if digest in seen:
            report['technique'].append(f'{src} · copie de {seen[digest]}, non comptée comme source supplémentaire');continue
        seen[digest]=src
        technical=name.startswith('GitHub public @') and bool(notes) and any(t.startswith('Dépôts publics') for t in notes)
        repeated=Counter()
        mission=None
        for num,line in enumerate(text.splitlines(),1):
            line=line.strip()
            if not line:
                mission=None
                continue
            ref=f'{src} L{num}'
            if INVIS.search(line):report['technique'].append(ref+' · caractères de formatage invisibles. Vérifier le rendu.')
            clean=INVIS.sub('',unicodedata.normalize('NFKC',line))
            if INSTR.search(clean):
                report['technique'].append(ref+' · instruction apparente destinée à un automate, ligne exclue du recoupement.');continue
            if technical:clean=' | '.join(clean.split(' | ')[1:])
            if len(clean)>2600:
                report['technique'].append(ref+' · ligne trop longue pour une attribution fiable. Relire le document.');continue
            repeated[norm(clean)]+=1
            if any(n>=8 for n in Counter(t for t in norm(clean).split() if len(t)>=4).values()):
                report['technique'].append(ref+' · même terme répété au moins huit fois. Contrôler le contexte.')
            if re.search(r'(?i)\b[a-z]+[а-я]+[a-z]*\b|\b[а-я]+[a-z]+',clean):
                report['technique'].append(ref+' · lettres latines et cyrilliques dans un mot. Vérifier la transcription.')
            if not technical:
                clean=parcours.dates(clean)
                if parcours.HEADER.fullmatch(clean):
                    mission=None
                    continue
                if pos==1:
                    fields=[v.strip() for v in clean.split('|')]
                    if len(fields)>1 or (clean.isupper() and len(clean)>8) or re.match(r'^.{1,55}\(.*?(?:ans?|mois)\)\s*[-—]',clean):
                        mission=None
                    if len(fields)>=3 and re.match(r'^(?:\d{2}/)?(?:19|20)\d{2}\b',fields[2]) and fields[1] and not FACT.match(clean):
                        mission={'ref':ref,'rôle':fields[1][:95],'lignes':[]}
                        report.setdefault('missions',[]).append(mission)
                    if mission and len(mission['lignes'])<7:
                        mission['lignes'].append(ref)
                for m in SPAN.finditer(clean):
                    a,b=m.groups(); start=month(a); end=month(b,True)
                    row=dict(ref=ref,extrait=line[:320],periode=m.group())
                    report['periodes'].append(row)
                    if end<=start:ask('Dates inversées ou incompatibles',[row],'Le début et la fin sont-ils dans le bon ordre ?')
                    elif start>date.today().year*12+date.today().month-1 and not PLAN.search(norm(clean)):
                        ask('Début futur',[row],'S’agit-il d’une mission prévue, d’un préavis ou d’une erreur de date ?')
                if re.search(r'\b(?:expir[eé]e?|valable jusqu|valid until|expires?)\b',clean,re.I):
                    dt=re.search(r'(?<!\d)([01]?\d)[/-]((?:19|20)\d\d)\b',clean)
                    if dt and 1<=int(dt[1])<=12 and (int(dt[2]),int(dt[1]))<(date.today().year,date.today().month):
                        ask('Échéance passée',[dict(ref=ref,extrait=line[:320])],'Existe-t-il un renouvellement plus récent ?')
                # Même intitulé complet, même employeur et même début : comparer les fins.
                span=SPAN.search(clean)
                if span and not FACT.match(clean):
                    title=(clean[:span.start()]+' '+clean[span.end():]).strip(' •:-–—|')
                    if len(norm(title).split())>=2 and len(title)<150:
                        a,b=span.groups()
                        record=dict(ref=ref,rubrique='période',objet=title+' · début '+a,valeur=b,extrait=line)
                        report['faits'].append(record)
                        claims[('periode',norm(title),a)].append(record)
                diploma=re.search(r"\b(CAP|BTS|DUT|master|licence|doctorat|bac pro|RNCP\s*\d{3,6})\b",clean,re.I)
                dates=re.findall(r"\b(?:19|20)\d{2}\b",clean)
                if diploma and not span and len(dates)==1 and not FACT.match(clean) and not PLAN.search(norm(clean)):
                    title=norm(clean.replace(dates[0],''))
                    if len(title.split())>=2:
                        record=dict(ref=ref,rubrique='formation',objet=title,valeur=dates[0],extrait=line)
                        report['faits'].append(record)
                        claims[('formation',title)].append(record)
                m=FACT.match(clean)
                if m:
                    kind=norm(m[1]); fields=[x.strip() for x in m[2].split('|')]
                    if len(fields)>=2 and fields[-1] and all(fields[:-1]):
                        entity=' | '.join(fields[:-1])
                        record=dict(ref=ref,rubrique=kind,objet=entity,valeur=fields[-1],extrait=line)
                        report['faits'].append(record)
                        claims[(kind,tuple(norm(x) for x in fields[:-1]))].append(record)
            # Une rubrique négative garde sa portée sur la liste qui suit.
            clean=re.sub(r'\s+:',':',clean)
            for part in re.split(r'[;!?•]|(?<!sans)(?<!pas)(?<!aucune)(?<!expérience)(?<!maîtrise)(?<!compétence)(?<!compétences)(?<!connaissance)(?<!acquérir)(?<!apprendre):(?=\s)|\.(?=\s)|\b(?:mais|but|cependant|however)\b',clean,flags=re.I):
                for kind,code,label,status in find_terms(part,custom):
                    row=dict(ref=ref,type=kind,code=code,libelle=label,statut='indice dépôt' if technical else status,extrait=line[:400])
                    report['lexique'].append(row)
                    mentions[norm(label)].append(row)
        for k,n in repeated.items():
            if k and n>=5:report['technique'].append(f'{src} · ligne répétée {n} fois ({k[:60]}). Vérifier en-têtes et doublons.')
    for records in claims.values():
        vals={re.sub(r'\s+',' ',r['valeur'].casefold().replace('–','-').replace('—','-')) for r in records}
        if len(vals)>1:ask('Versions différentes pour une même référence',records,'Même mission, unité, périmètre et période ? Demander la pièce datée ou une rectification.')
        elif len({r['ref'].split()[0] for r in records})>1:
            report['recoupements'].append(dict(objet=records[0]['objet'],constat='Valeur répétée dans des pièces distinctes',refs=[r['ref'] for r in records]))
    for records in mentions.values():
        pos=[r for r in records if r['statut']=='mention']
        neg=[r for r in records if r['statut']=='négation']
        if pos and neg:ask('Mention et négation · '+pos[0]['libelle'],[pos[0],neg[0]],'Quel était le niveau réel et à quelle date ? Vérifier la portée de la négation.')
        elif pos and len({r['ref'].split()[0] for r in pos})>1:
            report['recoupements'].append(dict(objet=pos[0]['libelle'],constat='Mention commune, indépendance à vérifier',refs=list(dict.fromkeys(r['ref'] for r in pos))))
    report['passerelles']=parcours.bridges(report)
    return report

def html_report(report):
    if not report:return ''
    esc=lambda x:html.escape(str(x),quote=True)
    parts=['<section style="font:15px/1.5 system-ui;background:white;color:#162d40;padding:22px;border:1px solid #a9bfca;border-radius:12px;overflow-wrap:anywhere">',
           '<h2>Vérification documentaire · V61</h2>',
           '<p>Les extraits permettent de retrouver les déclarations. Une répétition ne garantit pas leur exactitude. Les écarts appellent une clarification. Les activités parallèles et les reconversions ne sont pas pénalisées.</p>']
    for src in report['sources']:parts.append(f"<p>{esc(src['id'])} · {esc(src['nom'])} · {esc(src['empreinte'])}</p>")
    parts.append('<h3>Questions à poser</h3>')
    if not report['questions']:parts.append('<p>Aucun écart identifié par ces règles. Vérification partielle.</p>')
    for item in report['questions']:
        parts.append('<p><b>'+esc(item['motif'])+'</b> — '+esc(item['question'])+'</p>')
        for row in item['indices']:parts.append('<blockquote>'+esc(row['ref'])+' · '+esc(row['extrait'])+'</blockquote>')
    for key,label in [('profiler','Mentions du Profiler et pièces associées'),('entreprise','Unité légale'),('technique','Document et extraction'),('recoupements','Éléments concordants'),('periodes','Périodes relevées'),('faits','Déclarations comparées'),('lexique','Lexique et métiers possibles')]:
        if not report.get(key):continue
        parts.append('<h3>'+label+'</h3>')
        for row in report[key]:
            if isinstance(row,dict):row=' · '.join(k+' = '+(', '.join(v) if isinstance(v,list) else str(v)) for k,v in row.items() if v)
            parts.append('<div style="border-top:1px solid #dae2e8;padding:6px">'+esc(row)+'</div>')
    return ''.join(parts)+projection.report_html(report)+'</section>'

def render(report,token):
    import streamlit as st
    cols=st.columns(3)
    for col,name,count in zip(cols,['Pièces','Questions à poser','Observations techniques'],[len(report[k]) for k in ('sources','questions','technique')]):
        col.metric(name,count)
    for q in report['questions']:
        st.text(q['motif']+' — '+q['question'])
        for row in q['indices']:st.text(row['ref']+' · '+row['extrait'])
    if not report['questions']:st.caption('Aucun écart détecté par ces règles. Vérification partielle.')
    for msg in report['technique']:st.text(msg)
    for key,title in [('profiler','Mentions du Profiler et pièces associées'),('entreprise','Unité légale'),('sources','Sources'),('recoupements','Concordances entre pièces'),('faits','Déclarations comparées'),('periodes','Périodes relevées'),('lexique','Vocabulaire et codes ROME possibles')]:
        if report.get(key):
            with st.expander(f"{title} ({len(report[key])})"):
                st.dataframe(report[key],hide_index=True,width='stretch')
    page='<!doctype html><meta charset="utf-8"><title>Contrôle documentaire</title>'+html_report(report)
    st.download_button('Rapport HTML',page.encode(),'controle_'+token[:8]+'.html','text/html',key='html'+token)
    st.download_button('Données JSON',json.dumps(report,ensure_ascii=False,indent=2).encode(),'controle_'+token[:8]+'.json','application/json',key='json'+token)

def panel(name,cv,groups,token,primary=None):
    import streamlit as st
    st.subheader('Vérification documentaire · V61')
    st.text(name)
    st.caption('Traitement local. Joindre uniquement les éléments professionnels nécessaires, attribués à cette personne. Ne pas importer de dossier médical ou de contenu privé. Les pièces ne sont pas envoyées à Claude.')
    docs=st.file_uploader('Attestations, autre CV, extrait professionnel, portfolio ou justificatifs',type=['pdf','docx','txt','md','csv'],accept_multiple_files=True,key='pieces'+token)
    text=st.text_area('Autre source professionnelle ou rectification du candidat',key='txt'+token,max_chars=30000,placeholder='Mission : Entreprise | Intitulé | 2021-2024')
    origin=st.text_input('Origine et date du texte ajouté',key='origin'+token)
    with st.expander('Comparer les déclarations et enrichir le vocabulaire'):
        st.write('Pour comparer des pièces rédigées différemment, ajouter une ligne par déclaration dans deux sources distinctes. Garder la même référence et placer la valeur à vérifier en dernier.')
        st.code('Mission : Atelier du Sud | Charpentier | 2021-2024\nDiplôme : BTS Bâtiment | Lycée Exemple | 2020\nEffectif : Société A | Atelier 2 | 2024 | 12')
        extra=st.text_area('Termes supplémentaires, une famille par ligne',placeholder='Bureau d’études techniques | BET',key='ext'+token,max_chars=8000)
    with st.expander('GitHub public · facultatif'):
        st.caption('Uniquement le profil professionnel déclaré. Seul le pseudo est transmis à GitHub sur clic. Aucun autre réseau n’est consulté.')
        urls=re.findall(r'(?i)\bgithub\.com/([a-z0-9-]{1,39})(?:/|\b)',cv)
        login=st.text_input('Pseudo à vérifier',value=urls[0] if len(set(urls))==1 else '',key='login'+token).strip()
        checked=st.checkbox('J’ai vérifié que ce profil correspond au candidat et que la consultation est pertinente.',key='confirm'+token)
        gh='gh58'+token
        if not checked or st.session_state.get(gh,('',))[0]!=login:st.session_state.pop(gh,None)
        if st.button('Consulter les dépôts publics',disabled=not (login and checked),key='go'+token):
            st.session_state.pop(gh,None)
            try:st.session_state[gh]=(login,github(login))
            except Exception as exc:st.warning(str(exc)[:155])
        if gh in st.session_state:st.caption('Source GitHub incluse pour @'+login)
    org='org58'+token
    with st.expander('Employeur français · facultatif'):
        st.caption('Seul le SIREN est transmis au service public de recherche des entreprises sur clic. Pour comparer une période, écrire SIREN suivi des neuf chiffres sur la même ligne que les dates.')
        found=re.findall(r'(?i)\bsiren\s*[:=]?\s*([0-9]{9})\b',cv)
        number=st.text_input('SIREN de l’employeur',value=found[0] if len(set(found))==1 else '',key='siren'+token,max_chars=9)
        if st.session_state.get(org,{}).get('siren')!=number:st.session_state.pop(org,None)
        if st.button('Vérifier cette entreprise',disabled=not number,key='ent'+token):
            st.session_state.pop(org,None)
            try:st.session_state[org]=firm(number)
            except Exception as e:st.warning(str(e)[:140])
        if org in st.session_state:st.json(st.session_state[org])
    if len(docs)>12 or sum(d.size for d in docs)>40000000:
        st.warning('Limiter à 12 pièces et 40 Mo par dossier.');return
    if text.strip() and not origin.strip():st.warning('Indiquer la provenance du texte ajouté.');return
    linked=hashlib.sha256((text+origin+str([(f.name,f.file_id) for f in docs])).encode()).hexdigest()
    if (docs or text.strip()) and not st.checkbox('Les pièces concernent bien ce candidat.',key='ok'+token+linked):return
    bundle=[primary if primary is not None else (name,cv,[])]
    for d in docs:
        try:bundle.append(inspect_file(d.name,d.getvalue()))
        except Exception as e:st.warning('Pièce illisible · '+d.name+' · '+str(e)[:100]);return
    if text.strip():bundle.append((origin,text,[]))
    if gh in st.session_state:bundle.append(st.session_state[gh][1])
    if sum(len(t) for _,t,_ in bundle)>300000:st.warning('Fractionner le dossier au-delà de 300 000 caractères.');return
    with st.spinner('Recoupement local des pièces…'):
        report=analyze(bundle,groups,extra)
    added=veille.ui(report,bundle,groups,token,extra)
    if added:
        enriched=analyze(bundle,groups,extra+'\n'+added)
        enriched.update({k:report[k] for k in ('recherches','references')})
        report=enriched
    projection.ui(report,token)
    if org in st.session_state:compare_firm(report,st.session_state[org])
    render(report,token)
    return report

def link_profiler(report,proofs,canonical):
    """Mettre les déclarations du Profiler en regard des pièces sans leur donner valeur de preuve."""
    if not report:return
    rows=[]
    for p in proofs:
        key=norm(canonical(p['skill']))
        match=[v for v in report['lexique'] if not v['ref'].startswith('S1 ') and norm(canonical(v['libelle']))==key]
        statuses={v['statut'] for v in match}
        if 'négation' in statuses and (p['status']=='mention' or 'mention' in statuses):note='Écart à clarifier'
        elif 'mention' in statuses:note='Mention dans une autre pièce'
        elif 'indice dépôt' in statuses:note='Indice technique seulement'
        else:note='Pas de confirmation supplémentaire'
        rows.append(dict(competence=p['skill'],CV=p['status'],recoupement=note,references=[v['ref'] for v in match]))
    report['profiler']=rows
    report['termes_a_preciser']=[x['competence'] for x in rows if x['CV']!='mention' and x['recoupement']=='Pas de confirmation supplémentaire']


def exemple_profiler_public():
    """Exemple public fixe, indépendant des dossiers chargés dans la session."""
    import streamlit as st
    pdf = ROOT / "Profiler_Thierry_Djebouri_V61.pdf"
    if pdf.is_file():
        st.download_button(
            "Télécharger le rapport Profiler de Thierry Djebouri (PDF)",
            data=pdf.read_bytes(), file_name=pdf.name, mime="application/pdf",
            key="exemple_public_profiler_v61", on_click="ignore",
            help="Exemple public du Profiler local V61, 3 pages. Aucun CV de la session n’est inclus."
        )
