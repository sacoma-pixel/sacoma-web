#!/usr/bin/env python3
"""Convierte una pagina de site/ en un documento listo para meter en eGO (pagina nativa).

Uso: python3 tools/build_embed.py vender-sacoma.html [--slug prueba-diseno] [--noindex]
Salida: build/<archivo>.doc.html y build/<archivo>.b64
- reescribe los enlaces *-sacoma.html a las direcciones nativas de eGO
- quita el control de versiones (<script id="sv">)
- incrusta como data: las imagenes propias (.webp) que eGO no sirve
"""
import re,sys,os,base64,argparse
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
SITE=os.path.join(ROOT,'site'); OUT=os.path.join(ROOT,'build')
B='https://www.sacoma.es'
# archivo -> (es, en, de) ; '' = portada
NATIVE={
 'inicio':('','en-gb','de-de'),
}
PAGES={ # clave de pagina -> rutas nativas ES/EN/DE
 'inicio':('/','/en-gb/start','/de-de/start'),
 'comprar':('/comprar','/en-gb/buy','/de-de/kauf'),
 'vender':('/vender','/en-gb/sell','/de-de/verkaufen'),
 'gastos':('/gastos','/en-gb/costs','/de-de/kosten'),
 'sobre-nosotros':('/sobre-nosotros','/en-gb/about-us','/de-de/uber-uns'),
 'testimonios':('/testimonios','/en-gb/testimonials','/de-de/rezensionen'),
 'servicios':('/servicios','/en-gb/services','/de-de/dienste'),
 'noticias':('/noticias','/en-gb/news','/de-de/news'),
 'magazine':('/magazine','/en-gb/magazine','/de-de/magazin'),
 'herencia':('/herencia','/en-gb/inheritance','/de-de/erben'),
 'contacto':('/contacto','/en-gb/contactus','/de-de/kontakt'),
}
FILES={ # nombre de archivo propio -> (clave, idioma 0/1/2)
 'inicio-sacoma':('inicio',0),'home-sacoma':('inicio',1),'startseite-sacoma':('inicio',2),
 'comprar-mallorca-sacoma':('comprar',0),'buy-mallorca-sacoma':('comprar',1),'kaufen-mallorca-sacoma':('comprar',2),
 'vender-sacoma':('vender',0),'sell-sacoma':('vender',1),'verkaufen-sacoma':('vender',2),
 'gastos-sacoma':('gastos',0),'costs-sacoma':('gastos',1),'kosten-sacoma':('gastos',2),
 'sobre-nosotros-sacoma':('sobre-nosotros',0),'about-us-sacoma':('sobre-nosotros',1),'uber-uns-sacoma':('sobre-nosotros',2),
 'testimonios-sacoma':('testimonios',0),'testimonials-sacoma':('testimonios',1),'kundenstimmen-sacoma':('testimonios',2),
 'servicios-sacoma':('servicios',0),'services-sacoma':('servicios',1),'dienste-sacoma':('servicios',2),
 'noticias-sacoma':('noticias',0),'news-sacoma':('noticias',1),'nachrichten-sacoma':('noticias',2),
 'revista-sacoma':('magazine',0),'magazine-sacoma':('magazine',1),'magazin-sacoma':('magazine',2),
 'herencia-sacoma':('herencia',0),'inheritance-sacoma':('herencia',1),'erbschaft-sacoma':('herencia',2),
 'contacto-sacoma':('contacto',0),'contact-sacoma':('contacto',1),'kontakt-sacoma':('contacto',2),
}
def lang_of(fname):
    return FILES.get(fname.replace('.html',''),(None,0))[1]
def build(fname,slug=None,noindex=False):
    s=open(os.path.join(SITE,fname),encoding='utf-8').read()
    lang=lang_of(fname)
    s=re.sub(r'<script id="sv">.*?</script>','',s,flags=re.S)
    unmapped=set()
    def link(m):
        name=m.group(1); rest=m.group(2) or ''
        k=FILES.get(name)
        if k: return B+PAGES[k[0]][k[1]]+rest
        unmapped.add(name+'.html'); return m.group(0)
    s=re.sub(r'https://www\.sacoma\.es/([a-z0-9-]+-sacoma)\.html((?:#[A-Za-z0-9_-]*)?)',link,s)
    # imagenes propias -> data URI
    def img(m):
        f=m.group(1)+'.webp'; p=os.path.join(SITE,f)
        if not os.path.exists(p): unmapped.add(f); return m.group(0)
        return 'data:image/webp;base64,'+base64.b64encode(open(p,'rb').read()).decode()
    s=re.sub(r'https://www\.sacoma\.es/([A-Za-z0-9_-]+)\.webp',img,s)
    if slug:
        s=re.sub(r'<link rel="canonical" href="[^"]*">','<link rel="canonical" href="%s/%s">'%(B,slug),s)
    if noindex and '<meta name="robots"' not in s:
        s=s.replace('<head>','<head><meta name="robots" content="noindex,nofollow">',1)
    return s,sorted(unmapped)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('file');a.add_argument('--slug');a.add_argument('--noindex',action='store_true')
    n=a.parse_args(); os.makedirs(OUT,exist_ok=True)
    doc,un=build(n.file,n.slug,n.noindex)
    base=os.path.join(OUT,n.file)
    open(base+'.doc.html','w',encoding='utf-8').write(doc)
    b=base64.b64encode(doc.encode('utf-8')).decode(); open(base+'.b64','w').write(b)
    print('doc',len(doc)//1024,'KB  b64',len(b)//1024,'KB'); print('enlaces/archivos SIN equivalente nativo:',un)
