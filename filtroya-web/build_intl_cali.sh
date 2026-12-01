#!/bin/bash
cd /home/user/s/filtroya-web
OUTD=$1; export CST_MARCA=${CST_MARCA:-general-electric}; export CST_RAIZ=cali; rm -rf $OUTD; mkdir -p $OUTD
for s in i_cali:. i_panama:panama i_costarica:costa-rica guatemala:guatemala elsalvador:el-salvador i_bogota:colombia/bogota i_medellin:colombia/medellin i_barranquilla:colombia/barranquilla i_cartagena:colombia/cartagena i_bucaramanga:colombia/bucaramanga i_santamarta:colombia/santa-marta i_valledupar:colombia/valledupar i_ibague:colombia/ibague i_manizales:colombia/manizales i_quito:ecuador/quito i_guayaquil:ecuador/guayaquil chile:chile; do
  site=${s%%:*}; path=${s#*:}
  CST_INTL=1 CST_SITIO=$site python3 cst_build.py $OUTD/$path 2>&1 | tail -1 | sed "s#^#$path: #"
done
python3 cst_intl.py $OUTD $2 2>&1 | tail -2
echo FIN
