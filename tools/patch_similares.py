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
 '#sdx .sd-on .sd-sim .favorite,#sdx .sd-on .sd-sim .compare{display:none!important}')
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
