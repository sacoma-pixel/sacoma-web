# sacoma-web — instrucciones para Claude Code

Proyecto de la web sacoma.es de Inmobiliaria Sa Coma (Mallorca, desde 1988). Texto público siempre ES / EN / DE (en ese orden).

## Reglas de texto
- Alemán: siempre con Umlaute (ä, ö, ü) y doble S ("ss"). NUNCA la ß. Revisar antes de entregar.
- Nunca decir gratis/gratuito/kostenlos ni "sin compromiso/unverbindlich" para valoraciones, asesoramiento o visitas.
- Nombres de archivo en ASCII (sin tildes ni ñ).
- Correo de la web: ofi@sacoma.es (a propósito; no cambiarlo). Móvil/WhatsApp correcto: 672 43 82 92.
- Colores: rojo #C93631, naranja de la web #f78300.

## Forma de trabajar
- Lo publicado en sacoma.es manda sobre las copias locales. Antes de editar: `python3 tools/sincronizar_web.py`.
- Antes de subir: `python3 tools/stamp_versions.py` y subir también `versiones-sacoma.html` al final.
- Subir a eGO en tandas de ~20 archivos y verificar HTTP 200 tras cada publicación. No guardar (Save) el editor de eGO junto con subidas de archivos.
- No publicar ni enviar nada sin confirmación del propietario.
