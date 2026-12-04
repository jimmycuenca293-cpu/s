#!/usr/bin/env python3
"""Genera tufiltronevecon.com: tienda online de filtros de agua para nevecones Samsung, LG y Whirlpool en Colombia.
Uso:  TN_GSC=<token> python3 tn_build.py <carpeta_de_salida>      (queda lista para subir a public_html; incluye api/config.php sin llaves)"""
import datetime
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tn_data as D
import tn_texto as T

AQUI = D.AQUI
FA = AQUI.parent / "fa"
OUT = pathlib.Path(sys.argv[1])
GSC = os.environ.get("TN_GSC", "zompXbR4626X0_zcHGNK2mHv5LNvGGk_9pdBILHaxS8")
DOM = D.DOM
PROD = D.cargar_productos()
CIUDADES, DIAS_TOP = D.cargar_ciudades()
MUN = D.cargar_municipios()
DIAS = {m["label"]: m["dias"] for m in MUN}
DEPS = list(dict.fromkeys(m["d"] for m in MUN))
MUN_DEP = {d: [m for m in MUN if m["d"] == d] for d in DEPS}
MARCAS = D.MARCAS
COLOR = {"samsung": "#17307f", "lg": "#a50034", "whirlpool": "#8a5a00"}
esc = lambda s: html.escape(str(s), quote=True)
cop = T.cop
PAGS = []
HOY = datetime.date.today().isoformat()
TELH, WA, NOM = D.TEL, D.WA, D.NOMBRE
slug = D.slug

shutil.rmtree(OUT, ignore_errors=True)
(OUT / "img").mkdir(parents=True)


def w(rel, txt):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8")


# ================================================================ imágenes ====================================================================
def lienzo(src, destino, alto):
    im = Image.open(src).convert("RGB")
    k = alto / im.height
    if k < 1: im = im.resize((max(1, round(im.width * k)), alto), Image.LANCZOS)
    w_, h_ = im.size
    ancho = max(w_, round(h_ * 0.95))
    c = Image.new("RGB", (ancho, h_), (255, 255, 255)); c.paste(im, ((ancho - w_) // 2, 0))
    c = c.filter(ImageFilter.UnsharpMask(radius=1.0, percent=55, threshold=2))
    c.save(destino, "WEBP", quality=88, method=6)
    return c.size


TAM = {}
for pid, p in PROD.items():
    src = pathlib.Path(p["fuente"] + ".webp")
    TAM[pid] = lienzo(src, OUT / p["img"], 900)
    lienzo(src, OUT / p["img_s"], 460)

# ================================================================ piezas compartidas ==========================================================
LOGO = ('<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="15" fill="#0a58ca"/><path d="M24 8c6.500 8.200 10 12.600 10 17.500a10 10 0 0 1-20 0C14 20.600 17.500 16.200 24 8z" fill="#fff"/>'
        '<path d="M19.500 27.500a4.800 4.800 0 0 0 4.500 4.800" stroke="#0a58ca" stroke-width="2.600" fill="none" stroke-linecap="round"/><circle cx="35" cy="12" r="4.500" fill="#ffc72c"/></svg>')
I = {
    "cart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="20" r="1.500"/><circle cx="18" cy="20" r="1.500"/><path d="M2 3h3l2.600 12.500a1 1 0 0 0 1 .8h8.900a1 1 0 0 0 1-.8L20 8H6"/></svg>',
    "pago": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="3"/><path d="M2 10h20M6 15h4"/></svg>',
    "camion": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6h12v10H2zM14 9h4l4 4v3h-8"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    "escudo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z"/><path d="m8.500 12 2.500 2.500 4.500-5"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.800 7L3 21l2-5.200A8 8 0 1 1 21 12z"/><path d="M8.500 10h7M8.500 13.500h4"/></svg>',
    "ok": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m7.500 12.500 3 3 6-7"/></svg>',
    "casa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>',
    "lupa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.500-3.500"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.200 7-11a7 7 0 0 0-14 0c0 4.800 7 11 7 11z"/><circle cx="12" cy="10" r="2.500"/></svg>',
}
MENU = [("/filtros-samsung/", "Samsung"), ("/filtros-lg/", "LG"), ("/filtros-whirlpool/", "Whirlpool"), ("/filtros-externos/", "Externos"), ("/nevecon/", "Por modelo"), ("/ciudades/", "Cobertura"), ("/guias/", "Guías")]


POSTER = {"samsung": ("#1428a0", "#fff"), "lg": ("#c4003c", "#fff"), "whirlpool": ("#ffb400", "#111")}


def cabeza_html(actual=""):
    nav = "".join(f'<a href="{u}"{" class=on" if u == actual else ""}>{t}</a>' for u, t in MENU)
    mega = ('<div class="mega"><button type="button" aria-haspopup="true">☰ Todas las categorías</button><div class="mp">'
            '<div><b>Por marca</b>' + "".join(f'<a href="/filtros-{m}/">Filtros {v["nombre"]}</a>' for m, v in MARCAS.items()) + '</div>'
            '<div><b>Por tipo</b><a href="/filtros-internos/">Filtros internos</a><a href="/filtros-externos/">Filtros externos</a><a href="/comparar-filtros/">Comparar filtros</a></div>'
            '<div><b>Ayuda</b><a href="/nevecon/">Buscar por modelo</a><a href="/referencias/">Glosario de códigos</a><a href="/guias/">Guías</a><a href="/preguntas-frecuentes/">Preguntas frecuentes</a></div></div></div>')
    return (f'<div class="rb"><div class="w"><span>Envío gratis a toda Colombia · Pagas en línea o al recibir</span><span><a href="/envios-y-entregas/">Envíos</a><a href="/como-comprar/">Cómo comprar</a><a href="/contacto/">Contacto</a><a href="https://wa.me/{WA}">WhatsApp {TELH}</a></span></div></div>'
            f'<header class="nb"><div class="w hr"><button class="burger" type="button" aria-label="Abrir menú" id="bg">☰</button>'
            f'<a class="lg" href="/" aria-label="Tu Filtro Nevecón, inicio">{LOGO}<b>tu filtro <em>nevecón</em></b></a>'
            f'<form class="bus" role="search" id="bf"><label class="sr" for="q">Buscar filtro</label><input id="q" type="search" placeholder="Busca por código, modelo o marca" autocomplete="off"><button type="submit" aria-label="Buscar">🔍</button><div class="res" id="res" hidden></div></form>'
            f'<button class="envia" type="button" data-pick aria-label="Elegir ciudad de envío"><span><small>Enviar a</small><b data-city>Elige tu ciudad</b></span></button>'
            f'<a class="tel" href="tel:+{WA}"><small>Línea de atención</small>{TELH}</a>'
            f'<a class="cart" href="/carrito.php" aria-label="Ver carrito">{I["cart"]}<span>Carrito</span><i data-cart-n hidden>0</i></a></div>'
            f'<nav class="cn" id="nv" aria-label="Principal"><div class="w">{mega}{nav}<a class="gr" href="/ciudades/">Envíos a todo el país</a></div></nav></header>'
            '<div class="pk" id="pk" hidden role="dialog" aria-modal="true" aria-label="Elige tu ciudad"><div class="pb"><button class="x" id="pkx" type="button" aria-label="Cerrar">✕</button><h2>¿A dónde enviamos tu filtro?</h2>'
            '<button class="btn" id="pgeo" type="button">📍 Usar mi ubicación</button><p class="pn">Tu ubicación solo se usa en tu navegador para sugerirte la ciudad más cercana: no se envía ni se guarda en ningún servidor.</p><div id="pmsg" hidden></div>'
            '<label class="sr" for="psq">Buscar ciudad o municipio</label><input id="psq" type="search" placeholder="O escribe tu ciudad o municipio" autocomplete="off"><ul id="pl"></ul></div></div>')


def pie_html_():
    mar = "".join(f'<a href="/filtros-{m}/">Filtros {v["nombre"]}</a>' for m, v in MARCAS.items())
    return (f'<footer class="ft"><div class="w big" aria-hidden="true">tu filtro nevecón</div>'
            f'<div class="w cols"><div><div class="fh4">Tu Filtro Nevecón</div><p>Filtros de agua nuevos para nevecones y neveras Samsung, LG y Whirlpool, con envío gratis a todo Colombia.</p><a class="tel" href="tel:+{WA}">{TELH}</a>'
            f'<small>Comercio independiente. Samsung, LG y Whirlpool son marcas registradas de sus dueños y se nombran solo para indicar compatibilidad. No somos su canal oficial.</small></div>'
            f'<div><div class="fh4">Comprar</div>{mar}<a href="/filtros-internos/">Filtros internos</a><a href="/filtros-externos/">Filtros externos</a><a href="/comparar-filtros/">Comparar filtros</a><a href="/nevecon/">Buscar por modelo</a>' + "".join(f'<a href="/filtros-{m}/precios/">Precios {v["nombre"]}</a><a href="/filtros-{m}/codigos/">Códigos {v["nombre"]}</a>' for m, v in MARCAS.items()) + '</div>'
            f'<div><div class="fh4">Ayuda</div><a href="/como-comprar/">Cómo comprar</a><a href="/envios-y-entregas/">Envíos y entregas</a><a href="/preguntas-frecuentes/">Preguntas frecuentes</a><a href="/guias/">Guías</a><a href="/ciudades/">Cobertura por ciudad</a><a href="/contacto/">Contacto</a></div>'
            f'<div><div class="fh4">Legal</div><a href="/terminos.php">Términos y condiciones</a><a href="/garantia-y-retracto.php">Garantía y retracto</a><a href="/privacidad.php">Privacidad</a><a href="/quienes-somos/">Quiénes somos</a></div></div>'
            f'<div class="copy">© {datetime.date.today().year} tufiltronevecon.com · Pagos con Wompi · Hecho en Colombia</div></footer>'
            f'<a class="wa" href="https://wa.me/{WA}?text=Hola%2C%20necesito%20ayuda%20para%20escoger%20el%20filtro%20de%20mi%20nevec%C3%B3n" rel="noopener" aria-label="Escribir por WhatsApp">💬 WhatsApp</a>'
            f'<nav class="tab" aria-label="Atajos"><a href="/">{I["casa"]}Inicio</a><button type="button" data-buscar>{I["lupa"]}Buscar</button><button type="button" data-pick>{I["pin"]}Ciudad</button><a href="/carrito.php">{I["cart"]}Carrito<i data-cart-n hidden>0</i></a></nav>')


FUENTES = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Manrope:wght@600;700;800&display=swap">'
CSSV = hashlib.md5((AQUI / "tn.css").read_bytes()).hexdigest()[:8]


def ld(*xs):
    return "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in xs)


def crumbs_ld(cr):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(cr)]}


def faq_ld(fq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in fq]}


def faq_html(fq):
    return '<div class="faqs">' + "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in fq) + "</div>"


def recorta(t, n):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= n: return t
    c = t[:n].rsplit(" ", 1)[0].rstrip(" ,;:-|")
    return re.sub(r"(\s+(?:de|en|y|a|la|el|los|las|con|para|del|que|o|u|al))+$", "", c)


def pagina(ruta, title, desc, cuerpo, actual="", jsonld=(), og=None, prio="0.6", noidx=False, barra="", precarga=""):
    title = recorta(title, 66); desc = recorta(desc, 158)
    og = og or "/img/og.jpg"
    gsc = f'<meta name="google-site-verification" content="{GSC}">' if GSC else ""
    t = (f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
         f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{gsc}'
         + ('<meta name="robots" content="noindex,nofollow">' if noidx else f'<link rel="canonical" href="{DOM}{ruta}"><link rel="alternate" hreflang="es-CO" href="{DOM}{ruta}"><link rel="alternate" hreflang="x-default" href="{DOM}{ruta}"><meta name="robots" content="index,follow,max-image-preview:large">')
         + f'<meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="{NOM}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{DOM}{ruta}"><meta property="og:image" content="{DOM}{og}"><meta property="og:image:alt" content="{esc(title)}"><meta name="twitter:card" content="summary_large_image">'
         f'<meta name="theme-color" content="#0a2540"><link rel="icon" href="/img/favicon.svg" type="image/svg+xml">{FUENTES}{precarga}<link rel="stylesheet" href="/tn.css?v={CSSV}">{ld(*jsonld)}<script src="/carrito.js" defer></script><script src="/tn.js" defer></script></head>'
         f'<body{" class=has-barra" if barra else ""}>{cabeza_html(actual)}<main>{cuerpo}</main>{barra}{pie_html_()}</body></html>')
    w(ruta.strip("/") + "/index.html" if ruta != "/" else "index.html", t)
    if not noidx: PAGS.append((ruta, prio))


def migas(cr):
    return '<nav class="bc w" aria-label="Ruta">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' if i < len(cr) - 1 else esc(n) for i, (n, u) in enumerate(cr)) + "</nav>"


def encab(cr, kick, h1, lead=""):
    return migas(cr) + f'<div class="ph"><div class="w"><span class="k">{esc(kick)}</span><h1>{esc(h1)}</h1>' + (f"<p>{lead}</p>" if lead else "") + "</div></div>"


def compat_txt(p):
    if p["modelos"]: return "Para " + ", ".join(p["modelos"][:3]) + (f" y {len(p['modelos']) - 3} más" if len(p["modelos"]) > 3 else "")
    return "Para " + MARCAS[p["marca"]]["equipos"].split(",")[0]


def tarjeta(p):
    c = COLOR[p["marca"]]; ext = p["ubic"] == "externo"
    return (f'<article class="pc" data-m="{p["marca"]}" data-u="{p["ubic"]}" data-e="1" data-p="{p["precio"]}" data-n="{esc(p["nombre"])}">'
            f'<a class="pi" href="/{p["slug"]}/"><img src="/{p["img_s"]}" alt="Filtro de agua {esc(p["marca_n"])} {esc(p["ref"])} para nevera ({"externo" if ext else "interno"})" width="{TAM[p["pid"]][0] * 460 // TAM[p["pid"]][1]}" height="460" loading="lazy"></a>'
            f'<div class="b"><span class="m" style="color:{c}">{esc(p["marca_n"])} · {"Externo" if ext else "Interno"}</span><div class="ct"><a href="/{p["slug"]}/">{esc(p["nombre"])}</a></div><span class="ref">Ref. {esc(p["ref"])}</span>'
            f'<p class="cp">{esc(compat_txt(p))}</p><div class="pr">{cop(p["precio"])} <small>COP</small></div><span class="tag">Envío gratis</span><button class="btn" type="button" data-add="{p["pid"]}">Agregar al carrito</button></div></article>')


def grid(ps, cls=""):
    return f'<div class="grid {cls}" data-grid>' + "".join(tarjeta(p) for p in ps) + "</div>"


def fila(ps):
    return '<div class="fila">' + "".join(tarjeta(p) for p in ps) + "</div>"


def sc(h2, cuerpo, id_="", alt=False):
    return f'<section class="sc{" alt" if alt else ""}"' + (f' id="{id_}"' if id_ else "") + f'><h2>{h2}</h2>{cuerpo}</section>'


def sec(h2, cuerpo, sub="", ver=None, id_=""):
    return (f'<section class="sec w"' + (f' id="{id_}"' if id_ else "") + f'><div class="sh"><div><h2>{h2}</h2>' + (f"<p>{sub}</p>" if sub else "") + "</div>" + (f'<a class="mas" href="{ver[0]}">{ver[1]} →</a>' if ver else "") + f"</div>{cuerpo}</section>")


def lista(ps, extra_html=""):
    ms = [(m, v["nombre"]) for m, v in MARCAS.items() if any(p["marca"] == m for p in ps)]
    fl = ('<aside class="fl" id="fl"><div class="fh">Marca</div>' + "".join(f'<label><input type="checkbox" data-f="m" value="{m}"> {n} <small>{sum(1 for p in ps if p["marca"] == m)}</small></label>' for m, n in ms)
          + '<div class="fh">Tipo</div><label><input type="checkbox" data-f="u" value="interno"> Interno <small>' + str(sum(1 for p in ps if p["ubic"] != "externo")) + '</small></label>'
          '<label><input type="checkbox" data-f="u" value="externo"> Externo <small>' + str(sum(1 for p in ps if p["ubic"] == "externo")) + '</small></label>'
          '<div class="fh">Precio (COP)</div><div class="rg"><input type="number" inputmode="numeric" placeholder="Mín." data-r="min" min="0" aria-label="Precio mínimo"><input type="number" inputmode="numeric" placeholder="Máx." data-r="max" min="0" aria-label="Precio máximo"></div>'
          '<p style="font-size:.84rem;margin:14px 0 0;color:var(--ink2)">Envío gratis en todos los filtros.</p><button class="btn o s" type="button" id="fx" style="margin-top:12px">Limpiar filtros</button></aside>')
    herr = (f'<div class="tools"><button class="btn o s fb" type="button" id="fb">Filtrar</button><span><b id="cn">{len(ps)}</b> {"filtro" if len(ps) == 1 else "filtros"}</span><label>Ordenar <select id="ord"><option value="">Recomendados</option><option value="pa">Menor precio</option><option value="pd">Mayor precio</option><option value="na">Nombre A–Z</option></select></label></div>')
    return f'<div class="w lay">{fl}<div>{herr}{grid(ps)}<p class="vacio" id="nv0" hidden>Ningún filtro coincide. <a href="#" id="fx2">Quitar filtros</a> o <a href="https://wa.me/{WA}">escríbenos</a> y te ayudamos.</p></div></div>' + (f'<div class="w">{extra_html}</div>' if extra_html else "")


def doc(cr, kick, h1, lead, secs, aside_p=None, otros="", rel_titulo="Sigue leyendo"):
    art = "".join(f"<h2>{a}</h2>{b}" for a, b in secs)
    side = ""
    if aside_p is not None: side += f'<div class="pan"><h3>El filtro de esta página</h3>{tarjeta(aside_p)}</div>'
    if otros: side += f'<div class="pan"><h3>{rel_titulo}</h3>{otros}</div>'
    side += f'<div class="pan"><h3>¿Dudas con tu referencia?</h3><p style="margin:0 0 12px;font-size:.92rem">Envíanos una foto del filtro usado o de la etiqueta del modelo y te confirmamos el correcto antes de que pagues.</p><a class="btn g s" href="https://wa.me/{WA}">WhatsApp {TELH}</a></div>'
    return encab(cr, kick, h1, lead) + f'<div class="w doc"><article>{art}</article><aside>{side}</aside></div>'


def dias_de(c):
    d = DIAS.get(c)
    return f"{d} a {d + 2}" if d else "2 a 4"


def por_marca(m): return [p for p in PROD.values() if p["marca"] == m]


SUBS = [("cambiar-filtro", "Cómo cambiar el filtro"), ("codigos", "Códigos y equivalencias"), ("precios", "Precios de filtros"), ("modelos", "Modelos de nevecón"), ("internos", "Filtros internos"), ("externos", "Filtros externos"), ("envios", "Envíos de filtros"), ("preguntas", "Preguntas sobre filtros")]
SUBS_OK = {m: {"cambiar-filtro", "codigos", "precios", "internos", "externos", "envios", "preguntas"} | ({"modelos"} if any(p["modelos"] for p in por_marca(m)) else set()) for m in MARCAS}
UBICA = {"samsung": "En muchos nevecones Samsung el filtro HAF-CIN va en la parte superior interior del compartimento fresco o junto al ducto de aire; otros modelos lo llevan en la base. ",
         "lg": "En muchos nevecones LG el filtro de la serie LT va en el techo del compartimento fresco o en la esquina superior derecha, y se libera girándolo. ",
         "whirlpool": "En muchos nevecones Whirlpool el filtro EveryDrop va en la esquina superior derecha del compartimento fresco o en la rejilla de la base, y se libera girándolo. "}




INTERNOS = [p for p in PROD.values() if p["ubic"] != "externo"]
EXTERNOS = [p for p in PROD.values() if p["ubic"] == "externo"]
TODOS = list(PROD.values())
P_MIN = min(p["precio"] for p in TODOS)
N_MODELOS = len({m for p in TODOS for m in p["modelos"]})
NMUN = f"{len(MUN):,}".replace(",", ".")

STRIP = (f'<div class="w"><div class="strip"><div>{I["camion"]}<span><b>Envío gratis</b>a todo Colombia</span></div><div>{I["pago"]}<span><b>Paga como quieras</b>Wompi o contra entrega</span></div>'
         f'<div>{I["escudo"]}<span><b>Garantía legal</b>y 5 días de retracto</span></div><div>{I["chat"]}<span><b>Te asesoramos</b>por WhatsApp {TELH}</span></div></div></div>')


def confianza():
    it = [("escudo", "Verificamos la referencia contigo", "Si no estás seguro, envía una foto del filtro usado o de la etiqueta del modelo: te lo confirmamos antes de despachar."),
          ("pago", "Pago protegido por Wompi", "Tarjeta, PSE, Nequi o Bancolombia en la pasarela de Wompi. Esta tienda no guarda los datos de tu tarjeta."),
          ("ok", "Tú eliges cómo pagar", "En el último paso decides entre pagar en línea o pagar en efectivo cuando recibas."),
          ("camion", "Seguimiento de tu pedido", "Despachamos por transportadora y te mandamos la guía al correo."),
          ("chat", f"Personas, no bots: {TELH}", "Llama o escribe por WhatsApp para resolver dudas de referencias, envíos y pagos."),
          ("escudo", "Garantía y retracto por ley", "Garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto con el filtro sin instalar y en su empaque.")]
    return sc("Compra con tranquilidad", '<div class="gar">' + "".join(f'<div>{I[i]}<b>{esc(t)}</b><p>{esc(d)}</p></div>' for i, t, d in it) + '</div><p class="nota-c"><a href="/como-comprar/">Cómo comprar</a> · <a href="/envios-y-entregas/">Envíos y entregas</a> · <a href="/garantia-y-retracto.php">Garantía y retracto</a> · <a href="/contacto/">Contacto</a></p>', alt=True)


# ================================================================ INICIO =====================================================================
FQ = [
    ("¿Cómo sé qué filtro necesita mi nevecón?", "Hay tres caminos: leer el código impreso en el filtro usado (DA29-00020B en Samsung, LT1000P en LG, EDR1RXD1 en Whirlpool), buscar el modelo en la etiqueta interior de la nevera y mirarlo en nuestra lista de modelos, o enviarnos una foto por WhatsApp."),
    ("¿Cuánto cuesta un filtro de agua para nevera aquí?", f"Samsung internos {cop(D.P_SAMSUNG_INT)}, LG LT1000P {cop(D.P_LG_LT1000P)}, otros LG internos {cop(D.P_LG_OTROS)}, Whirlpool EveryDrop {cop(D.P_WHIRLPOOL)} y externos {cop(D.P_EXTERNO)}. El envío a todo Colombia es gratis."),
    ("¿El envío tiene costo?", "No. El envío es gratis en todos los productos y a todos los municipios que cubrimos."),
    ("¿Cuánto demora en llegar?", "En ciudades principales suele ser de 2 a 4 días hábiles después de aprobar el pago; a municipios más lejanos puede tardar un poco más. Te enviamos la guía por correo."),
    ("¿Puedo pagar al recibir?", "Sí. En el último paso de la compra eliges entre pagar en línea con Wompi (tarjeta, PSE, Nequi o Bancolombia) o pagar en efectivo a la transportadora."),
    ("¿Cada cuánto se cambia el filtro?", "Cada 6 meses o cuando la luz de tu nevera lo indique. Si el agua sabe distinto, huele raro o sale con poca fuerza, probablemente ya es hora."),
    ("¿Hay filtros internos y externos?", "Sí, para las tres marcas. El interno va dentro de la nevera; el externo se conecta a la manguera del agua."),
    ("¿Son filtros nuevos y tienen garantía?", "Son nuevos y llegan en su empaque. Aplica la garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto con el filtro sin instalar. Somos un comercio independiente: las marcas Samsung, LG y Whirlpool se nombran solo para indicar compatibilidad."),
]
finder_js = "<script>window.FA_F=" + json.dumps({m: [{"n": f'{p["ref"]} · {"externo" if p["ubic"] == "externo" else "interno"}' + (f' ({", ".join(p["modelos"][:2])})' if p["modelos"] else ""), "u": f'/{p["slug"]}/'} for p in por_marca(m)] for m in MARCAS}, ensure_ascii=False) + "</script>"
POSTER = {"samsung": ("#1428a0", "#fff", "#2f5fe0"), "lg": ("#a50034", "#fff", "#e0334c"), "whirlpool": ("#8a5a00", "#fff", "#d99a1d")}


def _slide(m, h, txt, p0, k):
    c1, c2 = POSTER[m][0], POSTER[m][2]
    ld_ = 'fetchpriority="high"' if m == "samsung" else 'loading="lazy"'
    return (f'<a class="sl" href="/filtros-{m}/" style="--c1:{c1};--c2:{c2}"><div class="x"><em>{k}</em><h2>{h}</h2><p>{txt}</p><span class="btn">Ver filtros {MARCAS[m]["nombre"]}</span></div>'
            f'<span class="im"><img src="/{p0["img_s"]}" alt="Filtro {esc(p0["marca_n"])} {esc(p0["ref"])}" width="210" height="210" {ld_}></span></a>')


def _desde(m): return cop(min(p["precio"] for p in por_marca(m)))


cats_panel = ('<aside class="cpanel" aria-label="Categorías"><h2>Categorías</h2>' + "".join(f'<a href="/filtros-{m}/"><i>●</i>Filtros {v["nombre"]}</a>' for m, v in MARCAS.items())
              + '<hr><a href="/filtros-internos/"><i>💧</i>Filtros internos</a><a href="/filtros-externos/"><i>🔧</i>Filtros externos</a><a href="/nevecon/"><i>🔍</i>Por modelo de nevera</a><a href="/comparar-filtros/"><i>⚖️</i>Comparar filtros</a><hr><a href="/guias/"><i>📖</i>Guías</a><a href="/ciudades/"><i>📍</i>Cobertura</a></aside>')
carrusel = ('<div class="car" id="car"><div class="tr">'
            + _slide("samsung", "Filtros Samsung para tu nevecón", f"Internos y externos desde {_desde('samsung')}. Envío gratis a todo Colombia.", PROD["sam-cin-o"], "Samsung")
            + _slide("lg", "Filtros LG: LT1000P y más", f"Desde {_desde('lg')}, con garantía legal y entrega a tu municipio.", PROD["lg-1000-o"], "LG")
            + _slide("whirlpool", "Whirlpool EveryDrop 1 al 5", f"Desde {_desde('whirlpool')}. Pagas en línea o al recibir.", PROD["wp-1-o"], "Whirlpool")
            + '</div><button class="pv" type="button" aria-label="Anterior">‹</button><button class="nx" type="button" aria-label="Siguiente">›</button><div class="dots"></div></div>')
promos_h = (f'<div class="pstack"><a class="ptile" href="/filtros-externos/" style="--c1:#0a2540;--c2:#1c5aa8"><b>Filtros externos desde {cop(D.P_EXTERNO)}</b><span>Para neveras sin compartimento de filtro.</span><u>Ver externos</u></a>'
            f'<a class="ptile" href="/nevecon/" style="--c1:#0b7a6b;--c2:#19b5a0"><b>¿Cuál es tu modelo?</b><span>{N_MODELOS} modelos con su filtro compatible.</span><u>Buscar por modelo</u></a></div>')
hero = f'<section class="w hero3">{cats_panel}{carrusel}{promos_h}</section>'
intro_h = (f'<section class="sec w intro"><h1>Filtros de agua para nevera y nevecón Samsung, LG y Whirlpool en Colombia</h1>'
           f'<p>En Tu Filtro Nevecón encuentras {len(TODOS)} referencias nuevas de filtros de agua para nevecones y neveras con dispensador, desde {cop(P_MIN)}. Escoge tu marca, busca por el código del filtro usado o por el modelo de tu nevera, y recíbelo con envío gratis en cualquiera de los {NMUN} municipios que cubrimos. Pagas en línea con Wompi o en efectivo al recibir.</p>'
           f'<p>Cada marca tiene su propia sección con códigos y equivalencias, precios, modelos compatibles, guía de cambio e información de envíos: <a href="/filtros-samsung/">filtros Samsung</a>, <a href="/filtros-lg/">filtros LG</a> y <a href="/filtros-whirlpool/">filtros Whirlpool</a>.</p></section>')
BAND = STRIP
bts = '<div class="posters">' + "".join(
    f'<a class="poster" href="/filtros-{m}/" style="--c:{POSTER[m][0]};--c2:{POSTER[m][2]};--tc:{POSTER[m][1]}"><span class="n">{len(por_marca(m))} referencias</span><h3>{v["nombre"]}</h3><p>{esc(v["tile"])}</p><img src="/{por_marca(m)[0]["img_s"]}" alt="" width="150" height="150" loading="lazy"><span class="go">Ver filtros →</span></a>' for m, v in MARCAS.items()) + "</div>"
finder = ('<div class="w"><div class="find"><div><h2>Encuentra tu filtro en 10 segundos</h2><p>Elige la marca de tu nevera y la referencia o modelo.</p></div><form id="ff"><select id="fm" aria-label="Marca de tu nevera"><option value="">1. Marca de tu nevera</option>' + "".join(f'<option value="{m}">{v["nombre"]}</option>' for m, v in MARCAS.items()) + '</select>'
          '<select id="fr" aria-label="Referencia" disabled><option value="">2. Referencia o modelo</option></select><button class="btn l" type="submit">Ver mi filtro</button></form></div></div>')
filas = "".join(sec(f"Filtros {v['nombre']}", fila(por_marca(m)), f"{len(por_marca(m))} referencias con envío gratis.", (f"/filtros-{m}/", f"Ver todos los {v['nombre']}")) for m, v in MARCAS.items())
pop = []
for p in TODOS:
    for mo in p["modelos"][:2]:
        if mo not in [x[0] for x in pop]: pop.append((mo, p["marca_n"]))
modelos_home = '<ul class="chips">' + "".join(f'<li><a href="/nevecon/{slug(mo)}/">{esc(mo)} <small>· {esc(mc)}</small></a></li>' for mo, mc in pop[:30]) + "</ul>"
pasos = '<ol class="how"><li><b>Encuentra tu filtro</b><span>Por marca, código del filtro usado o modelo de la nevera.</span></li><li><b>Pon tu ciudad</b><span>Mira el tiempo de entrega; el envío es gratis.</span></li><li><b>Elige cómo pagar</b><span>En línea con Wompi o en efectivo al recibir.</span></li><li><b>Instálalo y listo</b><span>Mira la guía de instalación en la página de cada filtro.</span></li></ol>'
cob = ('<div class="two"><div class="cob"><h3>Ciudades principales</h3><ul class="chips">' + "".join(f'<li><a href="/filtros-para-nevera-en-{slug(c)}/">{esc(c)}</a></li>' for c in CIUDADES[:30]) + '</ul></div>'
       '<div class="cob"><h3>Por departamento</h3><ul class="chips">' + "".join(f'<li><a href="/cobertura/{slug(d)}/">{esc(d)}</a></li>' for d in DEPS) + f'</ul><p style="margin:14px 0 0"><a class="btn s" href="/ciudades/">Ver los {NMUN} municipios</a></p></div></div>')
guias_h = '<ol class="mag">' + "".join(f'<li><a href="/guias/{g[0]}/"><div><b>{esc(g[2])}</b><span>{esc(g[3])}</span></div><em>Leer →</em></a></li>' for g in T.GUIAS[:6]) + "</ol>"
intro_h = (f'<section class="sec w intro"><h1>Filtros de agua para nevera y nevecón Samsung, LG y Whirlpool en Colombia</h1>'
           f'<p>En Tu Filtro Nevecón encuentras {len(TODOS)} referencias nuevas de filtros de agua para nevecones y neveras con dispensador, desde {cop(P_MIN)}. Escoge tu marca, busca por el código del filtro usado o por el modelo de tu nevera, y recíbelo con envío gratis en cualquiera de los {NMUN} municipios que cubrimos. Pagas en línea con Wompi o en efectivo al recibir.</p>'
           f'<p>Cada marca tiene su propia sección con códigos y equivalencias, precios, modelos compatibles, guía de cambio e información de envíos: <a href="/filtros-samsung/">filtros Samsung</a>, <a href="/filtros-lg/">filtros LG</a> y <a href="/filtros-whirlpool/">filtros Whirlpool</a>.</p></section>')
body = (hero + BAND + sec("Los más pedidos", fila(TODOS), "Referencias nuevas, en su empaque, con envío gratis.", ("/comparar-filtros/", "Comparar todos"), "catalogo") + finder
        + sec("Compra por marca", bts, "Cada marca tiene su sección: códigos, precios, modelos, guía de cambio y envíos.") + filas + intro_h
        + sec("¿Conoces el modelo de tu nevecón?", modelos_home + '<p style="margin-top:16px"><a class="btn o s" href="/nevecon/">Ver todos los modelos</a></p>', "Toca el tuyo y te mostramos el filtro que le corresponde según el catálogo.")
        + sec("Así de simple", pasos) + confianza()
        + sec("Enviamos a todo el país", cob, "Cada municipio tiene su página con tiempo estimado de entrega.")
        + sec("Guías para cuidar el agua de tu nevera", guias_h, "", ("/guias/", "Todas las guías"))
        + sec("Preguntas frecuentes", faq_html(FQ), "", ("/preguntas-frecuentes/", "Ver más preguntas")) + finder_js)
lst = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(TODOS)]}
org = {"@context": "https://schema.org", "@type": "Store", "@id": DOM + "/#tienda", "name": NOM, "url": DOM + "/", "telephone": "+" + WA, "contactPoint": {"@type": "ContactPoint", "telephone": "+" + WA, "contactType": "customer service", "areaServed": "CO", "availableLanguage": "es"}, "areaServed": {"@type": "Country", "name": "Colombia"}, "image": DOM + "/img/og.jpg", "logo": DOM + "/img/logo-512.png",
       "description": "Tienda en línea de filtros de agua para nevecones y neveras Samsung, LG y Whirlpool con envío gratis a todo Colombia.", "paymentAccepted": "Tarjeta de crédito, tarjeta débito, PSE, Nequi, Bancolombia, contra entrega", "currenciesAccepted": "COP"}
site = {"@context": "https://schema.org", "@type": "WebSite", "url": DOM + "/", "name": NOM, "inLanguage": "es-CO", "potentialAction": {"@type": "SearchAction", "target": DOM + "/?q={q}", "query-input": "required name=q"}}
pagina("/", f"{NOM}: filtros para nevera Samsung, LG, Whirlpool", f"Filtros de agua para nevecón Samsung, LG y Whirlpool desde {cop(P_MIN)}, con envío gratis a todo Colombia. Pago en línea o contra entrega.", body, jsonld=(org, site, lst, faq_ld(FQ)), prio="1.0", precarga=f'<link rel="preload" as="image" href="/{PROD["sam-cin-o"]["img_s"]}">')


# ================================================================ MARCAS Y CATEGORÍAS =======================================================
def pagina_marca(m):
    v = MARCAS[m]; ps = por_marca(m); N = v["nombre"]
    refs = ", ".join(p["ref"] for p in ps)
    fq = [(f"¿Cuál filtro lleva mi nevecón {N}?", f"Depende del modelo. Para {N} manejamos {refs}. Compara el código del filtro usado o escríbenos con el modelo de tu nevera."),
          (f"¿Cuánto vale un filtro para nevera {N}?", f"Entre {cop(min(p['precio'] for p in ps))} y {cop(max(p['precio'] for p in ps))}, según la referencia. El envío es gratis."),
          (f"¿Cada cuánto se cambia en una nevera {N}?", "Cada 6 meses o cuando el indicador de la nevera lo pida."),
          (f"¿Envían filtros {N} a mi ciudad?", "Sí, a todo el país por transportadora, con pago en línea o contra entrega.")]
    cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/")]
    modelos = sorted({mo for p in ps for mo in p["modelos"]})
    extra = (sc(f"Todo sobre filtros {N}", '<ul class="chips">' + "".join(f'<li><a href="/filtros-{m}/{u}/">{esc(t)} {N}</a></li>' for u, t in SUBS if u in SUBS_OK[m]) + "</ul>")
             + sc(f"Códigos que se buscan para {N}", '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}/">{esc(p["ref"])}</a></li>' for p in ps) + "".join(f'<li><a href="/referencia/{slug(a)}/">{esc(a)}</a></li>' for p in ps for a in p["alias"][:4]) + "</ul>")
             + (sc(f"Modelos de nevecón {N} con filtro en esta tienda", '<ul class="chips">' + "".join(f'<li><a href="/nevecon/{slug(mo)}/">{esc(mo)}</a></li>' for mo in modelos) + "</ul>", alt=True) if modelos else "")
             + sc(f"Filtros {N} con envío a tu ciudad", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-para-nevera-en-{slug(c)}/">{esc(c)}</a></li>' for c in CIUDADES[:40]) + "</ul>")
             + confianza() + sc(f"Preguntas sobre filtros {N}", faq_html(fq)))
    cuerpo = encab(cr, f"Marca {N}", f"Filtros de agua {N} para nevera", esc(v["corto"]) + " Envío gratis a toda Colombia.") + lista(ps) + extra
    pagina(f"/filtros-{m}/", f"Filtros {N} para nevera: referencias y precios | Envío gratis", f"Filtros de agua {N} para nevera: {refs}. Desde {cop(min(p['precio'] for p in ps))}, con envío gratis a todo Colombia.",
           cuerpo, actual=f"/filtros-{m}/", jsonld=(crumbs_ld(cr), faq_ld(fq), {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(ps)]}), prio="0.9")


for m in MARCAS: pagina_marca(m)


def subpaginas_marca(m):
    v = MARCAS[m]; ps = por_marca(m); N = v["nombre"]; base = f"/filtros-{m}/"
    pmin, pmax = min(p["precio"] for p in ps), max(p["precio"] for p in ps)
    ints = [p for p in ps if p["ubic"] != "externo"]; exts = [p for p in ps if p["ubic"] == "externo"]
    modelos = sorted({mo for p in ps for mo in p["modelos"]})
    refs = ", ".join(p["ref"] for p in ps)
    otras = [x for x in MARCAS if x != m]
    nav = '<ul class="chips">' + "".join(f'<li><a href="{base}{u}/">{esc(t)}</a></li>' for u, t in SUBS if u in SUBS_OK[m]) + f'<li><a href="{base}"><b>Todos los {N}</b></a></li></ul>'
    otros_m = sc("Otras marcas", '<ul class="chips">' + "".join(f'<li><a href="/filtros-{x}/">Filtros {MARCAS[x]["nombre"]}</a></li>' for x in otras) + '</ul>')
    ctx = sc(f"Lo que conviene saber de los filtros {N}", (
        f"<p>Los filtros {N} de esta tienda están pensados para {esc(v['equipos'])}. Manejamos {len(ps)} referencias ({esc(refs)}), con precios de {cop(pmin)} a {cop(pmax)} y envío gratis a todo Colombia.</p>"
        f"<p>{esc(UBICA[m])}Si tienes dudas, el código impreso en el filtro usado es la forma más segura de identificar el repuesto; también puedes buscar el modelo de tu nevera en la etiqueta interior y compararlo con nuestra lista de modelos.</p>"
        f"<p>Cambiar el filtro cada 6 meses protege el sabor del agua y el caudal del dispensador. Pagas en línea con Wompi o en efectivo al recibir, y tienes garantía legal y 5 días hábiles de retracto con el filtro sin instalar. Para consultas, escríbenos al {TELH}.</p>"
        f"<p>Dónde encontrar el modelo: en la etiqueta blanca o plateada pegada en una pared interior o en el borde de la puerta del refrigerador, con letras y números como {esc((modelos or [ps[0]['ref']])[0])}. Anótalo o toma una foto antes de comprar: con ese dato verificamos la compatibilidad de tu {N} contigo, sin costo y antes del despacho.</p>"
        f"<p>Despachamos a {NMUN} municipios; en ciudades como {esc(', '.join(CIUDADES[:4]))} la entrega suele tardar de 2 a 4 días hábiles.</p>"))
    cierre = lambda fq: ctx + sc(f"Más sobre filtros {N}", nav) + sc("Preguntas frecuentes", faq_html(fq), alt=True) + otros_m
    tabla = lambda lst: ('<div class="tw"><table class="t m"><thead><tr><th>Filtro</th><th>Tipo</th><th>Otros códigos</th><th>Precio</th></tr></thead><tbody>' + "".join(
        f'<tr><td><a href="/{q["slug"]}/"><b>{esc(q["ref"])}</b></a></td><td>{"Externo" if q["ubic"] == "externo" else "Interno"}</td><td>{esc(", ".join(q["alias"][:4]) or "—")}</td><td><b>{cop(q["precio"])}</b></td></tr>' for q in lst) + "</tbody></table></div>")
    def sub(u, kick, h1, lead, secs, title, desc, fq, prio="0.8"):
        cr = [("Inicio", "/"), (f"Filtros {N}", base), (kick, base + u + "/")]
        cuerpo = encab(cr, f"{N} · {kick}", h1, lead) + "".join(secs) + cierre(fq)
        pagina(base + u + "/", title, desc, cuerpo, actual=base, jsonld=(crumbs_ld(cr), faq_ld(fq)), prio=prio)
    # --- cambiar el filtro
    fq = [(f"¿Cómo se saca el filtro viejo de una nevera {N}?", "Normalmente se gira un cuarto de vuelta o se jala suave según el modelo hasta liberarlo. Si tu manual indica otro movimiento, sigue el manual."),
          (f"¿Hay que cerrar el agua antes de cambiar el filtro {N}?", "No suele ser necesario porque el filtro interno corta el paso al retirarlo, pero ten un paño a mano por si cae agua."),
          (f"¿Cuánto debo purgar el filtro {N} nuevo?", "Deja correr agua del dispensador unos minutos, hasta que salga clara y sin aire."),
          (f"¿Cada cuánto cambio el filtro de mi nevera {N}?", "Cada 6 meses o cuando el indicador lo pida; antes si el agua cambia de sabor o sale con poca fuerza.")]
    sub("cambiar-filtro", "Cómo cambiar el filtro", f"Cómo cambiar el filtro de agua de tu nevera {N}", f"Guía paso a paso para cambiar el filtro en {v['equipos']}.",
        [sc("Antes de empezar", f"<p>{esc(UBICA[m])}Confirma el código impreso en tu filtro usado ({esc(refs)}) y ten el filtro nuevo, un paño y unos minutos libres.</p>"),
         sc("Paso a paso", '<ol class="steps"><li>Ubica el compartimento del filtro de tu nevera según el manual.</li><li>Gira o libera el filtro usado y retíralo con cuidado.</li><li>Retira las tapas protectoras del filtro nuevo.</li><li>Insértalo y gíralo hasta que asegure.</li><li>Deja correr agua del dispensador unos minutos y reinicia el indicador si tu nevera lo tiene.</li></ol>', alt=True),
         sc(f"Filtros {N} disponibles", tabla(ps))],
        f"Cómo cambiar el filtro de la nevera {N} paso a paso", f"Guía para cambiar el filtro de agua de una nevera {N}: dónde está, cómo sacarlo, cómo purgar el nuevo y cuál comprar ({refs}).", fq)
    # --- códigos
    al = [(a, q) for q in ps for a in q["alias"]]
    fq = [(f"¿Los códigos {N} que aparecen en otras tiendas son el mismo filtro?", "Muchas veces sí: un mismo filtro se vende con varios códigos o nombres. Mira la tabla y compara con el que traes impreso."),
          (f"¿Qué hago si mi código {N} no aparece?", f"Escríbenos por WhatsApp al {TELH} con una foto del filtro usado y te confirmamos antes de que pagues.")]
    sub("codigos", "Códigos y equivalencias", f"Códigos y equivalencias de filtros {N} para nevera", f"Tabla de referencias {N} y los otros códigos con los que se conocen.",
        [sc("Referencia principal y otros códigos", tabla(ps)),
         sc("Buscar por código alterno", '<ul class="chips">' + "".join(f'<li><a href="/referencia/{slug(a)}/">{esc(a)} <small>→ {esc(q["ref"])}</small></a></li>' for a, q in al) + "</ul>" if al else "<p>Cada referencia se vende con su código principal.</p>", alt=True)],
        f"Códigos y equivalencias de filtros {N} para nevera", f"Referencias {N} y sus equivalencias: {refs}" + (f"; también {', '.join(a for a, _ in al[:4])}" if al else "") + ". Compara el tuyo.", fq)
    # --- precios
    fq = [(f"¿Cuánto cuesta un filtro de nevera {N}?", f"Entre {cop(pmin)} y {cop(pmax)} según la referencia. El envío es gratis."),
          ("¿Los precios incluyen envío?", "Sí, el envío es gratis a todo Colombia."), ("¿Cómo puedo pagar?", "En línea con Wompi (tarjeta, PSE, Nequi, Bancolombia) o en efectivo al recibir.")]
    sub("precios", "Precios de filtros", f"Precios de filtros {N} para nevera en Colombia", f"De {cop(pmin)} a {cop(pmax)}, con envío gratis.",
        [sc("Lista de precios", tabla(ps)), sc("Qué incluye el precio", "<ul><li>Filtro nuevo en su empaque.</li><li>Envío gratis a todo Colombia con guía de seguimiento.</li><li>Pago en línea o al recibir.</li><li>Garantía legal y 5 días hábiles de retracto con el filtro sin instalar.</li></ul>", alt=True)],
        f"Precio de filtros {N} para nevera: desde {cop(pmin)}", f"Precios de filtros de agua {N} para nevera: {cop(pmin)} a {cop(pmax)} con envío gratis a todo Colombia. Paga en línea o al recibir.", fq, "0.8")
    # --- modelos
    if "modelos" in SUBS_OK[m]:
        fq = [(f"¿Mi nevera {N} usa alguno de estos filtros?", "Si tu modelo está en la lista, sí. Si no aparece, compara el código del filtro usado o envíanos foto de la etiqueta."), (f"¿Dónde veo el modelo de mi nevera {N}?", "En la etiqueta interior de una pared o puerta del refrigerador.")]
        sub("modelos", "Modelos de nevecón", f"Modelos de nevecón {N} y su filtro de agua", f"{len(modelos)} modelos {N} del catálogo con el filtro que les corresponde.",
            [sc("Modelos listados", '<ul class="chips">' + "".join(f'<li><a href="/nevecon/{slug(mo)}/">{esc(mo)}</a></li>' for mo in modelos) + "</ul>"),
             sc("Por filtro", "".join(f'<h3><a href="/{q["slug"]}/">{esc(q["ref"])}</a></h3><p>{esc(", ".join(q["modelos"]))}.</p>' for q in ps if q["modelos"]), alt=True)],
            f"Modelos de nevecón {N} y su filtro de agua | Lista", f"{len(modelos)} modelos de nevecón {N} ({', '.join(modelos[:3])}…) con su filtro de agua compatible según el catálogo.", fq)
    # --- internos / externos
    for u, lst, nom, expl in (("internos", ints, "internos", "van dentro de la nevera, en el compartimento diseñado por el fabricante"), ("externos", exts, "externos", "se conectan a la manguera de agua por fuera de la nevera")):
        if not lst: continue
        fq = [(f"¿Qué es un filtro {nom[:-1]} {N}?", f"Es el que {expl}."), (f"¿Cuál elijo para mi {N}?", "Si tu nevera trae compartimento de filtro, el interno de tu referencia; si no, el externo.")]
        sub(u, f"Filtros {nom}", f"Filtros {nom} {N} para nevera", f"Los filtros {nom} {N} {expl}.",
            [sc(f"Filtros {nom} {N}", lista(lst).replace('class="w lay"', 'class="w lay"'))] if False else [sc(f"Filtros {nom} {N}", grid(lst, "t4")), sc("Cómo saber si es para ti", f"<p>Los filtros {nom} {expl}. Tabla de referencias:</p>" + tabla(lst), alt=True)],
            f"Filtros {nom} {N} para nevera | Envío gratis", f"Filtros {nom} {N} para nevera: " + ", ".join(q["ref"] for q in lst) + f". Desde {cop(min(q['precio'] for q in lst))}, nuevos, con envío gratis a todo Colombia y pago en línea o al recibir.", fq)
    # --- envíos
    ciu = CIUDADES[:60]
    fq = [(f"¿Envían filtros {N} a todo Colombia?", f"Sí, a los {NMUN} municipios que cubrimos, con envío gratis."), ("¿Cuánto demora?", "En ciudades principales, de 2 a 4 días hábiles; más en municipios lejanos.")]
    sub("envios", "Envíos de filtros", f"Envío de filtros {N} a toda Colombia", f"Recibe tu filtro {N} sin costo de envío en cualquier municipio de Colombia.",
        [sc("Ciudades principales", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-para-nevera-en-{slug(c)}/">Filtro {N} en {esc(c)}</a></li>' for c in ciu) + "</ul>"),
         sc("Por departamento", '<ul class="chips">' + "".join(f'<li><a href="/cobertura/{slug(d)}/">{esc(d)}</a></li>' for d in DEPS) + f'</ul><p><a href="/ciudades/">Ver los {NMUN} municipios</a></p>', alt=True)],
        f"Envío de filtros {N} a toda Colombia | Gratis", f"Filtros de agua {N} con envío gratis a {NMUN} municipios de Colombia. Entrega en 2 a 4 días hábiles en ciudades principales.", fq)
    # --- preguntas
    fq = [(f"¿Cuál filtro lleva mi nevecón {N}?", f"Para {N} manejamos {refs}. Compara el código del filtro usado o escríbenos con el modelo."),
          (f"¿Cuánto vale un filtro {N}?", f"Entre {cop(pmin)} y {cop(pmax)}, con envío gratis."), (f"¿Cada cuánto se cambia el filtro {N}?", "Cada 6 meses o cuando el indicador de la nevera lo pida."),
          (f"¿Los filtros {N} son nuevos?", "Sí, nuevos y en su empaque. Somos un comercio independiente; la marca se nombra solo para indicar compatibilidad."),
          (f"¿Puedo pagar al recibir un filtro {N}?", "Sí, eliges el método en el último paso: en línea o contra entrega."),
          (f"¿Un filtro externo sirve en mi {N}?", "Sí si tu nevera tiene dispensador y no trae filtro interno; se conecta a la manguera." if exts else "Consúltanos."),
          (f"¿Cómo sé si mi modelo {N} usa el filtro?", "Mira el código del filtro usado o el modelo en la etiqueta interior y compáralo en la tabla de códigos."),
          (f"¿Qué pasa si no cambio el filtro {N}?", "El agua puede cambiar de sabor y salir con menos fuerza; el filtro agotado deja de cumplir su función."),
          (f"¿Qué garantía tienen?", "Garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto con el filtro sin instalar."), (f"¿Cómo contacto a la tienda?", f"Por WhatsApp o llamada al {TELH}.")]
    cr = [("Inicio", "/"), (f"Filtros {N}", base), ("Preguntas frecuentes", base + "preguntas/")]
    pagina(base + "preguntas/", f"Preguntas frecuentes sobre filtros {N} para nevera", f"10 respuestas sobre filtros {N}: cuál comprar, precio, cada cuánto cambiarlo, garantía y envío gratis a Colombia.",
           encab(cr, f"{N} · Preguntas", f"Preguntas frecuentes sobre filtros {N}", "Lo que más nos preguntan antes de comprar.") + sc("Preguntas y respuestas", faq_html(fq)) + ctx + sc(f"Más sobre filtros {N}", nav, alt=True) + otros_m,
           actual=base, jsonld=(crumbs_ld(cr), faq_ld(fq)), prio="0.7")


for m in MARCAS: subpaginas_marca(m)


def pagina_tipo(slug_, ps, h1, intro, t_title, t_desc, kick):
    fq = [("¿En qué se diferencia de la otra clase de filtro?", intro), ("¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador de tu nevera lo pida.")]
    cr = [("Inicio", "/"), (h1.split(":")[0], f"/{slug_}/")]
    pagina(f"/{slug_}/", t_title, t_desc, encab(cr, kick, h1, intro) + lista(ps) + sc("Preguntas frecuentes", faq_html(fq)), actual=f"/{slug_}/", jsonld=(crumbs_ld(cr), faq_ld(fq)), prio="0.8")


pagina_tipo("filtros-internos", INTERNOS, "Filtros internos para nevecón: Samsung, LG y Whirlpool", "El filtro interno se aloja dentro de la nevera, en el compartimento que el fabricante diseñó para él.",
            "Filtros internos para nevecón Samsung, LG y Whirlpool", f"Filtros internos para nevecón: HAF-CIN, HAF-QIN, LT1000P, EveryDrop y más, desde {cop(D.P_LG_LT1000P)} con envío gratis.", "Se instalan dentro")
pagina_tipo("filtros-externos", EXTERNOS, "Filtros externos para nevera con dispensador", "El filtro externo se conecta a la manguera de agua, por fuera de la nevera: sirve cuando tu equipo con dispensador no trae filtro interno.",
            "Filtros externos para nevera con dispensador | Envío gratis", f"Filtros externos Samsung DA29-10105J, LG ADQ73693903 y Whirlpool 4378411RB por {cop(D.P_EXTERNO)} con envío gratis a Colombia.", "Se conectan a la manguera")


# ================================================================ FICHA DE PRODUCTO =========================================================
def modelos_html(p):
    N, r, m = p["marca_n"], p["ref"], p["marca"]
    ds = json.dumps(p["modelos"], ensure_ascii=False)
    if p["modelos"]:
        filas = "".join(f'<tr><td><b>{esc(x)}</b></td><td>{esc(N)}</td><td><a href="/nevecon/{slug(x)}/">Ver filtro para la {esc(x)}</a></td></tr>' for x in p["modelos"])
        cab = f'<p>Estos modelos de nevecón {esc(N)} usan el filtro <b>{esc(r)}</b> según el catálogo:</p><div class="tw"><table class="t m"><thead><tr><th>Modelo</th><th>Marca</th><th>Detalle</th></tr></thead><tbody>{filas}</tbody></table></div>'
        pie = f"<p>¿No ves el tuyo? Eso no significa que no le sirva: compara con el código de tu filtro usado ({esc(r)}" + (f", {esc(', '.join(p['alias'][:3]))}" if p["alias"] else "") + ") o usa el verificador."
    else:
        cab = (f'<p>Para el <b>{esc(r)}</b> no manejamos una lista cerrada de modelos. ' + (esc(p["nota"]) + " " if p["nota"] else f"Sirve para {esc(MARCAS[m]['equipos'])}. ") + "</p>")
        pie = f"<p>Lo más seguro es comparar el código de tu filtro usado con <b>{esc(r)}</b>" + (f" (también: {esc(', '.join(p['alias'][:4]))})" if p["alias"] else "") + "."
    chk = (f'<div class="chk" data-modelos=\'{esc(ds)}\' data-ref="{esc(r)}"><label for="cm"><b>Verificador de modelo:</b> escribe el modelo de tu nevecón (etiqueta interior de la puerta o de la pared) y te decimos si usa este filtro.</label>'
           f'<div class="cr"><input id="cm" placeholder="Ej. {esc(p["modelos"][0]) if p["modelos"] else "RF28HMEDBSR"}" autocomplete="off" maxlength="30"><button type="button" class="btn s" id="cmb">Comprobar</button></div><p id="cmr" aria-live="polite"></p></div>')
    return cab + pie + f' ¿Dudas? Escríbenos por <a href="https://wa.me/{WA}?text=Hola%2C%20quiero%20confirmar%20si%20el%20filtro%20{r}%20le%20sirve%20a%20mi%20nevecon">WhatsApp</a> con una foto.</p>' + chk


def instalacion_html(p):
    N, r = p["marca_n"], p["ref"]; ext = p["ubic"] == "externo"
    if ext:
        antes = ["Cierra la llave de paso que alimenta la nevera.", "Ten a mano un paño y un recipiente: puede salir algo de agua al soltar.", "Ubica el filtro usado en la manguera, junto o detrás de la nevera."]
        pasos = ["Suelta el filtro usado de la manguera (los conectores se sueltan a presión o con rosca, según tu instalación).", "Mira la flecha impresa: marca el sentido del agua.", f"Conecta el {r} nuevo respetando la flecha y asegura los dos conectores.", "Abre despacio el paso de agua y revisa uniones.", "Deja correr agua por el dispensador unos minutos para sacar aire y residuos."]
        nota = "Según el tipo de conectores de tu instalación puedes necesitar accesorios; si tu manguera es de otro diámetro, escríbenos antes de comprar."
    else:
        antes = ["En la mayoría de modelos no hace falta cerrar el agua; confirma en tu manual.", "Ubica el compartimento: esquina superior del refrigerador, tras una tapa, o abajo tras la rejilla.", "Ten un paño a mano por si cae agua."]
        pasos = ["Abre la tapa del compartimento, si la tiene.", "Gira el filtro usado hasta liberarlo y sácalo sin inclinarlo demasiado.", f"Quita las tapas protectoras del {r} nuevo.", "Insértalo y gíralo hasta que quede firme (en muchos modelos se siente un tope o un clic).", "Cierra y deja correr agua del dispensador unos minutos para purgar.", "Reinicia el indicador: mantén pulsado el botón del filtro unos 3 segundos (varía por modelo)."]
        nota = f"El giro y la posición exactos cambian según el modelo de {N}. Si tienes el manual, síguelo; si no, mándanos el modelo por WhatsApp y te orientamos."
    li = lambda l: "".join(f"<li>{esc(x)}</li>" for x in l)
    return (f'<div class="inst"><div><h3>Antes de empezar</h3><ul>{li(antes)}</ul></div><div><h3>Paso a paso</h3><ol class="steps">{li(pasos)}</ol></div>'
            f'<div><h3>Al terminar</h3><ul><li>Revisa goteos ese día y al siguiente.</li><li>Descarta los primeros vasos de agua y los primeros cubos de hielo.</li><li>Anota la fecha: el próximo cambio es en 6 meses.</li></ul></div><p class="aviso">{esc(nota)}</p></div>')


def ficha_dl(p):
    N, r = p["marca_n"], p["ref"]; ext = p["ubic"] == "externo"
    filas = [("Marca", N), ("Referencia", r), ("Tipo", "Externo (en la manguera)" if ext else "Interno (en la nevera)"), ("Precio", cop(p["precio"]))]
    if p["alias"]: filas.append(("Otros códigos", ", ".join(p["alias"])))
    filas += [("Cambio sugerido", "Cada 6 meses o cuando avise el indicador"), ("Condición", "Nuevo, en su empaque"), ("Envío", "Gratis a todo Colombia")]
    if p["modelos"]: filas.append(("Nevecones compatibles", f"{len(p['modelos'])} modelos listados"))
    return '<dl class="dl">' + "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in filas) + "</dl>"


def ficha(p):
    m, N, r = p["marca"], p["marca_n"], p["ref"]; c = COLOR[m]; ext = p["ubic"] == "externo"
    fq = T.faq_producto(p, m)
    alias = ", ".join(p["alias"])
    dl = ficha_dl(p)
    rel = [q for q in PROD.values() if q["marca"] == m and q["pid"] != p["pid"]][:6] or [q for q in PROD.values() if q["pid"] != p["pid"]][:6]
    tms = T.terminos(p)
    ter = '<ul class="chips">' + "".join(f'<li><a href="/filtros-{m}/{u}/">{esc(t_)} {esc(N)}</a></li>' for u, t_ in [("precios", "Precios de filtros"), ("codigos", "Códigos y equivalencias"), ("cambiar-filtro", "Cómo cambiar el filtro"), ("preguntas", "Preguntas sobre filtros")]) + "".join(f'<li><a href="/{p["slug"]}-{t[0]}/">{esc(t[2])}</a></li>' for t in tms) + "".join(f'<li><a href="/referencia/{slug(a)}/">Filtro {esc(a)}</a></li>' for a in p["alias"] if slug(a)) + "</ul>"
    cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/"), (r, f"/{p['slug']}/")]
    img = f'<img src="/{p["img"]}" alt="Filtro de agua {esc(N)} {esc(r)} para nevera ({"externo" if ext else "interno"})" width="{TAM[p["pid"]][0]}" height="{TAM[p["pid"]][1]}" fetchpriority="high">'
    barra = f'<div class="barra"><b>{cop(p["precio"])}</b><button class="btn" type="button" data-barra="linea">Comprar ahora</button></div>'
    caja = (f'<div class="bb" data-tarifa="0" data-envio="0"><div class="pp"><b>{cop(p["precio"])}</b><span class="tag">Envío gratis</span></div><div class="iva">Precio en pesos colombianos. Producto nuevo.</div>'
            f'<div class="eta"><b>¿A qué ciudad lo enviamos?</b><br><button class="btn o s" type="button" id="ecb" data-pick style="margin-top:8px">📍 Elegir ciudad o usar mi ubicación</button><p id="etx">Escoge tu ciudad y te mostramos en cuántos días llega.</p></div>'
            f'<div class="qty"><span>Cantidad</span><span class="q"><button type="button" id="qm" aria-label="Menos">−</button><input id="qn" value="1" inputmode="numeric" aria-label="Cantidad"><button type="button" id="qp" aria-label="Más">+</button></span></div>'
            f'<button class="btn" type="button" id="cmp" data-pid="{p["pid"]}" data-pago="linea">Comprar ahora</button><button class="btn o cod2" type="button" id="agr" data-pid="{p["pid"]}">Agregar al carrito</button>'
            f'<div class="pay"><span>Wompi</span><span>Tarjeta</span><span>PSE</span><span>Nequi</span><span>Bancolombia</span></div>'
            f'<ul class="ven"><li>{I["ok"]}<span>Eliges cómo pagar (en línea o al recibir) en el último paso.</span></li><li>{I["camion"]}<span>Envío gratis con guía de seguimiento.</span></li><li>{I["escudo"]}<span>Garantía legal y 5 días hábiles de retracto.</span></li><li>{I["chat"]}<span>¿Dudas? <a href="https://wa.me/{WA}?text=Hola%2C%20quiero%20confirmar%20el%20filtro%20{r}">WhatsApp {TELH}</a></span></li></ul></div>')
    resumen = (f'<p>El <b>{esc(p["nombre"])}</b> es un filtro de agua {"externo, que se conecta a la manguera de agua" if ext else "interno, que se aloja dentro de la nevera"}, pensado para {MARCAS[m]["equipos"]}. ' + (esc(p["nota"]) + " " if p["nota"] else "")
               + f'Se reemplaza cada 6 meses o cuando el indicador lo pida. Si tu filtro usado dice {esc(alias or r)}, este es su repuesto.</p>'
               + (f'<p><b>Modelos que lo usan:</b> {esc(", ".join(p["modelos"]))}.</p>' if p["modelos"] else '<p>Si no estás seguro de que sea el de tu nevera, envíanos por WhatsApp una foto del filtro usado o de la etiqueta del modelo.</p>'))
    cuerpo = (migas(cr) + f'<div class="w ficha" style="--c:{c}"><div class="gal"><div class="m">{img}</div><ul class="cf"><li>{I["pago"]}Pago seguro</li><li>{I["camion"]}Envío gratis</li><li>{I["escudo"]}Garantía</li></ul></div>'
              f'<div class="info"><span class="marca" style="--c:{c}">{esc(N)} · {"Externo" if ext else "Interno"}</span><h1>{esc(p["nombre"])}</h1><div class="refs">Ref. <b>{esc(r)}</b>' + (f" · también: {esc(', '.join(p['alias'][:5]))}" if p["alias"] else "") + f'</div><div class="qk"><div><small>Tipo</small><b>{"Externo" if ext else "Interno"}</b></div><div><small>Cambio</small><b>Cada 6 meses</b></div><div><small>Envío</small><b>Gratis</b></div></div></div></div><div class="w buyrow">{caja}</div>'
              '<div class="w tw2"><nav class="toc" aria-label="Secciones"><b>En esta página</b><a href="#desc">Resumen</a><a href="#espec">Ficha técnica</a><a href="#compat">Modelos</a><a href="#instalacion">Instalación</a><a href="#envios">Envío y pago</a><a href="#preg">Preguntas</a><a href="#rel">Relacionados</a></nav><div class="bd">'
              + sc(f"Qué es el filtro {N} {r}", resumen, "desc") + sc("Ficha técnica", dl, "espec", alt=True)
              + sc(f"Nevecones compatibles con el {r}", modelos_html(p), "compat") + sc(f"Cómo instalar el {N} {r}", instalacion_html(p), "instalacion", alt=True)
              + sc("Envío y formas de pago", '<ul><li><b>Envío gratis</b> a todo Colombia por transportadora, con guía en tu correo. En ciudades principales llega en 2 a 4 días hábiles después de aprobado el pago.</li><li><b>Pago en línea:</b> Wompi (tarjeta, PSE, Nequi, Bancolombia).</li><li><b>Pago al recibir:</b> efectivo a la transportadora.</li><li><b>Garantía:</b> legal (Ley 1480 de 2011) y 5 días hábiles de retracto con el filtro sin instalar y en su empaque.</li></ul>', "envios")
              + sc("Preguntas frecuentes", faq_html(fq), "preg", alt=True) + sc(f"Más sobre el filtro {r}", ter, "mas")
              + confianza() + sec("Otros filtros que te pueden servir", fila(rel), id_="rel")
              + sc(f"Enviamos el {r} a tu ciudad", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-para-nevera-en-{slug(cc)}/">{esc(cc)}</a></li>' for cc in CIUDADES[:30]) + "</ul>") + "</div></div>")
    prod = {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "sku": r, "mpn": r, "brand": {"@type": "Brand", "name": N}, "image": [f"{DOM}/{p['img']}"], "description": f"Filtro de agua {N} {r} para nevera ({'externo' if ext else 'interno'}), nuevo, con envío gratis a Colombia.",
            "category": "Filtros de agua para nevera", "itemCondition": "https://schema.org/NewCondition",
            "offers": {"@type": "Offer", "url": f"{DOM}/{p['slug']}/", "priceCurrency": "COP", "price": str(p["precio"]), "priceValidUntil": f"{datetime.date.today().year + 1}-12-31", "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                       "seller": {"@id": DOM + "/#tienda"}, "shippingDetails": {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": "0", "currency": "COP"},
                                                                          "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "CO"}, "deliveryTime": {"@type": "ShippingDeliveryTime", "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"}, "transitTime": {"@type": "QuantitativeValue", "minValue": 2, "maxValue": 5, "unitCode": "DAY"}}},
                       "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "CO", "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 5}}}
    if p["alias"]: prod["alternateName"] = p["alias"]
    pagina(f"/{p['slug']}/", f"{N} {r}: filtro para nevera por {cop(p['precio'])} | Envío gratis", f"Filtro de agua {N} {r} para nevera: {cop(p['precio'])}, envío gratis a todo Colombia, ficha técnica, modelos compatibles e instalación. Paga en línea o al recibir.",
           cuerpo, jsonld=(prod, crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.95", barra=barra, precarga=f'<link rel="preload" as="image" href="/{p["img"]}" fetchpriority="high">')
    for slug_t, ti, h1, de, secs in tms:
        cr2 = cr + [(h1, f"/{p['slug']}-{slug_t}/")]
        otros = '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}-{t[0]}/">{esc(t[2])}</a></li>' for t in tms if t[0] != slug_t) + "</ul>"
        secs = list(secs) + [("Preguntas frecuentes", faq_html(fq)), ("Ficha rápida", dl), ("Comprarlo", f"<p>El {esc(p['nombre'])} cuesta <b>{cop(p['precio'])}</b> con <b>envío gratis</b>. Pagas en línea con Wompi o al recibir, y te llega con guía por correo. ¿Dudas? {TELH}.</p>")]
        pagina(f"/{p['slug']}-{slug_t}/", ti, de, doc(cr2, f"{N} {r}", h1, esc(de), secs, p, otros, "Más sobre este filtro"), jsonld=(crumbs_ld(cr2),), og="/" + p["img"], prio="0.7")


for p in PROD.values(): ficha(p)

# ---- códigos alternos (referencias) ----
vistos, ALIAS = set(), []
for p in PROD.values():
    for a in p["alias"]:
        s = slug(a)
        if s in vistos or not s: continue
        vistos.add(s); ALIAS.append((a, s, p))
        N, r = p["marca_n"], p["ref"]
        cr = [("Inicio", "/"), ("Códigos", "/referencias/"), (a, f"/referencia/{s}/")]
        ext_ = p["ubic"] == "externo"
        otros_a = [x for x in p["alias"] if x != a]
        fq = [(f"¿{a} es el mismo filtro que {r}?", f"Sí. {a} es otro de los códigos con los que se conoce el {N} {r}. Confírmalo comparando con el código de tu filtro usado."), (f"¿Cuánto vale el {a}?", f"{cop(p['precio'])}, con envío gratis a todo Colombia."), ("¿Cómo pago?", "En línea con Wompi o al recibir, a tu elección.")]
        secs = [(f"A qué filtro corresponde {a}", f'<p>El código <b>{esc(a)}</b> corresponde al <a href="/{p["slug"]}/">{esc(p["nombre"])}</a>. Lo verás impreso en manuales, cajas y repuestos. ' + (esc(p["nota"]) if p["nota"] else "") + f'</p><p>Es un filtro {"externo (va en la manguera)" if ext_ else "interno (va dentro de la nevera)"} para {esc(MARCAS[p["marca"]]["equipos"])}.</p>'),
                ("Nombres equivalentes", f"<p>La misma pieza puede aparecer como <b>{esc(r)}</b>" + (", " + ", ".join(f"<b>{esc(x)}</b>" for x in otros_a[:5]) if otros_a else "") + ".</p>"),
                ("Cómo confirmar que es el tuyo", f"<ol><li>Saca el filtro usado y lee el código en la carcasa o la caja.</li><li>Compáralo con <b>{esc(a)}</b> o <b>{esc(r)}</b>.</li><li>Si no lo ves, busca el modelo de tu nevera en la etiqueta interior y revisa la lista de compatibles.</li><li>Aún con dudas: foto por WhatsApp al {TELH}.</li></ol>"),
                ("Ficha del filtro", ficha_dl(p)),
                ("Cómo se instala", instalacion_html(p)),
                (f"Modelos de nevecón que lo usan", ("<p>" + esc(", ".join(p["modelos"])) + f'. Mira la <a href="/{p["slug"]}/#compat">lista completa y el verificador de modelo</a>.</p>') if p["modelos"] else f"<p>Sirve para {esc(MARCAS[p['marca']]['equipos'])}. Compara el código de tu filtro usado.</p>"),
                ("Preguntas frecuentes", faq_html(fq))]
        pagina(f"/referencia/{s}/", f"Filtro {a} para nevera: es el {N} {r} | Tu Filtro Nevecón", f"El código {a} corresponde al filtro {N} {r} para nevera. {cop(p['precio'])} con envío gratis a todo Colombia.",
               doc(cr, f"Código {a}", f"Filtro {a}: equivale al {N} {r}", f"<b>{esc(a)}</b> es otro nombre del filtro de agua {esc(N)} <b>{esc(r)}</b>.", secs, p), jsonld=(crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.7")
cr = [("Inicio", "/"), ("Códigos de filtros", "/referencias/")]
filas = "".join(f'<tr><td><b>{esc(a)}</b></td><td><a href="/referencia/{s}/">{esc(p["marca_n"])} {esc(p["ref"])}</a></td><td>{cop(p["precio"])}</td></tr>' for a, s, p in sorted(ALIAS, key=lambda x: x[0]))
pagina("/referencias/", "Códigos y referencias de filtros de nevera: guía de equivalencias", "Tabla de códigos de filtros de agua para nevera Samsung, LG y Whirlpool y a qué referencia equivale cada uno.",
       encab(cr, "Glosario", "Códigos y equivalencias de filtros de nevera", "Un mismo filtro se conoce con varios códigos. Busca el tuyo en la tabla.") + sc("Tabla de equivalencias", f'<div class="tw"><table class="t m"><thead><tr><th>Código</th><th>Es el filtro</th><th>Precio</th></tr></thead><tbody>{filas}</tbody></table></div>'),
       jsonld=(crumbs_ld(cr),), prio="0.7")

# ---- modelos de nevecón ----
vm, MODELOS = set(), []
for p in PROD.values():
    for mo in p["modelos"]:
        s = slug(mo)
        if s in vm: continue
        vm.add(s); MODELOS.append((mo, s, p))
        N, r = p["marca_n"], p["ref"]
        cr = [("Inicio", "/"), ("Modelos", "/nevecon/"), (f"{N} {mo}", f"/nevecon/{s}/")]
        fq = [(f"¿Qué filtro usa la nevera {N} {mo}?", f"Según el catálogo, la {mo} usa el filtro {r}. Igual, compara con el código de tu filtro usado."), ("¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador lo pida.")]
        hermanos = [q for q in por_marca(p["marca"]) if q["pid"] != p["pid"]]
        secs = [(f"El filtro de la {N} {mo}", f'<p>Para la nevera {esc(N)} <b>{esc(mo)}</b> el filtro que corresponde es el <a href="/{p["slug"]}/"><b>{esc(r)}</b></a> ({esc(p["nombre"])}), según el catálogo de compatibilidades.</p>'),
                ("Señales de que toca cambiarlo", "<ul><li>El agua huele o sabe distinto.</li><li>Sale con menos presión.</li><li>El hielo sale turbio o con olor.</li><li>Se encendió la luz de filtro.</li><li>Pasaron 6 meses desde el último cambio.</li></ul>"),
                (f"Cambiarlo en tu {mo}", "<ol><li>Ubica el compartimento (revisa el manual: varía por modelo).</li><li>Gira y retira el filtro usado.</li><li>Instala el nuevo hasta que asegure.</li><li>Purga agua unos minutos y reinicia el indicador.</li></ol>"),
                ("Antes de pagar", f"<p>Compara el código de tu filtro usado con <b>{esc(r)}</b>" + (f' (otros códigos: {esc(", ".join(p["alias"][:4]))})' if p["alias"] else "") + f". Si no coincide, foto por WhatsApp al {TELH}. Envío gratis a todo Colombia.</p>"),
                ("Ficha del filtro " + r, ficha_dl(p)), (f"Cómo instalar el {r} en tu {mo}", instalacion_html(p)),
                (f"Otros modelos que usan el {r}", ("<p>" + ", ".join(f'<a href="/nevecon/{slug(x)}/">{esc(x)}</a>' for x in p["modelos"] if x != mo) + ".</p>") if len(p["modelos"]) > 1 else f"<p>En el catálogo, la {esc(mo)} es el modelo listado para este filtro.</p>"),
                (f"Otros filtros {N}", "<p>" + ", ".join(f'<a href="/{q["slug"]}/">{esc(q["ref"])}</a>' for q in hermanos) + ".</p>"), ("Preguntas frecuentes", faq_html(fq))]
        pagina(f"/nevecon/{s}/", f"Filtro para nevera {N} {mo}: usa el {r} | Envío gratis", f"La nevera {N} {mo} usa el filtro {r}: {cop(p['precio'])} con envío gratis a todo Colombia. Instalación y compatibilidad.",
               doc(cr, f"{N} {mo}", f"Filtro de agua para la nevera {N} {mo}", f"La {esc(mo)} usa el filtro <b>{esc(r)}</b>.", secs, p), jsonld=(crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.7")
cr = [("Inicio", "/"), ("Modelos de nevecón", "/nevecon/")]
bloques = "".join(sc(f"Modelos {v['nombre']}", '<ul class="chips">' + "".join(f'<li><a href="/nevecon/{s}/">{esc(mo)} <small>· {esc(p["ref"])}</small></a></li>' for mo, s, p in MODELOS if p["marca"] == m) + "</ul>", alt=(i % 2 == 1)) for i, (m, v) in enumerate(MARCAS.items()) if any(p["marca"] == m for _, _, p in MODELOS))
pagina("/nevecon/", f"Modelos de nevecón y su filtro de agua: {len(MODELOS)} modelos Samsung, LG y Whirlpool", "Busca el modelo de tu nevecón Samsung, LG o Whirlpool y descubre qué filtro de agua usa.", encab(cr, "Compatibilidad", "Qué filtro usa cada modelo de nevecón", f"{len(MODELOS)} modelos con su filtro según el catálogo. Toca el tuyo.") + bloques
       + sc("¿Tu modelo no aparece?", f"<p>El catálogo no lista todos los modelos del mercado. Si el tuyo no está, compara el código impreso en tu filtro usado con el de nuestras fichas o escríbenos por WhatsApp al {TELH} con una foto de la etiqueta del modelo; te confirmamos antes de que pagues.</p><p>También puedes mirar el <a href='/referencias/'>glosario de códigos</a> y el <a href='/comparar-filtros/'>comparador de filtros</a>.</p>")
       + sc("Preguntas frecuentes", faq_html(FQ[:5]), alt=True),
       actual="/nevecon/", jsonld=(crumbs_ld(cr),), prio="0.8")
# ---- comparador ----
cr = [("Inicio", "/"), ("Comparar filtros", "/comparar-filtros/")]
filas = "".join(f'<tr><td><a href="/{p["slug"]}/"><b>{esc(p["marca_n"])} {esc(p["ref"])}</b></a></td><td>{"Externo" if p["ubic"] == "externo" else "Interno"}</td><td>{esc(", ".join(p["alias"][:3]) or "—")}</td><td>{len(p["modelos"]) or "—"}</td><td><b>{cop(p["precio"])}</b></td></tr>' for p in sorted(TODOS, key=lambda x: (x["marca"], x["precio"])))
pagina("/comparar-filtros/", f"Comparar filtros de agua para nevera: {len(TODOS)} referencias y precios", f"Tabla comparativa de {len(TODOS)} filtros de agua para nevera Samsung, LG y Whirlpool: tipo, códigos, modelos compatibles y precio. Envío gratis.",
       encab(cr, "Comparador", "Compara todos los filtros", "Tipo, códigos alternos, modelos y precio en una sola tabla. Todos con envío gratis.") + sc("Tabla comparativa", f'<div class="tw"><table class="t m"><thead><tr><th>Filtro</th><th>Tipo</th><th>Otros códigos</th><th>Modelos listados</th><th>Precio</th></tr></thead><tbody>{filas}</tbody></table></div>')
       + sc("Cómo elegir", "<p>Mira el código de tu filtro usado: si coincide con una fila, ese es. Si no, busca el modelo de tu nevera en <a href='/nevecon/'>la lista de modelos</a> o escríbenos por WhatsApp.</p>", alt=True)
       + sc("Interno o externo", "<p>Los internos se alojan dentro de la nevera; los externos se conectan a la manguera de agua. Si tu equipo trae compartimento de filtro, compra el interno de tu referencia; si no, el externo resuelve. Más en la <a href='/guias/filtro-interno-vs-externo/'>guía interno vs externo</a>.</p>")
       + sc("Preguntas frecuentes", faq_html(FQ[:5])),  jsonld=(crumbs_ld(cr),), prio="0.7")

# ================================================================ CIUDADES ===================================================================
INTROS = ["Si estás en {c}, tu filtro llega a la puerta de tu casa: lo despachamos por transportadora y no pagas envío.",
          "Pedir el filtro de tu nevecón desde {c} es sencillo: eliges la referencia, pagas como prefieras y esperas la guía en tu correo.",
          "{c} hace parte de nuestra cobertura. Enviamos filtros para Samsung, LG y Whirlpool sin costo de envío.",
          "¿Buscas filtro para tu nevera en {c}? Aquí lo recibes sin salir: envío gratis y pago en línea o al recibir.",
          "Llevamos filtros de agua nuevos a {c} con envío gratis, para que no dependas de conseguirlos en tiendas de la zona.",
          "Desde {c} puedes comprar el filtro exacto de tu nevecón y recibirlo con número de guía, sin pagar flete."]
CONSEJOS = ["Cambia el filtro cada 6 meses; antes si el agua sabe o huele distinto.", "Deja correr agua unos minutos después de instalar el filtro nuevo.", "Anota la fecha del cambio y agenda el siguiente a 6 meses.", "Reinicia la luz del filtro al instalar el nuevo.", "Confirma el código del filtro usado antes de comprar el repuesto."]
PARAS = ["Los pedidos para {c} salen por transportadora cuando se aprueba el pago. En {dep} cubrimos {n} municipios{prin}. Para {c} estimamos {dd} días hábiles, con guía de seguimiento en tu correo; el tiempo real puede variar con la transportadora, la temporada y el estado de las vías.",
         "¿Cómo llega el filtro a {c}? Lo despachamos desde nuestro centro de envío a la transportadora que cubre {dep}. Estimamos {dd} días hábiles para {c}{prin2}. Apenas sale tu pedido recibes el número de guía por correo para seguirlo.",
         "Enviar a {c} ({dep}) no tiene costo para ti. El tiempo estimado es de {dd} días hábiles contados desde que se aprueba el pago{prin2}. Si pagas al recibir, tendrás el efectivo listo cuando llegue la transportadora.",
         "{c} está dentro de los {n} municipios de {dep} a los que enviamos{prin}. La entrega estimada es de {dd} días hábiles; si necesitas el filtro con urgencia, escríbenos al {tel} y revisamos opciones."]
PASOS_C = ["<ol><li><b>Identifica tu filtro:</b> código del filtro usado o modelo de la nevera.</li><li><b>Agrégalo al carrito</b> y selecciona {c} como ciudad.</li><li><b>Elige el pago:</b> en línea con Wompi o al recibir.</li><li><b>Sigue tu pedido</b> con la guía que llega al correo.</li></ol>",
           "<ol><li>Busca tu referencia en la tienda o en <a href='/nevecon/'>modelos de nevecón</a>.</li><li>Pulsa «Comprar ahora» y escribe tus datos de entrega en {c}.</li><li>Decide cómo pagar en el último paso.</li><li>Recibe el filtro y cámbialo siguiendo la guía de instalación.</li></ol>",
           "<ol><li>Confirma con una foto por WhatsApp si dudas de la referencia.</li><li>Agrega el filtro al carrito.</li><li>Completa tu dirección en {c} y el método de pago.</li><li>Espera la guía de seguimiento en tu correo.</li></ol>"]
TIPS_C = ["Si el agua de tu casa en {c} trae sedimentos, adelanta el cambio del filtro antes de los 6 meses.", "Guarda el empaque del filtro nuevo hasta confirmar que quedó bien instalado.", "Pide a quien reciba el paquete en {c} que lo revise antes de firmar la entrega.",
          "Si cambias de casa dentro de {dep}, llévate el filtro usado como referencia para el próximo pedido.", "Ten a mano el modelo de tu nevera cuando escribas por WhatsApp: acelera la respuesta.", "Agenda un recordatorio a 6 meses para el próximo cambio de filtro.",
          "Antes de pagar, compara el código del filtro usado con el de la ficha del producto.", "Un filtro nuevo se purga dejando correr agua del dispensador unos minutos."]
FRASES_C = ["filtro de agua para nevera en {c}", "filtro de nevecón en {c}", "comprar filtro de nevera en {c}", "repuesto de filtro de agua para nevera {c}", "filtro Samsung para nevera en {c}", "filtro LG para nevera en {c}", "filtro Whirlpool EveryDrop en {c}",
            "filtro externo para nevera en {c}", "cambiar el filtro de la nevera en {c}", "filtro de nevera contra entrega en {c}", "dónde conseguir filtro de agua para nevera en {c}", "filtro para nevera con dispensador en {c}"]
ORDENES = [(0, 1, 2), (1, 0, 2), (2, 1, 0)]
mun_url = {m["label"]: f"/filtros-para-nevera-en-{m['slug']}/" for m in MUN}
dep_slug = {d: slug(d) for d in DEPS}
for mu in MUN:
    c = mu["label"]; s = mu["slug"]; dd = dias_de(c); dep = mu["d"]; principal = mu["main"]
    vecinos = [x for x in MUN_DEP[dep] if x["label"] != c]
    k0 = sum(ord(ch) for ch in s) % max(1, len(vecinos)); vec = (vecinos[k0:] + vecinos[:k0])[:14]
    intro = T.pick("i" + c, INTROS).format(c=c); cons = T.pick("c" + c, CONSEJOS, 3)
    fq = [(f"¿En cuánto tiempo llega un filtro a {c}?", f"A {c} suele llegar en unos {dd} días hábiles después de aprobado el pago. Es un estimado: depende de la transportadora y de la vía. Te enviamos la guía por correo."),
          (f"¿Cuánto cuesta el envío a {c}?", "Nada: el envío es gratis."),
          (f"¿Puedo pagar al recibir en {c}?", "Sí. En el último paso eliges pago contra entrega (efectivo a la transportadora) o pago en línea con Wompi."),
          (f"¿Qué filtros hay para enviar a {c}?", "Internos y externos para Samsung, LG y Whirlpool: HAF-CIN, HAF-QIN, Aqua-Pure Plus, LT1000P, LT700P, LT800P, LT500P, LT600P, EveryDrop 1 a 5 y los externos."),
          (f"¿Cómo sé cuál filtro le sirve a mi nevera en {c}?", f"Lee el código del filtro usado o el modelo de la nevera (etiqueta interior). Si no lo encuentras, foto por WhatsApp al {TELH}."),
          (f"¿Tienen garantía los filtros enviados a {c}?", "Sí: garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto con el filtro sin instalar y en su empaque.")]
    if not principal: fq = [fq[0], fq[1], fq[2], fq[4]]
    cr = [("Inicio", "/"), ("Cobertura", "/ciudades/"), (dep, f"/cobertura/{dep_slug[dep]}/"), (c, mun_url[c])]
    ficha_envio = f'<dl class="dl"><div><dt>Municipio</dt><dd>{esc(c)}</dd></div><div><dt>Departamento</dt><dd>{esc(dep)}</dd></div><div><dt>Entrega estimada</dt><dd>{dd} días hábiles</dd></div><div><dt>Costo de envío</dt><dd>$0 (gratis)</dd></div><div><dt>Pago</dt><dd>En línea o al recibir</dd></div><div><dt>Guía de seguimiento</dt><dd>Por correo</dd></div></dl>'
    cerca = sc(f"Otros municipios de {dep} a donde enviamos", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[x["label"]]}">{esc(x["label"])}</a></li>' for x in vec) + f'<li><a href="/cobertura/{dep_slug[dep]}/"><b>Todo {esc(dep)}</b></a></li></ul>', alt=True)
    marcas_c = ('<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-para-nevera-en-{s}/">Filtros {v["nombre"]} en {esc(c)}</a></li>' for m, v in MARCAS.items()) + "</ul>") if principal else ('<ul class="chips">' + "".join(f'<li><a href="/filtros-{m}/">Filtros {v["nombre"]} para enviar a {esc(c)}</a></li>' for m, v in MARCAS.items()) + "</ul>")
    prin_dep = [x["label"] for x in MUN_DEP[dep] if x["main"] and x["label"] != c][:4]
    prin = (", entre ellos " + ", ".join(prin_dep)) if prin_dep else ""
    prin2 = (f" (como referencia, en {', '.join(prin_dep[:2])} es similar)") if prin_dep else ""
    par = T.pick("e" + s, PARAS).format(c=esc(c), dep=esc(dep), n=len(MUN_DEP[dep]), dd=dd, prin=esc(prin), prin2=esc(prin2), tel=TELH)
    fr = [f.format(c=c) for f in T.pick("f" + s, FRASES_C, 6)]
    bus = (f"<p>Quienes buscan «{esc(fr[0])}» o «{esc(fr[1])}» llegan a la misma solución: filtros nuevos para Samsung, LG y Whirlpool, internos y externos. "
           f"Revisa el código de tu filtro usado ({esc(', '.join(p_['ref'] for p_ in TODOS[:4]))}…) o el modelo de tu nevera; si no lo encuentras, escríbenos por WhatsApp al {TELH}.</p>"
           '<ul class="chips">' + "".join(f'<li><a href="/{p_["slug"]}/">Filtro {esc(p_["ref"])} en {esc(c)}</a></li>' for p_ in T.pick("r" + s, TODOS, 6)) + "</ul>"
           f"<p>Otras búsquedas frecuentes: {esc('; '.join(fr[2:]))}.</p>")
    pasos_c = T.pick("p" + s, PASOS_C).format(c=esc(c))
    tips = "<ul>" + "".join(f"<li>{esc(x.format(c=c, dep=dep))}</li>" for x in T.pick("t" + s, TIPS_C, 4)) + "</ul>"
    bl = [sc(f"Cómo es el envío a {c}", f"<p>{par}</p>"), sc(f"Compra por marca en {c}", marcas_c + bus, alt=True), sc(f"Comprar desde {c}, paso a paso", pasos_c + tips)]
    o = ORDENES[sum(ord(ch) for ch in s) % 3]
    cu = (encab(cr, f"Envío a {c}, {dep}", f"Filtros de agua para nevera en {c}", f"{esc(intro)} Entrega estimada: <b>{dd} días hábiles</b>.")
          + sc(f"Datos de envío a {c}", ficha_envio) + lista(TODOS) + "".join(bl[i] for i in o)
          + cerca + sc(f"Preguntas de quienes compran en {c}", faq_html(fq)))
    pagina(mun_url[c], (f"Filtros para nevera en {c} | Envío gratis · Tu Filtro Nevecón" if principal else f"Filtros de agua para nevera en {c} ({dep}) | Envío gratis"), f"Compra filtros de agua para nevera en {c}, {dep}: Samsung, LG y Whirlpool. Envío gratis, entrega estimada {dd} días hábiles, pago en línea o al recibir.", cu, jsonld=(crumbs_ld(cr), faq_ld(fq), {"@context": "https://schema.org", "@type": "WebPage", "@id": DOM + mun_url[c], "url": DOM + mun_url[c], "name": f"Filtros para nevera en {c}", "inLanguage": "es-CO", "isPartOf": {"@id": DOM + "/#tienda"},
                                                      "about": {"@type": "Service", "name": f"Venta y envío de filtros de agua para nevera en {c}", "serviceType": "Envío de filtros de agua", "provider": {"@id": DOM + "/#tienda"}, "areaServed": {"@type": "City", "name": c, "containedInPlace": {"@type": "AdministrativeArea", "name": dep}}}}), prio="0.7" if principal else "0.5")
    for m, v in (MARCAS.items() if principal else ()):
        N = v["nombre"]; ps = por_marca(m)
        cr2 = cr[:3] + [(c, mun_url[c]), (f"Filtros {N}", f"/filtro-{m}-para-nevera-en-{s}/")]
        refs = ", ".join(p["ref"] for p in ps[:4])
        fq2 = [(f"¿Envían filtros {N} a {c}?", f"Sí, con envío gratis. Suele llegar en unos {dd} días hábiles, con guía por correo."), (f"¿Cuánto vale un filtro {N} en {c}?", f"Entre {cop(min(p['precio'] for p in ps))} y {cop(max(p['precio'] for p in ps))}; el precio es el mismo en todo el país.")]
        otras = '<ul class="chips">' + "".join(f'<li><a href="/filtro-{mm}-para-nevera-en-{s}/">Filtros {vv["nombre"]} en {esc(c)}</a></li>' for mm, vv in MARCAS.items() if mm != m) + f'<li><a href="{mun_url[c]}">Todos los filtros en {esc(c)}</a></li></ul>'
        cu2 = (encab(cr2, f"{N} · {c}", f"Filtro de agua {N} para nevera en {c}", f"Filtros {esc(N)} con envío gratis a {esc(c)} (entrega estimada {dd} días hábiles). {esc(T.pick('p' + m + c, INTROS).format(c=c))}")
               + lista(ps)
               + sc(f"Referencias {N} para enviar a {c}", '<div class="tw"><table class="t m"><thead><tr><th>Filtro</th><th>Tipo</th><th>Modelos listados</th><th>Precio</th></tr></thead><tbody>' + "".join(f'<tr><td><a href="/{q["slug"]}/"><b>{esc(q["ref"])}</b></a></td><td>{"Externo" if q["ubic"] == "externo" else "Interno"}</td><td>{esc(", ".join(q["modelos"][:3]) or "Consúltanos")}</td><td><b>{cop(q["precio"])}</b></td></tr>' for q in ps) + "</tbody></table></div>"
                  f"<p>Todos llegan a {esc(c)} con envío gratis y entrega estimada de {dd} días hábiles.</p>", alt=True)
               + sc(f"Cambiar el filtro de tu nevera {N} en {c}", f"<p>Cambiarlo toma pocos minutos: gira el filtro usado hasta liberarlo, instala el nuevo hasta que asegure y deja correr agua del dispensador unos minutos. La posición del compartimento varía entre modelos {esc(N)}; revisa el manual o mira la <a href=\"/guias/{T.GUIAS[5 + list(MARCAS).index(m)][0]}/\">guía de cambio de filtro {esc(N)}</a>.</p>")
               + sc("Otras marcas", otras) + sc(f"Preguntas sobre filtros {N} en {c}", faq_html(fq2)))
        pagina(f"/filtro-{m}-para-nevera-en-{s}/", f"Filtro {N} para nevera en {c} | Envío gratis", f"Filtros de agua {N} para nevera en {c}: {refs}. Envío gratis, entrega estimada {dd} días hábiles.", cu2, jsonld=(crumbs_ld(cr2), faq_ld(fq2)), prio="0.65")

for dep in DEPS:
    ms = MUN_DEP[dep]; ds = dep_slug[dep]
    cr = [("Inicio", "/"), ("Cobertura", "/ciudades/"), (dep, f"/cobertura/{ds}/")]
    prin = [m for m in ms if m["main"]]
    dmin = min(m["dias"] for m in ms); dmax = max(m["dias"] for m in ms)
    fq = [(f"¿Envían filtros de nevera a {dep}?", f"Sí, a los {len(ms)} municipios de {dep} que tenemos en cobertura, con guía de seguimiento."),
          (f"¿En cuánto llega a {dep}?", f"Entre {dmin} y {dmax + 2} días hábiles según el municipio, tras aprobar el pago."),
          ("¿Tiene costo el envío?", "No, es gratis."), (f"¿Puedo pagar al recibir en {dep}?", "Sí, o en línea con Wompi: tú eliges en el último paso.")]
    cu = (encab(cr, f"Departamento · {dep}", f"Filtros de agua para nevera en {dep}", f"Envío gratis a {len(ms)} municipios de {esc(dep)}. Pagas en línea o al recibir.")
          + (sc(f"Ciudades principales de {dep}", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[m["label"]]}"><b>{esc(m["label"])}</b></a></li>' for m in prin) + "</ul>") if prin else "")
          + sc(f"Todos los municipios de {dep}", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[m["label"]]}">{esc(m["label"])}</a></li>' for m in ms) + "</ul>", alt=True)
          + sc(f"Cómo es el envío a {dep}", f"<p>Despachamos a {len(ms)} municipios de {esc(dep)}" + (f", incluidas {esc(', '.join(m['label'] for m in prin[:5]))}" if prin else "") + f". La entrega estimada va de {dmin} a {dmax + 2} días hábiles según el municipio y siempre incluye guía de seguimiento por correo. El envío no tiene costo y puedes pagar en línea o al recibir.</p>", alt=True)
          + sc(f"Pedir desde {dep}, paso a paso", T.pick('d' + dep, PASOS_C).format(c=esc(dep)))
          + sc(f"Los filtros más pedidos para {dep}", fila(TODOS[:6])) + sc(f"Preguntas sobre envíos a {dep}", faq_html(fq)))
    pagina(f"/cobertura/{ds}/", f"Filtros para nevera en {dep}: envío gratis a {len(ms)} municipios", f"Filtros de agua para nevera Samsung, LG y Whirlpool con envío gratis a {len(ms)} municipios de {dep}. Pago en línea o al recibir.", cu, jsonld=(crumbs_ld(cr), faq_ld(fq)), prio="0.6")
cr = [("Inicio", "/"), ("Cobertura", "/ciudades/")]
cu = (encab(cr, "Cobertura nacional", "Envío gratis de filtros de nevera a toda Colombia", f"{NMUN} municipios en {len(DEPS)} departamentos. Escoge el tuyo y mira cuánto tarda.")
      + sc("Ciudades principales", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[m["label"]]}"><b>{esc(m["label"])}</b></a></li>' for m in MUN if m["main"]) + "</ul>")
      + sc("Escoge tu departamento", '<ul class="chips">' + "".join(f'<li><a href="/cobertura/{dep_slug[d]}/">{esc(d)} <small>({len(MUN_DEP[d])})</small></a></li>' for d in DEPS) + "</ul>", alt=True))
pagina("/ciudades/", "Cobertura: envío gratis de filtros para nevera a toda Colombia", f"Enviamos filtros de agua para nevera Samsung, LG y Whirlpool sin costo a {NMUN} municipios de Colombia. Mira el tiempo de entrega del tuyo.", cu, actual="/ciudades/", jsonld=(crumbs_ld(cr),), prio="0.8")

# ================================================================ GUÍAS Y PÁGINAS DE AYUDA ===================================================
for slug_g, ti, h1, de, secs in T.GUIAS:
    cr = [("Inicio", "/"), ("Guías", "/guias/"), (h1, f"/guias/{slug_g}/")]
    otras = '<ul class="chips">' + "".join(f'<li><a href="/guias/{g[0]}/">{esc(g[2])}</a></li>' for g in T.GUIAS if g[0] != slug_g)[:3000] + "</ul>"
    secs = list(secs) + [("Dónde conseguir el filtro", f"<p>En Tu Filtro Nevecón encuentras filtros nuevos para Samsung, LG y Whirlpool, internos y externos, con envío gratis a todo Colombia. Busca por <a href='/nevecon/'>modelo</a>, por <a href='/referencias/'>código</a> o escríbenos por WhatsApp al {TELH}.</p>"), ("Preguntas relacionadas", faq_html(FQ[:5]))]
    pagina(f"/guias/{slug_g}/", ti, de, doc(cr, "Guía", h1, esc(de), secs, TODOS[0], otras), jsonld=(crumbs_ld(cr), {"@context": "https://schema.org", "@type": "Article", "headline": h1, "inLanguage": "es-CO", "datePublished": HOY, "dateModified": HOY, "author": {"@type": "Organization", "name": NOM}, "publisher": {"@id": DOM + "/#tienda"}, "mainEntityOfPage": DOM + f"/guias/{slug_g}/"}), prio="0.6")
cr = [("Inicio", "/"), ("Guías", "/guias/")]
pagina("/guias/", "Guías para el filtro de agua de tu nevera | Tu Filtro Nevecón", "Guías claras para escoger, instalar y cuidar el filtro de agua de tu nevecón Samsung, LG o Whirlpool.", encab(cr, "Aprende", "Guías para el filtro de agua de tu nevera", "Respuestas simples para escoger, cambiar y cuidar tu filtro.") + sec("Todas las guías", '<div class="gcards">' + "".join(f'<a class="gc" href="/guias/{g[0]}/"><b>{esc(g[2])}</b><span>{esc(g[3])}</span><em>Leer →</em></a>' for g in T.GUIAS) + "</div>"), actual="/guias/", jsonld=(crumbs_ld(cr),), prio="0.6")
allfq = FQ + [("¿Qué hago si mi modelo no aparece en la lista?", f"No significa que el filtro no le sirva. Escríbenos por WhatsApp al {TELH} con una foto del filtro usado o de la etiqueta del modelo."), ("¿Puedo comprar varios filtros en un pedido?", "Sí, agrégalos al carrito. El envío sigue siendo gratis."), ("¿Dónde veo el estado de mi pedido?", "Te enviamos la guía de la transportadora a tu correo; con ella sigues el envío."), ("¿Cómo contacto a la tienda?", f"Por teléfono o WhatsApp al {TELH}.")]
cr = [("Inicio", "/"), ("Preguntas frecuentes", "/preguntas-frecuentes/")]
pagina("/preguntas-frecuentes/", "Preguntas frecuentes sobre filtros de agua para nevera y envíos", "Respuestas sobre qué filtro lleva tu nevera, precios, envío gratis, pago contra entrega, tiempos y garantía.", encab(cr, "Ayuda", "Preguntas frecuentes") + sc("Lo que más nos preguntan", faq_html(allfq)), jsonld=(crumbs_ld(cr), faq_ld(allfq)), prio="0.6")
cu = (encab([("Inicio", "/"), ("Quiénes somos", "/quienes-somos/")], "Nosotros", "Quiénes somos", "Una tienda en línea enfocada en un solo problema: que encuentres el filtro correcto para tu nevecón.")
      + sc("Qué hacemos", "<p>Vendemos filtros de agua nuevos, internos y externos, para neveras y nevecones Samsung, LG y Whirlpool, con envío gratis a todo Colombia, y te ayudamos a identificar la referencia correcta antes de que pagues.</p>")
      + sc("Cómo trabajamos", f"<ul><li>Pago en línea con Wompi o al recibir.</li><li>Envío gratis por transportadora, con guía.</li><li>Garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto.</li><li>Atención por teléfono y WhatsApp: {TELH}.</li></ul>", alt=True)
      + sc("Qué vendemos", "<p>Filtros para <a href=\"/filtros-samsung/\">Samsung</a> (HAF-CIN, HAF-QIN, Aqua-Pure Plus), <a href=\"/filtros-lg/\">LG</a> (LT1000P, LT700P, LT800P, LT500P, LT600P) y <a href=\"/filtros-whirlpool/\">Whirlpool</a> (EveryDrop 1 a 5), además de <a href=\"/filtros-externos/\">filtros externos</a>.</p>")
      + sc("Sobre las marcas", "<p>Somos un comercio independiente. Samsung, LG y Whirlpool son marcas registradas de sus dueños; las nombramos solo para indicar compatibilidad. No somos su canal oficial.</p>", alt=True)
      + sc("Nuestros compromisos", "<ul><li>Precios visibles y sin cargos ocultos: el envío es gratis.</li><li>Si hay duda de compatibilidad, la resolvemos contigo antes de despachar.</li><li>Cumplimos la garantía legal y el derecho de retracto.</li><li>Atendemos a todo Colombia desde un solo canal de contacto.</li></ul>")
      + sc("Preguntas frecuentes", faq_html(FQ[:5]), alt=True))
pagina("/quienes-somos/", "Quiénes somos | Tu Filtro Nevecón, filtros de agua para nevera", "Tienda en línea colombiana de filtros de agua para nevecones Samsung, LG y Whirlpool con envío gratis.", cu, prio="0.4")


def info(ruta, ti, de, h1, lead, secs, kick="Ayuda"):
    cr = [("Inicio", "/"), (h1, ruta)]
    pagina(ruta, ti, de, doc(cr, kick, h1, lead, secs, TODOS[0]), jsonld=(crumbs_ld(cr),), prio="0.5")


info("/como-comprar/", "Cómo comprar tu filtro de agua para nevera en línea", "Paso a paso para comprar tu filtro de agua para nevera: escoger la referencia, pagar con Wompi o al recibir y seguir el envío.", "Cómo comprar tu filtro", "Toma pocos minutos y pagas como prefieras.",
     [("Paso a paso", "<ol><li><b>Encuentra tu filtro</b> con el buscador, por marca, por modelo o con el buscador de la portada.</li><li><b>Confirma la referencia:</b> debe coincidir con tu filtro usado o con el modelo de tu nevera.</li><li><b>Agrégalo al carrito</b> y escoge tu ciudad.</li><li><b>Elige cómo pagar:</b> en línea (Wompi) o al recibir.</li><li><b>Recibe la guía</b> por correo y sigue tu pedido.</li></ol>"),
      ("¿No sabes cuál es?", f"<p>Envía por WhatsApp al <b>{TELH}</b> una foto del filtro usado o de la etiqueta del modelo. Te confirmamos antes de que pagues.</p>"),
      ("Formas de pago", "<ul><li><b>Wompi:</b> tarjeta débito o crédito, PSE, Nequi y botón Bancolombia.</li><li><b>Contra entrega:</b> efectivo a la transportadora al recibir.</li></ul>")])
info("/envios-y-entregas/", "Envíos gratis de filtros para nevera a toda Colombia", "Cómo enviamos: envío gratis, tiempos por ciudad, guía por correo y pago contra entrega.", "Envíos y entregas", f"Despachamos a {NMUN} municipios, sin costo de envío.",
     [("Tiempos y costo", "<ul><li>Costo de envío: <b>$0</b>, gratis en todos los filtros.</li><li>Ciudades principales: <b>2 a 4 días hábiles</b> después de aprobado el pago; otros municipios pueden tardar algo más.</li><li>Guía de seguimiento por correo.</li></ul>"),
      ("Pago contra entrega", "<p>Elige pagar al recibir y entregas el efectivo a la transportadora. Te confirmamos el pedido por teléfono o WhatsApp.</p>"),
      ("Busca tu departamento", '<ul class="chips">' + "".join(f'<li><a href="/cobertura/{dep_slug[d]}/">{esc(d)}</a></li>' for d in DEPS) + "</ul>")])
info("/contacto/", "Contacto | Tu Filtro Nevecón: teléfono y WhatsApp", f"Escríbenos o llámanos al {TELH} para confirmar el filtro de tu nevera, el envío o tu pedido.", "Contacto", f"Atención por teléfono y WhatsApp: {TELH}.",
     [("Cómo contactarnos", f'<ul><li><b>Teléfono y WhatsApp:</b> <a href="tel:+{WA}">{TELH}</a> · <a href="https://wa.me/{WA}">escribir por WhatsApp</a></li><li><b>Pedidos:</b> los confirmamos por teléfono o WhatsApp y te enviamos la guía por correo.</li></ul>'),
      ("Para ayudarte más rápido", "<p>Envíanos la <b>marca</b> de tu nevera, el <b>modelo</b> (etiqueta interior) o una foto del filtro usado, y tu <b>ciudad</b>.</p>"), ("Preguntas frecuentes", faq_html(FQ[:5]))])
w("404.html", '<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página no encontrada | Tu Filtro Nevecón</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/tn.css"></head><body><main class="w" style="padding:70px 0"><h1>No encontramos esa página</h1><p>Busca tu filtro en la <a href="/">tienda</a> o escríbenos por <a href="https://wa.me/' + WA + '">WhatsApp</a>.</p></main></body></html>')

# ================================================================ archivos de apoyo =========================================================
idx = [{"t": p["nombre"], "u": f"/{p['slug']}/", "k": " ".join([p["ref"]] + p["alias"] + p["modelos"] + [p["marca_n"]]).lower(), "p": p["precio"], "m": p["marca"]} for p in PROD.values()]
for m_ in MARCAS:
    for u_, t_ in SUBS:
        if u_ in SUBS_OK[m_]: idx.append({"t": f"{t_} {MARCAS[m_]['nombre']}", "u": f"/filtros-{m_}/{u_}/", "k": f"{u_.replace('-', ' ')} {t_} {MARCAS[m_]['nombre']} filtro nevera".lower(), "p": 0, "m": m_})
for m_ in MUN: idx.append({"t": f"Filtros para nevera en {m_['label']}", "u": mun_url[m_["label"]], "k": (m_["c"] + " " + m_["d"]).lower(), "p": 0, "m": ""})
w("tn-buscar.json", json.dumps(idx, ensure_ascii=False, separators=(",", ":")))
w("tn-muni.json", json.dumps([[m["label"], m["d"], m["dias"], m["slug"]] + (list(m["coord"]) if m["coord"] else []) for m in MUN], ensure_ascii=False, separators=(",", ":")))
w("tn.js", (AQUI / "tn.js").read_text(encoding="utf-8").replace("__WA__", WA))
w("img/favicon.svg", LOGO.replace("<svg viewBox", '<svg xmlns="http://www.w3.org/2000/svg" viewBox'))
try:
    F1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", 66); F2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
except Exception:
    F1 = F2 = ImageFont.load_default()
og = Image.new("RGB", (1200, 630), (15, 118, 110)); d_ = ImageDraw.Draw(og)
d_.rounded_rectangle((640, 40, 1160, 590), 40, fill=(220, 245, 238)); x = 660
for pid in ("sam-cin-o", "lg-1000-o", "wp-1-o"):
    im = Image.open(OUT / PROD[pid]["img_s"]).convert("RGB"); im.thumbnail((160, 300)); og.paste(im, (x, 160)); x += 170
d_.text((60, 150), "Tu Filtro", font=F1, fill=(255, 253, 248)); d_.text((60, 235), "Nevecón", font=F1, fill=(217, 244, 95))
d_.text((60, 350), "Filtros de agua para nevera", font=F2, fill=(255, 253, 248)); d_.text((60, 395), "Samsung · LG · Whirlpool", font=F2, fill=(220, 245, 238)); d_.text((60, 480), "ENVÍO GRATIS A TODO COLOMBIA", font=F2, fill=(217, 244, 95))
og.save(OUT / "img" / "og.jpg", quality=88)
_lg = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); _d = ImageDraw.Draw(_lg); _d.rounded_rectangle((0, 0, 511, 511), 160, fill=(15, 118, 110, 255))
_d.polygon([(256, 85), (365, 270), (147, 270)], fill=(255, 253, 248, 255)); _d.ellipse((147, 190, 365, 408), fill=(255, 253, 248, 255)); _d.ellipse((372, 60, 450, 138), fill=(217, 244, 95, 255))
_lg.save(OUT / "img" / "logo-512.png")


_IMG = {f"/{p['slug']}/": (f"{DOM}/{p['img']}", p["nombre"]) for p in PROD.values()}


def _sm(lst): return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
                      + "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority>" + (f"<image:image><image:loc>{_IMG[u][0]}</image:loc><image:title>{esc(_IMG[u][1])}</image:title></image:image>" if u in _IMG else "") + "</url>\n" for u, pr in lst) + "</urlset>\n")


_cu = set(mun_url.values()) | {f"/filtro-{mm}-para-nevera-en-{m_['slug']}/" for m_ in MUN if m_["main"] for mm in MARCAS}
_ciu = [(u, pr) for u, pr in PAGS if u in _cu or u.startswith("/cobertura/")]
_ciu_set = {u for u, _ in _ciu}
w("sitemap-tienda.xml", _sm([(u, pr) for u, pr in PAGS if u not in _ciu_set]))
w("sitemap-ciudades.xml", _sm(_ciu))
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<sitemap><loc>{DOM}/{n}</loc><lastmod>{HOY}</lastmod></sitemap>\n" for n in ("sitemap-tienda.xml", "sitemap-ciudades.xml")) + "</sitemapindex>\n")
_x = lambda t: html.escape(str(t), quote=False)
w("google-merchant.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>Tu Filtro Nevecón</title><link>' + DOM + '/</link><description>Filtros de agua para nevecones Samsung, LG y Whirlpool</description>\n' + "".join(
    f"<item><g:id>{_x(p['pid'])}</g:id><g:title>{_x(p['nombre'] + ' para nevera')}</g:title><g:description>{_x('Filtro de agua ' + p['marca_n'] + ' ' + p['ref'] + ' para nevera (' + ('externo' if p['ubic'] == 'externo' else 'interno') + '). Producto nuevo en su empaque. Envío gratis a todo Colombia; pago en línea o contra entrega.')}</g:description><g:link>{DOM}/{p['slug']}/</g:link><g:image_link>{DOM}/{p['img']}</g:image_link><g:availability>in_stock</g:availability><g:price>{p['precio']}.00 COP</g:price><g:condition>new</g:condition><g:brand>{_x(p['marca_n'])}</g:brand><g:mpn>{_x(p['ref'])}</g:mpn><g:identifier_exists>no</g:identifier_exists><g:google_product_category>Home &amp; Garden &gt; Kitchen &amp; Dining &gt; Kitchen Appliance Accessories</g:google_product_category><g:shipping><g:country>CO</g:country><g:service>Estándar</g:service><g:price>0.00 COP</g:price></g:shipping></item>\n" for p in PROD.values()) + "</channel></rss>\n")
w("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin.php\nDisallow: /carrito.php\nDisallow: /gracias.php\nSitemap: {DOM}/sitemap.xml\n")
w("llms.txt", f"# Tu Filtro Nevecón\n> Tienda en línea colombiana de filtros de agua para nevecones y neveras Samsung, LG y Whirlpool. Envío gratis a todo el país; pago con Wompi o contra entrega. Teléfono y WhatsApp {TELH}.\n\n## Productos\n" + "".join(f"- [{p['nombre']}]({DOM}/{p['slug']}/): {cop(p['precio'])}\n" for p in PROD.values()) + "\n## Marcas\n" + "".join(f"- [Filtros {v['nombre']}]({DOM}/filtros-{m}/)\n" + "".join(f"  - [{t} {v['nombre']}]({DOM}/filtros-{m}/{u}/)\n" for u, t in SUBS if u in SUBS_OK[m]) for m, v in MARCAS.items()) + f"\n## Ayuda\n- [Modelos de nevecón]({DOM}/nevecon/)\n- [Comparar filtros]({DOM}/comparar-filtros/)\n- [Cobertura]({DOM}/ciudades/)\n- [Guías]({DOM}/guias/)\n")
HOST = DOM.replace("https://", "")
w(".htaccess", f"RewriteEngine On\nRewriteCond %{{HTTPS}} !=on\nRewriteCond %{{HTTP:X-Forwarded-Proto}} !https\nRewriteCond %{{HTTP_HOST}} !^$\nRewriteRule ^ https://{HOST}%{{REQUEST_URI}} [L,R=301]\nRewriteCond %{{HTTP_HOST}} ^www\\. [NC]\nRewriteRule ^ https://{HOST}%{{REQUEST_URI}} [L,R=301]\nErrorDocument 404 /404.html\nOptions -Indexes\n<IfModule mod_headers.c>\nHeader always set X-Content-Type-Options \"nosniff\"\nHeader always set Referrer-Policy \"strict-origin-when-cross-origin\"\nHeader always set X-Frame-Options \"SAMEORIGIN\"\n</IfModule>\nDirectoryIndex index.html index.php\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml\n</IfModule>\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp \"access plus 1 year\"\nExpiresByType text/css \"access plus 1 month\"\nExpiresByType application/javascript \"access plus 1 month\"\n</IfModule>\n")

# ================================================================ SERVIDOR: pedidos, Wompi (llaves), correo y carrito ======================
BASE = FA / "base"
for f in BASE.rglob("*"):
    if f.is_file() and f.name != "partes.php":
        d = OUT / f.relative_to(BASE); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, d)
lib = (OUT / "api" / "lib.php").read_text(encoding="utf-8")
lib = re.sub(r"'https://script\.google\.com/macros/s/[^']+'", "''", lib)
lib = re.sub(r"\(\(\$h\['clave'\] \?\? ''\) \?: '[^']*'\)", "($h['clave'] ?? '')", lib)
lib = lib.replace("return 'serviciotecnicoyrepuestoscali@gmail.com';", "return '" + D.CORREO_PEDIDOS + "';")
lib = lib.replace("    $ok1 = enviar_correo(correo_destino(), $asunto, $html, $m1);\n    anotar_aviso($p['ref'], $tipo, 'correo', $ok1, (string) $m1);",
                  "    $ok1 = enviar_correo(correo_destino(), $asunto, $html, $m1);\n    anotar_aviso($p['ref'], $tipo, 'correo', $ok1, (string) $m1);\n    $cc = trim((string) (cfg()['correo_copia'] ?? ''));\n    if ($cc !== '' && strtolower($cc) !== strtolower(correo_destino()) && filter_var($cc, FILTER_VALIDATE_EMAIL)) { $okc = enviar_correo($cc, $asunto, $html, $mc); anotar_aviso($p['ref'], $tipo, 'correo copia', $okc, (string) $mc); $ok1 = $ok1 || $okc; }")
lib = lib.replace("'82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", "''")
(OUT / "api" / "lib.php").write_text(lib, encoding="utf-8")
cfgs = (OUT / "api" / "config.sample.php").read_text(encoding="utf-8")
for a, b in (("https://filtrodeaguasamsung.com", DOM), ("Filtro de Agua Samsung Colombia", NOM), ("'correo_remitente' => 'pedidos@filtrosaguanevecones.com'", f"'correo_remitente' => '{D.CORREO_PEDIDOS}'"), ("'host'    => 'smtp.hostinger.com'", "'host'    => 'smtp.gmail.com'"),
             ("Créalo en Hostinger (Correos) con tu dominio.", "Es tu Gmail: los pedidos salen y llegan a este mismo correo."),
             ("Usuario = el correo completo del buzón (pedidos@filtrosaguanevecones.com) y clave = la del buzón. Host de Hostinger: smtp.hostinger.com, puerto 465.", "Usa tu Gmail: en 'clave' pega una «contraseña de aplicación» de Google (Cuenta Google → Seguridad → Verificación en 2 pasos → Contraseñas de aplicaciones), NO tu contraseña normal. Si prefieres un buzón de Hostinger: host smtp.hostinger.com, puerto 465, usuario y clave del buzón."),
             ("'usuario' => 'pedidos@filtrosaguanevecones.com'", f"'usuario' => '{D.CORREO_PEDIDOS}'"), ("pedidos@filtrosaguanevecones.com", f"pedidos@{HOST}"),
             ("'google_verificacion' => '82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", f"'google_verificacion' => '{GSC}'"), ("'gtm' => 'GTM-5WSNHV66'", "'gtm' => ''"), ("738e4767-832d-4e86-89ca-a94d3979fec0", "TU-CLAVE-DE-WEB3FORMS"), ("'whatsapp' => '3054796329'", f"'whatsapp' => '{WA[2:]}'"),
             ("'telefono'  => '305 479 6329'", f"'telefono'  => '{TELH}'"), ("'correo_avisos'    => 'serviciotecnicoyrepuestoscali@gmail.com'", f"'correo_avisos'    => '{D.CORREO_PEDIDOS}',\n    // Segundo correo que también recibe cada pedido (vacío = ninguno)\n    'correo_copia'     => '{D.CORREO_COPIA}'"),
             ("    // Clave para la tarea programada", "    // Envío: gratis en toda la tienda (0). Si algún día quieres cobrarlo, pon aquí la tarifa por pedido en pesos.\n    'envio_tarifa' => 0,\n\n    // Clave para la tarea programada")):
    assert a in cfgs, a
    cfgs = cfgs.replace(a, b)
(OUT / "api" / "config.sample.php").write_text(cfgs, encoding="utf-8")
_cf = cfgs.replace("// Copia este archivo como config.php y llena tus datos. config.php nunca se muestra en la web.", "// ARCHIVO DE CONFIGURACIÓN. Aquí pegas tus llaves de Wompi, la clave del panel y la clave del correo. Nunca se muestra en la web ni se comparte.")
for _a, _b in (("'titular'   => 'Nombre del titular',", "'titular'   => '',"), ("'documento' => 'C.C. o NIT 000.000.000-0',", "'documento' => '',"), ("'direccion' => 'Dirección del negocio',", "'direccion' => '',")):
    assert _a in _cf, _a
    _cf = _cf.replace(_a, _b)
(OUT / "api" / "config.php").write_text(_cf, encoding="utf-8")
pr = {pid: {"nombre": p["nombre"], "ref": p["ref"], "marca": p["marca_n"], "precio": p["precio"], "pack": p["pack"], "slug": p["slug"], "alias": p["alias"], "modelos": p["modelos"], "nota": p["nota"],
            "link_pago": "", "ubic": p["ubic"], "url": p["slug"] + "/", "img": p["img"], "envio": False} for pid, p in PROD.items()}
cat = {"fecha": HOY, "ciudades": [m["label"] for m in MUN] + ["Otro municipio"], "ciudades_dep": {d: [m["label"] for m in MUN_DEP[d]] for d in DEPS}, "dias": DIAS, "rutas_ciudad": [], "marcas": [], "paginas": [], "guias": [], "compat": [], "blog": [], "productos": pr}
(OUT / "api" / "catalogo.php").write_text("<?php\n// Generado por tn_build.py: no lo edites a mano.\nreturn json_decode(<<<'JSON'\n" + json.dumps(cat, ensure_ascii=False) + "\nJSON, true);\n", encoding="utf-8")
(OUT / "data").mkdir(exist_ok=True)
(OUT / "data" / ".htaccess").write_text("Require all denied\n")
(OUT / "api" / ".htaccess").write_text('<FilesMatch "^(config|config\\.sample|lib|catalogo|sitio)\\.php$">\nRequire all denied\n</FilesMatch>\n')
MAPA = {"#1428A0": "#0a58ca", "#1428a0": "#0a58ca", "#2F5FE0": "#0846a3", "#0f1f80": "#0846a3", "#0A1628": "#0f1c2e", "#DCE3F2": "#dde3ea", "#4A5A72": "#7a879a", "#F2F5FC": "#f3f5f8", "#E7ECFB": "#eaf1ff",
        "#8fb0ff": "#ffc72c", "#0b1f6b": "#0f1c2e", "#1a5cff": "#0a58ca", "#38d6ff": "#ffc72c", "#ff4d2e": "#0a58ca", "#ff5a22": "#0a58ca", "#ff8a1f": "#0a58ca", "#0b1a45": "#0f1c2e", "#566287": "#7a879a",
        "#d9e2fa": "#dde3ea", "#e3ecff": "#eaf1ff", "#f1f5ff": "#f3f5f8", "#e6ecff": "#eaf1ff"}
for fcss in ("estilo.css", "pasarela.css"):
    t = (OUT / fcss).read_text(encoding="utf-8")
    for k, v in MAPA.items(): t = t.replace(k, v)
    (OUT / fcss).write_text(t, encoding="utf-8")
(OUT / "tn.css").write_text((AQUI / "tn.css").read_text(encoding="utf-8"), encoding="utf-8")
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
        . '<link rel="stylesheet" href="/estilo.css"><link rel="stylesheet" href="/pasarela.css"><link rel="stylesheet" href="/tn.css"><script src="/tn.js" defer></script><script src="/carrito.js" defer></script>'
        . verificacion_html() . analytics_html() . $extra . '</head><body class="pagina-compra">' . gtm_body_html()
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
