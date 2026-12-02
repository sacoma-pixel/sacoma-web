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
 '#sdx .sd-on .sd-sim .sliderWrap>.propertyItem:nth-child(n+4){display:none!important}')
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

# --- respaldo: si eGO no trae inmuebles similares para una ficha, se eligen aqui (mismo municipio/tipo/precio) a partir del listado vivo ---
JS_FB=('function simRender(sec,pc,id,P,doc){var me=null;P.forEach(function(o){if(String(o.ID)===id)me=o});function pr(o){try{return o.PropertyBusiness[0].Prices[0].PriceValue||0}catch(e){return 0}}'
 'var pm=me?pr(me):0,C=P.filter(function(o){return String(o.ID)!==id}).map(function(o){var s=0;if(me){if(o.MunicipalityID&&o.MunicipalityID===me.MunicipalityID)s+=3;if(o.ParishID&&o.ParishID===me.ParishID)s+=2;if(o.ZoneID&&o.ZoneID===me.ZoneID)s+=1;if(o.MasterTypeID===me.MasterTypeID)s+=4;if(o.TypeID===me.TypeID)s+=1;var q=pr(o);if(pm&&q)s+=Math.max(0,3-Math.abs(Math.log(q/pm))*4);s-=Math.abs((o.Rooms||0)-(me.Rooms||0))*.3}return {o:o,s:s}}).sort(function(a,b){return b.s-a.s});'
 'var pick=[],dev={};for(var i=0;i<C.length&&pick.length<3;i++){var d=C[i].o.DevelopmentID;if(d){if(dev[d])continue;dev[d]=1}pick.push(String(C[i].o.ID))}'
 'var its=doc.querySelectorAll(".propertyItem"),wrap=document.createElement("div");wrap.className="sliderWrap";'
 'pick.forEach(function(k){for(var j=0;j<its.length;j++){var a=its[j].querySelector(\'a[href*="/inmueble/"],a[href*="/property/"],a[href*="/immobilie/"]\');if(a&&(a.getAttribute("href").match(/(\\d+)\\/?$/)||[])[1]===k){var c=document.importNode(its[j],true);c.classList.remove("sl-hid","sl-off");[].forEach.call(c.querySelectorAll(".sl-more"),function(x){x.remove()});'
 '[].forEach.call(c.querySelectorAll("img"),function(im){var u=im.getAttribute("src")||im.getAttribute("data-sl-s")||im.getAttribute("data-imgthumb");if(u)im.setAttribute("src",u);im.removeAttribute("data-sl-s")});wrap.appendChild(c);break}}});'
 'if(!wrap.children.length)return;[].forEach.call(pc.querySelectorAll(".shop-empty-list,.storeLoading"),function(x){x.style.display="none"});pc.appendChild(wrap);var q=pc.parentElement;while(q&&q!==document.body){q.style.setProperty("height","auto","important");q.style.setProperty("min-height","0","important");if(getComputedStyle(q).overflow==="hidden")q.style.setProperty("overflow","visible","important");if(q===sec)break;q=q.parentElement}simFill();[400,1500,3500].forEach(function(ms){setTimeout(simFill,ms)})}'
 'function simFb(){var sec=document.querySelector(".sd-sim");if(!sec||sec.__fb)return;var pc=sec.querySelector(".panelContainer");if(!pc||pc.querySelector(".propertyItem"))return;var m=location.pathname.match(/\\/(\\d+)\\/?$/);if(!m)return;sec.__fb=1;var id=m[1],p=location.pathname.toLowerCase(),L=p.indexOf("/en-gb")===0?"/en-gb/properties":p.indexOf("/de-de")===0?"/de-de/immobilien":"/inmuebles";'
 'var f=document.createElement("iframe");f.src=L;f.setAttribute("aria-hidden","true");f.tabIndex=-1;f.style.cssText="position:absolute;left:-10000px;top:0;width:1200px;height:800px;border:0;visibility:hidden";document.body.appendChild(f);var n=0,iv=setInterval(function(){n++;var w=null;try{w=f.contentWindow}catch(e){}'
 'if(n>60||!w){clearInterval(iv);f.remove();return}if(!w.__slP||!w.__slP.Properties||!f.contentDocument||f.contentDocument.querySelectorAll(".propertyItem").length<5)return;clearInterval(iv);try{if(!pc.querySelector(".propertyItem"))simRender(sec,pc,id,w.__slP.Properties,f.contentDocument)}catch(e){}f.remove()},500)}'
 '[3500,7000].forEach(function(ms){setTimeout(simFb,ms)});')
f=os.path.join(R,'sch-detail.html'); s3=open(f,encoding='utf-8').read(); o3=s3
K2='document.addEventListener("load",simFill,true);'
import re as _re
if 'function simFb' in s3:
    s3=_re.sub(r'function simRender.*?\[3500,7000\]\.forEach\(function\(ms\)\{setTimeout\(simFb,ms\)\}\);',lambda m:JS_FB,s3,count=1,flags=_re.S)
else:
    assert K2 in s3
    s3=s3.replace(K2,K2+JS_FB,1)
if s3!=o3: open(f,'w',encoding='utf-8').write(s3); print('respaldo similares anadido')
