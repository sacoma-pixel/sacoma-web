#!/usr/bin/env python3
"""Genera tools/cookies/aviso-cookies.html: <style>+<script> para el aviso de cookies simpatico (galleta con candado).
Se pega en el headContent de la cabecera de eGO (o en el headTags de cada pagina). NO sustituye el consentimiento de eGO:
conserva los botones originales (#cookieAccept, #cookieDeny, enlace 'Mas informacion') que llaman a WebApp.CookieDisclaimer.set().
El estilo solo actua con .ck-ready (lo pone el script al montar el contenido): si el script no corre se ve el aviso original de eGO. El script va como type="text/plain" data-category="necessary": eGO lo ejecuta antes de que el visitante decida (los demas scripts del headTags quedan bloqueados hasta aceptar). Imagen incrustada (data URI) para no hacer peticiones a terceros antes de aceptar. Textos ES/EN/DE; en aleman siempre ss (nunca la Eszett)."""
import base64, io, pathlib
from PIL import Image
root = pathlib.Path(__file__).resolve().parent
im = Image.open(root.parent.parent / "site" / "cookie-candado.webp").convert("RGBA").resize((168, 168), Image.LANCZOS)
b = io.BytesIO(); im.save(b, "WEBP", quality=86, method=6)
uri = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
CSS = ('.cookieDisclaimer.ck-ready.isVisible{opacity:1!important;visibility:visible!important;position:fixed!important;left:50%!important;right:auto!important;top:auto!important;bottom:16px!important;transform:translateX(-50%)!important;width:min(640px,calc(100vw - 24px))!important;box-sizing:border-box!important;display:grid!important;grid-template-columns:auto 1fr;column-gap:18px;align-items:center;padding:16px 22px!important;background:#fff!important;color:#222!important;border-radius:22px!important;box-shadow:0 22px 60px -14px rgba(0,0,0,.4),0 0 0 1px rgba(0,0,0,.06)!important;font-family:Montserrat,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif!important;text-align:left!important;line-height:1.45!important}'
 '.cookieDisclaimer.ck-ready.isVisible>span,.cookieDisclaimer.ck-ready.isVisible>p{display:none!important}'
 '.cookieDisclaimer .ck-img{width:84px;height:84px;object-fit:contain}'
 '.cookieDisclaimer .ck-t{font-size:17px;font-weight:700;margin:0 0 2px;color:#222;text-align:left!important}'
 '.cookieDisclaimer .ck-x{font-size:14px;color:#555;margin:0;text-align:left!important}'
 '.cookieDisclaimer .ck-btns{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:12px;justify-content:flex-start}'
 '.cookieDisclaimer .ck-btns .cookieOK{box-sizing:border-box;display:inline-flex!important;align-items:center;justify-content:center;min-height:42px;padding:0 20px!important;margin:0!important;border:2px solid #222!important;border-radius:999px!important;background:#fff!important;color:#222!important;font:600 14px/1 Montserrat,system-ui,sans-serif!important;cursor:pointer;text-decoration:none!important;width:auto!important;height:auto!important}'
 '.cookieDisclaimer .ck-btns #cookieAccept{background:#f78300!important;border-color:#f78300!important;color:#fff!important}'
 '.cookieDisclaimer .ck-btns a.cookieOK{border-color:transparent!important;background:transparent!important;color:#555!important;font-weight:500!important;text-decoration:underline!important;padding:0 6px!important}'
 '@media (max-width:560px){.cookieDisclaimer.ck-ready.isVisible{grid-template-columns:64px 1fr;column-gap:12px;padding:14px 16px!important;bottom:10px!important;width:calc(100vw - 20px)!important;align-items:start}.cookieDisclaimer .ck-img{width:64px;height:64px}.cookieDisclaimer .ck-t{font-size:15px}.cookieDisclaimer .ck-x{font-size:13px}.cookieDisclaimer .ck-btns #cookieAccept,.cookieDisclaimer .ck-btns #cookieDeny{flex:1 1 0}.cookieDisclaimer .ck-btns a.cookieOK{flex:1 0 100%;justify-content:center}}')
JS = ('(function(){var T={es:["¿Una galleta?","Usamos cookies para mejorar su experiencia en la web. Usted decide: puede aceptarlas o rechazarlas."],'
 'en:["Fancy a cookie?","We use cookies to make our website work better for you. It\'s your choice: accept or decline."],'
 'de:["Ein Keks gefällig?","Wir verwenden Cookies, damit unsere Website für Sie besser funktioniert. Sie entscheiden: akzeptieren oder ablehnen."]};'
 'function run(){var b=document.querySelector(".cookieDisclaimer");if(!b||b.querySelector(".ck-img"))return;'
 'var p=location.pathname,l=/^\\/en-gb(\\/|$)/i.test(p)?"en":/^\\/de-de(\\/|$)/i.test(p)?"de":"es";'
 'var i=new Image();i.className="ck-img";i.alt="";i.width=84;i.height=84;i.src="' + uri + '";'
 'var t=document.createElement("div");t.innerHTML=\'<p class="ck-t"></p><p class="ck-x"></p>\';t.firstChild.textContent=T[l][0];t.lastChild.textContent=T[l][1];'
 'var k=document.createElement("div");k.className="ck-btns";["#cookieAccept","#cookieDeny","a.cookieOK"].forEach(function(s){var e=b.querySelector(s);if(e)k.appendChild(e)});'
 't.appendChild(k);b.insertBefore(t,b.firstChild);b.insertBefore(i,b.firstChild);b.classList.add("ck-ready")}'
 'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",run);else run()})();')
out = '<style id="ck-css">' + CSS + '</style><script id="ck-js" type="text/plain" data-category="necessary">' + JS + '</script>'
assert "ß" not in out
(root / "aviso-cookies.html").write_text(out, encoding="utf-8"); print("OK", len(out), "bytes")
