#!/usr/bin/env python3
"""Genera el contenido NATIVO (texto plano estructurado) de las paginas de zona.

Por que existe: el rediseño se carga con un script que eGO bloquea hasta que el visitante
acepta cookies. Sin ese script (bots de IA, visitantes que rechazan cookies) la pagina de
eGO sale vacia. Este contenido va DENTRO de la pagina nativa de eGO (un elemento de texto),
como contenido base: H1, parrafos, precios, preguntas frecuentes y enlaces. Cuando el
rediseño carga, document.write lo sustituye, asi que no se ve duplicado.

Fuente de verdad: docs/<clave>-sacoma.<es|en|de>.html (lo que ya esta publicado). No se inventa nada.
Salida: nativo/<clave>.json  ->  {"es": html, "en": html, "de": html, "title": {...}, "description": {...}}
"""
import html, json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = ROOT / "site" / "nativo"
OUT_DOCS = ROOT / "docs" / "nativo"

KEEP = {"h1", "h2", "h3", "p", "ul", "ol", "li", "a", "b", "strong", "em", "table", "thead", "tbody", "tr", "th", "td"}
DROP = {"script", "style", "svg", "noscript", "img", "button", "form", "input", "select", "iframe", "picture", "source"}
STYLE = {
    "h1": "font-size:38px;line-height:1.2;font-weight:500;margin:0 0 18px;",
    "h2": "font-size:28px;line-height:1.25;font-weight:500;margin:34px 0 12px;",
    "h3": "font-size:19px;line-height:1.3;font-weight:600;margin:20px 0 6px;",
    "p": "font-size:16px;line-height:1.65;margin:0 0 12px;",
    "a": "color:#c93631;text-decoration:underline;",
    "ul": "margin:0 0 14px;padding-left:22px;",
    "li": "font-size:16px;line-height:1.6;margin:0 0 6px;",
    "table": "border-collapse:collapse;margin:8px 0 14px;font-size:15px;",
    "th": "border:1px solid #ddd;padding:6px 10px;text-align:left;",
    "td": "border:1px solid #ddd;padding:6px 10px;",
}


class Conv(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0          # profundidad dentro de una etiqueta descartada
        self.stack = []        # (tag, emitido?)
        self.in_summary = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "")
        if self.skip or tag in DROP or "eyebrow" in cls.split() or "reveal-skip" in cls:
            if tag not in ("br", "img", "input", "source"):
                self.skip += 1
                self.stack.append((tag, "skip"))
            return
        if tag == "summary":
            self.out.append(f'<h3 style="{STYLE["h3"]}">')
            self.stack.append((tag, "h3"))
            return
        if tag == "nav":                       # migas de pan -> parrafo
            self.out.append(f'<p style="{STYLE["p"]}">')
            self.stack.append((tag, "p"))
            return
        if tag == "a" and ("btn" in cls.split() or "zg-i" in cls.split()):
            href = html.escape(a.get("href", ""), quote=True)
            self.out.append(f'<p style="{STYLE["p"]}"><a href="{href}" style="{STYLE["a"]}">')
            self.stack.append((tag, "a></p"))
            return
        if tag in KEEP:
            attr = ""
            if tag == "a" and a.get("href"):
                attr = f' href="{html.escape(a["href"], quote=True)}"'
            st = STYLE.get(tag, "")
            attr += f' style="{st}"' if st else ""
            self.out.append(f"<{tag}{attr}>")
            self.stack.append((tag, tag))
            return
        self.stack.append((tag, None))
        if tag in ("div", "section", "article", "details", "span", "i", "small", "figure", "figcaption", "label"):
            if tag == "figcaption":
                self.out.append(" ")

    def handle_endtag(self, tag):
        # cierra hasta la ultima apertura de ese tag
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for _, emitted in reversed(self.stack[i:]):
                    pass
                _, emitted = self.stack[i]
                del self.stack[i:]
                if emitted == "skip":
                    self.skip -= 1
                elif emitted == "a></p":
                    self.out.append("</a></p>")
                elif emitted:
                    self.out.append(f"</{emitted}>")
                elif tag in ("b", "i", "span", "small", "div", "em", "label", "section", "article", "figure", "figcaption") and not self.skip:
                    self.out.append(" ")   # separa "titulo" e "info" de las tarjetas
                return

    def handle_data(self, data):
        if self.skip:
            return
        self.out.append(html.escape(data, quote=False))


def convert(main_html: str) -> str:
    c = Conv()
    c.feed(main_html)
    s = "".join(c.out)
    s = re.sub(r"\s+", " ", s)
    s = s.replace("</a>", "</a> ").replace("</b>", "</b> ").replace("</strong>", "</strong> ")
    s = re.sub(r"<(p|li|h2|h3|th|td)([^>]*)>\s+", r"<\1\2>", s)
    s = re.sub(r"\s+</(p|li|h2|h3|th|td|a)>", r"</\1>", s)
    s = re.sub(r"<p[^>]*></p>|<li[^>]*></li>", "", s)
    s = s.replace("</h1>", "</h1>\n").replace("</h2>", "</h2>\n").replace("</h3>", "</h3>\n").replace("</p>", "</p>\n").replace("</li>", "</li>\n").replace("</ul>", "</ul>\n").replace("</table>", "</table>\n").replace("</tr>", "</tr>\n")
    return s.strip()


def meta(doc: str, pat: str) -> str:
    m = re.search(pat, doc, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def build(key: str):
    res = {"key": key}
    for lang in ("es", "en", "de"):
        p = DOCS / f"{key}-sacoma.{lang}.html"
        if not p.exists():
            p = DOCS / f"{key}.{lang}.html"      # noticias, Pula Golf y Vinyassa no llevan «-sacoma»
        d = p.read_text(encoding="utf-8")
        m = re.search(r"<main.*?</main>", d, re.S)
        if not m:
            raise SystemExit(f"{p}: sin <main>")
        res[lang] = convert(m.group(0))
        res.setdefault("title", {})[lang] = meta(d, r"<title>(.*?)</title>")
        res.setdefault("description", {})[lang] = meta(d, r'<meta name="description" content="(.*?)">')
    OUT.mkdir(exist_ok=True)
    OUT_DOCS.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(res, ensure_ascii=False, indent=1)
    (OUT / f"{key}.json").write_text(txt, encoding="utf-8")
    (OUT_DOCS / f"{key}.json").write_text(txt, encoding="utf-8")
    return res


if __name__ == "__main__":
    ESTATICAS = ["noticias", "guias-y-gastos", "documentacion-venta", "historia", "herencia-residentes", "pula-golf-inversion", "vinyassa-palma"]
    keys = sys.argv[1:] or (sorted(p.name.split("-sacoma.")[0] for p in DOCS.glob("zona*-sacoma.es.html"))
                            + ESTATICAS + sorted(p.name[:-len(".es.html")] for p in DOCS.glob("noticia-*.es.html")))
    for k in keys:
        r = build(k)
        # Control de calidad: el alemán nunca lleva ß
        assert "ß" not in r["de"], f"{k}: ß en el texto alemán"
        print(k, {l: len(re.sub(r"<[^>]+>", " ", r[l]).split()) for l in ("es", "en", "de")}, "palabras")
