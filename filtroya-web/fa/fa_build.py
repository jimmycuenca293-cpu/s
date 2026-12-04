#!/usr/bin/env python3
"""Genera filtrosdeaguanevera.com: tienda online tipo marketplace de filtros de agua para neveras en Colombia (Samsung, LG y Whirlpool).
Uso:  FA_GSC=<token> python3 fa_build.py <carpeta_de_salida>        (queda lista para subir a public_html; sin config.php)"""
import datetime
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
CIUDADES, DIAS_TOP = D.cargar_ciudades()
MUN = D.cargar_municipios()
DIAS = {m['label']: m['dias'] for m in MUN}
DEPS = list(dict.fromkeys(m['d'] for m in MUN))
MUN_DEP = {d: [m for m in MUN if m['d'] == d] for d in DEPS}
MARCAS = D.MARCAS
esc = lambda s: html.escape(str(s), quote=True)
cop = T.cop
PAGS = []
HOY = datetime.date.today().isoformat()
TELH = D.TEL
WA = D.WA

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir(parents=True)


def w(rel, txt):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8")


# ================================================================ imágenes (limpieza y enfoque normal; foto completa, sin recortar) ============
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


(OUT / "img").mkdir()
TAM = {}
for pid, p in PROD.items():
    src = pathlib.Path(p["fuente"] + ".webp")
    TAM[pid] = lienzo(src, OUT / p["img"], 900)
    lienzo(src, OUT / p["img_s"], 460)

# ================================================================ piezas compartidas ====================================================
LOGO = ('<svg viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="12" fill="#ff4b21"/><rect x="14" y="7" width="20" height="34" rx="4.500" fill="#fff"/>'
        '<path d="M14 21h20" stroke="#ff4b21" stroke-width="2"/><path d="M18 13v4M18 25v5" stroke="#ff4b21" stroke-width="2.600" stroke-linecap="round"/>'
        '<path d="M27.500 27c2.600 3.100 3.700 4.600 3.700 6.200a3.700 3.700 0 0 1-7.400 0c0-1.600 1.100-3.100 3.700-6.200z" fill="#1f9bff"/></svg>')
I = {
    "cart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="20" r="1.500"/><circle cx="18" cy="20" r="1.500"/><path d="M2 3h3l2.600 12.500a1 1 0 0 0 1 .8h8.900a1 1 0 0 0 1-.8L20 8H6"/></svg>',
    "pago": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="3"/><path d="M2 10h20M6 15h4"/></svg>',
    "camion": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6h12v10H2zM14 9h4l4 4v3h-8"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    "escudo": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z"/><path d="m8.500 12 2.500 2.500 4.500-5"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.800 7L3 21l2-5.200A8 8 0 1 1 21 12z"/><path d="M8.500 10h7M8.500 13.500h4"/></svg>',
    "ok": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m7.500 12.500 3 3 6-7"/></svg>',
}
MENU = [("/filtros-samsung/", "Samsung"), ("/filtros-lg/", "LG"), ("/filtros-whirlpool/", "Whirlpool"), ("/filtros-internos/", "Filtros internos"), ("/filtros-externos/", "Filtros externos"), ("/ciudades/", "Envíos por ciudad"), ("/guias/", "Guías")]


def cabeza_html(actual=""):
    nav = "".join(f'<a href="{u}"{" class=on" if u == actual else ""}>{t}</a>' for u, t in MENU)
    mega = ('<div class="mega"><button type="button" aria-haspopup="true">☰ Todas las categorías</button><div class="mp">'
            '<div><b>Por marca</b>' + "".join(f'<a href="/filtros-{m}/">Filtros {v["nombre"]}</a>' for m, v in MARCAS.items()) + '</div>'
            '<div><b>Por tipo</b><a href="/filtros-internos/">Filtros internos</a><a href="/filtros-externos/">Filtros externos</a><a href="/guias/como-saber-que-filtro-lleva-mi-nevera/">¿Cuál filtro lleva mi nevera?</a></div>'
            '<div><b>Envíos</b><a href="/ciudades/">Todas las ciudades</a>' + "".join(f'<a href="/filtros-de-agua-nevera-{D.slug(c)}/">Filtros en {c}</a>' for c in CIUDADES[:5]) + '</div></div></div>')
    return (f'<div class="tb"><div class="w"><span>📞 Línea de pedidos: <a href="tel:+{WA}">{TELH}</a></span><span>🚚 Envío a todo Colombia · 🔒 Pago seguro</span><span><a href="/guias/">Guías</a> · <a href="/ciudades/">Ciudades</a></span></div></div>'
            f'<header class="hd"><div class="w hr"><button class="burger" type="button" aria-label="Abrir menú" id="bg">☰</button>'
            f'<a class="logo" href="/" aria-label="Filtros de agua para nevera, inicio">{LOGO}<span class="t"><i>Filtros de agua</i><b>para <em>nevera</em></b></span></a>'
            f'<form class="bus" role="search" id="bf"><label class="sr" for="q">Buscar filtro</label><select aria-label="Categoría" id="qc"><option value="">Todo</option><option value="samsung">Samsung</option><option value="lg">LG</option><option value="whirlpool">Whirlpool</option></select>'
            f'<input id="q" type="search" placeholder="Busca por referencia, modelo o marca (DA29-00020B, LT1000P…)" autocomplete="off"><button type="submit" aria-label="Buscar">🔍</button><div class="res" id="res" hidden></div></form>'
            f'<button class="envia" type="button" data-pick aria-label="Elegir ciudad de envío"><i>📍</i><span><small>Enviar a</small><b data-city>Elige tu ciudad</b></span></button>'
            f'<a class="tel" href="tel:+{WA}"><small>Línea de pedidos</small><b>{TELH}</b></a>'
            f'<a class="cart" href="/carrito.php" aria-label="Ver carrito">{I["cart"]}<i data-cart-n hidden>0</i><span>Carrito</span></a></div>'
            f'<nav class="nv" id="nv"><div class="w">{mega}{nav}<a class="gr" href="/ciudades/">Envío gratis a toda Colombia</a></div></nav></header>'
            '<div class="pk" id="pk" hidden role="dialog" aria-modal="true" aria-label="Elige tu ciudad"><div class="pb"><button class="x" id="pkx" type="button" aria-label="Cerrar">✕</button><h2>¿A dónde enviamos tu filtro?</h2>'
            '<button class="btn" id="pgeo" type="button">📍 Usar mi ubicación</button><p class="pn">Tu ubicación se usa solo en tu navegador para sugerir la ciudad más cercana; no se envía ni se guarda en ningún servidor.</p><div id="pmsg" hidden></div>'
            '<label class="sr" for="psq">Buscar ciudad o municipio</label><input id="psq" type="search" placeholder="O busca tu ciudad o municipio" autocomplete="off"><ul id="pl"></ul></div></div>')


def pie_html_():
    mar = "".join(f'<a href="/filtros-{m}/">Filtros {v["nombre"]}</a>' for m, v in MARCAS.items())
    return (f'<footer class="ft"><div class="top"><div class="w"><b>¿Necesitas ayuda para escoger tu filtro? Llámanos o escríbenos</b><a href="tel:+{WA}">{TELH}</a></div></div>'
            f'<div class="w cols"><div><div class="fh4">Filtros de agua para nevera</div><p style="margin:0">Tienda en línea de filtros de agua para neveras y nevecones Samsung, LG y Whirlpool, con envío a todo Colombia, pago seguro con Wompi.</p>'
            f'<small>Comercio independiente. Samsung, LG y Whirlpool son marcas registradas de sus dueños y se mencionan solo para indicar compatibilidad. No somos su canal oficial.</small></div>'
            f'<div><div class="fh4">Tienda</div>{mar}<a href="/filtros-internos/">Filtros internos</a><a href="/filtros-externos/">Filtros externos</a></div>'
            f'<div><div class="fh4">Ayuda</div><a href="/como-comprar/">Cómo comprar</a><a href="/envios-y-entregas/">Envíos y entregas</a><a href="/contacto/">Contacto</a><a href="/guias/">Guías</a><a href="/ciudades/">Envíos por ciudad</a><a href="/carrito.php">Mi carrito</a><a href="https://wa.me/{WA}">WhatsApp {TELH}</a></div>'
            f'<div><div class="fh4">Legal</div><a href="/terminos.php">Términos y condiciones</a><a href="/garantia-y-retracto.php">Garantía y retracto</a><a href="/privacidad.php">Política de privacidad</a><a href="/quienes-somos/">Quiénes somos</a></div></div>'
            f'<div class="copy">© {datetime.date.today().year} filtrosdeaguanevera.com · Pagos seguros con Wompi · Colombia</div></footer>'
            f'<a class="wa" href="https://wa.me/{WA}?text=Hola%2C%20necesito%20ayuda%20para%20escoger%20el%20filtro%20de%20mi%20nevera" rel="noopener" aria-label="Escribir por WhatsApp">💬 WhatsApp</a>')


FUENTES = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700;800&family=Roboto:wght@400;500;700&display=swap">'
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


def pagina(ruta, title, desc, cuerpo, actual="", jsonld=(), og=None, prio="0.6", noidx=False, barra="", precarga=""):
    title = recorta(title, 66); desc = recorta(desc, 158)
    og = og or "/img/og.jpg"
    gsc = f'<meta name="google-site-verification" content="{GSC}">' if GSC else ""
    t = (f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
         f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{gsc}'
         + ('<meta name="robots" content="noindex,nofollow">' if noidx else f'<link rel="canonical" href="{DOM}{ruta}"><meta name="robots" content="index,follow,max-image-preview:large">')
         + f'<meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="Filtros de agua para nevera"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{DOM}{ruta}"><meta property="og:image" content="{DOM}{og}"><meta property="og:image:alt" content="{esc(title)}"><meta name="twitter:card" content="summary_large_image">'
         f'<meta name="theme-color" content="#ff4b21"><link rel="icon" href="/img/favicon.svg" type="image/svg+xml">{FUENTES}{precarga}<link rel="stylesheet" href="/fa.css?v={CSSV}">{ld(*jsonld)}<script src="/carrito.js" defer></script><script src="/fa.js" defer></script></head>'
         f'<body{" class=has-barra" if barra else ""}>{cabeza_html(actual)}<main>{cuerpo}</main>{barra}{pie_html_()}</body></html>')
    w(ruta.strip("/") + "/index.html" if ruta != "/" else "index.html", t)
    if not noidx: PAGS.append((ruta, prio))


def migas(cr):
    return '<nav class="bc w" aria-label="Ruta">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' if i < len(cr) - 1 else esc(n) for i, (n, u) in enumerate(cr)) + "</nav>"


def encab(cr, kick, h1, lead=""):
    return migas(cr) + f'<div class="ph"><div class="w"><span class="k">{esc(kick)}</span><h1>{esc(h1)}</h1>' + (f"<p>{lead}</p>" if lead else "") + "</div></div>"


def tarjeta(p):
    c = MARCAS[p["marca"]]["color"]
    env = '<span class="tag ok">Envío gratis</span>'
    cin = ''
    ext = p["ubic"] == "externo"
    return (f'<article class="pc" data-m="{p["marca"]}" data-u="{p["ubic"]}" data-e="{0 if p["envio"] else 1}" data-p="{p["precio"]}" data-n="{esc(p["nombre"])}">{cin}'
            f'<a class="pi" href="/{p["slug"]}/"><img src="/{p["img_s"]}" alt="Filtro de agua {esc(p["marca_n"])} {esc(p["ref"])} para nevera ({"externo" if ext else "interno"})" width="{TAM[p["pid"]][0] * 460 // TAM[p["pid"]][1]}" height="460" loading="lazy"></a>'
            f'<div class="b"><span class="m" style="color:{c}">{esc(p["marca_n"])} · {"Externo" if ext else "Interno"}</span><div class="ct"><a href="/{p["slug"]}/">{esc(p["nombre"])}</a></div><span class="ref">Ref. {esc(p["ref"])}</span>'
            f'<div class="pr">{cop(p["precio"])} <small>COP</small></div>{env}<button class="btn" type="button" data-add="{p["pid"]}">Agregar al carrito</button></div></article>')


def grid(ps, cls=""):
    return f'<div class="grid {cls}" data-grid>' + "".join(tarjeta(p) for p in ps) + "</div>"


def fila(ps):
    return '<div class="fila">' + "".join(tarjeta(p) for p in ps) + "</div>"


def sc(h2, cuerpo, id_=""):
    return f'<section class="sc w"' + (f' id="{id_}"' if id_ else "") + f'><h2>{h2}</h2>{cuerpo}</section>'


def bloque(h2, cuerpo, ver=None):
    return f'<section class="bl w"><div class="bh"><h2>{h2}</h2>' + (f'<a href="{ver[0]}">{ver[1]} →</a>' if ver else "") + f"</div>{cuerpo}</section>"


def lista(ps, extra_html=""):
    """Listado con filtros laterales (marca, tipo, envío, precio) y orden: se filtra en el navegador."""
    ms = [(m, v["nombre"]) for m, v in MARCAS.items() if any(p["marca"] == m for p in ps)]
    precios = [p["precio"] for p in ps]
    fl = ('<aside class="fl" id="fl"><div class="fh">Marca</div>' + "".join(f'<label><input type="checkbox" data-f="m" value="{m}"> {n} <small>{sum(1 for p in ps if p["marca"] == m)}</small></label>' for m, n in ms)
          + '<div class="fh">Tipo de filtro</div><label><input type="checkbox" data-f="u" value="interno"> Interno <small>' + str(sum(1 for p in ps if p["ubic"] != "externo")) + '</small></label>'
          '<label><input type="checkbox" data-f="u" value="externo"> Externo <small>' + str(sum(1 for p in ps if p["ubic"] == "externo")) + '</small></label>'
          '<div class="fh">Envío</div><label><input type="checkbox" data-f="e" value="1"> Envío gratis</label>'
          f'<div class="fh">Precio (COP)</div><div class="rg"><input type="number" inputmode="numeric" placeholder="Mín." data-r="min" min="0" aria-label="Precio mínimo"><input type="number" inputmode="numeric" placeholder="Máx." data-r="max" min="0" aria-label="Precio máximo"></div>'
          '<button class="btn o s g" type="button" id="fx" style="margin-top:14px">Limpiar filtros</button></aside>')
    herr = (f'<div class="tools"><button class="btn o s fb" type="button" id="fb">Filtrar</button><span><b id="cn">{len(ps)}</b> {"producto" if len(ps) == 1 else "productos"}</span><label>Ordenar por <select id="ord"><option value="">Más relevantes</option><option value="pa">Menor precio</option><option value="pd">Mayor precio</option><option value="na">Nombre A–Z</option></select></label></div>')
    return f'<div class="w lay">{fl}<div>{herr}{grid(ps)}<p class="vacio" id="nv0" hidden>No hay filtros con esa selección. <a href="#" id="fx2">Quitar filtros</a> o <a href="https://wa.me/{WA}">escríbenos</a> y te ayudamos.</p>{extra_html}</div></div>'


def doc(cr, kick, h1, lead, secs, aside_p=None, otros="", id_pag=""):
    art = "".join(f"<h2>{a}</h2>{b}" for a, b in secs)
    side = ""
    if aside_p is not None: side += f'<div class="pan"><h3>Compra este filtro</h3>{tarjeta(aside_p)}</div>'
    if otros: side += f'<div class="pan"><h3>Más sobre esta referencia</h3>{otros}</div>'
    side += f'<div class="pan"><h3>¿Dudas con tu referencia?</h3><p style="margin:0 0 10px;font-size:.92rem">Mándanos una foto del filtro viejo o de la etiqueta del modelo y te confirmamos el correcto antes de pagar.</p><a class="btn g" href="https://wa.me/{WA}">WhatsApp {TELH}</a></div>'
    return encab(cr, kick, h1, lead) + f'<div class="w doc"><article>{art}</article><aside>{side}</aside></div>'


def dias_de(c):
    d = DIAS.get(c)
    return f"{d} a {d + 2}" if d else "2 a 4"


def por_marca(m): return [p for p in PROD.values() if p["marca"] == m]


INTERNOS = [p for p in PROD.values() if p["ubic"] != "externo"]
EXTERNOS = [p for p in PROD.values() if p["ubic"] == "externo"]
TODOS = list(PROD.values())
BEN = (f'<div class="w"><div class="ben"><div>{I["pago"]}<span><b>Paga como quieras</b><small>Wompi: tarjeta, PSE, Nequi, Bancolombia</small></span></div>'
       f'<div>{I["ok"]}<span><b>Elige cómo pagar</b><small>El método lo escoges al finalizar tu compra</small></span></div>'
       f'<div>{I["camion"]}<span><b>Envío a todo Colombia</b><small>Con guía por correo</small></span></div>'
       f'<div>{I["escudo"]}<span><b>Compra protegida</b><small>Garantía legal y 5 días de retracto</small></span></div></div></div>')


def confianza():
    it=[("escudo","Confirmamos tu referencia antes de despachar","Si dudas, mándanos foto del filtro viejo o la etiqueta de la nevera y te decimos cuál es. Así no compras el equivocado."),
        ("pago","Pago seguro con Wompi","Pagas en la pasarela de Wompi con tarjeta, PSE, Nequi o Bancolombia. Esta tienda no guarda los datos de tu tarjeta."),
        ("ok","Tú eliges cómo pagar","Al finalizar la compra escoges el método de pago que prefieras, con total claridad del valor a pagar."),
        ("camion","Envío con guía y seguimiento","Despachamos por transportadora y te enviamos la guía al correo para que sigas tu pedido."),
        ("chat",f"Atención humana: {TELH}","Llámanos o escríbenos por WhatsApp. Respondemos dudas de referencias, envíos y pagos."),
        ("escudo","Garantía y retracto por ley","Garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto con el filtro sin instalar y en su empaque.")]
    return bloque("Compra tranquilo: así te cuidamos", '<div class="gar">'+"".join(f'<div>{I[i]}<b>{esc(t)}</b><p>{esc(d)}</p></div>' for i,t,d in it)+'</div><p class="nota-c"><a href="/como-comprar/">Cómo comprar paso a paso</a> · <a href="/envios-y-entregas/">Envíos y entregas</a> · <a href="/garantia-y-retracto.php">Garantía y retracto</a> · <a href="/contacto/">Contacto</a></p>')


def busq_ciudad(c, s, m=None):
    """Bloque de búsquedas reales por ciudad (y marca): texto natural + enlaces con la frase que escribe la gente."""
    N = MARCAS[m]["nombre"] if m else "Samsung, LG y Whirlpool"
    ps = por_marca(m) if m else TODOS
    fr = ([f"filtro de agua para nevera {N} en {c}", f"comprar filtro {N} para nevera en {c}", f"filtro nevecón {N} {c}", f"repuesto filtro de agua nevera {N} {c}", f"filtro {N} contra entrega en {c}", f"precio filtro de agua {N} {c}", f"cambiar filtro de agua de la nevera en {c}", f"dónde comprar filtro de nevera en {c}"] if m else
          [f"filtro de agua para nevera en {c}", f"filtro de nevera en {c}", f"comprar filtro de agua para nevecón en {c}", f"repuesto filtro de agua nevera en {c}", f"filtro de agua Samsung en {c}", f"filtro de agua LG en {c}", f"filtro de agua Whirlpool en {c}", f"filtro de nevera contra entrega en {c}", f"dónde comprar filtro de nevera en {c}", f"filtro externo para nevera en {c}", f"filtro interno para nevera en {c}", f"cambio de filtro de nevera en {c}"])
    txt = (f"<p>Si buscas <b>{esc(fr[0])}</b>, aquí lo encuentras con precio visible y envío a tu dirección. "
           f"Muchas personas de {esc(c)} nos escriben con frases como «{esc(fr[1])}», «{esc(fr[2])}» o «{esc(fr[3])}»: es lo mismo que vendemos, filtros nuevos para {esc(N)}, internos y externos, con pago en línea o <b>contra entrega</b>.</p>"
           f"<p>Para escoger bien, mira la referencia impresa en tu filtro actual ({esc(', '.join(p['ref'] for p in ps[:5]))}…) o el modelo de tu nevera. Si no la encuentras, mándanos una foto por WhatsApp al {TELH} y te la confirmamos antes de que pagues.</p>")
    lk = "".join(f'<li><a href="/{p["slug"]}/">Filtro {esc(p["ref"])} en {esc(c)}</a></li>' for p in ps)
    ext = f'<li><a href="/filtros-externos/">Filtro externo para nevera en {esc(c)}</a></li><li><a href="/filtros-internos/">Filtro interno para nevera en {esc(c)}</a></li>'
    return sc(f"Lo que más buscan en {c} y dónde encontrarlo", txt + '<ul class="chips">' + lk + ext + "</ul>"
              + f"<p>Frases frecuentes: {esc('; '.join(fr))}.</p>")


def como_cuidar(c):
    return sc(f"Compra paso a paso desde {c}", f'<ol class="pasos2"><li><b>Escoge tu filtro.</b> Por marca, referencia o modelo de nevera.</li><li><b>Agrégalo al carrito</b> y pon tu ciudad ({esc(c)}) para ver el costo y el tiempo de envío.</li><li><b>Elige cómo pagar:</b> Wompi (tarjeta, PSE, Nequi, Bancolombia) o contra entrega.</li><li><b>Recibe la guía por correo</b> y sigue tu pedido hasta tu puerta.</li></ol>')


# ================================================================ INICIO ===============================================================
fq_home = [
    ("¿Cómo sé qué filtro necesita mi nevera?", "Mira la referencia impresa en tu filtro viejo (por ejemplo DA29-00020B en Samsung, LT1000P en LG o EDR1RXD1 en Whirlpool) o el modelo de tu nevera. Si no estás seguro, envíanos una foto por WhatsApp y te confirmamos antes de pagar."),
    ("¿Cuánto cuesta un filtro de agua para nevera?", f"Los filtros internos Samsung cuestan {cop(D.P_SAMSUNG_INT)}, el LG LT1000P {cop(D.P_LG_LT1000P)}, los demás filtros LG {cop(D.P_LG_OTROS)}, los Whirlpool EveryDrop {cop(D.P_WHIRLPOOL)} y los filtros externos {cop(D.P_EXTERNO)}. El envío es gratis a todo Colombia."),
    ("¿Hacen envíos a todo Colombia?", "Sí. Enviamos por transportadora a ciudades y municipios de todo el país; en las ciudades principales suele llegar en 2 a 4 días hábiles después de aprobado el pago, y te enviamos la guía por correo."),
    ("¿Puedo pagar contra entrega?", "Sí. Puedes pagar en línea con Wompi (tarjeta, PSE, Nequi o Bancolombia) o contra entrega, en efectivo a la transportadora al recibir."),
    ("¿Cada cuánto debo cambiar el filtro?", "Cada 6 meses o cuando la luz de tu nevera lo indique. Si el agua sabe o huele raro o sale con poca presión, probablemente ya es hora."),
    ("¿Venden filtros internos y externos?", "Sí. Los internos van dentro de la nevera y los externos en la manguera de agua. Tenemos ambos para Samsung, LG y Whirlpool."),
    ("¿Son filtros nuevos?", "Sí, todos son nuevos y vienen en su empaque. Somos un comercio independiente: Samsung, LG y Whirlpool son marcas de sus dueños y las nombramos solo para indicar compatibilidad."),
    ("¿Qué garantía tienen?", "Tienes la garantía legal de la Ley 1480 de 2011 y 5 días hábiles de retracto si el filtro llega sin instalar y en su empaque."),
]
SL = [("#ff4b21", "#ff8a3d", "Tienda de filtros · Colombia", "h1", "Filtros de agua para nevera Samsung, LG y Whirlpool", "Internos y externos, nuevos y en su empaque. Encuentra el tuyo por referencia o modelo.", "#catalogo", "Ver todos los filtros", "sam-cin-o"),
      ("#0a9b5f", "#12c57a", "Envío gratis", "h2", f"LG LT1000P a {cop(D.P_LG_LT1000P)}", "El filtro LG más pedido, con envío gratis a todo Colombia.", "/filtro-lg-lt1000p/", "Comprar ahora", "lg-1000-o"),
      ("#2c3550", "#4a3f9f", "Paga como prefieras", "h2", "Elige tu método al finalizar", "Tarjeta, PSE, Nequi o Bancolombia, y más opciones en el último paso de tu compra.", "/filtros-whirlpool/", "Ver filtros Whirlpool", "wp-1-o")]
slides = "".join(f'<a class="sl" href="{u}" style="--c1:{c1};--c2:{c2}"><div class="x"><em>{esc(k)}</em><{tg}>{esc(h)}</{tg}><p>{esc(pp)}</p><span class="btn">{esc(b)}</span></div><div class="im"><img src="/{PROD[pid]["img_s"]}" alt="Filtro de agua {esc(PROD[pid]["marca_n"])} {esc(PROD[pid]["ref"])}" width="250" height="250"></div></a>' for c1, c2, k, tg, h, pp, u, b, pid in SL)
carr = f'<div class="w"><div class="car" id="car"><div class="tr">{slides}</div><button class="pv" type="button" aria-label="Anterior">‹</button><button class="nx" type="button" aria-label="Siguiente">›</button><div class="dots"></div></div></div>'
cats = [("/filtros-samsung/", "Samsung", "sam-cin-o"), ("/filtros-lg/", "LG", "lg-1000-o"), ("/filtros-whirlpool/", "Whirlpool", "wp-1-o"), ("/filtros-internos/", "Internos", "lg-700-o"), ("/filtros-externos/", "Externos", "sam-ex-o"), ("/filtro-lg-lt1000p/", "Envío gratis", "lg-1000-o")]
catsh = '<div class="w bl"><ul class="cats">' + "".join(f'<li><a href="{u}"><span class="c"><img src="/img/{pid}-400.webp" alt="" width="90" height="90" loading="lazy"></span>{n}</a></li>' for u, n, pid in cats) + "</ul></div>"
find = ('<div class="w"><div class="find"><div><h2>¿Cuál filtro necesita tu nevera?</h2><p>Escoge la marca y la referencia o el modelo y te llevamos a tu filtro.</p></div>'
        '<form id="ff"><select id="fm" aria-label="Marca"><option value="">1. Marca de tu nevera</option>' + "".join(f'<option value="{m}">{v["nombre"]}</option>' for m, v in MARCAS.items()) + '</select>'
        '<select id="fr" aria-label="Referencia" disabled><option value="">2. Referencia</option></select><button class="btn y" type="submit">Ver mi filtro</button></form></div></div>')
finder_js = "<script>window.FA_F=" + json.dumps({m: [{"n": f'{p["ref"]} · {"externo" if p["ubic"] == "externo" else "interno"}' + (f' ({", ".join(p["modelos"][:2])})' if p["modelos"] else ""), "u": f'/{p["slug"]}/'} for p in por_marca(m)] for m in MARCAS}, ensure_ascii=False) + "</script>"
marcas_bl = "".join(bloque(f"Filtros {v['nombre']}", fila(por_marca(m)), (f"/filtros-{m}/", f"Ver todos los filtros {v['nombre']}")) for m, v in MARCAS.items())
duo = ('<div class="w bl duo"><a class="pro" href="/filtro-lg-lt1000p/" style="--c1:#0a9b5f;--c2:#07744a"><h3>Envío gratis a todo Colombia</h3><p>En el LG LT1000P y en todos los filtros: no pagas flete a ninguna ciudad.</p><span>Comprar ahora</span></a>'
       '<a class="pro" href="/guias/como-saber-que-filtro-lleva-mi-nevera/" style="--c1:#2c3550;--c2:#4a3f9f"><h3>¿No sabes cuál es tu filtro?</h3><p>Te explicamos cómo encontrar la referencia en 1 minuto o la confirmamos por WhatsApp.</p><span>Ver la guía</span></a></div>')
pasos = bloque("Comprar es muy fácil", '<ol class="pasos"><li><b>Encuentra tu filtro</b><span>Por referencia, modelo o marca.</span></li><li><b>Agrégalo al carrito</b><span>Revisa el total y el envío.</span></li><li><b>Paga como prefieras</b><span>Eliges el método de pago en el último paso.</span></li><li><b>Recíbelo en casa</b><span>Con guía por correo a toda Colombia.</span></li></ol>')
ciud = bloque("Enviamos a tu ciudad", '<div class="pan"><ul class="chips">' + "".join(f'<li><a href="/filtros-de-agua-nevera-{D.slug(c)}/">{esc(c)}</a></li>' for c in CIUDADES[:36]) + f'</ul><p style="margin:14px 0 0"><a class="btn s" href="/ciudades/">Ver las {len(CIUDADES)} ciudades y municipios</a></p></div>', ("/ciudades/", "Todas las ciudades"))
body = (carr + BEN + confianza() + catsh + bloque("Todos los filtros de agua para nevera", grid(TODOS), ("/filtros-internos/", "Ver internos")).replace('<section class="bl w">', '<section class="bl w" id="catalogo">', 1)
        + find + marcas_bl + duo + pasos + ciud + bloque("Preguntas frecuentes", faq_html(fq_home))
        + bloque("Guías para cuidar el agua de tu nevera", '<ul class="chips">' + "".join(f'<li><a href="/guias/{g[0]}/">{esc(g[2])}</a></li>' for g in T.GUIAS) + "</ul>") + finder_js)
lst = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(TODOS)]}
org = {"@context": "https://schema.org", "@type": "Store", "@id": DOM + "/#tienda", "name": "Filtros de agua para nevera", "url": DOM + "/", "telephone": "+" + WA, "contactPoint": {"@type": "ContactPoint", "telephone": "+" + WA, "contactType": "customer service", "areaServed": "CO", "availableLanguage": "es"}, "areaServed": {"@type": "Country", "name": "Colombia"}, "image": DOM + "/img/og.jpg", "logo": DOM + "/img/logo-512.png",
       "description": "Tienda en línea de filtros de agua para neveras Samsung, LG y Whirlpool con envío a todo Colombia.", "paymentAccepted": "Tarjeta de crédito, tarjeta débito, PSE, Nequi, Bancolombia, contra entrega", "currenciesAccepted": "COP"}
site = {"@context": "https://schema.org", "@type": "WebSite", "url": DOM + "/", "name": "Filtros de agua para nevera", "potentialAction": {"@type": "SearchAction", "target": DOM + "/?q={q}", "query-input": "required name=q"}}
pagina("/", "Filtros de agua para nevera Samsung, LG y Whirlpool | Colombia", "Compra filtros de agua para nevera Samsung, LG y Whirlpool en Colombia: internos y externos, pago con Wompi o contra entrega y envío a todo el país.", body, jsonld=(org, site, lst, faq_ld(fq_home)), prio="1.0")


# ================================================================ MARCAS Y TIPOS =======================================================
def pagina_marca(m):
    v = MARCAS[m]; ps = por_marca(m); N = v["nombre"]
    refs = ", ".join(p["ref"] for p in ps)
    fq = [(f"¿Qué filtro lleva mi nevera {N}?", f"Depende del modelo. Para {N} tenemos las referencias {refs}. Compara la referencia de tu filtro viejo o escríbenos con el modelo de tu nevera."),
          (f"¿Cuánto cuesta un filtro {N}?", "Los precios van de " + cop(min(p['precio'] for p in ps)) + " a " + cop(max(p['precio'] for p in ps)) + " según la referencia; los ves en cada producto."),
          (f"¿Cada cuánto se cambia el filtro de una nevera {N}?", "Cada 6 meses o cuando el indicador de la nevera lo pida."),
          (f"¿Hacen envío de filtros {N} a toda Colombia?", "Sí, enviamos por transportadora a todo el país, con pago en línea o contra entrega.")]
    cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/")]
    extra = (sc(f"Referencias y códigos que se buscan para {N}", '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}/">{esc(p["ref"])}</a></li>' for p in ps) + "".join(f'<li><a href="/referencia/{D.slug(a)}/">{esc(a)}</a></li>' for p in ps for a in p["alias"][:4]) + "</ul>")
             + sc(f"Enviamos filtros {N} a tu ciudad", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-{D.slug(c)}/">{esc(c)}</a></li>' for c in CIUDADES[:40]) + "</ul>")
             + confianza() + sc(f"Preguntas sobre los filtros {N}", faq_html(fq)))
    cuerpo = encab(cr, f"Marca {N}", f"Filtros de agua {N} para nevera en Colombia", esc(v["corto"]) + " Envío a toda Colombia y pago seguro.") + lista(ps) + extra
    pagina(f"/filtros-{m}/", f"Filtros de agua {N} para nevera: precios y referencias | Colombia", f"Filtros de agua {N} para nevera en Colombia: {refs}. Envío a todo el país, pago con Wompi o contra entrega.",
           cuerpo, actual=f"/filtros-{m}/", jsonld=(crumbs_ld(cr), faq_ld(fq), {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{DOM}/{p['slug']}/", "name": p["nombre"]} for i, p in enumerate(ps)]}), prio="0.9")


for m in MARCAS: pagina_marca(m)


def pagina_tipo(slug_, ps, h1, intro, t_title, t_desc):
    fq = [(f"¿Qué es un {h1.split(':')[0].lower()}?", intro), ("¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador de tu nevera lo pida.")]
    cr = [("Inicio", "/"), (h1.split(":")[0], f"/{slug_}/")]
    cuerpo = encab(cr, "Categoría", h1, intro) + lista(ps) + sc("Preguntas frecuentes", faq_html(fq))
    pagina(f"/{slug_}/", t_title, t_desc, cuerpo, actual=f"/{slug_}/", jsonld=(crumbs_ld(cr), faq_ld(fq)), prio="0.8")


pagina_tipo("filtros-internos", INTERNOS, "Filtros internos para nevera: Samsung, LG y Whirlpool", "Los filtros internos van dentro de la nevera, en el compartimento del filtro, y son los que usa tu equipo de fábrica.",
            "Filtros internos para nevera Samsung, LG y Whirlpool | Colombia", "Filtros de agua internos para nevera Samsung, LG y Whirlpool: HAF-CIN, HAF-QIN, LT1000P, EveryDrop y más. Envío a todo Colombia.")
pagina_tipo("filtros-externos", EXTERNOS, "Filtros externos para nevera con dispensador", "Los filtros externos se instalan en la manguera de agua, por fuera de la nevera. Son la solución cuando tu equipo con dispensador no trae filtro interno.",
            "Filtros externos para nevera Samsung, LG y Whirlpool | Colombia", "Filtros externos para nevera con dispensador: Samsung DA29-10105J, LG ADQ73693903 y Whirlpool 4378411RB. Envío a todo Colombia.")


def modelos_html(p):
    N, r, m = p["marca_n"], p["ref"], p["marca"]
    ds = json.dumps(p["modelos"], ensure_ascii=False)
    if p["modelos"]:
        filas = "".join(f'<tr><td><b>{esc(x)}</b></td><td>{esc(N)}</td><td><a href="/nevecon/{D.slug(x)}/">Filtro para la {esc(x)}</a></td></tr>' for x in p["modelos"])
        cab = f'<p>Estos son los modelos de nevecón {esc(N)} que usan el filtro <b>{esc(r)}</b> según el catálogo del fabricante:</p><div class="tw"><table class="t m"><thead><tr><th>Modelo del nevecón</th><th>Marca</th><th>Más información</th></tr></thead><tbody>{filas}</tbody></table></div>'
        pie = f"<p>¿Tu modelo no está en la lista? No significa que no le sirva: compáralo con el código impreso en tu filtro viejo ({esc(r)}" + (f", {esc(', '.join(p['alias'][:3]))}" if p["alias"] else "") + ") o comprueba abajo."
    else:
        cab = (f'<p>Para el filtro <b>{esc(r)}</b> no tenemos una lista cerrada de modelos de nevecón. ' + (esc(p["nota"]) + " " if p["nota"] else f"Sirve para {esc(MARCAS[m]['equipos'])}. ") + "</p>")
        pie = f"<p>Lo más seguro es comparar el código del filtro viejo con <b>{esc(r)}</b>" + (f" (también: {esc(', '.join(p['alias'][:4]))})" if p["alias"] else "") + "."
    chk = (f'<div class="chk" data-modelos=\'{esc(ds)}\' data-ref="{esc(r)}"><label for="cm"><b>¿Le sirve a tu nevecón?</b> Escribe el modelo (está en la etiqueta interior de la puerta o de la pared):</label>'
           f'<div class="cr"><input id="cm" placeholder="Ej. {esc(p["modelos"][0]) if p["modelos"] else "RF28HMEDBSR"}" autocomplete="off" maxlength="30"><button type="button" class="btn s" id="cmb">Comprobar</button></div><p id="cmr" aria-live="polite"></p></div>')
    return cab + pie + f' Si dudas, escríbenos por <a href="https://wa.me/{WA}?text=Hola%2C%20quiero%20confirmar%20si%20el%20filtro%20{r}%20le%20sirve%20a%20mi%20nevecon">WhatsApp</a> con una foto y te lo confirmamos antes de pagar.</p>' + chk


def instalacion_html(p):
    N, r = p["marca_n"], p["ref"]; ext = p["ubic"] == "externo"
    if ext:
        antes = ["Cierra el paso de agua que alimenta la nevera (llave de la manguera).", "Ten a mano una toalla o recipiente: puede salir un poco de agua al desconectar.", "Ubica el filtro viejo en la manguera de agua, detrás o junto a la nevera."]
        pasos = ["Desconecta el filtro viejo de la manguera (según tu instalación, los conectores se sueltan a presión o con rosca).", "Fíjate en la flecha del filtro: indica el sentido del agua (entrada hacia salida).", f"Conecta el filtro {r} nuevo respetando la flecha y asegura bien los dos conectores.", "Abre despacio el paso de agua y revisa que no gotee por ninguna unión.", "Deja correr agua por el dispensador unos minutos para sacar el aire y los residuos del filtro nuevo."]
        nota = "Según el tipo de conectores de tu instalación puedes necesitar un cortador de manguera o accesorios; si tu manguera es de otro diámetro, escríbenos antes de comprar."
    else:
        antes = ["No necesitas cerrar el agua en la mayoría de modelos; revisa el manual de tu nevera por si el tuyo lo pide.", f"Ubica el compartimento del filtro: según el modelo está en la esquina superior del refrigerador, detrás de una tapa, o abajo, detrás de la rejilla frontal.", "Ten a mano una toalla: puede caer un poco de agua al retirar el filtro viejo."]
        pasos = ["Abre la tapa del compartimento del filtro (si la tiene).", "Gira el filtro viejo hasta liberarlo y retíralo con cuidado, sin inclinarlo mucho.", f"Retira los sellos o tapas protectoras del filtro {r} nuevo.", "Introduce el filtro nuevo y gíralo hasta que quede firme y alineado (en muchos modelos se siente un tope o un clic).", "Cierra la tapa y deja correr agua del dispensador unos minutos para purgar el aire y los residuos del carbón.", "Reinicia el indicador de filtro: mantén presionado el botón de reinicio o «filtro» unos 3 segundos (varía según el modelo; mira tu manual)."]
        nota = f"El giro y la posición exacta cambian según el modelo de nevecón {N}. Si tienes el manual a mano, síguelo; si no, mándanos el modelo por WhatsApp y te orientamos."
    li = lambda l: "".join(f"<li>{esc(x)}</li>" for x in l)
    return (f'<div class="inst"><div><h3>Antes de empezar</h3><ul>{li(antes)}</ul></div><div><h3>Paso a paso</h3><ol class="steps">{li(pasos)}</ol></div>'
            f'<div><h3>Después de instalar</h3><ul><li>Revisa que no haya goteos durante los primeros minutos y al día siguiente.</li><li>Descarta los primeros vasos de agua y los primeros cubos de hielo.</li><li>Anota la fecha: el siguiente cambio es a los 6 meses.</li></ul></div>'
            f'<p class="aviso">{esc(nota)}</p></div>')


# ================================================================ FICHA DE PRODUCTO ====================================================
def ficha(p):
    m, N, r = p["marca"], p["marca_n"], p["ref"]; c = MARCAS[m]["color"]; ext = p["ubic"] == "externo"
    fq = T.faq_producto(p, m)
    env = '<span class="tag ok">Envío gratis</span>'
    alias = ", ".join(p["alias"])
    filas = [("Marca", N), ("Referencia", r), ("Tipo", "Externo (en la manguera de agua)" if ext else "Interno (dentro de la nevera)"), ("Cambio recomendado", "Cada 6 meses o cuando el indicador lo pida"), ("Estado", "Nuevo, en su empaque")]
    if p["alias"]: filas.insert(2, ("Otras referencias", alias))
    filas.append(("Se instala", "En la manguera de agua, por fuera de la nevera" if ext else "Dentro de la nevera, en el compartimento del filtro"))
    filas.append(("Se entrega", "Filtro nuevo en su empaque"))
    if p["modelos"]: filas.append(("Nevecones compatibles", f"{len(p['modelos'])} modelos (ver lista abajo)"))
    tabla = '<table class="t">' + "".join(f"<tr><th>{k}</th><td>{esc(v)}</td></tr>" for k, v in filas) + "</table>"
    rel = [q for q in PROD.values() if q["marca"] == m and q["pid"] != p["pid"]][:6] or [q for q in PROD.values() if q["pid"] != p["pid"]][:6]
    tms = T.terminos(p)
    ter = '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}-{t[0]}/">{esc(t[2])}</a></li>' for t in tms) + "".join(f'<li><a href="/referencia/{D.slug(a)}/">Filtro {esc(a)}</a></li>' for a in p["alias"] if D.slug(a)) + "</ul>"
    cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{m}/"), (r, f"/{p['slug']}/")]
    img = f'<img src="/{p["img"]}" alt="Filtro de agua {esc(N)} {esc(r)} para nevera ({esc("externo" if ext else "interno")})" width="{TAM[p["pid"]][0]}" height="{TAM[p["pid"]][1]}" fetchpriority="high">'
    barra = f'<div class="barra"><b>{cop(p["precio"])}</b><button class="btn" type="button" data-barra="linea">Comprar ahora</button></div>'
    caja = (f'<div class="bb" data-tarifa="{D.ENVIO_TARIFA}" data-envio="{1 if p["envio"] else 0}"><div class="pp"><b>{cop(p["precio"])}</b>{env}</div><div class="iva">Precio en pesos colombianos (COP). Producto nuevo.</div>'
            f'<div class="eta"><b>¿A qué ciudad lo enviamos?</b><button class="btn o s" type="button" id="ecb" data-pick>📍 Elegir ciudad o usar mi ubicación</button><p id="etx">Escoge tu ciudad para ver cuánto tarda y cuánto cuesta el envío.</p></div>'
            f'<div class="qty"><span>Cantidad</span><span class="q"><button type="button" id="qm" aria-label="Menos">−</button><input id="qn" value="1" inputmode="numeric" aria-label="Cantidad"><button type="button" id="qp" aria-label="Más">+</button></span></div>'
            f'<button class="btn" type="button" id="cmp" data-pid="{p["pid"]}" data-pago="linea">Comprar ahora</button><button class="btn o cod2" type="button" id="agr" data-pid="{p["pid"]}">Agregar al carrito</button>'
            f'<div class="pay"><span>Wompi</span><span>Tarjeta</span><span>PSE</span><span>Nequi</span><span>Bancolombia</span></div>'
            f'<ul class="ven"><li>{I["ok"]}<span>Eliges el método de pago al finalizar la compra.</span></li><li>{I["camion"]}<span>Envío a todo Colombia con guía por correo.</span></li><li>{I["escudo"]}<span>Garantía legal y 5 días hábiles de retracto.</span></li><li>{I["chat"]}<span>¿Dudas? <a href="https://wa.me/{WA}?text=Hola%2C%20quiero%20confirmar%20el%20filtro%20{r}">WhatsApp {TELH}</a></span></li></ul></div>')
    cuerpo = (migas(cr) + f'<div class="w ficha" style="--c:{c}"><div class="gal"><div class="m">{img}</div><ul class="cf"><li>{I["pago"]}Pago seguro</li><li>{I["camion"]}Envío nacional</li><li>{I["escudo"]}Garantía</li></ul></div>'
              f'<div class="info"><span class="marca" style="--c:{c}">{esc(N)}</span><h1>{esc(p["nombre"])}</h1><div class="refs">Ref. <b>{esc(r)}</b>' + (f" · también: {esc(', '.join(p['alias'][:5]))}" if p["alias"] else "") + f'</div>{caja}</div></div>'
              f'<nav class="tabs" aria-label="Secciones"><div class="w"><a href="#desc">Resumen</a><a href="#espec">Especificaciones</a><a href="#compat">Nevecones compatibles</a><a href="#instalacion">Instalación</a><a href="#envios">Envíos y pagos</a><a href="#preg">Preguntas</a><a href="#mas">Más información</a><a href="#rel">Relacionados</a></div></nav>'
              + sc(f"Resumen del filtro {N} {r}", f'<p>El {esc(p["nombre"])} es un filtro de agua {"externo, que se instala en la manguera de agua" if ext else "interno, que se instala dentro de la nevera"}, para {MARCAS[m]["equipos"]}. ' + (esc(p["nota"]) + " " if p["nota"] else "")
                   + f'Se cambia cada 6 meses o cuando el indicador de tu nevera lo pida. Si tu filtro actual dice {esc(alias or r)}, este es el repuesto que buscas.</p>'
                   + (f'<p><b>Modelos de nevera que lo usan:</b> {esc(", ".join(p["modelos"]))}. Si tu modelo no aparece, compara la referencia de tu filtro viejo.</p>' if p["modelos"] else '<p>Si no estás seguro de que sea el de tu nevera, mándanos por WhatsApp una foto del filtro viejo o de la etiqueta del modelo y te lo confirmamos antes de que pagues.</p>'), "desc")
              + sc("Especificaciones", tabla, "espec")
              + sc(f"Nevecones compatibles con el filtro {r}", modelos_html(p), "compat")
              + sc(f"Cómo instalar el filtro {N} {r}", instalacion_html(p), "instalacion")
              + sc("Envíos y formas de pago", f'<ul><li><b>Envío:</b> a todo Colombia por transportadora, con número de guía a tu correo. En ciudades principales llega en 2 a 4 días hábiles después de aprobado el pago. ' + "El envío es <b>gratis</b>." + '</li><li><b>Pago en línea:</b> Wompi, con tarjeta débito o crédito, PSE, Nequi o botón Bancolombia.</li><li><b>Contra entrega:</b> pagas en efectivo a la transportadora al recibir.</li><li><b>Garantía:</b> garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto con el filtro sin instalar y en su empaque.</li></ul>', "envios")
              + sc("Preguntas frecuentes", faq_html(fq), "preg") + sc("Todo sobre este filtro", ter, "mas")
              + confianza() + bloque(f"Otros filtros que te pueden servir", fila(rel)).replace('<section class="bl w">', '<section class="bl w" id="rel">', 1)
              + sc(f"Enviamos el {r} a tu ciudad", '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-{D.slug(cc)}/">{esc(cc)}</a></li>' for cc in CIUDADES[:30]) + "</ul>"))
    prod = {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "sku": r, "mpn": r, "brand": {"@type": "Brand", "name": N}, "image": [f"{DOM}/{p['img']}"], "description": f"Filtro de agua {N} {r} para nevera ({'externo' if ext else 'interno'}).",
            "category": "Filtros de agua para nevera", "itemCondition": "https://schema.org/NewCondition",
            "offers": {"@type": "Offer", "url": f"{DOM}/{p['slug']}/", "priceCurrency": "COP", "price": str(p["precio"]), "priceValidUntil": f"{datetime.date.today().year + 1}-12-31", "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                       "seller": {"@id": DOM + "/#tienda"}, "shippingDetails": {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": "0" if not p["envio"] else str(D.ENVIO_TARIFA), "currency": "COP"},
                                                                          "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "CO"}, "deliveryTime": {"@type": "ShippingDeliveryTime", "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"}, "transitTime": {"@type": "QuantitativeValue", "minValue": 2, "maxValue": 5, "unitCode": "DAY"}}},
                       "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "CO", "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 5}}}
    if p["alias"]: prod["alternateName"] = p["alias"]
    pagina(f"/{p['slug']}/", f"Filtro {N} {r} para nevera: precio y envío en Colombia", f"Compra el filtro de agua {N} {r} para nevera por {cop(p['precio'])}. " + ("Envío gratis. " if not p["envio"] else "") + "Paga con Wompi o contra entrega; envío a todo Colombia.",
           cuerpo, jsonld=(prod, crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.95", barra=barra, precarga=f'<link rel="preload" as="image" href="/{p["img"]}" fetchpriority="high">')
    for slug_t, ti, h1, de, secs in tms:
        cr2 = cr + [(h1, f"/{p['slug']}-{slug_t}/")]
        otros = '<ul class="chips">' + "".join(f'<li><a href="/{p["slug"]}-{t[0]}/">{esc(t[2])}</a></li>' for t in tms if t[0] != slug_t) + "</ul>"
        secs = list(secs) + ([] if any("Preguntas" in x[0] for x in secs) else [("Preguntas frecuentes", faq_html(fq))]) + [(f"Datos rápidos del filtro {r}", tabla), (f"Compra el filtro {r} con envío a todo Colombia", f"<p>El {esc(p['nombre'])} cuesta <b>{cop(p['precio'])}</b>" + (" con <b>envío gratis</b>" if not p["envio"] else f" más envío ({cop(D.ENVIO_TARIFA)} por pedido)") + f". Pagas en línea con Wompi o contra entrega y lo recibes con guía por correo. ¿Dudas? Escríbenos al {TELH}.</p>")]
        pagina(f"/{p['slug']}-{slug_t}/", ti, de, doc(cr2, f"Filtro {N} {r}", h1, esc(de), secs, p, otros), jsonld=(crumbs_ld(cr2),), og="/" + p["img"], prio="0.7")


for p in PROD.values(): ficha(p)

vistos = set()
for p in PROD.values():
    for a in p["alias"]:
        s = D.slug(a)
        if s in vistos or not s: continue
        vistos.add(s)
        N, r = p["marca_n"], p["ref"]
        cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{p['marca']}/"), (a, f"/referencia/{s}/")]
        fq = [(f"¿El filtro {a} es lo mismo que el {r}?", f"Sí: {a} es otro de los códigos con los que se conoce el filtro {N} {r}. Compara con el de tu nevera antes de pagar."), (f"¿Cuánto cuesta el filtro {a}?", f"Cuesta {cop(p['precio'])}. " + ("Envío gratis." if not p["envio"] else "El envío se suma al pagar y lo ves antes de confirmar.")), ("¿Hacen envíos a toda Colombia?", "Sí, con pago en línea (Wompi) o contra entrega.")]
        ext_ = p["ubic"] == "externo"
        otros_a = [x for x in p["alias"] if x != a]
        secs = [(f"Qué filtro es el {a}", f'<p>{esc(a)} es una de las referencias con las que se conoce el {esc(p["nombre"])}. Aparece así en manuales, empaques y repuestos. ' + (esc(p["nota"]) if p["nota"] else "") + "</p>"
                 + f'<p>Es un filtro {"externo, que va en la manguera de agua" if ext_ else "interno, que va dentro de la nevera"}, para {esc(MARCAS[p["marca"]]["equipos"])}.</p>'),
                (f"Otros nombres del filtro {r}", f"<p>El mismo filtro se encuentra como <b>{esc(r)}</b>" + (", " + ", ".join(f"<b>{esc(x)}</b>" for x in otros_a[:5]) if otros_a else "") + ". Si tu filtro viejo dice cualquiera de estos códigos, el repuesto es el mismo.</p>"),
                ("Cómo comprobar que es el correcto", f"<ol><li>Saca el filtro viejo y busca el código impreso en la carcasa o en la caja.</li><li>Compáralo con <b>{esc(a)}</b> o <b>{esc(r)}</b>.</li><li>Si el código no aparece, busca la etiqueta con el modelo de tu nevera (puerta o pared interior) y revísalo en la lista de modelos compatibles.</li><li>¿Sigues con dudas? Mándanos una foto por WhatsApp al {TELH} y te lo confirmamos antes de pagar.</li></ol>"),
                ("Cómo cambiarlo", "<ol>" + ("<li>Cierra el paso de agua de la manguera.</li><li>Desconecta el filtro viejo de los conectores de entrada y salida.</li><li>Conecta el nuevo respetando el sentido de la flecha.</li><li>Abre el agua, revisa que no gotee y deja correr agua del dispensador unos minutos.</li>" if ext_ else "<li>Ubica el compartimento del filtro (revisa el manual de tu nevera).</li><li>Gira el filtro viejo hasta liberarlo y retíralo.</li><li>Instala el nuevo y gíralo hasta que quede firme.</li><li>Deja correr agua del dispensador unos minutos y reinicia el indicador de filtro.</li>") + "</ol><p>Cámbialo cada 6 meses o cuando el indicador lo pida.</p>"),
                ("Preguntas frecuentes", faq_html(fq))]
        pagina(f"/referencia/{s}/", f"Filtro {a}: referencia del {N} {r} | Compra en Colombia", f"El filtro {a} es el {N} {r} para nevera. Precio {cop(p['precio'])}, envío a todo Colombia, pago con Wompi o contra entrega.",
               doc(cr, f"Referencia {a}", f"Filtro {a}: es el {N} {r}", f"El código <b>{esc(a)}</b> corresponde al filtro de agua {esc(N)} <b>{esc(r)}</b> para nevera.", secs, p), jsonld=(crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.7")

vm = set()
for p in PROD.values():
    for mo in p["modelos"]:
        s = D.slug(mo)
        if s in vm: continue
        vm.add(s)
        N, r = p["marca_n"], p["ref"]
        cr = [("Inicio", "/"), (f"Filtros {N}", f"/filtros-{p['marca']}/"), (f"Nevera {mo}", f"/nevecon/{s}/")]
        fq = [(f"¿Qué filtro lleva la nevera {N} {mo}?", f"Según el catálogo del fabricante, la {mo} usa el filtro {r}. Compara la referencia de tu filtro actual por si acaso."), ("¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador lo pida.")]
        secs = [(f"Filtro para la {N} {mo}", f"<p>El filtro de agua para tu nevera {esc(N)} <b>{esc(mo)}</b> es el <b>{esc(r)}</b> ({esc(p['nombre'])}). Referencia compatible según el catálogo del fabricante.</p>"),
                (f"Cómo cambiar el filtro de tu nevera {N} {mo}", "<ol><li>Ubica el compartimento del filtro (revisa el manual: cambia según el modelo).</li><li>Retira el filtro viejo girándolo hasta liberarlo.</li><li>Instala el nuevo y gíralo hasta que quede firme.</li><li>Deja correr agua del dispensador unos minutos y reinicia el indicador de filtro.</li></ol><p>Cámbialo cada 6 meses o cuando el indicador lo pida.</p>"),
                ("Antes de pagar", f"<p>Compara la referencia impresa en tu filtro actual con <b>{esc(r)}</b>" + (f' (también: {esc(", ".join(p["alias"][:4]))})' if p["alias"] else "") + ". Si no coincide, mándanos una foto por WhatsApp. Enviamos a toda Colombia con pago en línea (Wompi) o contra entrega.</p>"),
                (f"Señales de que tu {N} {mo} necesita filtro nuevo", "<ul><li>El agua sabe u huele raro.</li><li>El dispensador sale con menos presión o más lento.</li><li>Los cubos de hielo salen turbios o con mal olor.</li><li>La luz o el aviso de cambio de filtro está encendido.</li><li>Han pasado 6 meses desde el último cambio.</li></ul>"),
                (f"Otras referencias de filtro {N}", "<p>También tenemos " + ", ".join(f"<a href=\"/{q['slug']}/\">{esc(q['ref'])}</a>" for q in por_marca(p["marca"]) if q["pid"] != p["pid"]) + ". Compara con el de tu nevera antes de pagar.</p>"),
                ("Preguntas frecuentes", faq_html(fq))]
        pagina(f"/nevecon/{s}/", f"Filtro para nevera {N} {mo}: {r} | Colombia", f"Filtro de agua para nevera {N} {mo}: el {r}. Precio {cop(p['precio'])}, envío a todo Colombia, pago con Wompi o contra entrega.",
               doc(cr, f"Nevera {N} {mo}", f"Filtro de agua para nevera {N} {mo}: {r}", f"El filtro para tu nevera {esc(N)} <b>{esc(mo)}</b> es el <b>{esc(r)}</b>.", secs, p), jsonld=(crumbs_ld(cr), faq_ld(fq)), og="/" + p["img"], prio="0.7")

# ================================================================ CIUDADES =============================================================
PIEZAS = ["Enviamos filtros de agua para nevera a {c} por transportadora; el pedido llega con número de guía a tu correo.",
          "Si vives en {c}, puedes pedir tu filtro desde casa: lo despachamos a tu dirección y lo recibes sin salir a buscarlo.",
          "{c} está dentro de nuestra cobertura de envíos: Samsung, LG y Whirlpool, internos y externos.",
          "Pedir un filtro de agua para tu nevera en {c} es fácil: escoges la referencia, pagas y te lo enviamos."]
CONSEJOS = ["Cambia el filtro cada 6 meses; si notas el agua con sabor raro o con menos presión, hazlo antes.", "Deja correr agua del dispensador unos minutos después de instalar el filtro nuevo.",
            "Anota la fecha del cambio para programar el siguiente a los 6 meses.", "Si tu nevera tiene luz de cambio de filtro, reiníciala al instalar el nuevo.", "Confirma la referencia de tu filtro viejo antes de comprar el repuesto."]
cit_slugs = {c: D.slug(c) for c in CIUDADES}
mun_url = {m["label"]: f"/filtros-de-agua-nevera-{m['slug']}/" for m in MUN}
dep_slug = {d: D.slug(d) for d in DEPS}
for mu in MUN:
    c = mu["label"]; s = mu["slug"]; dd = dias_de(c); dep = mu["d"]; principal = mu["main"]
    vecinos = [x for x in MUN_DEP[dep] if x["label"] != c]
    k0 = sum(ord(ch) for ch in s) % max(1, len(vecinos)); vec = (vecinos[k0:] + vecinos[:k0])[:14]
    intro = T.pick("i" + c, PIEZAS).format(c=c); cons = T.pick("c" + c, CONSEJOS, 3)
    fq = [(f"¿Cuánto demora el envío de un filtro de nevera a {c}?", f"A {c} suele tardar unos {dd} días hábiles después de aprobado el pago. Te enviamos el número de guía por correo y el tiempo puede variar según la transportadora."),
          (f"¿Puedo pagar contra entrega en {c}?", "Sí, puedes elegir pago contra entrega: pagas en efectivo a la transportadora al recibir. También puedes pagar en línea con Wompi."),
          (f"¿Qué filtros venden para neveras Samsung, LG y Whirlpool en {c}?", "Filtros internos y externos para las tres marcas: HAF-CIN, HAF-QIN, Aqua-Pure Plus, LT1000P, LT700P, LT800P, LT500P, LT600P, EveryDrop 1 a 5 y los externos."),
          (f"¿Cómo sé qué filtro lleva mi nevera en {c}?", "Mira la referencia impresa en el filtro viejo o el modelo de la nevera (etiqueta interior). Si no la encuentras, envía una foto por WhatsApp al "+TELH+" y te la confirmamos antes de pagar."),
          (f"¿Es seguro pagar en línea desde {c}?", "Sí. Pagas dentro de la pasarela de Wompi (tarjeta, PSE, Nequi o Bancolombia); esta tienda no guarda los datos de tu tarjeta. Si prefieres, elige contra entrega."),
          (f"¿Tienen garantía los filtros que envían a {c}?", "Sí: garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto si el filtro llega sin instalar y en su empaque."),
          (f"¿Cada cuánto debo cambiar el filtro de mi nevera en {c}?", "Cada 6 meses, o antes si el agua sabe u huele raro o sale con menos presión. En zonas con agua dura conviene no alargar el cambio.")]
    if not principal: fq = [fq[0], fq[1], fq[3], fq[4]]
    cr = [("Inicio", "/"), ("Ciudades", "/ciudades/"), (dep, f"/envios/{dep_slug[dep]}/"), (c, f"/filtros-de-agua-nevera-{s}/")]
    cerca = sc(f"También enviamos a otros municipios de {dep}", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[x["label"]]}">{esc(x["label"])}</a></li>' for x in vec) + f'<li><a href="/envios/{dep_slug[dep]}/"><b>Ver todo {esc(dep)}</b></a></li></ul>')
    dep_txt = f"<p>{esc(c)} está en el departamento de {esc(dep)}. El pedido sale por transportadora y llega con guía al correo; el tiempo estimado para {esc(c)} es de {dd} días hábiles (puede variar según la transportadora y la vía).</p>"
    marcas_c = '<ul class="chips">' + "".join(f'<li><a href="/filtro-{m}-{s}/">Filtros {v["nombre"]} en {esc(c)}</a></li>' for m, v in MARCAS.items()) + "</ul>"
    marcas_c = marcas_c if principal else '<ul class="chips">' + "".join(f'<li><a href="/filtros-{m}/">Filtros {v["nombre"]} para enviar a {esc(c)}</a></li>' for m, v in MARCAS.items()) + "</ul>"
    cu = (encab(cr, f"Envíos a {c}, {dep}", f"Filtros de agua para nevera en {c}", f"{esc(intro)} Entrega estimada: <b>{dd} días hábiles</b>. Eliges cómo pagar al finalizar la compra.")
          + lista(TODOS, sc(f"Compra por marca en {c}", marcas_c) + busq_ciudad(c, s) + sc(f"Envíos a {c}, {dep}", dep_txt) + (como_cuidar(c) if principal else "") + cerca + (confianza() if principal else "") + (sc(f"Cuida el agua de tu nevera en {c}", "<ul>" + "".join(f"<li>{x}</li>" for x in cons) + "</ul>") if principal else "") + sc(f"Preguntas de nuestros clientes en {c}", faq_html(fq))))
    pagina(f"/filtros-de-agua-nevera-{s}/", (f"Filtros de agua para nevera en {c} | Samsung, LG, Whirlpool" if principal else f"Filtros de agua para nevera en {c}, {dep} | Envío a todo Colombia"), f"Compra filtros de agua para nevera en {c} ({dep}): Samsung, LG y Whirlpool. Envío en {dd} días hábiles, pago con Wompi o contra entrega.", cu, jsonld=(crumbs_ld(cr), faq_ld(fq)), prio="0.7" if principal else "0.5")
    for m, v in (MARCAS.items() if principal else ()):
        N = v["nombre"]; ps = por_marca(m)
        cr2 = cr[:2] + [(c, f"/filtros-de-agua-nevera-{s}/"), (f"Filtros {N} en {c}", f"/filtro-{m}-{s}/")]
        refs = ", ".join(p["ref"] for p in ps[:4])
        fq2 = [(f"¿Hacen envío de filtros {N} a {c}?", f"Sí. A {c} el pedido suele llegar en {dd} días hábiles, con número de guía por correo."), (f"¿Cuál es el precio del filtro {N} en {c}?", f"Los filtros {N} van de {cop(min(p['precio'] for p in ps))} a {cop(max(p['precio'] for p in ps))}; el precio es el mismo para todo Colombia.")]
        otras = '<ul class="chips">' + "".join(f'<li><a href="/filtro-{mm}-{s}/">Filtros {vv["nombre"]} en {esc(c)}</a></li>' for mm, vv in MARCAS.items() if mm != m) + f'<li><a href="/filtros-de-agua-nevera-{s}/">Todos los filtros en {esc(c)}</a></li></ul>'
        cu2 = (encab(cr2, f"{N} · {c}", f"Filtro de agua {N} para nevera en {c}", f"Filtros {esc(N)} para nevera con envío a {esc(c)} en {dd} días hábiles. {esc(T.pick('p' + m + c, PIEZAS).format(c=c))}")
               + lista(ps, busq_ciudad(c, s, m) + sc(f"Referencias {N} disponibles para {c}", f"<p>{esc(refs)}…</p>") + sc("Otras marcas", otras) + sc(f"Preguntas sobre filtros {N} en {c}", faq_html(fq2))))
        pagina(f"/filtro-{m}-{s}/", f"Filtro de agua {N} para nevera en {c} | Envío a todo Colombia", f"Filtros de agua {N} para nevera en {c}: {refs}. Envío en {dd} días hábiles, pago con Wompi o contra entrega.", cu2, jsonld=(crumbs_ld(cr2), faq_ld(fq2)), prio="0.65")

for dep in DEPS:
    ms = MUN_DEP[dep]; ds = dep_slug[dep]
    cr = [("Inicio", "/"), ("Ciudades", "/ciudades/"), (dep, f"/envios/{ds}/")]
    prin = [m for m in ms if m["main"]]
    dmin = min(m["dias"] for m in ms); dmax = max(m["dias"] for m in ms)
    fq = [(f"¿Hacen envíos de filtros de agua para nevera a {dep}?", f"Sí, enviamos a los {len(ms)} municipios de {dep} que tenemos en cobertura, por transportadora y con guía al correo."),
          (f"¿Cuánto tarda el envío a {dep}?", f"Entre {dmin} y {dmax + 2} días hábiles según el municipio, después de aprobado el pago."),
          (f"¿Puedo pagar contra entrega en {dep}?", "Sí. También puedes pagar en línea con Wompi (tarjeta, PSE, Nequi o Bancolombia).")]
    cu = (encab(cr, f"Departamento · {dep}", f"Filtros de agua para nevera en {dep}", f"Enviamos filtros de agua para neveras Samsung, LG y Whirlpool a {len(ms)} municipios de {esc(dep)}. Eliges cómo pagar al finalizar la compra.")
          + (sc(f"Ciudades principales de {dep}", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[m["label"]]}"><b>{esc(m["label"])}</b></a></li>' for m in prin) + "</ul>") if prin else "")
          + sc(f"Todos los municipios de {dep}", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[m["label"]]}">{esc(m["label"])}</a></li>' for m in ms) + "</ul>")
          + como_cuidar(dep) + sc(f"Filtros más pedidos en {dep}", fila(TODOS[:6]))
          + sc(f"Preguntas sobre envíos a {dep}", faq_html(fq)))
    pagina(f"/envios/{ds}/", f"Filtros de agua para nevera en {dep} | Envío a {len(ms)} municipios", f"Filtros de agua para nevera Samsung, LG y Whirlpool con envío a {len(ms)} municipios de {dep}. Eliges cómo pagar al finalizar la compra.", cu, jsonld=(crumbs_ld(cr), faq_ld(fq)), prio="0.6")
cu = (encab([("Inicio", "/"), ("Ciudades", "/ciudades/")], "Cobertura", "Enviamos filtros de agua para nevera a toda Colombia", f"Despachamos a {len(MUN)} municipios de los {len(DEPS)} departamentos. Escoge el tuyo y mira cuánto tarda en llegar.")
      + sc("Ciudades principales", '<ul class="chips">' + "".join(f'<li><a href="{mun_url[m["label"]]}"><b>{esc(m["label"])}</b></a></li>' for m in MUN if m["main"]) + "</ul>")
      + sc("Escoge tu departamento", '<ul class="chips">' + "".join(f'<li><a href="/envios/{dep_slug[d]}/">{esc(d)} <small>({len(MUN_DEP[d])})</small></a></li>' for d in DEPS) + "</ul>"))
pagina("/ciudades/", "Envío de filtros de agua para nevera a toda Colombia | Ciudades", f"Enviamos filtros de agua para nevera Samsung, LG y Whirlpool a {len(MUN)} municipios de Colombia. Eliges cómo pagar al finalizar la compra.", cu, actual="/ciudades/", jsonld=(crumbs_ld([("Inicio", "/"), ("Ciudades", "/ciudades/")]),), prio="0.8")

# ================================================================ GUÍAS ================================================================
for slug_g, ti, h1, de, secs in T.GUIAS:
    cr = [("Inicio", "/"), ("Guías", "/guias/"), (h1, f"/guias/{slug_g}/")]
    otras = '<ul class="chips">' + "".join(f'<li><a href="/guias/{g[0]}/">{esc(g[2])}</a></li>' for g in T.GUIAS if g[0] != slug_g) + "</ul>"
    secs = list(secs) + [("Dónde comprar el filtro y cómo escoger la referencia", f"<p>En esta tienda tienes filtros nuevos para Samsung, LG y Whirlpool, internos y externos. Busca por referencia, por modelo de nevera o por marca; si no estás seguro, escríbenos por WhatsApp al {TELH} y te confirmamos cuál es antes de pagar. Enviamos a todo Colombia y puedes pagar en línea o contra entrega.</p>"), ("Preguntas relacionadas", faq_html(fq_home[:5]))]
    pagina(f"/guias/{slug_g}/", ti, de, doc(cr, "Guía", h1, esc(de), secs, TODOS[0], otras), jsonld=(crumbs_ld(cr), {"@context": "https://schema.org", "@type": "Article", "headline": h1, "inLanguage": "es-CO", "author": {"@type": "Organization", "name": "Filtros de agua para nevera"}, "mainEntityOfPage": DOM + f"/guias/{slug_g}/"}), prio="0.6")
cu = (encab([("Inicio", "/"), ("Guías", "/guias/")], "Ayuda", "Guías para cuidar el agua y el filtro de tu nevera", "Respuestas claras para escoger, cambiar y cuidar el filtro de tu nevera.")
      + sc("Todas las guías", "<ul>" + "".join(f'<li><a href="/guias/{g[0]}/">{esc(g[2])}</a> — {esc(g[3])}</li>' for g in T.GUIAS) + "</ul>"))
pagina("/guias/", "Guías del filtro de agua de la nevera | Filtros de agua para nevera", "Guías para escoger, cambiar y cuidar el filtro de agua de tu nevera Samsung, LG o Whirlpool: referencias, cada cuánto cambiarlo y qué hacer si el agua sabe mal.", cu, actual="/guias/", jsonld=(crumbs_ld([("Inicio", "/"), ("Guías", "/guias/")]),), prio="0.6")
cu = (encab([("Inicio", "/"), ("Quiénes somos", "/quienes-somos/")], "Nosotros", "Quiénes somos", "Tienda en línea de filtros de agua para neveras en Colombia.")
      + sc("Qué hacemos", "<p>Vendemos filtros de agua nuevos, internos y externos, para neveras y nevecones Samsung, LG y Whirlpool, con envío a todo Colombia. Te ayudamos a identificar la referencia correcta antes de que pagues.</p>")
      + sc("Cómo trabajamos", f"<ul><li>Pago en línea con Wompi o contra entrega.</li><li>Envío por transportadora con número de guía.</li><li>Garantía legal (Ley 1480 de 2011) y 5 días hábiles de retracto.</li><li>Atención por teléfono y WhatsApp: {TELH}.</li></ul>")
      + sc("Por qué comprar con nosotros", f"<ul><li>Confirmamos la referencia contigo antes de despachar, para que no compres el filtro equivocado.</li><li>Precios visibles y envío calculado antes de pagar.</li><li>Pago seguro con Wompi o contra entrega.</li><li>Cobertura en {len(MUN)} municipios de Colombia, con guía de seguimiento por correo.</li><li>Atención por WhatsApp y teléfono: {TELH}.</li></ul>")
      + sc("Qué vendemos", "<p>Filtros de agua nuevos para neveras y nevecones: <a href=\"/filtros-samsung/\">Samsung</a> (HAF-CIN, HAF-QIN, Aqua-Pure Plus), <a href=\"/filtros-lg/\">LG</a> (LT1000P, LT700P, LT800P, LT500P, LT600P) y <a href=\"/filtros-whirlpool/\">Whirlpool</a> (EveryDrop 1 a 5), además de <a href=\"/filtros-externos/\">filtros externos</a>.</p>")
      + sc("Marcas", "<p>Somos un comercio independiente. Samsung, LG y Whirlpool son marcas registradas de sus dueños; las mencionamos solo para indicar la compatibilidad de los filtros. No somos su canal oficial.</p>"))
pagina("/quienes-somos/", "Quiénes somos | Filtros de agua para nevera Colombia", "Somos una tienda en línea de filtros de agua para neveras Samsung, LG y Whirlpool con envío a todo Colombia, pago con Wompi y contra entrega.", cu, prio="0.4")

def info(ruta, ti, de, h1, lead, secs, kick="Ayuda"):
    cr = [("Inicio", "/"), (h1, ruta)]
    pagina(ruta, ti, de, doc(cr, kick, h1, lead, secs, TODOS[0]), jsonld=(crumbs_ld(cr),), prio="0.5")


info("/como-comprar/", "Cómo comprar tu filtro de agua para nevera en línea | Colombia", "Compra tu filtro de agua para nevera paso a paso: escoge la referencia, agrega al carrito, paga con Wompi o contra entrega y recibe la guía por correo.",
     "Cómo comprar tu filtro de agua para nevera", "Comprar aquí toma pocos minutos y puedes pagar como prefieras.",
     [("Paso a paso", "<ol><li><b>Encuentra tu filtro</b> con el buscador, por marca (Samsung, LG o Whirlpool) o con el buscador por referencia de la portada.</li><li><b>Confirma la referencia</b>: debe coincidir con la que trae tu filtro viejo o con el modelo de tu nevera.</li><li><b>Agrégalo al carrito</b>, escoge tu ciudad y verás el costo y el tiempo de envío.</li><li><b>Paga</b> en línea con Wompi (tarjeta, PSE, Nequi, Bancolombia) o elige <b>pago contra entrega</b>.</li><li><b>Recibe tu guía por correo</b> y sigue el pedido hasta tu casa.</li></ol>"),
      ("¿Y si no estoy seguro de cuál filtro es?", f"<p>Mándanos una foto del filtro viejo o de la etiqueta del modelo por WhatsApp al <b>{TELH}</b>. Te confirmamos la referencia correcta antes de que pagues.</p>"),
      ("Formas de pago", "<ul><li><b>Wompi:</b> tarjeta débito o crédito, PSE, Nequi y botón Bancolombia. Pagas en la pasarela segura de Wompi.</li><li><b>Contra entrega:</b> pagas en efectivo a la transportadora cuando recibes.</li></ul>")])
info("/envios-y-entregas/", "Envíos de filtros de agua para nevera a toda Colombia", "Cómo enviamos los filtros de agua para nevera: transportadora, tiempos por ciudad, costo del envío, guía por correo y pago contra entrega.",
     "Envíos y entregas a toda Colombia", f"Despachamos a {len(MUN)} municipios por transportadora.",
     [("Tiempos y costos", f"<ul><li>En ciudades principales el pedido suele llegar en <b>2 a 4 días hábiles</b> después de aprobado el pago; en otros municipios puede tardar algo más.</li><li>Envío: <b>gratis</b> a todo Colombia, en todos los productos.</li><li>Te enviamos la <b>guía por correo</b> para seguir tu pedido.</li></ul>"),
      ("Pago contra entrega", "<p>Elige contra entrega al hacer tu pedido y pagas en efectivo a la transportadora al recibir. Te confirmamos el pedido por teléfono o WhatsApp.</p>"),
      ("Revisa tu departamento", '<ul class="chips">' + "".join(f'<li><a href="/envios/{dep_slug[d]}/">{esc(d)}</a></li>' for d in DEPS) + "</ul>")])
info("/contacto/", "Contacto: filtros de agua para nevera | Teléfono y WhatsApp", f"Llama o escribe por WhatsApp al {TELH} para confirmar la referencia de tu filtro de agua para nevera, el envío o tu pedido.",
     "Contacto", f"Atención por teléfono y WhatsApp: {TELH}.",
     [("Cómo contactarnos", f'<ul><li><b>Teléfono y WhatsApp:</b> <a href="tel:+{WA}">{TELH}</a> · <a href="https://wa.me/{WA}">escribir por WhatsApp</a></li><li><b>Pedidos:</b> te confirmamos por teléfono o WhatsApp y te enviamos la guía por correo.</li></ul>'),
      ("Preguntas que nos hacen más seguido", faq_html(fq_home[:5])),
      ("Para ayudarte más rápido", "<p>Envíanos la <b>marca</b> de tu nevera, el <b>modelo</b> (etiqueta interior) o una foto del filtro viejo, y tu <b>ciudad</b>. Con eso te decimos la referencia y el costo de envío.</p>")])

w("404.html", '<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página no encontrada | Filtros de agua para nevera</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/fa.css"></head><body><main class="w" style="padding:60px 0"><h1>No encontramos esa página</h1><p>Busca tu filtro en la <a href="/">tienda</a> o escríbenos por <a href="https://wa.me/' + WA + '">WhatsApp</a>.</p></main></body></html>')

# ================================================================ archivos de apoyo ====================================================
idx = [{"t": p["nombre"], "u": f"/{p['slug']}/", "k": " ".join([p["ref"]] + p["alias"] + p["modelos"] + [p["marca_n"]]).lower(), "p": p["precio"], "m": p["marca"]} for p in PROD.values()]
for m_ in MUN: idx.append({"t": f"Filtros para nevera en {m_['label']}", "u": f"/filtros-de-agua-nevera-{m_['slug']}/", "k": (m_["c"] + " " + m_["d"]).lower(), "p": 0, "m": ""})
w("fa-buscar.json", json.dumps(idx, ensure_ascii=False, separators=(",", ":")))
w("fa-ciudades.json", json.dumps(DIAS, ensure_ascii=False, separators=(",", ":")))
w("fa-muni.json", json.dumps([[m["label"], m["d"], m["dias"], m["slug"]] + (list(m["coord"]) if m["coord"] else []) for m in MUN], ensure_ascii=False, separators=(",", ":")))
w("fa.js", (AQUI / "fa.js").read_text(encoding="utf-8").replace("__WA__", WA))
w("img/favicon.svg", LOGO.replace("<svg viewBox", '<svg xmlns="http://www.w3.org/2000/svg" viewBox'))
og = Image.new("RGB", (1200, 630), (255, 75, 33))
x = 380
for pid in ("sam-cin-o", "lg-1000-o", "wp-1-o"):
    im = Image.open(OUT / PROD[pid]["img_s"]).convert("RGB"); im.thumbnail((250, 400)); og.paste(im, (x, 115)); x += 270
og.save(OUT / "img" / "og.jpg", quality=88)
_lg = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); from PIL import ImageDraw as _ID
_d = _ID.Draw(_lg); _d.rounded_rectangle((0, 0, 511, 511), 120, fill=(255, 75, 33, 255)); _d.rounded_rectangle((149, 75, 363, 437), 48, fill=(255, 255, 255, 255)); _d.line((149, 224, 363, 224), fill=(255, 75, 33, 255), width=22)
_d.ellipse((205, 300, 307, 402), fill=(31, 155, 255, 255)); _d.polygon([(256, 270), (210, 340), (302, 340)], fill=(31, 155, 255, 255))
_lg.save(OUT / "img" / "logo-512.png")
def _sm(lst): return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority></url>\n" for u, pr in lst) + "</urlset>\n"
_cu = {f"/filtros-de-agua-nevera-{m_['slug']}/" for m_ in MUN} | {f"/filtro-{mm}-{m_['slug']}/" for m_ in MUN if m_["main"] for mm in MARCAS}
_ciu = [(u, pr) for u, pr in PAGS if u in _cu or u.startswith("/envios/")]
_ciu_set = {u for u, _ in _ciu}
w("sitemap-tienda.xml", _sm([(u, pr) for u, pr in PAGS if u not in _ciu_set]))
w("sitemap-ciudades.xml", _sm(_ciu))
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<sitemap><loc>{DOM}/{n}</loc><lastmod>{HOY}</lastmod></sitemap>\n" for n in ("sitemap-tienda.xml", "sitemap-ciudades.xml")) + "</sitemapindex>\n")
# Feed para Google Merchant Center (fichas gratuitas en Google Shopping)
_x = lambda t: html.escape(str(t), quote=False)
w("google-merchant.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel><title>Filtros de agua para nevera</title><link>' + DOM + '/</link><description>Filtros de agua para neveras Samsung, LG y Whirlpool</description>\n' + "".join(
    f"<item><g:id>{_x(p['pid'])}</g:id><g:title>{_x(p['nombre'] + ' para nevera')}</g:title><g:description>{_x('Filtro de agua ' + p['marca_n'] + ' ' + p['ref'] + ' para nevera (' + ('externo' if p['ubic'] == 'externo' else 'interno') + '). Producto nuevo. Envío a todo Colombia, pago en línea o contra entrega.')}</g:description><g:link>{DOM}/{p['slug']}/</g:link><g:image_link>{DOM}/{p['img']}</g:image_link><g:availability>in_stock</g:availability><g:price>{p['precio']}.00 COP</g:price><g:condition>new</g:condition><g:brand>{_x(p['marca_n'])}</g:brand><g:mpn>{_x(p['ref'])}</g:mpn><g:identifier_exists>no</g:identifier_exists><g:google_product_category>Home &amp; Garden &gt; Kitchen &amp; Dining &gt; Kitchen Appliance Accessories</g:google_product_category><g:shipping><g:country>CO</g:country><g:service>Estándar</g:service><g:price>{0 if not p['envio'] else D.ENVIO_TARIFA}.00 COP</g:price></g:shipping></item>\n" for p in PROD.values()) + "</channel></rss>\n")
w("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin.php\nDisallow: /carrito.php\nDisallow: /gracias.php\nSitemap: {DOM}/sitemap.xml\nSitemap: {DOM}/sitemap-tienda.xml\nSitemap: {DOM}/sitemap-ciudades.xml\n")
w("llms.txt", f"# Filtros de agua para nevera\n> Tienda en línea de filtros de agua para neveras y nevecones Samsung, LG y Whirlpool en Colombia. Envío a todo el país, pago con Wompi o contra entrega. Teléfono {TELH}.\n\n## Productos\n" + "".join(f"- [{p['nombre']}]({DOM}/{p['slug']}/): {cop(p['precio'])}\n" for p in PROD.values()) + "\n## Marcas\n" + "".join(f"- [Filtros {v['nombre']}]({DOM}/filtros-{m}/)\n" for m, v in MARCAS.items()) + f"\n## Ayuda\n- [Ciudades]({DOM}/ciudades/)\n- [Guías]({DOM}/guias/)\n")
w(".htaccess", "RewriteEngine On\nRewriteCond %{HTTPS} !=on\nRewriteCond %{HTTP:X-Forwarded-Proto} !https\nRewriteCond %{HTTP_HOST} !^$\nRewriteRule ^ https://filtrosdeaguanevera.com%{REQUEST_URI} [L,R=301]\nRewriteCond %{HTTP_HOST} ^www\\. [NC]\nRewriteRule ^ https://filtrosdeaguanevera.com%{REQUEST_URI} [L,R=301]\nErrorDocument 404 /404.html\nOptions -Indexes\n<IfModule mod_headers.c>\nHeader always set X-Content-Type-Options \"nosniff\"\nHeader always set Referrer-Policy \"strict-origin-when-cross-origin\"\nHeader always set X-Frame-Options \"SAMEORIGIN\"\n</IfModule>\nDirectoryIndex index.html index.php\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml\n</IfModule>\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp \"access plus 1 year\"\nExpiresByType text/css \"access plus 1 month\"\nExpiresByType application/javascript \"access plus 1 month\"\n</IfModule>\n")

# ================================================================ SERVIDOR: pedidos, Wompi (llaves), correo y carrito ===================
BASE = AQUI / "base"
for f in BASE.rglob("*"):
    if f.is_file() and f.name != "partes.php":
        d = OUT / f.relative_to(BASE); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, d)
lib = (OUT / "api" / "lib.php").read_text(encoding="utf-8").replace("'82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", "''")
(OUT / "api" / "lib.php").write_text(lib, encoding="utf-8")
cfgs = (OUT / "api" / "config.sample.php").read_text(encoding="utf-8")
for a, b in (("https://filtrodeaguasamsung.com", DOM), ("Filtro de Agua Samsung Colombia", "Filtros de agua para nevera"), ("'correo_remitente' => 'pedidos@filtrosaguanevecones.com'", f"'correo_remitente' => '{D.CORREO_PEDIDOS}'"), ("'host'    => 'smtp.hostinger.com'", "'host'    => 'smtp.gmail.com'"), ("Créalo en Hostinger (Correos) con tu dominio.", "Es tu Gmail: los pedidos salen y llegan a este mismo correo."), ("Usuario = el correo completo del buzón (pedidos@filtrosaguanevecones.com) y clave = la del buzón. Host de Hostinger: smtp.hostinger.com, puerto 465.", "Usa tu Gmail: en 'clave' pega una «contraseña de aplicación» de Google (Cuenta Google → Seguridad → Verificación en 2 pasos → Contraseñas de aplicaciones), NO tu contraseña normal. Si prefieres un buzón de Hostinger: host smtp.hostinger.com, puerto 465, usuario y clave del buzón."), ("'usuario' => 'pedidos@filtrosaguanevecones.com'", f"'usuario' => '{D.CORREO_PEDIDOS}'"), ("pedidos@filtrosaguanevecones.com", "pedidos@filtrosdeaguanevera.com"),
             ("'google_verificacion' => '82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", f"'google_verificacion' => '{GSC}'"), ("'gtm' => 'GTM-5WSNHV66'", "'gtm' => ''"), ("'whatsapp' => '3054796329'", f"'whatsapp' => '{WA[2:]}'"),
             ("'telefono'  => '305 479 6329'", f"'telefono'  => '{TELH}'"),
             ("'correo_avisos'    => 'serviciotecnicoyrepuestoscali@gmail.com'", f"'correo_avisos'    => '{D.CORREO_PEDIDOS}'"),
             ("    // Clave para la tarea programada", f"    // Envío: hoy es gratis en toda la tienda (0). Si algún día quieres cobrarlo, pon aquí la tarifa por pedido en pesos.\n    'envio_tarifa' => {D.ENVIO_TARIFA},\n\n    // Clave para la tarea programada")):
    assert a in cfgs, a
    cfgs = cfgs.replace(a, b)
(OUT / "api" / "config.sample.php").write_text(cfgs, encoding="utf-8")
_cf = cfgs.replace("// Copia este archivo como config.php y llena tus datos. config.php nunca se muestra en la web.", "// ARCHIVO DE CONFIGURACIÓN. Aquí pegas tus llaves de Wompi, la clave del panel y la clave del correo. Nunca se muestra en la web ni se comparte.")
for _a, _b in (("'titular'   => 'Nombre del titular',", "'titular'   => '',"), ("'documento' => 'C.C. o NIT 000.000.000-0',", "'documento' => '',"), ("'direccion' => 'Dirección del negocio',", "'direccion' => '',")):
    assert _a in _cf, _a
    _cf = _cf.replace(_a, _b)
(OUT / "api" / "config.php").write_text(_cf, encoding="utf-8")
pr = {pid: {"nombre": p["nombre"], "ref": p["ref"], "marca": p["marca_n"], "precio": p["precio"], "pack": p["pack"], "slug": p["slug"], "alias": p["alias"], "modelos": p["modelos"], "nota": p["nota"],
            "link_pago": "", "ubic": p["ubic"], "url": p["slug"] + "/", "img": p["img"], "envio": p["envio"]} for pid, p in PROD.items()}
cat = {"fecha": HOY, "ciudades": [m["label"] for m in MUN] + ["Otro municipio"], "ciudades_dep": {d: [m["label"] for m in MUN_DEP[d]] for d in DEPS}, "dias": DIAS, "rutas_ciudad": [], "marcas": [], "paginas": [], "guias": [], "compat": [], "blog": [], "productos": pr}
(OUT / "api" / "catalogo.php").write_text("<?php\n// Generado por fa_build.py: no lo edites a mano.\nreturn json_decode(<<<'JSON'\n" + json.dumps(cat, ensure_ascii=False) + "\nJSON, true);\n", encoding="utf-8")
(OUT / "data").mkdir(exist_ok=True)
(OUT / "data" / ".htaccess").write_text("Require all denied\n")
(OUT / "api" / ".htaccess").write_text('<FilesMatch "^(config|config\\.sample|lib|catalogo|sitio)\\.php$">\nRequire all denied\n</FilesMatch>\n')
MAPA = {"#1428A0": "#ff4b21", "#1428a0": "#ff4b21", "#2F5FE0": "#ff4b21", "#0f1f80": "#d93a14", "#0A1628": "#1b2130", "#DCE3F2": "#e3e6ee", "#4A5A72": "#7a8296", "#F2F5FC": "#f2f3f7", "#E7ECFB": "#fff1ec",
        "#8fb0ff": "#ffc933", "#0b1f6b": "#1f2638", "#1a5cff": "#ff4b21", "#38d6ff": "#ffc933"}
for fcss in ("estilo.css", "pasarela.css"):
    t = (OUT / fcss).read_text(encoding="utf-8")
    for k, v in MAPA.items(): t = t.replace(k, v)
    (OUT / fcss).write_text(t, encoding="utf-8")
(OUT / "fa.css").write_text((AQUI / "fa.css").read_text(encoding="utf-8") + """
/* Páginas de compra (carrito, gracias): el mismo tema */
:root{--accent:var(--brand);--accent-ink:#fff;--accent-soft:var(--brand-s);--deep:var(--ink);--glow:var(--yellow);--muted:var(--mute);--panel:#fff;--ok:var(--green);--ok-soft:var(--green-s)}
main.wrap{max-width:1040px;margin:0 auto;padding:18px 16px 40px}
""", encoding="utf-8")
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
