#!/usr/bin/env python3
"""Cambia el video de la portada (.vhero) en las tres portadas de site/ (ES inicio, EN home, DE startseite).
Uso:  python3 tools/patch_intro_video.py POSTER_URL MP4_ESCRITORIO_URL MP4_MOVIL_URL
      python3 tools/patch_intro_video.py --pula      (vuelve al video de Pula; ver tools/data/video-portada-pula.txt)
Idempotente. No toca eGO: los videos antiguos siguen en la biblioteca de medios."""
import re, sys, pathlib
PULA = ("https://media.egorealestate.com/ORIGINAL/58c4/3e07005a-f675-46bb-ba98-dd61f95b58c4.jpg",
        "https://media.egorealestate.com/ORIGINAL/4515/03064aa2-263b-485b-9d08-e3d8943f4515.mp4",
        "https://media.egorealestate.com/ORIGINAL/fbc4/b954f9ff-ed4c-4e7a-81af-8e0ec9fcfbc4.mp4")
a = sys.argv[1:]
if a == ["--pula"]: poster, desk, mob = PULA
elif len(a) == 3 and all(x.startswith("https://") for x in a): poster, desk, mob = a
else: sys.exit(__doc__)
site = pathlib.Path(__file__).resolve().parent.parent / "site"
pat_poster = re.compile(r'(<section class="vhero">\s*<video[^>]*?poster=")[^"]*(")')
pat_pre = re.compile(r'(<link rel="preload" as="image" href=")[^"]*(")')
pat_src = re.compile(r'(innerWidth<=760\)\?")[^"]*(":")[^"]*(")')
for n in ("inicio-sacoma", "home-sacoma", "startseite-sacoma"):
    p = site / (n + ".html"); s = p.read_text(encoding="utf-8")
    s2, k1 = pat_poster.subn(lambda m: m.group(1) + poster + m.group(2), s)
    s2 = pat_pre.sub(lambda m: m.group(1) + poster + m.group(2), s2, count=1)
    s2, k2 = pat_src.subn(lambda m: m.group(1) + mob + m.group(2) + desk + m.group(3), s2)
    assert k1 == 1 and k2 == 1, (n, k1, k2)
    if s2 != s: p.write_text(s2, encoding="utf-8")
    print(n, "OK" if s2 != s else "sin cambios")
