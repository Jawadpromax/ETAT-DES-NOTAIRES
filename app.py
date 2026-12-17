import streamlit as st
import pandas as pd
import json, io, hmac
from pathlib import Path

st.set_page_config(page_title='Situation des notaires', layout='wide')
COLS=['Notaire','Dossiers','Prix de vente','Avances HV','Quotités','Chèques encaissés','Chèques payés','Reste à encaisser']
DEFAULT=Path(__file__).with_name('SITUATION NOTAIRE.xlsx')
def load_excel(file):
    b=pd.read_excel(file,sheet_name='Base dossiers').dropna(subset=['Titre foncier'])
    if hasattr(file, 'seek'): file.seek(0)
    f=pd.read_excel(file,sheet_name='Flux notaires').dropna(subset=['Notaire','Nature du flux'])
    if b['Titre foncier'].duplicated().any(): raise ValueError('Titres fonciers en double')
    out=[]
    for n in sorted(set(b.Notaire)|set(f.Notaire)):
        x=b[b.Notaire==n]; y=f[f.Notaire==n]
        def flux(label): return float(y.loc[y['Nature du flux'].str.strip().str.casefold()==label.casefold(),'Montant DH'].sum())
        out.append([n,len(x),float(x['Prix de vente'].sum()),float(x['Avances HV'].sum()),float(x['Quotité'].sum()),flux('Encaissé'),flux('Payé société'),flux('À récupérer')])
    return pd.DataFrame(out,columns=COLS)

def valid(d):
    d=d[COLS].copy(); d['Notaire']=d.Notaire.astype(str).str.strip()
    if d.empty or d.Notaire.duplicated().any() or (d.Notaire=='').any(): raise ValueError('Notaires uniques et obligatoires.')
    for c in COLS[1:]: d[c]=pd.to_numeric(d[c],errors='raise')
    if d[COLS[1:]].isna().any().any() or (d[COLS[1:]]<0).any().any(): raise ValueError('Montants numériques positifs ou nuls obligatoires.')
    if (d.Dossiers%1!=0).any() or (d['Avances HV']>d['Prix de vente']).any(): raise ValueError('Vérifier les dossiers et avances.')
    return d

# Passwords are configured in Streamlit Secrets, never committed to GitHub.
try: viewer=st.secrets['viewer_password']; editor=st.secrets['editor_password']
except Exception:
    st.error('Configurer viewer_password et editor_password dans les Secrets Streamlit avant utilisation.'); st.stop()
if not st.session_state.get('role'):
    st.title('Situation des notaires — Accès privé')
    with st.form('login'):
        pwd=st.text_input('Mot de passe',type='password'); go=st.form_submit_button('Connexion')
    if go:
        if hmac.compare_digest(pwd,str(editor)): st.session_state.role='RAF'; st.rerun()
        elif hmac.compare_digest(pwd,str(viewer)): st.session_state.role='Président'; st.rerun()
        else: st.error('Accès refusé.')
    st.stop()
# Shared persistence is provided by a private Supabase table via REST.
import requests
try: URL=st.secrets['supabase_url'].rstrip('/')+'/rest/v1/notaires_dashboard'; KEY=st.secrets['supabase_key']
except Exception:
    st.error('Configurer Supabase pour enregistrer les modifications partagées.'); st.stop()
HEAD={'apikey':KEY,'Authorization':'Bearer '+KEY,'Content-Type':'application/json'}
def fetch():
    r=requests.get(URL,headers=HEAD,params={'id':'eq.1','select':'data,updated_at'},timeout=15); r.raise_for_status(); rows=r.json()
    if rows: return valid(pd.DataFrame(rows[0]['data'])), rows[0]['updated_at']
    return None,None

def save(d):
    r=requests.post(URL,headers={**HEAD,'Prefer':'resolution=merge-duplicates'},json={'id':1,'data':json.loads(d.to_json(orient='records'))},timeout=15); r.raise_for_status()
try: df,stamp=fetch()
except Exception as e: st.error('Connexion à la base impossible. Vérifier la configuration.'); st.stop()
role=st.session_state.role
with st.sidebar:
    st.write('Accès : '+role)
    if st.button('Actualiser'): st.rerun()
    if st.button('Déconnexion'): st.session_state.clear(); st.rerun()
if df is None:
    if role!='RAF': st.info('Le RAF doit initialiser la situation.'); st.stop()
    st.info('Initialiser la base avec le fichier fourni.')
    if st.button('Initialiser les données'): 
        try: save(valid(load_excel(DEFAULT))); st.rerun()
        except Exception: st.error('Initialisation impossible.')
    st.stop()
st.title('Situation des notaires')
st.caption('Direction financière · Présidence | DH | '+str(stamp))
if role=='RAF':
    with st.expander('Modifier les données (RAF)'):
        up=st.file_uploader('Importer le classeur Excel actualisé (Base dossiers et Flux notaires)',type=['xlsx'])
        st.download_button('Télécharger le classeur Excel de référence', DEFAULT.read_bytes(), DEFAULT.name, mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        try: draft=load_excel(up) if up else df
        except Exception as e: st.error(str(e)); draft=df
        with st.form('edit'):
            edited=st.data_editor(draft,num_rows='dynamic',hide_index=True,use_container_width=True)
            confirm=st.checkbox('Je confirme les chiffres et souhaite les publier.')
            submit=st.form_submit_button('Enregistrer pour tous les utilisateurs')
        if submit:
            try:
                if not confirm: raise ValueError('Confirmer avant enregistrement.')
                save(valid(edited)); st.rerun()
            except Exception as e: st.error(str(e))
choice=st.radio('Périmètre',['Global']+df.Notaire.tolist(),horizontal=True)
x=df if choice=='Global' else df[df.Notaire==choice]
def calc(d):
    d=d.copy(); d['Reliquat']=d['Prix de vente']-d['Avances HV']; d['Reliquat net']=d['Reliquat']-d['Quotités']; d['Net encaissé']=d['Chèques encaissés']-d['Chèques payés']; d['Écart']=d['Reliquat net']-d['Net encaissé']-d['Reste à encaisser']; return d
x=calc(x); totals=x.select_dtypes('number').sum()
def fmt(v): return f'{v:,.2f}'.replace(',',' ').replace('.',',')+' DH'
for group in [['Prix de vente','Reliquat','Quotités'],['Chèques encaissés','Chèques payés','Reste à encaisser']]:
    for c,k in zip(st.columns(3),group): c.metric(k,fmt(totals[k]))
st.caption(f"{int(totals['Dossiers'])} dossiers · Avances HV : {fmt(totals['Avances HV'])} · Écart de contrôle : {fmt(totals['Écart'])}")
if abs(totals['Écart'])>0.01: st.warning('Écart financier à vérifier.')
st.subheader('Comparaison par notaire'); y=calc(df).set_index('Notaire'); st.bar_chart(y[['Prix de vente','Reliquat','Quotités']]/1e6); st.caption('Montants en MDH'); st.bar_chart(y[['Chèques encaissés','Chèques payés','Reste à encaisser']]/1e6)
st.dataframe(x,hide_index=True,use_container_width=True); st.download_button('Exporter la situation CSV',x.to_csv(index=False,sep=';').encode('utf-8-sig'),'situation.csv')
