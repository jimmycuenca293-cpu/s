#!/usr/bin/env python3
"""Genera el catálogo de UNA marca (Samsung o LG) sin pasarela de pago: asesoría por WhatsApp y pago contra entrega.
Uso: CB_MARCA=samsung CB_DOM=https://... CB_WA=57... CB_TEL="..." CB_GSC=... python3 cb_build.py <carpeta_salida>"""
import datetime
import hashlib
import html as H
import json
import math
import pathlib
import shutil
import sys
import urllib.parse

import cb_data as D
from cb_data import CFG, DOM, GSC, MUN, NOM, PRE, PROD, PRODS, SITIO, TEL, WA, cop, slug
from PIL import Image, ImageFilter, ImageOps

OUT = pathlib.Path(sys.argv[1]).resolve()
HOY = datetime.date.today().isoformat()
RAIZ = D.RAIZ
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
(OUT / "img").mkdir()
esc = lambda s: H.escape(str(s), quote=True)  # noqa: E731
PAGES = []  # (ruta, prioridad)


def w(ruta, txt):
    p = OUT / ruta
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8")


def pick(key, opts):
    return opts[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(opts)]


# ───────────────────────────── imágenes: tamaño, nitidez y WebP ─────────────────────────────
def prepara(foto, sube, dest):
    """Limpia la foto: recorta los márgenes blancos, la centra en un lienzo cuadrado igual para todas, amplía si es pequeña y afina los bordes."""
    ruta, up = CFG["fotos"][foto]
    im = Image.open(RAIZ / ruta).convert("RGB")
    if up or im.height < 1100:   # fotos pequeñas: se amplían 2× con Lanczos
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    g = im.convert("L").point(lambda v: 255 if v < 244 else 0)   # todo lo que no es blanco
    bb = g.getbbox()
    if bb:
        im = im.crop(bb)
    lado = int(max(im.size) * 1.14)
    lienzo = Image.new("RGB", (lado, lado), (255, 255, 255))
    lienzo.paste(im, ((lado - im.width) // 2, (lado - im.height) // 2))
    im = lienzo.filter(ImageFilter.UnsharpMask(radius=1.4, percent=120, threshold=2))
    for nombre, lado_f in ((f"{dest}.webp", 1000), (f"{dest}-480.webp", 480)):
        t = im.resize((lado_f, lado_f), Image.LANCZOS)
        t.save(OUT / "img" / nombre, "WEBP", quality=90, method=6)
    return im.size


for p in PRODS:
    p["img"], p["img_s"] = f"/img/{p['k']}.webp", f"/img/{p['k']}-480.webp"
    prepara(p["foto"], False, p["k"])

# ───────────────────────────── piezas comunes ─────────────────────────────
WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>'
LOGO = (f'<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="13" fill="{CFG["c"]}"/><path d="M24 8c6 8 10 13 10 18a10 10 0 0 1-20 0c0-5 4-10 10-18z" fill="#fff"/>'
        f'<path d="M19 27a5 5 0 0 0 5 5" stroke="{CFG["c"]}" stroke-width="2.500" fill="none" stroke-linecap="round"/></svg>')


def wa_url(msg):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(msg)


def btn_wa(msg, txt="Pedir asesoría por WhatsApp", cl="btn wa"):
    return f'<a class="{cl}" href="{wa_url(msg)}" target="_blank" rel="noopener">{WA_SVG}{esc(txt)}</a>'


def faq_html(f):
    return "".join(f'<details class="q"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in f)


def faq_ld(f):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in f]}


def bc_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (u, n) in enumerate(items)]}


def crumbs(items):
    return '<nav class="crumbs w" aria-label="Migas de pan">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' if i < len(items) - 1 else esc(n) for i, (u, n) in enumerate(items)) + "</nav>"


ORG = {"@type": ["Organization", "OnlineStore"], "@id": DOM + "/#org", "name": SITIO, "url": DOM + "/", "logo": DOM + "/img/logo.svg", "telephone": "+" + WA,
       "areaServed": {"@type": "Country", "name": "Colombia"}, "sameAs": [f"https://wa.me/{WA}"],
       "description": f"Filtros de agua {NOM} para nevecón con asesoría por WhatsApp y pago contra entrega en toda Colombia."}
w("img/logo.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="512" height="512"><rect width="48" height="48" rx="13" fill="{CFG["c"]}"/><path d="M24 8c6 8 10 13 10 18a10 10 0 0 1-20 0c0-5 4-10 10-18z" fill="#fff"/><path d="M19 27a5 5 0 0 0 5 5" stroke="{CFG["c"]}" stroke-width="2.5" fill="none" stroke-linecap="round"/></svg>')

NAV = (f'<nav class="nav" aria-label="Menú"><a href="/#filtros">Filtros</a><a href="/modelos-de-nevecon/">Mi nevecón</a><a href="/pago-contra-entrega/">Pago contra entrega</a>'
       f'<a href="/ciudades/">Ciudades</a><a href="/preguntas-frecuentes/">Preguntas</a>{btn_wa(f"Hola, necesito asesoría para el filtro de mi nevecón {NOM}", "WhatsApp", "btn wa s")}</nav>')
HEADER = (f'<div class="top"><div class="w"><span><b>Pago contra entrega</b> · pagas cuando recibes tu filtro</span><span>Asesoría por WhatsApp <a href="https://wa.me/{WA}">{esc(TEL)}</a></span></div></div>'
          f'<header class="hd"><div class="w"><a class="logo" href="/">{LOGO}<span>{esc(SITIO)}<small>filtros de agua para nevecón · Colombia</small></span></a>{NAV}</div></header>')

POR_DEP = {}
for m in MUN:
    POR_DEP.setdefault(m["d"], []).append(m)
MAIN = [m for m in MUN if m["main"]]
TOP = [m for m in MAIN if m["c"] in ("Bogotá", "Bogotá D.C.", "Medellín", "Cali", "Barranquilla", "Cartagena de Indias", "Cartagena", "Bucaramanga", "Cúcuta", "Pereira", "Santa Marta", "Ibagué", "Manizales", "Villavicencio")][:12]
if len(TOP) < 8:
    TOP = MAIN[:12]
C_URL = lambda m: f"/{PRE}-en-{m['s']}/"  # noqa: E731
FOOT = (f'<footer><div class="w"><div class="grid g4"><div><a class="logo" href="/" style="color:#fff">{LOGO}<span>{esc(SITIO)}</span></a>'
        f'<p style="margin-top:14px">Filtros de agua {esc(NOM)} para nevecón. Asesoría por WhatsApp y pago contra entrega en Colombia.</p></div>'
        f'<div><h3>Filtros {esc(NOM)}</h3><ul>' + "".join(f'<li><a href="/{p["slug"]}/">{esc(p["corto"])} {esc(p["ref"])}</a></li>' for p in PRODS) + '</ul></div>'
        f'<div><h3>Ayuda</h3><ul><li><a href="/modelos-de-nevecon/">Mi modelo de nevecón</a></li><li><a href="/panel-rojo-cambio-de-filtro/">Panel rojo: cambio de filtro</a></li><li><a href="/cambiar-el-filtro/">Cómo cambiar el filtro</a></li><li><a href="/pago-contra-entrega/">Pago contra entrega</a></li>'
        '<li><a href="/envios/">Envíos y tiempos</a></li><li><a href="/preguntas-frecuentes/">Preguntas frecuentes</a></li><li><a href="/contacto/">Contacto</a></li></ul></div>'
        f'<div><h3>Ciudades</h3><ul>' + "".join(f'<li><a href="{C_URL(m)}">Filtro {esc(NOM)} en {esc(m["c"])}</a></li>' for m in TOP[:8]) + '<li><a href="/ciudades/">Todas las ciudades de Colombia</a></li></ul></div></div>'
        f'<div class="cp"><a href="/terminos/">Términos y condiciones</a> · <a href="/privacidad/">Privacidad</a> · <a href="/garantia-y-retracto/">Garantía y retracto</a> · <a href="/quienes-somos/">Quiénes somos</a><br>'
        f'© {datetime.date.today().year} {esc(SITIO)} · Colombia. {esc(NOM)} es una marca de su propietario; este sitio vende filtros de repuesto y no es el sitio oficial de la marca.</div></div></footer>'
        f'<a class="fwa" href="{wa_url(f"Hola, necesito asesoría para el filtro de mi nevecón {NOM}")}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">{WA_SVG}<span>Asesoría por WhatsApp</span></a>')


def pagina(ruta, titulo, desc, cuerpo, graph=None, og=None, pr="0.6", pre=""):
    cano = DOM + ruta
    og = og or f"{DOM}/img/og.jpg"
    ld = {"@context": "https://schema.org", "@graph": [ORG] + (graph or [])}
    gsc = f'<meta name="google-site-verification" content="{esc(GSC)}">' if GSC and ruta == "/" else ""
    html = (f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(titulo)}</title>'
            f'<meta name="description" content="{esc(desc)}"><link rel="canonical" href="{cano}">{gsc}<meta name="theme-color" content="{CFG["c"]}">'
            f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(titulo)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{cano}"><meta property="og:image" content="{og}"><meta property="og:locale" content="es_CO">'
            f'<link rel="icon" href="/img/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="/cb.css">{pre}'
            f'<style>:root{{--c:{CFG["c"]};--c2:{CFG["c2"]};--tint:{CFG["tint"]};--acc:{CFG["acc"]};--ink:{CFG["ink"]}}}</style>'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>{HEADER}<main>{cuerpo}</main>{FOOT}<script src="/cb.js" defer></script></body></html>')
    w(ruta.strip("/") + "/index.html" if ruta != "/" else "index.html", html)
    PAGES.append((ruta, pr))


# ───────────────────────────── ubicaciones: vecinos por distancia ─────────────────────────────
def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def cercanos(m, pool, n):
    """Los n más cercanos por coordenadas; si el municipio no tiene coordenadas, los de su mismo departamento (sin distancia)."""
    if m.get("coord") and m["coord"][0] is not None:
        ds = sorted(((km(m["coord"], x["coord"]), x) for x in pool if x is not m and x.get("coord") and x["coord"][0] is not None), key=lambda t: t[0])[:n]
        return [(round(d), x) for d, x in ds]
    return [(0, x) for x in sorted((x for x in pool if x is not m and x["d"] == m["d"]), key=lambda x: x["c"])[:n]]


VEC = {m["s"]: cercanos(m, MUN, 8) for m in MUN}
MAINVEC = {m["s"]: cercanos(m, MAIN, 6) for m in MAIN}
KM = lambda d: f" ({d} km)" if d else ""  # noqa: E731
DIAS = lambda m: f'{m["dias"]} día{"s" if m["dias"] != 1 else ""} hábil{"es" if m["dias"] != 1 else ""}'  # noqa: E731

# ───────────────────────────── preguntas ─────────────────────────────
Q_PCE = ("¿Cómo funciona el pago contra entrega?",
         "Escribes por WhatsApp, un asesor confirma tu referencia y tu dirección, y despacha el filtro. Pagas cuando lo recibes. El asesor te indica el valor, el envío y el medio de pago aceptado en tu ciudad antes de enviarlo.")
Q_SEG = ("¿Tienen pasarela de pagos o pago en línea?", "No. Este sitio no cobra en línea: no te pedimos datos de tarjeta ni cuentas. Pides la asesoría por WhatsApp y pagas contra entrega cuando recibes el filtro.")
Q_REF = ("¿Cómo sé qué referencia lleva mi nevecón?", f"Busca la etiqueta del filtro actual o del interior del nevecón y escríbenos la referencia o el modelo por WhatsApp. También puedes mirar la tabla de modelos de este sitio. Si dudas, el asesor lo confirma contigo antes de enviar.")
FAQ_GEN = [Q_PCE, Q_SEG, Q_REF,
           ("¿Cada cuánto se cambia el filtro?", f"Muchos fabricantes recomiendan cambiarlo cada 6 meses, o antes si el nevecón lo indica con una luz o un aviso. Revisa el manual de tu nevecón {NOM}."),
           ("¿Hacen envíos a todo Colombia?", "Sí, a ciudades y municipios del país. El tiempo depende del destino: en las páginas de cada ciudad ves un estimado en días hábiles."),
           ("¿Puedo devolver el filtro?", "Como en toda venta a distancia en Colombia, tienes derecho de retracto de 5 días hábiles si el producto llega sin usar y en su empaque. Lee la página de garantía y retracto."),
           (f"¿Venden filtros de otras marcas?", f"No. Este sitio es solo de filtros {NOM}.")]

# ───────────────────────────── tarjeta de producto ─────────────────────────────
def card(p, ciudad=None):
    href = f'/{p["slug"]}/' + (f'{ciudad["s"]}/' if ciudad else "")
    msg = f'Hola, quiero el filtro {NOM} {p["corto"]} ({p["ref"]})' + (f' en {ciudad["c"]}' if ciudad else "") + ". ¿Me asesoran?"
    return (f'<article class="pc"><a class="ph" href="{href}"><span class="tg">{esc(p["tipo"].upper())}</span><img src="{p["img_s"]}" alt="Filtro de agua {esc(NOM)} {esc(p["corto"])} {esc(p["ref"])} para nevecón" width="480" height="480" loading="lazy"></a>'
            f'<div class="tx"><span class="rf">{esc(p["ref"])}</span><h3><a href="{href}" style="color:inherit;text-decoration:none">Filtro {esc(NOM)} {esc(p["corto"])}</a></h3>'
            f'<div class="vl">Valor y envío por WhatsApp</div><div class="row"><a class="btn o s" href="{href}">Ver detalles</a>{btn_wa(msg, "Asesoría", "btn wa s")}</div></div></article>')


def buscador():
    return ""   # el buscador vive dentro del consultor de disponibilidad (DISP)


_SRCH = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.500-3.500"/></svg>'
DISP = ('<section class="disp" id="disponibilidad"><div class="w"><div class="cov"><div class="cov-form"><span class="cov-k">Cobertura de entrega</span>'
        '<h2>Verifica la entrega en tu ciudad</h2>'
        f'<p>Cobertura en {format(len(MUN), ",").replace(",", ".")} ciudades y municipios de Colombia. Escribe el tuyo y consulta el tiempo estimado, la forma de pago y los filtros que puedes pedir.</p>' +
        f'<div class="dq"><label class="dqf" for="dq">{_SRCH}<input type="search" id="dq" placeholder="Escribe tu ciudad o municipio" autocomplete="off" aria-label="Ciudad o municipio de entrega"></label>'
        '<div class="dsug" id="dsug" role="listbox" hidden></div></div>'
        '<div class="cov-ch"><span>Ciudades frecuentes</span>' + "".join(f'<button type="button" data-s="{m["s"]}">{esc(m["c"])}</button>' for m in TOP[:6]) + '</div>'
        '<button type="button" class="cov-loc" id="dloc">Usar mi ubicación</button></div>'
        '<div class="cov-out dres" id="dres" aria-live="polite"><div class="cov-empty"><b>Resumen de entrega</b>'
        '<ul><li><span>Tiempo estimado</span><i>Según tu ciudad</i></li><li><span>Forma de pago</span><i>Contra entrega</i></li><li><span>Valor y envío</span><i>Los confirma un asesor por WhatsApp</i></li></ul>'
        '<p>Escribe tu ciudad a la izquierda para ver el resumen y los filtros disponibles.</p></div></div></div></div></section>')
LOCBOX = DISP
IC_CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8 12.500l2.700 2.700L16 9.500"/></svg>'
IC_BOX = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7.500 12 3l9 4.500v9L12 21l-9-4.500z"/><path d="M3 7.500 12 12l9-4.500M12 12v9"/></svg>'
IC_MAP = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-6.200 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/></svg>'
IC_CHAT = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.500h8M8 12.500h5"/></svg>'
PASOS = (f'<div class="steps"><div><b>Escríbenos</b>Cuéntanos el modelo de tu nevecón {esc(NOM)} o la referencia del filtro.</div>'
         '<div><b>Confirmamos</b>Un asesor revisa contigo la referencia y la dirección de entrega.</div>'
         '<div><b>Despachamos</b>Enviamos el filtro a tu ciudad. Te damos un tiempo estimado.</div>'
         '<div><b>Pagas al recibir</b>Pagas contra entrega cuando el filtro llega a tus manos.</div></div>')

# fotos de escena (entrega y asesoría), solo para las marcas que las traen
ESC = bool(CFG.get("escenas"))
if ESC:
    for _n in ("entrega", "asesoria", "cambio", "aviso"):
        _im = Image.open(pathlib.Path(__file__).parent / "escenas" / D.MARCA / f"{_n}.webp").convert("RGB")
        ImageOps.fit(_im, (1200, 800), Image.LANCZOS, centering=(0.5, 0.45)).save(OUT / "img" / f"{_n}.webp", "WEBP", quality=84, method=6)
        ImageOps.fit(_im, (640, 427), Image.LANCZOS, centering=(0.5, 0.45)).save(OUT / "img" / f"{_n}-640.webp", "WEBP", quality=82, method=6)
    for _n in ("familia", "cocina"):   # fondos de sección: grandes y con compresión más alta
        _im = Image.open(pathlib.Path(__file__).parent / "escenas" / D.MARCA / f"fondo-{_n}.webp").convert("RGB")
        ImageOps.fit(_im, (1600, 1067), Image.LANCZOS, centering=(0.5, 0.45)).save(OUT / "img" / f"fondo-{_n}.webp", "WEBP", quality=68, method=6)
        ImageOps.fit(_im, (800, 533), Image.LANCZOS, centering=(0.5, 0.45)).save(OUT / "img" / f"fondo-{_n}-800.webp", "WEBP", quality=66, method=6)


def escena(n, alt, titulo, items, kicker="", cta="", alt_bg=False):
    """Bloque foto + texto. Vacío si la marca no tiene fotos de escena."""
    if not ESC:
        return ""
    lis = "".join(f"<li>{t}</li>" for t in items)
    return (f'<section class="bl{" alt" if alt_bg else ""}"><div class="w split"><figure><img src="/img/{n}.webp" srcset="/img/{n}-640.webp 640w, /img/{n}.webp 1200w" '
            f'sizes="(max-width:900px) 100vw, 560px" width="1200" height="800" alt="{esc(alt)}" loading="lazy"></figure>'
            f'<div>{"<span class=sec-k>" + kicker + "</span>" if kicker else ""}<h2>{titulo}</h2><ul class="ck">{lis}</ul>{cta}</div></div></section>')


ALT_ENT = "Mensajera entregando a una clienta la caja del filtro de agua de su nevecón en la puerta de su casa"
ALT_ASE = "Mensajera y clienta frente al dispensador de un nevecón con el aviso de cambiar el filtro, con la caja del filtro en la mano"
ALT_CAM = "Clienta cambiando el filtro de agua dentro de la puerta abierta de su nevecón"
if D.MARCA == "lg":
    ALT_ENT = "Mensajero entregando a una clienta la caja del filtro de agua de su nevecón LG en la puerta de su casa"
    ALT_ASE = "Caja del filtro de agua LG sobre la encimera de la cocina, junto a un nevecón LG"
    ALT_CAM = "Clienta colocando un filtro de agua LG en su nevecón abierto"
ESC_ENT = escena("entrega", ALT_ENT, "Lo recibes en la puerta de tu casa y pagas al recibir",
                 ["Un asesor confirma la referencia y la dirección antes de despachar.", "El filtro llega en su empaque, a tu ciudad.",
                  "Pagas contra entrega: no pedimos datos de tarjeta ni consignaciones por adelantado."], "Entrega", f'<div class="cta">{btn_wa(f"Hola, quiero pedir un filtro {NOM} con pago contra entrega")}</div>')
ESC_ASE = escena("asesoria", ALT_ASE, "¿Te salió el aviso de cambiar el filtro?",
                 ["Mira la etiqueta del filtro actual o el modelo dentro de tu nevecón.", "Escríbenos por WhatsApp con la referencia o una foto.",
                  "Un asesor te dice qué filtro lleva tu nevecón antes de enviarlo."], "Asesoría", f'<div class="cta">{btn_wa(f"Hola, mi nevecón {NOM} pide cambiar el filtro. ¿Cuál necesito?")}</div>', True)

CIFRAS = (f'<section class="cifras"><div class="w"><div><b>{len(MUN):,}</b><span>ciudades y municipios con cobertura</span></div>'.replace(",", ".") +
          f'<div><b>{len(PRODS)}</b><span>referencias de filtros {esc(NOM)}</span></div><div><b>100%</b><span>pago contra entrega</span></div><div><b>0</b><span>datos de tarjeta pedidos</span></div></div></section>')
if ESC:
    ALTS = {"asesoria": ALT_ASE, "entrega": ALT_ENT, "cambio": ALT_CAM}

    def _pf(n, i, t, x):
        return (f'<article class="paso"><div class="paso-img"><img src="/img/{n}-640.webp" width="640" height="427" alt="{ALTS[n]}" loading="lazy"><span class="paso-num" aria-hidden="true">{i}</span></div><div class="paso-tx"><h3><span class="paso-n2">Paso {i}</span>{t}</h3><p>{x}</p></div></article>')
    PASOS_FOTO = (f'<section class="bl pasos-foto"><div class="w"><div class="sh"><div><span class="sec-k">Así se pide</span><h2>Tres pasos y tu filtro {esc(NOM)} en casa</h2></div>'
                  f'<p>Sin carrito, sin pasarela y sin datos de tarjeta.</p></div><div class="pasos3">'
                  + _pf("asesoria", 1, "Nos escribes", f"Cuéntanos el modelo de tu nevecón {esc(NOM)} o la referencia. Un asesor la confirma contigo.")
                  + _pf("entrega", 2, "Lo recibes y pagas", "Enviamos el filtro a tu ciudad. Pagas contra entrega, cuando llega a tus manos.")
                  + _pf("cambio", 3, "Lo cambias en minutos", "Retiras el filtro viejo, colocas el nuevo y dejas correr agua unos minutos.")
                  + f'</div><div class="cta">{btn_wa(f"Hola, quiero pedir un filtro {NOM}")}</div></div></section>')
else:
    PASOS_FOTO = f'<section class="bl alt"><div class="w"><div class="sh"><div><span class="sec-k">Así se pide</span><h2>Pides por WhatsApp, pagas al recibir</h2></div></div>{PASOS}</div></section>'

ESC_CAM = escena("cambio", ALT_CAM, "Cambiar el filtro toma pocos minutos",
                 ["Ubica el compartimento del filtro en tu nevecón.", "Retira el filtro viejo según su forma, sin forzarlo.",
                  "Coloca el nuevo hasta que quede firme y deja correr agua unos minutos."], "Instalación")

AVISO_URL = "/panel-rojo-cambio-de-filtro/"
ALT_AVI = f"Panel del dispensador de un nevecón {NOM} con el aviso en rojo de cambiar el filtro de agua"
AVISO = ""
if ESC:
    AVISO = (f'<section class="bl aviso"><div class="w split"><figure><img src="/img/aviso-640.webp" srcset="/img/aviso-640.webp 640w, /img/aviso.webp 1200w" sizes="(max-width:900px) 100vw, 560px" width="1200" height="800" alt="{esc(ALT_AVI)}" loading="lazy"><figcaption><i></i>Aviso de cambio de filtro</figcaption></figure>'
             f'<div><span class="sec-k">Aviso en el panel</span><h2>¿Por qué el panel de tu nevecón {esc(NOM)} se puso rojo?</h2>'
             '<p>Es el recordatorio de cambio del filtro de agua. No significa que el nevecón esté dañado: avisa que llegó la hora de cambiar el filtro.</p>'
             '<ol class="mini-pasos"><li><b>Confirma la referencia</b> de tu filtro con un asesor.</li><li><b>Cambia el filtro</b> siguiendo el manual de tu nevecón.</li><li><b>Reinicia el aviso</b> desde el panel, según tu modelo.</li></ol>'
             f'<div class="cta">{btn_wa(f"Hola, el panel de mi nevecón {NOM} está en rojo por el filtro. ¿Cuál necesito?", "Mi panel está en rojo")}<a class="btn o" href="{AVISO_URL}">Ver la explicación completa</a></div></div></div></section>')

# ───────────────────────────── portada ─────────────────────────────
p0 = PRODS[0]
desc_h = f"Filtros de agua {NOM} para nevecón: {', '.join(p['corto'] for p in PRODS[:4])}. Asesoría por WhatsApp y pago contra entrega en toda Colombia."
FAQ_HOME = FAQ_GEN[:5]
home = (f'<section class="hero{" fondo" if ESC else ""}"><div class="w"><div><span class="kk">Solo {esc(NOM)} · Colombia</span><h1>Filtros de agua {esc(NOM)} para tu nevecón</h1>'
        f'<p class="lead">Elige la referencia de tu nevecón {esc(NOM)}, escríbenos por WhatsApp y recíbela en tu ciudad. <b>Pagas cuando llega.</b></p>'
        f'<div class="cta">{btn_wa(f"Hola, necesito asesoría para el filtro de mi nevecón {NOM}")}<a class="btn o" href="#filtros">Ver los filtros</a></div>'
        f'<ul class="ticks"><li>Pago contra entrega</li><li>Asesoría por WhatsApp</li><li>A todo Colombia</li></ul></div>'
        f'<div class="stage"><img src="{p0["img"]}" alt="Filtro de agua {esc(NOM)} {esc(p0["corto"])} {esc(p0["ref"])}" width="430" height="430" fetchpriority="high"><div class="badge">Asesoría<b>por WhatsApp</b></div></div></div></section>'
        f'{LOCBOX}<div class="cod"><div class="w"><span>Pago contra entrega</span><span>Sin pasarela ni datos de tarjeta</span><span>Un asesor confirma tu referencia</span></div></div>'
        f'<section class="bl" id="filtros"><div class="w"><div class="sh"><div><span class="sec-k">Catálogo {esc(NOM)}</span><h2>Filtros de agua {esc(NOM)}</h2></div>'
        f'<p>Cada filtro lleva su referencia y los nevecones compatibles. Si no sabes cuál es el tuyo, escríbenos con una foto de la etiqueta.</p></div>'
        f'<div class="grid g{min(len(PRODS), 3) if len(PRODS) < 4 else 3}">' + "".join(card(p) for p in PRODS) + '</div></div></section>'
        + AVISO +
        f'<section class="bl"><div class="w"><div class="feat">'
        f'<div>{IC_CHECK}<b>Referencia confirmada</b><span>Un asesor revisa contigo el modelo de tu nevecón antes de enviar.</span></div>'
        f'<div>{IC_BOX}<b>Pago contra entrega</b><span>Sin pasarela ni datos de tarjeta: pagas cuando recibes el filtro.</span></div>'
        f'<div>{IC_MAP}<b>Cobertura nacional</b><span>Enviamos a ciudades y municipios de todo Colombia.</span></div>'
        f'<div>{IC_CHAT}<b>Atención por WhatsApp</b><span>Resolvemos tus dudas de referencia, instalación y entrega.</span></div></div></div></section>'
        + CIFRAS + PASOS_FOTO +
        f'<section class="bl dk"><div class="w cbox"><div><span class="sec-k" style="color:#fff;opacity:.7">Pago contra entrega</span><h2>No pagas nada hasta tener el filtro</h2>'
        f'<p>Este sitio no tiene pasarela de pagos ni carrito: no te pedimos datos de tarjeta. Hablas con un asesor, confirmas la referencia de tu nevecón {esc(NOM)} y pagas cuando el filtro llega.</p>'
        f'<p><a href="/pago-contra-entrega/"><b>Cómo funciona el pago contra entrega →</b></a></p></div>'
        f'<ul><li><b>1. Sin riesgo de referencia equivocada</b>Un asesor revisa contigo el modelo antes de enviar.</li><li><b>2. Sin datos de tarjeta</b>No se pide número de tarjeta, clave ni código de seguridad.</li>'
        f'<li><b>3. Pagas en tu puerta</b>El medio de pago y los datos de entrega se confirman por WhatsApp antes del despacho.</li></ul></div></section>'
        f'<section class="bl"><div class="w"><div class="sh"><div><span class="sec-k">Envíos</span><h2>¿A qué ciudad lo enviamos?</h2></div><p>Elige una ciudad principal o usa la consulta de disponibilidad de arriba.</p></div>{buscador()}'
        f'<div class="pills">' + "".join(f'<a href="{C_URL(m)}">{esc(m["c"])}</a>' for m in TOP) + '<a href="/ciudades/">Ver todas las ciudades →</a></div></div></section>'
        + (f'<section class="band-foto"><div class="w"><span class="sec-k">Agua para toda la familia</span><h2>Agua limpia y fresca desde tu nevecón {esc(NOM)}</h2>'
           f'<p>Cambiar el filtro a tiempo ayuda a mantener el sabor y el caudal del agua del dispensador. Escríbenos y un asesor te dice cuál necesitas.</p><div class="cta">{btn_wa(f"Hola, quiero el filtro de mi nevecón {NOM}")}</div></div></section>' if ESC else "") +
        f'<section class="bl alt"><div class="w tx2"><span class="sec-k">Preguntas frecuentes</span><h2>Antes de pedir tu filtro {esc(NOM)}</h2>{faq_html(FAQ_HOME)}<p><a href="/preguntas-frecuentes/">Ver todas las preguntas →</a></p></div></section>')
pagina("/", f"Filtro de Agua {NOM} Colombia | Pago Contra Entrega", desc_h, home, [
    {"@type": "WebSite", "@id": DOM + "/#sitio", "url": DOM + "/", "name": SITIO, "inLanguage": "es-CO", "publisher": {"@id": DOM + "/#org"}},
    {"@type": "ItemList", "name": f"Filtros de agua {NOM}", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/{p['slug']}/", "name": f"Filtro {NOM} {p['corto']} {p['ref']}"} for i, p in enumerate(PRODS)]},
    faq_ld(FAQ_HOME)], pr="1.0", pre=f'<link rel="preload" as="image" href="{p0["img"]}" fetchpriority="high">')


# ───────────────────────────── ficha de cada referencia ─────────────────────────────
def prod_ld(p, url, ciudad=None):
    n = f"Filtro de agua {NOM} {p['corto']} {p['ref']}" if p["corto"] != "Externo" else f"Filtro de agua externo {NOM} {p['ref']}"
    return {"@type": "Product", "@id": url + "#producto", "name": n, "sku": p["ref"], "mpn": p["ref"], "brand": {"@type": "Brand", "name": NOM}, "image": DOM + p["img"],
            "description": f"Filtro de agua {NOM} {p['corto']} ({p['ref']}) para nevecón. Asesoría por WhatsApp y pago contra entrega.", "category": "Filtros de agua para nevecón",
            **({"areaServed": {"@type": "City", "name": ciudad["c"]}} if ciudad else {})}


def specs(p):
    f = [("Marca", NOM), ("Referencia", p["ref"]), ("Se conoce también como", ", ".join([p["corto"]] + p["alias"]) if p["corto"] != "Externo" else ", ".join(p["alias"])),
         ("Tipo", "Filtro " + p["tipo"] + " de agua para nevecón"), ("Instalación", p["forma"]), ("Cada cuánto cambiarlo", "Muchos fabricantes recomiendan cada 6 meses; confirma en el manual de tu nevecón.")]
    if p["modelos"]:
        f.insert(3, ("Nevecones donde se usa", ", ".join(p["modelos"]) + " y otras. Confirma tu modelo con el asesor."))
    return '<table class="sp">' + "".join(f"<tr><th>{esc(a)}</th><td>{esc(b)}</td></tr>" for a, b in f if b) + "</table>"


def otros(p, ciudad=None):
    return "".join(f'<a href="/{q["slug"]}/' + (f'{ciudad["s"]}/' if ciudad else "") + f'">{esc(q["corto"])} {esc(q["ref"])}</a>' for q in PRODS if q is not p)


def faq_prod(p, ciudad=None):
    c = f" en {ciudad['c']}" if ciudad else ""
    f = [(f"¿Para qué nevecones sirve el filtro {NOM} {p['corto']} ({p['ref']})?", (f"Se usa en modelos como {', '.join(p['modelos'][:4])}, entre otros. " if p["modelos"] else "") + "Para estar seguro, envíanos por WhatsApp el modelo de tu nevecón o una foto de la etiqueta del filtro."),
         (f"¿Cuánto cuesta el filtro {p['corto']}{c}?", "En este sitio no mostramos precios: el valor y el envío a tu ciudad te los indica un asesor por WhatsApp, antes de despachar."),
         (f"¿Puedo pagar el filtro {p['corto']} contra entrega{c}?", "Sí. Pagas cuando recibes el filtro. Este sitio no cobra en línea."),
         (f"¿Cómo se instala el {p['corto']}?", p["forma"] + " Sigue el manual de tu nevecón y deja correr agua unos minutos después del cambio.")]
    if ciudad:
        f.append((f"¿Cuánto demora el envío a {ciudad['c']}?", f"El estimado es de {DIAS(ciudad)} para {ciudad['c']}, {ciudad['d']}. El asesor te confirma el tiempo exacto al coordinar."))
    return f


for p in PRODS:
    url = f"{DOM}/{p['slug']}/"
    msg = f"Hola, quiero el filtro {NOM} {p['corto']} ({p['ref']}). ¿Me asesoran?"
    n = f"Filtro de agua {NOM} {p['corto']} {p['ref']}" if p["corto"] != "Externo" else f"Filtro de agua externo {NOM} {p['ref']}"
    fq = faq_prod(p)
    ciu = "".join(f'<a href="/{p["slug"]}/{m["s"]}/">{esc(m["c"])}</a>' for m in MAIN)
    top12 = "".join(f'<a href="/{p["slug"]}/{m["s"]}/">{esc(m["c"])}</a>' for m in TOP)
    mod = "".join(f"<span>{esc(x)}</span>" for x in p["modelos"]) if p["modelos"] else ""
    cuerpo = (crumbs([("/", "Inicio"), (f'/{p["slug"]}/', n)]) +
              f'<section class="fichahero"><div class="w fi"><div class="ph"><img src="{p["img"]}" alt="{esc(n)} para nevecón" width="700" height="700" fetchpriority="high"><span class="refb">{esc(p["ref"])}</span></div><div><span class="kk">Original {esc(NOM)} · {esc(p["tipo"])}</span><h1>{esc(n)}</h1>'
              f'<div class="vl">Valor y envío por WhatsApp</div><p>{esc(p["forma"])} Referencia {esc(p["ref"])}' + (f', también conocida como {esc(", ".join([p["corto"]] + p["alias"][:3]))}.' if p["corto"] != "Externo" else f', también conocida como {esc(", ".join(p["alias"][:3]))}.') + '</p>'
              f'<div class="cta">{btn_wa(msg)}</div><div class="mini"><div><b>Pagas al recibir</b>Pago contra entrega</div><div><b>Sin datos de tarjeta</b>No hay pasarela de pago</div><div><b>5 días de retracto</b>Producto sin usar</div></div></div></div></section>'
              f'<section class="bl"><div class="w ficha2"><div><span class="sec-k">Ficha técnica</span><h2>Datos del {esc(p["corto"])}</h2>{specs(p)}</div>'
              + (f'<div><span class="sec-k">Compatibilidad</span><h2>Nevecones donde se usa</h2><div class="mods">{mod}</div><p class="nota">Esta lista no es completa. Escríbenos el modelo de tu nevecón, que está en la etiqueta interior, y un asesor lo confirma antes de enviar.</p></div>' if mod else
                 f'<div><span class="sec-k">Compatibilidad</span><h2>¿Es el de tu nevecón?</h2><p>Escríbenos el modelo de tu nevecón, que está en la etiqueta interior, o una foto del filtro actual, y un asesor confirma la referencia antes de enviar.</p></div>') + '</div></section>'
              + AVISO + ESC_CAM +
              f'<section class="bl alt"><div class="w"><div class="sh"><div><span class="sec-k">Así se pide</span><h2>Pedir el {esc(p["corto"])} por WhatsApp</h2></div></div>{PASOS}</div></section>'
              + DISP +
              f'<section class="bl"><div class="w"><div class="sh"><div><span class="sec-k">Pídelo en tu ciudad</span><h2>{esc(p["corto"])} en las ciudades principales</h2></div></div><div class="pills">{top12}</div>'
              f'<details class="mas"><summary>Ver las {len(MAIN)} ciudades con página propia</summary><div class="chips">{ciu}</div></details>'
              f'<h3 class="otros-t">Otros filtros {esc(NOM)}</h3><div class="chips">{otros(p)}</div></div></section>'
              f'<section class="bl alt"><div class="w tx2"><span class="sec-k">Preguntas frecuentes</span><h2>Sobre el {esc(p["corto"])}</h2>{faq_html(fq)}</div></section>')
    pagina(f"/{p['slug']}/", f"{n} | Pago Contra Entrega"[:68], f"{n} para nevecón: asesoría por WhatsApp y pago contra entrega en toda Colombia.", cuerpo,
           [prod_ld(p, url), bc_ld([("/", "Inicio"), (f"/{p['slug']}/", n)]), faq_ld(fq)], og=DOM + p["img"], pr="0.9", pre=f'<link rel="preload" as="image" href="{p["img"]}">')

    # una subpágina por ciudad principal
    for m in MAIN:
        ruta = f"/{p['slug']}/{m['s']}/"
        vec = MAINVEC[m["s"]]
        fqc = faq_prod(p, m)
        intro = pick(p["k"] + m["s"], [
            f"¿Buscas el filtro {NOM} {p['corto']} en {m['c']}? Lo pides por WhatsApp, un asesor confirma que {p['ref']} es el correcto para tu nevecón y lo recibes en {m['c']}, {m['d']}. Pagas cuando llega.",
            f"En {m['c']} ({m['d']}) puedes pedir el filtro de agua {NOM} {p['corto']} sin pagar en línea: hablas con un asesor, confirmas la referencia {p['ref']} y pagas contra entrega.",
            f"El filtro {NOM} {p['corto']} ({p['ref']}) llega a {m['c']} con pago contra entrega. Escribe el modelo de tu nevecón y te confirmamos si es el que necesitas antes de enviarlo."])
        msg = f"Hola, quiero el filtro {NOM} {p['corto']} ({p['ref']}) en {m['c']}. ¿Me asesoran?"
        cuerpo = (crumbs([("/", "Inicio"), (f'/{p["slug"]}/', f'{p["corto"]} {p["ref"]}'), (ruta, m["c"])]) +
                  f'<div class="w fi"><div class="ph"><img src="{p["img"]}" alt="Filtro de agua {esc(NOM)} {esc(p["corto"])} {esc(p["ref"])} en {esc(m["c"])}" width="700" height="700"></div><div>'
                  f'<span class="kk">{esc(m["c"])} · {esc(m["d"])}</span><h1>Filtro {esc(NOM)} {esc(p["corto"])} {esc(p["ref"])} en {esc(m["c"])}</h1><p>{esc(intro)}</p>'
                  f'<div class="vl">Valor y envío por WhatsApp</div><div class="cta">{btn_wa(msg)}</div>'
                  f'<div class="mini"><div><b>Entrega en {esc(m["c"])}</b>{esc(DIAS(m))} (estimado)</div><div><b>Pagas al recibir</b>Pago contra entrega</div><div><b>Sin tarjeta</b>No hay pasarela de pago</div></div>{specs(p)}</div></div>'
                  f'<section class="bl"><div class="w tx2"><h2>Cómo recibirlo en {esc(m["c"])}</h2><ol><li>Escríbenos por WhatsApp el modelo de tu nevecón o la referencia {esc(p["ref"])}.</li>'
                  f'<li>El asesor confirma la referencia, la dirección en {esc(m["c"])} y los datos del envío.</li><li>Despachamos el filtro y lo recibes en unos {esc(DIAS(m))}.</li><li>Pagas cuando lo recibes.</li></ol>'
                  f'<h2>Otros filtros {esc(NOM)} en {esc(m["c"])}</h2><div class="chips">{otros(p, m)}</div>'
                  f'<p><a href="{C_URL(m)}">Todos los filtros {esc(NOM)} en {esc(m["c"])} →</a></p>'
                  f'<h2>El {esc(p["corto"])} en ciudades cercanas</h2><div class="chips">' + "".join(f'<a href="/{p["slug"]}/{x["s"]}/">{esc(x["c"])}{KM(d)}</a>' for d, x in vec) + '</div>'
                  f'<h2>Preguntas frecuentes en {esc(m["c"])}</h2>{faq_html(fqc)}</div></section>')
        pagina(ruta, f"Filtro {NOM} {p['corto']} en {m['c']} | Contra Entrega"[:68], f"Filtro de agua {NOM} {p['corto']} ({p['ref']}) en {m['c']}, {m['d']}. Asesoría por WhatsApp y pago contra entrega.", cuerpo,
               [prod_ld(p, DOM + ruta, m), bc_ld([("/", "Inicio"), (f"/{p['slug']}/", f"{p['corto']} {p['ref']}"), (ruta, m["c"])]), faq_ld(fqc)], og=DOM + p["img"], pr="0.7")

# ───────────────────────────── una página por ciudad o municipio (todas) ─────────────────────────────
for m in MUN:
    ruta = C_URL(m)
    vec = VEC[m["s"]]
    reg = D.REGION.get(m["d"], "Colombia")
    fq = [(f"¿Cuánto demora el envío a {m['c']}?", f"El estimado es de {DIAS(m)} para {m['c']}, {m['d']}. El asesor te confirma el tiempo exacto al coordinar."),
          (f"¿Puedo pagar contra entrega en {m['c']}?", f"Sí, ofrecemos pago contra entrega para {m['c']}. El asesor te confirma el medio de pago aceptado y los datos de entrega antes de despachar."),
          (f"¿Qué filtro {NOM} necesita mi nevecón en {m['c']}?", "Depende del modelo. Escríbenos por WhatsApp el modelo o una foto de la etiqueta del filtro y te confirmamos la referencia.")]
    kmini = f'{vec[0][0]} km de {vec[0][1]["c"]}' if vec and vec[0][0] else ""
    intro = pick(m["s"], [
        f"Si estás en {m['c']}, {m['d']}, puedes pedir aquí el filtro de agua de tu nevecón {NOM}. Hablas con un asesor por WhatsApp, confirmas la referencia y pagas contra entrega cuando recibes el filtro.",
        f"Filtros de agua {NOM} para {m['c']} ({m['d']}): elige la referencia, escríbenos y te lo enviamos con pago contra entrega. Sin pasarela de pago y sin datos de tarjeta.",
        f"En {m['c']}, en la región {reg}, atendemos pedidos de filtros {NOM} por WhatsApp. El pago es contra entrega: pagas cuando el filtro llega a tu dirección."])
    tabla = '<table class="sp"><tr><th>Filtro</th><th>Referencia</th><th>Asesoría</th></tr>' + "".join(
        f'<tr><td><a href="/{p["slug"]}/' + (f'{m["s"]}/' if m["main"] else "") + f'">{esc(NOM)} {esc(p["corto"])}</a></td><td>{esc(p["ref"])}</td><td>Valor por WhatsApp</td></tr>' for p in PRODS) + "</table>"
    cuerpo = (crumbs([("/", "Inicio"), ("/ciudades/", "Ciudades"), (ruta, m["c"])]) +
              f'<section class="hero{" fondo" if ESC else ""}" style="margin-top:12px"><div class="w"><div><span class="kk">{esc(m["d"])} · {esc(reg)}</span><h1>Filtro de agua {esc(NOM)} en {esc(m["c"])}</h1><p class="lead">{esc(intro)}</p>'
              f'<div class="cta">{btn_wa("Hola, necesito asesoría para el filtro de mi nevecón " + NOM + " en " + m["c"])}</div><ul class="ticks"><li>Entrega en {esc(DIAS(m))}</li><li>Pago contra entrega</li></ul></div>'
              f'<div class="stage"><img src="{PRODS[0]["img"]}" alt="Filtro de agua {esc(NOM)} para nevecón en {esc(m["c"])}" width="430" height="430"></div></div></section>'
              f'<section class="bl"><div class="w tx2"><h2>Filtros {esc(NOM)} disponibles para {esc(m["c"])}</h2>{tabla}'
              f'<h2>Datos de entrega en {esc(m["c"])}</h2><table class="sp"><tr><th>Municipio</th><td>{esc(m["c"])}</td></tr><tr><th>Departamento</th><td>{esc(m["d"])}</td></tr><tr><th>Región</th><td>{esc(reg)}</td></tr>'
              f'<tr><th>Entrega estimada</th><td>{esc(DIAS(m))}</td></tr><tr><th>Pago</th><td>Contra entrega, al recibir el filtro</td></tr>' + (f'<tr><th>Municipio más cercano</th><td>{esc(kmini)}</td></tr>' if kmini else "") + '</table>'
              f'<h2>Municipios cercanos a {esc(m["c"])}</h2><div class="chips">' + "".join(f'<a href="{C_URL(x)}">{esc(x["c"])}{KM(d)}</a>' for d, x in vec) + '</div>'
              f'<p><a href="/{slug(m["d"])}-filtros/">Todas las ciudades de {esc(m["d"])} →</a></p><h2>Preguntas frecuentes en {esc(m["c"])}</h2>{faq_html(fq)}</div></section>')
    pagina(ruta, f"Filtro de Agua {NOM} en {m['c']} | Pago Contra Entrega"[:68], f"Filtros de agua {NOM} en {m['c']}, {m['d']}: asesoría por WhatsApp, pago contra entrega y entrega en {DIAS(m)}.", cuerpo,
           [bc_ld([("/", "Inicio"), ("/ciudades/", "Ciudades"), (ruta, m["c"])]), faq_ld(fq),
            {"@type": "Service", "name": f"Venta de filtros de agua {NOM} en {m['c']}", "provider": {"@id": DOM + "/#org"}, "areaServed": {"@type": "City", "name": m["c"]}}], pr="0.6" if m["main"] else "0.4")

# ───────────────────────────── departamentos (listado de sus ciudades) ─────────────────────────────
for d, lst in POR_DEP.items():
    ruta = f"/{slug(d)}-filtros/"
    cuerpo = (crumbs([("/", "Inicio"), ("/ciudades/", "Ciudades"), (ruta, d)]) +
              f'<section class="bl"><div class="w tx2"><h1>Filtros de agua {esc(NOM)} en {esc(d)}</h1><p>Pago contra entrega y asesoría por WhatsApp en {len(lst)} ciudades y municipios de {esc(d)}. Elige el tuyo.</p>'
              f'<div class="pills">' + "".join(f'<a href="{C_URL(m)}">{esc(m["c"])}</a>' for m in sorted(lst, key=lambda x: x["c"])) + '</div></div></section>')
    pagina(ruta, f"Filtros de Agua {NOM} en {d} | Contra Entrega"[:68], f"Filtros de agua {NOM} en {d}: {len(lst)} ciudades y municipios con pago contra entrega y asesoría por WhatsApp.", cuerpo, [bc_ld([("/", "Inicio"), ("/ciudades/", "Ciudades"), (ruta, d)])], pr="0.5")

# ───────────────────────────── /ciudades/ ─────────────────────────────
cuerpo = (crumbs([("/", "Inicio"), ("/ciudades/", "Ciudades")]) + LOCBOX +
          f'<section class="bl"><div class="w"><h1>Filtros de agua {esc(NOM)} en toda Colombia</h1><p class="lead">Elige tu ciudad o municipio. Todas las entregas se pagan contra entrega.</p>{buscador()}'
          '<h2 style="margin-top:34px">Por departamento</h2>' + "".join(f'<details class="dep"><summary>{esc(d)} <span>{len(l)} ciudades</span></summary><div class="pills">' + "".join(f'<a href="{C_URL(m)}">{esc(m["c"])}</a>' for m in sorted(l, key=lambda x: x["c"])) + f'<a href="/{slug(d)}-filtros/"><b>Ver {esc(d)} →</b></a></div></details>' for d, l in sorted(POR_DEP.items())) + '</div></section>')
pagina("/ciudades/", f"Filtros de Agua {NOM} en Todas las Ciudades de Colombia", f"Encuentra tu ciudad o municipio: filtros de agua {NOM} con asesoría por WhatsApp y pago contra entrega en {len(MUN)} ciudades de Colombia.", cuerpo, [bc_ld([("/", "Inicio"), ("/ciudades/", "Ciudades")])], pr="0.8")
w("ciudades.json", json.dumps([dict(n=m["c"], d=m["d"], u=C_URL(m), t=DIAS(m), s=m["s"], m=1 if m["main"] else 0, **({"la": round(m["coord"][0], 3), "lo": round(m["coord"][1], 3)} if m.get("coord") and m["coord"][0] is not None else {})) for m in MUN], ensure_ascii=False, separators=(",", ":")))
w("productos.json", json.dumps(dict(marca=NOM, wa=WA, prods=[dict(n=f"Filtro {NOM} {p['corto']}", ref=p["ref"], tipo=p["tipo"], img=p["img_s"], u=f"/{p['slug']}/") for p in PRODS]), ensure_ascii=False, separators=(",", ":")))

# ───────────────────────────── modelos de nevecón ─────────────────────────────
filas = "".join(f'<tr><td>{esc(mod)}</td><td><a href="/{p["slug"]}/">{esc(NOM)} {esc(p["corto"])} {esc(p["ref"])}</a></td></tr>' for p in PRODS for mod in p["modelos"])
sinmod = "".join(f'<li><a href="/{p["slug"]}/">{esc(p["corto"])} {esc(p["ref"])}</a>: {esc(p["forma"])}</li>' for p in PRODS if not p["modelos"])
cuerpo = (crumbs([("/", "Inicio"), ("/modelos-de-nevecon/", "Mi modelo de nevecón")]) +
          f'<section class="bl"><div class="w tx2"><h1>¿Qué filtro lleva mi nevecón {esc(NOM)}?</h1><p>Esta tabla muestra algunos modelos de nevecón {esc(NOM)} y el filtro que usan. No es una lista completa: si tu modelo no aparece, escríbenos por WhatsApp.</p>'
          f'<table class="sp"><tr><th>Modelo de nevecón</th><th>Filtro</th></tr>{filas}</table>' + (f'<h2>Filtros sin lista de modelos</h2><ul>{sinmod}</ul>' if sinmod else "") +
          f'<h2>¿Tu modelo no está?</h2><p>Envíanos el modelo (lo ves en la etiqueta dentro del nevecón) o una foto del filtro actual. Un asesor confirma la referencia antes de enviar.</p><div class="cta">{btn_wa(f"Hola, mi nevecón {NOM} es el modelo ____. ¿Qué filtro necesita?", "Preguntar por WhatsApp")}</div></div></section>')
cuerpo += ESC_ASE
pagina("/modelos-de-nevecon/", f"Qué Filtro Lleva Mi Nevecón {NOM} | Modelos y Referencias", f"Modelos de nevecón {NOM} y su filtro de agua: referencias, equivalencias y cómo confirmar la tuya por WhatsApp.", cuerpo, [bc_ld([("/", "Inicio"), ("/modelos-de-nevecon/", "Mi modelo de nevecón")])], pr="0.8")

# ───────────────────────────── guía de cambio ─────────────────────────────
fq_c = [("¿Cada cuánto debo cambiar el filtro?", f"Muchos fabricantes recomiendan cada 6 meses o cuando el nevecón {NOM} lo indique. Revisa el manual de tu modelo."),
        ("¿Qué pasa si no lo cambio?", "El filtro pierde capacidad con el uso. Cambiarlo a tiempo ayuda a mantener el sabor y el caudal del agua."),
        ("¿Debo purgar el filtro nuevo?", "Es común dejar correr agua por el dispensador unos minutos después del cambio. Sigue la indicación del manual de tu nevecón.")]
cuerpo = (crumbs([("/", "Inicio"), ("/cambiar-el-filtro/", "Cómo cambiar el filtro")]) +
          f'<section class="bl"><div class="w tx2"><h1>Cómo cambiar el filtro de agua de tu nevecón {esc(NOM)}</h1><p>Estos son los pasos generales. Cada modelo tiene su compartimento y su forma de girar o empujar el filtro: sigue el manual de tu nevecón.</p>'
          '<ol><li>Identifica la referencia de tu filtro actual y consigue el nuevo.</li><li>Ubica el compartimento del filtro, dentro del nevecón o en la línea de agua si es externo.</li>'
          '<li>Retira el filtro viejo según su forma (girando o con un tirón recto).</li><li>Coloca el filtro nuevo hasta que quede firme.</li><li>Deja correr agua por el dispensador unos minutos.</li><li>Anota la fecha del cambio.</li></ol>'
          f'<h2>Forma de cada filtro {esc(NOM)}</h2><ul>' + "".join(f'<li><b>{esc(p["corto"])} ({esc(p["ref"])})</b>: {esc(p["forma"])}</li>' for p in PRODS) + f'</ul><h2>Preguntas frecuentes</h2>{faq_html(fq_c)}</div></section>')
cuerpo += ESC_CAM
pagina("/cambiar-el-filtro/", f"Cómo Cambiar el Filtro de Agua de la Nevecón {NOM}", f"Pasos generales para cambiar el filtro de agua de tu nevecón {NOM}, según su forma: interno o externo.", cuerpo, [bc_ld([("/", "Inicio"), ("/cambiar-el-filtro/", "Cambiar el filtro")]), faq_ld(fq_c)], pr="0.7")

# ───────────────────────────── aviso rojo del panel ─────────────────────────────
fq_a = [(f"¿Por qué el panel de mi nevecón {NOM} está en rojo?", "Porque llegó el momento de cambiar el filtro de agua. El nevecón lleva la cuenta del uso y enciende el aviso. No es una falla del equipo."),
        ("¿El color del aviso es siempre rojo?", "No siempre. En muchos modelos es rojo o naranja y a veces dice «Replace Filter» o «Change Filter». El color y el mensaje dependen del modelo."),
        ("¿Puedo seguir usando el agua con el aviso encendido?", "El dispensador suele seguir funcionando, pero un filtro que ya cumplió su tiempo pierde capacidad: puede cambiar el sabor o bajar el caudal. Lo recomendable es cambiarlo."),
        ("Cambié el filtro y el aviso sigue en rojo, ¿qué hago?", "Casi siempre falta reiniciar el aviso desde el panel. En muchos modelos se mantiene pulsado el botón del filtro unos 3 segundos; confirma el procedimiento en el manual de tu modelo. Si sigue, revisa que el filtro haya quedado bien colocado."),
        ("¿Cada cuánto debo cambiar el filtro?", "Muchos fabricantes recomiendan cada 6 meses, o antes si el agua sale con menos caudal o con sabor distinto. Confirma en el manual de tu nevecón.")]
_img_av = (f'<figure class="avf"><img src="/img/aviso.webp" width="1200" height="800" alt="{esc(ALT_AVI)}"></figure>' if ESC else "")
cuerpo = (crumbs([("/", "Inicio"), (AVISO_URL, "Panel rojo")]) +
          f'<section class="bl"><div class="w tx2"><h1>¿Por qué el panel de mi nevecón {esc(NOM)} está en rojo? Aviso de cambio de filtro</h1>'
          f'<p>Si en el panel del dispensador de tu nevecón {esc(NOM)} se encendió un aviso rojo (a veces naranja) con el dibujo de un filtro o el texto «Replace Filter» o «Change Filter», el equipo te está recordando que toca cambiar el filtro de agua. No es una falla.</p>{_img_av}'
          '<h2>Qué significa el aviso</h2><p>El nevecón cuenta el tiempo de uso del filtro y enciende el indicador cuando se cumple el plazo. Muchos fabricantes recomiendan el cambio cada 6 meses. El filtro retiene partículas y mejora el sabor y el olor del agua; con el uso pierde capacidad y el agua puede salir con menos caudal.</p>'
          '<h2>Qué hacer, paso a paso</h2><ol><li>Identifica la referencia del filtro que usa tu nevecón. Si no la sabes, un asesor la confirma con el modelo o con una foto de la etiqueta.</li>'
          f'<li>Pide el filtro por WhatsApp. {esc(NOM)} original, con pago contra entrega.</li><li>Cámbialo según el manual de tu modelo y deja correr agua por el dispensador unos minutos.</li>'
          '<li>Reinicia el aviso desde el panel. En muchos modelos se mantiene pulsado el botón del filtro unos 3 segundos; en el tuyo confirma el procedimiento en el manual.</li></ol>'
          '<h2>Si cambiaste el filtro y sigue en rojo</h2><ul><li>No se reinició el aviso desde el panel.</li><li>El filtro no quedó bien asentado.</li><li>El filtro no es la referencia de tu modelo.</li></ul>'
          f'<div class="cta">{btn_wa(f"Hola, el panel de mi nevecón {NOM} está en rojo por el filtro. ¿Cuál necesito?", "Mi panel está en rojo: pedir asesoría")}</div>'
          f'<h2>Filtros {esc(NOM)}</h2><div class="chips">' + "".join(f'<a href="/{p["slug"]}/">{esc(p["corto"])} {esc(p["ref"])}</a>' for p in PRODS) + '</div>'
          f'<p><a href="/cambiar-el-filtro/">Cómo cambiar el filtro →</a> · <a href="/modelos-de-nevecon/">Qué filtro lleva mi nevecón →</a></p>'
          f'<h2>Preguntas frecuentes</h2>{faq_html(fq_a)}</div></section>')
pagina(AVISO_URL, f"Panel Rojo en Nevecón {NOM}: Aviso de Cambio de Filtro", f"Por qué el panel de tu nevecón {NOM} se pone rojo: es el aviso de cambio del filtro de agua. Qué significa, qué hacer y cómo reiniciarlo.", cuerpo, [bc_ld([("/", "Inicio"), (AVISO_URL, "Panel rojo")]), faq_ld(fq_a)], pr="0.8")

# ───────────────────────────── pago contra entrega, envíos, FAQ ─────────────────────────────
fq_p = [Q_PCE, Q_SEG, ("¿Qué medio de pago aceptan al recibir?", "Lo confirma el asesor por WhatsApp según tu ciudad antes de despachar. Nunca te pedimos datos de tarjeta, claves ni consignaciones por adelantado."),
        ("¿Y si el filtro no es el de mi nevecón?", "Por eso un asesor revisa contigo el modelo antes de enviar. Si llega sin usar y en su empaque, tienes derecho de retracto de 5 días hábiles.")]
cuerpo = (crumbs([("/", "Inicio"), ("/pago-contra-entrega/", "Pago contra entrega")]) +
          f'<section class="bl"><div class="w tx2"><h1>Pago contra entrega de filtros {esc(NOM)}</h1><p>Aquí no hay carrito ni pasarela de pagos. Pides por WhatsApp, un asesor confirma la referencia y pagas cuando recibes el filtro.</p>{PASOS}'
          f'<h2>Qué nunca te pedimos</h2><ul><li>El número de tu tarjeta, la clave o el código de seguridad.</li><li>Consignaciones a cuentas personales antes de recibir el filtro.</li></ul>'
          f'<h2>Preguntas frecuentes</h2>{faq_html(fq_p)}<div class="cta">{btn_wa(f"Hola, quiero pedir un filtro {NOM} con pago contra entrega")}</div></div></section>')
cuerpo += ESC_ENT
pagina("/pago-contra-entrega/", f"Pago Contra Entrega | Filtros de Agua {NOM} Colombia", f"Cómo funciona el pago contra entrega de filtros {NOM}: pides por WhatsApp, un asesor confirma la referencia y pagas al recibir.", cuerpo, [bc_ld([("/", "Inicio"), ("/pago-contra-entrega/", "Pago contra entrega")]), faq_ld(fq_p)], pr="0.8")
cuerpo = (crumbs([("/", "Inicio"), ("/envios/", "Envíos")]) +
          LOCBOX + f'<section class="bl"><div class="w tx2"><h1>Envíos de filtros {esc(NOM)} a todo Colombia</h1><p>Enviamos a ciudades y municipios del país. El tiempo depende del destino y se muestra como un estimado en días hábiles en la página de cada ciudad.</p>{buscador()}'
          '<div class="pills">' + "".join(f'<a href="{C_URL(m)}">{esc(m["c"])}</a>' for m in TOP) + '<a href="/ciudades/">Ver todas →</a></div>'
          '<h2>Tiempos aproximados</h2><p>Las capitales y ciudades principales suelen ser las más rápidas. Los municipios lejanos o de difícil acceso pueden demorar más. El asesor te confirma el tiempo exacto antes de enviar.</p></div></section>')
pagina("/envios/", f"Envíos de Filtros de Agua {NOM} a Todo Colombia", f"Envíos de filtros de agua {NOM} a {len(MUN)} ciudades y municipios de Colombia. Tiempo estimado y pago contra entrega.", cuerpo, [bc_ld([("/", "Inicio"), ("/envios/", "Envíos")])], pr="0.7")
cuerpo = (crumbs([("/", "Inicio"), ("/preguntas-frecuentes/", "Preguntas frecuentes")]) + f'<section class="bl"><div class="w tx2"><h1>Preguntas frecuentes sobre filtros {esc(NOM)}</h1>{faq_html(FAQ_GEN)}</div></section>')
pagina("/preguntas-frecuentes/", f"Preguntas Frecuentes | Filtros de Agua {NOM}", f"Respuestas sobre filtros de agua {NOM}: referencia, pago contra entrega, envíos, cambio y retracto.", cuerpo, [bc_ld([("/", "Inicio"), ("/preguntas-frecuentes/", "Preguntas frecuentes")]), faq_ld(FAQ_GEN)], pr="0.7")

# ───────────────────────────── contacto, quiénes somos y legales ─────────────────────────────
ident = "".join(f"<li><b>{a}:</b> {esc(b)}</li>" for a, b in (("Razón social", D.RAZON), ("NIT", D.NIT), ("Dirección", D.DIR), ("Correo", D.CORREO)) if b)
ident = ident or "<li>Los datos del comercio se confirman por WhatsApp antes de cada pedido.</li>"
cuerpo = (crumbs([("/", "Inicio"), ("/contacto/", "Contacto")]) + f'<section class="bl"><div class="w tx2"><h1>Contacto</h1><p>Toda la atención es por WhatsApp.</p><div class="cta">{btn_wa(f"Hola, necesito asesoría para el filtro de mi nevecón {NOM}")}</div>'
          f'<ul><li><b>WhatsApp:</b> <a href="https://wa.me/{WA}">{esc(TEL)}</a></li>{ident}</ul></div></section>')
pagina("/contacto/", f"Contacto | {SITIO}", f"Contacta a {SITIO} por WhatsApp para pedir tu filtro de agua {NOM} con pago contra entrega.", cuerpo, [bc_ld([("/", "Inicio"), ("/contacto/", "Contacto")])], pr="0.4")
cuerpo = (crumbs([("/", "Inicio"), ("/quienes-somos/", "Quiénes somos")]) + f'<section class="bl"><div class="w tx2"><h1>Quiénes somos</h1><p>{esc(SITIO)} vende filtros de agua para nevecones y nevecones {esc(NOM)} en Colombia. Solo trabajamos con esta marca: así podemos ayudarte a elegir la referencia correcta para tu modelo.</p>'
          f'<p>Atendemos por WhatsApp y despachamos a todo el país con pago contra entrega. Este sitio no es el sitio oficial de {esc(NOM)}.</p></div></section>')
pagina("/quienes-somos/", f"Quiénes Somos | {SITIO}", f"{SITIO}: filtros de agua {NOM} con asesoría por WhatsApp y pago contra entrega en Colombia.", cuerpo, [bc_ld([("/", "Inicio"), ("/quienes-somos/", "Quiénes somos")])], pr="0.4")
LEG = [("/terminos/", "Términos y condiciones", f'<p>Al pedir en {esc(SITIO)} aceptas estos términos.</p><h2>Cómo se compra</h2><p>Este sitio no cobra en línea. El pedido se coordina por WhatsApp con un asesor y se paga contra entrega.</p>'
        f'<h2>Precios</h2><p>Este sitio no publica precios: el asesor te indica el valor y el envío por WhatsApp antes de despachar.</p><h2>Marcas</h2><p>{esc(NOM)} es una marca de su propietario. Este sitio no es su sitio oficial.</p>'
        f'<h2>Consumidor</h2><p>Aplica el Estatuto del Consumidor (Ley 1480 de 2011). Puedes acudir a la Superintendencia de Industria y Comercio (sic.gov.co).</p><h2>Datos del comercio</h2><ul>{ident}</ul>'),
       ("/privacidad/", "Política de privacidad", '<p>Usamos tus datos (nombre, celular, dirección y ciudad) solo para coordinar tu pedido por WhatsApp y entregarlo. No vendemos tus datos. Puedes pedir que los corrijamos o eliminemos por el mismo WhatsApp. Se rige por la Ley 1581 de 2012. Este sitio no recibe datos de tarjeta.</p>'),
       ("/garantia-y-retracto/", "Garantía y derecho de retracto", '<p>En ventas a distancia en Colombia tienes derecho de retracto dentro de los 5 días hábiles siguientes a la entrega, si el producto llega sin usar y en su empaque. Escríbenos por WhatsApp para gestionarlo. La garantía legal se rige por la Ley 1480 de 2011.</p>')]
for ruta, t, cu in LEG:
    cuerpo = crumbs([("/", "Inicio"), (ruta, t)]) + f'<section class="bl"><div class="w tx2"><h1>{esc(t)}</h1>{cu}<p><small>Última actualización: {HOY}</small></p></div></section>'
    pagina(ruta, f"{t} | {SITIO}", f"{t} de {SITIO}: compra de filtros de agua {NOM} con pago contra entrega en Colombia.", cuerpo, [bc_ld([("/", "Inicio"), (ruta, t)])], pr="0.3")

# ───────────────────────────── og, sitemap, robots, llms, htaccess, assets ─────────────────────────────
og = Image.new("RGB", (1200, 630), CFG["c"])
im = Image.open(OUT / "img" / f"{PRODS[0]['k']}.webp").convert("RGB")
im.thumbnail((520, 560))
card_ = Image.new("RGB", (im.width + 40, im.height + 40), "white")
card_.paste(im, (20, 20))
og.paste(card_, (1200 - card_.width - 60, (630 - card_.height) // 2))
try:
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(og)
    f1 = ImageFont.load_default(size=64)
    f2 = ImageFont.load_default(size=34)
    d.text((60, 190), f"Filtros de agua {NOM}", font=f1, fill="white")
    d.text((60, 280), "Pago contra entrega · Colombia", font=f2, fill="white")
    d.text((60, 330), "Asesoría por WhatsApp", font=f2, fill="white")
except Exception:
    pass
og.save(OUT / "img" / "og.jpg", "JPEG", quality=86)

shutil.copy(pathlib.Path(__file__).parent / "cb.css", OUT / "cb.css")
shutil.copy(pathlib.Path(__file__).parent / "cb.js", OUT / "cb.js")
sm = '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{DOM}{r}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority></url>" for r, pr in PAGES) + "</urlset>"
w("sitemap.xml", sm)
w("robots.txt", f"User-agent: *\nAllow: /\nContent-Signal: search=yes, ai-input=yes, ai-train=no\nSitemap: {DOM}/sitemap.xml\n")
w("llms.txt", f"# {SITIO}\n> Filtros de agua {NOM} para nevecón en Colombia. Asesoría por WhatsApp y pago contra entrega; no hay pasarela de pago.\n\n## Filtros\n" + "\n".join(f"- [{NOM} {p['corto']} {p['ref']}]({DOM}/{p['slug']}/)" for p in PRODS) + f"\n\n## Ayuda\n- [Pago contra entrega]({DOM}/pago-contra-entrega/)\n- [Ciudades]({DOM}/ciudades/)\n- [Modelos de nevecón]({DOM}/modelos-de-nevecon/)\n")
w(".htaccess", 'RewriteEngine On\nRewriteCond %{HTTPS} !=on\nRewriteCond %{HTTP:X-Forwarded-Proto} !https\nRewriteCond %{HTTP_HOST} !^$\nRewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]\nErrorDocument 404 /404.html\nDirectoryIndex index.html\n'
  '<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp "access plus 1 year"\nExpiresByType text/css "access plus 1 month"\nExpiresByType application/javascript "access plus 1 month"\n</IfModule>\n')
w("404.html", f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página no encontrada | {esc(SITIO)}</title><meta name="robots" content="noindex"><body style="font:16px system-ui;padding:40px;text-align:center"><h1>Página no encontrada</h1><p><a href="/">Volver al inicio</a> · <a href="https://wa.me/{WA}">Escribir por WhatsApp</a></p></body></html>')
print(f"{NOM}: {len(PAGES)} páginas · {len(PRODS)} referencias · {len(MAIN)} ciudades por referencia · {len(MUN)} ciudades · dominio {DOM}")
