#!/usr/bin/env python3
"""Pone 'Vinyassa Collection Palma' centrado sobre el video de la portada (ES inicio, EN home, DE startseite).
Mismo estilo que el titular (.hero-title h1) pero mas pequeno y centrado. En movil (<=760 px) la portada se ve a ancho completo (16:9). La frase 38 años bajo los botones va en naranja, mayusculas, estilo eyebrow. La portada YA NO es un enlace a Vinyassa (quitado 2026-12-28 a peticion del propietario); si queda el enlace antiguo, se elimina. Idempotente.
Uso: python3 tools/patch_portada_vinyassa.py        (poner)   |   --quitar"""
import sys, pathlib
CSS = ('.hero-center{position:absolute;inset:0;z-index:3;display:flex;align-items:center;justify-content:center;padding:0 max(var(--gutter,24px),16px);pointer-events:none}'
       '.hero-center p{margin:0;text-align:center;color:#fff!important;font-weight:600;font-size:clamp(20px,2.4vw,30px);line-height:1.2;letter-spacing:.005em;'
       'text-shadow:0 1px 0 rgba(0,0,0,.38),0 2px 0 rgba(0,0,0,.32),0 3px 0 rgba(0,0,0,.26),0 4px 0 rgba(0,0,0,.2),0 8px 18px rgba(0,0,0,.5)}')
MOVIL = ('@media (max-width:760px){section.vhero{min-height:0!important;height:auto!important;aspect-ratio:16/9!important;padding:0!important}section.vhero video{object-fit:cover!important}'
         'section.vhero .hero-title{padding-bottom:10px!important}section.vhero .hero-title h1{font-size:14px!important;line-height:1.25!important;border-left-width:3px!important;padding-left:8px!important}section.vhero .hero-center p{font-size:17px!important}}')
MOVIL_ANTIGUO = ('@media (max-width:760px){.vhero{min-height:0!important;height:auto!important;aspect-ratio:16/9!important;padding:0!important}.vhero video{object-fit:cover!important}'
         '.hero-title{padding-bottom:10px!important}.hero-title h1{font-size:14px!important;line-height:1.25!important;border-left-width:3px!important;padding-left:8px!important}.hero-center p{font-size:17px!important}}')
HTML = '<div class="hero-center"><p>Vinyassa Collection Palma</p></div>'
LINKCSS = '.hero-link{position:absolute;inset:0;z-index:4;display:block;cursor:pointer;-webkit-tap-highlight-color:transparent}'
DESTINO = {'inicio-sacoma':'vinyassa-palma.html','home-sacoma':'vinyassa-palma-en.html','startseite-sacoma':'vinyassa-palma-de.html'}
def link(n): return '<a class="hero-link" href="https://www.sacoma.es/'+DESTINO[n]+'" aria-label="Vinyassa Collection Palma"></a>'
SUBCSS = ('.hero-title h1 .hero-sub{display:block;margin-top:6px;font-size:.82em;font-weight:600;color:var(--orange,#f78300)!important}'
          '@media (max-width:760px){section.vhero .hero-title h1 .hero-sub{font-size:11.5px!important;margin-top:3px!important}}')
GRADCSS = '@media (max-width:760px){section.vhero::after{background:linear-gradient(180deg,rgba(0,0,0,.08) 0%,rgba(0,0,0,.2) 45%,rgba(0,0,0,.62) 100%)!important}}'
LEADCSS_ANTIGUO = 'section.hero-note .lead{color:var(--orange,#f78300)!important}'
LEADCSS = 'section.hero-note .lead{color:var(--orange,#f78300)!important;font-size:13px!important;font-weight:600!important;letter-spacing:.22em!important;text-transform:uppercase!important;line-height:1.7!important}'
SUB = {'inicio-sacoma':'38 años ayudándoles a comprar y vender inmuebles en Mallorca.',
       'home-sacoma':'38 years helping clients buy and sell property in Mallorca.',
       'startseite-sacoma':'Seit 38 Jahren begleiten wir Sie beim Kauf und Verkauf von Immobilien auf Mallorca.'}
def sub(n): return '<span class="hero-sub">'+SUB[n]+'</span>'
HTML_ANTIGUO = '<div class="hero-center"><p>Vinyassa 6 Palma</p></div>'
ANCLA_CSS = '.hero-title h1 em{font-style:normal;color:inherit!important}'
ANCLA_HTML = '</h1></div>\n  </section>\n  <section class="hero-note">'
quitar = sys.argv[1:] == ["--quitar"]
site = pathlib.Path(__file__).resolve().parent.parent / "site"
for n in ("inicio-sacoma", "home-sacoma", "startseite-sacoma"):
    p = site / (n + ".html"); s = p.read_text(encoding="utf-8")
    s = s.replace(sub(n), "").replace(GRADCSS, "").replace(LEADCSS, "").replace(LEADCSS_ANTIGUO, "").replace(SUBCSS, "").replace(link(n), "").replace(LINKCSS, "").replace(CSS + MOVIL, "").replace(CSS + MOVIL_ANTIGUO, "").replace(CSS, "").replace(HTML, "").replace(HTML_ANTIGUO, "")
    if not quitar:
        assert s.count(ANCLA_CSS) == 1 and s.count(ANCLA_HTML) == 1, n
        s = s.replace(ANCLA_CSS, ANCLA_CSS + CSS + MOVIL + LEADCSS)
        s = s.replace(ANCLA_HTML, "</h1></div>" + HTML + "\n  </section>\n  <section class=\"hero-note\">")
    p.write_text(s, encoding="utf-8"); print(n, "quitado" if quitar else "OK")
