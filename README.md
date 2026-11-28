# sacoma-web — sacoma.es en Visual Studio Code

Proyecto local con todas las páginas propias de sacoma.es (ES/EN/DE), recreadas desde la última copia buena
(25/11/2026 22:06, antes de la caída). Se edita aquí y después se publica en eGO.

## Carpetas
- `site/` — las páginas (.html) y sus imágenes (.webp). Es lo que se sube a eGO.
- `tools/` — scripts: `stamp_versions.py` (antes de subir), `sincronizar_web.py` (compara con la web publicada), `build_zonas.py`, `luxury/`.
- `referencia/copia-2026-11-23/` — copia de seguridad del 23/11 (páginas tal como las servía eGO, fichas, sitemap). Solo consulta; no está en git.
- `.vscode/` — ajustes y tareas (menú Terminal > Ejecutar tarea).

## Paso a paso
1. Abrir la carpeta `sacoma-web` en VS Code (Archivo > Abrir carpeta).
2. Ver la web en local: Terminal > Ejecutar tarea > "Ver la web en local" y abrir http://localhost:8080/inicio-sacoma.html
3. Editar páginas en `site/`. Cada cambio queda registrado con git (Control de código fuente).
4. Antes de subir: tarea "Estampar versiones" y tarea "Buscar la letra ß".
5. Subir a eGO en tandas de ~20 archivos y comprobar que cada archivo responde 200 (ver incidente 25/11).

## Reglas
Ver `CLAUDE.md`.
