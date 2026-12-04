#!/bin/bash
# centrodereparacion.com: TODAS las marcas en cada ubicación; portada = Samsung Costa Rica.
# Uso: bash build_centro.sh <carpeta_salida> [tokens_search_console]
cd /home/user/s/filtroya-web
OUTD=$1; export CST_CENTRO=1 CST_RAIZ=costarica CST_LATAM=1; rm -rf $OUTD; mkdir -p $OUTD
for s in i_costarica:. i_panama:panama chile:chile guatemala:guatemala elsalvador:el-salvador i_cali:colombia/cali i_bogota:colombia/bogota i_medellin:colombia/medellin i_barranquilla:colombia/barranquilla i_cartagena:colombia/cartagena i_bucaramanga:colombia/bucaramanga i_santamarta:colombia/santa-marta i_valledupar:colombia/valledupar i_ibague:colombia/ibague i_manizales:colombia/manizales i_quito:ecuador/quito i_guayaquil:ecuador/guayaquil; do
  site=${s%%:*}; path=${s#*:}
  CST_INTL=1 CST_SITIO=$site python3 cst_build.py $OUTD/$path 2>&1 | tail -1 | sed "s#^#$path: #"
done
python3 cst_centro.py $OUTD $2 2>&1 | tail -3
echo FIN
