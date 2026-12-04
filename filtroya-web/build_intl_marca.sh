#!/bin/bash
# Uso: bash build_intl_marca.sh <marca> <carpeta_salida> [tokens_search_console]   (Panamá en la raíz; 7 países y 16 ciudades)
cd /home/user/s/filtroya-web
OUTD=$2; export CST_MARCA=$1; export CST_RAIZ=panama; export CST_LATAM=1; rm -rf $OUTD; mkdir -p $OUTD
for s in i_panama:. chile:chile i_costarica:costa-rica guatemala:guatemala elsalvador:el-salvador i_cali:colombia/cali i_bogota:colombia/bogota i_medellin:colombia/medellin i_barranquilla:colombia/barranquilla i_cartagena:colombia/cartagena i_bucaramanga:colombia/bucaramanga i_santamarta:colombia/santa-marta i_valledupar:colombia/valledupar i_ibague:colombia/ibague i_manizales:colombia/manizales i_quito:ecuador/quito i_guayaquil:ecuador/guayaquil; do
  site=${s%%:*}; path=${s#*:}
  CST_INTL=1 CST_SITIO=$site python3 cst_build.py $OUTD/$path 2>&1 | tail -1 | sed "s#^#$path: #"
done
python3 cst_intl.py $OUTD $3 2>&1 | tail -2
echo FIN
