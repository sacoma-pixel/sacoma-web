#!/usr/bin/env python3
"""Genera docs/sch-menu.html, sch-list.html, sch-detail.html (capas que se cargan sobre los listados y fichas dinamicas de eGO)
y los cargadores docs/loaders/_listado.txt, _ficha.txt, _noticia-detalle.txt.
Uso: python3 tools/build_overlays.py --base https://sacoma-pixel.github.io/sacoma-web [--off]"""
import os,re,sys,json,hashlib,argparse
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build_embed as be, mapa
a=argparse.ArgumentParser();a.add_argument('--base',required=True);a.add_argument('--off',action='store_true');n=a.parse_args()
BASE=n.base.rstrip('/'); DOCS=os.path.join(be.ROOT,'docs'); os.makedirs(DOCS+'/loaders',exist_ok=True)
def native(name,lang):
    k=mapa.FILES.get(name)
    if not k: return None
    r=mapa.PAGES[k[0]][k[1]]
    if r.startswith('http'): return r
    return r.lstrip('/')
out={}
for f in ('sch-menu.html','sch-list.html','sch-detail.html'):
    doc,un=be.build(f,inline=False)
    if f=='sch-menu.html':
        def rep(m):
            nm=m.group(1); r=native(nm,0)
            return '"%s"'%r if r is not None else m.group(0)
        doc=re.sub(r'"([a-z0-9-]+)\.html"',rep,doc)
    doc=re.sub(r'https://www\.sacoma\.es/([A-Za-z0-9_-]+\.webp)',BASE+r'/img/\1',doc)
    out[f]=doc
    open(os.path.join(DOCS,f),'w',encoding='utf-8').write('<!--off-->\n' if n.off else doc)
    h=hashlib.md5(doc.encode()).hexdigest()[:8]; out[f+'#']=h
    left=[x for x in re.findall(r'"([a-z0-9-]+-sacoma)\.html"',doc)]
    print(f,len(doc)//1024,'KB','v='+h,'| nombres sin traducir:',left[:5])
PRE='<style id="sx-pre">html{background:#fff}html.sx-js body{opacity:0!important}html:not(.sx-js) body{opacity:0;animation:sxa 0s linear 3s forwards}@keyframes sxa{to{opacity:1}}</style><style id="sx-pre2">body:not(.sl-on):not(.sd-on) #siteSections>.siteSection:not(.header):has(.PropertyBasicList,.DevelopmentBasicPanel,.PropertyBasicDetail,.DevelopmentBasicDetail){visibility:hidden}html:not(.sx-js) body:not(.sl-on):not(.sd-on) #siteSections>.siteSection:not(.header):has(.PropertyBasicList,.DevelopmentBasicPanel,.PropertyBasicDetail,.DevelopmentBasicDetail){animation:sxb 0s linear 3s forwards}@keyframes sxb{to{visibility:visible}}</style><style id="sx-foot">html.sx-js #siteSections>.siteSection:has(footer),html.sx-js #siteSections>.CopyrightSection{display:none!important}html:not(.sx-js) #siteSections>.siteSection:has(footer),html:not(.sx-js) #siteSections>.CopyrightSection{display:none;animation:sxc 0s linear 3s forwards}@keyframes sxc{to{display:block}}</style><style id="sch-pre">#p1152870110610212{visibility:hidden}html:not(.sx-js) #p1152870110610212{animation:sxd 0s linear 3s forwards}@keyframes sxd{to{visibility:visible}}</style>'
PRE_L='<style id="sl-pre">#siteSections>.siteSection:not(.header):has(~ .siteSection .PropertyBasicList),#siteSections>.siteSection:not(.header):has(~ .siteSection .DevelopmentBasicPanel){visibility:hidden}html:not(.sx-js) #siteSections>.siteSection:not(.header):has(~ .siteSection .PropertyBasicList),html:not(.sx-js) #siteSections>.siteSection:not(.header):has(~ .siteSection .DevelopmentBasicPanel){animation:sxe 0s linear 3s forwards}@keyframes sxe{to{visibility:visible}}</style>'
JS=('<script>(function(){document.documentElement.classList.add("sx-js");var iv,B="%s";function rm(id){var p=document.getElementById(id);if(p&&p.parentNode)p.parentNode.removeChild(p)}'
 'function done(){clearInterval(iv);rm("sx-pre")}function fail(){["sx-pre","sx-pre2","sx-foot","sch-pre","sl-pre"].forEach(rm)}'
 'setTimeout(done,1500);setTimeout(function(){rm("sx-pre2")},5000);iv=setInterval(function(){if(document.querySelector(".sch"))done()},30);'
 'function load(u,ok,bad){var x=new XMLHttpRequest();x.open("GET",u,true);x.onload=function(){if(x.status!==200||x.responseText.indexOf("<!--off-->")===0)return bad&&bad();var t=document.createElement("div");t.innerHTML=x.responseText;'
 '[].slice.call(t.querySelectorAll("style,link")).forEach(function(s){document.head.appendChild(s)});[].slice.call(t.querySelectorAll("script")).forEach(function(s){var n=document.createElement("script");n.textContent=s.textContent;document.head.appendChild(n)});ok&&ok()};x.onerror=function(){bad&&bad()};x.send()}'
 'load(B+"/sch-menu.html?v=%s",function(){setTimeout(function(){rm("sch-pre")},50)},fail);'
 '%s})();</script>')
# interceptor de datos de eGO para los listados (agrupado por promocion + paginacion de sch-list.html):
# marca __slFull/__slCol, captura la respuesta XHR de v1/Properties (cadena JSON) y avisa con el evento 'slprops'.
# Respaldo: si a los 4,5 s no hay datos, fuerza a eGO a repetir la peticion (cambia el orden y lo devuelve).
HOOK=('<script>(function(){window.__slFull=1;window.__slCol=1;var o=XMLHttpRequest.prototype.open,s=XMLHttpRequest.prototype.send;'
 'XMLHttpRequest.prototype.open=function(m,u){this.__su=u;return o.apply(this,arguments)};'
 'XMLHttpRequest.prototype.send=function(){var x=this;x.addEventListener("load",function(){try{var u=x.__su||"";'
 'if(/v1\\/Properties\\?/.test(u)&&/[?&]restparams=/.test(u)&&!/[?&]partialurl=/.test(u)){var j=x.response;if(typeof j==="string")j=JSON.parse(j);'
 'if(j&&j.Properties){window.__slU=u;window.__slP=j;document.dispatchEvent(new Event("slprops"))}}}catch(e){}});return s.apply(this,arguments)};'
 'setTimeout(function(){if(window.__slP)return;var q=document.querySelector("select[name=srt]");if(!q)return;var c=q.value,a=[].slice.call(q.options).filter(function(t){return t.value!==c})[0];'
 'if(!a)return;q.value=a.value;q.dispatchEvent(new Event("change",{bubbles:true}));setTimeout(function(){q.value=c;q.dispatchEvent(new Event("change",{bubbles:true}))},900)},4500)})();</script>')
listado=(PRE+PRE_L)+HOOK+JS%(BASE,out['sch-menu.html#'],'load(B+"/sch-list.html?v=%s",function(){setTimeout(function(){rm("sl-pre")},50)},fail);'%out['sch-list.html#'])
ficha=PRE+JS%(BASE,out['sch-menu.html#'],'load(B+"/sch-detail.html?v=%s");'%out['sch-detail.html#'])
# detalle de noticia: id -> pagina nativa nueva
M={'27370':'noticia-profesionalidad-y-transparencia-en-las-transacciones-inmobiliarias','24272':'noticia-golpes-contra-la-ela-en-pula','24270':'noticia-gran-noticia','24251':'noticia-profesional-honesto-y-eficiente','24245':'noticia-arte-golf-y-una-habilidad-especial-para-las-propiedades-inmobiliarias','24183':'noticia-battle-of-stars-2023-torneo-de-golf-benefico-lucha-contra-la-ela','24244':'noticia-ibgolfcom-entrevista-rainer-alcon-ceo-inmobiliaria-sa-coma','24202':'noticia-altmann-reiner-inmobiliaria'}
MM={i:list(mapa.PAGES[k]) for i,k in M.items()}
noticia='<script>(function(){var M=%s,p=location.pathname.toLowerCase(),id=(p.match(/\\/(\\d+)\\/?$/)||[])[1],i=p.indexOf("/en-gb")===0?1:p.indexOf("/de-de")===0?2:0,N=["/noticias","/en-gb/news","/de-de/news"];location.replace(id&&M[id]?M[id][i]:N[i])})();</script>'%json.dumps(MM,separators=(',',':'))
for nm,txt in (('_listado',listado),('_ficha',ficha),('_noticia-detalle',noticia)):
    open(os.path.join(DOCS,'loaders',nm+'.txt'),'w',encoding='utf-8').write(txt+'\n'); print(nm,len(txt),'bytes')

# datos de "Inmuebles similares" (respaldo): tools/data/similares.json -> docs/similares.json
import shutil
shutil.copy(os.path.join(be.ROOT,"tools","data","similares.json"),os.path.join(DOCS,"similares.json")); print("similares.json copiado")
