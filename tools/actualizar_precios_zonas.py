#!/usr/bin/env python3
"""Actualiza las cifras de las paginas de zona (ES/EN/DE) desde un JSON de precios.

Uso: python3 tools/actualizar_precios_zonas.py tools/data/precios-zonas-AAAA-MM-DD.json
Luego: python3 tools/build_pages.py --base https://sacoma-pixel.github.io/sacoma-web && python3 tools/build_nativo.py

Toca solo site/{zona,area,region}-<zona>-sacoma.html y los indices zonas/areas/regionen:
  - tabla de precios (#precios), fecha del texto, respuesta 1 de las preguntas frecuentes
  - tarjetas «desde X €» de otras zonas y «N inmuebles en cartera · desde X €» del indice
Como sacar el JSON: ver el campo "rule" del propio archivo (listado de /inmuebles en el navegador).
"""
import json, re, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
PFX = {"es": "zona", "en": "area", "de": "region"}
HUB = {"es": "zonas", "en": "areas", "de": "regionen"}
MONTH = {"es": ("diciembre de 2026", r"octubre de 2026|noviembre de 2026"),
         "en": ("December 2026", r"October 2026|November 2026"),
         "de": ("Dezember 2026", r"Oktober 2026|November 2026")}
TH = {"es": ["En cartera", "Desde", "Hasta", "€/m² (mediana)"],
      "en": ["Listed", "From", "To", "€/m² (median)"],
      "de": ["Im Angebot", "Ab", "Bis", "€/m² (Median)"]}
CAT = {"es": {"apt": "Apartamentos y pisos", "house": "Casas y chalets", "finca": "Fincas", "land": "Terrenos", "office": "Locales y oficinas"},
       "en": {"apt": "Apartments", "house": "Houses and villas", "finca": "Country estates", "land": "Plots", "office": "Offices"},
       "de": {"apt": "Wohnungen", "house": "Häuser und Villen", "finca": "Fincas", "land": "Grundstücke", "office": "Büros und Gewerbe"}}
CATL = {"es": {"apt": "apartamentos y pisos", "house": "casas y chalets", "finca": "fincas", "land": "terrenos", "office": "locales y oficinas"},
        "en": {"apt": "apartments", "house": "houses and villas", "finca": "country estates", "land": "plots", "office": "offices"},
        "de": {"apt": "Wohnungen", "house": "Häuser und Villen", "finca": "Fincas", "land": "Grundstücke", "office": "Büros und Gewerbe"}}
SEG_ONE = {"es": "{c}, {p}", "en": "{c}, {p}", "de": "{c} {p}"}
SEG_MANY = {"es": "{c}, desde {p}", "en": "{c}, from {p}", "de": "{c} ab {p}"}
MINI = {"es": "desde {p} €", "en": "from €{p}", "de": "ab {p} €"}
HUBS = {"es": "{n} inmuebles en cartera · desde {p} €", "en": "{n} properties listed · from €{p}", "de": "{n} Immobilien im Angebot · ab {p} €"}
FAQ_END = {"es": r"Los precios exactos", "en": r"Exact, up-to-date", "de": r"(?:Genaue, aktuelle|Die genauen, aktuellen)"}


def num(v, lang):
    s = "{:,.0f}".format(v)
    return s if lang == "en" else s.replace(",", ".")


def eur(v, lang):
    return "€" + num(v, "en") if lang == "en" else num(v, lang) + " €"


def table_rows(rows, lang):
    th = TH[lang]
    out = []
    for r in rows:
        mx = eur(r["max"], lang) if r["n"] > 1 else "—"
        md = eur(r["med"], lang) if r["med"] else "—"
        cls_mx = "" if r["n"] > 1 else " na"
        cls_md = "" if r["med"] else " na"
        out.append('<tr><td>%s</td><td class="num" data-h="%s">%d</td><td class="num" data-h="%s">%s</td>'
                   '<td class="num%s" data-h="%s">%s</td><td class="num%s" data-h="%s">%s</td></tr>'
                   % (CAT[lang][r["cat"]], th[0], r["n"], th[1], eur(r["min"], lang), cls_mx, th[2], mx, cls_md, th[3], md))
    return "".join(out)


def faq_segment(rows, lang):
    parts = []
    for r in rows:
        tpl = SEG_ONE[lang] if r["n"] == 1 else SEG_MANY[lang]
        parts.append(tpl.format(c=CATL[lang][r["cat"]], p=eur(r["min"], lang)))
    return "; ".join(parts)


def update_card_prices(h, lang, data, hub):
    def card(m):
        blk = m.group(0)
        mm = re.search(r'href="https://www\.sacoma\.es/(?:zona|area|region)-([a-z\-]+)-sacoma\.html"', blk)
        z = data["zones"].get(mm.group(1)) if mm else None
        if not z:
            return blk
        p = num(z["from"], lang)
        txt = HUBS[lang].format(n=z["total"], p=p) if hub else MINI[lang].format(p=p)
        return re.sub(r"<small>[^<]*</small>", "<small>%s</small>" % txt, blk, count=1)
    return re.sub(r'<a class="zcard[^"]*"[^>]*>.*?</a>', card, h, flags=re.S)


def main(path):
    data = json.load(open(path, encoding="utf-8"))
    changed = []
    for lang in ("es", "en", "de"):
        for slug, z in data["zones"].items():
            f = SITE / ("%s-%s-sacoma.html" % (PFX[lang], slug))
            h = f.read_text(encoding="utf-8")
            o = h
            # tabla
            h, n = re.subn(r'(<table class="ptab reveal">.*?<tbody>).*?(</tbody>)', lambda m: m.group(1) + table_rows(z["rows"], lang) + m.group(2), h, count=1, flags=re.S)
            assert n == 1, "%s: sin tabla" % f.name
            # fecha en este archivo
            h = re.sub(MONTH[lang][1], MONTH[lang][0], h)
            # pregunta frecuente 1
            # el texto aparece en el HTML y en el JSON-LD (FAQPage): se cambian todas las apariciones
            h, n = re.subn(r"(\(%s\): )[^<]*?(\. %s)" % (re.escape(MONTH[lang][0]), FAQ_END[lang]),
                           lambda m: m.group(1) + faq_segment(z["rows"], lang) + m.group(2), h, flags=re.S)
            assert n >= 1, "%s: sin FAQ de precios" % f.name
            h = update_card_prices(h, lang, data, hub=False)
            if h != o:
                f.write_text(h, encoding="utf-8"); changed.append(f.name)
        # paginas de zona sin cifras propias (p. ej. Cala Millor) + indice: solo tarjetas y fecha
        for f in sorted(SITE.glob("%s-*-sacoma.html" % PFX[lang])):
            slug = f.name[len(PFX[lang]) + 1:-len("-sacoma.html")]
            if slug in data["zones"]:
                continue
            h = f.read_text(encoding="utf-8"); o = h
            h = update_card_prices(h, lang, data, hub=False)
            if h != o:
                f.write_text(h, encoding="utf-8"); changed.append(f.name)
        hubf = SITE / ("%s-sacoma.html" % HUB[lang])
        h = hubf.read_text(encoding="utf-8"); o = h
        h = update_card_prices(h, lang, data, hub=True)
        h = re.sub(MONTH[lang][1], MONTH[lang][0], h)
        if h != o:
            hubf.write_text(h, encoding="utf-8"); changed.append(hubf.name)
    print(len(changed), "archivos cambiados")
    for c in changed:
        print(" ", c)


if __name__ == "__main__":
    main(sys.argv[1])
