# Estado de la web sacoma.es — 2 de diciembre de 2026

Documento de relevo: lo que hay publicado, cómo se llegó aquí y lo que queda. Se actualiza al final de cada tanda de trabajo.
Instrucciones de trabajo: `CLAUDE.md`. Marcha atrás: `RESTAURAR.md`.

## Qué hay publicado ahora
- **Todo el diseño propio** (portada, Comprar, Vender, Sobre nosotros, Servicios, Testimonios, Contacto, Noticias, Magazine, Herencia, Guías y gastos,
  zonas, noticias, Historia, Pula Golf, Vinyassa, listados, fichas) en ES/EN/DE, cargado desde GitHub Pages mediante cargadores en eGO.
- **Teléfono móvil/WhatsApp +34 672 43 82 92** en las 588 páginas (el botón flotante de eGO se cambió en el editor).
- **Premium** (antes «Luxury»): botón en el menú y mosaico en portada/Comprar; filtra por la etiqueta LUXURY de eGO (id 35115104).
- **Listados**: promociones con la más barata y la más cara + flecha; /inmuebles de 9 en 9 con contador y flechas; resto de 10 en 10.
- **Fichas**: «Inmuebles similares» (3 tarjetas con el estilo del listado) en todas, con respaldo propio cuando eGO no trae.
- **Vinyassa**: página propia con galería del edificio y viviendas con precio y estado (sin fotos por vivienda), contacto en dorado con botones como la web,
  foto actual del equipo y enlace a Google Maps en Ubicación.
- **Revista**: la cabecera usa la portada de la última revista. La web sigue con **Publuu**; el visor propio está hecho pero NO activado.

## Cómo se llegó aquí (resumen)
- **25-26/11** Caída: eGO dejó de servir los archivos propios tras una subida masiva. Se restauró lo nativo (diseño antiguo).
- **28/11** Reconstrucción con VS Code + GitHub: documentos en Pages, cargadores en eGO, 27 páginas nuevas, redirecciones, listados, fichas y noticias,
  copia de seguridad y marcha atrás de tres niveles. Teléfono corregido. Vinyassa recuperada con los renders finales.
- **29-30/11** Etiqueta y botón Premium; ganchos del listado (agrupado y paginación); velocidad de carga; testimonios en móvil.
- **1/12** Textos «Bauarbeiten zu 92 % abgeschlossen» / «Construction work 92% complete» (listado, portada, Comprar, Vinyassa).
- **2/12** «Inmuebles similares» en todas las fichas; cabecera de revista con la última portada; visor propio de revista (pendiente de OK);
  skill `web-sacoma`; Vinyassa: foto del equipo, contacto dorado con botones, mapa.

## Pendientes (decide el propietario)
1. **Visor de revista** (sustituto gratuito de Publuu): revisar las páginas de prueba (`/revista/prueba-es|en|de.html` en github.io) y dar el OK para activarlo en sacoma.es. Hasta entonces, Publuu. Pasos y marcha atrás en la skill `revista-digital-sacoma`.
2. **Vídeo de intro de la web** (20 s, copias 1080p/720p y póster aprobados): decidir dónde va (portada/hero) y subir los mp4 y el póster a eGO (acepta vídeo).
3. **Teléfono antiguo 672 312 089** sigue en la plantilla del newsletter (`WA_NUMBER`) y en el enlace «Chat» de la ficha de Google. El propietario pidió «solo la web»: preguntar antes de tocarlos.
4. **Trabajo del iMac**: el script `copiar-web-del-imac.command` (en la carpeta `CLAUDE` de iCloud) copia a `CLAUDE/imac-web/` lo que haya allí. Cuando se ejecute, comparar archivo a archivo con `site/` y aplicar solo lo más nuevo (lo publicado manda).
5. **Fotos por vivienda de Vinyassa** (1A, 2A, 2B, 3A, 4A, dúplex, garaje): no existen; cuando lleguen, volver a poner las galerías por vivienda.
6. **Favoritos y Comparador**: siguen con el diseño antiguo de eGO (nunca se tocaron).
7. **Página oculta de prueba** `/prueba-diseno` (id 3173412, sin indexar): borrar desde el panel Páginas cuando ya no haga falta para vistas previas.
8. **«Inmuebles similares»**: actualizar `tools/data/similares.json` cuando entren o salgan inmuebles (instrucciones en `tools/data/LEEME.md`).

## Cuidado con
- Varios chats pueden usar este repo. `git status` antes; `git add` de rutas concretas; nunca `git add -A`.
- Un fallo de sintaxis en la configuración de `sch-list.html` desactiva todo el listado sin avisar: validar con JavaScriptCore (`/System/Library/Frameworks/JavaScriptCore.framework/Versions/A/Helpers/jsc`).
- Con el navegador oculto, eGO no ejecuta sus scripts de cabecera ni publica: ver `CLAUDE.md` §3.
- La caché de Pages es de 10 minutos; los cargadores llevan `?v=` solo como ayuda.

## 17/12/2026 — Contenido nativo de respaldo en las zonas (SEO / IA)
- Hallazgo: el cargador del rediseño va en un script que eGO bloquea hasta aceptar cookies; sin cookies y para los bots de IA las páginas nuevas salían vacías (50 de 78 URLs del sitemap ES).
- Hecho: las 13 páginas de zona (/zonas + 12) llevan ahora contenido nativo (H1, textos, precios, preguntas frecuentes, enlaces) dentro de la propia página de eGO, en ES/EN/DE, más meta description. Con cookies aceptadas el rediseño lo sustituye. Publicaciones eGO 5996 y 5997.
- Cómo se genera: `python3 tools/build_nativo.py` (lee `docs/*-sacoma.*.html`, escribe `site/nativo/` y `docs/nativo/`); `build_pages.py` copia `site/nativo`. Cada vez que cambie el texto de una zona, regenerar y volver a cargar el contenido en el editor.
- Pendiente (mismo método): noticias (hub + 8 + detalle), guias-y-gastos, documentacion-venta, historia, herencia-residentes, pula-golf-inversion, vinyassa-palma y las 13 /detalles-de-la-promocion.

## 18/12/2026 — Precios de zonas y contenido nativo en las páginas estáticas
- Precios de las 12 zonas + índices actualizados a **diciembre de 2026** con los 123 inmuebles del listado real (`tools/data/precios-zonas-2026-12-18.json`, `tools/actualizar_precios_zonas.py`). Reglas en el campo `rule` del JSON: zona = municipio (Portocolom = zona), mediana €/m² = precio / superficie construida de la tarjeta (solo apartamentos y casas), «desde» = precio más bajo de la zona. Cambia en tablas, preguntas frecuentes (HTML y JSON-LD) y tarjetas «desde» ES/EN/DE. Ojo: algunas medianas €/m² cambian respecto a las anteriores (p. ej. Calvià 9.070 → 11.540) porque el método anterior no estaba documentado.
- Contenido nativo de respaldo (H1, textos, enlaces, meta description) añadido también a las 16 páginas estáticas: /noticias, 8 noticias, /guias-y-gastos, /documentacion-venta, /historia, /herencia-residentes, /pula-golf-inversion, /vinyassa-palma. Publicación eGO 6046. Generado con `tools/build_nativo.py` (nativo/ en site/ y docs/).
- Actualizar precios cada mes: sacar el listado de /inmuebles (cards), generar el JSON nuevo, `python3 tools/actualizar_precios_zonas.py <json>`, `build_pages.py`, `build_nativo.py`, push y volver a cargar el contenido nativo en las 13 páginas de zona del editor.
- **Pendiente (decisión del propietario):** (1) listados, fichas y promociones (`sx-pre`: `body{opacity:0!important}` + pie oculto) quedan EN BLANCO para quien no ha aceptado cookies, porque el script que los desoculta lo bloquea eGO; propuesta: fallback solo-CSS con temporizador en la cabecera de esas plantillas. (2) Las 13 promociones (`/detalles-de-la-promocion/...`) son una plantilla única con datos de eGO pintados por JS: no admite texto propio por promoción; opciones: mejorar la descripción en el CRM de cada promoción o crear páginas nativas por promoción.

## 18/12/2026 (tarde) — Página en blanco sin cookies: arreglada
- Listados (11 ×3 idiomas), fichas de inmueble y promociones ocultaban toda la página con `<style id="sx-pre">` (opacity 0, pie oculto) y el script que lo quita lo bloquea eGO hasta aceptar cookies → en blanco para quien no acepta.
- Arreglo (publicación eGO 6080): `tools/build_overlays.py` genera ahora reglas con fallback solo-CSS: si el script del cargador NO se ha ejecutado (`html` sin clase `sx-js`) la página se muestra sola a los 3 s (animación sin !important); con el script activo (`html.sx-js`) todo igual que antes (ocultación con !important, pie de eGO oculto). El pie y los enlaces legales siguen visibles sin cookies. 14 plantillas actualizadas: listados 2748181,2864262-67,2897895,3026372,3049862,2857789 (ids de página p81514152201419104… ver editor), fichas/promoción 3148910,2723082,3146082. Marcha atrás: commit `4da2967` (`docs/loaders/_listado.txt`, `_ficha.txt`) o `RESTAURAR.md`.
- Verificado: sin cookies se ven chalets, una ficha y una promoción; con cookies aceptadas el rediseño carga igual (sx-js, sd-on/sl-on, un solo pie).
- Promociones (opción 1): descripciones corregidas preparadas en `tools/data/promociones-descripciones-2026-12-18.json` (11 de 13; Vinyassa y 6 Palma sin cambios). Falta aplicarlas en el CRM de eGO (requiere que el propietario inicie sesión) y confirmar precios/fechas de Allure y Aura.

## 19/12/2026 — El rediseño se ve aunque se rechacen las cookies
- Problema: eGO convierte todo `<script>` de las etiquetas de cabecera en `type="text/plain" data-category="targeting"` y solo lo ejecuta tras «Aceptar». Con «Rechazar» (o sin decidir) se veía la web antigua de eGO.
- Arreglo (publicación eGO 6432, 59 páginas): los cargadores van como `<script type="text/plain" data-category="necessary">` (eGO los ejecuta en `WebApp.CookieDisclaimer.check()` antes de decidir). `tools/build_pages.py` y `tools/build_overlays.py` lo generan así.
- Efecto secundario resuelto: el cargador de página completa hace `document.write` y borraba el aviso de cookies. Ahora espera a que la página original esté leída (DOMContentLoaded), guarda `.cookieDisclaimer` + `#ck-css` + el texto de `#ck-js`, sustituye el documento y los repone (re-ejecutando `ck-js` y `WebApp.CookieDisclaimer.check()` + regla `#ck-show` que lo muestra mientras tenga la clase `isVisible`).
- Verificado con visita nueva: sin decidir y tras «Rechazar» se ve el rediseño (portada, /comprar, zonas, listados, fichas, promociones, redirecciones de /gastos…); con «Aceptar» igual. El aviso de la galleta sale y guarda la decisión.
- Cuidado: el navegador/CDN puede servir HTML antiguo unos minutos (probar con `?nc=1`). Al aceptar en la página que sustituyó el documento no se activan en ESE momento los scripts de analítica (sí en la siguiente página). Privacidad: ahora el navegador pide el diseño a GitHub Pages (github.io, tercero) antes de decidir sobre las cookies: valorar mencionarlo en la política de privacidad.
- Marcha atrás: commits `12940bc`/`0bc22c5` (cargadores anteriores) o `RESTAURAR.md`. Pendiente: aplicar en el CRM las descripciones de promociones y confirmar fechas/precios de Allure y Aura.
