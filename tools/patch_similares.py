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
 '#sdx .sd-on .sd-sim .propertyItem a.propertyItemWrap{padding:0!important;gap:0!important}')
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
