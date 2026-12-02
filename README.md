# sacoma-web — la web de Inmobiliaria Sa Coma (sacoma.es)

Proyecto único de la web en ES / EN / DE. El diseño se edita aquí y se publica en GitHub Pages; eGO sirve las páginas nativas con un cargador en cada una.

- **Instrucciones y flujo de trabajo:** `CLAUDE.md`
- **Estado actual y pendientes:** `ESTADO.md`
- **Volver atrás:** `RESTAURAR.md`

Carpetas: `site/` (fuentes), `docs/` (lo publicado; se regenera), `tools/` (generadores y parches), `respaldo/` (estado de eGO antes del rediseño), `referencia/` (copias de seguridad; fuera de git).

Vista previa local: `python3 -m http.server 8771 --directory docs`
Publicar: `python3 tools/build_pages.py --base https://sacoma-pixel.github.io/sacoma-web`, `git add` de rutas concretas, commit, push.
