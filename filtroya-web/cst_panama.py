# -*- coding: utf-8 -*-
"""serviciodereparacionpanama.com: todas las marcas en Ciudad de Panamá; la portada es Electrolux.
Se ejecuta DESPUÉS de cst_build.py (CST_CENTRO=1 CST_MULTI_PA=1 CST_SITIO=i_panama).
Uso:  python3 cst_panama.py <carpeta_de_salida> [token_search_console,...]"""
import html, json, pathlib, re, secrets, sys, datetime

OUT = pathlib.Path(sys.argv[1]); GSC = [x for x in (sys.argv[2] if len(sys.argv) > 2 else "").split(",") if x]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cst_sitio import DOM_INTL as DOM
from cst_datos import M as _M, BRANDS_ORDER as _BO
import cst_plantillas as _CP

esc = html.escape
HOY = datetime.date.today().isoformat()
HOME = "electrolux"; HN = "Electrolux"
EQUIPOS = "refrigeradoras, lavadoras, secadoras, estufas y centros de lavado"
BL = [b for b in _BO if (OUT / b / "index.html").exists() or b == HOME]
BN = {b: _M[b]["nombre"] for b in BL}
def burl(b): return "/" if b == HOME else f"/{b}/"
faq_html = lambda faqs: "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
faq_ld = lambda faqs: {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}

# ---------------------------------------------------------------- identidad del sitio en la cabecera de todas las páginas
n_h = 0
for q in OUT.rglob("index.html"):
    t = q.read_text(encoding="utf-8")
    n = t.replace("<span>Servicio Técnico<small>", "<span>Servicio de Reparación<small>")
    if n != t: q.write_text(n, encoding="utf-8"); n_h += 1
print("cabecera:", n_h)

# ---------------------------------------------------------------- portada Electrolux: título, descripción, preguntas con términos de búsqueda de Panamá
f = OUT / "index.html"; t = f.read_text(encoding="utf-8")
ti = "Servicio Técnico Electrolux en Ciudad de Panamá | A domicilio"
de = ("Reparación de lavadoras, secadoras, refrigeradoras, estufas y hornos Electrolux a domicilio en Ciudad de Panamá: San Francisco, Costa del Este, Bella Vista, Albrook y más. Cotiza por WhatsApp.")
t = re.sub(r"<title>.*?</title>", "<title>" + esc(ti) + "</title>", t, count=1, flags=re.S)
t = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + esc(de) + '"', t, count=1)
t = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + esc(ti) + '"', t, count=1)
t = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + esc(de) + '"', t, count=1)
faqs = [
    ("¿Cómo pido un técnico Electrolux a domicilio en Ciudad de Panamá?", "Escríbenos por WhatsApp con el modelo del equipo, lo que le pasa y tu corregimiento o barrio. Coordinamos el día y la franja, el técnico revisa el equipo en tu casa o apartamento y te da el valor antes de reparar."),
    ("¿En qué zonas de Panamá atienden equipos Electrolux?", "En Ciudad de Panamá y su área metropolitana: San Francisco, Bella Vista, Obarrio, El Cangrejo, Costa del Este, Punta Pacífica, Albrook, Clayton, Betania, Juan Díaz, Tocumen y también Panamá Oeste (Arraiján y La Chorrera), según disponibilidad."),
    ("¿Qué equipos Electrolux reparan en Panamá?", "Refrigeradoras, lavadoras, secadoras, estufas y hornos Electrolux: fugas de agua, no enfría, no centrifuga, no calienta, códigos de error, ruidos y fallas de placa."),
    ("¿Son servicio técnico oficial o autorizado de Electrolux en Panamá?", "No. Somos un servicio técnico independiente: no somos Electrolux ni un servicio oficial. Si tu equipo está en garantía de fábrica, consulta primero con Electrolux o con la tienda donde lo compraste."),
    ("¿Cuánto cuesta reparar una lavadora o refrigeradora Electrolux en Panamá?", "Depende del equipo y de la falla. El técnico diagnostica en tu casa y te da el valor antes de empezar; si no te conviene, no pagas la reparación."),
    ("¿Reparan equipos Electrolux que ya no tienen garantía?", "Sí. Revisamos el equipo, te explicamos la causa y, si conviene repararlo, te damos el valor antes de empezar. Atendemos todos los días con cita por WhatsApp.")]
sec_faq = f'<section class="s" id="preguntas-centro"><div class="w"><h2>Preguntas sobre el servicio técnico Electrolux en Ciudad de Panamá</h2>{faq_html(faqs)}</div></section>'
t = t.replace("</main>", sec_faq + "</main>", 1)
hecho = [False]
def _unir(mm):
    try: j_ = json.loads(mm.group(1))
    except Exception: return mm.group(0)
    g = j_.get("@graph") or [j_]
    for x in g:
        if x.get("@type") == "FAQPage" and not hecho[0]: x["mainEntity"] = list(x.get("mainEntity", [])) + faq_ld(faqs)["mainEntity"]; hecho[0] = True
    if not hecho[0] and "@graph" in j_: j_["@graph"] = g + [faq_ld(faqs)]; hecho[0] = True
    return '<script type="application/ld+json">' + json.dumps(j_, ensure_ascii=False) + "</script>"
t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _unir, t, flags=re.S)
# etiqueta de Search Console en la portada
tags = "".join(f'<meta name="google-site-verification" content="{g}">' for g in GSC if g not in t)
if tags: t = t.replace("</head>", tags + "</head>", 1)
# enlace neutro a la página de marcas, solo en la portada (el resto de páginas no enlaza a otras marcas)
t = t.replace("</footer>", '<div class="w"><p><a href="/marcas/">Ver otras marcas que reparamos en Panamá</a></p></div></footer>', 1)
t = t.replace("<h1>Servicio Técnico Electrolux en Panamá</h1>", "<h1>Servicio Técnico Electrolux en Ciudad de Panamá</h1>", 1)
f.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- /marcas/: lista neutra de todas las marcas
home = (OUT / "index.html").read_text(encoding="utf-8")
i = home.index("<main"); j = home.index("</main>")
pre, suf = home[:i], home[j + len("</main>"):]
url = DOM + "/marcas/"
ti_m = "Marcas que reparamos en Ciudad de Panamá | Servicio de Reparación"
de_m = "Elige tu marca en Ciudad de Panamá: cada marca tiene su propia página de servicio técnico a domicilio con equipos, fallas, códigos de error y zonas."
pre = re.sub(r"<title>.*?</title>", "<title>" + esc(ti_m) + "</title>", pre, count=1, flags=re.S)
pre = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + esc(de_m) + '"', pre, count=1)
pre = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + esc(ti_m) + '"', pre, count=1)
pre = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + esc(de_m) + '"', pre, count=1)
pre = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + url + '"', pre, count=1)
pre = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + url + '"', pre, count=1)
pre = re.sub(r'<script type="application/ld\+json">.*?</script>', "", pre, flags=re.S)
pre = re.sub(r'<meta name="google-site-verification"[^>]*>', "", pre)
cards = "".join(f'<a class="card l" href="{burl(b)}"><span class="t">Servicio técnico {esc(BN[b])} en Panamá</span><br><small>Fallas, códigos de error, garantía y zonas de {esc(BN[b])}</small></a>' for b in BL)
faq_m = [("¿Por qué cada marca tiene su propia página?", "Porque cada marca tiene sus modelos, códigos de error y fallas frecuentes. En la página de tu marca encuentras solo lo que aplica a tu equipo."),
         ("¿Son servicio técnico oficial?", "No. Somos un servicio técnico independiente: no somos ninguna de las marcas ni un servicio oficial."),
         ("¿Reparan televisores?", "No. En Panamá reparamos electrodomésticos, no televisores ni pantallas.")]
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": ti_m, "description": de_m, "inLanguage": "es-PA", "dateModified": HOY},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Servicio técnico Electrolux en Panamá", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Marcas", "item": url}]},
    {"@type": "ItemList", "name": "Marcas que reparamos en Ciudad de Panamá", "itemListElement": [{"@type": "ListItem", "position": k + 1, "name": f"Servicio técnico {BN[b]} en Panamá", "url": DOM + burl(b)} for k, b in enumerate(BL)]},
    faq_ld(faq_m)]}
pre = pre.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
main = ('<main id="contenido"><section class="hero"><div class="w"><div><span class="bd">Servicio de reparación · Ciudad de Panamá</span><h1>Marcas que reparamos en Ciudad de Panamá</h1>'
        f'<p>Reparación a domicilio de {EQUIPOS}. Cada marca tiene su propia página con sus equipos, fallas frecuentes y códigos de error.</p></div></div></section>'
        f'<section class="s"><div class="w"><h2>Elige la marca de tu equipo</h2><div class="g c3">{cards}</div></div></section>'
        f'<section class="s alt"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(faq_m)}</div></section></main>')
(OUT / "marcas").mkdir(exist_ok=True)
(OUT / "marcas" / "index.html").write_text(pre + main + suf, encoding="utf-8")

# ---------------------------------------------------------------- pureza de marca en los datos estructurados (cada página, solo su marca)
def _pureza(OUT_):
    n = 0
    for f in OUT_.rglob("index.html"):
        rel = str(f.parent.relative_to(OUT_)).replace("\\", "/"); rel = "" if rel == "." else rel
        if rel == "marcas": continue
        ub, marca, slug, tipo = _CP.clasificar(rel)
        propia = _CP.BN.get(marca or HOME)
        t = f.read_text(encoding="utf-8"); o = t
        def _f(mm):
            try: j_ = json.loads(mm.group(1))
            except Exception: return mm.group(0)
            def lim(x):
                if isinstance(x, dict): return {k: ([y for y in v if not (isinstance(y, str) and ((re.match(r"Servicio técnico ", y) and y != f"Servicio técnico {propia}") or re.match(r"(Reparación|Instalación) de pantallas", y)))] if k == "knowsAbout" and isinstance(v, list) else lim(v)) for k, v in x.items()}
                if isinstance(x, list): return [lim(y) for y in x]
                return x
            return '<script type="application/ld+json">' + json.dumps(lim(j_), ensure_ascii=False) + "</script>"
        t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _f, t, flags=re.S)
        if t != o: f.write_text(t, encoding="utf-8"); n += 1
    return n
print("pureza:", _pureza(OUT))

# ---------------------------------------------------------------- sitemap, robots, llms, clave IndexNow
(OUT / "sitemap-principal.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{DOM}/marcas/</loc><lastmod>{HOY}</lastmod><priority>0.7</priority></url></urlset>')
sm = (OUT / "sitemap.xml").read_text(encoding="utf-8")
if "sitemap-principal.xml" not in sm:
    sm = sm.replace("</sitemapindex>", f"<sitemap><loc>{DOM}/sitemap-principal.xml</loc><lastmod>{HOY}</lastmod></sitemap></sitemapindex>")
    (OUT / "sitemap.xml").write_text(sm, encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOM}/sitemap.xml\n")
L = ["# Servicio de Reparación Panamá", "> Servicio técnico independiente a domicilio en Ciudad de Panamá. Portada: Electrolux. WhatsApp +507 6933 7976.", "", "## Marcas"]
L += [f"- [Servicio técnico {BN[b]} en Panamá]({DOM}{burl(b)})" for b in BL]
(OUT / "llms.txt").write_text("\n".join(L) + "\n")
_ex = [q.stem for q in OUT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", q.stem)]
key = _ex[0] if _ex else secrets.token_hex(16); (OUT / f"{key}.txt").write_text(key)
(OUT / "version.txt").write_text(f"Servicio de Reparacion Panama. Si ves este texto en {DOM}/version.txt, los archivos nuevos estan en la raiz.\n")
open(OUT.parent / (OUT.name + "-indexnow-key.txt"), "w").write(key)

import cst_localseo
from cst_sitio import CFG as _CFG
print("SEO local (páginas, términos):", cst_localseo.aplicar(OUT, BL, _M, _CFG["zonas"], HOME))
import cst_plantillas
cst_plantillas.aplicar(OUT)      # 5 plantillas de página distintas
print(f"{len(BL)} marcas; portada {HN}; clave IndexNow {key}")
