#!/usr/bin/env python3
"""Hace que el video de la portada (ES inicio, EN home, DE startseite) vuelva a empezar SOLO en el movil.
Antes dependia unicamente del atributo loop; algunos moviles (iPhone, ahorro de energia, pestaña en segundo plano) lo ignoran o pausan el video.
Anade redundancia: al terminar vuelve a 0 y reproduce; si se pausa estando visible, reproduce; al volver a la pestaña o a la pantalla, reproduce;
primer toque o scroll lo reanuda; vigilante cada 2 s que reinicia si el video se queda parado con datos. Conserva las URLs (poster/escritorio/movil)
y el formato `(window.innerWidth<=760)?"movil":"escritorio"` que usan patch_intro_video.py y patch_portada_navidad.py. Si el movil bloquea la reproduccion automatica (boton de play) o el video se queda parado, la portada pasa sola a una imagen animada (webp) que se repite sin fin, sin boton.
Uso: python3 tools/patch_video_bucle.py [URL_WEBP_ANIMADO | none]   (por defecto la de Navidad). Idempotente."""
import re, pathlib
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
OLD = re.compile(r'<script>(?:/\*vb\*/)?\(function\(\)\{var v=document\.querySelector\("\.vhero video"\).*?\}\)\(\);</script>', re.S)
URLS = re.compile(r'innerWidth<=760\)\?"([^"]*)":"([^"]*)"')
TPL = ('<script>/*vb*/(function(){var v=document.querySelector(".vhero video");if(!v)return;var c=navigator.connection||{};'
 'if(c.saveData){v.removeAttribute("autoplay");return}'
 'var FB="@FB@",PO=v.getAttribute("poster")||"",fb=false,tm=0;'
 'var s=document.createElement("source");s.type="video/mp4";s.src=(window.innerWidth<=760)?"@MOVIL@":"@DESK@";'
 'v.muted=true;v.defaultMuted=true;v.loop=true;v.setAttribute("muted","");v.setAttribute("playsinline","");v.setAttribute("webkit-playsinline","");'
 'function fallback(){if(fb||!FB)return;fb=true;clearInterval(tm);var im=new Image();im.alt="";im.setAttribute("aria-hidden","true");'
 'im.style.cssText="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 30%;z-index:0;background:url("+PO+") center/cover";'
 'im.src=FB;var par=v.parentNode;if(!par)return;par.insertBefore(im,v);try{v.pause()}catch(e){}par.removeChild(v)}'
 'function go(){if(fb)return;var p=v.play();if(p&&p.catch)p.catch(function(e){if(e&&e.name==="NotAllowedError")fallback()})}'
 'function rewind(){try{v.currentTime=0}catch(e){}go()}'
 's.addEventListener("error",fallback);v.addEventListener("error",fallback);'
 'v.appendChild(s);v.load();var vis=true,last=-1,stuck=0,endStuck=0;'
 'v.addEventListener("ended",rewind);v.addEventListener("canplay",go);'
 'v.addEventListener("pause",function(){if(fb)return;if(vis&&!document.hidden){if(v.ended||(v.duration&&v.currentTime>=v.duration-.15))rewind();else go()}});'
 'if("IntersectionObserver" in window){new IntersectionObserver(function(e){vis=e[0].isIntersecting;if(vis)go()},{threshold:.1}).observe(v)}'
 'document.addEventListener("visibilitychange",function(){if(!document.hidden)go()});'
 'window.addEventListener("pageshow",go);window.addEventListener("focus",go);'
 '["touchstart","touchend","click","scroll"].forEach(function(t){window.addEventListener(t,function(){if(!fb&&v.paused)go()},{passive:true})});'
 'tm=setInterval(function(){if(fb||!vis||document.hidden)return;if(v.paused){go();return}'
 'if(v.duration&&v.currentTime>=v.duration-.2){if(++endStuck>=2)fallback();else rewind();return}endStuck=0;'
 'if(v.readyState>=3&&v.currentTime===last){if(++stuck>=3){stuck=0;rewind()}}else{stuck=0;last=v.currentTime}},2000);'
 'setTimeout(function(){if(!fb&&v.paused)fallback()},3000);setTimeout(function(){if(!fb&&v.currentTime<.1)fallback()},9000);'
 'go()})();</script>')
import sys
FBURL = sys.argv[1] if len(sys.argv) > 1 else "https://www.sacoma.es/navidad-bucle.webp"
if FBURL in ("--sin", "none", ""): FBURL = ""
for n in ("inicio-sacoma", "home-sacoma", "startseite-sacoma"):
    p = SITE / (n + ".html"); s = p.read_text(encoding="utf-8")
    m = OLD.search(s); assert m, (n, "no encuentro el script del video")
    u = URLS.search(m.group(0)); assert u, (n, "no encuentro las URLs")
    new = TPL.replace("@MOVIL@", u.group(1)).replace("@DESK@", u.group(2)).replace("@FB@", FBURL)
    s2 = s[:m.start()] + new + s[m.end():]
    p.write_text(s2, encoding="utf-8"); print(n, "OK" if s2 != s else "sin cambios")
