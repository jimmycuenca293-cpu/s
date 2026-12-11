#!/usr/bin/env python3
"""Tienda B: filtros de agua para neveras LG en toda Colombia (SEO orgánico). Diseño y textos propios; carrito, Wompi y pedidos reutilizan el servidor de fa/base.
Uso: SB_DOM=https://tudominio.com SB_WA=57300xxxxxxx SB_TEL="300 xxx xxxx" python3 sb_build.py <carpeta_de_salida>"""
import datetime
import hashlib
import re
import html
import json
import pathlib
import shutil
import sys

from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sb_data as D
import sb_guias as G
import sb_blog as BL

AQUI = D.AQUI
OUT = pathlib.Path(sys.argv[1])
DOM, NOM, TEL, WA = D.DOM, D.NOMBRE, D.TEL, D.WA
PROD = D.productos()
MUN = D.FD.cargar_municipios()
DEPS = list(dict.fromkeys(m["d"] for m in MUN))
from sb_instalar import INST, FAQ_INST  # noqa: E402
POR_DEP = {d: [m for m in MUN if m["d"] == d] for d in DEPS}
esc = lambda s: html.escape(str(s), quote=True)
cop, slug = D.cop, D.slug
HOY = datetime.date.today().isoformat()
PAGS = []
BUSCAR = []

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True)


def w(rel, txt):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8")


def lienzo(src, destino, alto):
    im = Image.open(src)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        fondo = Image.new("RGBA", im.size, (255, 255, 255, 255))
        fondo.alpha_composite(im)
        im = fondo
    im = im.convert("RGB")
    k = alto / im.height
    if k < 1:
        im = im.resize((max(1, round(im.width * k)), alto), Image.LANCZOS)
    w_, h_ = im.size
    c = Image.new("RGB", (max(w_, round(h_ * 0.95)), h_), (255, 255, 255))
    c.paste(im, ((c.width - w_) // 2, 0))
    c = c.filter(ImageFilter.UnsharpMask(radius=1.0, percent=55, threshold=2))
    c.save(destino, "WEBP", quality=88, method=6)
    return c.size


(OUT / "img").mkdir()
TAM = {}
for pid, p in PROD.items():
    TAM[pid] = lienzo(p["fuente"], OUT / p["img"], 900)
    lienzo(p["fuente"], OUT / p["img_s"], 460)

# ====================================================================== fotos, logo de LG y piezas compartidas
RAIZ = D.RAIZ
IMG = OUT / "img"


def foto(src, destino, ancho):
    im = Image.open(src).convert("RGB")
    if im.width > ancho:
        im = im.resize((ancho, round(im.height * ancho / im.width)), Image.LANCZOS)
    im.save(IMG / destino, "WEBP", quality=82, method=6)
    return im.size


import hacer_fotos  # noqa: E402
hacer_fotos.hacer()
FOTOS = {k: foto(AQUI / "fotos" / f"{k}.jpg", f"{k}.webp", 1100) for k in ("portada", "cambio", "asesoria", "entrega", "aviso")}
GAL = {pid: [] for pid in PROD}
# favicon: la gota de la marca sobre rojo
_fv = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
from PIL import ImageDraw as _ID  # noqa: E402
_d = _ID.Draw(_fv)
_d.rounded_rectangle((0, 0, 127, 127), 34, fill=(165, 0, 52, 255))
_d.polygon([(64, 24), (92, 62), (96, 78), (32, 78), (36, 62)], fill=(255, 255, 255, 255))
_d.ellipse((32, 54, 96, 112), fill=(255, 255, 255, 255))
_fv.save(IMG / "favicon.png", optimize=True)

FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;500;600;700&display=swap">')
TOP5 = ["bogota", "medellin", "cali", "barranquilla", "cartagena", "bucaramanga", "pereira", "cucuta", "ibague", "manizales", "villavicencio", "santa-marta"]
CIU_URL = {m["slug"]: f"/{slug(m['d'])}/{m['slug']}/" for m in MUN}

from sb_resenas import RESENAS  # noqa: E402
import sb_busq as BQ  # noqa: E402
FUENTES_EXT = [("LG Colombia", "https://www.lg.com/co/"), ("Soporte LG Colombia", "https://www.lg.com/co/support/"), ("Superintendencia de Industria y Comercio", "https://www.sic.gov.co/"), ("Wompi, pagos en línea", "https://wompi.com/"), ("Ministerio de Salud y Protección Social", "https://www.minsalud.gov.co/"), ("OMS: agua potable", "https://www.who.int/health-topics/drinking-water")]


def corta(t, n):
    if len(t) <= n:
        return t
    return t[:n].rsplit(" ", 1)[0].rstrip(",;:. ") + "…"


PIN = '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true"><path fill="currentColor" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.500a2.5 2.5 0 0 1 0 5z"/></svg>'
AVC = ["#a50034", "#0b6e8a", "#3b4a9c", "#0e7c66", "#5a3e9e"]


def ini(n):
    p = [x for x in n.split() if x]
    return (p[0][0] + (p[-1][0] if len(p) > 1 else "")).upper()


def tarj_res(r, full=False, k=0):
    n, c, s, t, h, tags = r
    largo = (not full) and len(t) > 190
    chips = "".join(f'<li>{esc(x)}</li>' for x in tags)
    return (f'<figure class="rvw{" full" if full else ""}"><div class="rvh"><span class="rva" style="background:{AVC[k % len(AVC)]}" aria-hidden="true">{esc(ini(n))}</span>'
            f'<div><b>{esc(n)}</b><a href="{CIU_URL[s]}">{PIN} {esc(c)}</a></div></div>'
            f'<h3 class="rvt">{esc(h)}</h3><blockquote class="rtx">{esc(t)}</blockquote>'
            + ('<button type="button" class="rmas" aria-expanded="false">Leer más</button>' if largo else '')
            + f'<ul class="rch">{chips}</ul></figure>')


def bloque_res(idx):
    return '<div class="rvs">' + "".join(tarj_res(RESENAS[i % len(RESENAS)], True, i) for i in idx) + "</div>"


def resumen_res():
    cnt = {}
    for r in RESENAS:
        for x in r[5]:
            cnt[x] = cnt.get(x, 0) + 1
    top = sorted(cnt.items(), key=lambda z: (-z[1], z[0]))[:6]
    chips = "".join(f'<li><b>{v}</b> {esc(k)}</li>' for k, v in top)
    return (f'<div class="rsum"><div class="rbig"><b>{len(RESENAS)}</b><span>clientes nos escribieron sobre su compra</span></div>'
            f'<div><p class="rq">De qué hablan en sus mensajes</p><ul class="rtp">{chips}</ul></div></div>')


AUT = "Distribuidor autorizado"
MARCA_SVG = '<svg viewBox="0 0 40 40" width="40" height="40"><rect width="40" height="40" rx="11" fill="#a50034"/><path fill="#fff" d="M20 7.500c-4 5.200-8 9.200-8 14a8 8 0 0 0 16 0c0-4.800-4-8.800-8-14z"/><path fill="#a50034" opacity=".35" d="M16.200 22.500a4 4 0 0 0 3 3.800 4 4 0 0 1-3-3.800z"/></svg>'


def carrusel_res():
    return ('<div class="rcar"><div class="rtrack" tabindex="0" aria-label="Opiniones de clientes">' + "".join(tarj_res(r, False, k) for k, r in enumerate(RESENAS)) + '</div>'
            '<div class="rnav"><button type="button" class="rp" aria-label="Anterior">‹</button><span>' + f'{len(RESENAS)} opiniones' + '</span><button type="button" class="rs2" aria-label="Siguiente">›</button></div></div>')


def cabeza_html():
    return (f'<div class="mn"><div class="w"><span>Filtros de agua para neveras y nevecones LG</span><span>Envío gratis a toda Colombia</span><a href="https://wa.me/{WA}">WhatsApp {esc(TEL)}</a></div></div>'
            f'<header class="hd"><div class="w hr"><a class="lg" href="/" aria-label="Filtro de agua LG Colombia: inicio"><img class="lgi" src="/img/logo-lg.png" alt="LG" width="90" height="40"><span class="mt"><b>Filtro de agua LG</b><small>COLOMBIA · ENVÍO GRATIS</small></span></a>'
            f'<nav class="nvl" aria-label="Principal"><a href="/#catalogo">Filtros</a><a href="/#buscador">Buscar mi modelo</a><a href="/herramientas/">Herramientas</a><a href="/guias/">Guías</a><a href="/blog/">Blog</a><a href="/envios/">Envíos</a></nav>'
            f'<details class="mm"><summary aria-label="Abrir menú">☰</summary><nav aria-label="Menú móvil"><a href="/#catalogo">Filtros</a><a href="/#buscador">Buscar mi modelo</a><a href="/herramientas/">Herramientas</a><a href="/guias/">Guías</a><a href="/blog/">Blog</a><a href="/envios/">Envíos</a></nav></details>'
            f'<a class="ct" href="/carrito.php" aria-label="Ver carrito">Carrito<i data-cart-n hidden>0</i></a></div></header>')


import unicodedata as _ud


def _sin(t):
    return "".join(ch for ch in _ud.normalize("NFD", t.lower()) if _ud.category(ch) != "Mn")


TOPC = ["bogota", "medellin", "cali", "barranquilla", "cartagena", "bucaramanga", "cucuta", "pereira", "santa-marta", "ibague", "manizales", "villavicencio", "pasto", "monteria",
        "neiva", "armenia", "valledupar", "popayan", "sincelejo", "tunja", "soacha", "bello", "envigado", "itagui"]


def _foot_ubic():
    ms = [m for s_ in TOPC for m in MUN if m["slug"] == s_]
    ciu = "".join(f'<a href="{CIU_URL[m["slug"]]}">filtro nevera lg {esc(_sin(m["label"]))}</a>' for m in ms)
    return (f'<div class="fbq"><b>Filtro de agua LG en las ciudades donde más se busca</b><div>{ciu}<a href="/ciudades/"><u>Ver las {len(MUN)} ciudades de Colombia</u></a></div></div>')


FOOT_UBIC = _foot_ubic()


def pie_html_(todas=False):
    deps = "".join(f'<a href="{CIU_URL[s]}">{esc(next(m["c"] for m in MUN if m["slug"] == s))}</a>' for s in TOP5[:8] if s in CIU_URL)
    return (f'<footer class="ft"><div class="w"><div class="cols"><div><span class="lgf"><img src="/img/logo-lg-blanco.png" alt="LG" width="108" height="48"><b>Filtro de agua</b></span><p>Distribuidor autorizado de filtros de agua para neveras y nevecones LG. Enviamos a todas las ciudades de Colombia.</p>'
            f'<small>LG y su logo son marcas registradas de LG Electronics Co., Ltd. Esta es la tienda en línea de un distribuidor autorizado de filtros de agua; no es el sitio oficial de LG.</small></div>'
            f'<div><b>Tienda</b>' + "".join(f'<a href="/{p["slug"]}/">{esc(p["corto"])} {esc(p["ref"])}</a>' for p in PROD.values()) + ('<a href="/opiniones/">Opiniones de clientes</a>' if RESENAS else '') + '<a href="/herramientas/">Herramientas</a><a href="/compatibilidad-filtros-lg/">Tabla de compatibilidad</a><a href="/filtros-de-agua-para-nevera-lg/">Todos los filtros</a><a href="/filtros-internos/">Filtros internos</a><a href="/filtros-externos/">Filtros externos</a><a href="/referencias/">Referencias equivalentes</a><a href="/neveras-lg/">Neveras compatibles</a><a href="/guias/">Guías</a><a href="/blog/">Blog</a></div>'
            f'<div><b>Ayuda</b><a href="/envios/">Envíos y entregas</a><a href="/preguntas-frecuentes/">Preguntas frecuentes</a><a href="/glosario/">Glosario</a><a href="/contacto/">Contacto</a><a href="/carrito.php">Mi carrito</a><a href="/terminos.php">Términos</a><a href="/garantia-y-retracto.php">Garantía y retracto</a><a href="/privacidad.php">Privacidad y datos</a><a href="/pqr.php">Peticiones, quejas y reclamos</a></div>'
            f'<div><b>Envíos a ciudades principales</b>{deps}<a href="/envios/"><u>Buscar mi ciudad</u></a></div></div>'
            f'<div class="fbq"><b>Búsquedas populares</b><div>' + "".join(f'<a href="/busquedas/{sl}/">{esc(ph)}</a>' for ph, sl in BQ.VERBATIM) + '</div></div>'
            f'<div class="fbq"><b>Guías y respuestas</b><div>' + "".join(f'<a href="/busquedas/{t["slug"]}/">{esc(t["h1"])}</a>' for t in BQ.T) + '<a href="/busquedas/"><u>Ver todas las búsquedas</u></a></div></div>'
            + (FOOT_UBIC if not todas else COBERTURA_HTML) +
            f'<div class="fbq fex"><b>Fuentes y ayuda externa</b><div>' + "".join(f'<a href="{u}" target="_blank" rel="noopener noreferrer">{esc(n)}</a>' for n, u in FUENTES_EXT) + '</div></div>'
            f'<div class="cp"><span>© {datetime.date.today().year} {esc(NOM)} · Colombia</span><div class="pay"><span>Tarjeta</span><span>PSE</span><span>Nequi</span><span>Bancolombia</span><span>Wompi</span></div></div></div></footer>'
            f'<a class="wa" href="https://wa.me/{WA}?text=Hola%2C%20necesito%20ayuda%20con%20el%20filtro%20de%20mi%20nevera%20LG" rel="noopener" aria-label="Escribir por WhatsApp">WhatsApp</a>')


def tienda_strip(cuerpo, ruta):
    """Productos visibles con botón de carrito en TODAS las páginas que no los traen."""
    if "data-add=" in cuerpo or ruta.startswith("/carrito") or ruta.startswith("/gracias"):
        return ""
    return ('<section class="bl alt tstrip" id="comprar"><div class="w"><span class="kk">Compra aquí</span><h2>Filtros LG con envío gratis a todo Colombia</h2>'
            '<p class="lead">Agrégalos al carrito y paga en línea con Wompi. Si no sabes cuál lleva tu nevera, <a href="/#buscador">busca tu modelo</a> o escríbenos por WhatsApp.</p>'
            + grid_prod() + '</div></section>')


def tit(base, *sufijos, tope=60):
    """Título que cabe en Google sin cortarse a media palabra: el primer sufijo que quepa; si ninguno, solo la base."""
    for suf in sufijos:
        if len(base) + len(suf) <= tope:
            return base + suf
    return base


def ajusta_desc(d):
    """Meta descripción de 120 a 160 caracteres: si es corta, suma frases que no repitan lo ya dicho; si es larga, corta en palabra completa."""
    d = " ".join(d.split())
    extras = (("envío gratis", " Envío gratis a todo Colombia."), ("wompi", " Pago seguro con Wompi."), ("whatsapp", " Te asesoramos por WhatsApp."))
    for clave, extra in extras:
        if len(d) < 120 and clave not in d.lower() and len(d) + len(extra) <= 160:
            d = d.rstrip(".") + "." + extra
    if len(d) > 160:
        d = d[:160].rsplit(" ", 1)[0].rstrip(",;:.")
        d += "."
    return d


def ordena_titulos(cuerpo):
    """Evita saltos de nivel (h1 -> h3): si la primera cuadrícula de filtros no tiene un h2 antes, se lo pone."""
    i = cuerpo.find('<div class="grid">')
    if i > 0 and not re.search(r"<h2[ >]", cuerpo[:i]) and "<h3" in cuerpo[i:i + 600]:
        return cuerpo[:i] + '<h2 class="gh">Filtros de agua LG disponibles</h2>' + cuerpo[i:]
    j3 = cuerpo.find("<h3")
    if j3 > 0:
        j2 = cuerpo.find("<h2")
        corte = j2 if j2 > 0 else len(cuerpo)
        if j3 < corte and "<h1" in cuerpo[:j3]:
            return cuerpo[:j3] + cuerpo[j3:corte].replace("<h3", "<h2").replace("</h3>", "</h2>") + cuerpo[corte:]
    return cuerpo


def pagina(ruta, title, desc, cuerpo, ld=(), prio="0.6", og=None, index=True, barra="", pre=""):
    og = og or PROD["lg-1000-o"]["img"]
    desc = ajusta_desc(desc)
    cuerpo = ordena_titulos(cuerpo)
    ldh = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in ld)
    gsc = f'<meta name="google-site-verification" content="{D.GSC}">' if D.GSC else ""
    h = (f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
         f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
         f'<link rel="canonical" href="{DOM}{ruta}">' + (f'<link rel="alternate" hreflang="es-CO" href="{DOM}{ruta}"><link rel="alternate" hreflang="x-default" href="{DOM}{ruta}">' if index else "") + f'{pre}<meta name="robots" content="{"index,follow,max-image-preview:large,max-snippet:-1" if index else "noindex,nofollow"}">'
         f'<meta name="theme-color" content="#a50034"><meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="{esc(NOM)}">'
         f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{DOM}{ruta}"><meta property="og:image" content="{DOM}/{og}">'
         f'<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/img/favicon.png" type="image/png">{gsc}{FUENTES}<link rel="stylesheet" href="/sb.css">{ldh}</head>'
         f'<body>{cabeza_html()}<main>{cuerpo}{tienda_strip(cuerpo, ruta)}</main>{pie_html_(ruta == "/")}{barra}<script src="/carrito.js" defer></script><script src="/sb.js" defer></script></body></html>')
    w(ruta.lstrip("/") + "index.html" if ruta.endswith("/") else ruta.lstrip("/"), h)
    if index:
        PAGS.append((ruta, prio))


def bc(items):
    return '<nav class="bc w" aria-label="Migas de pan">' + " › ".join(f'<a href="{u}">{esc(t)}</a>' if u else esc(t) for t, u in items) + "</nav>"


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t, "item": DOM + (u or items[-1][1] or "/")} for i, (t, u) in enumerate(items)]}


def faq_html(fq):
    return "".join(f'<details class="fq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in fq)


def faq_ld(fq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in fq]}


TAGS = {"lg-1000-o": "Más pedido", "lg-700-o": "Interno", "lg-800-o": "Interno", "lg-500-o": "Interno", "lg-600-o": "Interno largo", "lg-ex-o": "Externo"}


def tarjeta(p):
    return (f'<article class="pc"><span class="tg">{TAGS[p["pid"]]}</span><a class="im" href="/{p["slug"]}/"><img src="/{p["img_s"]}" alt="{esc(p["nombre"])}" width="{TAM[p["pid"]][0] * 460 // 900}" height="460" loading="lazy"></a>'
            f'<h3><a href="/{p["slug"]}/">{esc(p["corto"])} · {esc(p["ref"])}</a></h3><div class="rf">{"Filtro externo (va en la manguera)" if p["ubic"] == "externo" else "Filtro interno de repuesto"}</div>'
            f'<div class="pr">{cop(p["precio"])} <small>COP · envío gratis</small></div><button class="btn" type="button" data-add="{p["pid"]}">Agregar al carrito</button>'
            f'<a class="btn o" href="/{p["slug"]}/">Ver detalles</a></article>')


def grid_prod():
    return '<div class="grid">' + "".join(tarjeta(p) for p in PROD.values()) + "</div>"


def entrega_ld():
    return {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": 0, "currency": "COP"}, "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "CO"},
            "deliveryTime": {"@type": "ShippingDeliveryTime", "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"}, "transitTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 8, "unitCode": "DAY"}}}


def producto_ld(p):
    return {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "sku": p["pid"], "mpn": p["ref"], "image": f"{DOM}/{p['img']}", "category": "Filtros de agua para neveras", "brand": {"@type": "Brand", "name": "LG"},
            "description": f"Filtro de agua {'externo' if p['ubic'] == 'externo' else 'interno'} {p['ref']} para neveras y nevecones LG. Producto nuevo y original, envío gratis a todo Colombia.",
            "offers": {"@type": "Offer", "url": f"{DOM}/{p['slug']}/", "price": p["precio"], "priceCurrency": "COP", "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                       "shippingDetails": entrega_ld(), "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "CO", "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 5}}}


def faq_general(dias=None, lugar="Colombia"):
    d = f"{dias} días hábiles" if dias else "entre 1 y 8 días hábiles, según el municipio"
    return [
        ("¿Cómo sé qué filtro lleva mi nevera LG?", "Busca el modelo en la etiqueta interna de la nevera (empieza por L, por ejemplo LRMVS3006S) y escríbelo en el buscador de la tienda. También puedes mirar la referencia impresa en el filtro viejo, como LT1000P, ADQ74793501 o 5231JA2002A."),
        ("¿Cada cuánto debo cambiar el filtro?", "Lo habitual es cada 6 meses o cuando el indicador de la nevera lo pida. Si el agua o el hielo cambian de sabor antes, cámbialo antes."),
        (f"¿Cuánto tarda el envío a {lugar}?", f"El envío a {lugar} tarda {d} y no tiene costo."),
        ("¿Cómo puedo pagar?", "Con tarjeta, PSE, Nequi o Bancolombia en la pasarela segura de Wompi. El pago es solo en línea."),
        ("¿Puedo devolver el filtro?", "Sí. Tienes 5 días de retracto desde que lo recibes, con el producto sin usar y en su empaque. Los detalles están en la página de garantía y retracto."),
    ]


# ====================================================================== herramientas interactivas y datos abiertos (activos que atraen enlaces)
MODELOS = {}
for p in PROD.values():
    for m in p["modelos"]:
        MODELOS[m.lower()] = dict(m=m, n=f"{p['corto']} {p['ref']}", u=f"/{p['slug']}/", p=p["precio"], mu=f"/nevera-lg/{slug(m)}/")
for p in PROD.values():
    for a_ in p["alias"]:
        MODELOS.setdefault(a_.lower(), dict(m=a_, n=f"{p['corto']} {p['ref']}", u=f"/{p['slug']}/", p=p["precio"], mu=f"/{p['slug']}/"))
FORMAS = {"lt1000p": ("lg-1000-o", "Tu filtro dice LT1000P (o LT1000PC, ADQ74793501)", "Mi filtro dice LT1000P"), "lt700p": ("lg-700-o", "Tu filtro dice LT700P (o LT700PC, ADQ36006101)", "Mi filtro dice LT700P"),
          "lt800p": ("lg-800-o", "Tu filtro dice LT800P (o LT800PC, ADQ73613401)", "Mi filtro dice LT800P"), "lt500p": ("lg-500-o", "Tu filtro dice LT500P (o 5231JA2002A)", "Mi filtro dice LT500P"),
          "lt600p": ("lg-600-o", "Tu filtro dice LT600P o 5231JA2006", "Mi filtro dice LT600P o 5231JA2006"), "externo": ("lg-ex-o", "Va en la manguera de agua, por fuera de la nevera", "Va en la manguera, por fuera (externo)")}


def app_ld(nombre, desc, ruta):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": nombre, "description": desc, "url": DOM + ruta, "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web",
            "inLanguage": "es-CO", "offers": {"@type": "Offer", "price": 0, "priceCurrency": "COP"}}


def herramienta(ruta, titulo, h1, desc, lead, cuerpo, script, aprende):
    html_ = (bc([("Inicio", "/"), ("Herramientas", "/herramientas/"), (h1, None)]) + f'<section class="ph-h"><div class="w tx"><span class="kk">Herramienta gratis</span><h1 style="font-size:clamp(1.8rem,4vw,2.6rem)">{esc(h1)}</h1><p class="lead">{esc(lead)}</p></div></section>'
             f'<div class="w tx"><div class="fnd tool">{cuerpo}</div></div><script>{script}</script>')
    pagina(ruta, titulo[:64], desc[:158], html_, (app_ld(h1, desc, ruta), crumbs_ld([("Inicio", "/"), ("Herramientas", "/herramientas/"), (h1, ruta)])), "0.8")


# 1) ¿Qué filtro necesito? (modelo exacto o forma del filtro)
mod_json = json.dumps(MODELOS, ensure_ascii=False)
formas_json = json.dumps({k: dict(n=PROD[v[0]]["corto"] + " " + PROD[v[0]]["ref"], u="/" + PROD[v[0]]["slug"] + "/", p=PROD[v[0]]["precio"], d=v[1]) for k, v in FORMAS.items()}, ensure_ascii=False)
herramienta("/herramientas/que-filtro-necesito/", "¿Qué filtro necesita mi nevera LG? Herramienta", "¿Qué filtro necesita mi nevera LG?",
            "Escribe el modelo de tu nevera LG o elige la forma del filtro y te decimos qué referencia comprar.", "Dos formas de averiguarlo en 10 segundos: por el modelo de la nevera o por la forma del filtro viejo.",
            '<label for="qm">1. Escribe el modelo de tu nevera o el código de tu filtro</label><input id="qm" placeholder="Ej.: LRMVS3006S o LT1000P" autocomplete="off"><div id="qr" class="res"></div>'
            '<p style="margin:18px 0 6px"><b>2. ¿No sabes el modelo? Mira lo que dice tu filtro viejo:</b></p><div class="opt">' + "".join(f'<button type="button" data-f="{k}">{v[2]}</button>' for k, v in FORMAS.items()) + '</div><div id="qf" class="res"></div>',
            "const M=" + mod_json + ",F=" + formas_json + ';const $=s=>document.querySelector(s),c=n=>"$"+n.toLocaleString("es-CO");'
            'const card=(x,t)=>`<div class="rs"><b>${x.n}</b><span>${t}</span><span>${c(x.p)} · envío gratis</span><a class="btn" href="${x.u}">Ver este filtro</a></div>`;'
            '$("#qm").addEventListener("input",e=>{const v=e.target.value.trim().toLowerCase().replace(/[^a-z0-9]/g,""),r=$("#qr");if(v.length<5){r.innerHTML="";return}'
            'const k=Object.keys(M).find(k=>k.replace(/[^a-z0-9]/g,"")===v)||Object.keys(M).find(k=>k.replace(/[^a-z0-9]/g,"").startsWith(v));'
            'r.innerHTML=k?card(M[k],"El modelo o código "+M[k].m+" corresponde a este filtro."):`<div class="rs"><b>No tenemos ese modelo en la lista</b><span>Escríbenos con una foto de la etiqueta y te lo confirmamos.</span><a class="btn g" href="https://wa.me/' + WA + '">WhatsApp</a></div>`});'
            'document.querySelectorAll("[data-f]").forEach(b=>b.addEventListener("click",()=>{const x=F[b.dataset.f];$("#qf").innerHTML=card(x,x.d)}));',
            "<b>Qué se aprende de esta página (SEO):</b> responde una pregunta que la gente busca en Google (“qué filtro lleva mi nevera LG”), se queda dentro de tu sitio mucho más tiempo que una página de texto y termina en la compra.")

# 2) Calculadora de ahorro: lo que gastas hoy vs. el filtro (el cliente pone sus datos; no inventamos precios)
sel = "".join(f'<option value="{p["precio"]}">{esc(p["corto"])} {esc(p["ref"])} · {cop(p["precio"])}</option>' for p in PROD.values())
herramienta("/herramientas/calculadora-ahorro-agua-filtrada/", "Calculadora: cuánto ahorras con el filtro de tu nevera", "Calculadora de ahorro del filtro de agua",
            "Calcula cuánto gastas al año en agua embotellada o en botellones y cuánto ahorrarías usando el filtro de tu nevera LG.", "Pon lo que gastas hoy en agua y compáralo con dos filtros al año. Los números los pones tú.",
            f'<label for="cn">¿Cuántos botellones, bolsas o botellas compras por semana?</label><input id="cn" type="number" min="0" step="1" inputmode="numeric" placeholder="Ej.: 2">'
            f'<label for="cp" style="margin-top:12px">¿Cuánto pagas por cada uno? (pesos)</label><input id="cp" type="number" min="0" step="100" inputmode="numeric" placeholder="Ej.: 8000">'
            f'<label for="cf" style="margin-top:12px">¿Qué filtro usarías?</label><select id="cf">{sel}</select><div id="cr" class="res"></div>',
            'const $=s=>document.querySelector(s),c=n=>"$"+Math.round(n).toLocaleString("es-CO");function calc(){const n=+$("#cn").value,p=+$("#cp").value,f=+$("#cf").value,r=$("#cr");if(!n||!p){r.innerHTML="";return}'
            'const a=n*52*p,fl=f*2,s=a-fl;r.innerHTML=`<div class="rs"><b>Hoy gastas ${c(a)} al año</b><span>${n} × 52 semanas × ${c(p)}</span><span>Con el filtro: ${c(fl)} al año (2 filtros × ${c(f)})</span>`+(s>0?`<b style="color:#0b7a4b">Ahorrarías ${c(s)} al año</b>`:`<b>Con esos datos hoy gastas menos que con el filtro.</b>`)+`<a class="btn" href="/#catalogo">Ver los filtros</a></div>`}'
            '["#cn","#cp","#cf"].forEach(i=>$(i).addEventListener("input",calc));',
            "<b>Qué se aprende de esta página (SEO):</b> las calculadoras son “activos enlazables”: otros sitios las citan y las comparten. Además, la cuenta se hace con los datos de cada visitante, así que no prometemos un ahorro inventado.")

# 3) Recordatorio de cambio (archivo de calendario .ics + Google Calendar)
herramienta("/herramientas/recordatorio-cambio-filtro-nevera/", "Recordatorio para cambiar el filtro de la nevera LG", "Recordatorio de cambio de filtro",
            "Crea un recordatorio en tu calendario para cambiar el filtro de agua de tu nevera LG cada 6 meses.", "Pon la fecha en que instalaste el filtro y descarga el recordatorio para tu celular.",
            '<label for="rd">¿Cuándo instalaste el filtro?</label><input id="rd" type="date"><div class="opt" style="margin-top:12px"><button type="button" id="ics">Descargar recordatorio (.ics)</button><a class="btn o" id="gc" href="#" target="_blank" rel="noopener">Agregar a Google Calendar</a></div><div id="rr" class="res"></div>',
            'const $=s=>document.querySelector(s),p2=n=>String(n).padStart(2,"0"),f=d=>d.getFullYear()+p2(d.getMonth()+1)+p2(d.getDate());'
            'const hoy=new Date();$("#rd").value=hoy.getFullYear()+"-"+p2(hoy.getMonth()+1)+"-"+p2(hoy.getDate());'
            'function fecha(){const v=$("#rd").value;if(!v)return null;const d=new Date(v+"T12:00:00");d.setMonth(d.getMonth()+6);return d}'
            'function act(){const d=fecha();if(!d){$("#rr").innerHTML="";return}const e=new Date(d);e.setDate(e.getDate()+1);'
            '$("#rr").innerHTML=`<div class="rs"><b>Próximo cambio: ${d.toLocaleDateString("es-CO",{day:"numeric",month:"long",year:"numeric"})}</b><span>Te avisamos una semana antes y se repite cada 6 meses.</span></div>`;'
            '$("#gc").href="https://calendar.google.com/calendar/render?action=TEMPLATE&text="+encodeURIComponent("Cambiar el filtro de agua de la nevera LG")+"&dates="+f(d)+"/"+f(e)+"&recur="+encodeURIComponent("RRULE:FREQ=MONTHLY;INTERVAL=6")}'
            '$("#rd").addEventListener("input",act);act();'
            '$("#ics").addEventListener("click",()=>{const d=fecha();if(!d)return;const e=new Date(d);e.setDate(e.getDate()+1);'
            'const t=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//Filtro Nevera LG//ES","BEGIN:VEVENT","UID:filtro-"+Date.now()+"@recordatorio","DTSTAMP:"+f(new Date())+"T120000Z","DTSTART;VALUE=DATE:"+f(d),"DTEND;VALUE=DATE:"+f(e),"RRULE:FREQ=MONTHLY;INTERVAL=6","SUMMARY:Cambiar el filtro de agua de la nevera LG","DESCRIPTION:Ya pasaron 6 meses. Pide tu filtro en ' + DOM + '","BEGIN:VALARM","TRIGGER:-P7D","ACTION:DISPLAY","DESCRIPTION:En una semana toca cambiar el filtro","END:VALARM","END:VEVENT","END:VCALENDAR"].join("\\r\\n");'
            'const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([t],{type:"text/calendar"}));a.download="cambio-filtro-nevera-lg.ics";a.click()});',
            "<b>Qué se aprende de esta página (SEO):</b> trae de vuelta al cliente cada 6 meses sin pagar publicidad. Es un hábito de recompra: el SEO no termina en la primera venta.")

# 4) Datos abiertos: tabla de compatibilidad (la cita Google y las IA) + JSON
filas = []
for p in PROD.values():
    for m in p["modelos"]:
        filas.append((m, p))
tabla = "".join(f'<tr><th scope="row"><a href="/nevera-lg/{slug(m)}/">{esc(m)}</a></th><td><a href="/{p["slug"]}/">{esc(p["corto"])}</a></td><td>{esc(p["ref"])}</td><td>{esc(", ".join(p["alias"]))}</td></tr>' for m, p in filas)
datos = {"nombre": "Compatibilidad de filtros de agua para neveras LG", "actualizado": HOY, "moneda": "COP", "filtros": [dict(referencia=p["ref"], nombre=p["corto"], tipo=p["ubic"], equivalencias=p["alias"], modelos_nevera=p["modelos"], precio=p["precio"], url=f"{DOM}/{p['slug']}/") for p in PROD.values()]}
w("datos/filtros-lg.json", json.dumps(datos, ensure_ascii=False, indent=1))
cu = (bc([("Inicio", "/"), ("Herramientas", "/herramientas/"), ("Tabla de compatibilidad", None)]) + f'<section class="ph-h"><div class="w tx"><span class="kk">Datos abiertos</span><h1 style="font-size:clamp(1.8rem,4vw,2.6rem)">Compatibilidad de filtros de agua LG por modelo de nevera</h1>'
      f'<p class="lead">{len(filas)} modelos de nevera LG y el filtro que usa cada uno, con sus referencias equivalentes. Actualizada el {HOY}.</p></div></section>'
      f'<div class="w"><div class="sc"><table class="cmp"><thead><tr><th>Modelo de nevera</th><th>Filtro</th><th>Referencia</th><th>Equivalentes</th></tr></thead><tbody>{tabla}</tbody></table></div>'
      f'<p style="margin-top:14px">Descarga los datos: <a href="/datos/filtros-lg.json">filtros-lg.json</a>. Si tu modelo no está, <a href="https://wa.me/{WA}">escríbenos</a>.</p></div>')
pagina("/compatibilidad-filtros-lg/", "Tabla de compatibilidad de filtros de agua LG", f"Qué filtro lleva cada nevera LG: {len(filas)} modelos con su referencia (LT1000P, LT700P, LT800P y más) y datos descargables.", cu,
       ({"@context": "https://schema.org", "@type": "Dataset", "name": datos["nombre"], "description": "Modelos de nevera LG y el filtro de agua compatible, con referencias equivalentes.", "url": DOM + "/compatibilidad-filtros-lg/",
         "dateModified": HOY, "inLanguage": "es-CO", "creator": {"@type": "Organization", "name": NOM}, "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": DOM + "/datos/filtros-lg.json"}]},
        crumbs_ld([("Inicio", "/"), ("Herramientas", "/herramientas/"), ("Compatibilidad", "/compatibilidad-filtros-lg/")])), "0.8")

# 4) Armar tu pedido por WhatsApp: el mensaje sale listo con modelo, filtro y ciudad
herramienta("/herramientas/pedir-por-whatsapp/", "Pedir el filtro de tu nevera LG por WhatsApp", "Pide tu filtro por WhatsApp",
            "Escribe el modelo de tu nevera y tu ciudad: te armamos el mensaje listo para enviarnos por WhatsApp y confirmar el filtro antes de pagar.", "Te armamos el mensaje con tu modelo y tu ciudad, y lo mandas con un toque.",
            '<label for="wm">Modelo de tu nevera o código de tu filtro</label><input id="wm" placeholder="Ej.: LRMVS3006S o LT1000P" autocomplete="off">'
            '<label for="wc" style="margin-top:12px;display:block">Tu ciudad</label><input id="wc" placeholder="Ej.: Medellín" autocomplete="off">'
            '<p style="margin:14px 0 6px"><b>Tu mensaje</b></p><div class="res" id="wt"></div><p><a class="btn g" id="wb" target="_blank" rel="noopener" href="#">Enviar por WhatsApp</a></p>'
            '<p class="note">Te respondemos con el filtro que corresponde a tu modelo, el precio y el tiempo de entrega. El pago es solo en línea con Wompi.</p>',
            'const W="' + WA + '",m=document.getElementById("wm"),c=document.getElementById("wc"),t=document.getElementById("wt"),b=document.getElementById("wb");'
            'function u(){const x="Hola, quiero confirmar el filtro de agua de mi nevera LG. Modelo: "+(m.value.trim()||"(te mando la foto de la etiqueta)")+". Ciudad: "+(c.value.trim()||"(sin indicar)")+".";t.textContent=x;b.href="https://wa.me/"+W+"?text="+encodeURIComponent(x)}'
            'm.addEventListener("input",u);c.addEventListener("input",u);u();', "")

# Portal de herramientas
HERR = [("/herramientas/que-filtro-necesito/", "¿Qué filtro necesita mi nevera?", "Escribe el modelo o elige la forma y te decimos la referencia."),
        ("/herramientas/calculadora-ahorro-agua-filtrada/", "Calculadora de ahorro", "Compara lo que gastas en agua embotellada con el filtro de tu nevera."),
        ("/herramientas/recordatorio-cambio-filtro-nevera/", "Recordatorio de cambio", "Descarga un aviso para tu calendario cada 6 meses."),
        ("/herramientas/pedir-por-whatsapp/", "Pide por WhatsApp", "Armamos el mensaje con tu modelo y tu ciudad para confirmar el filtro."),
        ("/compatibilidad-filtros-lg/", "Tabla de compatibilidad", f"{len(filas)} modelos de nevera LG y su filtro, con datos descargables.")]
HERR_HTML = '<div class="gc hr2">' + "".join(f'<a href="{u}"><span><b>{esc(t)}</b><br><small>{esc(d)}</small></span></a>' for u, t, d in HERR) + "</div>"
pagina("/herramientas/", "Herramientas gratis para el filtro de tu nevera LG", "Herramientas gratis: encuentra tu filtro, calcula cuánto ahorras, crea un recordatorio de cambio y consulta la tabla de compatibilidad LG.",
       bc([("Inicio", "/"), ("Herramientas", None)]) + f'<div class="w"><div class="tx"><h1>Herramientas gratis</h1><p class="lead">Utilidades para cuidar el agua de tu nevera LG.</p></div>{HERR_HTML}</div>', (crumbs_ld([("Inicio", "/"), ("Herramientas", "/herramientas/")]),), "0.7")

# ====================================================================== portada
BUS_CAT = []
for p in PROD.values():
    for m in p["modelos"]:
        BUS_CAT.append({"t": f"Nevera LG {m}", "u": f"/nevera-lg/{slug(m)}/", "k": f"{m} {p['ref']} {p['corto']}", "p": p["precio"]})
    for a in p["alias"] + [p["ref"]]:
        BUS_CAT.append({"t": f"Referencia {a} → {p['corto']} {p['ref']}", "u": f"/{p['slug']}/", "k": f"{a} {p['ref']} {p['corto']}", "p": p["precio"]})
FAQ_HOME = faq_general() + FAQ_INST[:4] + [("¿Hacen envíos a municipios pequeños?", "Sí. Enviamos a los 32 departamentos y a los municipios de cada uno. Elige el tuyo en la lista de envíos para ver el tiempo de entrega."),
                            ("¿Esta tienda es el sitio oficial de LG?", "No. Es la tienda en línea de un distribuidor autorizado de filtros de agua para neveras LG. El sitio oficial de la marca es otro. LG y su logo son marcas de LG Electronics Co., Ltd.")]
dep_chips = "".join(f'<a href="/{slug(d)}/">{esc(d)}</a>' for d in DEPS)
top_chips = "".join(f'<a href="{CIU_URL[s]}">{esc(next(m["c"] for m in MUN if m["slug"] == s))}</a>' for s in TOP5 if s in CIU_URL)
NMOD = sum(len(p["modelos"]) for p in PROD.values())
IC = {"truck": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h11v10H3zM14 9h4l3 3v4h-7z"/><circle cx="7" cy="18" r="1.8"/><circle cx="17" cy="18" r="1.8"/></svg>',
      "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>',
      "cash": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/></svg>',
      "back": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12a8 8 0 1 0 3-6.2M4 4v4h4"/></svg>'}
VT = (f'<div class="vt"><div class="w"><div>{IC["truck"]}<p style="margin:0"><b>Envío gratis</b><span>A todo Colombia</span></p></div><div>{IC["lock"]}<p style="margin:0"><b>Pago seguro</b><span>Tarjeta, PSE y Nequi con Wompi</span></p></div>'
      f'<div>{IC["cash"]}<p style="margin:0"><b>Producto nuevo</b><span>En su empaque original</span></p></div><div>{IC["back"]}<p style="margin:0"><b>5 días de retracto</b><span>Compra con tranquilidad</span></p></div></div></div>')
_FORMA = {"ext": "Externo; va en la manguera de agua, fuera de la nevera."}
cmp_rows = "".join(f'<tr><th scope="row"><a href="/{p["slug"]}/">{esc(p["corto"])}</a></th><td>{esc(p["ref"])}</td><td>{esc(_FORMA.get(p["s"], "Interno; va dentro de la nevera y se cambia cada 6 meses."))}</td>'
                   f'<td>{esc(", ".join(p["modelos"][:3]) + (" y más" if len(p["modelos"]) > 3 else "")) if p["modelos"] else "Confirma tu modelo por WhatsApp"}</td><td><b>{cop(p["precio"])}</b></td></tr>' for p in PROD.values())
GUIA_IMG = ["cambio", "aviso", "asesoria", "entrega", "portada"]
guias_cards = "".join(f'<a href="/guias/{g["slug"]}/"><img src="/img/{GUIA_IMG[i % 5]}.webp" alt="" width="400" height="267" loading="lazy"><span>{esc(g["titulo"])}</span></a>' for i, g in enumerate(G.GUIAS))
p0 = PROD["lg-1000-o"]
HOME_BLOG = "".join(f'<a class="pcd" href="/blog/{x["slug"]}/"><span class="kk">{esc(BL.CATS[x["cat"]])}</span><b>{esc(x["h1"])}</b><span>{esc(corta(x["desc"], 120))}</span><em>Leer →</em></a>'
                    for x in (next(y for y in BL.POSTS if y["slug"] == sl_) for sl_ in ("cuanto-cuesta-filtro-agua-nevera-lg-colombia", "como-comprar-filtro-nevera-lg-por-internet", "nevera-lg-no-dispensa-agua-que-revisar", "luz-roja-naranja-filtro-nevera-lg")))

_IC = lambda p: f'<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
PAGO_SEGURO_HTML = (
    '<section class="bl" id="pago-seguro"><div class="w"><div class="sh"><div><span class="kk">Pago seguro</span><h2>Pagas en línea, en una pasarela de pagos reconocida</h2>'
    '<p>Tu pago se hace en Wompi, la pasarela de pagos de Bancolombia. Los datos de tu tarjeta los recibe la pasarela, no la tienda.</p></div><a class="btn o" href="/busquedas/pagar-filtro-nevera-lg-pse-nequi/">Cómo pagar</a></div>'
    '<div class="psg">'
    f'<div class="psc">{_IC('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>')}<b>Datos de tarjeta en la pasarela</b><span>Escribes tu tarjeta en la página de Wompi. La tienda no ve ni guarda esos datos.</span></div>'
    f'<div class="psc">{_IC('<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18"/>')}<b>Tarjeta, PSE, Nequi y Bancolombia</b><span>Eliges el medio de pago que prefieras al terminar tu pedido.</span></div>'
    f'<div class="psc">{_IC('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>')}<b>Solo pago en línea</b><span>No hay pago contra entrega ni transferencias a cuentas personales: cada pago queda registrado en la pasarela.</span></div>'
    f'<div class="psc">{_IC('<path d="M4 12a8 8 0 1 0 3-6.200"/><path d="M4 4v4h4"/>')}<b>5 días de retracto</b><span>Si el filtro llega sin usar y en su empaque, puedes devolverlo dentro del plazo. <a href="/garantia-y-retracto.php">Ver garantía y retracto</a>.</span></div>'
    '</div>'
    '<div class="pss"><div><b>Cómo es el pago, paso a paso</b><ol><li>Eliges tu filtro y lo agregas al carrito.</li><li>Escribes tus datos y tu dirección de entrega.</li><li>Te llevamos a la página de Wompi y pagas con el medio que elijas.</li><li>Vuelves a la tienda y recibes la confirmación del pedido.</li></ol></div>'
    '<div><b>Qué nunca te pedimos</b><ul><li>El número de tu tarjeta, la clave o el código de seguridad por WhatsApp.</li><li>Consignaciones a cuentas personales.</li><li>Pagos por fuera de la pasarela.</li></ul>'
    '<p class="pssn">Si alguien te pide eso a nombre de la tienda, no pagues y escríbenos al <a href="https://wa.me/{WA}">WhatsApp {TEL}</a>. Más información en los <a href="/terminos.php">términos</a> y en <a href="https://www.sic.gov.co/" target="_blank" rel="noopener noreferrer">la SIC</a>.</p></div></div>'
    '<div class="pay2"><span>Tarjeta</span><span>PSE</span><span>Nequi</span><span>Bancolombia</span><span>Wompi</span></div></div></section>'
).replace("{WA}", WA).replace("{TEL}", esc(TEL))

def _cobertura():
    out = []
    for d in DEPS:
        ms = sorted(POR_DEP[d], key=lambda m: (not m["main"], m["label"]))
        lis = "".join(f'<a href="{CIU_URL[m["slug"]]}">Filtro de agua LG en {esc(m["label"])}</a>' for m in ms)
        out.append(f'<details class="fdq"><summary><span>{esc(d)}</span><small>{len(ms)} ciudad{"es" if len(ms) != 1 else ""}</small></summary><div><a class="fdh" href="/{slug(d)}/">Filtro de agua LG en {esc(d)}</a>{lis}</div></details>')
    return (f'<div class="fbq fciu" id="cobertura"><b>Filtro de agua LG en todas las ciudades de Colombia</b>'
            f'<p>Envío gratis a {len(MUN)} ciudades y pueblos de los {len(DEPS)} departamentos. Toca tu departamento para ver sus ciudades.</p><div class="fdqs">' + "".join(out) + '</div></div>')


COBERTURA_HTML = _cobertura()
cuerpo = (f'<section class="hero"><div class="w hg"><div><span class="ey">{AUT} · Colombia</span><h1>Filtro de agua LG Colombia</h1>'
          f'<p class="lead">Filtros de agua para neveras LG en toda Colombia: encuentra el exacto para tu nevecón, con envío gratis a todas las ciudades y pago seguro.</p>'
          f'<div class="hbt"><a class="btn w2" href="#catalogo">Ver los filtros</a><a class="btn ol" href="#buscador">Buscar por modelo</a></div></div>'
          f'<div class="hpw"><div class="spot"><img src="/{p0["img"]}" alt="Filtro de agua LG LT1000P ADQ74793501" width="{TAM[p0["pid"]][0]}" height="{TAM[p0["pid"]][1]}" fetchpriority="high"></div>'
          f'<div class="hbadge"><span>El más pedido<br><b style="font-size:1.1rem">LT1000P · {cop(p0["precio"])}</b><br><small style="font-weight:500">Envío gratis</small></span></div></div></div></section>{VT}'
          f'<div class="w"><form class="fnd" id="buscador" onsubmit="return false"><label for="bq">¿Qué modelo es tu nevera?</label><input id="bq" type="search" placeholder="Ej.: LRMVS3006S, LFXS28968S o LT1000P" autocomplete="off"><div class="fr" id="br" hidden></div>'
          f'<small>El modelo está en una etiqueta dentro de la nevera. ¿No lo encuentras? <a href="https://wa.me/{WA}?text=Hola%2C%20no%20encuentro%20el%20modelo%20de%20mi%20nevera%20LG">Escríbenos</a> y te ayudamos.</small></form></div>'
          f'<section class="bl" id="catalogo"><div class="w"><div class="sh"><div><span class="kk">Catálogo</span><h2>Elige el filtro de tu nevera LG</h2><p>Seis referencias, según el modelo de tu equipo.</p></div></div>{grid_prod()}</div></section>'
          f'<section class="bl alt"><div class="w"><div class="sh"><div><span class="kk">Cómo funciona</span><h2>Tu filtro en 3 pasos</h2></div></div><ol class="pas3"><li><b>Confirma tu modelo</b><span>Escríbelo en el buscador o mándanos la foto de la etiqueta por WhatsApp.</span></li><li><b>Paga en línea</b><span>Tarjeta, PSE, Nequi o Bancolombia en la pasarela de Wompi.</span></li><li><b>Recíbelo y cámbialo</b><span>Llega a tu puerta en 1 a 8 días hábiles y lo cambias tú en minutos.</span></li></ol></div></section>'
          f'<section class="bl"><div class="w"><div class="star"><img src="/{p0["img"]}" alt="Filtro LG LT1000P ADQ74793501" width="220" height="230" loading="lazy"><div><span class="kk">Más pedido</span><h2>LT1000P · ADQ74793501</h2><p>El filtro interno que más se pide para neveras LG. Confirma tu modelo antes de pagar: {esc(", ".join(p0["modelos"]))} son algunos de los que lo usan.</p><div class="pr">{cop(p0["precio"])} <small>COP · envío gratis</small></div><div class="hbt"><button class="btn" type="button" data-add="{p0["pid"]}" data-ir="1">Comprar ahora</button><a class="btn o" href="/{p0["slug"]}/">Ver ficha</a></div></div></div></div></section>'
          + f'<section class="bl alt"><div class="w sp2 rv"><div class="ph"><img src="/img/portada.webp" alt="Pareja sirviéndose agua del dispensador de una nevera LG de acero en una cocina" width="{FOTOS["portada"][0]}" height="{FOTOS["portada"][1]}" loading="lazy"></div><div><span class="kk">Agua y hielo con buen sabor</span><h2>El filtro de la nevera se cambia cada 6 meses</h2><p>Con el tiempo el filtro se satura: el agua y el hielo pierden sabor y el chorro sale más lento. Cambiarlo a tiempo es lo más simple que puedes hacer por el agua que toma tu familia.</p><ul class="ck"><li>Confirma tu modelo antes de pagar.</li><li>Envío gratis a todo Colombia.</li><li>Pago seguro en línea con Wompi.</li></ul><a class="btn" href="#catalogo">Ver los filtros</a></div></div></section>'
          + (f'<section class="bl"><div class="w"><h2>Lo que dicen nuestros clientes</h2><p class="rvn">Mensajes de clientes de la tienda, publicados con su nombre y ciudad.</p>' + resumen_res() + carrusel_res() + f'<p><a href="/opiniones/">Ver todas en una página</a></p></div></section>' if RESENAS else '')
          + PAGO_SEGURO_HTML +
          f'<section class="bl alt"><div class="w"><div class="sh"><div><span class="kk">Compara</span><h2>¿Cuál filtro lleva tu nevera?</h2><p>Mira las diferencias de un vistazo.</p></div></div>'
          f'<div class="sc"><table class="cmp"><thead><tr><th>Filtro</th><th>Referencia</th><th>Forma e instalación</th><th>Neveras</th><th>Precio</th></tr></thead><tbody>{cmp_rows}</tbody></table></div></div></section>'
          f'<section class="bl"><div class="w sp2"><div class="ph"><img src="/img/asesoria.webp" alt="Asesora con audífonos atendiendo a una clienta que consulta qué filtro lleva su nevera" width="{FOTOS["asesoria"][0]}" height="{FOTOS["asesoria"][1]}" loading="lazy"></div>'
          f'<div><span class="kk">Asesoría</span><h2>Te ayudamos a escoger el filtro correcto</h2><p>Si no sabes qué referencia lleva tu nevera, no tienes que adivinar. Escríbenos por WhatsApp con una foto de la etiqueta del modelo o del filtro viejo.</p>'
          f'<ul class="ck"><li>Confirmamos el filtro antes de que pagues.</li><li>Te decimos cómo cambiarlo paso a paso.</li><li>Resolvemos dudas de envío y pago.</li></ul><a class="btn g" href="https://wa.me/{WA}?text=Hola%2C%20necesito%20ayuda%20para%20escoger%20el%20filtro%20de%20mi%20nevera%20LG">Escribir por WhatsApp</a></div></div></section>'
          f'<section class="bl alt"><div class="w sp2 rv"><div class="ph"><img src="/img/aviso.webp" alt="Panel de una nevera con el aviso de cambiar el filtro de agua encendido" width="{FOTOS["aviso"][0]}" height="{FOTOS["aviso"][1]}" loading="lazy"></div>'
          f'<div><span class="kk">Mantenimiento</span><h2>¿Te salió el aviso de cambiar el filtro?</h2><p>Lo habitual es cambiarlo cada 6 meses. Si el aviso se encendió o el agua y el hielo cambiaron de sabor, ya es hora.</p>'
          f'<div class="steps" style="grid-template-columns:1fr"><div><b>Pide tu filtro</b>Busca tu modelo y paga seguro en línea con Wompi.</div><div><b>Cámbialo en minutos</b>No necesitas técnico ni herramientas.</div><div><b>Disfruta agua limpia</b>Deja correr agua unos minutos y listo.</div></div></div></div></section>'
          f'<section class="bl"><div class="w">' +
          f'<div class="sp2"><div><span class="kk">Tu ubicación</span><h2>Elige tu ubicación</h2><p>Escribe el nombre de tu ciudad y te llevamos a su página: cuánto tarda el envío, qué filtro necesitas y cómo pedirlo. Enviamos gratis a todo Colombia.</p><form class="fnd" id="ciudad" onsubmit="return false" style="margin:14px 0"><label for="ce">Escribe tu ciudad</label><input id="ce" type="search" placeholder="Ej.: Cali, Medellín, Soacha, Valledupar" autocomplete="off"><div class="fr" id="cr" hidden></div></form><div class="chips">{top_chips}</div></div>'
          f'<div class="ph"><img src="/img/entrega.webp" alt="Mensajero entregando a una clienta, en la puerta de su casa, la caja con el filtro de agua de su nevera" width="{FOTOS["entrega"][0]}" height="{FOTOS["entrega"][1]}" loading="lazy"></div></div>'
          f'</div></section>'
          f'<div class="w"><div class="band"><div><h2>Pack de 2 filtros: agua limpia todo el año</h2><p>El pack de 2 LT1000P cuesta {cop(p0["pack"])}: tienes el cambio de los próximos 12 meses listo.</p></div><a class="btn w2" href="/{p0["slug"]}/">Ver el pack</a></div></div>'
          f'<section class="bl"><div class="w"><div class="sh"><div><span class="kk">Herramientas gratis</span><h2>Resuelve tus dudas en segundos</h2><p>Encuentra tu filtro, calcula tu ahorro y programa el próximo cambio.</p></div><a class="btn o" href="/herramientas/">Ver todas</a></div>{HERR_HTML}</div></section>'
          f'<section class="bl"><div class="w"><div class="sh"><div><span class="kk">Blog</span><h2>Lo que más se pregunta sobre el filtro de la nevera</h2></div><a class="btn o" href="/blog/">Ver el blog</a></div><div class="pcg">{HOME_BLOG}</div></div></section>'
          + f'<section class="bl"><div class="w tx"><h2>Lo que más buscan los clientes</h2><div class="chips">' + "".join(f'<a href="/busquedas/{sl}/">{esc(ph)}</a>' for ph, sl in BQ.VERBATIM) + '<a href="/cundinamarca/bogota/">filtro de agua lg en bogota</a><a href="/bolivar/cartagena/">filtro de agua lg en cartagena</a></div></div></section>'
          f'<section class="bl alt"><div class="w tx"><h2>Preguntas frecuentes</h2>{faq_html(FAQ_HOME)}</div></section>')
org = {"@context": "https://schema.org", "@type": "OnlineStore", "name": NOM, "url": DOM + "/", "logo": f"{DOM}/img/favicon.png", "areaServed": {"@type": "Country", "name": "Colombia"}, "currenciesAccepted": "COP", "paymentAccepted": "Tarjeta, PSE, Nequi, Bancolombia"}
if D.TEL_REAL:
    org["contactPoint"] = {"@type": "ContactPoint", "telephone": "+" + WA, "contactType": "customer service", "areaServed": "CO", "availableLanguage": "es"}
pagina("/", "Filtro de Agua LG Colombia | Neveras, Envío Gratis", "Filtro de agua LG en Colombia para tu nevera: LT1000P, LT700P, LT800P, LT500P, LT600P y externo. Envío gratis a todas las ciudades y pago con Wompi.",
       cuerpo, (org, {"@context": "https://schema.org", "@type": "WebSite", "name": NOM, "url": DOM + "/"}, faq_ld(FAQ_HOME),
        {"@context": "https://schema.org", "@type": "ItemList", "name": "Filtros de agua para neveras LG", "itemListElement": [{"@type": "ListItem", "position": i, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(PROD.values(), 1)]}),
       "1.0", og="img/portada.webp", pre='<link rel="preload" as="image" href="/img/portada.webp" fetchpriority="high">')

# ====================================================================== productos, modelos y referencias
PASOS = {"ext": "Va en la manguera de agua, por fuera de la nevera. Se corta el flujo, se conecta el filtro en la línea y se purga el aire."}
for _k_ in ("lt1000p", "lt700p", "lt800p", "lt500p", "lt600p"):
    PASOS[_k_] = "Es un filtro interno: se saca el viejo con un cuarto de vuelta, se coloca el nuevo hasta que quede firme y se purga el aire."
# --- páginas "filtro + ciudad" para los municipios principales
MAIN = [m for m in MUN if m.get("main")]
MAIN_POR_DEP = {}
for m in MAIN:
    MAIN_POR_DEP.setdefault(m["d"], []).append(m)
PCK = {p["pid"]: slug(p["corto"]) for p in PROD.values()}
def nombre_ciudad(m):
    return f"{m['label']} ({m['d']})" if slug(m["label"]) in {slug(x) for x in DEPS} else m["label"]
def pc_url(m, p):
    return f"{CIU_URL[m['slug']]}{PCK[p['pid']]}/"
_vistos, CIUDADES_TOP = set(), []
for s_ in TOP5 + [m["slug"] for m in MAIN]:
    mm = next((x for x in MAIN if x["slug"] == s_), None)
    if mm and mm["d"] not in _vistos:
        _vistos.add(mm["d"]); CIUDADES_TOP.append(mm)
CIUDADES_TOP = CIUDADES_TOP[:14]

# --- blog y términos de búsqueda
TOK = {"@P_1000@": cop(PROD["lg-1000-o"]["precio"]), "@P_700@": cop(PROD["lg-700-o"]["precio"]), "@P_800@": cop(PROD["lg-800-o"]["precio"]), "@P_500@": cop(PROD["lg-500-o"]["precio"]), "@P_600@": cop(PROD["lg-600-o"]["precio"]), "@P_EXT@": cop(PROD["lg-ex-o"]["precio"]), "@A_1000@": cop(2 * PROD["lg-1000-o"]["precio"]), "@A_700@": cop(2 * PROD["lg-700-o"]["precio"])}
def tok(t):
    for k, v in TOK.items():
        t = t.replace(k, v)
    return t
POST_URL = {x["slug"]: f"/blog/{x['slug']}/" for x in BL.POSTS}
def bu(sl):
    return POST_URL[sl]
_cap = []
for _s in TOP5 + [m["slug"] for m in MAIN]:
    _m = next((x for x in MAIN if x["slug"] == _s), None)
    if _m and _m["slug"] not in [x["slug"] for x in _cap] and (_s in TOP5 or _m["d"] not in {x["d"] for x in _cap if x["slug"] not in TOP5}):
        _cap.append(_m)
CITY_POSTS = {m["slug"]: m for m in _cap}
CITY_POST_URL = {sl: f"/blog/filtro-agua-nevera-lg-en-{sl}/" for sl in CITY_POSTS}
_G = "/guias/"
REF_POST = {"lg-1000-o": "filtro-lt1000p-todo-lo-que-debes-saber", "lg-700-o": "filtro-lt700p-todo-lo-que-debes-saber", "lg-800-o": "filtro-lt800p-todo-lo-que-debes-saber",
            "lg-500-o": "filtro-lt500p-todo-lo-que-debes-saber", "lg-600-o": "filtro-lt600p-todo-lo-que-debes-saber", "lg-ex-o": "filtro-externo-adq73693903-como-instalarlo"}
INST_POST = {"lt1000p": "como-instalar-filtro-lt1000p-adq74793501", "lt700p": "como-instalar-filtro-lt700p-adq36006101", "lt800p": "como-instalar-filtro-lt800p-adq73613401",
             "lt500p": "como-instalar-filtro-lt500p-5231ja2002a", "lt600p": "como-instalar-filtro-lt600p-5231ja2006", "ext": "como-instalar-filtro-externo-adq73693903"}


def terminos(c, d, m=None):
    main = bool(m and m.get("main"))
    pu = lambda pid: pc_url(m, PROD[pid]) if main else f"/{PROD[pid]['slug']}/"
    q = lambda s: f"/busquedas/{s}/"
    import unicodedata as _u
    cl = "".join(ch for ch in _u.normalize("NFD", c.lower()) if _u.category(ch) != "Mn")
    it = [(f"filtro de agua lg en {cl}", q("filtro-de-agua-para-nevera-lg")), (f"filtro nevera lg {cl}", q("filtro-de-agua-para-nevera-lg")), (f"filtro lt1000p {cl}", pu("lg-1000-o")), (f"filtro lt700p {cl}", pu("lg-700-o")),
          (f"filtro lt800p {cl}", pu("lg-800-o")), (f"filtro lt500p {cl}", pu("lg-500-o")), (f"filtro lt600p {cl}", pu("lg-600-o")), (f"filtro externo lg {cl}", pu("lg-ex-o")),
          (f"filtro adq74793501 {cl}", q("filtro-lg-adq74793501")), (f"filtro 5231ja2002a {cl}", q("filtro-lg-5231ja2002a")),
          (f"precio filtro agua lg {cl}", q("filtro-nevera-lg-precio-colombia")), (f"comprar filtro nevera lg {cl}", q("comprar-filtro-nevera-lg")),
          (f"repuesto filtro nevecon lg {cl}", q("repuesto-filtro-nevera-lg")), (f"filtro agua lg envío gratis {cl}", q("filtro-nevera-lg-envio-gratis")),
          (f"pagar filtro lg pse nequi {cl}", q("pagar-filtro-nevera-lg-pse-nequi")), (f"cambiar filtro nevera lg {cl}", q("cambiar-filtro-agua-nevera-lg")),
          (f"luz roja filtro lg {cl}", q("luz-roja-filtro-nevera-lg")), (f"reiniciar filtro lg {cl}", q("reiniciar-indicador-filtro-lg")),
          (f"nevera lg no dispensa agua {cl}", q("dispensador-nevera-lg-no-sale-agua")), (f"agua nevera lg mal sabor {cl}", q("agua-nevera-lg-mal-sabor")),
          (f"hielo nevera lg mal olor {cl}", q("hielo-nevera-lg-opaco")), (f"filtro nevera lg por modelo {cl}", q("filtro-nevera-lg-por-modelo")),
          (f"filtro nevecon lg {cl}", q("filtro-nevecon-lg")), (f"filtro nevecon lg precio {cl}", q("filtro-nevecon-lg")),
          (f"filtro nevera lg original {cl}", q("filtro-nevera-lg-original")), (f"pack 2 filtros lg {cl}", q("pack-2-filtros-nevera-lg"))]
    if m and m["slug"] in CITY_POST_URL:
        it.insert(0, (f"comprar filtro nevera lg {cl} guía", CITY_POST_URL[m["slug"]]))
    return '<ul class="bsq">' + "".join(f'<li><a href="{u}">{esc(t)}</a></li>' for t, u in it) + "</ul>"

# ===== ficha de producto: pestañas, características, reseñas y giro 360 =====
_SV = lambda d: f'<svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
_FI = {"mano": _SV('<path d="M7 11V6a1.5 1.5 0 0 1 3 0v4m0-1V4.5a1.5 1.5 0 0 1 3 0V10m0-1.5a1.5 1.5 0 0 1 3 0V12m0-1.5a1.5 1.5 0 0 1 3 0V15a6 6 0 0 1-6 6h-1.5A6 6 0 0 1 7.5 17L4.6 12.6a1.5 1.5 0 0 1 2.4-1.8L8 12"/>'),
       "cal": _SV('<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>'),
       "cod": _SV('<path d="M8 7 3 12l5 5M16 7l5 5-5 5M14 5l-4 14"/>'),
       "box": _SV('<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5zM3 7.5 12 12l9-4.5M12 12v9"/>')}
_FT = {"ext": ("Va en la manguera de agua", "Se conecta en la línea de agua, por fuera de la nevera, y se purga el aire al terminar.")}
for _k_ in ("lt1000p", "lt700p", "lt800p", "lt500p", "lt600p"):
    _FT[_k_] = ("Se cambia sin técnico", "Se saca el filtro viejo y se coloca el nuevo con las manos, según el manual de tu nevera.")


def tabs_html(p):
    return ('<nav class="tabs" id="tabs" aria-label="Secciones de la ficha"><div class="w"><div class="tl"><a href="#resumen">Resumen</a><a href="#caracteristicas">Características</a><a href="#especificaciones">Especificaciones</a><a href="#instalacion">Instalación</a>'
            '' + ('<a href="#resenas">Reseñas</a>' if RESENAS else '') + '<a href="#preguntas">Preguntas</a></div>'
            f'<div class="tp"><span>{esc(p["corto"])} {esc(p["ref"])}</span><b>{cop(p["precio"])}</b><button class="btn" type="button" data-add="{p["pid"]}" data-ir="1">Comprar</button></div></div></nav>')


def feat_html(p, key):
    t1, d1 = _FT[key]
    al = ", ".join(p["alias"][:3]) or p["ref"]
    cards = [("mano", t1, d1),
             ("cal", "Cámbialo cada 6 meses", 'O cuando el aviso de tu nevera lo pida. Crea tu <a href="/herramientas/recordatorio-cambio-filtro-nevera/">recordatorio gratis</a>.'),
             ("cod", "Referencia exacta", f'{esc(p["ref"])}, que también aparece como {esc(al)}. Si dudas, <a href="/#buscador">escribe el modelo de tu nevera</a>.'),
             ("box", "Nuevo, con envío gratis", "Llega en su empaque a todo Colombia en 1 a 8 días hábiles. Pagas en línea con Wompi.")]
    return ('<section class="bl" id="caracteristicas"><div class="w"><h2>Características</h2><div class="feat">' +
            "".join(f'<div><span class="fi">{_FI[i]}</span><h3>{t}</h3><p>{d}</p></div>' for i, t, d in cards) + '</div></div></section>')


def inst_html(p, key):
    I = INST[key]
    pasos = "".join(f"<li><b>{esc(t)}.</b> {esc(d)}</li>" for t, d in I["pasos"])
    return ('<section class="bl" id="instalacion"><div class="w tx">'
            f'<h2>Cómo instalar el filtro {esc(p["corto"])} {esc(p["ref"])}</h2>'
            f'<div class="bx"><b>Respuesta rápida</b><p style="margin:6px 0 0">{esc(I["rapida"])}</p></div>'
            f'<p><b>Tiempo:</b> {esc(I["tiempo_txt"])}. <b>Herramientas:</b> {esc(I["herr"])}</p>'
            f'<h3>Paso a paso</h3><ol class="inst">{pasos}</ol>'
            '<h3>Errores comunes</h3><ul>' + "".join(f"<li>{esc(e)}</li>" for e in I["errores"]) + '</ul>'
            f'<p><a href="{bu(INST_POST[key])}">Guía completa de instalación en el blog</a> · <a href="/guias/como-cambiar-el-filtro-de-agua-de-la-nevera-lg/">Guía general de cambio</a></p></div></section>')


def howto_ld(p, key):
    I = INST[key]
    return {"@context": "https://schema.org", "@type": "HowTo", "name": f"Cómo instalar el filtro {p['corto']} {p['ref']} en una nevera LG", "description": I["rapida"], "inLanguage": "es-CO",
            "totalTime": I["tiempo"], "tool": [{"@type": "HowToTool", "name": I["herr"].split(".")[0]}], "supply": [{"@type": "HowToSupply", "name": f"Filtro de agua {p['ref']}"}],
            "step": [{"@type": "HowToStep", "position": i, "name": t, "text": d, "url": f"{DOM}/{p['slug']}/#instalacion"} for i, (t, d) in enumerate(I["pasos"], 1)]}


def rev_html(p):
    if not RESENAS:
        return ''
    k = list(PROD).index(p["pid"]) * 3
    return ('<section class="bl alt" id="resenas"><div class="w"><h2>Opiniones de clientes</h2><p class="rvn">Mensajes de clientes de la tienda, publicados con su nombre y ciudad.</p>' + resumen_res() + carrusel_res() +
            f'<p><a href="/opiniones/">Ver todas en una página</a></p></div></section>')


# giro 360: si existe sb/giro/<pid>/ con fotos (un video del filtro dando la vuelta), se arma el visor arrastrable
GIRO = {}
for _p in PROD.values():
    _d = AQUI / "giro" / _p["pid"]
    _fs = sorted(_d.glob("*.jpg")) + sorted(_d.glob("*.png")) if _d.is_dir() else []
    if len(_fs) >= 12:
        (OUT / "img" / "giro" / _p["pid"]).mkdir(parents=True, exist_ok=True)
        for _i, _f in enumerate(_fs):
            _im = Image.open(_f).convert("RGB")
            _im.thumbnail((720, 720))
            _im.save(OUT / "img" / "giro" / _p["pid"] / f"{_i:02d}.webp", "WEBP", quality=80)
        GIRO[_p["pid"]] = len(_fs)

for p in PROD.values():
    key = p["s"]
    mods = "".join(f'<a href="/nevera-lg/{slug(m)}/">{esc(m)}</a>' for m in p["modelos"])
    rel_t = [(f"Filtro {p['ref']} precio en Colombia", bu("cuanto-cuesta-filtro-agua-nevera-lg-colombia")), (f"Comprar el {p['corto']} por internet", bu("como-comprar-filtro-nevera-lg-por-internet")), (f"{p['corto']} {p['ref']} pago con tarjeta o PSE", bu("pagar-filtro-nevera-lg-con-wompi")), (f"Cómo instalar el {p['corto']}", bu(INST_POST[p['s']])), (f"Guía completa del {p['ref']}", bu(REF_POST[p['pid']])), (f"¿Cada cuánto cambiar el {p['corto']}?", "/guias/cada-cuanto-cambiar-el-filtro-de-agua-lg/")]
    rel_t += [(f"Filtro {a} equivalente", f"/referencia/{slug(a)}/") for a in p["alias"][:3]]
    rel_chips = "".join(f'<a href="{u}">{esc(t)}</a>' for t, u in rel_t)
    ali_chips = "".join(f'<a href="/referencia/{slug(a)}/">{esc(a)}</a>' for a in p["alias"])
    ciu_chips = "".join(f'<a href="{pc_url(m, p)}">{esc(p["corto"])} en {esc(m["c"])}</a>' for m in CIUDADES_TOP)
    fq = [(f"¿Para qué neveras sirve el {p['corto']} {p['ref']}?", ("Sirve para los modelos de la lista de esta página y para los que usan las referencias equivalentes (" + ", ".join(p["alias"]) + ").") if p["modelos"] else "Sirve para nevecones con dispensador que no traen filtro interno, con instalación en la manguera de agua."),
          ("¿Cómo lo instalo?", PASOS[key] + " Después deja correr agua varios minutos para sacar el aire."), ("¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador de la nevera lo pida."),
          ("¿Hay envío gratis?", "Sí, a todo Colombia. El tiempo depende del municipio y va de 1 a 8 días hábiles."),
          ("¿Es un producto nuevo?", "Sí. Llega nuevo y en su empaque. Vendemos filtros originales como distribuidor autorizado. Esta es la tienda de un distribuidor, no el sitio oficial de LG.")]
    fq = fq + INST[key]["faq"]
    imgs = [(p["img"], TAM[p["pid"]])] + [(g_, Image.open(OUT / g_).size) for g_ in GAL[p["pid"]]]
    thumbs = "".join(f'<button type="button" data-g="/{src}" aria-label="Ver foto {i + 1}"{" aria-current=true" if i == 0 else ""}><img src="/{src}" alt="" width="74" height="74" loading="lazy"></button>' for i, (src, _) in enumerate(imgs)) if len(imgs) > 1 else ""
    barra = f'<div class="sb"><span class="pr">{cop(p["precio"])}</span><button class="btn" type="button" data-add="{p["pid"]}" data-ir="1">Comprar ahora</button></div>'
    cuerpo = (bc([("Inicio", "/"), ("Filtros", "/#catalogo"), (f"{p['corto']} {p['ref']}", None)]) +
              tabs_html(p) + f'<div class="w pg" id="resumen"><div class="gal"><div class="big" id="bigw"><img id="gb" src="/{p["img"]}" alt="{esc(p["nombre"])}" width="{TAM[p["pid"]][0]}" height="{TAM[p["pid"]][1]}"></div><div class="th">{thumbs}</div>' + (f'<button type="button" class="b360" data-spin="{p["pid"]}" data-n="{GIRO[p["pid"]]}">Ver giro 360°</button>' if p["pid"] in GIRO else "") + '</div><div>'
              f'<span class="kk">{AUT} · producto nuevo</span><h1 style="font-size:clamp(1.6rem,3.4vw,2.3rem)">{esc(p["nombre"])}</h1><p class="lead">{"Filtro externo para nevecones LG con dispensador." if p["ubic"] == "externo" else "Filtro de repuesto para tu nevecón LG."} Con envío gratis a todo Colombia.</p>'
              f'<div class="bx"><div class="pr">{cop(p["precio"])} <small>COP</small></div><div class="ok">Envío gratis · llega en 1 a 8 días hábiles</div>'
              f'<div class="row"><button class="btn" type="button" data-add="{p["pid"]}" data-ir="1">Comprar ahora</button><button class="btn o" type="button" data-add="{p["pid"]}">Agregar al carrito</button></div>'
              f'<p style="margin:14px 0 0"><b>Pack de 2 filtros: {cop(p["pack"])}</b><br><small>Tienes el cambio de todo un año.</small> <button class="btn o" style="padding:6px 14px;margin-left:6px" type="button" data-add="{p["pid"]}" data-pack="1">Agregar pack</button></p>'
              f'<div class="mini"><div><b>Paga en línea</b>Tarjeta, PSE, Nequi o Bancolombia</div><div><b>5 días de retracto</b>Producto sin usar</div><div><b>Compra segura</b>Pagos con Wompi</div><div><b>Te asesoramos</b>Por WhatsApp</div></div></div>'
              f'<table class="sp" id="especificaciones"><tr><th>Referencia</th><td>{esc(p["ref"])}</td></tr><tr><th>También se conoce como</th><td>{esc(", ".join(p["alias"]) or "—")}</td></tr><tr><th>Tipo</th><td>{"Externo (en la manguera)" if p["ubic"] == "externo" else "Interno (dentro de la nevera)"}</td></tr><tr><th>Cambio</th><td>Cada 6 meses</td></tr><tr><th>Código sin guion</th><td>{esc(p["ref"].replace("-", ""))}</td></tr><tr><th>Compatible con</th><td>{(str(len(p["modelos"])) + " modelos de nevera LG (lista abajo)") if p["modelos"] else "Nevecones LG con dispensador"}</td></tr><tr><th>Estado</th><td>Producto nuevo, en su empaque</td></tr><tr><th>Envío</th><td>Gratis a todo Colombia, 1 a 8 días hábiles</td></tr><tr><th>Pago</th><td>En línea con Wompi: tarjeta, PSE, Nequi o Bancolombia</td></tr></table>'
              f'<div class="bx" style="margin-top:14px"><b>Antes de comprar, confirma que sea el de tu nevera</b><p style="margin:6px 0 0">Cada nevera usa una referencia distinta. <a href="/#buscador">Escribe tu modelo</a> o revisa la <a href="/compatibilidad-filtros-lg/">tabla de compatibilidad</a>.</p></div></div></div>'
              f'<section class="bl alt"><div class="w sp2"><div class="ph"><img src="/img/cambio.webp" alt="Manos colocando un filtro de agua de repuesto dentro del compartimento de la nevera" width="{FOTOS["cambio"][0]}" height="{FOTOS["cambio"][1]}" loading="lazy"></div><div><h2>Cómo se instala</h2><p>{esc(INST[key]["rapida"])}</p><p><a href="#instalacion">Ver el paso a paso</a></p>'
              + (f'<h3>Neveras LG compatibles</h3><div class="chips">{mods}</div>' if mods else f'<h3>Cuándo elegir el externo</h3><p>{esc(p["nota"])}</p>') + '</div></div></section>'
              + feat_html(p, key) + inst_html(p, key) + rev_html(p) + f'<section class="bl" id="preguntas"><div class="w tx"><h2>Preguntas frecuentes</h2>{faq_html(fq)}</div></section>'
              f'<section class="bl"><div class="w tx"><h2>Otras referencias del {esc(p["corto"])}</h2><p>En el mercado este filtro aparece con varios nombres. Todos llevan a esta misma ficha:</p><div class="chips">{ali_chips}</div>'
              f'<h2>Búsquedas relacionadas</h2><div class="chips">{rel_chips}</div><h2>Con envío a las principales ciudades</h2><div class="chips">{ciu_chips}</div></div></section>'
              f'<section class="bl alt"><div class="w"><h2>Otros filtros LG</h2>{"<div class=grid>" + "".join(tarjeta(q) for q in PROD.values() if q is not p) + "</div>"}</div></section>')
    _al = " ".join([a for a in p["alias"] if "/" not in a and a != p["corto"]][:1])
    _base = f"Filtro externo LG {p['ref']}" if p["ubic"] == "externo" else f"Filtro LG {p['corto']} {p['ref']}"
    _tt = tit(_base, f" | {cop(p['precio'])} | Envío gratis", f" | {cop(p['precio'])}")
    pagina(f"/{p['slug']}/", _tt, f"{p['corto']} {p['ref']} para neveras LG: {cop(p['precio'])}, envío gratis a todo Colombia, pago seguro en línea con Wompi. Producto nuevo."[:158],
           cuerpo, (producto_ld(p), crumbs_ld([("Inicio", "/"), (p["nombre"], f"/{p['slug']}/")]), faq_ld(fq), howto_ld(p, key)), "0.9", og=p["img"], barra=barra)

for p in PROD.values():
    key = p["s"]
    for m in p["modelos"]:
        ms = slug(m)
        otros = "".join(f'<a href="/nevera-lg/{slug(x)}/">{esc(x)}</a>' for x in p["modelos"] if x != m)
        n = f"{p['corto']} {p['ref']}"
        fq = [(f"¿Qué filtro lleva la nevera LG {m}?", f"Lleva el {n}, que también se conoce como {', '.join(p['alias'][:3])}."),
              (f"¿Cuánto cuesta el filtro de la nevera LG {m}?", f"El {n} cuesta {cop(p['precio'])} con envío gratis a todo Colombia. El pack de 2 filtros sale en {cop(p['pack'])}."),
              (f"¿Cómo se cambia el filtro de la {m}?", PASOS[key] + " Después deja correr agua varios minutos para sacar el aire y reinicia el aviso del filtro si tu nevera lo tiene."),
              (f"¿Cada cuánto se cambia el filtro de la {m}?", "Cada 6 meses o cuando el indicador de la nevera lo pida."),
              (f"¿Dónde está la etiqueta con el modelo {m}?", "Dentro del refrigerador, en una pared lateral o en el marco de la puerta. Con ese código confirmas el filtro."),
              (f"¿Cuánto tarda en llegar el filtro de la {m}?", "El envío es gratis y tarda de 1 a 8 días hábiles, según el municipio.")]
        busq = [(f"Filtro de agua {m}", f"/{p['slug']}/"), (f"Filtro {m} precio", bu("cuanto-cuesta-filtro-agua-nevera-lg-colombia")), (f"Cómo cambiar el filtro de la {m}", "/guias/como-cambiar-el-filtro-de-agua-de-la-nevera-lg/"),
                (f"{m} luz del filtro", bu("luz-roja-naranja-filtro-nevera-lg")), (f"{m} no dispensa agua", bu("nevera-lg-no-dispensa-agua-que-revisar")), (f"Guía del {p['ref']}", bu(REF_POST[p["pid"]])),
                (f"Filtro {m} pago con PSE o Nequi", bu("pagar-filtro-nevera-lg-con-wompi"))] + [(f"{m} filtro {a}", f"/referencia/{slug(a)}/") for a in p["alias"][:2]]
        cuerpo = (bc([("Inicio", "/"), ("Filtros", "/#catalogo"), (m, None)]) + f'<div class="w tx"><h1>Filtro de agua para nevera LG {esc(m)}</h1>'
                  f'<p class="lead">La nevera LG {esc(m)} usa el filtro {esc(p["corto"])} con referencia {esc(p["ref"])}. Cuesta {cop(p["precio"])} con envío gratis.</p></div><div class="w"><div class="grid" style="max-width:560px">{tarjeta(p)}</div></div>'
                  f'<div class="w tx"><h2>Cómo cambiar el filtro de la {esc(m)}</h2><p>{PASOS[key]}</p><p>Lo habitual es cambiarlo cada 6 meses. Señales de que ya toca: sale menos agua, el agua o el hielo cambian de sabor o se enciende el aviso del filtro.</p>'
                  f'<h2>Otros modelos que usan el mismo filtro</h2><div class="chips">{otros}</div>'
                  f'<h2>Preguntas frecuentes sobre la {esc(m)}</h2>{faq_html(fq)}'
                  f'<h2>Búsquedas relacionadas</h2><div class="chips">' + "".join(f'<a href="{u_}">{esc(t_)}</a>' for t_, u_ in busq) + '</div></div>')
        pagina(f"/nevera-lg/{ms}/", tit(f"Filtro de agua nevera LG {m}", " | Envío gratis"), f"Filtro de agua para la nevera LG {m}: referencia {p['ref']} ({p['corto']}). {cop(p['precio'])}, envío gratis a todo Colombia y cómo cambiarlo."[:158],
               cuerpo, (crumbs_ld([("Inicio", "/"), (m, f"/nevera-lg/{ms}/")]), faq_ld(fq)), "0.7", og=p["img"])
    for a in p["alias"]:
        sa = slug(a)
        n = f"{p['corto']} {p['ref']}"
        mods = "".join(f'<a href="/nevera-lg/{slug(x)}/">{esc(x)}</a>' for x in p["modelos"])
        resto = "".join(f'<a href="/referencia/{slug(x)}/">{esc(x)}</a>' for x in p["alias"] if x != a)
        fq = [(f"¿{a} es lo mismo que {p['ref']}?", f"En nuestro catálogo, {a} corresponde al mismo filtro {n}. Si tienes dudas, confirma con el modelo de tu nevera."),
              (f"¿Cuánto cuesta el filtro {a}?", f"El {n} cuesta {cop(p['precio'])} con envío gratis a todo Colombia."),
              (f"¿Para qué neveras sirve el filtro {a}?", (f"Para modelos como {', '.join(p['modelos'][:5])}." if p["modelos"] else "Para nevecones con dispensador que no traen filtro interno.") + " Confirma el tuyo en el buscador."),
              (f"¿Cómo se instala el filtro {a}?", PASOS[key]),
              (f"¿Cada cuánto se cambia el filtro {a}?", "Cada 6 meses o cuando el aviso de la nevera lo pida.")]
        cuerpo = (bc([("Inicio", "/"), ("Filtros", "/#catalogo"), (a, None)]) + f'<div class="w tx"><h1>Filtro LG {esc(a)}: qué es y cuál comprar</h1>'
                  f'<p class="lead">{esc(a)} es una de las referencias con las que se conoce el filtro {esc(p["corto"])} {esc(p["ref"])} de las neveras LG. Cuesta {cop(p["precio"])} con envío gratis.</p></div><div class="w"><div class="grid" style="max-width:560px">{tarjeta(p)}</div></div>'
                  f'<div class="w tx">' + (f'<h2>Neveras que usan el {esc(a)}</h2><div class="chips">{mods}</div>' if mods else "") +
                  f'<h2>Otros nombres del mismo filtro</h2><div class="chips">{resto}</div><p><a href="{bu(REF_POST[p["pid"]])}">Guía completa del {esc(p["ref"])}</a></p>'
                  f'<h2>Preguntas frecuentes</h2>{faq_html(fq)}</div>')
        pagina(f"/referencia/{sa}/", f"Filtro LG {a}: equivalencia y precio"[:64], f"{a} es el filtro {p['corto']} {p['ref']} para neveras LG. {cop(p['precio'])} con envío gratis a todo Colombia."[:158],
               cuerpo, (crumbs_ld([("Inicio", "/"), (a, f"/referencia/{sa}/")]), faq_ld(fq)), "0.6", og=p["img"])

# ====================================================================== guías y páginas fijas
for g in G.GUIAS:
    rel = "".join(f'<a href="/guias/{x["slug"]}/">{esc(x["titulo"])}</a>' for x in G.GUIAS if x is not g)
    cuerpo = (bc([("Inicio", "/"), ("Guías", "/guias/"), (g["titulo"], None)]) + f'<article class="w tx"><h1>{esc(g["titulo"])}</h1><p class="lead">{esc(g["lead"])}</p><img src="/img/{GUIA_IMG[G.GUIAS.index(g) % 5]}.webp" alt="{esc(g["titulo"])}" width="1100" height="733" style="border-radius:14px;margin:0 0 20px">{g["html"]}'
              f'<div class="bx"><b>¿Ya sabes qué filtro necesitas?</b><div class="row"><a class="btn" href="/#catalogo">Ver filtros LG</a><a class="btn o" href="/#buscador">Buscar por modelo</a></div></div>'
              f'<h2>Más guías</h2><div class="chips">{rel}</div></article>')
    extra_ld = ()
    if g["slug"] == "como-cambiar-el-filtro-de-agua-de-la-nevera-lg":
        pasos_ht = ["Ubica el compartimento del filtro; varía según el modelo y está en el manual.",
                    "Saca el filtro viejo con un cuarto de vuelta o como indique el manual de tu nevera.",
                    "Coloca el filtro nuevo de la misma forma hasta que quede firme.",
                    "Deja correr agua por el dispensador varios minutos para sacar el aire.",
                    "Reinicia el aviso del filtro, si tu nevera lo tiene."]
        extra_ld = ({"@context": "https://schema.org", "@type": "HowTo", "name": g["titulo"], "description": g["desc"], "totalTime": "PT10M",
                     "supply": [{"@type": "HowToSupply", "name": "Filtro de agua de repuesto para nevera LG"}],
                     "step": [{"@type": "HowToStep", "position": i, "name": t.split(":")[0].rstrip("."), "text": t} for i, t in enumerate(pasos_ht, 1)]},)
    pagina(f"/guias/{g['slug']}/", g["titulo"][:64], g["desc"][:158], cuerpo,
           extra_ld + ({"@context": "https://schema.org", "@type": "Article", "headline": g["titulo"], "dateModified": HOY, "inLanguage": "es-CO", "publisher": {"@type": "Organization", "name": NOM}}, crumbs_ld([("Inicio", "/"), ("Guías", "/guias/"), (g["titulo"], f"/guias/{g['slug']}/")])), "0.7")
pagina("/guias/", "Guías de filtros de agua para neveras LG", "Guías para identificar, cambiar y cuidar el filtro de agua de tu nevera LG.",
       bc([("Inicio", "/"), ("Guías", None)]) + '<div class="w tx"><h1>Guías del filtro de agua LG</h1><p class="lead">Aprende a identificar, cambiar y cuidar el filtro de agua de tu nevera LG, paso a paso.</p><h2>Todas las guías</h2><div class="chips">' + "".join(f'<a href="/guias/{g["slug"]}/">{esc(g["titulo"])}</a>' for g in G.GUIAS) + "</div></div>", (), "0.7")

FQ_PF = faq_general() + FAQ_INST + G.FAQ_EXTRA
GLOSARIO = [
    ("Referencia", "El código del filtro, por ejemplo LT1000P o ADQ74793501. Es lo que debes comparar al comprar, no la forma ni el color."),
    ("Modelo de la nevera", "El código de tu nevera, impreso en una etiqueta dentro de ella. Con él se sabe qué filtro lleva."),
    ("Cartucho", "La pieza del filtro que se saca y se cambia. Es el repuesto que se compra cada 6 meses."),
    ("Filtro interno", "Filtro que va dentro de la nevera, en un compartimento. Se cambia girando el cartucho."),
    ("Filtro externo", "Filtro que va por fuera, conectado a la manguera de agua. Lo usan algunos nevecones."),
    ("Dispensador", "La salida de agua (y de hielo, en algunos modelos) que está en la puerta de la nevera."),
    ("Purgar", "Dejar correr agua unos minutos después de cambiar el filtro para sacar el aire y las partículas del filtro nuevo."),
    ("Indicador del filtro", "La luz o el mensaje del panel que avisa que ya toca cambiar el filtro. En muchas neveras hay que reiniciarlo tras el cambio."),
    ("Caudal", "La cantidad de agua que sale del dispensador por segundo. Baja cuando el filtro se satura."),
    ("Sedimento", "Partículas finas que trae el agua de la tubería. Si hay mucho, el filtro se satura antes."),
    ("Retracto", "El derecho de devolver una compra hecha por internet dentro de los 5 días hábiles siguientes a recibirla, con el producto sin usar."),
    ("Wompi", "La pasarela de pagos por la que se paga en esta tienda. El pago se hace en la página de Wompi."),
    ("PSE", "Pago Seguro en Línea: pago directo desde tu cuenta bancaria, disponible en Wompi."),
    ("Nequi", "Billetera digital con la que también puedes pagar en la pasarela."),
]
_gl = "".join(f'<dt id="{_ud.normalize("NFD", t.lower()).encode("ascii", "ignore").decode().replace(" ", "-")}">{esc(t)}</dt><dd>{esc(dd)}</dd>' for t, dd in GLOSARIO)
pagina("/glosario/", "Glosario del filtro de agua de la nevera LG", "Qué significan referencia, cartucho, filtro interno y externo, purgar, retracto y otros términos al comprar el filtro de agua de tu nevera LG.",
       bc([("Inicio", "/"), ("Glosario", None)]) + f'<div class="w tx"><h1>Glosario del filtro de agua de la nevera LG</h1><p class="lead">Los términos que verás al buscar y comprar el filtro de tu nevera, explicados sin tecnicismos.</p><dl class="gl">{_gl}</dl>'
       '<p>¿Quieres saber cuál filtro lleva tu nevera? Usa el <a href="/#buscador">buscador de modelo</a> o la <a href="/compatibilidad-filtros-lg/">tabla de compatibilidad</a>.</p></div>',
       (crumbs_ld([("Inicio", "/"), ("Glosario", "/glosario/")]), {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "Glosario del filtro de agua de la nevera LG", "url": f"{DOM}/glosario/", "inLanguage": "es-CO", "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t, "description": dd} for t, dd in GLOSARIO]}), "0.5")

pagina("/preguntas-frecuentes/", "Preguntas frecuentes del filtro de agua LG", "Respuestas sobre modelos, cambio, envíos, pagos y retracto de los filtros de agua para neveras LG.",
       bc([("Inicio", "/"), ("Preguntas", None)]) + f'<div class="w tx"><h1>Preguntas frecuentes</h1><h2>Compra, envío, pago e instalación del filtro</h2>{faq_html(FQ_PF)}</div>', (faq_ld(FQ_PF),), "0.6")
pagina("/contacto/", f"Contacto | {NOM}", "Escríbenos por WhatsApp o llámanos para escoger el filtro de tu nevera LG.",
       bc([("Inicio", "/"), ("Contacto", None)]) + f'<div class="w tx"><h1>Contacto</h1><h2>Escríbenos o llámanos</h2><p>Atención por WhatsApp y teléfono: <b>{esc(TEL)}</b>.</p><h2>Horario de atención</h2><p>Lunes a sábado, de 8:00 a. m. a 6:00 p. m.</p>'
       f'<p><a class="btn g" href="https://wa.me/{WA}">Escribir por WhatsApp</a></p></div>', (), "0.4")

# ====================================================================== envíos: departamentos y municipios
filas = "".join(f'<a href="/{slug(d)}/">{esc(d)} ({len(POR_DEP[d])})</a>' for d in DEPS)
pagina("/envios/", "Envíos de filtros de agua LG a todo Colombia", "Enviamos filtros de agua para neveras LG a los 32 departamentos y a más de 1.100 ciudades de Colombia, con envío gratis y pago seguro.",
       bc([("Inicio", "/"), ("Envíos", None)]) + f'<div class="w tx"><h1>Envíos de filtros de agua LG a todo Colombia</h1><p class="lead">Enviamos a los 32 departamentos. El envío no tiene costo y el tiempo va de 1 a 8 días hábiles según la ciudad.</p><h2>Cuánto tarda el envío</h2><p>En las ciudades principales llega en 2 a 3 días hábiles y en las zonas más alejadas puede tardar hasta 8. En la página de cada ciudad ves el tiempo estimado.</p><h2>Envíos por departamento</h2><div class="chips">{filas}</div></div>', (), "0.8")

DEP_SLUGS = {slug(x) for x in DEPS}
TXT_REG = {"Caribe": "En clima cálido y húmedo la nevera trabaja más y el filtro se usa con más intensidad, así que conviene no estirar el cambio más de 6 meses.",
           "Andina": "Con clima templado o frío es fácil olvidarse del filtro, así que ponle una alarma cada 6 meses.",
           "Pacífica": "En clima cálido y con mucha humedad, el filtro se usa más; cámbialo cada 6 meses o antes si el agua cambia de sabor.",
           "Orinoquía": "En clima cálido la nevera se usa más durante todo el año; cambia el filtro cada 6 meses.",
           "Amazonía": "En clima cálido y húmedo conviene tener un filtro de repuesto y cambiarlo cada 6 meses."}
for d in DEPS:
    ms = POR_DEP[d]
    ch = "".join(f'<a href="{CIU_URL[m["slug"]]}">{esc(m["label"])}</a>' for m in ms)
    dm = round(sum(m["dias"] for m in ms) / len(ms))
    fq = faq_general(None, d)
    cuerpo = (bc([("Inicio", "/"), ("Envíos", "/envios/"), (d, None)]) + f'<section class="ph-h"><div class="w sp2"><div><span class="kk">{AUT} · Envío gratis</span><h1 style="font-size:clamp(1.8rem,4vw,2.6rem)">Filtro de agua para nevera LG en {esc(d)}</h1>'
              f'<p class="lead">Enviamos filtros de agua LG a los {len(ms)} municipios de {esc(d)}. Envío gratis; la entrega suele tardar cerca de {dm} días hábiles.</p></div><div class="ph"><img src="/img/entrega.webp" alt="Entrega del filtro de agua para nevera LG en {esc(d)}" width="1100" height="733"></div></div></section>'
              f'<div class="w">{grid_prod()}</div><div class="w tx">' + (f'<h2>Filtros más buscados en las ciudades de {esc(d)}</h2><div class="chips">' + "".join(f'<a href="{pc_url(m_, p_)}">{esc(p_["corto"])} en {esc(m_["c"])}</a>' for m_ in MAIN_POR_DEP.get(d, [])[:6] for p_ in PROD.values()) + '</div>' if MAIN_POR_DEP.get(d) else "") +
              f'<h2>Lo que más buscan en {esc(d)}</h2>' + terminos(d, d) + f'<h2>Ciudades de {esc(d)} con envío</h2><div class="chips">{ch}</div><h2>Preguntas frecuentes</h2>{faq_html(fq)}</div>')
    pagina(f"/{slug(d)}/", tit(f"Filtro de agua nevera LG en {d}", " | Envío gratis", " | Envío"), f"Filtros de agua para neveras LG con envío gratis a {len(ms)} ciudades de {d}. LT1000P, LT700P, LT800P y más."[:158],
           cuerpo, (crumbs_ld([("Inicio", "/"), ("Envíos", "/envios/"), (d, f"/{slug(d)}/")]), faq_ld(fq), {"@context": "https://schema.org", "@type": "ItemList", "name": f"Ciudades de {d} con envío de filtros de agua LG", "numberOfItems": len(ms), "itemListElement": [{"@type": "ListItem", "position": i, "url": DOM + CIU_URL[m["slug"]], "name": f"Filtro de agua LG en {m['label']}"} for i, m in enumerate(ms, 1)]}, {"@context": "https://schema.org", "@type": "WebPage", "name": f"Filtro de agua nevera LG en {d}", "url": f"{DOM}/{slug(d)}/", "inLanguage": "es-CO", "spatialCoverage": {"@type": "AdministrativeArea", "name": d, "containedInPlace": {"@type": "Country", "name": "Colombia"}}}), "0.8")

import sb_local as LOC  # noqa: E402
CAP = LOC.preparar(MUN)

def city_rico(m, c, d, dias, h):
    reg = D.REGION[d]
    cer = LOC.cercanos(m, MUN, 4)
    nom_cer = ", ".join(x["label"] for k, x in cer[:3])
    bs = LOC.BARRIOS.get(m["slug"])
    filas = "".join(f'<tr><td><a href="/{p["slug"]}/">{esc(p["corto"])}</a></td><td>{esc(p["ref"])}</td><td>{"Externo (manguera)" if p["ubic"] == "externo" else "Interno"}</td><td>{cop(p["precio"])}</td></tr>' for p in PROD.values())
    tabla = f'<table class="sp"><tr><th>Filtro</th><th>Referencia</th><th>Tipo</th><th>Precio</th></tr>{filas}</table>'
    cierre = ["Los tres llegan a {c} en {dias} días hábiles y con envío gratis.", "Para {c}, el envío de cualquiera de los tres no tiene costo y tarda {dias} días hábiles.", "El envío a {c} es gratis para los tres filtros y llega en {dias} días hábiles."][h % 3].format(c=esc(c), dias=dias)
    p1 = [f"En {esc(c)}, {esc(d)}, el filtro de la nevera LG se cambia igual que en cualquier otra ciudad del país: cada seis meses o antes si el agua cambia de sabor.",
          f"Quienes viven en {esc(c)} piden el filtro en línea y lo reciben sin salir de casa; así evitan buscarlo en tiendas que a veces no tienen la referencia exacta.",
          f"Si tu nevecón LG está en {esc(c)}, la mejor forma de no quedarte sin el repuesto es pedirlo cuando se enciende el aviso del filtro."][h % 3]
    p2 = (f" {esc(c)} está en la región {esc(reg)}." + (f" Entre los municipios cercanos están {esc(nom_cer)}." if nom_cer else "") + (f" Entregamos en sectores como {esc(', '.join(bs[:4]))}." if bs else ""))
    mods = [v for v in MODELOS.values()][:10]
    chips = "".join(f'<a href="{v["mu"]}">{esc(v["m"])}</a>' for v in mods)
    inc = ("<li>Filtro nuevo en su empaque y con la referencia que elegiste.</li><li>Envío gratis a " + esc(c) + ".</li><li>Pago seguro en línea con Wompi: tarjeta, PSE, Nequi o Bancolombia.</li>"
           "<li>Ayuda por WhatsApp para confirmar tu referencia antes de pagar.</li><li>5 días de retracto desde que lo recibes.</li>")
    sen = "<li>El indicador del filtro se enciende en el panel.</li><li>El agua o el hielo tienen sabor u olor raro.</li><li>El chorro del dispensador sale más débil.</li><li>Pasaron seis meses desde el último cambio.</li>"
    ts = BQ.T
    terms = "".join(f'<a href="/busquedas/{ts[(h + i * 5) % len(ts)]["slug"]}/">{esc(ts[(h + i * 5) % len(ts)]["h1"])}</a>' for i in range(8))
    terms = "".join(dict.fromkeys(re.findall(r"<a .*?</a>", terms)))
    return (f"<h2>Filtros de agua LG disponibles en {esc(c)}</h2><p>{p1}{p2}</p>{tabla}<p>{cierre}</p>"
            f"<h2>Modelos de nevera LG con filtro</h2><p>Estos son algunos de los modelos que usan los filtros de la tienda. Toca el tuyo para ver qué filtro lleva:</p><div class=\"chips\">{chips}</div>"
            f"<h2>Qué incluye tu pedido a {esc(c)}</h2><ul>{inc}</ul><h2>Cuándo cambiar el filtro de tu nevera en {esc(c)}</h2><ul>{sen}</ul>"
            f"<h2>Búsquedas relacionadas desde {esc(c)}</h2><div class=\"chips\">{terms}</div>")


def faq_ciudad(c, d, dias, m):
    return [(f"¿Entregan en la zona rural de {m['label']}?", f"Sí, llegamos a los municipios del país. Escribe tu dirección completa con barrio o vereda al hacer el pedido."),
            (f"¿Qué filtro necesito para mi nevera LG en {c}?", "Depende del modelo: LT1000P, LT700P, LT800P, LT500P, LT600P o el externo ADQ73693903. Escribe tu modelo en el buscador y te lo mostramos."),
            (f"¿Cuánto cuesta el filtro de nevera LG en {c}?", f"El LT1000P cuesta {cop(PROD['lg-1000-o']['precio'])} y los demás filtros {cop(PROD['lg-700-o']['precio'])}, con envío gratis a {c}."),
            (f"¿Necesito un técnico en {c} para instalarlo?", "No. Se cambia en pocos minutos sin herramientas. En el blog hay guías con el paso a paso de cada filtro."),
            (f"¿Tienen tienda física en {c}?", f"Somos una tienda en línea. Enviamos a {c} y a todos los municipios de Colombia.")]


INTROS = ["Si tu nevecón LG está en {c}, no tienes que salir a buscar el filtro: lo recibes en casa con envío gratis.",
          "Pedir el filtro de la nevera LG desde {c} toma unos minutos: buscas tu modelo, pagas y esperas el paquete en tu puerta.",
          "En {c} ({d}) puedes comprar el filtro de agua de tu nevera LG sin pagar envío y pagar seguro en línea con Wompi.",
          "Cambiar el filtro de la nevera LG a tiempo mantiene limpios el agua y el hielo; desde {c} lo pides en línea y llega a tu dirección."]
for m in MUN:
    c, d = m["label"], m["d"]
    if slug(c) in DEP_SLUGS: c = f"{c} ({d})"
    h = int(hashlib.md5(m["slug"].encode()).hexdigest(), 16)
    vec = [x for x in POR_DEP[d] if x is not m]
    vec = [vec[(h + i * 7) % len(vec)] for i in range(min(10, len(vec)))] if vec else []
    vec = list(dict.fromkeys(x["slug"] for x in vec))
    vecs = "".join(f'<a href="{CIU_URL[s]}">{esc(next(x["label"] for x in POR_DEP[d] if x["slug"] == s))}</a>' for s in vec)
    dias = f"{m['dias']} a {m['dias'] + 1}" if m["dias"] < 8 else "8"
    fq = faq_general(dias, c) + faq_ciudad(c, d, dias, m)
    LOCAL_HTML, LOCAL_LD = LOC.bloque(m, c, d, dias, D.REGION[d], MUN, CAP, CIU_URL, slug, slug(d))
    cuerpo = (bc([("Inicio", "/"), (d, f"/{slug(d)}/"), (c, None)]) + f'<section class="ph-h"><div class="w sp2"><div><span class="kk">{AUT} · Envío gratis</span><h1 style="font-size:clamp(1.8rem,4vw,2.6rem)">Filtro de agua para nevera LG en {esc(c)}</h1><p class="lead">{INTROS[h % 4].format(c=esc(c), d=esc(d))}</p><a class="btn" href="#catalogo">Ver los filtros</a></div>' + f'<div class="ph"><img src="/img/{["entrega","portada","cambio"][h % 3]}.webp" alt="Entrega a domicilio del filtro de agua de la nevera LG en {esc(c)}" width="1100" height="733"></div></div></section>'
              f'<div class="w" id="catalogo"><div class="ent"><div><b>Gratis</b><span>Envío a {esc(c)}</span></div><div><b>{dias} días</b><span>hábiles de entrega estimada</span></div><div><b>Pago con Wompi</b><span>Tarjeta, PSE o Nequi</span></div></div>{grid_prod()}</div>'
              f'<div class="w tx"><h2>Cómo pedirlo desde {esc(c)}</h2><ol><li>Escribe el modelo de tu nevera en el buscador o elige el filtro de arriba.</li><li>Agrega al carrito y escribe tu dirección en {esc(c)}.</li><li>Paga en línea con Wompi.</li></ol>'
              f'<p>{TXT_REG[D.REGION[d]]}</p>' + LOCAL_HTML + city_rico(m, c, d, dias, h) + f'<h2>Preguntas frecuentes en {esc(c)}</h2>{faq_html(fq)}'
              + f'<h2>Lo que más buscan en {esc(c)}</h2>' + terminos(c, d, m)
              + (f'<h2>También enviamos a otras ciudades de {esc(d)}</h2><div class="chips">{vecs}</div>' if vecs else "") + f'<p><a href="/{slug(d)}/">Ver todas las ciudades de {esc(d)}</a></p>' + (f'<p>Guía local: <a href="{CITY_POST_URL[m["slug"]]}">filtro de agua para nevera LG en {esc(c)}</a>.</p>' if m["slug"] in CITY_POST_URL else "") + '</div>')
    pagina(CIU_URL[m["slug"]], tit(f"Filtro de agua LG en {c}", " | Nevera, envío gratis", " | Envío gratis"), f"Filtro de agua para nevera LG en {c}, {d}: LT1000P, LT700P y más. Envío gratis, llega en {dias} días hábiles."[:158],
           cuerpo, (crumbs_ld([("Inicio", "/"), (d, f"/{slug(d)}/"), (c, CIU_URL[m["slug"]])]), faq_ld(fq),
            {"@context": "https://schema.org", "@type": "WebPage", "name": f"Filtro de agua para nevera LG en {c}", "url": f"{DOM}{CIU_URL[m['slug']]}", "inLanguage": "es-CO",
             "spatialCoverage": {"@type": "City", "name": m["label"], "containedInPlace": {"@type": "AdministrativeArea", "name": d}}, **({"areaServed": LOCAL_LD} if LOCAL_LD else {})}), "0.5")


# ====================================================================== /ciudades/: todos los municipios
_sec = []
for d in DEPS:
    ms = sorted(POR_DEP[d], key=lambda m: (not m["main"], m["label"]))
    _sec.append(f'<h2><a href="/{slug(d)}/">Filtro de agua LG en {esc(d)}</a></h2><div class="chips">' + "".join(f'<a href="{CIU_URL[m["slug"]]}">Filtro de agua LG en {esc(m["label"])}</a>' for m in ms) + "</div>")
pagina("/ciudades/", "Filtro de agua LG en todas las ciudades de Colombia", f"Filtro de agua para nevera LG en {len(MUN)} ciudades de los {len(DEPS)} departamentos de Colombia, con envío gratis. Elige tu ciudad.",
       bc([("Inicio", "/"), ("Ciudades", None)]) + f'<div class="w tx"><h1>Filtro de agua LG en todas las ciudades de Colombia</h1><p class="lead">Envío gratis a {len(MUN)} ciudades. Elige la tuya para ver cuánto tarda y qué filtro necesitas.</p>' + "".join(_sec) + '</div>',
       (crumbs_ld([("Inicio", "/"), ("Ciudades", "/ciudades/")]), {"@context": "https://schema.org", "@type": "ItemList", "name": "Departamentos de Colombia con envío de filtros de agua LG", "numberOfItems": len(DEPS), "itemListElement": [{"@type": "ListItem", "position": i, "url": f"{DOM}/{slug(d)}/", "name": f"Filtro de agua LG en {d}"} for i, d in enumerate(DEPS, 1)]}), "0.8")

# ====================================================================== páginas de términos de búsqueda (/busquedas/)
_p1, _pr, _pe, _pk = cop(PROD["lg-1000-o"]["precio"]), cop(PROD["lg-700-o"]["precio"]), cop(PROD["lg-ex-o"]["precio"]), cop(PROD["lg-1000-o"]["pack"])
_tk = lambda s: s.replace("{p1}", _p1).replace("{pr}", _pr).replace("{pe}", _pe).replace("{pk}", _pk)
_PK = {"lt1000p": ["lg-1000-o"], "lt700p": ["lg-700-o"], "lt800p": ["lg-800-o"], "lt500p": ["lg-500-o"], "lt600p": ["lg-600-o"], "ext": ["lg-ex-o"], "todos": list(PROD)}
for t in BQ.T:
    fq = [(_tk(q), _tk(a)) for q, a in t["faq"]]
    sec = "".join(f"<h2>{esc(_tk(h))}</h2>" + "".join(f"<p>{esc(_tk(x))}</p>" for x in ps) for h, ps in t["secs"])
    prods = _PK.get(t["prod"]) if t["prod"] else None
    cta = (f'<div class="w"><h2 class="cth">Pide tu filtro con envío gratis</h2><div class="grid">' + "".join(tarjeta(PROD[k]) for k in prods) + '</div></div>') if prods else ""
    rel = "".join(f'<a href="/busquedas/{s}/">{esc(BQ.BYSLUG[s]["h1"])}</a>' for s in t["rel"])
    ext = ('<h2>Para saber más (fuentes externas)</h2><ul class="ext">' + "".join(f'<li><a href="{u}" target="_blank" rel="noopener noreferrer">{esc(n)}</a></li>' for n, u in t["ext"]) + '</ul>') if t["ext"] else ""
    cuerpo = (bc([("Inicio", "/"), ("Búsquedas", "/busquedas/"), (t["h1"], None)]) + f'<section class="ph-h"><div class="w tx"><span class="kk">Guía de búsqueda</span><h1 style="font-size:clamp(1.8rem,4vw,2.6rem)">{esc(t["h1"])}</h1>'
              f'<div class="resp"><b>Respuesta rápida</b><p>{esc(_tk(t["resp"]))}</p></div></div></section><div class="w tx">{sec}<h2>Preguntas frecuentes</h2>{faq_html(fq)}' + ext + f'<h2>Otras búsquedas relacionadas</h2><div class="chips">{rel}</div></div>' + cta)
    pagina(f"/busquedas/{t['slug']}/", _tk(t["title"])[:64], _tk(t["desc"])[:158], cuerpo,
           (crumbs_ld([("Inicio", "/"), ("Búsquedas", "/busquedas/"), (t["h1"], f"/busquedas/{t['slug']}/")]), faq_ld(fq),
            {"@context": "https://schema.org", "@type": "WebPage", "name": t["h1"], "url": f"{DOM}/busquedas/{t['slug']}/", "inLanguage": "es-CO"}), "0.7")
pagina("/busquedas/", "Búsquedas sobre el filtro de agua de la nevera LG", "Respuestas a las búsquedas más comunes sobre el filtro de agua de la nevera LG en Colombia: precio, referencias, cambio, luz roja y envío.",
       bc([("Inicio", "/"), ("Búsquedas", None)]) + '<div class="w tx"><h1>Búsquedas sobre el filtro de agua LG</h1><p class="lead">Lo que más pregunta la gente al comprar o cambiar el filtro de su nevera LG, con respuestas cortas y enlaces a la guía completa.</p></div>'
       '<div class="w tx"><h2>Lo que más se busca en Google</h2><p>Estas son las frases tal como las escribe la gente al buscar el filtro de su nevera LG. Toca la tuya.</p><div class="chips">' + "".join(f'<a href="/busquedas/{sl}/">{esc(ph)}</a>' for ph, sl in BQ.VERBATIM) + '</div></div>'
       '<div class="w"><div class="pcg">' + "".join(f'<a class="pcd" href="/busquedas/{t["slug"]}/"><span class="kk">Búsqueda</span><b>{esc(t["h1"])}</b><span>{esc(corta(_tk(t["resp"]), 130))}</span><em>Leer →</em></a>' for t in BQ.T) + '</div></div>',
       (crumbs_ld([("Inicio", "/"), ("Búsquedas", "/busquedas/")]),), "0.7")

# ====================================================================== SEO local ampliado: filtro + ciudad, índices temáticos
PC_INTRO = {
    "interno": ["Si tu nevecón LG de {c} usa el {n}, aquí lo pides con envío gratis y lo cambias tú mismo en minutos.",
                "El {n} es el filtro interno que más se pide desde {c}: llega a tu casa en {dias} días hábiles y no necesitas técnico.",
                "Comprar el {n} en {c} es sencillo: lo agregas al carrito, pagas en línea con Wompi y lo recibes en tu dirección.",
                "¿Te salió el aviso de cambiar el filtro en {c}? El {n} es un repuesto nuevo, en su empaque, con envío sin costo."],
    "externo": ["Si tu nevecón LG de {c} no trae filtro interno, el {n} va en la manguera de agua y lo recibes en casa con envío gratis.",
                "El {n} es el filtro externo para nevecones con dispensador en {c}: se instala en la línea de agua y llega en {dias} días hábiles.",
                "Pedir el {n} desde {c} toma unos minutos: lo agregas al carrito, pagas como prefieras y esperas el paquete en tu puerta.",
                "Para un nevecón LG en {c} sin filtro interno, el {n} cuida el agua y el hielo; el envío no tiene costo."]}
IMG_SM = {}
for p in PROD.values():
    IMG_SM[f"/{p['slug']}/"] = [p["img"]]
for m in MAIN:
    c = nombre_ciudad(m)
    dias = f"{m['dias']} a {m['dias'] + 1}" if m["dias"] < 8 else "8"
    for p in PROD.values():
        key = p["s"]
        h = int(hashlib.md5((m["slug"] + p["pid"]).encode()).hexdigest(), 16)
        n = f"{p['corto']} {p['ref']}"
        url = pc_url(m, p)
        mods = ", ".join(p["modelos"][:6]) + (" y más" if len(p["modelos"]) > 6 else "")
        fq = [(f"¿Cuánto cuesta el {n} en {c}?", f"El {n} cuesta {cop(p['precio'])} en {c}, con envío gratis. El pack de 2 filtros sale en {cop(p['pack'])}."),
              (f"¿Cuánto tarda en llegar a {c}?", f"El envío a {c} tarda {dias} días hábiles y no tiene costo."),
              (f"¿Para qué neveras LG sirve el {p['corto']}?", (f"Sirve para modelos como {mods}." if p["modelos"] else "Sirve para nevecones con dispensador que no traen filtro interno.") + " Si dudas, escribe el modelo de tu nevera en el buscador de la tienda."),
              (f"¿Cómo se instala el {p['corto']}?", PASOS[key] + " Después deja correr agua varios minutos para sacar el aire."),
              (f"¿Cómo puedo pagar en {c}?", "El pago es solo en línea, por Wompi: tarjeta, PSE, Nequi o Bancolombia.")]
        otros_p = "".join(f'<a href="{pc_url(m, q)}">{esc(q["corto"])} en {esc(c)}</a>' for q in PROD.values() if q is not p)
        vec = [x for x in MAIN_POR_DEP.get(m["d"], []) if x is not m][:4]
        rest = [x for x in MAIN if x is not m and x not in vec]
        vec += [rest[(h + i * 17) % len(rest)] for i in range(4)] if rest else []
        vec = list(dict.fromkeys(x["slug"] for x in vec))
        vecs = "".join(f'<a href="{pc_url(x, p)}">{esc(p["corto"])} en {esc(x["c"])}</a>' for x in MAIN if x["slug"] in vec)
        cuerpo = (bc([("Inicio", "/"), (m["d"], f"/{slug(m['d'])}/"), (c, CIU_URL[m["slug"]]), (p["corto"], None)]) +
                  f'<div class="w pg"><div class="gal"><div class="big"><img src="/{p["img"]}" alt="{esc(p["nombre"])} con envío a {esc(c)}" width="{TAM[p["pid"]][0]}" height="{TAM[p["pid"]][1]}"></div></div><div>'
                  f'<span class="kk">{AUT} · envío a {esc(c)}</span><h1 style="font-size:clamp(1.6rem,3.4vw,2.3rem)">Filtro {esc(p["corto"])} {esc(p["ref"])} en {esc(c)}</h1><p class="lead">{PC_INTRO[p["ubic"] == "externo" and "externo" or "interno"][h % 4].format(c=esc(c), n=esc(n), dias=dias)}</p>'
                  f'<div class="bx"><div class="pr">{cop(p["precio"])} <small>COP</small></div><div class="ok">Envío gratis a {esc(c)} · {dias} días hábiles</div>'
                  f'<div class="row"><button class="btn" type="button" data-add="{p["pid"]}" data-ir="1">Comprar ahora</button><button class="btn o" type="button" data-add="{p["pid"]}">Agregar al carrito</button></div>'
                  f'<div class="mini"><div><b>Paga en línea</b>Tarjeta, PSE, Nequi o Bancolombia</div><div><b>5 días de retracto</b>Producto sin usar</div><div><b>Compra segura</b>Pagos con Wompi</div><div><b>Te asesoramos</b>Por WhatsApp</div></div></div></div></div>'
                  f'<section class="bl alt"><div class="w tx"><h2>Cómo es el {esc(p["corto"])}</h2><p>{PASOS[key]}</p><p>{TXT_REG[D.REGION[m["d"]]]}</p>'
                  + (f'<h3>Neveras LG compatibles</h3><div class="chips">{"".join(f"<a href=/nevera-lg/{slug(x)}/>{esc(x)}</a>" for x in p["modelos"])}</div>' if p["modelos"] else f'<h3>Cuándo elegir el externo</h3><p>{esc(p["nota"])}</p>') +
                  f'<p><a href="/{p["slug"]}/">Ver la ficha completa del {esc(p["corto"])}</a> · <a href="{CIU_URL[m["slug"]]}">Todos los filtros para {esc(c)}</a></p></div></section>'
                  f'<section class="bl"><div class="w tx"><h2>Preguntas frecuentes en {esc(c)}</h2>{faq_html(fq)}<h2>Otros filtros en {esc(c)}</h2><div class="chips">{otros_p}</div>'
                  f'<h2>El {esc(p["corto"])} también llega a</h2><div class="chips">{vecs}</div>'
                  f'<h2>Búsquedas relacionadas en {esc(c)}</h2><div class="chips">' + "".join(f'<a href="{u_}">{esc(t_)}</a>' for t_, u_ in [(f"Precio del {p['corto']} en {c}", bu("cuanto-cuesta-filtro-agua-nevera-lg-colombia")), (f"{p['ref']} en {c}", f"/{p['slug']}/"), (f"{p['corto']} pago en línea en {c}", bu("pagar-filtro-nevera-lg-con-wompi")), (f"Cuánto demora el envío a {c}", bu("cuanto-demora-envio-filtro-nevera-lg-colombia")), (f"Guía completa del {p['ref']}", bu(REF_POST[p['pid']]))] + [(f"Filtro {a_} en {c}", f"/referencia/{slug(a_)}/") for a_ in p["alias"][:2]]) + '</div></div></section>')
        pj = producto_ld(p)
        pj["offers"] = dict(pj["offers"], url=f"{DOM}{url}", areaServed={"@type": "City", "name": m["label"]})
        pagina(url, tit(f"{p['corto']} {p['ref']} en {c}", " | Envío gratis"),
               f"Compra el filtro {p['corto']} {p['ref']} en {c}, {m['d']}: {cop(p['precio'])}, envío gratis en {dias} días hábiles, pago seguro en línea con Wompi."[:158],
               cuerpo, (pj, crumbs_ld([("Inicio", "/"), (m["d"], f"/{slug(m['d'])}/"), (c, CIU_URL[m["slug"]]), (p["corto"], url)]), faq_ld(fq)), "0.6", og=p["img"])
        IMG_SM[url] = [p["img"]]

# --- índices temáticos
def hub(ruta, titulo, h1, desc, lead, prods, extra_fq):
    gr = '<div class="grid">' + "".join(tarjeta(p) for p in prods) + "</div>"
    mods = "".join(f'<a href="/nevera-lg/{slug(x)}/">{esc(x)}</a>' for p in prods for x in p["modelos"])
    fq = extra_fq + faq_general()[:3]
    pagina(ruta, titulo[:64], desc[:158], bc([("Inicio", "/"), ("Filtros", "/#catalogo"), (h1, None)]) +
           f'<div class="w tx"><h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p></div><div class="w">{gr}</div>'
           f'<div class="w tx">' + (f'<h2>Neveras LG compatibles</h2><div class="chips">{mods}</div>' if mods else "") + f'<h2>Preguntas frecuentes</h2>{faq_html(fq)}'
           f'<p><a href="/guias/filtro-externo-o-interno-nevera-lg/">Guía: filtro externo o interno</a> · <a href="/referencias/">Referencias equivalentes</a> · <a href="/compatibilidad-filtros-lg/">Tabla de compatibilidad</a></p></div>',
           (crumbs_ld([("Inicio", "/"), (h1, ruta)]), faq_ld(fq), {"@context": "https://schema.org", "@type": "ItemList", "name": h1, "itemListElement": [{"@type": "ListItem", "position": i, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(prods, 1)]}), "0.8")

internos = [p for p in PROD.values() if p["ubic"] != "externo"]
externos = [p for p in PROD.values() if p["ubic"] == "externo"]
hub("/filtros-internos/", "Filtros de agua internos para neveras LG", "Filtros internos para nevera LG",
    "Filtros internos LT1000P, LT700P, LT800P, LT500P y LT600P para neveras LG. Envío gratis a todo Colombia, pago seguro en línea con Wompi.",
    "Los filtros internos van dentro de la nevera y se cambian cada 6 meses. Elige según el modelo de tu nevera.", internos,
    [("¿Qué es un filtro interno?", "Es el que va dentro del compartimento de la nevera LG. Se saca y se coloca con las manos; sigue el manual de tu nevera.")])
hub("/filtros-externos/", "Filtro de agua externo para nevera LG", "Filtro externo para nevera LG",
    "Filtro externo ADQ73693903 para neveras LG con dispensador sin filtro interno. Envío gratis a todo Colombia y pago seguro.",
    "El filtro externo se instala en la manguera de agua, por fuera del nevecón, y sirve cuando tu equipo no trae filtro interno.", externos,
    [("¿Cuándo necesito un filtro externo?", "Cuando tu nevecón LG con dispensador no trae un compartimento de filtro interno. Se conecta en la línea de agua y se purga el aire al terminar.")])

hub("/filtros-de-agua-para-nevera-lg/", "Filtros de agua para nevera y nevecón LG", "Filtros de agua para nevera y nevecón LG",
    "Todos los filtros de agua para nevera y nevecón LG: internos LT1000P, LT700P, LT800P, LT500P y LT600P, y externo ADQ73693903. Envío gratis a todo Colombia y pago seguro con Wompi.",
    "Compara los seis filtros del catálogo y elige según el modelo de tu nevera: cinco internos y uno externo para la manguera de agua.", list(PROD.values()),
    [("¿Cuál es la diferencia entre los filtros internos y el externo?", "Los internos van dentro de la nevera y el externo se conecta en la manguera de agua. Cada nevera usa una referencia: la define el modelo."),
     ("¿Un filtro sirve para cualquier nevera LG?", "No. Depende del modelo. Escribe el tuyo en el buscador de la tienda o mira la tabla de compatibilidad antes de comprar.")])

if RESENAS:
    pagina("/opiniones/", "Opiniones de clientes de la tienda de filtros LG", f"{len(RESENAS)} opiniones de clientes que compraron el filtro de agua de su nevecón LG: Medellín, Bogotá, Cali, Barranquilla y más.",
           bc([("Inicio", "/"), ("Opiniones", None)]) + f'<div class="w tx"><h1>Opiniones de clientes</h1><p class="lead">Mensajes de clientes de la tienda, publicados con su nombre y ciudad. No les ponemos estrellas ni calificación.</p></div>'
           f'<div class="w">{resumen_res()}{bloque_res(range(len(RESENAS)))}</div><div class="w tx"><p><a class="btn" href="/#catalogo">Ver los filtros</a></p></div>',
           (crumbs_ld([("Inicio", "/"), ("Opiniones", "/opiniones/")]),), "0.5")

filas_r = "".join(f'<tr><th scope="row"><a href="/referencia/{slug(a)}/">{esc(a)}</a></th><td><a href="/{p["slug"]}/">{esc(p["corto"])} {esc(p["ref"])}</a></td><td>{cop(p["precio"])}</td></tr>' for p in PROD.values() for a in p["alias"])
fq_r = [("¿Por qué un mismo filtro tiene varios códigos?", "El fabricante y los vendedores de repuestos le dan nombres distintos a un mismo filtro según el mercado. Esta tabla agrupa los códigos que corresponden a cada referencia de nuestro catálogo."),
        ("¿Cómo confirmo que mi filtro es el correcto?", "Compara el código impreso en tu filtro viejo con esta lista, o escribe el modelo de tu nevera en el buscador de la tienda.")]
pagina("/referencias/", "Referencias equivalentes de filtros de agua LG", "Tabla de referencias y códigos equivalentes de filtros de agua LG: LT1000P, ADQ74793501, 5231JA2002A, FSS-002 y más.",
       bc([("Inicio", "/"), ("Referencias", None)]) + f'<div class="w tx"><h1>Referencias equivalentes de filtros LG</h1><p class="lead">Un mismo filtro aparece con varios códigos. Busca el tuyo y mira a cuál filtro de nuestro catálogo corresponde.</p></div>'
       f'<div class="w"><div class="sc"><table class="cmp"><thead><tr><th>Código</th><th>Filtro</th><th>Precio</th></tr></thead><tbody>{filas_r}</tbody></table></div></div><div class="w tx"><h2>Preguntas frecuentes</h2>{faq_html(fq_r)}</div>',
       (crumbs_ld([("Inicio", "/"), ("Referencias", "/referencias/")]), faq_ld(fq_r)), "0.7")

orden_m = sorted(((m, p) for p in PROD.values() for m in p["modelos"]), key=lambda t: t[0])
filas_m = "".join(f'<tr><th scope="row"><a href="/nevera-lg/{slug(m)}/">{esc(m)}</a></th><td><a href="/{p["slug"]}/">{esc(p["corto"])} {esc(p["ref"])}</a></td><td>{cop(p["precio"])}</td></tr>' for m, p in orden_m)
pagina("/neveras-lg/", "Neveras LG y su filtro de agua | Lista de modelos", "Lista de neveras LG con el filtro de agua que lleva cada una: LRMVS3006S, LFXS28968S y más modelos, con referencia y precio.",
       bc([("Inicio", "/"), ("Neveras LG", None)]) + f'<div class="w tx"><h1>Neveras LG y su filtro de agua</h1><p class="lead">Busca el modelo de tu nevera y entra a su página para ver qué filtro lleva.</p></div>'
       f'<div class="w"><div class="sc"><table class="cmp"><thead><tr><th>Modelo de nevera</th><th>Filtro</th><th>Precio</th></tr></thead><tbody>{filas_m}</tbody></table></div></div>'
       f'<div class="w tx"><p>¿Tu modelo no está? Usa el <a href="/herramientas/que-filtro-necesito/">buscador de filtro por forma</a> o escríbenos por WhatsApp.</p></div>',
       (crumbs_ld([("Inicio", "/"), ("Neveras LG", "/neveras-lg/")]),), "0.7")

INDEXNOW = hashlib.md5(DOM.encode()).hexdigest()
w(f"{INDEXNOW}.txt", INDEXNOW)

# ====================================================================== blog
CAT_ORDEN = list(BL.CATS)
def tarjeta_post(url, titulo, desc, cat):
    return f'<a class="pcd" href="{url}"><span class="kk">{esc(cat)}</span><b>{esc(titulo)}</b><span>{esc(corta(desc, 120))}</span><em>Leer →</em></a>'
def post_ld(url, h1, desc, fq, crumbs):
    return (crumbs_ld(crumbs), faq_ld(fq), {"@context": "https://schema.org", "@type": "Article", "headline": h1[:110], "description": desc, "inLanguage": "es-CO", "datePublished": HOY, "dateModified": HOY,
            "mainEntityOfPage": f"{DOM}{url}", "author": {"@type": "Organization", "name": NOM, "url": DOM + "/"}, "publisher": {"@type": "Organization", "name": NOM, "logo": {"@type": "ImageObject", "url": f"{DOM}/img/favicon.png"}}})
def post_cuerpo(h1, cat, lead, cuerpo_html, qs, fq, rel, url, corto=None):
    cta = '<div class="bx"><b>¿Ya sabes qué filtro necesitas?</b><div class="row"><a class="btn" href="/#catalogo">Ver los filtros</a><a class="btn o" href="/#buscador">Buscar por modelo</a></div></div>'
    q = f'<h2>También buscan</h2><div class="chips">' + "".join(f'<a href="/#buscador">{esc(t)}</a>' for t in qs) + "</div>" if qs else ""
    rl = '<h2>Sigue leyendo</h2><div class="pcg">' + "".join(tarjeta_post(u, t, d, c) for u, t, d, c in rel) + "</div>" if rel else ""
    return (bc([("Inicio", "/"), ("Blog", "/blog/"), ((corto or h1)[:60], None)]) + f'<article class="w tx"><span class="kk">{esc(cat)}</span><h1>{esc(h1)}</h1><p class="lead">{esc(lead)}</p>{cuerpo_html}{cta}<h2>Preguntas frecuentes</h2>{faq_html(fq)}{q}{rl}</article>')
TODOS = [(f"/blog/{x['slug']}/", x["h1"], x["desc"], BL.CATS[x["cat"]], x) for x in BL.POSTS]
for u, h1, desc, catl, x in TODOS:
    mismos = [t for t in TODOS if t[4]["cat"] == x["cat"] and t[0] != u]
    otros = [t for t in TODOS if t[4]["cat"] != x["cat"]]
    h = int(hashlib.md5(u.encode()).hexdigest(), 16)
    rel = [(t[0], t[1], t[2], t[3]) for t in (mismos[:3] + [otros[(h + i * 5) % len(otros)] for i in range(2)])]
    pagina(u, x["tt"][:64], x["desc"][:158], post_cuerpo(h1, catl, x["lead"], tok(x["html"]), x["q"], x["faq"], rel, u), post_ld(u, h1, x["desc"], x["faq"], [("Inicio", "/"), ("Blog", "/blog/"), (h1, u)]), "0.7")

# guías por ciudad (capitales y ciudades principales)
for sl, m in CITY_POSTS.items():
    c = nombre_ciudad(m); d = m["d"]; u = CITY_POST_URL[sl]
    dias = f"{m['dias']} a {m['dias'] + 1}" if m["dias"] < 8 else "8"
    h = int(hashlib.md5(sl.encode()).hexdigest(), 16)
    filas = "".join(f'<tr><th scope="row"><a href="{pc_url(m, p)}">{esc(p["corto"])} {esc(p["ref"])}</a></th><td>{"Externo (manguera)" if p["ubic"] == "externo" else "Interno"}</td><td>{cop(p["precio"])}</td></tr>' for p in PROD.values())
    vec = [x for x in MAIN_POR_DEP.get(d, []) if x is not m][:6]
    vec += [x for x in MAIN if x["d"] != d][(h % 40):(h % 40) + 4]
    vecs = "".join(f'<a href="{CIU_URL[x["slug"]]}">{esc(x["c"])}</a>' for x in vec)
    fq = [(f"¿Cuánto cuesta el filtro de agua de la nevera LG en {c}?", f"El LT1000P cuesta {cop(PROD['lg-1000-o']['precio'])} y los demás filtros {cop(PROD['lg-700-o']['precio'])}, con envío gratis a {c}."),
          (f"¿Cuánto tarda en llegar a {c}?", f"El envío a {c} tarda {dias} días hábiles y no tiene costo."),
          (f"¿Cómo puedo pagar en {c}?", "El pago es solo en línea, por Wompi: tarjeta, PSE, Nequi o Bancolombia."),
          (f"¿Dónde compro el filtro de mi nevera LG en {c} sin salir de casa?", f"En esta tienda: escribes el modelo de tu nevera, pagas y el filtro llega a tu dirección en {c}."),
          ("¿Cada cuánto debo cambiar el filtro?", "Cada 6 meses, o cuando el aviso de la nevera lo pida.")]
    html_ = (f'<p>Si vives en {esc(c)} ({esc(d)}) y tu nevera LG tiene dispensador de agua, esta guía te ayuda a escoger el filtro correcto, saber cuánto cuesta y cuándo llega.</p>'
             f'<h2>Qué filtro necesita tu nevera en {esc(c)}</h2><p>No depende de la ciudad sino del modelo de tu nevera. Estas son las tres referencias que enviamos a {esc(c)}:</p>'
             f'<div class="sc"><table class="cmp"><thead><tr><th>Filtro</th><th>Tipo</th><th>Precio</th></tr></thead><tbody>{filas}</tbody></table></div>'
             f'<p><a href="/herramientas/que-filtro-necesito/">Averigua cuál lleva tu nevera</a> o escribe tu modelo en el <a href="/#buscador">buscador</a>.</p>'
             f'<h2>Cuánto demora el envío a {esc(c)}</h2><p>El envío a {esc(c)} tarda {dias} días hábiles y es gratis. Puedes ver todo en la <a href="{CIU_URL[sl]}">página de envíos de {esc(c)}</a>.</p>'
             f'<h2>Cómo pedirlo desde {esc(c)}</h2><ol><li>Busca el modelo de tu nevera.</li><li>Agrega el filtro al carrito y escribe tu dirección en {esc(c)}.</li><li>Paga en línea con Wompi.</li><li>Recibe el filtro y cámbialo siguiendo la <a href="/guias/como-cambiar-el-filtro-de-agua-de-la-nevera-lg/">guía de cambio</a>.</li></ol>'
             f'<h2>Un consejo para {esc(d)}</h2><p>{TXT_REG[D.REGION[d]]}</p>'
             f'<h2>Lo que más buscan en {esc(c)}</h2>{terminos(c, d, m)}'
             f'<h2>Cerca de {esc(c)}</h2><div class="chips">{vecs}</div>')
    _otras = [x for x in CITY_POSTS.values() if x is not m]
    _mis = [x for x in _otras if x["d"] == d][:2]
    _res = [x for x in _otras if x not in _mis]
    rel_c = [(CITY_POST_URL[x["slug"]], f"Filtro de agua para nevera LG en {nombre_ciudad(x)}", f"Precio, referencias y envío a {nombre_ciudad(x)}.", "Guía por ciudad") for x in (_mis + [_res[(h + i * 7) % len(_res)] for i in range(4 - len(_mis))])]
    tt = f"Filtro de agua nevera LG en {c}: guía de compra"
    desc = f"Guía para comprar el filtro de agua de tu nevera LG en {c}: referencias, LT1000P a {cop(PROD['lg-1000-o']['precio'])} y los demás filtros a {cop(PROD['lg-700-o']['precio'])}, envío gratis en {dias} días hábiles y pago seguro con Wompi."
    h1 = f"Filtro de agua para nevera LG en {c}: qué comprar, cuánto demora y cómo cambiarlo"
    pagina(u, tt[:64], desc[:158], post_cuerpo(h1, "Guía por ciudad", f"Todo lo que necesitas saber para comprar y cambiar el filtro de tu nevera LG en {c}.", html_, [], fq, rel_c, u, c), post_ld(u, h1, desc, fq, [("Inicio", "/"), ("Blog", "/blog/"), (c, u)]), "0.6")

# portada del blog
sec = ""
for k, lab in BL.CATS.items():
    sec += f'<h2>{esc(lab)}</h2><div class="pcg">' + "".join(tarjeta_post(u, h1, desc, catl) for u, h1, desc, catl, x in TODOS if x["cat"] == k) + "</div>"
ciu_links = "".join(f'<a href="{CITY_POST_URL[sl]}">{esc(nombre_ciudad(m))}</a>' for sl, m in CITY_POSTS.items())
pagina("/blog/", "Blog de filtros de agua para neveras LG", "Respuestas a lo que más se busca sobre el filtro de agua de la nevera LG: precios, envíos, problemas, referencias y mantenimiento.",
       bc([("Inicio", "/"), ("Blog", None)]) + f'<div class="w tx"><h1>Blog de filtros de agua para neveras LG</h1><p class="lead">Respuestas claras a lo que la gente busca: cuánto cuesta, cómo comprar, qué hacer cuando la nevera falla y cada cuánto cambiar el filtro.</p>{sec}<h2>Guías por ciudad</h2><div class="chips">{ciu_links}</div></div>',
       (crumbs_ld([("Inicio", "/"), ("Blog", "/blog/")]), {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Blog de filtros de agua para neveras LG", "url": f"{DOM}/blog/", "inLanguage": "es-CO",
        "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i, "url": f"{DOM}{u}", "name": h1} for i, (u, h1, d_, c_, x) in enumerate(TODOS, 1)]}}), "0.8")

# ====================================================================== 404, mapa, robots, llms, buscador
w("404.html", f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página no encontrada | {esc(NOM)}</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/sb.css"></head><body>{cabeza_html()}<main class="w tx" style="padding:50px 16px"><h1>No encontramos esa página</h1><p>Busca el filtro de tu nevera LG por su modelo.</p><a class="btn" href="/#buscador">Buscar mi modelo</a></main></body></html>')
partes = [PAGS[i:i + 40000] for i in range(0, len(PAGS), 40000)]
def sm(L):
    ns = ' xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"'
    out = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"' + ns + '>\n']
    for u, pr in L:
        im = "".join(f"<image:image><image:loc>{DOM}/{i}</image:loc></image:image>" for i in IMG_SM.get(u, []))
        out.append(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority>{im}</url>\n")
    return "".join(out) + "</urlset>\n"
ciu_set = {CIU_URL[m["slug"]] for m in MUN} | {pc_url(m, p) for m in MAIN for p in PROD.values()}
w("sitemap-tienda.xml", sm([x for x in PAGS if x[0] not in ciu_set]))
w("sitemap-municipios.xml", sm([x for x in PAGS if x[0] in ciu_set]))
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<sitemap><loc>{DOM}/{n}</loc><lastmod>{HOY}</lastmod></sitemap>\n" for n in ("sitemap-tienda.xml", "sitemap-municipios.xml")) + "</sitemapindex>\n")
w("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin.php\nDisallow: /carrito.php\nDisallow: /gracias.php\nSitemap: {DOM}/sitemap.xml\n")
w("llms.txt", f"# {NOM}\n> Tienda en línea de filtros de agua para neveras y nevecones LG en Colombia. Envío gratis a todo el país, pago seguro en línea con Wompi.\n\n## Filtros\n" + "".join(f"- [{p['nombre']}]({DOM}/{p['slug']}/): {cop(p['precio'])}\n" for p in PROD.values()) + f"\n## Datos abiertos\n- [Tabla de compatibilidad]({DOM}/compatibilidad-filtros-lg/)\n- [JSON]({DOM}/datos/filtros-lg.json)\n- [Herramientas]({DOM}/herramientas/)\n\n## Ayuda\n- [Blog]({DOM}/blog/)\n- [Guías]({DOM}/guias/)\n- [Envíos]({DOM}/envios/)\n- [Preguntas frecuentes]({DOM}/preguntas-frecuentes/)\n")
# llms.txt: instalación de cada filtro, en respuestas cortas para asistentes de IA
_ll = (OUT / "llms.txt").read_text(encoding="utf-8")
_ll += "\n## Cómo instalar cada filtro\n"
for _k, _pk in (("lt1000p", "lg-1000-o"), ("lt700p", "lg-700-o"), ("lt800p", "lg-800-o"), ("lt500p", "lg-500-o"), ("lt600p", "lg-600-o"), ("ext", "lg-ex-o")):
    _p = PROD[_pk]
    _ll += f"\n### {_p['corto']} {_p['ref']}\n{INST[_k]['rapida']}\nTiempo: {INST[_k]['tiempo_txt']}. Guía completa: {DOM}{POST_URL[INST_POST[_k]]}\n"
_ll += "\n## Preguntas frecuentes sobre instalación\n" + "".join(f"\n**{q}**\n{a}\n" for q, a in FAQ_INST)
w("llms.txt", _ll)
w("sb-envios.json", json.dumps([{"t": f"{m['label']}, {m['d']}", "u": CIU_URL[m["slug"]], "d": (f"{m['dias']} a {m['dias'] + 1}" if m["dias"] < 8 else "8"), "p": 1 if m["main"] else 0} for m in MUN] + [{"t": f"Todo {d}", "u": f"/{slug(d)}/", "d": ""} for d in DEPS], ensure_ascii=False, separators=(",", ":")))
w("sb-buscar.json", json.dumps(BUS_CAT, ensure_ascii=False, separators=(",", ":")))
dom_host = DOM.split("//")[1]
w(".htaccess", f"RewriteEngine On\nRewriteCond %{{HTTPS}} !=on\nRewriteCond %{{HTTP:X-Forwarded-Proto}} !https\nRewriteCond %{{HTTP_HOST}} !^$\nRewriteRule ^ https://{dom_host}%{{REQUEST_URI}} [L,R=301]\nRewriteCond %{{HTTP_HOST}} ^www\\. [NC]\nRewriteRule ^ https://{dom_host}%{{REQUEST_URI}} [L,R=301]\nErrorDocument 404 /404.html\nOptions -Indexes\nDirectoryIndex index.html index.php\n"
  '<IfModule mod_headers.c>\nHeader always set X-Content-Type-Options "nosniff"\nHeader always set Referrer-Policy "strict-origin-when-cross-origin"\nHeader always set X-Frame-Options "SAMEORIGIN"\n</IfModule>\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml\n</IfModule>\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp "access plus 1 year"\nExpiresByType text/css "access plus 1 month"\nExpiresByType application/javascript "access plus 1 month"\n</IfModule>\n')
shutil.copy(AQUI / "sb.css", OUT / "sb.css")
(OUT / "img").mkdir(exist_ok=True)
for _n in ("logo-lg.png", "logo-lg-blanco.png"):
    shutil.copy(AQUI / "assets" / _n, OUT / "img" / _n)
(OUT / "sb.js").write_text((AQUI / "sb.js").read_text(encoding="utf-8"), encoding="utf-8")

# ====================================================================== servidor (carrito, pedidos, Wompi) tomado de fa/base
BASE = D.RAIZ / "fa" / "base"
for f in BASE.rglob("*"):
    if f.is_file() and f.name not in ("partes.php", "estilo.css", "pasarela.css"):
        d_ = OUT / f.relative_to(BASE)
        d_.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, d_)
MAPA = {"#0b8aa6": "#a50034", "#07687e": "#7a0026", "#0d2b3e": "#1d1a1c", "#d8e6ec": "#eaddE1", "#f4f9fb": "#f8f4f5", "#e6f5f8": "#fbe8ee", "#9fe3f3": "#e9a0b8",
        "#1428A0": "#a50034", "#0f1f80": "#7a0026", "#2F5FE0": "#c8003e", "#E7ECFB": "#fbe8ee", "#0A1628": "#1d1a1c", "#DCE3F2": "#eaddE1", "#3d5566": "#5b4f55",
        "#F2F5FC": "#f8f4f5", "#c9d3ea": "#e8d3da", "rgba(20,40,160,.7)": "rgba(165,0,52,.55)", "tienda-samsung": "tienda-lg", "paleta del logo de Samsung": "paleta de la tienda"}
for fcss in ("estilo.css", "pasarela.css"):
    t = (BASE / fcss).read_text(encoding="utf-8")
    for k, v in MAPA.items():
        t = t.replace(k, v)
    (OUT / fcss).write_text(t, encoding="utf-8")
lib = (OUT / "api" / "lib.php").read_text(encoding="utf-8").replace("'82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", "''").replace("(/samsung/..., /lg/...)", "(/lg/...)")
# Tienda B: SOLO pago en línea con Wompi. El contra entrega queda apagado en el servidor (no solo oculto en las páginas)
_cod = "return ['activo' => !isset($c['activo']) || (bool) $c['activo'], 'recargo' => (int) ($c['recargo'] ?? 5000)];"
assert _cod in lib
lib = lib.replace(_cod, "return ['activo' => false, 'recargo' => 0];  // Tienda B: sin contra entrega")
(OUT / "api" / "lib.php").write_text(lib, encoding="utf-8")
import sb_legal
for _n, _c in sb_legal.todas().items():
    (OUT / _n).write_text(_c, encoding="utf-8")
# --- Confirmación de compra: página de gracias + correo al cliente (con WhatsApp) ---
def _parche(ruta, pares):
    t = (OUT / ruta).read_text(encoding="utf-8")
    for x, y in pares:
        assert x in t, (ruta, x[:70])
        t = t.replace(x, y)
    (OUT / ruta).write_text(t, encoding="utf-8")


_WA10 = WA[2:]
_parche("gracias.php", [
    ("y te llega en unos 2 días hábiles. Te enviamos la guía a tu correo.", "y te llega en el tiempo estimado de tu ciudad (entre 2 y 8 días hábiles; casi siempre 4 o 5). Te enviamos la guía de seguimiento a tu correo."),
    ('<span class="m">Te enviamos el recibo a ${esc(j.email)}.</span>',
     '<span class="m">Te enviamos la confirmación de tu compra a <b>${esc(j.email)}</b>. Si no la ves, revisa la carpeta de spam.</span>'
     '<span><b>Qué sigue:</b> 1) preparamos tu pedido, 2) lo entregamos a la transportadora y te mandamos la guía, 3) lo recibes en tu dirección.</span>'
     '<a class="btn" target="_blank" rel="noopener" href="https://wa.me/' + WA + '?text=${encodeURIComponent(\'Hola, acabo de pagar el pedido \' + j.ref + \' por \' + cop(j.total) + \'. Quiero mi confirmación y el seguimiento de mi envío.\')}">Recibir mi confirmación por WhatsApp</a>'),
])
_parche("api/lib.php", [
    ("Lo despachamos por transportadora y te llega en unos 2 días hábiles. Te enviamos el número de guía a este correo.", "Lo despachamos por transportadora y te llega en el tiempo estimado de tu ciudad (entre 2 y 8 días hábiles; casi siempre 4 o 5). Te enviamos el número de guía a este correo."),
    ("'<p style=\"color:#5a6873;font-size:13px\">¿Dudas? Responde este correo o escríbenos a ' . h($n['correo']) . ' (' . h($n['horario']) . ').<br>' . identificacion() . '</p>'",
     "'<p><a href=\"https://wa.me/57' . preg_replace('/\\D/', '', (string) ($c['whatsapp'] ?? '')) . '\" style=\"background:#128c4a;color:#fff;text-decoration:none;padding:10px 18px;border-radius:999px;font-weight:700;display:inline-block\">Escribirnos por WhatsApp</a></p><p style=\"color:#5a6873;font-size:13px\">¿Dudas con tu pedido? Escríbenos al WhatsApp ' . h($n['telefono']) . ' (' . h($n['horario']) . ').<br>' . identificacion() . '<br>Conserva este correo como comprobante de tu compra.</p>'"),
])
_pd = (OUT / "api" / "pedido.php").read_text(encoding="utf-8")
_a = "Elige pago contra entrega o escríbenos a "
assert _a in _pd
_pd = _pd.replace(_a, "Escríbenos a ")
_o = "Escríbenos a ' . cfg()['negocio']['correo'] . ' y te ayudamos con tu pedido."
if _o in _pd:
    _pd = _pd.replace(_o, "Escríbenos por WhatsApp al ' . cfg()['negocio']['telefono'] . ' y te ayudamos con tu pedido.")
(OUT / "api" / "pedido.php").write_text(_pd, encoding="utf-8")
cfg = (OUT / "api" / "config.sample.php").read_text(encoding="utf-8")
for a, b in (("https://filtrodeaguasamsung.com", DOM), ("Filtro de Agua Samsung Colombia", NOM), ("'telefono'  => '305 479 6329'", f"'telefono'  => '{TEL}'"),
             ("'correo'    => 'pedidos@filtrosaguanevecones.com'", "'correo'    => ''"), ("'correo_avisos'    => 'serviciotecnicoyrepuestoscali@gmail.com'", "'correo_avisos'    => ''"),
             ("'correo_remitente' => 'pedidos@filtrosaguanevecones.com'", "'correo_remitente' => ''"), ("'usuario' => 'pedidos@filtrosaguanevecones.com'", "'usuario' => ''"),
             ("'formulario' => ['activo' => true, 'proveedor' => 'formsubmit'],", "'formulario' => ['activo' => false, 'proveedor' => 'formsubmit'],"),
             ("'google_verificacion' => '82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", f"'google_verificacion' => '{D.GSC}'"), ("'gtm' => 'GTM-5WSNHV66'", "'gtm' => ''"), ("'whatsapp' => '3054796329'", f"'whatsapp' => '{WA[2:]}'"),
             ("'titular'   => 'Nombre del titular',", "'titular'   => '',"), ("'documento' => 'C.C. o NIT 000.000.000-0',", "'documento' => '',"), ("'direccion' => 'Dirección del negocio',", "'direccion' => '',"),
             ("    // Clave para la tarea programada", f"    'envio_tarifa' => {D.ENVIO},\n\n    // Clave para la tarea programada")):
    assert a in cfg, a
    cfg = cfg.replace(a, b)
cfg = cfg.replace("'correo_remitente' => ''", f"'correo_remitente' => 'pedidos@{DOM.split('//')[-1]}'")
if D.CORREO:
    for _k in ("'correo_avisos'    => ''",):  # solo el correo PRIVADO de avisos; el de atención al público queda vacío
        assert _k in cfg, _k
        cfg = cfg.replace(_k, _k.replace("''", f"'{D.CORREO}'"))
    cfg = cfg.replace("'formulario' => ['activo' => false, 'proveedor' => 'formsubmit'],", "'formulario' => ['activo' => True, 'proveedor' => 'formsubmit'],")
cfg = cfg.replace("'contraentrega' => ['activo' => true, 'recargo' => 0],", "'contraentrega' => ['activo' => false, 'recargo' => 0],  // Tienda B: solo pago en línea")
assert "'activo' => false, 'recargo' => 0],  // Tienda B" in cfg
cfg = "\n".join(l for l in cfg.split("\n") if "738e4767" not in l)
(OUT / "api" / "config.sample.php").write_text(cfg, encoding="utf-8")
(OUT / "api" / "config.php").write_text(cfg.replace("// Copia este archivo como config.php y llena tus datos. config.php nunca se muestra en la web.", "// ARCHIVO DE CONFIGURACIÓN: aquí pegas tus llaves de Wompi, la clave del panel y el correo. Nunca se muestra en la web."), encoding="utf-8")
pr = {pid: {"nombre": p["nombre"], "ref": p["ref"], "marca": "LG", "precio": p["precio"], "pack": p["pack"], "slug": p["slug"], "alias": p["alias"], "modelos": p["modelos"], "nota": p["nota"],
            "link_pago": "", "ubic": p["ubic"], "url": p["slug"] + "/", "img": p["img"], "envio": False} for pid, p in PROD.items()}
cat = {"fecha": HOY, "ciudades": [m["label"] for m in MUN] + ["Otro municipio"], "ciudades_dep": {d: [m["label"] for m in POR_DEP[d]] for d in DEPS}, "dias": {m["label"]: m["dias"] for m in MUN},
       "rutas_ciudad": [], "marcas": [], "paginas": [], "guias": [], "compat": [], "blog": [], "productos": pr}
(OUT / "api" / "catalogo.php").write_text("<?php\n// Generado por sb_build.py: no lo edites a mano.\nreturn json_decode(<<<'JSON'\n" + json.dumps(cat, ensure_ascii=False) + "\nJSON, true);\n", encoding="utf-8")
(OUT / "data").mkdir(exist_ok=True)
(OUT / "data" / ".htaccess").write_text("Require all denied\n")
(OUT / "api" / ".htaccess").write_text('<FilesMatch "^(config|config\\.sample|lib|catalogo|sitio)\\.php$">\nRequire all denied\n</FilesMatch>\n')
(OUT / "partes.php").write_text("""<?php
// Cabecera y pie de las páginas de compra (carrito, gracias, legales) con el mismo diseño de la tienda.
require_once __DIR__ . '/api/sitio.php';
function marca_sitio(): ?array { return null; }
function seo_titulo(string $t): string { return $t; }
function seo_desc(string $d): string { return $d; }
function cabeza(string $titulo, string $desc, string $ruta, string $extra = '', bool $indexar = true): void
{
    $S = sitio();
    echo '<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        . '<title>' . h($titulo) . '</title><meta name="description" content="' . h($desc) . '">'
        . ($indexar ? '<link rel="canonical" href="' . h($S['base'] . $ruta) . '">' : '<meta name="robots" content="noindex,nofollow">')
        . '<link rel="icon" href="/img/favicon.png" type="image/png">'
        . '""" + FUENTES + """'
        . '<link rel="stylesheet" href="/estilo.css"><link rel="stylesheet" href="/pasarela.css"><link rel="stylesheet" href="/sb.css"><script src="/carrito.js" defer></script>'
        . verificacion_html() . analytics_html() . $extra . '</head><body>' . gtm_body_html()
        . <<<'AQH'
""" + cabeza_html() + """
AQH
        . '<main class="wrap">';
}
function pie_html(): string
{
    return '</main>' . <<<'AQF'
""" + pie_html_() + """
AQF
        . '</body></html>';
}
function pie(): void { echo pie_html(); }
""", encoding="utf-8")
print(len(PAGS), "páginas indexables;", len(list(OUT.rglob("*.html"))), "html")
