---
name: web-sacoma
description: Punto de entrada ÚNICO para todo lo de la web sacoma.es (proyecto ~/sacoma-web, GitHub Pages + eGO). Úsala SIEMPRE que haya que editar, publicar, comprobar o restaurar la web, cambiar textos/diseño/listados/fichas/Premium/Vinyassa, o cuando el propietario diga «la web», «Web Sacoma» o «web 2027». Incluye además las reglas de vídeos de fondo/intro (autoplay muted loop playsinline, 1080p y 720p). Las reglas de listados de promociones están en listados-promociones-sacoma.
---

# Web sacoma.es — punto de entrada único

**Un solo chat y un solo proyecto para la web** (desde el 2/12/2026). Antes de actuar, lee en `~/sacoma-web/`:
`CLAUDE.md` (cómo funciona, flujo, reglas), `ESTADO.md` (qué está publicado y los pendientes) y `RESTAURAR.md` (marcha atrás). Memoria: nota `web-sacoma-unificado`.

## Resumen del sistema
- El diseño está en `~/sacoma-web/site/` y se publica en GitHub Pages (`docs/`, repo `sacoma-pixel/sacoma-web`). eGO solo conserva las páginas nativas y un script cargador en cada una.
- Flujo: editar `site/` → `python3 tools/build_pages.py --base https://sacoma-pixel.github.io/sacoma-web` → `git add` de rutas concretas (nunca `-A`) → commit → push → esperar 1-2 min → **comprobar en la web real** (ES/EN/DE, móvil y escritorio).
- Entrar en el editor de eGO solo para páginas nuevas, cabeceras o elementos nativos; si el navegador está oculto, forzar `document.hidden=false` para publicar.
- Marcha atrás: `tools/interruptor.sh off` → `tools/restaurar-cabeceras.js` → «Restaurar versión anterior».
- Reglas fijas: ES→EN→DE; alemán sin ß; nunca «gratis/sin compromiso»; móvil 672 43 82 92; correo web ofi@sacoma.es; lo publicado manda.

# Reglas generales de contenido y vídeo

(Skill creada el 2026-12-02 y ampliada como punto de entrada único. Las reglas de los listados están en `listados-promociones-sacoma`. Las memorias «Sync before edit» y «Version check pages» describen el sistema antiguo de archivos de eGO y ya no se aplican.)

## Vídeos en la web (intro, fondo, portada)

### Atributos obligatorios del `<video>`
Todo vídeo que arranca solo, sin sonido y en bucle lleva **siempre**:

```html
<video autoplay muted loop playsinline preload="metadata" poster="POSTER.jpg">
  <source src="URL-DEL-VIDEO.mp4" type="video/mp4">
</video>
```

- `autoplay` **solo funciona si va con `muted`**: sin `muted` los navegadores lo bloquean.
- `playsinline`: sin él, el iPhone lo abre a pantalla completa en vez de reproducirlo dentro de la página.
- `loop`: bucle continuo. No poner `controls` en vídeos de fondo.
- El archivo no debe llevar pista de audio (`-an` al comprimir).
- `poster`: imagen del primer fotograma, para que no salga un hueco negro mientras carga.
- Móvil: `<source media="…">` **no funciona** en `<video>`. Para servir el 720p en móvil, elegir el archivo con un pequeño script (`matchMedia("(max-width: 768px)")`) antes de que cargue.

### Archivos y compresión
- El render maestro (1080p, ~67 MB) **no se sube a la web**; es solo la copia de trabajo.
- Copia web 1080p: H.264, `-an`, `-crf 28 -maxrate 3500k -bufsize 7000k`, `-pix_fmt yuv420p -profile:v high -movflags +faststart` (~6 MB para 20 s).
- Copia móvil 720p: igual con `scale=1280:720`, `-crf 27 -maxrate 2000k` (~3 MB para 20 s).
- `+faststart` es obligatorio: permite que empiece a reproducirse antes de descargar todo el archivo.
- Objetivo: la intro de la portada no debería pasar de ~6 MB en escritorio ni ~3 MB en móvil.

### Intro actual (2026-12-01)
- Proyecto HyperFrames: `CLAUDE/videos-heygen/intro-web` (clips Kling de Descargas iCloud, fundidos encadenados, logo blanco al final, sin texto ni música, 20 s, 16:9).
- Archivos web (en `CLAUDE/videos-heygen/`): `Intro-web-Sa-Coma-16x9-web.mp4` (1920×1080, 5,8 MB), `Intro-web-Sa-Coma-16x9-web-720p.mp4` (1280×720, 3,3 MB) y el póster `Intro-web-Sa-Coma-poster.jpg` (1920×1080, 273 KB, aprobado por el propietario el 2026-12-02: primer fotograma del vídeo, vista aérea de Palma, sin logo ni texto).
- Póster de otro vídeo: primer fotograma exacto, para que no haya salto al arrancar: `ffmpeg -i VIDEO.mp4 -vf "select=eq(n\,0)" -frames:v 1 -q:v 14 -pix_fmt yuvj420p -huffman optimal poster.jpg` (~250–300 KB; no bajar de ahí si el plano tiene mucho detalle).

### Alojamiento
- **eGO acepta vídeo** (confirmado por el propietario el 2026-12-02; ya está configurado así en el proyecto Web Sacoma). Subir el mp4 por el flujo normal de eGO (biblioteca de medios / archivos) y usar la URL que devuelva en el `<source>`. No subir ZIPs.
- Subir solo las copias web (1080p y 720p), nunca el render maestro.

### Pendiente
- Decidir dónde se coloca la intro en la página (portada, hero) y en qué idiomas.
- Subir a eGO los dos mp4 y el póster, y poner las URLs que devuelva en el `<video>` (nada subido todavía).
