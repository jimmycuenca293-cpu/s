#!/bin/bash
# servicio-tecnico-en-cartagena.com: sitio MULTIMARCA de una sola ciudad (Cartagena, Colombia).
# Uso: bash build_cartagena.sh <carpeta_salida> <dominio> <token_search_console[,token2]> [telefono_con_+]
cd "$(dirname "$0")"
OUTD=$1; DOM=${2:-https://servicio-tecnico-en-cartagena.com}; GSC=$3; TEL=${4:-+57 301 381 0242}
rm -rf "$OUTD"; mkdir -p "$OUTD"
CST_CENTRO=1 CST_RAIZ=cartagena CST_INTL=1 CST_SITIO=i_cartagena CST_DOM=$DOM CST_GSC=$GSC CST_TEL="$TEL" python3 cst_build.py "$OUTD" 2>&1 | tail -1
python3 cst_cartagena.py "$OUTD" "$GSC" "$TEL" 2>&1 | tail -8
echo FIN
