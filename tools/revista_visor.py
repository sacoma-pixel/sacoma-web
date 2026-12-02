#!/usr/bin/env python3
"""Revista mensual -> visor propio (efecto pasar pagina, sin Publuu).
Uso: python3 tools/revista_visor.py "<ruta al PDF A4 de la revista>"
Genera en site/revista/: p01..pNN.webp (paginas) y h01..hNN.webp (alta resolucion para Ampliar), revista.pdf (descarga) y portada.jpg (imagen 1200x628 con la portada,
misma composicion que la antigua imagen de Publuu: asi el CSS de recorte de las paginas no cambia).
Despues: python3 tools/build_pages.py --base https://sacoma-pixel.github.io/sacoma-web ; git add -A ; git commit ; git push.
"""
import sys, os, glob, shutil
import fitz
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'revista')
pdf = sys.argv[1]
d = fitz.open(pdf)
for f in glob.glob(OUT + '/[ph][0-9][0-9].webp'): os.remove(f)
for i, pg in enumerate(d, 1):
    # pNN: pagina del libro (1600 px de ancho); hNN: alta resolucion para "Ampliar" (2480 px = 300 ppp en A4)
    for pre, ancho, q in (('p', 1600, 82), ('h', 2480, 80)):
        k = ancho / pg.rect.width
        pm = pg.get_pixmap(matrix=fitz.Matrix(k, k), alpha=False)
        Image.frombytes('RGB', (pm.width, pm.height), pm.samples).save(f'{OUT}/{pre}{i:02d}.webp', 'WEBP', quality=q, method=6)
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
cov = Image.open(f'{OUT}/p01.webp').convert('RGB').resize((387, 548), Image.LANCZOS)
sh = Image.new('L', (W, H), 0)
ImageDraw.Draw(sh).ellipse((290, 560, 910, 600), fill=120)
sh = sh.filter(ImageFilter.GaussianBlur(14))
bg.paste((70, 70, 70), (0, 0), sh)
bg.paste(cov, (407, 20))
bg.save(OUT + '/portada.jpg', quality=90)
print(len(d), 'paginas ->', OUT)
