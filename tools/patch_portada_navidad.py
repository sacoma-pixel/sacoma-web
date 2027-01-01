#!/usr/bin/env python3
"""Portada de Navidad (ES inicio, EN home, DE startseite): pone el video de felicitacion (16:9, arbol a la izquierda y textos a la derecha)
y ajusta la portada para que se vea ENTERO en cualquier pantalla: proporcion 16:9 a todo el ancho, limitada a la altura de la ventana, recorte solo
vertical y minimo. Mientras dure, se oculta el titulo central 'Vinyassa Collection Palma' (se pisaba con el texto del video); el titular de abajo y el enlace a Vinyassa se quedan como estaban.
Uso:  python3 tools/patch_portada_navidad.py POSTER_URL MP4_ESCRITORIO_URL MP4_MOVIL_URL     (poner)
      python3 tools/patch_portada_navidad.py --quitar                                         (vuelve a la intro; URLs en tools/data/video-portada-intro.txt)
Idempotente. Despues: python3 tools/build_pages.py --base https://sacoma-pixel.github.io/sacoma-web, commit de las rutas concretas y push."""
import re, sys, pathlib, subprocess
T = pathlib.Path(__file__).resolve().parent
site = T.parent / "site"
CSS = ('<style id="xmas">section.vhero{min-height:0!important;height:auto!important;width:100%!important;aspect-ratio:16/9!important;'
       'max-height:calc(100vh - 84px)!important;max-height:calc(100svh - 84px)!important;padding:0!important}'
       'section.vhero video{object-fit:cover!important;object-position:50% 30%!important}'
       'section.vhero .hero-center{display:none!important}'
       'section.vhero .hero-title{position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip:rect(0 0 0 0)!important;white-space:nowrap!important;padding:0!important;margin:-1px!important}</style>')
a = sys.argv[1:]
if a == ["--quitar"]:
    hon = False
    d = (T / "data" / "video-portada-intro.txt").read_text(encoding="utf-8")
    urls = [re.search(k + r"\s*: (https://\S+)", d).group(1) for k in ("poster", "escrit.", "movil")]
elif len(a) == 3 and all(x.startswith("https://") for x in a):
    hon = True; urls = a
else:
    sys.exit(__doc__)
subprocess.run([sys.executable, str(T / "patch_intro_video.py"), *urls], check=True)
# red de seguridad del video: si el movil bloquea la reproduccion automatica pasa a una imagen animada (solo la de Navidad; con --quitar se desactiva hasta tener una de la intro)
subprocess.run([sys.executable, str(T / "patch_video_bucle.py"), "https://www.sacoma.es/navidad-bucle.webp" if hon else "none"], check=True)
for n in ("inicio-sacoma", "home-sacoma", "startseite-sacoma"):
    p = site / (n + ".html"); s = p.read_text(encoding="utf-8")
    s = re.sub(r'<style id="xmas">.*?</style>', "", s, flags=re.S)
    if hon: s = s.replace("</head>", CSS + "</head>", 1)
    p.write_text(s, encoding="utf-8"); print(n, "navidad" if hon else "intro")
