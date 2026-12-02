#!/usr/bin/env python3
"""Revista mensual -> visor propio (efecto pasar pagina, sin Publuu).
Uso: python3 tools/revista_visor.py "<ruta al PDF A4 de la revista>"
Genera en site/revista/: n01..nNN.webp (fondo sin texto), s01..sNN.svg (texto vectorial), z01..zNN.webp (fondo alta resolucion), revista.pdf (descarga) y portada.jpg (imagen 1200x628 con la portada,
misma composicion que la antigua imagen de Publuu: asi el CSS de recorte de las paginas no cambia).
Despues: python3 tools/build_pages.py --base https://sacoma-pixel.github.io/sacoma-web ; git add -A ; git commit ; git push.
"""
import sys, os, glob, shutil
import fitz
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'revista')
pdf = sys.argv[1]
d = fitz.open(pdf)
for f in glob.glob(OUT + '/[phnzs][0-9][0-9].*'): os.remove(f)

def sin_texto(pn):
    """Copia de la pagina sin el texto (fotos, fondos y lineas intactos)."""
    dd = fitz.open(pdf); pg = dd[pn]; pg.add_redact_annot(pg.rect, fill=False)
    pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE, text=fitz.PDF_REDACT_TEXT_REMOVE)
    return pg

def solo_texto(pn):
    """Copia de la pagina con SOLO el texto, como vectores (SVG): nitido a cualquier zoom (misma tecnica que Publuu)."""
    dd = fitz.open(pdf); pg = dd[pn]; pg.add_redact_annot(pg.rect, fill=False)
    pg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_REMOVE, graphics=fitz.PDF_REDACT_LINE_ART_REMOVE_IF_TOUCHED, text=fitz.PDF_REDACT_TEXT_NONE)
    return pg

def raster(pg, ancho, q, ruta):
    k = ancho / pg.rect.width
    pm = pg.get_pixmap(matrix=fitz.Matrix(k, k), alpha=False)
    Image.frombytes('RGB', (pm.width, pm.height), pm.samples).save(ruta, 'WEBP', quality=q, method=6)

for i in range(len(d)):
    n = i + 1
    pg = sin_texto(i)
    raster(pg, 1600, 82, f'{OUT}/n{n:02d}.webp')      # nNN: fondo del libro (sin texto)
    raster(pg, 2480, 78, f'{OUT}/z{n:02d}.webp')      # zNN: fondo en alta resolucion para Ampliar
    svg = solo_texto(i).get_svg_image(text_as_path=True)
    open(f'{OUT}/s{n:02d}.svg', 'w', encoding='utf-8').write(svg)   # sNN: texto vectorial
    if n == 1: raster(d[0], 1600, 85, '/tmp/_portada_completa.webp')
shutil.copy(pdf, OUT + '/revista.pdf')
# imagen de portada 1200x628: degradado gris, sombra y portada (385x550 en x408,y20)
W, H = 1200, 628
bg = Image.new('RGB', (W, H))
px = bg.load()
for y in range(H):
    for x in range(W):
        dx, dy = (x - W / 2) / (W / 2), (y - H * 0.55) / (H / 2)
        k = min(1, (dx * dx + dy * dy) ** 0.5)
        v = int(236 - 38 * k ** 1.6)
        px[x, y] = (v, v, v)
cov = Image.open('/tmp/_portada_completa.webp').convert('RGB').resize((387, 548), Image.LANCZOS)
sh = Image.new('L', (W, H), 0)
ImageDraw.Draw(sh).ellipse((290, 560, 910, 600), fill=120)
sh = sh.filter(ImageFilter.GaussianBlur(14))
bg.paste((70, 70, 70), (0, 0), sh)
bg.paste(cov, (407, 20))
bg.save(OUT + '/portada.jpg', quality=90)
print(len(d), 'paginas ->', OUT)
