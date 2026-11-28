#!/usr/bin/env python3
"""Anade el boton/enlace 'Luxury' (idempotente) en:
 - menu y drawer de todas las paginas estaticas (Comprar > Luxury)
 - JSON de menu: sch-menu.html y copias en pula-golf-inversion*/vinyassa-palma*
 - tarjetas de categoria de inicio/comprar (home, inicio, startseite, buy/comprar/kaufen-mallorca)
 - botones de categoria de los listados (sch-list.html: tiles es/en/de + estilo)
Ejecutar despues de build_luxury.py y antes de stamp_versions.py."""
import glob,os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','subir-todo')
FILE={'es':'luxury-sacoma.html','en':'luxury-properties-sacoma.html','de':'luxus-immobilien-sacoma.html'}
URL={k:'https://www.sacoma.es/'+v for k,v in FILE.items()}
LABEL={'es':'Luxury','en':'Luxury','de':'Luxury'}
SKIP=('luxury-sacoma.html','luxury-properties-sacoma.html','luxus-immobilien-sacoma.html')
TILE_CSS=('<style id="lux-tile">.tile.lux{background:radial-gradient(120% 90% at 20% 110%,rgba(201,169,110,.35),transparent 55%),linear-gradient(160deg,#17171a,#050506);'
 'border:1px solid rgba(201,169,110,.55);display:grid;place-items:center}.tile.lux::after{display:none}'
 '.tile.lux::before{content:"";position:absolute;inset:10px;border:1px solid rgba(201,169,110,.28);pointer-events:none}'
 '.tile.lux span{position:static;display:flex;flex-direction:column;align-items:center;gap:6px;font-family:"Cormorant Garamond",Georgia,serif;font-weight:500;font-size:26px;letter-spacing:.22em;text-transform:uppercase;color:#ead9b0;text-align:center}'
 '.tile.lux span i{font:600 10.5px Montserrat,Verdana,sans-serif;letter-spacing:.24em;color:#c9a96e}'
 '@media (max-width:700px){.tile.lux span{font-size:19px!important;flex-direction:column!important;align-items:center!important}}</style>')

def lang_of(s):
    m=re.search(r'<html lang="(\w+)"',s); return m.group(1) if m else 'es'

def patch_html_menu(s,lang):
    if 'class="lux"' in s: return s
    a='<li><a class="lux" href="%s">%s</a></li>'%(URL[lang],LABEL[lang])
    return re.sub(r'(<li><a href="https://www\.sacoma\.es/[^"]*golf/\?lbl=35032847">[^<]*</a></li>)',lambda m:m.group(1)+a,s)

def patch_json_menu(s):
    def rep(m):
        pre=m.group(1); lang={'':'es','en-gb/':'en','de-de/':'de'}[pre]
        return m.group(0)+', ["%s", "%s"]'%(FILE[lang],LABEL[lang])
    # idempotente: solo si no hay ya la entrada luxury justo despues
    out=[];last=0
    for m in re.finditer(r'\["((?:en-gb/|de-de/)?)golf/\?lbl=35032847", "[^"]*"\]',s):
        if s[m.end():m.end()+30].lstrip(', ').startswith('["lux'): continue
        out.append(s[last:m.start()]); out.append(rep(m)); last=m.end()
    out.append(s[last:]); return ''.join(out)

def patch_tiles(s,lang):
    if 'tile lux' in s: return s
    m=re.search(r'<a class="tile reveal" href="https://www\.sacoma\.es/[^"]*golf/\?lbl=35032847">.*?</a>',s,re.S)
    if not m: return s
    ver=re.search(r'<i>([^<]*)</i>',m.group(0)); ver=ver.group(1) if ver else 'Ver →'
    tile='<a class="tile lux reveal" href="%s"><span>%s<i>%s</i></span></a>'%(URL[lang],LABEL[lang],ver)
    s=s[:m.end()]+tile+s[m.end():]
    return s.replace('</head>',TILE_CSS+'</head>',1)

def patch_sch_list(s):
    if '"lux"' in s: return s
    # 1) tiles es/en/de: despues del tile de golf
    for lang,pat in (('es','https://www.sacoma.es/golf/'),('en','https://www.sacoma.es/en-gb/golf/'),('de','https://www.sacoma.es/de-de/golf/')):
        m=re.search(r'\["'+re.escape(pat)+r'\?lbl=35032847", "[^"]*", "[^"]*"\]',s)
        assert m,('tile golf',lang)
        s=s[:m.end()]+', ["%s", "lux", "%s"]'%(URL[lang],LABEL[lang])+s[m.end():]
    # 2) render: imagen 'lux' => fondo propio
    old="""'<a class="ti'+(x[0].indexOf('licenciaturistica')>-1?' etv':'')+(isCur(x[0])?' cur':'')+'" href="'+x[0]+'" title="'+x[2]+'" aria-label="'+x[2]+'"><img src="'+x[1]+'" alt="" loading="lazy"><span>'+x[2]+'</span></a>'"""
    new="""'<a class="ti'+(x[0].indexOf('licenciaturistica')>-1?' etv':'')+(x[1]==='lux'?' lux':'')+(isCur(x[0])?' cur':'')+'" href="'+x[0]+'" title="'+x[2]+'" aria-label="'+x[2]+'">'+(x[1]==='lux'?'':'<img src="'+x[1]+'" alt="" loading="lazy">')+'<span>'+x[2]+'</span></a>'"""
    assert old in s,'render tile'
    s=s.replace(old,new,1)
    # 3) CSS
    css=(' .slt .ti.lux{background:radial-gradient(120% 90% at 20% 110%,rgba(201,169,110,.35),transparent 55%),linear-gradient(160deg,#17171a,#050506);border:1px solid rgba(201,169,110,.55);display:grid;place-items:center}'
         ' .slt .ti.lux::after{display:none} .slt .ti.lux::before{content:"";position:absolute;inset:8px;border:1px solid rgba(201,169,110,.28);pointer-events:none}'
         ' .slt .ti.lux span{position:static;font-family:"Cormorant Garamond",Georgia,serif;font-weight:500;font-size:22px;letter-spacing:.22em;text-transform:uppercase;color:#ead9b0;text-align:center}'
         ' .slt .ti.lux.cur{outline-color:#c9a96e}')
    k='.slt .ti.all span{position:static;font-size:15px}'
    assert k in s,'css anchor'
    s=s.replace(k,k+css,1)
    return s

def main():
    ch=[]
    for f in sorted(glob.glob(os.path.join(D,'*.html'))):
        n=os.path.basename(f)
        if n in SKIP: continue
        s=open(f,encoding='utf-8').read(); o=s
        if n=='sch-list.html': s=patch_sch_list(s)
        elif n=='sch-menu.html': s=patch_json_menu(s)
        else:
            if '</head>' not in s: continue
            lg=lang_of(s)
            s=patch_html_menu(s,lg); s=patch_json_menu(s); s=patch_tiles(s,lg)
        if s!=o:
            open(f,'w',encoding='utf-8').write(s); ch.append(n)
    print(len(ch),'archivos modificados'); print(' '.join(ch))
if __name__=='__main__': main()
