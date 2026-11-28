#!/usr/bin/env python3
"""Aviso de version por pagina (sacoma.es).
Uso: python3 stamp_versions.py            -> estampa todas las paginas completas de subir-todo y regenera versiones-sacoma.html
Cada pagina lleva <script id="sv"> con su hash H; al abrirse consulta /versiones-sacoma.html (sin cache) y,
si el hash publicado es distinto, se recarga sola UNA vez (guard en sessionStorage).
SIEMPRE subir versiones-sacoma.html junto con las paginas cambiadas."""
import glob,hashlib,json,os,re
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','site')
JS=('<script id="sv">(function(){var H="%s",N=location.pathname.split("/").pop();'
'if(!/^https?:$/.test(location.protocol)||!N)return;'
'fetch("/versiones-sacoma.html?t="+Date.now(),{cache:"no-store"}).then(function(r){return r.ok?r.text():""}).then(function(t){'
'var m;try{m=JSON.parse(t)}catch(e){return}var n=m&&m[N];if(!n||n===H)return;'
'try{if(sessionStorage.getItem("sv:"+N)===n)return;sessionStorage.setItem("sv:"+N,n)}catch(e){return}'
'var u=new URLSearchParams(location.search);u.set("v",n);location.replace(location.pathname+"?"+u+location.hash)}).catch(function(){})})();</script>')
RX=re.compile(r'<script id="sv">.*?</script>',re.S)
man={}
for f in sorted(glob.glob(D+'/*.html')):
    n=os.path.basename(f)
    s=open(f,encoding='utf-8').read()
    if '</head>' not in s or n=='versiones-sacoma.html': continue
    s=RX.sub('',s)
    H=hashlib.md5(s.encode()).hexdigest()[:8]
    s2=s.replace('</head>',JS%H+'</head>',1)
    open(f,'w',encoding='utf-8').write(s2)
    man[n]=H
open(D+'/versiones-sacoma.html','w').write(json.dumps(man,separators=(',',':'),sort_keys=True))
print(len(man),'paginas estampadas')
