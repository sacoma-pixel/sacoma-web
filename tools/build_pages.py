#!/usr/bin/env python3
"""Genera docs/ (lo que publica GitHub Pages) a partir de site/.

Uso: python3 tools/build_pages.py --base https://USUARIO.github.io/sacoma-web
- docs/<clave>.<es|en|de>.html : cada pagina rediseñada, con enlaces a las direcciones nativas de eGO
- docs/img/ : imagenes propias (.webp)
- docs/loaders/<clave>.txt : script de 3 lineas que se pega en las "etiquetas de cabecera" de la pagina nativa de eGO
"""
import os,re,shutil,argparse,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_embed as be
LANG=['es','en','de']
a=argparse.ArgumentParser();a.add_argument('--base',required=True);n=a.parse_args()
BASE=n.base.rstrip('/'); DOCS=os.path.join(be.ROOT,'docs')
shutil.rmtree(DOCS,ignore_errors=True); os.makedirs(DOCS+'/img'); os.makedirs(DOCS+'/loaders')
open(DOCS+'/.nojekyll','w').close()
for f in os.listdir(be.SITE):
    if f.endswith('.webp'): shutil.copy(os.path.join(be.SITE,f),DOCS+'/img/'+f)
unm={}
for name,(key,li) in sorted(be.FILES.items()):
    doc,un=be.build(name+'.html')
    doc=re.sub(r'https://www\.sacoma\.es/([A-Za-z0-9_-]+\.webp)',BASE+r'/img/\1',doc)
    doc=re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="%s%s">'%(be.B,be.PAGES[key][li]),doc)
    open('%s/%s.%s.html'%(DOCS,key,LANG[li]),'w',encoding='utf-8').write(doc)
    for u in un: unm.setdefault(u,[]).append(name)
for key in be.PAGES:
    js=('<script>(function(){var l=/^\\/en-gb\\//.test(location.pathname)?"en":/^\\/de-de\\//.test(location.pathname)?"de":"es";'
        'document.documentElement.style.visibility="hidden";'
        'fetch("%s/%s."+l+".html",{cache:"no-cache"}).then(function(r){return r.text()}).then(function(t){document.open();document.write(t);document.close()})'
        '.catch(function(){document.documentElement.style.visibility=""})})();</script>')%(BASE,key)
    open('%s/loaders/%s.txt'%(DOCS,key),'w').write(js+'\n')
print('paginas generadas:',len([x for x in os.listdir(DOCS) if x.endswith('.html')]))
print('enlaces sin pagina nativa (hay que crearlos o redirigirlos):')
for u,fs in sorted(unm.items()): print(' ',u,'<-',len(fs),'paginas')
