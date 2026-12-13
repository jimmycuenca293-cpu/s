#!/bin/bash
# lg-en-bucaramanga.click: servicio técnico LG solo en Bucaramanga (raíz del dominio).
# Uso: bash build_lg_bucaramanga.sh <carpeta_salida> [dominio] [token_search_console] [telefono]
cd /home/user/s/filtroya-web
OUTD=$1; DOMN=${2:-https://lg-en-bucaramanga.click}
export CST_MARCA=lg CST_RAIZ=bucaramanga CST_INTL=1 CST_SITIO=i_bucaramanga CST_DOM=$DOMN CST_GSC=${3:-} CST_TEL="${4:-+57 320 631 7302}"
rm -rf $OUTD; mkdir -p $OUTD
python3 cst_build.py $OUTD 2>&1 | tail -1
python3 -I cst_galeria_lgb.py $OUTD $DOMN 573206317302 2>&1 | tail -1
python3 -I cst_seo_lgb.py $OUTD $DOMN 573206317302 2>&1 | tail -3
python3 -I cst_zonas_lgb.py $OUTD 2>&1 | tail -2
python3 -I cst_limpieza_lgb.py $OUTD 2>&1 | tail -2
python3 -I cst_arma_lgb.py $OUTD $DOMN 573206317302 2>&1 | grep -v "Deprec\|re.sub" | tail -2
python3 -I cst_dedup_lgb.py $OUTD 2>&1 | grep -v "Deprec\|re.sub\|tag =" | tail -2
echo FIN
