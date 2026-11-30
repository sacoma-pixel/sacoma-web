#!/usr/bin/env python3
"""Testimonios de inicio/home/startseite en movil (<=640px): una resena por diapositiva (deslizar de lado, ajuste mandatory)
en vez de paginas de 6 tarjetas apiladas (1700 px de alto) que se peleaban con el scroll vertical. Idempotente."""
import os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
CSS=('<style id="t-mob">@media (max-width:640px){.tpage{display:contents}.ttrack{gap:12px;overscroll-behavior-x:contain;-webkit-overflow-scrolling:touch;scroll-snap-type:x mandatory}'
 '.tcard{flex:0 0 100%;box-sizing:border-box;scroll-snap-align:center;scroll-snap-stop:always;margin:4px 0 8px}}</style>')
MQ='window.matchMedia("(max-width:640px)")'
R=[
 ("function cur(){return Math.round(tr.scrollLeft/tr.clientWidth)}",
  "function items(){return "+MQ+".matches?tr.querySelectorAll('.tcard'):tr.children}function step(){var a=items();return a.length>1?a[1].offsetLeft-a[0].offsetLeft:tr.clientWidth}function cur(){return Math.round(tr.scrollLeft/step())}"),
 ("out.textContent=lbl+' '+(i+1)+' / '+pages;pv.disabled=i<=0;nx.disabled=i>=pages-1}",
  "var n=items().length,lb="+MQ+".matches?({'Página':'Reseña','Page':'Review','Seite':'Bewertung'}[lbl]||lbl):lbl;out.textContent=lb+' '+(i+1)+' / '+n;pv.disabled=i<=0;nx.disabled=i>=n-1}"),
 ("tr.scrollTo({left:(cur()+d)*tr.clientWidth,behavior:'smooth'})","tr.scrollTo({left:(cur()+d)*step(),behavior:'smooth'})"),
 ("window.addEventListener('resize',upd);","window.addEventListener('resize',upd);"+MQ+".addEventListener('change',function(){tr.scrollLeft=0;upd()});"),
 ('var w=tr.clientWidth;if(!w)return;var i=Math.round(tr.scrollLeft/w),p=tr.children[i];if(p)tr.style.height=p.offsetHeight+"px"',
  'var w=tr.clientWidth;if(!w)return;var m='+MQ+'.matches,a=m?tr.querySelectorAll(".tcard"):tr.children,st=a.length>1?a[1].offsetLeft-a[0].offsetLeft:w,i=Math.round(tr.scrollLeft/st),p=a[i];if(p)tr.style.height=(p.offsetHeight+(m?16:0))+"px"'),
 ('x.closest("#tprev,#tnext,.more")','x.closest("#tprev,#tnext,.more,.tcard")'),
]
ch=[]
for n in ('inicio-sacoma.html','home-sacoma.html','startseite-sacoma.html'):
    f=os.path.join(D,n); s=open(f,encoding='utf-8').read(); o=s
    if 'id="t-mob"' not in s:
        for a,b in R:
            assert a in s,(n,a[:40]); s=s.replace(a,b,1)
        s=s.replace('</head>',CSS+'</head>',1)
    if s!=o: open(f,'w',encoding='utf-8').write(s); ch.append(n)
print(ch)
