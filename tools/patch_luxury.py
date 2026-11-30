#!/usr/bin/env python3
"""Boton 'Premium' (antes Luxury; idempotente): enlaza al listado nativo filtrado por la etiqueta LUXURY de eGO (id 35115104).
 - menu Comprar (despues de Golf) en todas las paginas de site/ y en el JSON de sch-menu.html
 - tarjeta de categoria con logo Premium en inicio/comprar (3 idiomas)
 - boton de categoria y cabecera propia en los listados (sch-list.html)
Ejecutar despues de editar site/ y antes de build_pages.py / build_overlays.py."""
import glob,os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
LBL='35115104'
URL={'es':'https://www.sacoma.es/inmuebles?lbl='+LBL,'en':'https://www.sacoma.es/en-gb/properties?lbl='+LBL,'de':'https://www.sacoma.es/de-de/immobilien?lbl='+LBL}
PATH={'es':'inmuebles?lbl='+LBL,'en':'en-gb/properties?lbl='+LBL,'de':'de-de/immobilien?lbl='+LBL}
IMG='https://www.sacoma.es/premium-tile.webp'
HERO='https://www.sacoma.es/premium-logo.webp'
NAME='Premium'
TXT={'es':['Premium','Villas, fincas y áticos Premium, seleccionados para ustedes.'],
     'en':['Premium','Premium villas, country estates and penthouses, selected for you.'],
     'de':['Premium','Premium-Villen, Fincas und Penthäuser, für Sie ausgewählt.']}
GOLF=r'https://www\.sacoma\.es/(?:en-gb/|de-de/)?golf/\?lbl=35032847'
def lang_of(s):
    m=re.search(r'<html lang="(\w+)"',s); return m.group(1) if m else 'es'
def patch_menu(s,lang):
    if '<li><a href="%s">'%URL[lang] in s: return s
    a='<li><a href="%s">%s</a></li>'%(URL[lang],NAME)
    return re.sub(r'(<li><a href="'+GOLF+r'">[^<]*</a></li>)',lambda m:m.group(1)+a,s)
def patch_json(s):
    out=[];last=0
    for m in re.finditer(r'\["((?:en-gb/|de-de/)?)golf/\?lbl=35032847", "[^"]*"\]',s):
        if LBL in s[m.end():m.end()+60]: continue
        lang={'':'es','en-gb/':'en','de-de/':'de'}[m.group(1)]
        out.append(s[last:m.end()]); out.append(', ["%s", "%s"]'%(PATH[lang],NAME)); last=m.end()
    out.append(s[last:]); return ''.join(out)
def patch_tiles(s,lang):
    if 'href="%s"><img src="%s"'%(URL[lang],IMG) in s or 'class="tile prm reveal" href="%s"'%URL[lang] in s: return s
    m=re.search(r'<a class="tile reveal" href="'+GOLF+r'">.*?</a>',s,re.S)
    if not m: return s
    ver=re.search(r'<i>([^<]*)</i>',m.group(0)); ver=ver.group(1) if ver else 'Ver →'
    tile='<a class="tile prm reveal" href="%s"><img src="%s" alt="%s" loading="lazy"><span>%s<i>%s</i></span></a>'%(URL[lang],IMG,NAME,NAME,ver)
    s=s[:m.end()]+tile+s[m.end():]
    return s
def patch_sch_list(s):
    if 'lbl='+LBL in s: return s
    for lang,pat in (('es','https://www.sacoma.es/golf/'),('en','https://www.sacoma.es/en-gb/golf/'),('de','https://www.sacoma.es/de-de/golf/')):
        m=re.search(r'\["'+re.escape(pat)+r'\?lbl=35032847", "[^"]*", "[^"]*"\]',s); assert m,('tile golf',lang)
        s=s[:m.end()]+', ["%s", "%s", "%s"]'%(URL[lang],IMG,NAME)+s[m.end():]
    # cabecera propia (titulo, texto, foto) para ?lbl=LUXURY
    import json
    cfg=', {"s": ["luxury"], "img": "%s", "es": %s, "en": %s, "de": %s}'%(HERO,json.dumps(TXT['es'],ensure_ascii=False),json.dumps(TXT['en'],ensure_ascii=False),json.dumps(TXT['de'],ensure_ascii=False))
    k='}],sg=p.replace(/^\\/(en-gb|de-de)/,"").split("/")[1]||"",ct=null;C.forEach(function(c){if(c.s.indexOf(sg)>=0)ct=c});'
    assert k in s,'ct'
    s=s.replace(k,'}'+cfg+k[1:].replace('C.forEach(function(c){if(c.s.indexOf(sg)>=0)ct=c});','C.forEach(function(c){if(c.s.indexOf(sg)>=0)ct=c});if(/[?&]lbl=%s/.test(location.search))C.forEach(function(c){if(c.s.indexOf("luxury")>=0)ct=c});'%LBL),1)
    # tarjeta actual: la de Luxury solo si hay ?lbl=LUXURY; las demas no cuando lo hay
    o='function isCur(h){var u='
    assert o in s,'isCur'
    s=s.replace(o,'function isCur(h){var lx=/[?&]lbl=%s/.test(location.search);if(h.indexOf("lbl=%s")>-1)return lx;if(lx)return false;var u='%(LBL,LBL),1)
    return s

SERIF='Montserrat,Verdana,sans-serif'
G='#b08d57'; GD='#8a6d3b'; BG='#e3dfd8'; LN='#e8dcc6'; INK='#2b2620'
THEME_CSS=('<style id="lux-theme">'
 '#slx body.sl-on.lux{--or:%(G)s;--ink:%(INK)s;--line:%(LN)s;--soft:#f5efe4;background:%(BG)s!important}'
 '#slx .sl-on.lux .sl-list{background:%(BG)s!important}'
 '.lux #sl-fx{display:none!important}'
 '.lux .sl-list .listContainer{display:flex!important;flex-direction:column}.lux .sl-list .listContainer>.propertyList{order:1}.lux .sl-list .listContainer>.advancedFilter{order:2;margin:48px 0 0!important}'
 '.lux .propertyItem .favorite,.lux .propertyItem .compare{display:none!important}'
 # cabecera
 '.lux .slh::after{background:none!important}'
 '.lux .slh .hero-title h1,.lux .slh h1{position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip:rect(0 0 0 0)!important;border:0!important;padding:0!important;margin:0!important}'
 '.lux .slh .cnt{background:rgba(255,255,255,.88)!important;border:1px solid %(G)s!important;color:%(INK)s!important}'
 '@media (max-width:700px){.lux .slh .w{position:static!important}.lux .slh .cnt{position:absolute!important;top:12px;left:14px;z-index:2}}'
 '.lux .slh .cnt b{color:%(GD)s!important}'
 '.lux .slcap .ld,.lux .slh .ld{font-family:%(SERIF)s!important;font-weight:300!important;font-size:clamp(17px,1.8vw,20px)!important;line-height:1.7!important;text-align:center!important;color:#5a4a30!important;max-width:760px!important;margin-left:auto!important;margin-right:auto!important}'
 '.lux .slt h2{font-family:%(SERIF)s!important;font-weight:500!important;letter-spacing:.14em;text-transform:uppercase;color:%(INK)s}'
 '.lux .slt .ti{border-radius:4px!important}'
 '.lux .slt .ti.cur{outline-color:%(G)s!important}'
 # buscador
 '#slx .sl-on.lux .sl-list .advancedFilter .WebForm>.elementBorder{border-radius:4px!important;border-color:%(LN)s!important;box-shadow:0 24px 50px -40px rgba(80,60,20,.3)!important}'
 '#slx .sl-on.lux .sl-list .advancedFilter .sl-lab{color:%(GD)s!important;background:#fff!important}'
 '#slx .sl-on.lux .sl-list .advancedFilter .inputWrapper,#slx .sl-on.lux .sl-list .advancedFilter .dSelectBtn,#slx .sl-on.lux .sl-list .advancedFilter select,#slx .sl-on.lux .sl-list .advancedFilter input[type=text],#slx .sl-on.lux .sl-list .advancedFilter input[type=number]{border-radius:3px!important;border-color:%(LN)s!important}'
 '#slx .sl-on.lux .sl-list .searchBtn>.elementBorder,#slx .sl-on.lux .sl-list .searchBtn>.elementColorBG{background:%(INK)s!important;border-radius:3px!important}'
 '#slx .sl-on.lux .sl-list .sl-count b{color:%(GD)s!important}'
 # fichas
 '#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyItem>.elementBorder{border-radius:4px!important;border:1px solid %(LN)s!important;background:#fff!important;box-shadow:0 26px 50px -40px rgba(80,60,20,.35)!important}'
 '#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyItem:hover>.elementBorder{border-color:%(G)s!important;box-shadow:0 30px 60px -38px rgba(80,60,20,.45)!important}'
 '#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyTitle,#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyTitle *{font-family:%(SERIF)s!important;font-weight:600!important;font-size:19px!important;line-height:1.3!important;color:%(INK)s!important}'
 '#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyPrice,#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyPrice *{font-family:%(SERIF)s!important;font-size:22px!important;font-weight:600!important;color:%(GD)s!important}'
 '#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyReference,#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyReference *,#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyLocation,#slx .sl-on.lux .sl-list .propertiesContainer:not(.mapView) .propertyLocation *{color:%(GD)s!important}'
 '#slx body.sl-col.lux .propertyItem .sl-more{background:#f5efe4!important;color:%(GD)s!important;border-radius:3px!important}'
 '#slx body.sl-col.lux .propertyItem .sl-more:hover{background:%(G)s!important;color:#fff!important}'
 # paginacion
 '.lux .sl-pg button{border-radius:3px;border-color:%(LN)s}'
 '.lux .sl-pg button.cur{background:%(G)s;border-color:%(G)s;color:#fff}'
 '.lux .sl-pg button:hover{border-color:%(G)s}'
 '.lux .sl-pg button.pb{border-color:%(INK)s}.lux .sl-pg button.pb:hover{background:%(INK)s;color:#fff}'
 '#slx .sl-on.lux .sl-list .paginationItem.selected{background:%(G)s!important;border-color:%(G)s!important}'
 # llamada final y pie
 '.lux .sl .cta-band{background:linear-gradient(135deg,#c9a96e,#8a6d3b)!important}'
 '.lux .sl .cta-band h2{font-family:%(SERIF)s!important;font-weight:500!important;letter-spacing:.06em}'
 '.lux .sl .twn .eyebrow,.lux .sl .eb{color:%(GD)s}'
 '.lux .sl .twn .tc a.cur{background:%(G)s;border-color:%(G)s}'
 '.lux .slt .ti.prm::after{display:none}.lux .slt .ti.prm span{display:none}.lux .slt .ti.prm{background:#f3eee3}.lux .slt .ti.prm img{object-fit:contain;transform:scale(1.7)}.lux .slt .ti.prm:hover img{transform:scale(1.75)}'
 '.lux #slh,.lux .sl#slh{background:%(BG)s!important}#slx:has(body.lux){background:%(BG)s!important}'
 'body.sl-wait.lux .propertyBasicList::after{border-top-color:%(G)s}'
 '</style>')%dict(G=G,GD=GD,LN=LN,INK=INK,BG=BG,SERIF=SERIF)
def patch_theme(s):
    import re as _re
    if 'id="lux-theme"' in s:
        return _re.sub(r'<style id="lux-theme">.*?</style>',lambda m:THEME_CSS,s,count=1,flags=_re.S)
    k='document.body.classList.add("sl-on");'
    assert k in s,'sl-on'
    s=s.replace(k,k+'if(/[?&]lbl=%s/.test(location.search))document.body.classList.add("lux");'%LBL,1)
    i=s.rfind('</style>'); assert i>0
    return s[:i+8]+THEME_CSS+s[i+8:]

PRM_CSS=('<style id="prm-tile">.tile.prm::after{display:none}.tile.prm span{font-size:0!important;justify-content:flex-end}'
 '.tile.prm{background:#f3eee3}.tile.prm img{object-fit:contain;transform:scale(1.45)}.tile.prm:hover img{transform:scale(1.5)}'
 '.tile.prm span i{font-size:13px!important;color:#8a6d3b}@media (max-width:700px){.tile.prm span i{font-size:12px!important}}</style>')
def migrate(s):
    s=s.replace('class="tile reveal" href="%s"'%URL['es'],'class="tile prm reveal" href="%s"'%URL['es']).replace('class="tile reveal" href="%s"'%URL['en'],'class="tile prm reveal" href="%s"'%URL['en']).replace('class="tile reveal" href="%s"'%URL['de'],'class="tile prm reveal" href="%s"'%URL['de'])
    if 'class="tile prm reveal"' in s:
        import re as _r
        if 'id="prm-tile"' in s: s=_r.sub(r'<style id="prm-tile">.*?</style>',lambda m:PRM_CSS,s,count=1,flags=_r.S)
        else: s=s.replace('</head>',PRM_CSS+'</head>',1)
    s=s.replace('lbl=35115104">Luxury</a>','lbl=35115104">Premium</a>')
    s=s.replace('lbl=35115104", "Luxury"]','lbl=35115104", "Premium"]')
    s=s.replace('alt="Luxury" loading="lazy"><span>Luxury<i>','alt="Premium" loading="lazy"><span>Premium<i>')
    s=s.replace('luxury-diamante.webp','premium-tile.webp')
    return s
def migrate_list(s):
    s=s.replace('Villas, fincas y áticos de más de un millón de euros, seleccionados por nuestro equipo en Mallorca.',TXT['es'][1]).replace('Villas, country estates and penthouses above one million euros, selected by our team in Mallorca.',TXT['en'][1]).replace('Villen, Fincas und Penthäuser ab einer Million Euro, von unserem Team auf Mallorca ausgewählt.',TXT['de'][1])
    o="(isCur(x[0])?' cur':'')+'\" href=\"'+x[0]+'\" title=\""
    if o in s and 'premium-tile\')>-1?\' prm' not in s:
        s=s.replace(o,"(x[1].indexOf('premium-tile')>-1?' prm':'')+"+o,1)
    s=s.replace('", "https://www.sacoma.es/luxury-diamante.webp", "Luxury"]','", "%s", "Premium"]'%IMG)
    s=s.replace('{"s": ["luxury"], "img": "https://www.sacoma.es/luxury-diamante.webp"','{"s": ["luxury"], "img": "%s"'%HERO)
    for l in ('Luxury',):
        s=s.replace('["Luxury", "Villas, fincas','["Premium", "Villas, fincas').replace('["Luxury", "Villas, country','["Premium", "Villas, country').replace('["Luxury", "Villen,','["Premium", "Villen,')
    return s
def main():
    ch=[]
    for f in sorted(glob.glob(os.path.join(D,'*.html'))):
        n=os.path.basename(f); s=open(f,encoding='utf-8').read(); o=s
        s=migrate_list(s) if n=='sch-list.html' else migrate(s)
        if n=='sch-list.html': s=patch_theme(patch_sch_list(s))
        elif n=='sch-menu.html': s=patch_json(s)
        else:
            if '</head>' not in s: continue
            lg=lang_of(s); s=patch_menu(s,lg); s=patch_json(s); s=patch_tiles(s,lg)
        if s!=o: open(f,'w',encoding='utf-8').write(s); ch.append(n)
    print(len(ch),'archivos modificados')
if __name__=='__main__': main()
