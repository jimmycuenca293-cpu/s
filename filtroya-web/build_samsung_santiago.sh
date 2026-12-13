#!/bin/bash
# Samsung Santiago de Chile: sitio completo + SEO local ampliado.
# Uso: bash build_samsung_santiago.sh <carpeta_salida> <dominio> <token_search_console> [telefono_con_+] [sameAs_https_separados_por_coma]
cd "$(dirname "$0")"
OUTD=$1; DOM=${2:-https://serviciotecnicosamsungsantiago.cl}; GSC=$3; TEL=${4:-+56 9 8317 6106}
WA=$(echo "$TEL" | tr -dc '0-9')
SAMEAS=${5:-}   # perfiles reales separados por coma (Google Business Profile, Facebook, Instagram...); opcional
rm -rf "$OUTD"; mkdir -p "$OUTD"
CST_MARCA=samsung CST_RAIZ=chile CST_INTL=1 CST_SITIO=chile CST_DOM=$DOM CST_GSC=$GSC CST_TEL="$TEL" python3 cst_build.py "$OUTD" 2>&1 | tail -2
python3 -I cst_seo_scl.py "$OUTD" "$DOM" "$WA" 2>&1 | tail -3
python3 -I cst_limpieza_scl.py "$OUTD" 2>&1 | tail -2
python3 -I cst_dedup_scl.py "$OUTD" 2>&1 | tail -2
python3 -I cst_agentes_scl.py "$OUTD" "$DOM" "$WA" "$SAMEAS" 2>&1 | tail -3
echo FIN
