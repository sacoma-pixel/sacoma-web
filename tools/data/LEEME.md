# Datos de "Inmuebles similares" (respaldo)

Cuando eGO no devuelve inmuebles similares en una ficha, `sch-detail.html` los elige a partir de `similares.json`
(municipio, tipo, precio, habitaciones) y descarta los que ya no estan en el sitemap vivo (sin enlaces rotos).

## Como actualizar (cuando entren o salgan inmuebles)
1. Abrir en el navegador `/inmuebles`, `/en-gb/properties` y `/de-de/immobilien` (esperar a que cargue el listado agrupado).
2. En cada una ejecutar la extraccion (ver el historial: JS que recorre `.sl-list .propertyBasicList .propertyItem` y `window.__slP.Properties`) y guardar el JSON en `tools/data/raw/{es,en,de}.json`.
3. `python3 tools/build_similares.py` y despues `python3 tools/build_overlays.py --base https://sacoma-pixel.github.io/sacoma-web`.
Mientras no se actualice, los inmuebles nuevos simplemente no aparecen como sugeridos y los retirados se filtran solos.
