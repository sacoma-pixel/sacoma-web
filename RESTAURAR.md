# Cómo volver atrás (plan de restauración)

Estado guardado antes del rediseño: `respaldo/estado-ego-2026-11-28.md` (38 páginas, todas con cabecera vacía), copia de lo que servía la web en
`referencia/copia-web-2026-11-28/` (508 páginas) y la etiqueta git `antes-rediseno-2026-11-28`.

## 1. Apagado inmediato de TODO el rediseño (1-2 minutos, sin tocar eGO)
    tools/interruptor.sh off
Cada página nativa vuelve a mostrar su contenido antiguo de eGO. Para encenderlo otra vez: `tools/interruptor.sh on`.

## 2. Volver una sola página
En el editor de eGO: página > Configuración > "Etiquetas de cabecera": dejarla VACÍA, Guardar y Publicar.
(Las 38 páginas originales tenían la cabecera vacía.)

## 3. Último recurso
En el editor de eGO > Publicaciones > "Restaurar versión anterior" hasta la publicación `52cff269523376ba4455ba6546997c3a`
(la anterior a todos estos cambios). Ojo: restaurar fue lento en la caída del 25/11; usar primero 1 y 2.
