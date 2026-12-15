set -e
S=/tmp/claude-0/s/136459867347/scratchpad
cd /home/user/s/filtroya-web && rm -rf /tmp/ads_new && ADS_FOTOS=/tmp/sr/fotos ADS_SALIDA=/tmp/ads_new python3 ads_marcas.py 2>&1 | tail -1
rm -rf /tmp/out25 && cp -a /tmp/ph25/public_html /tmp/out25 && rm -f /tmp/out25/purofiltro-data/pedidos.sqlite*
python3 -I $S/patch25.py /tmp/out25 >/dev/null; python3 -I $S/patch25b.py /tmp/out25 >/dev/null; python3 -I $S/patch25c.py /tmp/out25; python3 -I $S/patch25d.py /tmp/out25; python3 -I $S/patch25e.py /tmp/out25
cp -a /tmp/ads_new/purofiltro-marca/. /tmp/out25/purofiltro-marca/; cp -a /tmp/ads_new/purofiltro-filtro/. /tmp/out25/purofiltro-filtro/
cp /tmp/ads_new/purofiltro-img/esc-* /tmp/out25/purofiltro-img/
for f in /tmp/sr/fotos/*-o.jpg /tmp/sr/fotos/*-o.webp /tmp/sr/fotos/*-o-400.webp; do cp "$f" /tmp/out25/purofiltro-img/; done
cp /tmp/leeme25.txt /tmp/out25/LEEME-ACTUALIZACION.txt
