#!/usr/bin/env python3
"""Pone 'Vinyassa 6 Palma' centrado sobre el video de la portada (ES inicio, EN home, DE startseite).
Mismo estilo que el titular (.hero-title h1) pero mas pequeno y centrado. Idempotente.
Uso: python3 tools/patch_portada_vinyassa.py        (poner)   |   --quitar"""
import sys, pathlib
CSS = ('.hero-center{position:absolute;inset:0;z-index:3;display:flex;align-items:center;justify-content:center;padding:0 max(var(--gutter,24px),16px);pointer-events:none}'
       '.hero-center p{margin:0;text-align:center;color:#fff!important;font-weight:600;font-size:clamp(20px,2.4vw,30px);line-height:1.2;letter-spacing:.005em;'
       'text-shadow:0 1px 0 rgba(0,0,0,.38),0 2px 0 rgba(0,0,0,.32),0 3px 0 rgba(0,0,0,.26),0 4px 0 rgba(0,0,0,.2),0 8px 18px rgba(0,0,0,.5)}')
HTML = '<div class="hero-center"><p>Vinyassa 6 Palma</p></div>'
ANCLA_CSS = '.hero-title h1 em{font-style:normal;color:inherit!important}'
ANCLA_HTML = '</h1></div>\n  </section>\n  <section class="hero-note">'
quitar = sys.argv[1:] == ["--quitar"]
site = pathlib.Path(__file__).resolve().parent.parent / "site"
for n in ("inicio-sacoma", "home-sacoma", "startseite-sacoma"):
    p = site / (n + ".html"); s = p.read_text(encoding="utf-8")
    s = s.replace(CSS, "").replace(HTML, "")
    if not quitar:
        assert s.count(ANCLA_CSS) == 1 and s.count(ANCLA_HTML) == 1, n
        s = s.replace(ANCLA_CSS, ANCLA_CSS + CSS)
        s = s.replace(ANCLA_HTML, "</h1></div>" + HTML + "\n  </section>\n  <section class=\"hero-note\">")
    p.write_text(s, encoding="utf-8"); print(n, "quitado" if quitar else "OK")
