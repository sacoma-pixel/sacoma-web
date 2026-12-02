#!/usr/bin/env python3
"""'Inmuebles similares' de las fichas: mismas tarjetas que el listado (rejilla, tipografia, bordes, precio, iconos).
Toma las reglas .sl-feat de sch-list.html (que estilan el mismo marcado de eGO) y las aplica a .sd-sim en sch-detail.html. Idempotente."""
import os,re
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
sl=open(os.path.join(R,'sch-list.html'),encoding='utf-8').read()
css=max(re.findall(r'<style[^>]*>(.*?)</style>',sl,re.S),key=len)
rules=re.findall(r'(?:@media[^{]*\{(?:[^{}]*\{[^}]*\})+\}|[^{}]+\{[^}]*\})',css)
fe=[r.strip() for r in rules if '.sl-feat' in r and '.sl-dev' not in r]
fe=[(r+'}'*(r.count('{')-r.count('}'))) if r.startswith('@media') else r for r in fe]
txt='\n'.join(fe).replace('#slx .sl-on .sl-feat','#sdx .sd-on .sd-sim').replace('.sl-feat','.sd-sim')
extra=('#sdx .sd-on .sd-sim .panelContainer>.InnerElement .field{text-align:center!important}'
 '#sdx .sd-on .sd-sim .panelContainer>.InnerElement{text-align:center!important;margin-bottom:8px!important}'
 '#sdx .sd-on .sd-sim .sliderWrap{padding:10px 0 4px!important}'
 '#sdx .sd-on .sd-sim a.propertyItemWrap>.imgWrapper{position:relative!important;overflow:hidden!important;width:100%!important;height:auto!important;aspect-ratio:4/3!important;margin:0!important;padding:0!important;flex:none!important}'
 '#sdx .sd-on .sd-sim a.propertyItemWrap>.imgWrapper>.imgwrap{position:absolute!important;inset:0!important;width:100%!important;height:100%!important}'
 '#sdx .sd-on .sd-sim a.propertyItemWrap>.imgWrapper img.propertyImage{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;object-fit:cover!important}'
 '#sdx .sd-on .sd-sim a.propertyItemWrap>.propertyInfo{padding:18px 20px 20px!important}'
 '#sdx .sd-on .sd-sim .propertyItem a.propertyItemWrap{padding:0!important;gap:0!important}'
 '#sdx .sd-on .sd-sim .favorite,#sdx .sd-on .sd-sim .compare{display:none!important}'
 '#sdx .sd-on .sd-sim .propertyBusiness,#sdx .sd-on .sd-sim .sl-more{display:none!important}'
 '#sdx .sd-on .sd-sim .sliderWrap>.propertyItem:nth-child(n+4){display:none!important}'
 '#sdx .sd-on .sd-sim .sliderWrap{align-items:stretch!important}#sdx .sd-on .sd-sim .sliderWrap>.propertyItem:not(:nth-child(n+4)){display:flex!important}#sdx .sd-on .sd-sim .sliderWrap>.propertyItem>.elementBorder{flex:1 1 auto!important;height:auto!important;min-width:0}'
 '#sdx .sd-on .sd-sim .sd-st{position:absolute;z-index:2;color:#fff;font:600 12px/1 Montserrat,Verdana,sans-serif;letter-spacing:.06em;text-transform:uppercase;background:linear-gradient(90deg,#ddb75a,#ffdf82);pointer-events:none}'
 '#sdx .sd-on .sd-sim .sd-st-b{left:0;bottom:0;padding:9px 16px}'
 '#sdx .sd-on .sd-sim .sd-st-d{left:-34px;top:20px;width:150px;padding:7px 0;text-align:center;transform:rotate(-45deg)}')
BLOCK='/* similar-as-list */\n'+txt+'\n'+extra+'\n/* /similar-as-list */\n'
f=os.path.join(R,'sch-detail.html'); s=open(f,encoding='utf-8').read(); o=s
if '/* similar-as-list */' in s:
    s=re.sub(r'/\* similar-as-list \*/.*?/\* /similar-as-list \*/\n',lambda m:BLOCK,s,count=1,flags=re.S)
else:
    k='/* old footer + new bottom */'
    assert k in s
    s=s.replace(k,BLOCK+k,1)
if s!=o: open(f,'w',encoding='utf-8').write(s); print('sch-detail actualizado',len(fe),'reglas')
else: print('sin cambios')

# --- relleno de la foto: las miniaturas de eGO traen franjas blancas arriba/abajo (foto 16:9 en caja 4:3); se detectan y se recortan ---
JS=('function simFill(){[].forEach.call(document.querySelectorAll(".sd-sim img.propertyImage"),function(im){if(im.__sf||!im.complete||!im.naturalWidth)return;var u=im.currentSrc||im.src;if(!u||u.indexOf("nopic")>-1)return;im.__sf=1;var t=new Image();t.crossOrigin="anonymous";'
 't.onload=function(){try{var W=128,H=96,c=document.createElement("canvas");c.width=W;c.height=H;var x=c.getContext("2d");x.drawImage(t,0,0,W,H);var d=x.getImageData(0,0,W,H).data;'
 'function wh(i){return d[i]>=246&&d[i+1]>=246&&d[i+2]>=246}function rw(y){for(var a=0;a<W;a++)if(!wh((y*W+a)*4))return false;return true}function cl(a){for(var y=0;y<H;y++)if(!wh((y*W+a)*4))return false;return true}'
 'var tb=0;while(tb<H/2&&rw(tb))tb++;var bb=0;while(bb<H/2&&rw(H-1-bb))bb++;var lb=0;while(lb<W/2&&cl(lb))lb++;var rb=0;while(rb<W/2&&cl(W-1-rb))rb++;'
 'if(tb+bb<H*.06&&lb+rb<W*.06)return;var cw=W-lb-rb,ch=H-tb-bb;if(cw<W*.3||ch<H*.3)return;var s=Math.max(W/cw,H/ch),cx=lb+cw/2,cy=tb+ch/2;'
 'im.style.transformOrigin="50% 50%";im.style.transform="scale("+s.toFixed(4)+") translate("+((W/2-cx)/W*100).toFixed(2)+"%,"+((H/2-cy)/H*100).toFixed(2)+"%)"}catch(e){}};t.src=u})}'
 'simFill();[600,1500,3000,6000].forEach(function(ms){setTimeout(simFill,ms)});document.addEventListener("load",simFill,true);')
f=os.path.join(R,'sch-detail.html'); s2=open(f,encoding='utf-8').read(); o2=s2
K='simT();setTimeout(simT,1500);setTimeout(simT,4000);'
if 'function simFill' not in s2:
    assert K in s2
    s2=s2.replace(K,K+JS,1)
if s2!=o2: open(f,'w',encoding='utf-8').write(s2); print('simFill anadido')

# --- respaldo: si eGO no trae inmuebles similares, se eligen aqui desde similares.json (municipio, tipo, precio, habitaciones) ---
# Los datos van en docs/similares.json (tools/data/LEEME.md). Se descartan los inmuebles que ya no estan en el sitemap vivo.
JS_FB=('function simData(){return window.__simD||(window.__simD=fetch("https://sacoma-pixel.github.io/sacoma-web/similares.json").then(function(r){return r.json()}))}'
 'function simLive(){return window.__simL||(window.__simL=fetch("/sitemap-es-es.xml",{cache:"no-store"}).then(function(r){return r.text()}).then(function(t){var s={},m,re=/\\/(\\d+)<\\/loc>/g;while(m=re.exec(t))s[m[1]]=1;return Object.keys(s).length>20?s:null}).catch(function(){return null}))}'
 'function simEsc(x){return String(x==null?"":x).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;")}'
 'function simCard(p,t,pre){var u=pre+t[0],st=(t[7]||"").split("|").filter(Boolean),ex="",bar="";st.forEach(function(x){if(/EXCLUS/i.test(x))ex=x;else if(!bar)bar=x});'
 'var li=function(c,ic,v,u2){return v?\'<li class="detailItem \'+c+\'"><i class="egoiconfont \'+ic+\'"></i><span class="value">\'+simEsc(v)+(u2?\' <span style="font-size:10px">m\\u00b2</span>\':"")+"</span></li>":""};'
 'return \'<div class="propertyItem InnerElement"><div class="elementBorder BoxStyle"><div class="elementContainer ContainerStyle"><a class="propertyItemWrap propertyItemInner interactive" href="\'+simEsc(u)+\'" title="\'+simEsc(t[1])+\'"><div class="imgWrapper stickerMarkerPoint"><div class="imgwrap"><img class="propertyImage" loading="lazy" alt="\'+simEsc(t[1])+\'" src="https://images.egorealestate.com/Z512x384/\'+simEsc(p[2])+\'"></div>\'+(ex?\'<div class="sd-st sd-st-d">\'+simEsc(ex)+"</div>":"")+(bar?\'<div class="sd-st sd-st-b">\'+simEsc(bar)+"</div>":"")+"</div>"'
 '+\'<div class="propertyInfo"><div class="propertyReference"><span>Ref.</span> \'+simEsc(p[1])+\'</div><h2 class="propertyTitle"><span class="box-title">\'+simEsc(t[1])+\'</span><span class="box-natTIP"><span class="box-nat">\'+simEsc(t[2])+\'</span><span class="box-tip">\'+simEsc(t[3])+"</span></span></h2>"'
 '+\'<h3 class="propertyLocation"><span class="loc-level-3">\'+simEsc(t[4])+\'</span><span class="loc-level-4"><span class="loc-level-sep"> &gt; </span>\'+simEsc(t[5])+"</span></h3>"'
 '+\'<div class="salesInfo"><div class="propertyPrice">\'+simEsc(t[6])+\'</div></div><div class="icons"><ul class="detailWrapper">\'+li("ROOMS","egoiconfont-quartos",p[3])+li("BATHS","egoiconfont-chuveiro",p[4])+li("GARAGE","egoiconfont-garage1",p[5])+li("AREA","egoiconfont-area_imovel_new",p[6],1)+li("grossarea","egoiconfont-pe_direito",p[7],1)+li("area-only-land","egoiconfont-field",p[8],1)+"</ul></div></div></a></div></div></div>"}'
 'function simFix(){var sec=document.querySelector(".sd-sim");if(!sec)return;var pc=sec.querySelector(".panelContainer"),wrap=pc&&pc.querySelector(".sliderWrap");if(!wrap||!wrap.children.length)return;var q=pc.parentElement;while(q&&q!==document.body){q.style.setProperty("height","auto","important");q.style.setProperty("min-height","0","important");if(getComputedStyle(q).overflow==="hidden")q.style.setProperty("overflow","visible","important");if(q===sec)break;if(!q.classList.contains("sectionBody")){["width","max-width"].forEach(function(k){q.style.setProperty(k,"100%","important")});["margin-left","margin-right","left"].forEach(function(k){q.style.setProperty(k,"0","important")});q.style.setProperty("transform","none","important")}q=q.parentElement}wrap.style.setProperty("max-width","1180px","important");wrap.style.setProperty("margin","0 auto","important");wrap.style.setProperty("box-sizing","border-box","important");wrap.style.setProperty("padding","10px clamp(16px,4vw,40px) 4px","important")}'
 'function simRender(sec,pc,id,D,L){var lang=location.pathname.toLowerCase().indexOf("/en-gb")===0?"en":location.pathname.toLowerCase().indexOf("/de-de")===0?"de":"es",pre={es:"/inmueble/",en:"/en-gb/property/",de:"/de-de/immobilie/"}[lang],T=D[lang]||D.es,P=D.p;'
 'var me=null;P.forEach(function(o){if(String(o[0])===id)me=o});var pm=me?me[15]:0;'
 'var ex={};[].forEach.call(pc.querySelectorAll("a.propertyItemWrap"),function(a){var m=(a.getAttribute("href")||"").match(/(\\d+)\\/?$/);if(m)ex[m[1]]=1});ex[id]=1;var need=3-pc.querySelectorAll(".propertyItem").length;if(need<=0)return;'
 'var C=P.filter(function(o){return !ex[o[0]]&&T[o[0]]&&(!L||L[o[0]])}).map(function(o){var s=0;if(me){if(o[9]&&o[9]===me[9])s+=3;if(o[10]&&o[10]===me[10])s+=2;if(o[11]&&o[11]===me[11])s+=1;if(o[12]===me[12])s+=4;if(o[13]===me[13])s+=1;if(pm&&o[15])s+=Math.max(0,3-Math.abs(Math.log(o[15]/pm))*4);s-=Math.abs((o[16]||0)-(me[16]||0))*.3}return {o:o,s:s}}).sort(function(a,b){return b.s-a.s});'
 'var h="",n=0,dev={};for(var i=0;i<C.length&&n<need;i++){var o=C[i].o;if(o[14]){if(dev[o[14]])continue;dev[o[14]]=1}h+=simCard(o,T[o[0]],pre);n++}if(!n)return;'
 'var wrap=pc.querySelector(".sliderWrap");if(wrap){wrap.insertAdjacentHTML("beforeend",h)}else{wrap=document.createElement("div");wrap.className="sliderWrap";wrap.innerHTML=h;[].forEach.call(pc.querySelectorAll(".shop-empty-list,.storeLoading"),function(x){x.style.display="none"});pc.appendChild(wrap)}'
 'simFix();'
 'simFill();[400,1500,3500].forEach(function(ms){setTimeout(simFill,ms)})}'
 'function simFb(){var sec=document.querySelector(".sd-sim");if(!sec||sec.__fb)return;var pc=sec.querySelector(".panelContainer");if(!pc||pc.querySelectorAll(".propertyItem").length>=3)return;var m=location.pathname.match(/\\/(\\d+)\\/?$/);if(!m)return;sec.__fb=1;'
 'Promise.all([simData(),simLive()]).then(function(r){if(pc.querySelectorAll(".propertyItem").length<3)simRender(sec,pc,m[1],r[0],r[1])}).catch(function(){})}'
 'simData();simLive();[1800,4200].forEach(function(ms){setTimeout(function(){var s2=document.querySelector(".sd-sim");if(s2)s2.__fb=0;simFb()},ms)});[500,1200,2500,5000,9000].forEach(function(ms){setTimeout(simFix,ms)});window.addEventListener("resize",function(){setTimeout(simFix,150)});/*simFb-end*/')
f=os.path.join(R,'sch-detail.html'); s3=open(f,encoding='utf-8').read(); o3=s3
import re as _re
K2='document.addEventListener("load",simFill,true);'
if 'function simRender' in s3:
    s3=_re.sub(r'function simData\(\).*?(?:/\*simFb-end\*/|setTimeout\(simFb,ms\)\}\);)|function simRender.*?\[3500,7000\]\.forEach\(function\(ms\)\{setTimeout\(simFb,ms\)\}\);',lambda m:JS_FB,s3,count=1,flags=_re.S)
else:
    assert K2 in s3
    s3=s3.replace(K2,K2+JS_FB,1)
if s3!=o3: open(f,'w',encoding='utf-8').write(s3); print('respaldo similares (json) actualizado')
