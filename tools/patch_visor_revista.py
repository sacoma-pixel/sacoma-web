#!/usr/bin/env python3
"""Sustituye Publuu por el visor propio (site/revista/, servido desde GitHub Pages). Idempotente."""
import os, re
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
V = 'https://sacoma-pixel.github.io/sacoma-web/revista/'
SHARE = 'https://47gp61txie.execute-api.us-east-2.amazonaws.com/share/159515/1786108'
FLIP = 'https://publuu.com/flip-book/159515/1786108'
for f, l in (('revista-sacoma.html', 'es'), ('magazine-sacoma.html', 'en'), ('magazin-sacoma.html', 'de'),
             ('home-sacoma.html', None), ('inicio-sacoma.html', None), ('startseite-sacoma.html', None)):
    p = os.path.join(S, f); s = open(p, encoding='utf-8').read(); o = s
    s = s.replace(SHARE, V + 'portada.jpg')
    if l:
        s = re.sub(r'<a class="flip-open"[^>]*>.*?</a>', '', s, flags=re.S)       # el velo "Abrir la revista" tapaba el visor
        s = s.replace('<iframe src="' + FLIP + '"', '<iframe src="' + V + '?l=' + l + '"')
        s = s.replace(FLIP, V)
    if s != o: open(p, 'w', encoding='utf-8').write(s); print('parcheado', f)
