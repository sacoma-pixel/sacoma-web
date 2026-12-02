# sacoma-web — instrucciones para Claude Code (chat único de la web de Inmobiliaria Sa Coma)

Este proyecto es **toda** la web sacoma.es (ES / EN / DE). Desde el 2/12/2026 hay UN solo chat de trabajo para la web.
Estado actual y pendientes: `ESTADO.md`. Cómo volver atrás: `RESTAURAR.md`. Skill: `web-sacoma`. Memoria: nota `web-sacoma-unificado`.

## 1. Cómo funciona la web (léelo antes de tocar nada)
- **eGO** (Real Estate CRM + editor de páginas) aloja la web y sirve los listados, las fichas, el menú nativo y el dominio.
  Sus archivos propios dejaron de servirse el 25/11 (incidente), así que **ya no se suben archivos a eGO**.
- **El diseño vive aquí**, en `site/` (HTML fuente por idioma + imágenes `.webp`), y se publica en **GitHub Pages**
  (`https://sacoma-pixel.github.io/sacoma-web/`, carpeta `docs/`, repo público `sacoma-pixel/sacoma-web`).
- **Cargadores:** cada página nativa de eGO lleva en «Etiquetas de cabecera» (`headTags`) un script corto que descarga su documento de Pages y lo
  muestra con `document.write` (la dirección no cambia: `/vender`, `/comprar`…). Si falla, se ve el contenido antiguo de eGO.
- **Capas** sobre las páginas dinámicas de eGO: `docs/sch-menu.html` (menú/cabecera/pie), `sch-list.html` (listados), `sch-detail.html` (fichas).
  Las cargan los cargadores `docs/loaders/_listado.txt`, `_ficha.txt`, `_noticia-detalle.txt`.
- **Mapa de páginas:** `tools/mapa.py` (agrupa ES/EN/DE por hreflang; páginas nativas existentes con su id de eGO; las nuevas se crearon ocultas del menú).
- Todo lo que se ve en pantalla sale de `docs/`. **No editar `docs/` a mano**: se regenera.

## 2. Flujo de trabajo normal (no hace falta entrar en eGO)
1. `git status` y `git pull` (otros chats pueden haber tocado el repo).
2. Editar en `site/` (o ejecutar el `tools/patch_*.py` que corresponda; son idempotentes).
3. `python3 tools/build_pages.py --base https://sacoma-pixel.github.io/sacoma-web` (llama también a `build_overlays.py`).
4. **`git add` solo de las rutas concretas** (nunca `git add -A`: otro chat publicó trabajo a medias así el 2/12), `git commit`, `git push`.
5. Esperar 1-2 min (la caché de Pages es de 10 min) y **comprobar en la web real** (ES, EN y DE, móvil y escritorio). Nunca decir «está subido» sin verlo.
- Clave SSH de despliegue ya instalada: `git push` funciona sin pedir nada al propietario. No escribir contraseñas ni tokens.
- Vista previa local: `python3 -m http.server 8771 --directory docs`.
- Páginas con foto o dato que falta: no inventar. Quitar el elemento (como en Vinyassa) y avisar.

## 3. Cuándo SÍ hay que entrar en el editor de eGO
Crear una página nativa nueva, cambiar sus `headTags` o cambiar elementos nativos (p. ej. el botón flotante de WhatsApp).
- Editor: `admin.egorealestate.com/WebSiteEditor/edit/9593` (el propietario inicia sesión; nunca teclear sus credenciales; no cerrar la pestaña mientras se trabaja).
- Receta: `Editor.TemplateManager.addNewTemplate(...)` para añadir página; propiedades con `p.title.setLingo(v,'ES-ES'|'EN-GB'|'DE-DE')`;
  `Editor.save()` y `Editor.publish(true)`. Seguimiento: `/egocore/WebsiteBuilder/PublicationQueue/Status?id=9593&includeRollbackTarget=false`.
- **Trampa:** si la pestaña del navegador está oculta (`document.hidden`), `Editor.publish` se queda en «Cargando» y no registra nada. Antes:
  `Object.defineProperty(document,'hidden',{get:()=>false})` y lo mismo con `visibilityState`.
- No reproducir la API de eGO con tokens desde la página (el sistema lo bloquea). No usar «Cruzar con oportunidades» ni correos automáticos de eGO.
- Publicar en la web es acción pública: hacerlo con el permiso del propietario (la serie ya aprobada no se vuelve a preguntar; lo nuevo sí).

## 4. Volver atrás (ver `RESTAURAR.md`)
1. `tools/interruptor.sh off` (apaga el rediseño en 1-2 min, sin tocar eGO) / `on`.
2. `tools/restaurar-cabeceras.js` (consola del editor): vacía la cabecera de las 38 páginas originales y publica = estado de eGO anterior.
3. Última opción: «Restaurar versión anterior» en eGO. Etiquetas git: `antes-rediseno-2026-11-28`, `rediseno-publicado-2026-11-28`, `rediseno-completo-2026-11-28`.

## 5. Reglas de contenido (valen siempre)
- Texto público en **ES → EN → DE**, tono cálido y narrativo, profesional y honesto.
- **Alemán:** siempre con Umlaute (ä, ö, ü) y doble S («ss»). **NUNCA la ß.** Revisar antes de entregar.
- Nunca «gratis / gratuito / kostenlos / free» ni «sin compromiso / unverbindlich» para valoraciones, asesoramiento, cálculos o visitas.
- Contacto: móvil/WhatsApp **+34 672 43 82 92**; oficina +34 971 811 758; correo de la web **ofi@sacoma.es** (a propósito, no cambiarlo).
- Colores: rojo #C93631 (marca), naranja web #f78300, dorado Vinyassa #a8834a. Nombres de archivo en ASCII.
- Listados: una promoción con muchas unidades muestra **solo la más barata y la más cara**, cada una con la flecha «+N viviendas más…»; /inmuebles pagina de 9 en 9 y los demás de 10 (el gancho `__slFull` del cargador `_listado` lo hace posible; si los listados vuelven a mostrar todo, comprobar que sigue ahí).
- Noticias: la más nueva primero (hub, portada, tarjetas relacionadas). Reseñas de Google: las más nuevas primero y actualizar el número de reseñas.
- Datos de un inmueble que no conozcas (características, exclusiva, precio, disponibilidad): **comprobarlos tú en sacoma.es/eGO** antes de preguntar. Lo publicado manda sobre tus copias.
- Botón público **Premium** = etiqueta LUXURY de eGO (id 35115104) → `/inmuebles?lbl=35115104`. La página «Luxury» antigua se descartó.
- «Inmuebles similares» en todas las fichas: respaldo en `tools/data/similares.json` (se actualiza según `tools/data/LEEME.md` cuando entran o salen inmuebles).

## 6. Herramientas (`tools/`)
`build_pages.py`, `build_overlays.py`, `build_embed.py`, `mapa.py` (generación) · `patch_luxury.py`, `patch_similares.py`, `patch_testimonios_movil.py`,
`patch_revista_hero.py` (cambios idempotentes sobre `site/`) · `build_similares.py` · `interruptor.sh`, `restaurar-cabeceras.js` (marcha atrás) ·
`vinyassa_nativo.flag` (los enlaces de Vinyassa van a su página propia). `stamp_versions.py` y `sincronizar_web.py` son del sistema antiguo de archivos: ya no hacen falta.

## 7. Qué NO es de este proyecto
Revista mensual en papel, newsletter semanal, folletos, redes sociales, vídeos y fichas de propiedades tienen su propio trabajo (agentes/skills).
Aquí solo se toca la web; si un cambio de la web exige algo de ellos, se avisa.
