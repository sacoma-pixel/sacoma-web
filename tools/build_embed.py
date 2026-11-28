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
import mapa
PAGES=mapa.PAGES; FILES=mapa.FILES
def lang_of(fname):
    return FILES.get(fname.replace('.html',''),(None,0))[1]
def build(fname,slug=None,noindex=False,inline=True):
    s=open(os.path.join(SITE,fname),encoding='utf-8').read()
    lang=lang_of(fname)
    s=re.sub(r'<script id="sv">.*?</script>','',s,flags=re.S)
    unmapped=set()
    def link(m):
        name=m.group(1); rest=m.group(2) or ''
        k=FILES.get(name)
        if k:
            if len(k)==3 and not rest: rest=k[2]
            r=PAGES[k[0]][k[1]] or '/'
            return (r if r.startswith('http') else B+r)+rest
        unmapped.add(name+'.html'); return m.group(0)
    s=re.sub(r'https://www\.sacoma\.es/([a-z0-9-]+)\.html((?:#[A-Za-z0-9_-]*)?)',link,s)
    # imagenes propias -> data URI
    def img(m):
        f=m.group(1)+'.webp'; p=os.path.join(SITE,f)
        if not os.path.exists(p): unmapped.add(f); return m.group(0)
        if not inline: return m.group(0)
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
