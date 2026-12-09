#!/bin/bash
# servicioreparacionpanama.com: todas las marcas en Ciudad de Panamá; portada = Electrolux.
# Uso: bash build_panama.sh <carpeta_salida> [tokens_search_console]
cd /home/user/s/filtroya-web
OUTD=$1; export CST_CENTRO=1 CST_MULTI_PA=1 CST_RAIZ=panama CST_INTL=1 CST_SITIO=i_panama
rm -rf $OUTD; mkdir -p $OUTD
python3 cst_build.py $OUTD 2>&1 | tail -1
python3 cst_panama.py $OUTD ${2:-IASNKpyJbeGbh4R6xHN5xZlrCSTla5u-ulsLRO31Xz0} 2>&1 | tail -6
echo FIN
