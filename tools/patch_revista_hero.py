#!/usr/bin/env python3
"""Cabecera de revista/magazine/magazin: la imagen de fondo es la portada de la ultima revista (imagen de Publuu, se actualiza sola). Idempotente."""
import os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
OLD='https://media.egorealestate.com/ORIGINAL/a296/feb80594-d11a-4e5c-bb13-6178a1bea296.jpg'
NEW='https://47gp61txie.execute-api.us-east-2.amazonaws.com/share/159515/1786108'
CSS=('<style id="mag-hero-cover">.mag-hero img.bg{object-fit:contain!important;-webkit-mask-image:none!important;mask-image:none!important}'
 '.mag-hero .hero-title{justify-content:flex-start!important;padding-left:max(var(--gutter,24px),calc((100% - var(--col,1180px))/2 + var(--gutter,24px)))!important}'
 '.mag-hero::before{filter:blur(22px) brightness(1)!important}'
 '.mag-hero .hero-title h1{color:#222!important;text-shadow:none!important}.mag-hero .hero-title h1 em{color:inherit!important}'
 '@media (max-width:900px){.mag-hero .hero-title{padding-bottom:12px!important}}</style>')
ch=[]
for n in ('revista-sacoma.html','magazine-sacoma.html','magazin-sacoma.html'):
    f=os.path.join(D,n); s=open(f,encoding='utf-8').read(); o=s
    s=s.replace('<section class="mag-hero"><img class="bg" src="%s"'%OLD,'<section class="mag-hero"><img class="bg" src="%s"'%NEW)
    import re
    if 'id="mag-hero-cover"' in s: s=re.sub(r'<style id="mag-hero-cover">.*?</style>',lambda m:CSS,s,count=1,flags=re.S)
    else: s=s.replace('</head>',CSS+'</head>',1)
    assert NEW in s,n
    if s!=o: open(f,'w',encoding='utf-8').write(s); ch.append(n)
print(ch)
