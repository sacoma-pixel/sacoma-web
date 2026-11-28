"""Mapa de paginas: agrupa las 3 versiones (ES/EN/DE) de cada pagina y decide su direccion nativa en eGO.
Fuente de verdad: etiquetas hreflang de site/*.html + las paginas nativas que ya existen en eGO (EXISTENTES)."""
import re,os,glob,collections
SITE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
LANGS=['es','en','de']; PREFIX={'es':'','en':'/en-gb','de':'/de-de'}
# paginas nativas que YA existen en eGO: clave(archivo ES) -> (id eGO, ruta ES, EN, DE)
EXISTENTES={
 'inicio-sacoma':(2933189,'','/en-gb','/de-de'),
 'comprar-mallorca-sacoma':(3049160,'/comprar','/en-gb/buy','/de-de/kauf'),
 'vender-sacoma':(3149200,'/vender','/en-gb/sell','/de-de/verkaufen'),
 'sobre-nosotros-sacoma':(3050517,'/sobre-nosotros','/en-gb/about-us','/de-de/uber-uns'),
 'testimonios-sacoma':(2951334,'/testimonios','/en-gb/testimonials','/de-de/rezensionen'),
 'servicios-sacoma':(2951335,'/servicios','/en-gb/services','/de-de/dienste'),
 'noticias-sacoma':(2956340,'/noticias','/en-gb/news','/de-de/news'),
 'revista-sacoma':(2843350,'/magazine','/en-gb/magazine','/de-de/magazin'),
 'herencia-sacoma':(3144841,'/herencia','/en-gb/inheritance','/de-de/erben'),
 'contacto-sacoma':(2723078,'/contacto','/en-gb/contactus','/de-de/kontakt'),
}
ALIAS={ # archivo-redireccion -> (archivo destino, ancla)
 'gastos-sacoma':('guias-y-gastos-sacoma','#comprador-gastos'),'costs-sacoma':('guides-and-costs-sacoma','#comprador-gastos'),'kosten-sacoma':('ratgeber-und-kosten-sacoma','#comprador-gastos'),
 'guia-vendedor-sacoma':('guias-y-gastos-sacoma','#vendedor-guia'),'sellers-guide-sacoma':('guides-and-costs-sacoma','#vendedor-guia'),'verkaeufer-leitfaden-sacoma':('ratgeber-und-kosten-sacoma','#vendedor-guia'),
 'guias-sacoma':('guias-y-gastos-sacoma',''),'guides-sacoma':('guides-and-costs-sacoma',''),'ratgeber-sacoma':('ratgeber-und-kosten-sacoma',''),
}
# paginas fuera del lote: los enlaces van a una direccion externa (provisional, reversible)
VY_PATHS=('/vinyassa-palma','/en-gb/vinyassa-palma-en','/de-de/vinyassa-palma-de')
VY_NATIVO=os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vinyassa_nativo.flag'))
EXTERNAS_VY={'vinyassa-palma':('https://guia.sacoma.eu/vinyassa-palma-esp','https://guia.sacoma.eu/vinyassa-new-build-apartments-in-central-palma-mallorca','https://guia.sacoma.eu/vinyassa-neubauwohnungen-in-palma-exklusiv-nahe-plaza-espa%C3%B1a')}
EXTERNAS={} if VY_NATIVO else EXTERNAS_VY
def _slug(n):
    n=re.sub(r'-sacoma$','',n)
    if len(n)>64: n=n[:64].rsplit('-',1)[0]
    return n
def _read(f): return open(os.path.join(SITE,f),encoding='utf-8',errors='ignore').read()
def cargar():
    full={}
    for p in glob.glob(os.path.join(SITE,'*.html')):
        f=os.path.basename(p); s=_read(f)
        if '</head>' in s and len(s)>4000 and f[:-5] not in ALIAS: full[f[:-5]]=s
    parent={}
    def find(x):
        while parent.setdefault(x,x)!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for k,s in full.items():
        for u in re.findall(r'<link rel="alternate" hreflang="[^"]+" href="https://www\.sacoma\.es/([a-z0-9-]+)\.html"',s):
            if u in full: parent[find(k)]=find(u)
    grupos=collections.defaultdict(list)
    for k in full: grupos[find(k)].append(k)
    FILES={}; PAGES={}; NUEVAS=[]; EXIST=[]
    for g in grupos.values():
        # idioma de cada archivo por su etiqueta <html lang>
        porlang={}
        for k in g:
            m=re.search(r'<html[^>]*lang="(\w\w)',full[k]); porlang[(m.group(1) if m else 'es')]=k
        if len(porlang)<3 and len(g)==1: porlang={'es':g[0]}
        es=porlang.get('es'); key=es or sorted(g)[0]
        if key in EXISTENTES:
            _id,pe,pn,pd=EXISTENTES[key]; rutas=(pe or '/',pn,pd); EXIST.append((key,_id))
        else:
            sl={l:_slug(porlang.get(l) or key) for l in LANGS}
            rutas=tuple(PREFIX[l]+'/'+sl[l] for l in LANGS); NUEVAS.append((key,sl))
        PAGES[key]=rutas
        for i,l in enumerate(LANGS):
            if porlang.get(l): FILES[porlang[l]]=(key,i)
    # alias: apuntan a la pagina destino (+ ancla)
    for a,(dst,anc) in ALIAS.items():
        if dst in FILES: FILES[a]=(FILES[dst][0],FILES[dst][1],anc)
    for k,urls in EXTERNAS.items():
        PAGES[k]=urls; NUEVAS[:]=[x for x in NUEVAS if x[0]!=k]
    return FILES,PAGES,NUEVAS,EXIST
FILES,PAGES,NUEVAS,EXIST=cargar()
if __name__=='__main__':
    print('grupos',len(PAGES),'existentes',len(EXIST),'nuevas',len(NUEVAS))
    for k,sl in NUEVAS: print(' NUEVA',k,sl)
