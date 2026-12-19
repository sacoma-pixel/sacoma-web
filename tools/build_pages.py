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
a=argparse.ArgumentParser();a.add_argument('--base',required=True);a.add_argument('--off',action='store_true',help='interruptor: todas las paginas devuelven <!--off--> y eGO muestra su contenido antiguo');n=a.parse_args()
BASE=n.base.rstrip('/'); DOCS=os.path.join(be.ROOT,'docs')
import tempfile
_KEEP=tempfile.mkdtemp()                                    # carpetas de docs/ que no genera este script (newsletter)
if os.path.isdir(DOCS+'/newsletter'): shutil.copytree(DOCS+'/newsletter',_KEEP+'/newsletter')
shutil.rmtree(DOCS,ignore_errors=True); os.makedirs(DOCS+'/img'); os.makedirs(DOCS+'/loaders'); os.makedirs(DOCS+'/frag')
open(DOCS+'/.nojekyll','w').close()
if os.path.isdir(_KEEP+'/newsletter'): shutil.copytree(_KEEP+'/newsletter',DOCS+'/newsletter')
if os.path.isdir(be.SITE+'/revista'): shutil.copytree(be.SITE+'/revista',DOCS+'/revista')    # visor de la revista (tools/revista_visor.py)
if os.path.isdir(be.SITE+'/nativo'): shutil.copytree(be.SITE+'/nativo',DOCS+'/nativo')        # contenido nativo de respaldo (tools/build_nativo.py)
for f in os.listdir(be.SITE):
    if f.endswith('.webp'): shutil.copy(os.path.join(be.SITE,f),DOCS+'/img/'+f)
for f in os.listdir(be.SITE):
    if re.match(r'zonas-(fotos|hero-[a-z0-9]+)\.html$',f): shutil.copy(os.path.join(be.SITE,f),DOCS+'/frag/'+f)
def limpiar_vinyassa(doc,li):
    ex=lambda f: os.path.exists(DOCS+'/img/'+f)
    pat=re.escape(BASE)+r'/img/([^"]+)'
    doc=re.sub(r'<button type="button" aria-label="[^"]*"><img [^>]*src="'+pat+r'"[^>]*></button>',lambda m:m.group(0) if ex(m.group(1)) else '',doc)
    doc=re.sub(r'<img [^>]*src="'+pat+r'"[^>]*>',lambda m:m.group(0) if ex(m.group(1)) else '',doc)
    doc=re.sub(r'<figure class="u-media".*?</figure>',lambda m:m.group(0) if '<img' in m.group(0) else '',doc,flags=re.S)
    doc=re.sub(r'<button type="button" class="see"[^>]*>.*?</button>','',doc,flags=re.S)
    mm=__import__('mapa'); doc=re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="%s%s">'%(be.B,mm.VY_PATHS[li]),doc)
    return doc
unm={}
for name,val in sorted(be.FILES.items()):
    if len(val)==3: continue  # alias (redireccion antigua)
    key,li=val
    doc,un=be.build(name+'.html',inline=False)
    doc=re.sub(r'https://www\.sacoma\.es/([A-Za-z0-9_-]+\.webp)',BASE+r'/img/\1',doc)
    doc=re.sub(r'<img data-src="'+re.escape(BASE)+r'/img/([^"]+\.webp)"[^>]*>',lambda m:m.group(0) if os.path.exists(DOCS+'/img/'+m.group(1)) else '',doc)
    doc=doc.replace('"/zonas-fotos.html"','"%s/frag/zonas-fotos.html"'%BASE).replace('"/zonas-hero-"+k+".html"','"%s/frag/zonas-hero-"+k+".html"'%BASE)
    doc=re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="%s%s">'%(be.B,be.PAGES[key][li]),doc)
    if key=='vinyassa-palma': doc=limpiar_vinyassa(doc,li)
    open('%s/%s.%s.html'%(DOCS,key,LANG[li]),'w',encoding='utf-8').write(doc)
    for u in un: unm.setdefault(u,[]).append(name)
for key in be.PAGES:
    if key in __import__('mapa').EXTERNAS: continue
    js=('<script type="text/plain" data-category="necessary">(function(){var d=document.documentElement,l=/^\\/en-gb\\//.test(location.pathname)?"en":/^\\/de-de\\//.test(location.pathname)?"de":"es",t0=setTimeout(function(){d.style.visibility=""},5000);'
        'd.style.visibility="hidden";'
        'fetch("%s/%s."+l+".html",{cache:"no-cache"}).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){if(t.indexOf("<!--off-->")===0||t.length<2000)throw 0;clearTimeout(t0);function go(){var bn=document.querySelector(".cookieDisclaimer"),cs=document.getElementById("ck-css"),cj=document.getElementById("ck-js"),bh=(cs?cs.outerHTML:"")+(bn?bn.outerHTML:""),js=cj?cj.textContent:"";document.open();document.write(t);document.close();'
        'if(bn){var w=document.createElement("div");w.innerHTML=bh+"<style id=\\"ck-show\\">.cookieDisclaimer.isVisible{display:block!important;visibility:visible!important;opacity:1!important}</style>";'
        'while(w.firstChild)(w.firstChild.tagName==="STYLE"?document.head:document.body).appendChild(w.firstChild);if(js){var s=document.createElement("script");s.textContent=js;document.head.appendChild(s)}try{WebApp.CookieDisclaimer.check()}catch(e){}}}'
        'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go()})'
        '.catch(function(){clearTimeout(t0);d.style.visibility=""})})();</script>')%(BASE,key)
    open('%s/loaders/%s.txt'%(DOCS,key),'w').write(js+'\n')
if n.off:
    for f in os.listdir(DOCS):
        if f.endswith('.html'): open(os.path.join(DOCS,f),'w').write('<!--off-->\n')
    print('INTERRUPTOR APAGADO: todas las paginas devuelven <!--off-->')
print('paginas generadas:',len([x for x in os.listdir(DOCS) if x.endswith('.html')]))
print('enlaces sin pagina nativa (hay que crearlos o redirigirlos):')
for u,fs in sorted(unm.items()): print(' ',u,'<-',len(fs),'paginas')

import subprocess
subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'build_overlays.py'),'--base',BASE]+(['--off'] if n.off else []),check=True)
