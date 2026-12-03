#!/usr/bin/env python3
"""Genera filtrosdeaguanevera.com (tienda de filtros de agua para neveras en Colombia: Samsung, LG y Whirlpool).
Uso:  FA_GSC=<token> python3 fa_build.py <carpeta_de_salida>        (queda lista para subir a public_html; sin config.php)"""
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import sys

from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fa_data as D
import fa_texto as T

AQUI = D.AQUI
OUT = pathlib.Path(sys.argv[1])
GSC = os.environ.get("FA_GSC", "")
DOM = D.DOM
PROD = D.cargar_productos()
CIUDADES, DIAS = D.cargar_ciudades()
MARCAS = D.MARCAS
esc = lambda s: html.escape(str(s), quote=True)
cop = T.cop
PAGS = []          # (url, prioridad)

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True)


def w(rel, txt):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8")


# ================================================================ imágenes (proceso normal: limpieza y enfoque suave, sin recortar) ============
def lienzo(src, destino, alto):
    im = Image.open(src).convert("RGB")
    k = alto / im.height
    if k < 1: im = im.resize((max(1, round(im.width * k)), alto), Image.LANCZOS)
    w_, h_ = im.size
    ancho = max(w_, round(h_ * 0.8))               # lienzo 4:5 blanco: la foto va completa, no se recorta
    c = Image.new("RGB", (ancho, h_), (255, 255, 255)); c.paste(im, ((ancho - w_) // 2, 0))
    c = c.filter(ImageFilter.UnsharpMask(radius=1.0, percent=55, threshold=2))
    c.save(destino, "WEBP", quality=88, method=6)
    return c.size


(OUT / "img").mkdir()
TAM = {}
for pid, p in PROD.items():
    src = pathlib.Path(p["fuente"] + ".webp")
    TAM[pid] = lienzo(src, OUT / p["img"], 900)
    lienzo(src, OUT / p["img_s"], 460)
for m in MARCAS:
    for f in (AQUI.parent / "sitios" / m / "img").glob("logo-*.png"):
        pass

# ================================================================ piezas de HTML compartidas ============================================
GOTA = '<svg viewBox="0 0 48 48" aria-hidden="true"><defs><linearGradient id="lg1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#27d3c3"/><stop offset="1" stop-color="#0b7a86"/></linearGradient></defs><rect width="48" height="48" rx="14" fill="#062b35"/><path d="M24 8c6 8 11 13.5 11 20a11 11 0 0 1-22 0c0-6.500 5-12 11-20z" fill="url(#lg1)"/><path d="M19 29a5 5 0 0 0 5 5" stroke="#fff" stroke-opacity=".75" stroke-width="2.4" stroke-linecap="round" fill="none"/></svg>'
ICO = {
    "pago": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="3"/><path d="M2 10h20M6 15h4"/></svg>',
    "camion": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6h12v10H2zM14 9h4l4 4v3h-8"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    "escudo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z"/><path d="m8.500 12 2.500 2.500 4.500-5"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.800 7L3 21l2-5.200A8 8 0 1 1 21 12z"/><path d="M8.500 10h7M8.500 13.500h4"/></svg>',
    "ok": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m7.500 12.500 3 3 6-7"/></svg>',
}
NAVS = [("/filtros-samsung/", "Samsung"), ("/filtros-lg/", "LG"), ("/filtros-whirlpool/", "Whirlpool"), ("/filtros-internos/", "Internos"), ("/filtros-externos/", "Externos"), ("/ciudades/", "Ciudades"), ("/guias/", "Guías")]


def cabeza_html(actual=""):
    nav = "".join(f'<a href="{u}"{" class=on" if u == actual else ""}>{t}</a>' for u, t in NAVS)
    return (f'<div class="top"><div class="w"><span>🚚 Enviamos a todo Colombia</span><span>💳 Paga con Wompi: tarjeta, PSE, Nequi o Bancolombia</span><span>💵 Pago contra entrega</span><a href="https://wa.me/{D.WA}" rel="noopener">WhatsApp {D.TEL}</a></div></div>'
            f'<header class="hd"><div class="w row"><a class="logo" href="/" aria-label="Filtros de Agua Nevera, inicio">{GOTA}<span><b>Filtros de Agua Nevera</b><small>Samsung · LG · Whirlpool</small></span></a>'
            f'<div class="bus"><label class="sr" for="q">Buscar filtro</label><input id="q" type="search" placeholder="Busca por referencia, modelo o marca: DA29-00020B, LT1000P, EDR1RXD1…" autocomplete="off"><div class="res" id="res" hidden></div></div>'
            f'<a class="cart" href="/carrito.php" aria-label="Ver carrito">🛒 Carrito <i data-cart-n hidden>0</i></a></div><nav class="nav" aria-label="Categorías"><div class="w">{nav}</div></nav></header>')


def pie_html_():
    mar = "".join(f'<a href="/filtros-{m}/">Filtros {v["nombre"]}</a>' for m, v in MARCAS.items())
    return (f'<footer class="ft"><div class="w"><div><b>Filtros de Agua Nevera</b><p>Tienda en línea de filtros de agua para neveras y nevecones Samsung, LG y Whirlpool, con envío a todo Colombia, pago con Wompi y pago contra entrega.</p>'
            f'<small>Somos un comercio independiente. Samsung, LG y Whirlpool son marcas registradas de sus dueños y se mencionan solo para indicar la compatibilidad de los filtros. No somos su canal oficial.</small></div>'
            f'<div><b>Tienda</b>{mar}<a href="/filtros-internos/">Filtros internos</a><a href="/filtros-externos/">Filtros externos</a></div>'
            f'<div><b>Ayuda</b><a href="/guias/">Guías</a><a href="/ciudades/">Envíos por ciudad</a><a href="/carrito.php">Mi carrito</a><a href="https://wa.me/{D.WA}">WhatsApp {D.TEL}</a></div>'
            f'<div><b>Legal</b><a href="/terminos.php">Términos y condiciones</a><a href="/garantia-y-retracto.php">Garantía y retracto</a><a href="/privacidad.php">Política de privacidad</a><a href="/quienes-somos/">Quiénes somos</a></div></div></footer>'
            f'<a class="wa" href="https://wa.me/{D.WA}?text=Hola%2C%20necesito%20ayuda%20para%20escoger%20el%20filtro%20de%20mi%20nevera" rel="noopener" aria-label="Escribir por WhatsApp">💬 WhatsApp</a>')


GTM = ""   # el contenedor de Tag Manager se configura en config.php (ver LEEME); en las páginas estáticas se carga con fa.js
FUENTES = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito+Sans:wght@400;600;700;800&family=Sora:wght@600;700;800&display=swap">'
CSSV = hashlib.md5((AQUI / "fa.css").read_bytes()).hexdigest()[:8]


def ld(*xs):
    return "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in xs)


def crumbs_ld(cr):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(cr)]}


def faq_ld(fq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in fq]}


def faq_html(fq):
    return "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in fq)


def recorta(t, n):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n: return t
    c = t[:n].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return re.sub(r"(\s+(?:de|en|y|a|la|el|los|las|con|para|del|que|o|u|al))+$", "", c)


def pagina(ruta, title, desc, cuerpo, h1=None, actual="", jsonld=(), og=None, prio="0.6", noidx=False):
    """ruta: '/filtros-lg/'. Escribe ruta/index.html. El título se mantiene en 66 caracteres como máximo."""
    title = recorta(title, 66); desc = recorta(desc, 158)
    og = og or "/img/og.jpg"
    gsc = f'<meta name="google-site-verification" content="{GSC}">' if GSC else ""
    t = (f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
         f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{gsc}'
         + ('<meta name="robots" content="noindex,nofollow">' if noidx else f'<link rel="canonical" href="{DOM}{ruta}"><meta name="robots" content="index,follow,max-image-preview:large">')
         + f'<meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="Filtros de Agua Nevera"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{DOM}{ruta}"><meta property="og:image" content="{DOM}{og}"><meta name="twitter:card" content="summary_large_image">'
         f'<meta name="theme-color" content="#062b35"><link rel="icon" href="/img/favicon.svg" type="image/svg+xml">{FUENTES}<link rel="stylesheet" href="/fa.css?v={CSSV}">{ld(*jsonld)}<script src="/carrito.js" defer></script><script src="/fa.js" defer></script></head>'
         f'<body>{cabeza_html(actual)}<main>{cuerpo}</main>{pie_html_()}</body></html>')
    w(ruta.strip("/") + "/index.html" if ruta != "/" else "index.html", t)
    if not noidx: PAGS.append((ruta, prio))


def hero(kick, h1, parrafo, extra="", chico=True):
    return f'<section class="hero{" peq" if chico else ""}"><div class="w"><div><span class="kick">{esc(kick)}</span><h1>{esc(h1)}</h1><p>{parrafo}</p>{extra}</div></div></section>'


def migas(cr):
    return '<nav class="bc w" aria-label="Ruta">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' if i < len(cr) - 1 else esc(n) for i, (n, u) in enumerate(cr)) + "</nav>"


def tarjeta(p, dest=True):
    c = MARCAS[p["marca"]]["color"]
    env = '<span class="tag ok">Envío gratis</span>' if not p["envio"] else '<span class="tag env">+ envío</span>'
    cin = '<span class="cin">Envío gratis</span>' if not p["envio"] else ""
    return (f'<article class="pc" style="--c:{c}">{cin}<a class="ph" href="/{p["slug"]}/"><img src="/{p["img_s"]}" alt="Filtro de agua {esc(p["marca_n"])} {esc(p["ref"])} para nevera: {esc("externo" if p["ubic"]=="externo" else "interno")}" width="{TAM[p["pid"]][0]*460//TAM[p["pid"]][1]}" height="460" loading="lazy"></a>'
            f'<div class="b"><span class="m">{esc(p["marca_n"])} · {"Externo" if p["ubic"]=="externo" else "Interno"}</span><h3><a href="/{p["slug"]}/">{esc(p["nombre"])}</a></h3><span class="ref">Ref. {esc(p["ref"])}</span>'
            f'<div class="pr">{cop(p["precio"])} <small>COP</small></div>{env}<button class="btn" type="button" data-add="{p["pid"]}">Agregar al carrito</button></div></article>')


def grid(ps, cls=""):
    return f'<div class="grid {cls}">' + "".join(tarjeta(p) for p in ps) + "</div>"


def sec(h2, cuerpo, cls="", sub=""):
    return f'<section class="s {cls}"><div class="w"><h2>{h2}</h2>' + (f'<p class="sub">{sub}</p>' if sub else "") + f"{cuerpo}</div></section>"


CONF = ('<ul class="conf w">'
        f'<li>{ICO["pago"]}<span><b>Paga como prefieras</b><small>Wompi: tarjeta, PSE, Nequi o Bancolombia</small></span></li>'
        f'<li>{ICO["camion"]}<span><b>Envío a todo Colombia</b><small>Por transportadora, con guía a tu correo</small></span></li>'
        f'<li>{ICO["ok"]}<span><b>Pago contra entrega</b><small>Pagas en efectivo al recibir</small></span></li>'
        f'<li>{ICO["chat"]}<span><b>Te ayudamos a escoger</b><small>Mándanos una foto por WhatsApp</small></span></li></ul>')


def dias_de(c):
    d = DIAS.get(c)
    return f"{d} a {d + 2}" if d else "2 a 4"


def por_marca(m): return [p for p in PROD.values() if p["marca"] == m]


INTERNOS = [p for p in PROD.values() if p["ubic"] != "externo"]
EXTERNOS = [p for p in PROD.values() if p["ubic"] == "externo"]
TODOS = list(PROD.values())

# ================================================================ INICIO ===============================================================
fq_home = [
    ("¿Cómo sé qué filtro necesita mi nevera?", "Mira la referencia impresa en tu filtro viejo (por ejemplo DA29-00020B en Samsung, LT1000P en LG o EDR1RXD1 en Whirlpool) o el modelo de tu nevera. Si no estás seguro, envíanos una foto por WhatsApp y te confirmamos antes de pagar."),
    ("¿Cuánto cuesta un filtro de agua para nevera?", f"Los filtros internos Samsung cuestan {cop(D.P_SAMSUNG_INT)}, el LG LT1000P {cop(D.P_LG_LT1000P)} con envío gratis, los demás filtros LG {cop(D.P_LG_OTROS)}, los Whirlpool EveryDrop {cop(D.P_WHIRLPOOL)} y los filtros externos {cop(D.P_EXTERNO)}. El envío, cuando aplica, se ve antes de pagar."),
    ("¿Hacen envíos a todo Colombia?", "Sí. Enviamos por transportadora a ciudades y municipios de todo el país; en las ciudades principales suele llegar en 2 a 4 días hábiles después de aprobado el pago, y te enviamos la guía por correo."),
    ("¿Puedo pagar contra entrega?", "Sí. Puedes pagar en línea con Wompi (tarjeta, PSE, Nequi o Bancolombia) o contra entrega, en efectivo a la transportadora al recibir."),
    ("¿Cada cuánto debo cambiar el filtro?", "Cada 6 meses o cuando la luz de tu nevera lo indique. Si el agua sabe o huele raro o sale con poca presión, probablemente ya es hora."),
    ("¿Venden filtros internos y externos?", "Sí. Los internos van dentro de la nevera y los externos en la manguera de agua. Tenemos ambos para Samsung, LG y Whirlpool."),
    ("¿Son filtros nuevos?", "Sí, todos son nuevos y vienen en su empaque. Somos un comercio independiente: Samsung, LG y Whirlpool son marcas de sus dueños y las nombramos solo para indicar compatibilidad."),
    ("¿Qué garantía tienen?", "Tienes la garantía legal de la Ley 1480 de 2011 y 5 días hábiles de retracto si el filtro llega sin instalar y en su empaque."),
]
bm = "".join(f'<a href="/filtros-{m}/" style="--c:{v["color"]}"><b>{v["nombre"]}</b><span>{esc(v["tile"])}</span><em>Ver filtros {v["nombre"]} →</em></a>' for m, v in MARCAS.items())
hmarc = "".join(f'<a href="/filtros-{m}/" style="--c:{v["color"]}"><img src="/{por_marca(m)[0]["img_s"]}" alt="Filtro de agua {v["nombre"]} para nevera" width="96" height="120" loading="eager"><b>{v["nombre"]}</b><small>{len(por_marca(m))} filtros</small></a>' for m, v in MARCAS.items())
chips_c = "".join(f'<li><a href="/filtros-de-agua-nevera-{D.slug(c)}/">{esc(c)}</a></li>' for c in CIUDADES[:42])
body = (hero("Tienda de filtros para neveras · Colombia", "Filtros de agua para nevera y nevecón: Samsung, LG y Whirlpool",
             "Encuentra el filtro de tu nevera por referencia o modelo, paga con Wompi o contra entrega y recíbelo en toda Colombia. Internos y externos, nuevos y en su empaque.",
             '<div class="acc"><a class="btn" href="#catalogo">Ver todos los filtros</a><a class="btn o" href="https://wa.me/' + D.WA + '?text=Hola%2C%20necesito%20ayuda%20para%20escoger%20el%20filtro%20de%20mi%20nevera">Que me ayuden a escoger</a></div>', chico=False)
        .replace('</div></div></section>', f'</div><div class="marcas">{hmarc}</div></div></section>', 1)
        + CONF
        + sec("Compra por marca", f'<div class="bm">{bm}</div>', sub="Escoge la marca de tu nevera y te mostramos los filtros que le sirven.")
        + sec("Todos los filtros de agua para nevera", grid(TODOS), cls="alt", sub="Filtros internos y externos para Samsung, LG y Whirlpool. Precios en pesos colombianos.").replace('<section class="s alt">', '<section class="s alt" id="catalogo">', 1)
        + sec("Cómo encontrar el filtro de tu nevera", '<ol class="pasos"><li><b>Mira tu filtro viejo</b>Busca la referencia impresa: DA29-00020B, LT1000P, EDR1RXD1… o el modelo de tu nevera.</li><li><b>Búscalo aquí</b>Escribe la referencia o el modelo en el buscador de arriba o entra a la página de tu marca.</li><li><b>Pide y recibe</b>Paga en línea o contra entrega y te enviamos el filtro con número de guía.</li></ol>', cls="agua")
        + sec("Filtros internos y externos", f'<div class="dos"><div><h3>Internos</h3><p>Van dentro de la nevera, en el compartimento del filtro. Son los que usa tu nevera de fábrica: HAF-CIN, HAF-QIN, LT1000P, EveryDrop y más. <a href="/filtros-internos/">Ver filtros internos →</a></p></div><div><h3>Externos</h3><p>Van en la manguera de agua, por fuera. Son la solución cuando tu nevera con dispensador no trae filtro interno. <a href="/filtros-externos/">Ver filtros externos →</a></p></div></div>')
        + sec("Enviamos a tu ciudad", f'<ul class="chips">{chips_c}</ul><p style="margin-top:16px"><a class="btn v" href="/ciudades/">Ver las {len(CIUDADES)} ciudades y municipios</a></p>', cls="oscura", sub="Despachamos a ciudades y municipios de toda Colombia, con guía por correo.")
        + sec("Preguntas frecuentes", faq_html(fq_home))
        + sec("Guías para cuidar el agua de tu nevera", '<ul class="chips">' + "".join(f'<li><a href="/guias/{g[0]}/">{esc(g[2])}</a></li>' for g in T.GUIAS) + "</ul>", cls="alt"))
lst = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(TODOS)]}
org = {"@context": "https://schema.org", "@type": "Store", "@id": DOM + "/#tienda", "name": "Filtros de Agua Nevera", "url": DOM + "/", "telephone": "+" + D.WA, "areaServed": {"@type": "Country", "name": "Colombia"},
       "description": "Tienda en línea de filtros de agua para neveras Samsung, LG y Whirlpool con envío a todo Colombia.", "paymentAccepted": "Tarjeta de crédito, tarjeta débito, PSE, Nequi, Bancolombia, contra entrega", "currenciesAccepted": "COP"}
site = {"@context": "https://schema.org", "@type": "WebSite", "url": DOM + "/", "name": "Filtros de Agua Nevera", "potentialAction": {"@type": "SearchAction", "target": DOM + "/?q={q}", "query-input": "required name=q"}}
pagina("/", "Filtros de agua para nevera Samsung, LG y Whirlpool | Colombia", "Compra filtros de agua para nevera Samsung, LG y Whirlpool en Colombia: internos y externos, pago con Wompi o contra entrega y envío a todo el país.",
       body, jsonld=(org, site, lst, faq_ld(fq_home)), prio="1.0")

# ================================================================ PÁGINAS DE MARCA ======================================================
def pagina_marca(m):
    v = MARCAS[m]; ps = por_marca(m); N = v["nombre"]
    ints = [p for p in ps if p["ubic"] != "externo"]; ext = [p for p in ps if p["ubic"] == "externo"]
    refs = ", ".join(p["ref"] for p in ps)
    fq = [(f"¿Qué filtro lleva mi nevera {N}?", f"Depende del modelo. Para {N} tenemos las referencias {refs}. Compara la referencia de tu filtro viejo o escríbenos con el modelo de tu nevera."),
          (f"¿Cuánto cuesta un filtro {N}?", "Los precios van de " + cop(min(p['precio'] for p in ps)) + " a " + cop(max(p['precio'] for p in ps)) + " según la referencia; los ves en cada producto."),
          (f"¿Cada cuánto se cambia el filtro de una nevera {N}?", "Cada 6 meses o cuando el indicador de la nevera lo pida."),
          (f"¿Hacen envío de filtros {N} a toda Colombia?", "Sí, enviamos por transportadora a todo el país, con pago en línea o contra entrega.")]
    cuerpo = (hero(f"Filtros {N}", f"Filtros de agua {N} para nevera en Colombia", f"{esc(v['corto'])} Compra con envío a toda Colombia, pago con Wompi o contra entrega.") + migas([("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/")])
              + sec(f"Filtros internos {N}", grid(ints), sub=f"Para {v['equipos']}.") + (sec(f"Filtro externo {N}", grid(ext), cls="alt", sub="Va en la manguera de agua, por fuera de la nevera.") if ext else "")
              + sec(f"Referencias y términos que se buscan para {N}", '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}/">{esc(p["ref"])}</a></li>' for p in ps) + "".join(f'<li><a href="/referencia/{D.slug(a)}/">{esc(a)}</a></li>' for p in ps for a in p["alias"][:4]) + "</ul>", cls="agua")
              + sec(f"Enviamos filtros {N} a tu ciudad", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-{D.slug(c)}/">{esc(c)}</a></li>' for c in CIUDADES[:40]) + "</ul>", cls="oscura")
              + sec(f"Preguntas sobre los filtros {N}", faq_html(fq)))
    pagina(f"/filtros-{m}/", f"Filtros de agua {N} para nevera: precios y referencias | Colombia", f"Filtros de agua {N} para nevera en Colombia: {refs}. Envío a todo el país, pago con Wompi o contra entrega.",
           cuerpo, actual=f"/filtros-{m}/", jsonld=(crumbs_ld([("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/")]), faq_ld(fq), {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(ps)]}), prio="0.9")


for m in MARCAS: pagina_marca(m)


def pagina_tipo(slug_, titulo, ps, h1, intro, t_title, t_desc):
    fq = [(f"¿Qué es un filtro {titulo.lower()} para nevera?", intro), ("¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador de tu nevera lo pida.")]
    cuerpo = (hero(f"Filtros {titulo.lower()}", h1, intro) + migas([("Inicio", "/"), (h1, f"/{slug_}/")]) + sec(h1, grid(ps)) + sec("Preguntas frecuentes", faq_html(fq), cls="alt"))
    pagina(f"/{slug_}/", t_title, t_desc, cuerpo, actual=f"/{slug_}/", jsonld=(crumbs_ld([("Inicio", "/"), (h1, f"/{slug_}/")]), faq_ld(fq)), prio="0.8")


pagina_tipo("filtros-internos", "Internos", INTERNOS, "Filtros internos para nevera: Samsung, LG y Whirlpool", "Los filtros internos van dentro de la nevera, en el compartimento del filtro, y son los que usa tu equipo de fábrica.",
            "Filtros internos para nevera Samsung, LG y Whirlpool | Colombia", "Filtros de agua internos para nevera Samsung, LG y Whirlpool: HAF-CIN, HAF-QIN, LT1000P, EveryDrop y más. Envío a todo Colombia.")
pagina_tipo("filtros-externos", "Externos", EXTERNOS, "Filtros externos para nevera con dispensador", "Los filtros externos se instalan en la manguera de agua, por fuera de la nevera. Son la solución cuando tu equipo con dispensador no trae filtro interno.",
            "Filtros externos para nevera Samsung, LG y Whirlpool | Colombia", "Filtros externos para nevera con dispensador: Samsung DA29-10105J, LG ADQ73693903 y Whirlpool 4378411RB. Envío a todo Colombia.")

# ================================================================ FICHA DE PRODUCTO ====================================================
def ficha(p):
    m, N, r = p["marca"], p["marca_n"], p["ref"]; c = MARCAS[m]["color"]; ext = p["ubic"] == "externo"
    fq = T.faq_producto(p, m)
    env = '<span class="tag ok">Envío gratis</span>' if not p["envio"] else f'<span class="tag env">+ envío ({cop(D.ENVIO_TARIFA)} por pedido)</span>'
    alias = ", ".join(p["alias"])
    filas = [("Marca", N), ("Referencia", r), ("Tipo", "Externo (en la manguera de agua)" if ext else "Interno (dentro de la nevera)")]
    if p["alias"]: filas.append(("Otras referencias", alias))
    if p["modelos"]: filas.append(("Neveras compatibles", ", ".join(f'<a href="/nevecon/{D.slug(x)}/">{esc(x)}</a>' for x in p["modelos"])))
    tabla = '<table class="t">' + "".join(f"<tr><th>{k}</th><td>{v if k=='Neveras compatibles' else esc(v)}</td></tr>" for k, v in filas) + "</table>"
    rel = [q for q in PROD.values() if q["marca"] == m and q["pid"] != p["pid"]][:4]
    tms = T.terminos(p)
    ter = '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}-{t[0]}/">{esc(t[2])}</a></li>' for t in tms) + "</ul>"
    img = f'<img src="/{p["img"]}" alt="Filtro de agua {esc(N)} {esc(r)} para nevera ({esc("externo" if ext else "interno")})" width="{TAM[p["pid"]][0]}" height="{TAM[p["pid"]][1]}" fetchpriority="high">'
    cuerpo = (migas([("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/"), (r, f"/{p['slug']}/")])
              + f'<section class="w ficha" style="--c:{c}"><div class="galeria">{img}</div><div><span class="tag env" style="background:{c};color:#fff">{esc(N)}</span><h1>{esc(p["nombre"])}</h1>'
                f'<div class="refs">Referencia <b>{esc(r)}</b>' + (f" · también: {esc(', '.join(p['alias'][:5]))}" if p["alias"] else "") + "</div>"
                f'<div class="precio"><b>{cop(p["precio"])}</b>{env}</div><p class="refs">Precio en pesos colombianos (COP), IVA incluido cuando aplica.</p>'
                f'<div class="compra"><button class="btn" type="button" data-add="{p["pid"]}" data-ir="1">Comprar ahora</button><button class="btn v" type="button" data-add="{p["pid"]}">Agregar al carrito</button></div>'
                f'<ul class="ventajas"><li>{ICO["ok"]}<span><b>Paga en línea</b> con tarjeta, PSE, Nequi o Bancolombia (Wompi), o <b>contra entrega</b>.</span></li><li>{ICO["camion"]}<span>Envío a toda Colombia con guía por correo. Entrega estimada: <b>2 a 4 días hábiles</b> en ciudades principales.</span></li><li>{ICO["escudo"]}<span>Producto nuevo en su empaque, con garantía legal y 5 días de retracto.</span></li><li>{ICO["chat"]}<span>¿Dudas con tu referencia? <a href="https://wa.me/{D.WA}?text=Hola%2C%20quiero%20confirmar%20el%20filtro%20{r}">Escríbenos por WhatsApp</a>.</span></li></ul>'
                f'<div class="caja"><h2 style="margin:0 0 8px;font-size:1.1rem">Ficha del producto</h2>{tabla}</div></div></section>'
              + sec(f"Filtro {N} {r}: para qué neveras sirve", f'<div class="cont"><p>El {esc(p["nombre"])} es un filtro de agua {"externo, que se instala en la manguera de agua" if ext else "interno, que se instala dentro de la nevera"}, para {MARCAS[m]["equipos"]}. ' + (esc(p["nota"]) + " " if p["nota"] else "")
                    + f'Se cambia cada 6 meses o cuando el indicador de tu nevera lo pida. Si tu filtro actual dice {esc(alias or r)}, este es el repuesto que buscas.</p>'
                    + (f'<p><b>Modelos de nevera que lo usan:</b> {esc(", ".join(p["modelos"]))}. Si tu modelo no aparece, compara la referencia de tu filtro viejo.</p>' if p["modelos"] else '<p>Si no estás seguro de que sea el de tu nevera, mándanos por WhatsApp una foto del filtro viejo o de la etiqueta del modelo y te lo confirmamos antes de que pagues.</p>') + "</div>", cls="alt")
              + sec("Todo sobre este filtro", ter, sub="Respuestas a lo que más se busca de esta referencia.")
              + sec("Preguntas frecuentes", faq_html(fq), cls="alt")
              + sec(f"Otros filtros {N}", grid(rel), sub="Por si tu nevera usa otra referencia.")
              + sec(f"Enviamos el {r} a tu ciudad", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-{D.slug(cc)}/">{esc(cc)}</a></li>' for cc in CIUDADES[:30]) + "</ul>", cls="oscura"))
    prod = {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "sku": r, "mpn": r, "brand": {"@type": "Brand", "name": N}, "image": [f"{DOM}/{p['img']}"], "description": f"Filtro de agua {N} {r} para nevera ({'externo' if ext else 'interno'}).",
            "category": "Filtros de agua para nevera", "itemCondition": "https://schema.org/NewCondition",
            "offers": {"@type": "Offer", "url": f"{DOM}/{p['slug']}/", "priceCurrency": "COP", "price": str(p["precio"]), "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                       "seller": {"@id": DOM + "/#tienda"}, "shippingDetails": {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": "0" if not p["envio"] else str(D.ENVIO_TARIFA), "currency": "COP"},
                                                                          "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "CO"}, "deliveryTime": {"@type": "ShippingDeliveryTime", "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"}, "transitTime": {"@type": "QuantitativeValue", "minValue": 2, "maxValue": 5, "unitCode": "DAY"}}},
                       "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "CO", "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 5}}}
    if p["alias"]: prod["alternateName"] = p["alias"]
    pagina(f"/{p['slug']}/", f"Filtro {N} {r} para nevera: precio y envío en Colombia", f"Compra el filtro de agua {N} {r} para nevera por {cop(p['precio'])}. " + ("Envío gratis. " if not p["envio"] else "") + "Paga con Wompi o contra entrega; envío a todo Colombia.",
           cuerpo, jsonld=(prod, crumbs_ld([("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/"), (r, f"/{p['slug']}/")]), faq_ld(fq)), og="/" + p["img"], prio="0.95")
    # páginas por término de búsqueda de la referencia
    for slug_t, ti, h1, de, secs in tms:
        cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/"), (r, f"/{p['slug']}/"), (h1, f"/{p['slug']}-{slug_t}/")]
        otros = '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}-{t[0]}/">{esc(t[2])}</a></li>' for t in tms if t[0] != slug_t) + "</ul>"
        cu = (hero(f"Filtro {N} {r}", h1, esc(de)) + migas(cr) + '<section class="s"><div class="w cont">' + "".join(f"<h2>{a}</h2>{b}" for a, b in secs) + "</div></section>"
              + sec(f"Compra el filtro {N} {r}", f'<div class="dos"><div class="pcw">{tarjeta(p)}</div><div><p>El {esc(p["nombre"])} cuesta <b>{cop(p["precio"])}</b>' + (" con envío gratis." if not p["envio"] else " más envío (tarifa fija por pedido, visible antes de pagar).") + ' Pago en línea con Wompi o contra entrega.</p><p><a class="btn v" href="/' + p["slug"] + '/">Ver el producto</a></p></div></div>', cls="agua")
              + sec("Más sobre esta referencia", otros))
        pagina(f"/{p['slug']}-{slug_t}/", ti, de, cu, jsonld=(crumbs_ld(cr),), og="/" + p["img"], prio="0.7")
    # una página por referencia alternativa (alias) y por modelo de nevera
    return


for p in PROD.values(): ficha(p)

# referencias alternativas (alias) -> una página por código, sin repetir entre productos
vistos = set()
for p in PROD.values():
    for a in p["alias"]:
        s = D.slug(a)
        if s in vistos or not s: continue
        vistos.add(s)
        N, r = p["marca_n"], p["ref"]
        cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{p['marca']}/"), (a, f"/referencia/{s}/")]
        fq = [(f"¿El filtro {a} es lo mismo que el {r}?", f"Sí: {a} es otro de los códigos con los que se conoce el filtro {N} {r}. Compara con el de tu nevera antes de pagar."), (f"¿Cuánto cuesta el filtro {a}?", f"Cuesta {cop(p['precio'])}. " + ("Envío gratis." if not p["envio"] else "El envío se suma al pagar y lo ves antes de confirmar.")), ("¿Hacen envíos a toda Colombia?", "Sí, con pago en línea (Wompi) o contra entrega.")]
        cu = (hero(f"Referencia {a}", f"Filtro {a}: es el {N} {r}", f"El código <b>{esc(a)}</b> corresponde al filtro de agua {esc(N)} <b>{esc(r)}</b> para nevera. Cómprala aquí con envío a todo Colombia.") + migas(cr)
              + sec(f"Qué filtro es el {a}", f'<div class="cont"><p>{esc(a)} es una de las referencias con las que se conoce el {esc(p["nombre"])}. Aparece así en manuales, empaques y repuestos. ' + (esc(p["nota"]) if p["nota"] else "") + "</p></div>")
              + sec(f"Compra el filtro {a}", grid([p], "t3"), cls="agua") + sec("Preguntas frecuentes", faq_html(fq)))
        pagina(f"/referencia/{s}/", f"Filtro {a}: referencia del {N} {r} | Compra en Colombia", f"El filtro {a} es el {N} {r} para nevera. Precio {cop(p['precio'])}, envío a todo Colombia, pago con Wompi o contra entrega.", cu, jsonld=(crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.7")

vm = set()
for p in PROD.values():
    for mo in p["modelos"]:
        s = D.slug(mo)
        if s in vm: continue
        vm.add(s)
        N, r = p["marca_n"], p["ref"]
        cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{p['marca']}/"), (f"Nevera {mo}", f"/nevecon/{s}/")]
        fq = [(f"¿Qué filtro lleva la nevera {N} {mo}?", f"Según el catálogo del fabricante, la {mo} usa el filtro {r}. Compara la referencia de tu filtro actual por si acaso."), (f"¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador lo pida.")]
        cu = (hero(f"Nevera {N} {mo}", f"Filtro de agua para nevera {N} {mo}: {r}", f"El filtro para tu nevera {esc(N)} <b>{esc(mo)}</b> es el <b>{esc(r)}</b>. Compra con envío a todo Colombia.") + migas(cr)
              + sec(f"Filtro para la {mo}", grid([p], "t3"), cls="agua", sub="Referencia compatible según el catálogo del fabricante.")
              + sec(f"Cómo cambiar el filtro de tu nevera {N} {mo}", f'<div class="cont"><ol><li>Ubica el compartimento del filtro de tu {mo} (revisa el manual: cambia según el modelo).</li><li>Retira el filtro viejo girándolo hasta liberarlo.</li><li>Instala el {r} nuevo y gíralo hasta que quede firme.</li><li>Deja correr agua del dispensador unos minutos y reinicia el indicador de filtro.</li></ol><p>Cámbialo cada 6 meses o cuando el indicador lo pida. Si el agua sabe o huele raro, o sale con menos presión, probablemente ya toca.</p></div>')
              + sec("Antes de pagar", f'<div class="cont"><p>Compara la referencia impresa en tu filtro actual con <b>{esc(r)}</b>' + (f' (también: {esc(", ".join(p["alias"][:4]))})' if p["alias"] else "") + '. Si no coincide o tienes dudas, mándanos por WhatsApp una foto del filtro o de la etiqueta del modelo y te lo confirmamos. Enviamos a toda Colombia con pago en línea (Wompi) o contra entrega.</p></div>', cls="alt")
              + sec("Preguntas frecuentes", faq_html(fq)))
        pagina(f"/nevecon/{s}/", f"Filtro para nevera {N} {mo}: {r} | Colombia", f"Filtro de agua para nevera {N} {mo}: el {r}. Precio {cop(p['precio'])}, envío a todo Colombia, pago con Wompi o contra entrega.", cu, jsonld=(crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.7")

# ================================================================ CIUDADES =============================================================
PIEZAS = [
    "Enviamos filtros de agua para nevera a {c} por transportadora; el pedido llega con número de guía a tu correo.",
    "Si vives en {c}, puedes pedir tu filtro desde casa: lo despachamos a tu dirección y lo recibes sin salir a buscarlo.",
    "{c} está dentro de nuestra cobertura de envíos: Samsung, LG y Whirlpool, internos y externos.",
    "Pedir un filtro de agua para tu nevera en {c} es fácil: escoges la referencia, pagas y te lo enviamos.",
]
CONSEJOS = [
    "Cambia el filtro cada 6 meses; si notas el agua con sabor raro o con menos presión, hazlo antes.",
    "Deja correr agua del dispensador unos minutos después de instalar el filtro nuevo.",
    "Anota la fecha del cambio para programar el siguiente a los 6 meses.",
    "Si tu nevera tiene luz de cambio de filtro, reiníciala al instalar el nuevo.",
    "Confirma la referencia de tu filtro viejo antes de comprar el repuesto.",
]
cit_slugs = {c: D.slug(c) for c in CIUDADES}
for c in CIUDADES:
    s = cit_slugs[c]; dd = dias_de(c)
    intro = T.pick("i" + c, PIEZAS).format(c=c)
    cons = T.pick("c" + c, CONSEJOS, 3)
    fq = [(f"¿Cuánto demora el envío de un filtro de nevera a {c}?", f"A {c} suele tardar unos {dd} días hábiles después de aprobado el pago. Te enviamos el número de guía por correo y el tiempo puede variar según la transportadora."),
          (f"¿Puedo pagar contra entrega en {c}?", f"Sí, puedes elegir pago contra entrega: pagas en efectivo a la transportadora al recibir. También puedes pagar en línea con Wompi."),
          (f"¿Qué filtros venden para neveras Samsung, LG y Whirlpool en {c}?", "Filtros internos y externos para las tres marcas: HAF-CIN, HAF-QIN, Aqua-Pure Plus, LT1000P, LT700P, LT800P, LT500P, LT600P, EveryDrop 1 a 5 y los externos.")]
    cr = [("Inicio", "/"), ("Ciudades", "/ciudades/"), (c, f"/filtros-de-agua-nevera-{s}/")]
    cu = (hero(f"Envíos a {c}", f"Filtros de agua para nevera en {c}", f"{esc(intro)} Entrega estimada: <b>{dd} días hábiles</b>. Pago con Wompi o contra entrega.") + migas(cr)
          + sec(f"Compra por marca en {c}", '<div class="bm">' + "".join(f'<a href="/filtro-{m}-{s}/" style="--c:{v["color"]}"><b>{v["nombre"]}</b><span>Filtros {v["nombre"]} con envío a {esc(c)}</span><em>Ver filtros {v["nombre"]} →</em></a>' for m, v in MARCAS.items()) + "</div>")
          + sec(f"Todos los filtros disponibles en {c}", grid(TODOS), cls="alt")
          + sec(f"Cuida el agua de tu nevera en {c}", "<ul>" + "".join(f"<li>{x}</li>" for x in cons) + "</ul>", cls="agua")
          + sec(f"Preguntas de nuestros clientes en {c}", faq_html(fq)))
    pagina(f"/filtros-de-agua-nevera-{s}/", f"Filtros de agua para nevera en {c} | Samsung, LG, Whirlpool", f"Compra filtros de agua para nevera en {c}: Samsung, LG y Whirlpool. Envío en {dd} días hábiles, pago con Wompi o contra entrega.", cu, jsonld=(crumbs_ld(cr), faq_ld(fq)), prio="0.7")
    for m, v in MARCAS.items():
        N = v["nombre"]; ps = por_marca(m)
        cr2 = cr[:2] + [(f"Filtros {N} en {c}", f"/filtro-{m}-{s}/")]
        refs = ", ".join(p["ref"] for p in ps[:4])
        fq2 = [(f"¿Hacen envío de filtros {N} a {c}?", f"Sí. A {c} el pedido suele llegar en {dd} días hábiles, con número de guía por correo."), (f"¿Cuál es el precio del filtro {N} en {c}?", f"Los filtros {N} van de {cop(min(p['precio'] for p in ps))} a {cop(max(p['precio'] for p in ps))}; el precio es el mismo para todo Colombia.")]
        cu2 = (hero(f"{N} · {c}", f"Filtro de agua {N} para nevera en {c}", f"Filtros {esc(N)} para nevera con envío a {esc(c)} en {dd} días hábiles. {esc(T.pick('p' + m + c, PIEZAS).format(c=c))}") + migas(cr2)
               + sec(f"Filtros {N} disponibles para {c}", grid(ps), sub=f"Referencias: {esc(refs)}…") + sec(f"Preguntas sobre filtros {N} en {c}", faq_html(fq2), cls="alt")
               + sec("Otras marcas", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{mm}-{s}/">Filtros {vv["nombre"]} en {esc(c)}</a></li>' for mm, vv in MARCAS.items() if mm != m) + f'<li><a href="/filtros-de-agua-nevera-{s}/">Todos los filtros en {esc(c)}</a></li></ul>'))
        pagina(f"/filtro-{m}-{s}/", f"Filtro de agua {N} para nevera en {c} | Envío y pago contra entrega", f"Filtros de agua {N} para nevera en {c}: {refs}. Envío en {dd} días hábiles, pago con Wompi o contra entrega.", cu2, jsonld=(crumbs_ld(cr2), faq_ld(fq2)), prio="0.65")

# hub de ciudades
cu = (hero("Cobertura", "Enviamos filtros de agua para nevera a toda Colombia", f"Despachamos a {len(CIUDADES)} ciudades y municipios. Escoge la tuya y mira cuánto tarda en llegar.") + migas([("Inicio", "/"), ("Ciudades", "/ciudades/")])
      + sec("Escoge tu ciudad o municipio", '<ul class="chips">' + "".join(f'<li><a href="/filtros-de-agua-nevera-{cit_slugs[c]}/">{esc(c)}</a></li>' for c in CIUDADES) + "</ul>"))
pagina("/ciudades/", "Envío de filtros de agua para nevera a toda Colombia | Ciudades", f"Enviamos filtros de agua para nevera Samsung, LG y Whirlpool a {len(CIUDADES)} ciudades y municipios de Colombia. Pago con Wompi o contra entrega.", cu, actual="/ciudades/", jsonld=(crumbs_ld([("Inicio", "/"), ("Ciudades", "/ciudades/")]),), prio="0.8")

# ================================================================ GUÍAS ================================================================
for slug_g, ti, h1, de, secs in T.GUIAS:
    cr = [("Inicio", "/"), ("Guías", "/guias/"), (h1, f"/guias/{slug_g}/")]
    cu = (hero("Guía", h1, esc(de)) + migas(cr) + '<section class="s"><div class="w cont">' + "".join(f"<h2>{a}</h2>{b}" for a, b in secs) + "</div></section>"
          + sec("Encuentra tu filtro", grid(TODOS[:4]), cls="agua"))
    pagina(f"/guias/{slug_g}/", ti, de, cu, jsonld=(crumbs_ld(cr), {"@context": "https://schema.org", "@type": "Article", "headline": h1, "inLanguage": "es-CO", "author": {"@type": "Organization", "name": "Filtros de Agua Nevera"}, "mainEntityOfPage": DOM + f"/guias/{slug_g}/"}), prio="0.6")
cu = (hero("Guías", "Guías para cuidar el agua y el filtro de tu nevera", "Respuestas claras para escoger, cambiar y cuidar el filtro de tu nevera.") + migas([("Inicio", "/"), ("Guías", "/guias/")])
      + sec("Todas las guías", "<ul>" + "".join(f'<li><a href="/guias/{g[0]}/">{esc(g[2])}</a> — {esc(g[3])}</li>' for g in T.GUIAS) + "</ul>"))
pagina("/guias/", "Guías del filtro de agua de la nevera | Filtros de Agua Nevera", "Guías para escoger, cambiar y cuidar el filtro de agua de tu nevera Samsung, LG o Whirlpool: referencias, cada cuánto cambiarlo y qué hacer si el agua sabe mal.", cu, actual="/guias/", jsonld=(crumbs_ld([("Inicio", "/"), ("Guías", "/guias/")]),), prio="0.6")

# quiénes somos
cu = (hero("Quiénes somos", "Filtros de Agua Nevera", "Tienda en línea de filtros de agua para neveras en Colombia.") + migas([("Inicio", "/"), ("Quiénes somos", "/quienes-somos/")])
      + '<section class="s"><div class="w cont"><h2>Qué hacemos</h2><p>Vendemos filtros de agua nuevos, internos y externos, para neveras y nevecones Samsung, LG y Whirlpool, con envío a todo Colombia. Te ayudamos a identificar la referencia correcta antes de que pagues.</p><h2>Cómo trabajamos</h2><ul><li>Pago en línea con Wompi o contra entrega.</li><li>Envío por transportadora con número de guía.</li><li>Garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto.</li></ul><h2>Marcas</h2><p>Somos un comercio independiente. Samsung, LG y Whirlpool son marcas registradas de sus dueños; las mencionamos solo para indicar la compatibilidad de los filtros. No somos su canal oficial.</p></div></section>')
pagina("/quienes-somos/", "Quiénes somos | Filtros de Agua Nevera Colombia", "Somos una tienda en línea de filtros de agua para neveras Samsung, LG y Whirlpool con envío a todo Colombia, pago con Wompi y contra entrega.", cu, prio="0.4")

# 404
w("404.html", '<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página no encontrada | Filtros de Agua Nevera</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/fa.css"></head><body><main class="w" style="padding:60px 0"><h1>No encontramos esa página</h1><p>Busca tu filtro en la <a href="/">tienda</a> o escríbenos por <a href="https://wa.me/' + D.WA + '">WhatsApp</a>.</p></main></body></html>')

# ================================================================ archivos de apoyo ====================================================
shutil.copy(AQUI / "fa.css", OUT / "fa.css")
# búsqueda en el navegador
idx = []
for p in PROD.values():
    idx.append({"t": p["nombre"], "u": f"/{p['slug']}/", "k": " ".join([p["ref"]] + p["alias"] + p["modelos"] + [p["marca_n"]]).lower(), "p": p["precio"]})
for c in CIUDADES: idx.append({"t": f"Filtros para nevera en {c}", "u": f"/filtros-de-agua-nevera-{cit_slugs[c]}/", "k": c.lower(), "p": 0})
w("fa-buscar.json", json.dumps(idx, ensure_ascii=False, separators=(",", ":")))
w("fa.js", r"""(()=>{"use strict";
const q=document.getElementById("q"),res=document.getElementById("res");let D=null;
const norm=s=>s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]+/g," ").trim();
async function cargar(){if(D)return D;try{D=await (await fetch("/fa-buscar.json")).json();D.forEach(x=>x.n=norm(x.k+" "+x.t))}catch{D=[]}return D}
if(q){q.addEventListener("focus",cargar);q.addEventListener("input",async()=>{const v=norm(q.value);if(v.length<2){res.hidden=true;return}await cargar();
const t=v.split(" "),r=D.filter(x=>t.every(w=>x.n.includes(w))).sort((a,b)=>(!b.p)-(!a.p)||0).slice(0,8);
res.innerHTML=r.length?r.map(x=>`<a href="${x.u}"><span>${x.t}</span><small>${x.p?"$"+x.p.toLocaleString("es-CO"):""}</small></a>`).join(""):`<a href="https://wa.me/573054796329?text=Hola%2C%20busco%20el%20filtro%20${encodeURIComponent(q.value)}"><span>No lo encuentro: escríbenos por WhatsApp</span></a>`;res.hidden=false});
document.addEventListener("click",e=>{if(!e.target.closest(".bus"))res.hidden=true});
const u=new URLSearchParams(location.search).get("q");if(u){q.value=u;q.dispatchEvent(new Event("input"))}}
window.dataLayer=window.dataLayer||[];
document.addEventListener("click",e=>{const a=e.target.closest('a[href*="wa.me/"]');if(a)dataLayer.push({event:"whatsapp",pagina:location.pathname})},true);
})();""")
w("img/favicon.svg", GOTA.replace('<svg viewBox', '<svg xmlns="http://www.w3.org/2000/svg" viewBox'))
# imagen para compartir (1200x630)
og = Image.new("RGB", (1200, 630), (6, 43, 53))
x = 80
for p in [PROD["sam-cin-o"], PROD["lg-1000-o"], PROD["wp-1-o"]]:
    im = Image.open(OUT / p["img_s"]).convert("RGB"); im.thumbnail((300, 470)); og.paste(im, (x + 620 - 80 if False else 560 + (x - 80) // 1, 80)); x += 200
og.save(OUT / "img" / "og.jpg", quality=88)

# sitemap, robots, llms
hoy = __import__("datetime").date.today().isoformat()
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{hoy}</lastmod><priority>{pr}</priority></url>\n" for u, pr in PAGS) + "</urlset>\n")
w("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin.php\nDisallow: /carrito.php\nDisallow: /gracias.php\nSitemap: {DOM}/sitemap.xml\n")
w("llms.txt", f"# Filtros de Agua Nevera\n> Tienda en línea de filtros de agua para neveras y nevecones Samsung, LG y Whirlpool en Colombia. Envío a todo el país, pago con Wompi o contra entrega.\n\n## Productos\n" + "".join(f"- [{p['nombre']}]({DOM}/{p['slug']}/): {cop(p['precio'])}\n" for p in PROD.values()) + f"\n## Marcas\n" + "".join(f"- [Filtros {v['nombre']}]({DOM}/filtros-{m}/)\n" for m, v in MARCAS.items()) + f"\n## Ayuda\n- [Ciudades]({DOM}/ciudades/)\n- [Guías]({DOM}/guias/)\n")
w(".htaccess", "ErrorDocument 404 /404.html\nOptions -Indexes\nDirectoryIndex index.html index.php\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml\n</IfModule>\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp \"access plus 1 year\"\nExpiresByType text/css \"access plus 1 month\"\nExpiresByType application/javascript \"access plus 1 month\"\n</IfModule>\n")


# ================================================================ SERVIDOR: pedidos, Wompi (llaves), correo y carrito ===================
BASE = AQUI / "base"
for f in BASE.rglob("*"):
    if f.is_file() and f.name != "partes.php":
        d = OUT / f.relative_to(BASE); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, d)
lib = (OUT / "api" / "lib.php").read_text(encoding="utf-8").replace("'82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", "''").replace("w-s2eiVewLzOHFjK7HAR9UUeqFoNMS14k_Gfrqt_ND4", GSC or "")
(OUT / "api" / "lib.php").write_text(lib, encoding="utf-8")
cfgs = (OUT / "api" / "config.sample.php").read_text(encoding="utf-8")
for a, b in (("https://filtrodeaguasamsung.com", DOM), ("Filtro de Agua Samsung Colombia", "Filtros de Agua Nevera"), ("pedidos@filtrosaguanevecones.com", "pedidos@filtrosdeaguanevera.com"),
             ("'google_verificacion' => '82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", f"'google_verificacion' => '{GSC}'"), ("'gtm' => 'GTM-5WSNHV66'", "'gtm' => ''"), ("'whatsapp' => '3054796329'", f"'whatsapp' => '{D.WA[2:]}'"),
             ("'telefono'  => '305 479 6329'", f"'telefono'  => '{D.TEL}'"),
             ("    // Clave para la tarea programada", f"    // Envío: tarifa fija por pedido (COP) para los productos que cobran envío (el LG LT1000P va con envío gratis). Cámbiala aquí.\n    'envio_tarifa' => {D.ENVIO_TARIFA},\n\n    // Clave para la tarea programada")):
    assert a in cfgs, a
    cfgs = cfgs.replace(a, b)
(OUT / "api" / "config.sample.php").write_text(cfgs, encoding="utf-8")
pr = {}
for pid, p in PROD.items():
    pr[pid] = {"nombre": p["nombre"], "ref": p["ref"], "marca": p["marca_n"], "precio": p["precio"], "pack": p["pack"], "slug": p["slug"], "alias": p["alias"], "modelos": p["modelos"], "nota": p["nota"],
               "link_pago": "", "ubic": p["ubic"], "url": p["slug"] + "/", "img": p["img"], "envio": p["envio"]}
cat = {"fecha": hoy, "ciudades": CIUDADES + ["Otro municipio"], "dias": DIAS, "rutas_ciudad": [], "marcas": [], "paginas": [], "guias": [], "compat": [], "blog": [], "productos": pr}
(OUT / "api" / "catalogo.php").write_text("<?php\n// Generado por fa_build.py: no lo edites a mano.\nreturn json_decode(<<<'JSON'\n" + json.dumps(cat, ensure_ascii=False) + "\nJSON, true);\n", encoding="utf-8")
(OUT / "data").mkdir(exist_ok=True)
(OUT / "data" / ".htaccess").write_text("Require all denied\n")
(OUT / "api" / ".htaccess").write_text('<FilesMatch "^(config|config\\.sample|lib|catalogo|sitio)\\.php$">\nRequire all denied\n</FilesMatch>\n')
# recolorear las hojas del carrito al tema de esta tienda (teal + ámbar)
MAPA = {"#1428A0": "#0b7a86", "#1428a0": "#0b7a86", "#2F5FE0": "#0b7a86", "#0f1f80": "#07535c", "#0A1628": "#062b35", "#DCE3F2": "#cfe6e4", "#4A5A72": "#5d7882", "#F2F5FC": "#f4fbfa", "#E7ECFB": "#e9faf7",
        "#8fb0ff": "#27d3c3", "#0b1f6b": "#062b35", "#1a5cff": "#0b7a86", "#38d6ff": "#27d3c3"}
for fcss in ("estilo.css", "pasarela.css"):
    t = (OUT / fcss).read_text(encoding="utf-8")
    for k, v in MAPA.items(): t = t.replace(k, v)
    (OUT / fcss).write_text(t, encoding="utf-8")
# estilos de las páginas de compra: mismas variables que la tienda
(OUT / "fa.css").write_text((AQUI / "fa.css").read_text(encoding="utf-8") + """
/* Páginas de compra (carrito, gracias): el mismo tema */
:root{--accent:var(--teal);--accent-ink:#fff;--accent-soft:var(--mint);--deep:var(--ink);--glow:var(--aqua);--muted:var(--mute);--panel:#fff;--bg:var(--paper)}
main.wrap{max-width:980px;margin:0 auto;padding:18px 16px 40px}
.btn,.btn-online,.btn-wompi,.btn-order{background:var(--cta)!important;color:var(--cta-ink)!important;border:0!important;border-radius:999px!important;font-weight:800}
""", encoding="utf-8")
# partes.php: la misma cabecera y pie de la tienda en carrito, gracias y legales
head, foot = cabeza_html(), pie_html_()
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
        . '<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">'
        . '""" + FUENTES.replace("'", "\\'") + """'
        . '<link rel="stylesheet" href="/estilo.css"><link rel="stylesheet" href="/pasarela.css"><link rel="stylesheet" href="/fa.css"><script src="/fa.js" defer></script><script src="/carrito.js" defer></script>'
        . verificacion_html() . analytics_html() . $extra . '</head><body>' . gtm_body_html()
        . <<<'AQH'
""" + head + """
AQH
        . '<main class="wrap">';
}
function pie_html(): string
{
    return '</main>' . <<<'AQF'
""" + foot + """
AQF
        . '</body></html>';
}
function pie(): void { echo pie_html(); }
""", encoding="utf-8")

print(len(PAGS), "páginas indexables;", len(list(OUT.rglob("*.html"))), "archivos html")
