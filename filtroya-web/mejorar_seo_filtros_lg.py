#!/usr/bin/env python3
"""Mejora SEO de filtrodeaguaneveralg.com (post-proceso idempotente).
Uso: python3 mejorar_seo_filtros_lg.py <public_html_origen> <carpeta_salida>
Solo escribe en la salida los archivos .html/.xml modificados (NO toca data/, api/, *.php)."""
import os, re, sys, json, html, unicodedata, shutil

SRC, OUT = sys.argv[1], sys.argv[2]
GSC2 = "iuQKaRBLyQ2ipSeN069wy6cR5BJtQ80-tWC0wuLPGFM"
HOY = "2026-12-09"
DOM = "https://filtrodeaguaneveralg.com/"

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

d = json.load(open(os.path.join(SRC, "datos-filtros-lg.json")))
ciu = []
for c in d["ciudades"]:
    f = c["url"].rsplit("/", 1)[-1]
    ciu.append({"n": c["ciudad"], "dep": c["departamento"], "f": f, "s": f[len("filtro-agua-lg-"):-5]})
por_dep = {}
for c in ciu:
    por_dep.setdefault(c["dep"], []).append(c)
existe = lambda f: os.path.exists(os.path.join(SRC, f))
fdep = {}
for dep in por_dep:
    for cand in (f"filtros-lg-{slug(dep)}.html", f"filtros-lg-{slug(dep.replace(' D.C.', ''))}.html"):
        if existe(cand):
            fdep[dep] = cand
            break
PRODS = [("lt1000p", "LT1000P"), ("lt700p", "LT700P"), ("lt800p", "LT800P"), ("lt500p", "LT500P")]
esc = html.escape

def bloque(c):
    n, dep, s = c["n"], c["dep"], c["s"]
    t = []
    if existe(f"precio-filtro-lg-{s}.html"):
        t.append((f"precio-filtro-lg-{s}.html", f"Precio del filtro de nevera LG en {n}"))
    for p, P in PRODS:
        if existe(f"filtro-{p}-{s}.html"):
            t.append((f"filtro-{p}-{s}.html", f"Filtro LG {P} en {n}: precio y envío"))
    t += [
        ("cuanto-dura-el-filtro-de-agua-lg.html", f"¿Cada cuánto cambiar el filtro de la nevera LG en {n}?"),
        ("como-saber-que-filtro-necesita-tu-nevera-lg.html", f"Qué filtro necesita mi nevera LG en {n}"),
        ("cambio-e-instalacion.html", f"Cómo cambiar el filtro de agua LG en {n}"),
        ("envio-filtros-lg-colombia.html", f"Envío de filtros LG a {n} y {dep}"),
        ("cual-es-mi-filtro.html", f"Identificar el filtro de mi nevera LG en {n}"),
    ]
    h = f'<section class="aq-sec" id="aq-local"><div class="wrap"><h2>Lo que más buscan en {esc(n)}</h2><div class="city-tags">'
    h += "".join(f'<a href="{f}">{esc(x)}</a>' for f, x in t)
    h += "</div>"
    vec = [v for v in por_dep[dep] if v["f"] != c["f"]]
    # primero las que tienen más páginas hermanas conocidas (estable): orden del JSON, máximo 10
    vec = vec[:10]
    if vec or dep in fdep:
        h += f'<h3>Filtros LG también en {esc(dep)}</h3><div class="city-tags">'
        h += "".join(f'<a href="{v["f"]}">Filtro de agua LG en {esc(v["n"])}</a>' for v in vec)
        if dep in fdep:
            h += f'<a href="{fdep[dep]}">Todas las ciudades de {esc(dep)}</a>'
        h += "</div>"
    return h + "</div></section>"

meta2 = f'<meta name="google-site-verification" content="{GSC2}">'
tocados = 0
os.makedirs(OUT, exist_ok=True)
por_f = {c["f"]: c for c in ciu}
for fn in sorted(os.listdir(SRC)):
    if not fn.endswith(".html") or fn == "404.html":
        continue
    p = os.path.join(SRC, fn)
    t = open(p, encoding="utf-8").read()
    o = t
    if GSC2 not in t:
        m = re.search(r'<meta name="google-site-verification" content="[^"]*">', t)
        if m:
            t = t[:m.end()] + meta2 + t[m.end():]
        else:
            t = t.replace("</title>", "</title>" + meta2, 1)
    c = por_f.get(fn)
    if not c:
        m = re.match(r"precio-filtro-lg-(.+)\.html$", fn)
        if m:
            c = next((x for x in ciu if x["s"] == m.group(1)), None)
    if c and 'id="aq-local"' not in t and '<footer class="aq-f">' in t:
        b = bloque(c)
        # en la página de precio no se enlaza a sí misma
        b = re.sub(r'<a href="%s">[^<]*</a>' % re.escape(fn), "", b) if fn.startswith("precio-") else b
        t = t.replace('<footer class="aq-f">', b + '<footer class="aq-f">', 1)
    if t != o:
        open(os.path.join(OUT, fn), "w", encoding="utf-8").write(t)
        tocados += 1

# sitemaps: lastmod de las páginas modificadas
for sm in ("sitemap-ciudades.xml",):
    p = os.path.join(SRC, sm)
    if os.path.exists(p):
        s = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{HOY}</lastmod>", open(p, encoding="utf-8").read())
        open(os.path.join(OUT, sm), "w", encoding="utf-8").write(s)
print("modificados:", tocados, "| deptos con pagina:", len(fdep), "/", len(por_dep))
