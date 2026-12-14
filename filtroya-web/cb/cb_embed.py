# -*- coding: utf-8 -*-
"""Mete los catálogos Samsung y LG (cb_build.py) dentro de la tienda con pasarela (zip "public_html").

Uso:  python3 -I cb_embed.py <carpeta_tienda_original> <carpeta_salida> [samsung|lg ...]

- Copia la tienda tal cual a <carpeta_salida> (las URL existentes no cambian).
- Genera cada catálogo bajo /filtro-samsung/ y /filtro-lg/ (nombre de URL nuevo).
- A cada página nueva le pone lo mismo que lleva la tienda: Tag Manager, Píxel de Meta, verificación de
  Search Console y eventos (whatsapp, cobertura_ciudad, ViewContent, Contact). Los IDs se leen de la propia
  tienda (config.sample.php y lib.php), no se guardan en git.
- Ajustes mínimos a la tienda: robots.php, llms.php y el pie (enlaces a los catálogos).
- No incluye datos vivos: pedidos.sqlite, config.php, registros. config.sample.php no se toca.
- Rehace el pago de carrito.php en 4 pasos (tienda_pasos.py).
"""
import os, re, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
MARCAS = {"samsung": ("filtro-samsung", "Samsung"), "lg": ("filtro-lg", "LG")}
EXT_TXT = (".html", ".css", ".js", ".json", ".xml", ".txt", ".svg")


def leer(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def escribir(p, t):
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)


def ajustes_tienda(raiz):
    cs = leer(os.path.join(raiz, "filtrosnevecones-api", "config.sample.php"))
    lib = leer(os.path.join(raiz, "filtrosnevecones-api", "lib.php"))
    g = lambda k: (re.search(r"'%s'\s*=>\s*'([^']*)'" % k, cs) or [0, ""])[1]
    dom = g("dominio").rstrip("/")
    gtm = re.sub(r"[^A-Z0-9\-]", "", g("gtm").upper())
    gsc = re.sub(r"[^A-Za-z0-9_\-]", "", g("google_verificacion"))
    ga4 = re.sub(r"[^A-Z0-9\-]", "", g("ga4").upper())
    px = (re.search(r"\['meta_pixel'\]\s*\?\?\s*'(\d+)'", lib) or [0, ""])[1]
    if not dom.startswith("https://"):
        sys.exit("no encontré el dominio (https) en config.sample.php")
    return dict(dom=dom, gtm=gtm, gsc=gsc, ga4=ga4, px=px)


TRACK_JS = r"""/* Eventos de los catálogos: mismos nombres que la tienda (whatsapp) para que Tag Manager los tome igual. */
(function(){
  "use strict";
  var dl=window.dataLayer=window.dataLayer||[];
  var M=%(marca)s;
  document.addEventListener("click",function(e){
    var a=e.target.closest&&e.target.closest('a[href*="wa.me/"]');
    if(!a)return;
    dl.push({event:"whatsapp",ubicacion:a.classList.contains("fwa")?"boton_flotante":"enlace",pagina:location.pathname,marca:M});
    try{if(window.fbq)fbq("track","Contact",{content_name:M})}catch(x){}
  },true);
  document.addEventListener("DOMContentLoaded",function(){
    try{
      document.querySelectorAll('script[type="application/ld+json"]').forEach(function(s){
        var j;try{j=JSON.parse(s.textContent)}catch(x){return}
        (j["@graph"]||[j]).forEach(function(n){
          if(n["@type"]==="Product"){
            var id=String(n.sku||n.mpn||n.name);
            dl.push({event:"view_item",marca:M,item_id:id,item_name:n.name});
            if(window.fbq)fbq("track","ViewContent",{content_type:"product",content_ids:[id],content_name:n.name});
          }
        });
      });
    }catch(x){}
  });
  document.addEventListener("click",function(e){
    var f=e.target.closest&&e.target.closest("form");
    if(f&&f.getAttribute("role")==="search"&&window.fbq)try{fbq("track","Search")}catch(x){}
  },true);
})();
"""


def cabeza(aj, base, marca):
    h = ""
    if aj["gsc"]:
        h += '<meta name="google-site-verification" content="%s">' % aj["gsc"]
    if aj["gtm"]:
        h += ("<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
              "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
              "j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})"
              "(window,document,'script','dataLayer','%s');</script>" % aj["gtm"])
    if aj["ga4"]:
        h += ('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script><script>window.dataLayer=window.dataLayer||[];'
              'function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","%s");</script>' % (aj["ga4"], aj["ga4"]))
    if aj["px"]:
        h += ("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
              "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;"
              "s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');"
              "fbq('init','%s');fbq('track','PageView');</script>" % aj["px"])
    h += '<script defer src="%s/cb-track.js"></script>' % base
    return h


def cuerpo(aj):
    if not aj["gtm"]:
        return ""
    return ('<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=%s" height="0" width="0" '
            'style="display:none;visibility:hidden"></iframe></noscript>' % aj["gtm"])


def prefijar_html(t, base):
    t = re.sub(r'\b(href|src|action|poster|data-src)="/(?!/)', r'\1="%s/' % base, t)
    t = re.sub(r"\b(href|src|action)='/(?!/)", r"\1='%s/" % base, t)

    def sset(m):
        return 'srcset="' + re.sub(r"(^|,\s*)/(?!/)", lambda k: k.group(1) + base + "/", m.group(1)) + '"'
    t = re.sub(r'srcset="([^"]*)"', sset, t)
    t = re.sub(r"url\((['\"]?)/(?!/)", lambda m: "url(" + m.group(1) + base + "/", t)
    return t


def construir(marca, aj, raiz_salida):
    carpeta, nombre = MARCAS[marca]
    base = "/" + carpeta
    dest = os.path.join(raiz_salida, carpeta)
    tmp = dest + "__tmp"
    for d in (dest, tmp):
        shutil.rmtree(d, ignore_errors=True)
    env = dict(os.environ, CB_MARCA=marca, CB_DOM=aj["dom"] + base)
    env.pop("CB_GSC", None)
    subprocess.run([sys.executable, os.path.join(AQUI, "cb_build.py"), tmp], env=env, check=True, cwd=AQUI)
    n = 0
    for r, _, fs in os.walk(tmp):
        for f in fs:
            p = os.path.join(r, f)
            if not f.endswith(EXT_TXT):
                continue
            t = leer(p)
            if f.endswith(".html"):
                t = prefijar_html(t, base)
                ant = '(<head[^>]*>)' if re.search(r"<head[ >]", t) else '(<meta charset="utf-8">)'  # la 404 no trae <head>
                assert re.search(ant, t), p
                t = re.sub(ant, lambda m: m.group(1) + cabeza(aj, base, nombre), t, count=1)
                t = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + cuerpo(aj), t, count=1)
                n += 1
            elif f.endswith(".css"):
                t = re.sub(r"url\((['\"]?)/(?!/)", lambda m: "url(" + m.group(1) + base + "/", t)
            elif f.endswith(".js"):
                t = t.replace("fetch('/ciudades.json')", "fetch('%s/ciudades.json')" % base).replace("fetch('/productos.json')", "fetch('%s/productos.json')" % base)
            elif f.endswith(".json"):
                t = re.sub(r'("(?:u|img)":")/(?!/)', r"\1%s/" % base, t)
            escribir(p, t)
    os.remove(os.path.join(tmp, "robots.txt"))  # manda el robots.php de la tienda
    escribir(os.path.join(tmp, "cb-track.js"), TRACK_JS % {"marca": '"%s"' % nombre})
    escribir(os.path.join(tmp, ".htaccess"),
             "DirectoryIndex index.html\nErrorDocument 404 %s/404.html\nOptions -Indexes\n"
             "<IfModule mod_deflate.c>\n  AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml text/plain application/xml\n</IfModule>\n"
             "<IfModule mod_expires.c>\n  ExpiresActive On\n  ExpiresByType image/webp \"access plus 30 days\"\n  ExpiresByType image/jpeg \"access plus 30 days\"\n"
             "  ExpiresByType image/svg+xml \"access plus 30 days\"\n  ExpiresByType text/css \"access plus 7 days\"\n  ExpiresByType application/javascript \"access plus 7 days\"\n</IfModule>\n" % base)
    os.rename(tmp, dest)
    print(f"{nombre}: {n} páginas en {base}/")


def editar(p, a, b, vez=1):
    t = leer(p)
    if b in t:
        return
    assert t.count(a) == vez, (p, t.count(a), a[:60])
    escribir(p, t.replace(a, b, 1))


def ajustar_tienda(raiz, marcas):
    # 1) lo que no debe viajar en el zip: pedidos reales, config y registros
    for rel in ("filtrosnevecones-data/pedidos.sqlite", "filtrosnevecones-data/pedidos.sqlite-wal", "filtrosnevecones-data/pedidos.sqlite-shm",
                "filtrosnevecones-data/ultima-reconciliacion.txt", "filtrosnevecones-api/config.php"):
        try:
            os.remove(os.path.join(raiz, rel))
        except FileNotFoundError:
            pass
    # 2) config.sample.php se deja EXACTAMENTE como viene en la tienda (con tus llaves): el flujo de copiarlo a config.php sigue igual
    # 3) robots.php: los mapas del sitio de los catálogos
    mapas = "".join("Sitemap: <?= sitio()['base'] ?>/%s/sitemap.xml\n" % MARCAS[m][0] for m in marcas)
    editar(os.path.join(raiz, "robots.php"), "Sitemap: <?= sitio()['base'] ?>/sitemap.xml\n", "Sitemap: <?= sitio()['base'] ?>/sitemap.xml\n" + mapas)
    # 4) llms.php: enlaces a los catálogos
    lin = "".join('$o[] = "- [Catálogo %s: asesoría por WhatsApp y pago contra entrega]($b/%s/)";\n' % (MARCAS[m][1], MARCAS[m][0]) for m in marcas)
    ll = '$o[] = "- [Envíos por ciudad]($b/filtrosnevecones-envios/): tiempo de entrega a cada ciudad de Colombia.";\n'
    editar(os.path.join(raiz, "llms.php"), ll, ll + lin)
    # 5) pie: enlaces internos a los catálogos
    a = "    $h .= '<a href=\"/filtrosnevecones-tienda/\">Ver toda la tienda</a></nav>'\n"
    b = "    $h .= '<a href=\"/filtrosnevecones-tienda/\">Ver toda la tienda</a>'" + "".join(
        " . '<a href=\"/%s/\">Catálogo %s (asesoría)</a>'" % (MARCAS[m][0], MARCAS[m][1]) for m in marcas) + " . '</nav>'\n"
    editar(os.path.join(raiz, "partes.php"), a, b)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    origen, salida = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    marcas = sys.argv[3:] or ["samsung", "lg"]
    shutil.rmtree(salida, ignore_errors=True)
    shutil.copytree(origen, salida)
    aj = ajustes_tienda(salida)
    print("dominio", aj["dom"], "· GTM", bool(aj["gtm"]), "· Search Console", bool(aj["gsc"]), "· Píxel", bool(aj["px"]), "· GA4", bool(aj["ga4"]))
    for m in marcas:
        construir(m, aj, salida)
    ajustar_tienda(salida, marcas)
    import tienda_pasos
    print('Pago paso a paso:', 'aplicado' if tienda_pasos.mejorar_carrito(salida) else 'ya estaba')


if __name__ == "__main__":
    main()
