#!/usr/bin/env python3
"""Boton 'Luxury' (idempotente): enlaza al listado nativo filtrado por la etiqueta LUXURY de eGO (id 35115104).
 - menu Comprar (despues de Golf) en todas las paginas de site/ y en el JSON de sch-menu.html
 - tarjeta de categoria con foto de diamante en inicio/comprar (3 idiomas)
 - boton de categoria y cabecera propia en los listados (sch-list.html)
Ejecutar despues de editar site/ y antes de build_pages.py / build_overlays.py."""
import glob,os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
LBL='35115104'
URL={'es':'https://www.sacoma.es/inmuebles?lbl='+LBL,'en':'https://www.sacoma.es/en-gb/properties?lbl='+LBL,'de':'https://www.sacoma.es/de-de/immobilien?lbl='+LBL}
PATH={'es':'inmuebles?lbl='+LBL,'en':'en-gb/properties?lbl='+LBL,'de':'de-de/immobilien?lbl='+LBL}
IMG='https://www.sacoma.es/luxury-diamante.webp'
TXT={'es':['Luxury','Villas, fincas y áticos de más de un millón de euros, seleccionados por nuestro equipo en Mallorca.'],
     'en':['Luxury','Villas, country estates and penthouses above one million euros, selected by our team in Mallorca.'],
     'de':['Luxury','Villen, Fincas und Penthäuser ab einer Million Euro, von unserem Team auf Mallorca ausgewählt.']}
GOLF=r'https://www\.sacoma\.es/(?:en-gb/|de-de/)?golf/\?lbl=35032847'
def lang_of(s):
    m=re.search(r'<html lang="(\w+)"',s); return m.group(1) if m else 'es'
def patch_menu(s,lang):
    if 'lbl='+LBL in s: return s
    a='<li><a href="%s">Luxury</a></li>'%URL[lang]
    return re.sub(r'(<li><a href="'+GOLF+r'">[^<]*</a></li>)',lambda m:m.group(1)+a,s)
def patch_json(s):
    out=[];last=0
    for m in re.finditer(r'\["((?:en-gb/|de-de/)?)golf/\?lbl=35032847", "[^"]*"\]',s):
        if LBL in s[m.end():m.end()+60]: continue
        lang={'':'es','en-gb/':'en','de-de/':'de'}[m.group(1)]
        out.append(s[last:m.end()]); out.append(', ["%s", "Luxury"]'%PATH[lang]); last=m.end()
    out.append(s[last:]); return ''.join(out)
def patch_tiles(s,lang):
    if 'lbl='+LBL in s: return s
    m=re.search(r'<a class="tile reveal" href="'+GOLF+r'">.*?</a>',s,re.S)
    if not m: return s
    ver=re.search(r'<i>([^<]*)</i>',m.group(0)); ver=ver.group(1) if ver else 'Ver →'
    tile='<a class="tile reveal" href="%s"><img src="%s" alt="Luxury" loading="lazy"><span>Luxury<i>%s</i></span></a>'%(URL[lang],IMG,ver)
    return s[:m.end()]+tile+s[m.end():]
def patch_sch_list(s):
    if 'lbl='+LBL in s: return s
    for lang,pat in (('es','https://www.sacoma.es/golf/'),('en','https://www.sacoma.es/en-gb/golf/'),('de','https://www.sacoma.es/de-de/golf/')):
        m=re.search(r'\["'+re.escape(pat)+r'\?lbl=35032847", "[^"]*", "[^"]*"\]',s); assert m,('tile golf',lang)
        s=s[:m.end()]+', ["%s", "%s", "Luxury"]'%(URL[lang],IMG)+s[m.end():]
    # cabecera propia (titulo, texto, foto) para ?lbl=LUXURY
    import json
    cfg=', {"s": ["luxury"], "img": "%s", "es": %s, "en": %s, "de": %s}'%(IMG,json.dumps(TXT['es'],ensure_ascii=False),json.dumps(TXT['en'],ensure_ascii=False),json.dumps(TXT['de'],ensure_ascii=False))
    k='}],sg=p.replace(/^\\/(en-gb|de-de)/,"").split("/")[1]||"",ct=null;C.forEach(function(c){if(c.s.indexOf(sg)>=0)ct=c});'
    assert k in s,'ct'
    s=s.replace(k,'}'+cfg+k[1:].replace('C.forEach(function(c){if(c.s.indexOf(sg)>=0)ct=c});','C.forEach(function(c){if(c.s.indexOf(sg)>=0)ct=c});if(/[?&]lbl=%s/.test(location.search))C.forEach(function(c){if(c.s.indexOf("luxury")>=0)ct=c});'%LBL),1)
    # tarjeta actual: la de Luxury solo si hay ?lbl=LUXURY; las demas no cuando lo hay
    o='function isCur(h){var u='
    assert o in s,'isCur'
    s=s.replace(o,'function isCur(h){var lx=/[?&]lbl=%s/.test(location.search);if(h.indexOf("lbl=%s")>-1)return lx;if(lx)return false;var u='%(LBL,LBL),1)
    return s
def main():
    ch=[]
    for f in sorted(glob.glob(os.path.join(D,'*.html'))):
        n=os.path.basename(f); s=open(f,encoding='utf-8').read(); o=s
        if n=='sch-list.html': s=patch_sch_list(s)
        elif n=='sch-menu.html': s=patch_json(s)
        else:
            if '</head>' not in s: continue
            lg=lang_of(s); s=patch_menu(s,lg); s=patch_json(s); s=patch_tiles(s,lg)
        if s!=o: open(f,'w',encoding='utf-8').write(s); ch.append(n)
    print(len(ch),'archivos modificados')
if __name__=='__main__': main()
