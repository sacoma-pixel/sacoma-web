#!/usr/bin/env python3
"""Testimonios de inicio/home/startseite en movil (<=640px): lista de 4 resenas por pagina apiladas (sin deslizamiento lateral),
con contador y flechas debajo; al cambiar de pagina la vista sube al principio de la lista. En escritorio no cambia nada. Idempotente."""
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
CSS=('<style id="t-mob">.ttrack{overflow-y:hidden}@media (max-width:640px){.ttrack{display:block!important;overflow:visible!important;height:auto!important;transition:none!important}'
 '.tpage{display:contents!important}.tcard{display:none!important;margin:0 0 14px}.tcard.on{display:grid!important}}</style>')
R=[
 ("function cur(){return Math.round(tr.scrollLeft/tr.clientWidth)}",
  "var MQ=window.matchMedia('(max-width:640px)'),PER=4,mi=0,cards=tr.querySelectorAll('.tcard'),mp=Math.ceil(cards.length/PER);function mshow(){for(var k=0;k<cards.length;k++)cards[k].classList.toggle('on',k>=mi*PER&&k<(mi+1)*PER)}function cur(){return MQ.matches?mi:Math.round(tr.scrollLeft/tr.clientWidth)}"),
 ("function upd(){var i=cur();out.textContent=lbl+' '+(i+1)+' / '+pages;pv.disabled=i<=0;nx.disabled=i>=pages-1}",
  "function upd(){var m=MQ.matches,i=cur(),n=m?mp:pages;if(m)mshow();out.textContent=lbl+' '+(i+1)+' / '+n;pv.disabled=i<=0;nx.disabled=i>=n-1}"),
 ("function go(d){tr.scrollTo({left:(cur()+d)*tr.clientWidth,behavior:'smooth'})}",
  "function go(d){if(MQ.matches){mi=Math.max(0,Math.min(mp-1,mi+d));upd();window.scrollTo({top:tr.getBoundingClientRect().top+window.pageYOffset-92,behavior:'smooth'})}else tr.scrollTo({left:(cur()+d)*tr.clientWidth,behavior:'smooth'})}"),
 ("window.addEventListener('resize',upd);","window.addEventListener('resize',upd);MQ.addEventListener('change',function(){mi=0;tr.scrollLeft=0;upd()});"),
]
ch=[]
for n in ('inicio-sacoma.html','home-sacoma.html','startseite-sacoma.html'):
    f=os.path.join(D,n); s=open(f,encoding='utf-8').read(); o=s
    if 'mshow' not in s:
        for a,b in R:
            assert a in s,(n,a[:40]); s=s.replace(a,b,1)
    if 'id="t-mob"' in s:
        import re
        s=re.sub(r'<style id="t-mob">.*?</style>',lambda m:CSS,s,count=1,flags=re.S)
    else:
        s=s.replace('</head>',CSS+'</head>',1)
    if s!=o: open(f,'w',encoding='utf-8').write(s); ch.append(n)
print(ch)
