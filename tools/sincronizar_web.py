#!/usr/bin/env python3
"""Compara la carpeta local subir-todo con lo PUBLICADO en www.sacoma.es.
Uso:
  python3 sincronizar_web.py            -> solo informa (no toca nada)
  python3 sincronizar_web.py --traer    -> copia la version publicada a subir-todo (guarda la local en copia-antes-de-traer/)
Incluye paginas que existen en la web (segun versiones-sacoma.html) y no estan en local.
Ejecutar SIEMPRE antes de editar o subir cualquier pagina."""
import json,os,shutil,sys,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
B='https://www.sacoma.es/'
def get(n):
    try:
        r=urllib.request.urlopen(urllib.request.Request(B+n+'?nc=%d'%time.time(),headers={'User-Agent':'Mozilla/5.0','Cache-Control':'no-cache'}),timeout=30)
        return r.status,r.read()
    except Exception as e:
        return getattr(e,'code',0),b''
local={n for n in os.listdir(D) if os.path.isfile(os.path.join(D,n))}
st,m=get('versiones-sacoma.html')
live=set(json.loads(m)) if st==200 else set()
names=sorted(local|live|{'versiones-sacoma.html'})
res={}
with ThreadPoolExecutor(8) as ex:
    for n,(c,b) in zip(names,ex.map(get,names)): res[n]=(c,b)
dif=[];nuevas=[];ok=0
for n in names:
    c,b=res[n]; p=os.path.join(D,n)
    if c!=200: continue
    if not os.path.exists(p): nuevas.append(n)
    elif open(p,'rb').read()!=b: dif.append(n)
    else: ok+=1
print('Iguales:',ok)
print('Distintas (local != web):',len(dif)); [print('  ',n) for n in dif]
print('Solo en la web (no estan en local):',len(nuevas)); [print('  ',n) for n in nuevas]
if '--traer' in sys.argv and (dif or nuevas):
    bk=os.path.join(os.path.dirname(D),'copia-antes-de-traer',time.strftime('%Y%m%d-%H%M%S')); os.makedirs(bk)
    for n in dif+nuevas:
        p=os.path.join(D,n)
        if os.path.exists(p): shutil.copy2(p,os.path.join(bk,n))
        open(p,'wb').write(res[n][1])
    print('Traidas',len(dif)+len(nuevas),'versiones publicadas. Copia de lo local en',bk)
