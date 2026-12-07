# -*- coding: utf-8 -*-
"""Capa internacional de serviciotecnicofrigidaire.com: portada, hubs de país, sitemap, robots, llms, hreflang, 404, clave IndexNow.
Se ejecuta DESPUÉS de construir cada ciudad (cada una vive en /país/ o /país/ciudad/ con sus propios assets e imágenes).
Uso:  python3 cst_intl.py <carpeta_de_salida> [token_search_console,...]"""
import html, json, os, pathlib, re, secrets, shutil, sys, datetime

OUT = pathlib.Path(sys.argv[1]); GSC = [x for x in (sys.argv[2] if len(sys.argv) > 2 else "").split(",") if x]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cst_sitio import DOM_INTL as DOM, RAIZ
SLUG = "samsung"; NB = "Centro de Reparación"      # SLUG: marca de referencia para equipos y paleta (la portada es Samsung)
from cst_datos import M as _M, EQ as _EQ, BRANDS_ORDER as _BO
INTRO = "Reparamos electrodomésticos de las principales marcas: Samsung, LG, Whirlpool, Mabe, Electrolux, Haceb, Frigidaire, General Electric y KitchenAid"
_EQS = [e for e in _M[SLUG]["equipos"] if not e.startswith("tv-")]
def eqtxt(slug_pais):
    """Equipos de la marca con el vocabulario del país (nevera, refrigerador o refrigeradora)."""
    n = {"colombia": "neveras", "chile": "refrigeradores"}.get(slug_pais, "refrigeradoras")
    xs = [(n if e == "neveras" else _EQ[e][2]) for e in _EQS]
    return ", ".join(xs[:-1]) + " y " + xs[-1]
HOY = datetime.date.today().isoformat()
TV_UBIC = {("costa-rica", ""), ("colombia", "valledupar")}      # solo aquí se reparan televisores/pantallas
def _tv(p, c): return (p[0], c[0]) in TV_UBIC
esc = html.escape
jn = lambda xs: ", ".join(xs[:-1]) + (" y " if len(xs) > 1 else "") + xs[-1]
# país: (slug, nombre, locale, ciudades[(slug, nombre, resumen)], descripción corta). Una sola ciudad -> la portada del país es la ciudad.
PAISES = [   # (carpeta, nombre, locale, ciudades[(carpeta, nombre, resumen)], equipos, código de bandera). Panamá es la portada del dominio (raíz).
    ("panama", "Panamá", "es-PA", [("", "Panamá", "29 zonas y municipios de Ciudad de Panamá y su área metropolitana")], "refrigeradoras, lavadoras, secadoras, estufas y centros de lavado", "pa"),
    ("costa-rica", "Costa Rica", "es-CR", [("", "San José", "39 zonas y cantones de la Gran Área Metropolitana")], "refrigeradoras, lavadoras, secadoras, cocinas, centros de lavado y televisores", "cr"),
    ("guatemala", "Guatemala", "es-GT", [("", "Ciudad de Guatemala", "22 zonas y 13 municipios del área metropolitana")], "refrigeradoras, lavadoras, secadoras, estufas y centros de lavado", "gt"),
    ("el-salvador", "El Salvador", "es-SV", [("", "San Salvador", "32 colonias y municipios del Área Metropolitana")], "refrigeradoras, lavadoras, secadoras, cocinas y centros de lavado", "sv"),
    ("colombia", "Colombia", "es-CO", [("bogota", "Bogotá", "26 localidades y municipios de la Sabana"), ("medellin", "Medellín", "22 barrios y municipios del Valle de Aburrá y Rionegro"), ("cali", "Cali", "25 barrios y municipios vecinos como Jamundí y Yumbo"), ("barranquilla", "Barranquilla", "18 barrios y municipios del área metropolitana"), ("cartagena", "Cartagena", "19 barrios, Bocagrande y Turbaco"), ("bucaramanga", "Bucaramanga", "22 zonas de Bucaramanga, Floridablanca, Girón y Piedecuesta"), ("santa-marta", "Santa Marta", "12 zonas de Santa Marta, El Rodadero y Ciénaga"), ("valledupar", "Valledupar", "24 barrios y corregimientos"), ("ibague", "Ibagué", "22 barrios de Ibagué"), ("manizales", "Manizales", "13 barrios de Manizales, Villamaría y Chinchiná")], "neveras, lavadoras, secadoras, estufas y centros de lavado", "co"),
    ("ecuador", "Ecuador", "es-EC", [("quito", "Quito", "sectores de Quito y sus valles"), ("guayaquil", "Guayaquil", "ciudadelas de Guayaquil, Samborondón y Daule")], "refrigeradoras, lavadoras, secadoras, cocinas y centros de lavado", "ec"),
    ("chile", "Chile", "es-CL", [("", "Santiago", "las 52 comunas de la Región Metropolitana")], "refrigeradores, lavadoras, secadoras, cocinas y centros de lavado", "cl"),
]
WA_HUB = {"colombia": "573013810242", "ecuador": "593980398179"}      # países con varias ciudades: mismo WhatsApp en todas
ROOT = {"cali": ("colombia", "cali"), "chile": ("chile", ""), "costarica": ("costa-rica", "")}.get(RAIZ, ("panama", ""))     # (país, ciudad) que vive en la raíz del dominio (portada del sitio)
ROOTNAME = {"cali": "Cali", "chile": "Santiago", "costarica": "Costa Rica"}.get(RAIZ, "Panamá")
def DIRP(p, c=""):
    ck = c[0] if c else ""
    if (p[0], ck) == ROOT: return OUT
    return OUT / p[0] / ck if c else OUT / p[0]
def RUTA(p): return "/" if (p[0], "") == ROOT else f"/{p[0]}/"
def CU(p, c): return "/" if (p[0], c[0]) == ROOT else f"/{p[0]}/{c[0]}/"          # ruta de una ciudad
def REL(p, c): return "" if (p[0], c[0]) == ROOT else (f"{p[0]}/" + (c[0] + "/" if c[0] else ""))
PAISES = [p[:4] + (eqtxt(p[0]),) + p[5:] for p in PAISES]
if RAIZ in ("cali", "chile", "costarica"): _r = ROOT[0]; PAISES = [x for x in PAISES if x[0] == _r] + [x for x in PAISES if x[0] != _r]      # el país de la portada primero
PAISES = [p for p in PAISES if all((DIRP(p, c) / "index.html").exists() for c in p[3])]
URLP = {p[0]: RUTA(p) for p in PAISES}
_P0 = OUT
CSSV = re.search(r"site\.css\?v=([0-9a-f]+)", (_P0 / "index.html").read_text(encoding="utf-8")).group(1)
PAL = {"frigidaire": ("#c8102e", "#1f2a44", "#fff", "#fbf3f4", "#f8dde1", "#6e0719"), "general-electric": ("#005eb8", "#00a3e0", "#fff", "#eef5fb", "#d7e8f6", "#003464"), "lg": ("#a50034", "#3a3a3a", "#fff", "#fbf1f4", "#f3d5de", "#6b0022"),
       "whirlpool": ("#8a5a00", "#f2a900", "#fff", "#fdf7e8", "#f6e3b0", "#4a3000"), "mabe": ("#0b3d91", "#e30613", "#fff", "#f1f5fb", "#d6e2f4", "#06255a"),
       "electrolux": ("#041e42", "#006fcf", "#fff", "#f0f4f9", "#d5e1f1", "#021226"), "haceb": ("#d71920", "#555555", "#fff", "#fcf2f2", "#f6d6d7", "#7a0b10"),
       "samsung": ("#1428a0", "#5b7cff", "#fff", "#eef1fb", "#d6dcf5", "#0a1450")}[SLUG]
NOMBRE = "Centro de Reparación"
sec = lambda t, b, alt=False, id=None: f'<section class="s{" alt" if alt else ""}"{f" id={chr(34)}{id}{chr(34)}" if id else ""}><div class="w"><h2>{t}</h2>{b}</div></section>'
flag = lambda cc, w=21, h=14: f'<img class="flag" src="/img/flags/{cc}.svg" alt="Bandera de {{}}" width="{w}" height="{h}">'
CC = {p[0]: p[5] for p in PAISES}
NOM = {p[0]: p[1] for p in PAISES}
fl = lambda slug, w=24, h=16: f'<img class="flag" src="/img/flags/{CC[slug]}.svg" alt="Bandera de {NOM[slug]}" width="{w}" height="{h}"> '
card = lambda u, t, s="": f'<a class="card l" href="{u}"><span class="t">{esc(t)}</span>' + (f"<br><small>{esc(s)}</small>" if s else "") + "</a>"
faq_html = lambda faqs: "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
faq_ld = lambda faqs: {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}
URLS = []

def pagina(path, title, desc, h1, lead, cuerpo, crumbs=None, extra_ld=None, hreflangs=None, prio="0.8", noindex=False, scope=None):
    url = DOM + path
    _n = WA_HUB.get(scope[0]) if scope else None
    wa_btn = f'<p><a class="btn" href="https://wa.me/{_n}?text=Hola%2C%20necesito%20reparar%20un%20electrodom%C3%A9stico" target="_blank" rel="noopener">Escribir por WhatsApp</a></p>' if _n else ""
    graf = [{"@type": "Organization", "@id": DOM + "/#org", "name": NOMBRE, "url": DOM + "/", "description": "Servicio técnico independiente a domicilio para electrodomésticos de todas las marcas en varios países de Latinoamérica.",
             "areaServed": [{"@type": "Country", "name": p[1]} for p in PAISES], "knowsAbout": [f"Reparación de {_EQ[e][2]}" for e in _EQS]},
            {"@type": "WebSite", "@id": DOM + "/#sitio", "url": DOM + "/", "name": NOMBRE, "inLanguage": "es", "publisher": {"@id": DOM + "/#org"}},
            {"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": title, "description": desc, "isPartOf": {"@id": DOM + "/#sitio"}, "inLanguage": "es", "dateModified": HOY}]
    if crumbs: graf.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(crumbs)]})
    graf += extra_ld or []
    bc = ('<div class="w bc">' + " › ".join((f'<a href="{u}">{esc(n)}</a>' if i < len(crumbs) - 1 else esc(n)) for i, (n, u) in enumerate(crumbs)) + "</div>") if crumbs and len(crumbs) > 1 else ""
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOM}{u}">' for l, u in (hreflangs or [])) + (f'<link rel="alternate" hreflang="x-default" href="{url}">' if hreflangs else "")
    tags = "".join(f'<meta name="google-site-verification" content="{g}">' for g in GSC) if path == "/" else ""
    h = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
         f'<link rel="canonical" href="{url}">{alts}<meta name="robots" content="{"noindex,follow" if noindex else "index,follow,max-image-preview:large,max-snippet:-1"}"><meta name="theme-color" content="{PAL[0]}">{tags}'
         f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{esc(NOMBRE)}">'
         f'<link rel="stylesheet" href="/assets/site.css?v={CSSV}"><style>body{{--c:{PAL[0]};--a:{PAL[1]};--ab:{PAL[2]};--bg:{PAL[3]};--soft:{PAL[4]};--hd:{PAL[5]}}}</style>'
         f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graf}, ensure_ascii=False)}</script></head><body><a class="skip" href="#contenido">Saltar al contenido</a>'
         f'<header class="h"><div class="w"><a class="logo" href="{('/' + scope[0] + '/') if scope else '/'}"><span>Centro de Reparación<small>Todas las marcas · Latinoamérica</small></span></a></div></header>'
         f'<nav class="chips" aria-label="Menú"><div class="w">' + ("".join(f'<a href="{CU(scope, c)}">{fl(scope[0], 21, 14)}{esc(c[1])}</a>' for c in scope[1]) if scope else '<a href="/paises/">Todos los países</a>' + "".join(f'<a href="{URLP[p[0]]}">{fl(p[0], 21, 14)}{esc(p[1])}</a>' for p in PAISES)) + '</div></nav>'
         f'<main id="contenido"><section class="hero"><div class="w"><div><span class="bd">Centro de reparación · Latinoamérica</span><h1>{esc(h1)}</h1><p>{lead}</p>{wa_btn}</div></div></section>{bc}{cuerpo}'
         f'<div class="w"><p class="upd">Actualizado el {datetime.date.today().strftime("%d/%m/%Y")} · Información orientativa; el diagnóstico final se confirma con pruebas en el equipo.</p></div></main>'
         f'<footer><div class="w"><div class="g c4"><div><h3>{"Ciudades" if scope else "Países"}</h3><ul>' + ("".join(f'<li><a href="{CU(scope, c)}">{fl(scope[0], 21, 14)}Centro de reparación en {esc(c[1])}</a></li>' for c in scope[1]) if scope else "".join(f'<li><a href="{URLP[p[0]]}">{fl(p[0], 21, 14)}Centro de reparación en {esc(p[1])}</a></li>' for p in PAISES)) + f'</ul></div><div><h3>{esc(NOMBRE)}</h3>'
         f'<p><small>Servicio técnico independiente. Las marcas y sus logos pertenecen a sus propietarios y se usan solo para indicar los equipos que reparamos.</small></p></div></div></div></footer></body></html>')
    f = OUT / path.lstrip("/") / "index.html" if path != "/" else OUT / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(h, encoding="utf-8")
    if not noindex: URLS.append((path, prio))

# ---------------------------------------------------------------- portada internacional
hreflangs = [(p[2], URLP[p[0]]) for p in PAISES]
faq = [("¿En qué países dan reparación de electrodomésticos?", f"Atendemos electrodomésticos de todas las marcas a domicilio en {', '.join(p[1] for p in PAISES[:-1])} y {PAISES[-1][1]}. Elige tu país para ver las ciudades, las zonas y los equipos que reparamos."),
       ("¿Qué electrodomésticos de todas las marcas reparan?", f"{eqtxt('x').capitalize()} de Samsung, LG, Whirlpool, Mabe, Electrolux, Haceb, Frigidaire, General Electric y KitchenAid, según el país. En cada país verás los equipos disponibles."),
       ("¿Son servicio técnico oficial de alguna marca?", "No. Somos un servicio técnico independiente: no somos ninguna de las marcas ni un servicio oficial, y la garantía de fábrica la define el fabricante o el vendedor."),
       ("¿Cómo pido una visita?", "Entra a la página de tu país, elige tu ciudad y escríbenos por WhatsApp con el modelo, la falla y tu zona. Coordinamos el día y la franja."),
       ("¿Reparan electrodomésticos de todas las marcas comprados en otro país?", "Sí, siempre que podamos identificar el modelo en la etiqueta. Algunas piezas pueden requerir pedido y eso alarga la reparación; te lo informamos antes de empezar.")]
cards = "".join(f'<a class="card l" href="{URLP[p[0]]}"><span class="t">{fl(p[0], 33, 22)}Centro de reparación en {esc(p[1])}</span><br><small>' + esc((f"{p[3][0][1]}: {p[3][0][2]}" if len(p[3]) == 1 else jn([c[1] for c in p[3]]))) + '</small></a>' for p in PAISES)
eqs = [x.capitalize() for x in eqtxt("x").replace(" y ", ", ").split(", ")]
_mc = "".join(f'<a class="card l" href="{"/" if b == "samsung" else "/" + b + "/"}"><span class="t">{esc(_M[b]["nombre"])}</span><br><small>Reparación a domicilio en todos los países donde estamos</small></a>' for b in _BO)
cuerpo = (sec("Elige tu país", f'<div class="g c3">{cards}</div>', id="paises")
          + sec("Marcas por ciudad", '<p>Cada marca tiene su propia página en cada ciudad. Elige tu ciudad para ver sus marcas:</p><ul style="columns:260px;column-gap:24px;padding-left:18px">' + "".join(f'<li><a href="{CU(p_, c_)}marcas/">{fl(p_[0], 21, 14)}Marcas en {esc(c_[1])}</a></li>' for p_ in PAISES for c_ in p_[3]) + f'</ul><p><b>Televisores y pantallas:</b> solo los reparamos en <a href="{CU(("costa-rica",), ("",))}marcas/">Costa Rica</a> y en <a href="/colombia/valledupar/marcas/">Valledupar, Colombia</a>.</p>', alt=True, id="marcas")
          + sec("Centro de reparación independiente para electrodomésticos de todas las marcas", f"<p>{INTRO}, con {eqtxt('x')}. "
                "Reparamos esos equipos a domicilio en varios países de Latinoamérica: el técnico va a tu casa, revisa el equipo, te explica la causa y te da el valor antes de reparar.</p>"
                "<ul>" + "".join(f"<li>{x}</li>" for x in eqs) + "</ul>", alt=True)
          + sec("Cómo funciona la visita", "<ol><li><b>Elige tu país y tu ciudad</b> y escríbenos por WhatsApp con el modelo y lo que hace el equipo.</li><li><b>Coordinamos</b> el día y la franja en tu zona.</li><li><b>Diagnóstico en tu casa</b>: revisamos el equipo y te explicamos la causa.</li><li><b>Solo si tú lo apruebas</b> se repara, con el valor por escrito antes de empezar.</li></ol>")
          + sec("Preguntas frecuentes", faq_html(faq), alt=True))
pagina("/paises/", "Centro de reparación en Latinoamérica | Por país", f"Servicio técnico independiente a domicilio para electrodomésticos de todas las marcas en {len(PAISES)} países de Latinoamérica. Elige tu país y coordina la visita por WhatsApp.",
       "Centro de reparación en Latinoamérica", f"Reparación a domicilio de {eqtxt('x')}. Elige tu país.", cuerpo, [(f"Centro de reparación {ROOTNAME}", "/"), ("Países", "/paises/")],
       [faq_ld(faq), {"@type": "ItemList", "name": "Países donde atendemos electrodomésticos de todas las marcas", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p[1], "url": DOM + URLP[p[0]]} for i, p in enumerate(PAISES)]}],
       hreflangs=None, prio="0.9")

# ---------------------------------------------------------------- /marcas/ de cada ubicación: único lugar donde se listan todas las marcas (las páginas de marca no se enlazan entre sí)
for p_ in PAISES:
    for c_ in p_[3]:
        nm_ = c_[1]; base_ = CU(p_, c_); BL_ = list(_BO) + (["sony"] if _tv(p_, c_) else [])
        bu_ = {b: (base_ if b == "samsung" else f"{base_}{b}/") for b in BL_}
        cards_ = "".join(card(bu_[b], f"Servicio técnico {(_M[b]['nombre'] if b in _M else 'Sony')} en {nm_}", "Pantallas y televisores" if b == "sony" else "Fallas, códigos de error, garantía y zonas") for b in BL_)
        tv_ = (f"<p>En {esc(nm_)} también reparamos televisores y pantallas Samsung, LG y Sony.</p>" if _tv(p_, c_) else f"<p>En {esc(nm_)} no reparamos televisores.</p>")
        pagina(f"{base_}marcas/", f"Marcas que reparamos en {nm_} | Centro de Reparación", f"Elige tu marca en {nm_}: cada marca tiene su propia página de servicio técnico a domicilio.",
               f"Marcas que reparamos en {nm_}", f"Cada marca tiene su propia página en {esc(nm_)}.", sec(f"Elige la marca de tu equipo en {esc(nm_)}", f'<div class="g c3">{cards_}</div>{tv_}')
               + sec("Preguntas frecuentes", faq_html([(f"¿Por qué cada marca tiene su página en {nm_}?", "Porque cada marca tiene sus propios modelos, códigos de error y fallas frecuentes. En la página de tu marca encuentras solo lo que aplica a tu equipo."),
                                                          ("¿Son servicio técnico oficial?", "No. Somos un centro de reparación independiente: no somos ninguna de las marcas ni un servicio oficial.")]), alt=True),
               [(f"Servicio técnico Samsung en {nm_}", base_), ("Marcas", f"{base_}marcas/")], prio="0.7")

# ---------------------------------------------------------------- páginas de país con varias ciudades
for p in PAISES:
    if len(p[3]) < 2: continue
    nombres = [c[1] for c in p[3]]
    faq_p = [(f"¿En qué ciudades de {p[1]} dan reparación de electrodomésticos?", f"Atendemos electrodomésticos de todas las marcas a domicilio en {jn(nombres)}. Elige tu ciudad para ver las zonas y los equipos que reparamos."),
             ("¿Cómo pido una visita?", "Entra a la página de tu ciudad y escríbenos por WhatsApp con el modelo, la falla y tu zona. Coordinamos el día y la franja."),
             ("¿Son servicio técnico oficial de alguna marca?", "No. Somos un servicio técnico independiente: no somos ninguna de las marcas ni un servicio oficial, y la garantía de fábrica la define el fabricante o el vendedor.")]
    cards_p = "".join(f'<a class="card l" href="{CU(p, c)}"><span class="t">{fl(p[0], 24, 16)}Centro de reparación en {esc(c[1])}</span><br><small>{esc(c[2])}</small></a>' for c in p[3])
    cuerpo_p = (sec(f"Ciudades de {p[1]} donde atendemos", f'<div class="g c3">{cards_p}</div>')
                + sec(f"Centro de reparación independiente para electrodomésticos de todas las marcas en {p[1]}", f"<p>Reparamos {esc(p[4])} a domicilio en {esc(jn(nombres))}. El técnico va a tu casa, revisa el equipo, te explica la causa y te da el valor antes de reparar.</p>", alt=True)
                + sec("Preguntas frecuentes", faq_html(faq_p)))
    pagina(f"/{p[0]}/", f"Centro de reparación en {p[1]} | {jn(nombres[:3])}", f"Servicio técnico independiente a domicilio para electrodomésticos de todas las marcas en {jn(nombres[:3])} y más ciudades de {p[1]}. Elige tu ciudad y pide la visita por WhatsApp.",
           f"Centro de reparación en {p[1]}", f"Reparación a domicilio de {esc(p[4])} en {esc(jn(nombres))}.", cuerpo_p, None,
           [faq_ld(faq_p)], hreflangs=hreflangs, prio="0.9", scope=(p[0], p[3]))

# ---------------------------------------------------------------- hreflang en la portada de cada país (alternativas entre países)
for p in PAISES:
    if len(p[3]) == 1:
        f = DIRP(p) / "index.html"; t = f.read_text(encoding="utf-8")
        alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{DOM}{u}">' for l, u in hreflangs) + f'<link rel="alternate" hreflang="x-default" href="{DOM}/paises/">'
        t = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", t)
        f.write_text(t.replace("</head>", alts + "</head>", 1), encoding="utf-8")
    else:      # varias ciudades con el mismo idioma-país: la alternativa entre países es la página del país, no cada ciudad
        for f in DIRP(p).rglob("index.html"):
            if f == DIRP(p) / "index.html": continue      # la página del país conserva sus hreflang
            t = f.read_text(encoding="utf-8"); n = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", t)
            if n != t: f.write_text(n, encoding="utf-8")

# ---------------------------------------------------------------- título y descripción de la portada de cada ubicación: "Centro de Reparación" + Samsung/todas las marcas
for p in PAISES:
    for c in p[3]:
        f = DIRP(p, c) / "index.html"; t = f.read_text(encoding="utf-8"); nm = c[1]
        ti = f"Servicio Técnico Samsung en {nm} | Centro de Reparación"
        if len(ti) > 70: ti = f"Servicio Técnico Samsung en {nm}"
        de = f"Servicio técnico Samsung a domicilio en {nm}: reparación de {eqtxt('x')}" + (", y televisores y pantallas" if _tv(p, c) else "") + ". Diagnóstico en tu casa y valor antes de reparar."
        t = re.sub(r"<title>.*?</title>", "<title>" + esc(ti) + "</title>", t, count=1, flags=re.S)
        t = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + esc(de) + '"', t, count=1)
        t = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + esc(ti) + '"', t, count=1)
        t = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + esc(de) + '"', t, count=1)
        f.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- identidad de marca en todo el sitio: la cabecera dice "Centro de Reparación" y la portada de cada ubicación también
for q in OUT.rglob("index.html"):
    t = q.read_text(encoding="utf-8")
    n = t.replace("<span>Servicio Técnico<small>", "<span>Centro de Reparación<small>")
    if n != t: q.write_text(n, encoding="utf-8")
for p in PAISES:
    for c in p[3]:
        f = DIRP(p, c) / "index.html"; t = f.read_text(encoding="utf-8")
        n = re.sub(r"<h1>Servicio Técnico Samsung en ", "<h1>Centro de Reparación Samsung en ", t, count=1)
        if n != t: f.write_text(n, encoding="utf-8")

# ---------------------------------------------------------------- SEO de cada ubicación: todas las marcas, preguntas del lugar, red de países y ciudades
_BN = {b: _M[b]["nombre"] for b in _BO}; _BN["sony"] = "Sony"
_UBIC = [(p, c) for p in PAISES for c in p[3]]
def _base(p, c): return CU(p, c)
for p, c in _UBIC:
    f = DIRP(p, c) / "index.html"; t = f.read_text(encoding="utf-8"); nm = c[1]; base = _base(p, c)
    if "id=\"preguntas-centro\"" in t: continue
    BL = list(_BO) + (["sony"] if _tv(p, c) else [])
    burl = {b: (base if b == "samsung" else f"{base}{b}/") for b in BL}
    marcas = "".join(f'<a class="card l" href="{burl[b]}"><span class="t">Reparación {esc(_BN[b])} en {esc(nm)}</span><br><small>' + ("Pantallas y televisores: fallas, instalación y mantenimiento" if b == "sony" else "Técnico a domicilio, fallas, códigos de error y garantía " + esc(_BN[b])) + '</small></a>' for b in BL)
    if _tv(p, c):
        _pl = [("Samsung", base + "samsung/"), ("LG", burl["lg"]), ("Sony", burl["sony"])]
        tvs = (f'<h3>Reparación de televisores y pantallas en {esc(nm)}</h3><p>En {esc(nm)} también reparamos televisores y pantallas LED, QLED, Mini LED y OLED: no enciende, imagen oscura, líneas, sin sonido, HDMI o Wi-Fi. '
               f'Instalación y mantenimiento de pantallas incluidos.</p><p>' + "".join(f'<a class="pill" href="{u}reparacion-de-pantallas/">Pantallas {n} en {esc(nm)}</a>' for n, u in _pl) + '</p>')
    else:
        tvs = f'<p><b>Televisores:</b> en {esc(nm)} no reparamos televisores ni pantallas.</p>'
    sec_marcas = (f'<section class="s alt" id="marcas-centro"><div class="w"><h2>Centro de reparación en {esc(nm)} para todas las marcas</h2>'
                  f'<p>Reparamos a domicilio en {esc(nm)} equipos de {esc(jn([_BN[b] for b in _BO]))}. Cada marca tiene su propia página en {esc(nm)} con sus equipos, fallas frecuentes, códigos de error y zonas de atención.</p>'
                  f'<div class="g c3">{marcas}</div>{tvs}</div></section>')
    sec_marcas = ""      # una página de Samsung habla solo de Samsung: las demás marcas viven en su propia página y en /marcas/
    otras = [q for q in _UBIC if q[1][1] != nm]
    _gr = {}
    for q in otras:
        _gr.setdefault(q[0][1], [q[0], []])[1].append(q)
    reds = "".join(
        f'<div class="redpais"><h3>{fl(g[0][0], 21, 14)}{esc(pn)}</h3><p>' +
        "".join(f'<a class="pill" href="{_base(q[0], q[1])}">{esc(q[1][1])}</a>' for q in g[1]) + '</p></div>'
        for pn, g in _gr.items())
    ciudades_pais = [x[1] for x in p[3] if x[1] != nm]
    mismo = ""
    faqs = [(f"¿Cómo pido un técnico Samsung a domicilio en {nm}?", f"Escríbenos por WhatsApp con el modelo, lo que le pasa al equipo y tu zona de {nm}. Coordinamos el día y la franja, el técnico revisa el equipo en tu casa y te da el valor antes de reparar."),
            (f"¿Qué equipos Samsung reparan en {nm}?", f"{eqtxt('x').capitalize()}{' y, además, televisores y pantallas' if _tv(p, c) else ''}, de la marca Samsung."),
            (f"¿Reparan televisores Samsung en {nm}?", (f"Sí. En {nm} reparamos televisores y pantallas Samsung LED, QLED, Neo QLED y OLED, y también hacemos instalación y mantenimiento de pantallas." if _tv(p, c) else f"No. En {nm} reparamos electrodomésticos Samsung, pero no televisores.")),
            (f"¿Son servicio técnico oficial o autorizado de Samsung en {nm}?", "No. Somos un centro de reparación independiente: no somos Samsung ni un servicio oficial. Si tu equipo está en garantía de fábrica, consulta primero con Samsung o con la tienda donde lo compraste."),
            (f"¿Reparan equipos Samsung que ya no tienen garantía en {nm}?", f"Sí. Revisamos el equipo, te explicamos la causa y, si conviene repararlo, te damos el valor antes de empezar. Atendemos {nm} y {p[1]}.{mismo}"),
            (f"¿Cuánto cuesta reparar un equipo Samsung en {nm}?", "Depende del equipo y la falla. El técnico diagnostica en tu casa y te da el valor antes de reparar; si no te conviene, no pagas la reparación.")]
    sec_faq = (f'<section class="s" id="preguntas-centro"><div class="w"><h2>Preguntas sobre el servicio técnico Samsung en {esc(nm)}</h2>{faq_html(faqs)}</div></section>')
    # las marcas, antes de "Especialistas"; preguntas y red, antes del cierre de <main>
    i = t.find("<h2>Especialistas en equipos")
    if i >= 0:
        j = t.rfind("<section", 0, i); t = t[:j] + sec_marcas + t[j:]
    else:
        t = t.replace("</main>", sec_marcas + "</main>", 1)
    t = t.replace("</main>", sec_faq + "</main>", 1)
    ld_marcas = None
    nuevas = faq_ld(faqs)["mainEntity"]; hecho = [False]
    def _unir(mm):
        try: j_ = json.loads(mm.group(1))
        except Exception: return mm.group(0)
        g = j_.get("@graph") or [j_]
        for x in g:
            if x.get("@type") == "FAQPage" and not hecho[0]: x["mainEntity"] = list(x.get("mainEntity", [])) + nuevas; hecho[0] = True
        if not hecho[0] and "@graph" in j_: j_["@graph"] = g + [faq_ld(faqs)]; hecho[0] = True
        return '<script type="application/ld+json">' + json.dumps(j_, ensure_ascii=False) + "</script>"
    t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _unir, t, flags=re.S)
    f.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- sitemaps, robots, llms, 404, clave IndexNow
sm_urls = "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority></url>" for u, pr in URLS)
(OUT / "sitemap-principal.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm_urls}</urlset>')
subs = ["sitemap-principal.xml"] + [REL(p, c) + f"sitemap-{b}.xml" for p in PAISES for c in p[3] for b in list(_BO) + ["sony"] if (DIRP(p, c) / f"sitemap-{b}.xml").exists()]
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<sitemap><loc>{DOM}/{s}</loc><lastmod>{HOY}</lastmod></sitemap>" for s in subs) + "</sitemapindex>")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOM}/sitemap.xml\n")
L = [f"# {NOMBRE}", "> Servicio técnico independiente a domicilio para electrodomésticos de todas las marcas en varios países de Latinoamérica.", "", "## Países"]
for p in PAISES:
    L.append(f"- [Centro de reparación en {p[1]}]({DOM}{URLP[p[0]]}): {', '.join(c[1] for c in p[3])}; {p[4]}.")
    if len(p[3]) > 1: L += [f"  - [Centro de reparación en {c[1]}]({DOM}{CU(p, c)}): {c[2]}." for c in p[3]]
L += [""]
(OUT / "llms.txt").write_text("\n".join(L) + "\n")
(OUT / "404.html").write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>Página no encontrada</title><meta name="robots" content="noindex"><body style="font-family:system-ui;padding:40px"><h1>Página no encontrada</h1><p><a href="/">Ir al inicio</a></p></body></html>', encoding="utf-8")
_ex = [f.stem for f in OUT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", f.stem)]
key = _ex[0] if _ex else secrets.token_hex(16); (OUT / f"{key}.txt").write_text(key)
# etiqueta de Search Console en la portada del dominio (la portada es el sitio de Panamá)
if GSC:
    _f = OUT / "index.html"; _t = _f.read_text(encoding="utf-8")
    _tags = "".join(f'<meta name="google-site-verification" content="{g}">' for g in GSC if g not in _t)
    if _tags: _f.write_text(_t.replace("</head>", _tags + "</head>", 1), encoding="utf-8")
(OUT / "version.txt").write_text(f"Servicio Tecnico {NB} Latinoamerica. Si ves este texto en {DOM}/version.txt, los archivos nuevos estan en la raiz.\n")
# limpieza de archivos de nivel ciudad que no deben quedar publicados
for p in PAISES:
    for c in p[3]:
        if DIRP(p, c) == OUT: continue
        for n in ("robots.txt", "llms.txt", "404.html"):
            q = DIRP(p, c) / n
            if q.exists() and q.is_file(): q.unlink()
open(OUT.parent / (OUT.name + "-indexnow-key.txt"), "w").write(key)
# ---------------------------------------------------------------- imágenes compartidas: cada ubicación traía su copia idéntica de /img/ (15 MB x 17); se deja una sola en la raíz
import hashlib as _hl
def _md5(q): return _hl.md5(q.read_bytes()).hexdigest()
_raiz_img = {str(q.relative_to(OUT / "img")): _md5(q) for q in (OUT / "img").rglob("*") if q.is_file()}
for _p in PAISES:
    for _c in _p[3]:
        _d = DIRP(_p, _c)
        if _d == OUT or not (_d / "img").is_dir(): continue
        if all(str(q.relative_to(_d / "img")) in _raiz_img and _raiz_img[str(q.relative_to(_d / "img"))] == _md5(q) for q in (_d / "img").rglob("*") if q.is_file()):
            _pre = "/" + str(_d.relative_to(OUT)) + "/img/"
            for q in _d.rglob("*"):
                if q.is_file() and q.suffix in (".html", ".css", ".xml", ".txt", ".json", ".js"):
                    t = q.read_text(encoding="utf-8")
                    if _pre in t: q.write_text(t.replace(_pre, "/img/"), encoding="utf-8")
            shutil.rmtree(_d / "img")
# ---------------------------------------------------------------- pureza de marca: en los datos estructurados de cada página solo aparece SU marca
import cst_plantillas as _CP
def _pureza(OUT_):
    n = 0
    for f in OUT_.rglob("index.html"):
        rel = str(f.parent.relative_to(OUT_)).replace("\\", "/"); rel = "" if rel == "." else rel
        if rel.startswith("paises") or rel.endswith("marcas") or rel in ("panama", "chile", "guatemala", "el-salvador", "colombia", "ecuador") and not (f.parent / "samsung").exists(): continue
        ub, marca, slug, tipo = _CP.clasificar(rel)
        if tipo == "hub": continue
        propia = _CP.BN.get(marca or "samsung")
        t = f.read_text(encoding="utf-8"); o = t
        def _f(mm):
            try: j_ = json.loads(mm.group(1))
            except Exception: return mm.group(0)
            def lim(x):
                if isinstance(x, dict): return {k: ([y for y in v if not (isinstance(y, str) and ((re.match(r"Servicio técnico ", y) and y != f"Servicio técnico {propia}") or (re.match(r"(Reparación|Instalación) de pantallas", y) and (marca or "samsung") not in ("samsung", "lg", "sony"))))] if k == "knowsAbout" and isinstance(v, list) else lim(v)) for k, v in x.items()}
                if isinstance(x, list): return [lim(y) for y in x]
                return x
            return '<script type="application/ld+json">' + json.dumps(lim(j_), ensure_ascii=False) + "</script>"
        t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _f, t, flags=re.S)
        if t != o: f.write_text(t, encoding="utf-8"); n += 1
    return n
print("pureza de marca: páginas ajustadas", _pureza(OUT))
# ---------------------------------------------------------------- Sony (solo pantallas): se quitan los enlaces a páginas que esa marca no tiene
def _podar(OUT_):
    n = 0
    for d in [q for q in OUT_.rglob("sony") if q.is_dir()]:
        for f in d.rglob("index.html"):
            t = f.read_text(encoding="utf-8"); o = t
            def _ok(u): q = OUT_ / u.lstrip("/"); return q.exists() or (q / "index.html").exists()
            t = re.sub(r'<li><a [^>]*href="(/[^"#?]*)"[^>]*>(?:(?!</a>).)*</a></li>', lambda m: m.group(0) if _ok(m.group(1)) else "", t, flags=re.S)
            t = re.sub(r'<a [^>]*href="(/[^"#?]*)"[^>]*>(?:(?!</a>).)*</a>', lambda m: m.group(0) if _ok(m.group(1)) else "", t, flags=re.S)
            if t != o: f.write_text(t, encoding="utf-8"); n += 1
    return n
print("Sony: páginas podadas", _podar(OUT))

# ---------------------------------------------------------------- aislamiento: cada ubicación no menciona ni enlaza a las demás
def _aislar(OUT_):
    import shutil
    shutil.rmtree(OUT_ / "paises", ignore_errors=True)
    for p_ in PAISES:
        if len(p_[3]) > 1 and (OUT_ / p_[0] / "index.html").exists(): (OUT_ / p_[0] / "index.html").unlink()
    ocultas = ("/paises/",) + tuple(f"/{p_[0]}/" for p_ in PAISES if len(p_[3]) > 1)
    URLS[:] = [(u, pr) for u, pr in URLS if u not in ocultas]
    sm = "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority></url>" for u, pr in URLS)
    (OUT_ / "sitemap-principal.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    n = 0
    for f in OUT_.rglob("index.html"):
        t = f.read_text(encoding="utf-8"); o = t
        t = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", t)
        if '<nav class="chips" aria-label="Menú">' in t and 'Todos los países' in t:       # páginas /marcas/: sin menú ni pie con países
            t = re.sub(r'<nav class="chips" aria-label="Menú">.*?</nav>', "", t, count=1, flags=re.S)
            _b = "/" + str(f.parent.relative_to(OUT_)).replace("\\", "/")[:-len("marcas")]
            t = t.replace('<a class="logo" href="/">', f'<a class="logo" href="{_b}">', 1)
            t = re.sub(r'<div><h3>Países</h3><ul>.*?</ul></div>', "", t, count=1, flags=re.S)
            t = re.sub(r'"areaServed":\[\{"@type": ?"Country".*?\}\]', '"areaServed": []', t, count=1)
        if t != o: f.write_text(t, encoding="utf-8"); n += 1
    (OUT_ / "llms.txt").write_text(f"# {NOMBRE}\n> Servicio técnico independiente a domicilio para electrodomésticos.\n")
    return n
print("Aislamiento: páginas ajustadas", _aislar(OUT))
import cst_plantillas; cst_plantillas.aplicar(OUT)      # 5 plantillas de página distintas
print(len(PAISES), "países;", len(URLS), "páginas internacionales; clave IndexNow", key)
