#!/bin/bash
# whirlpoolenbucaramanga.click: servicio técnico Whirlpool solo en Bucaramanga (raíz del dominio).
# Uso: bash build_whirlpool_bucaramanga.sh <carpeta_salida> [dominio] [token_search_console] [telefono]
cd /home/user/s/filtroya-web
OUTD=$1; DOMN=${2:-https://whirlpoolenbucaramanga.click}
export CST_MARCA=whirlpool CST_RAIZ=bucaramanga CST_INTL=1 CST_SITIO=i_bucaramanga CST_DOM=$DOMN CST_GSC=${3:-} CST_TEL="${4:-+57 301 381 0242}"
rm -rf $OUTD; mkdir -p $OUTD
python3 cst_build.py $OUTD 2>&1 | tail -1
python3 -I cst_galeria_wbga.py $OUTD $DOMN 2>&1 | tail -1
python3 -I cst_seo_wbga.py $OUTD $DOMN 573013810242 2>&1 | tail -3
python3 -I cst_productos_wbga.py $OUTD $DOMN 573013810242 2>&1 | tail -2
python3 -I cst_zonas_wbga.py $OUTD 2>&1 | tail -2
python3 -I cst_limpieza_wbga.py $OUTD 2>&1 | tail -2
python3 -I cst_arma_wbga.py $OUTD $DOMN 573013810242 2>&1 | tail -2
python3 -I cst_dedup_wbga.py $OUTD 2>&1 | tail -2
echo FIN
