---
name: web-sacoma
description: Reglas generales para editar y publicar contenido en sacoma.es (eGO), empezando por los vídeos de fondo/intro (atributos autoplay muted loop playsinline, versiones 1080p y 720p). Úsala cuando haya que poner un vídeo en una página de la web, preparar una copia comprimida para la web, o cuando el propietario diga «la intro de la web», «vídeo de fondo», «vídeo en la portada». Aquí se irán añadiendo las reglas generales de la web que no tengan skill propia.
---

# Web sacoma.es — reglas generales

(Skill creada el 2026-12-02. Las reglas de los listados están en `listados-promociones-sacoma`. Antes de editar o subir cualquier página: sincronizar local vs. web, y pasar `stamp_versions.py` antes de subir, según las memorias «Sync before edit» y «Version check pages».)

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
- Archivos web: `CLAUDE/videos-heygen/Intro-web-Sa-Coma-16x9-web.mp4` (1920×1080) y `…-web-720p.mp4` (1280×720).

### Alojamiento
- **eGO acepta vídeo** (confirmado por el propietario el 2026-12-02; ya está configurado así en el proyecto Web Sacoma). Subir el mp4 por el flujo normal de eGO (biblioteca de medios / archivos) y usar la URL que devuelva en el `<source>`. No subir ZIPs.
- Subir solo las copias web (1080p y 720p), nunca el render maestro.

### Pendiente
- Crear el `poster` (primer fotograma en JPG) cuando se decida dónde va la intro.
- Decidir dónde se coloca en la página (portada, hero) y en qué idiomas.
