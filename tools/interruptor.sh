#!/bin/bash
# Interruptor de emergencia del rediseño.
#   tools/interruptor.sh off  -> todas las paginas vuelven al contenido antiguo de eGO (1-2 min, sin tocar eGO)
#   tools/interruptor.sh on   -> vuelve el rediseño
cd "$(dirname "$0")/.." || exit 1
BASE=https://sacoma-pixel.github.io/sacoma-web
case "$1" in
  off) python3 tools/build_pages.py --base $BASE --off && msg="INTERRUPTOR: apagar rediseño";;
  on)  python3 tools/build_pages.py --base $BASE && msg="INTERRUPTOR: encender rediseño";;
  *) echo "uso: $0 on|off"; exit 1;;
esac
git add docs && git commit -qm "$msg" && git push
