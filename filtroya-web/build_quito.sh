#!/bin/bash
# servicio-tecnico-quito.com: sitio multimarca de una sola ciudad (Quito, Ecuador), con Samsung en la portada.
# Uso: ./build_quito.sh [carpeta_salida] [dominio] [token_search_console] [telefono_con_+]
cd "$(dirname "$0")"
OUTD="${1:-/tmp/quito_site}"
DOM="${2:-https://servicio-tecnico-quito.com}"
GSC="${3:-}"
TEL="${4:-+593 98 039 8179}"
rm -rf "$OUTD"
export CST_CENTRO=1 CST_RAIZ=quito CST_INTL=1 CST_SITIO=i_quito CST_DOM="$DOM" CST_GSC="$GSC" CST_TEL="$TEL"
python3 cst_build.py "$OUTD" || exit 1
python3 cst_quito.py "$OUTD" "$GSC" "$TEL"
