#!/usr/bin/env python3
"""Tienda B: filtros de agua para neveras Samsung en toda Colombia (SEO orgánico). Diseño y textos propios; carrito, Wompi y pedidos reutilizan el servidor de fa/base.
Uso: SB_DOM=https://tudominio.com SB_WA=57300xxxxxxx SB_TEL="300 xxx xxxx" python3 sb_build.py <carpeta_de_salida>"""
import datetime
import hashlib
import html
import json
import pathlib
import shutil
import sys

from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sb_data as D
import sb_guias as G

AQUI = D.AQUI
OUT = pathlib.Path(sys.argv[1])
DOM, NOM, TEL, WA = D.DOM, D.NOMBRE, D.TEL, D.WA
PROD = D.productos()
MUN = D.FD.cargar_municipios()
DEPS = list(dict.fromkeys(m["d"] for m in MUN))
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
    im = Image.open(src).convert("RGB")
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

# ====================================================================== piezas compartidas
LOGO = ('<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 3C16 14 9 21 9 30a15 15 0 0 0 30 0C39 21 32 14 24 3Z" fill="#0b8aa6"/>'
        '<path d="M17 31a7 7 0 0 0 7 7" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".85"/></svg>')
FUENTES = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap">')
TOP5 = ["bogota", "medellin", "cali", "barranquilla", "cartagena", "bucaramanga", "pereira", "cucuta"]
CIU_URL = {m["slug"]: f"/{slug(m['d'])}/{m['slug']}/" for m in MUN}


def cabeza_html():
    return (f'<div class="mn"><div class="w"><span>Envío gratis a toda Colombia</span><span>Paga en línea o contra entrega</span><span>Compra con retracto de 5 días</span></div></div>'
            f'<header class="hd"><div class="w hr"><a class="lg" href="/" aria-label="{esc(NOM)}, inicio">{LOGO}<span><b>{esc(NOM)}</b><small>FILTROS DE AGUA · COLOMBIA</small></span></a>'
            f'<nav class="nvl" aria-label="Principal"><a href="/#catalogo">Filtros</a><a href="/#buscador">Mi modelo</a><a href="/guias/">Guías</a><a href="/envios/">Envíos</a><a href="/preguntas-frecuentes/">Preguntas</a></nav>'
            f'<a class="ct" href="/carrito.php" aria-label="Ver carrito">Carrito<i data-cart-n hidden>0</i></a></div></header>')


def pie_html_():
    deps = "".join(f'<a href="/{slug(d)}/">{esc(d)}</a>' for d in DEPS[:12])
    return (f'<footer class="ft"><div class="w"><div class="cols"><div><b>{esc(NOM)}</b><p>Tienda en línea de filtros de agua para neveras y nevecones Samsung. Enviamos a todos los municipios de Colombia.</p>'
            f'<small>Samsung es una marca registrada de su dueño y se menciona solo para indicar compatibilidad. Somos una tienda independiente: no somos Samsung ni su canal oficial.</small></div>'
            f'<div><b>Tienda</b>' + "".join(f'<a href="/{p["slug"]}/">{esc(p["corto"])} {esc(p["ref"])}</a>' for p in PROD.values()) + '<a href="/guias/">Guías</a></div>'
            f'<div><b>Ayuda</b><a href="/envios/">Envíos y entregas</a><a href="/preguntas-frecuentes/">Preguntas frecuentes</a><a href="/contacto/">Contacto</a><a href="/carrito.php">Mi carrito</a><a href="/terminos.php">Términos</a><a href="/garantia-y-retracto.php">Garantía y retracto</a><a href="/privacidad.php">Privacidad</a></div>'
            f'<div><b>Envíos por departamento</b>{deps}<a href="/envios/"><u>Ver todos</u></a></div></div>'
            f'<div class="cp">© {datetime.date.today().year} {esc(NOM)} · Pagos seguros con Wompi · Colombia</div></div></footer>'
            f'<a class="wa" href="https://wa.me/{WA}?text=Hola%2C%20necesito%20ayuda%20con%20el%20filtro%20de%20mi%20nevera%20Samsung" rel="noopener" aria-label="Escribir por WhatsApp">WhatsApp</a>')


def pagina(ruta, title, desc, cuerpo, ld=(), prio="0.6", og=None, index=True):
    og = og or PROD["sam-cin-o"]["img"]
    ldh = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False, separators=(",", ":"))}</script>' for x in ld)
    gsc = f'<meta name="google-site-verification" content="{D.GSC}">' if D.GSC else ""
    h = (f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
         f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
         f'<link rel="canonical" href="{DOM}{ruta}"><meta name="robots" content="{"index,follow,max-image-preview:large,max-snippet:-1" if index else "noindex,nofollow"}">'
         f'<meta name="theme-color" content="#0d2b3e"><meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="{esc(NOM)}">'
         f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{DOM}{ruta}"><meta property="og:image" content="{DOM}/{og}">'
         f'<meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/img/favicon.svg" type="image/svg+xml">{gsc}{FUENTES}<link rel="stylesheet" href="/sb.css">{ldh}</head>'
         f'<body>{cabeza_html()}<main>{cuerpo}</main>{pie_html_()}<script src="/carrito.js" defer></script><script src="/sb.js" defer></script></body></html>')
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


def tarjeta(p):
    return (f'<article class="pc"><a href="/{p["slug"]}/"><img src="/{p["img_s"]}" alt="{esc(p["nombre"])}" width="{TAM[p["pid"]][0] * 460 // 900}" height="460" loading="lazy"></a>'
            f'<h3><a href="/{p["slug"]}/">{esc(p["corto"])} · {esc(p["ref"])}</a></h3><div class="rf">{"Filtro externo (va en la manguera)" if p["ubic"] == "externo" else "Filtro interno de repuesto"}</div>'
            f'<div class="pr">{cop(p["precio"])} <small>COP · envío gratis</small></div><button class="btn" type="button" data-add="{p["pid"]}">Agregar al carrito</button></article>')


def grid_prod():
    return '<div class="grid">' + "".join(tarjeta(p) for p in PROD.values()) + "</div>"


def entrega_ld():
    return {"@type": "OfferShippingDetails", "shippingRate": {"@type": "MonetaryAmount", "value": 0, "currency": "COP"}, "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "CO"},
            "deliveryTime": {"@type": "ShippingDeliveryTime", "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"}, "transitTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 8, "unitCode": "DAY"}}}


def producto_ld(p):
    return {"@context": "https://schema.org", "@type": "Product", "name": p["nombre"], "sku": p["pid"], "mpn": p["ref"], "image": f"{DOM}/{p['img']}", "category": "Filtros de agua para neveras",
            "description": f"Filtro de agua {'externo' if p['ubic'] == 'externo' else 'interno'} {p['ref']} para neveras y nevecones Samsung. Producto nuevo, envío gratis a todo Colombia.",
            "offers": {"@type": "Offer", "url": f"{DOM}/{p['slug']}/", "price": p["precio"], "priceCurrency": "COP", "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                       "shippingDetails": entrega_ld(), "hasMerchantReturnPolicy": {"@type": "MerchantReturnPolicy", "applicableCountry": "CO", "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 5}}}


def faq_general(dias=None, lugar="Colombia"):
    d = f"{dias} días hábiles" if dias else "entre 1 y 8 días hábiles, según el municipio"
    return [
        ("¿Cómo sé qué filtro lleva mi nevera Samsung?", "Busca el modelo en la etiqueta interna de la nevera (empieza por RF o RS) y escríbelo en el buscador de la tienda. También puedes mirar la referencia impresa en el filtro viejo, como DA29-00020B o DA97-17376B."),
        ("¿Cada cuánto debo cambiar el filtro?", "Lo habitual es cada 6 meses o cuando el indicador de la nevera lo pida. Si el agua o el hielo cambian de sabor antes, cámbialo antes."),
        (f"¿Cuánto tarda el envío a {lugar}?", f"El envío a {lugar} tarda {d} y no tiene costo."),
        ("¿Cómo puedo pagar?", "Con tarjeta, PSE, Nequi o Bancolombia en la pasarela segura de Wompi, o contra entrega si lo prefieres."),
        ("¿Puedo devolver el filtro?", "Sí. Tienes 5 días de retracto desde que lo recibes, con el producto sin usar y en su empaque. Los detalles están en la página de garantía y retracto."),
    ]


# ====================================================================== portada
BUS_CAT = []
for p in PROD.values():
    for m in p["modelos"]:
        BUS_CAT.append({"t": f"Nevera Samsung {m}", "u": f"/nevera-samsung/{slug(m)}/", "k": f"{m} {p['ref']} {p['corto']}", "p": p["precio"]})
    for a in p["alias"] + [p["ref"]]:
        BUS_CAT.append({"t": f"Referencia {a} → {p['corto']} {p['ref']}", "u": f"/{p['slug']}/", "k": f"{a} {p['ref']} {p['corto']}", "p": p["precio"]})
FAQ_HOME = faq_general() + [("¿Hacen envíos a municipios pequeños?", "Sí. Enviamos a los 32 departamentos y a los municipios de cada uno. Elige el tuyo en la lista de envíos para ver el tiempo de entrega.")]
dep_chips = "".join(f'<a href="/{slug(d)}/">{esc(d)}</a>' for d in DEPS)
top_chips = "".join(f'<a href="{CIU_URL[s]}">{esc(next(m["c"] for m in MUN if m["slug"] == s))}</a>' for s in TOP5 if s in CIU_URL)
cuerpo = (f'<section class="hero"><div class="w hg"><div><span class="ey">Envíos a toda Colombia · Pago seguro</span><h1>Filtros de agua para nevera Samsung</h1>'
          f'<p class="lead">Encuentra el filtro exacto de tu nevecón Samsung escribiendo su modelo. Producto nuevo, envío gratis y entrega en todo el país.</p>'
          f'<form class="fnd" id="buscador" onsubmit="return false"><label for="bq">¿Qué modelo es tu nevera?</label><input id="bq" type="search" placeholder="Ej.: RF28HMEDBSR, RS2630SH o DA29-00020B" autocomplete="off"><div class="fr" id="br" hidden></div>'
          f'<small>El modelo está en la etiqueta dentro de la nevera. ¿No lo encuentras? <a href="https://wa.me/{WA}?text=Hola%2C%20no%20encuentro%20el%20modelo%20de%20mi%20nevera%20Samsung">Escríbenos</a>.</small></form></div>'
          f'<div class="stk">' + "".join(f'<a href="/{p["slug"]}/"><img src="/{p["img_s"]}" alt="{esc(p["nombre"])}" width="{TAM[p["pid"]][0] * 460 // 900}" height="460"><b>{esc(p["corto"])}</b><span>{cop(p["precio"])}</span></a>' for p in PROD.values()) + '</div></div></section>'
          '<div class="w bnd"><span>Envío gratis</span><span>Paga en línea o contra entrega</span><span>Producto nuevo</span><span>5 días de retracto</span></div>'
          f'<section class="bl" id="catalogo"><div class="w"><div class="sh"><div><h2>Elige el filtro de tu nevera Samsung</h2><p>Cuatro referencias, según el modelo de tu equipo.</p></div></div>{grid_prod()}</div></section>'
          '<section class="bl alt"><div class="w"><h2>Pedirlo es fácil</h2><div class="steps"><div><b>Busca tu modelo</b>Escribe el modelo de la nevera o la referencia impresa en el filtro viejo.</div><div><b>Agrega y paga</b>Paga en línea con Wompi o elige contra entrega.</div><div><b>Recíbelo y cámbialo</b>Llega a tu puerta sin costo. El cambio toma un par de minutos y no necesita técnico.</div></div></div></section>'
          f'<section class="bl"><div class="w"><h2>Enviamos filtros Samsung a todo el país</h2><p>Elige tu departamento para ver los municipios y el tiempo de entrega.</p><div class="chips">{top_chips}</div><p></p><div class="chips">{dep_chips}</div></div></section>'
          f'<section class="bl alt"><div class="w"><h2>Guías para cuidar el agua de tu nevera</h2><div class="chips">' + "".join(f'<a href="/guias/{g["slug"]}/">{esc(g["titulo"])}</a>' for g in G.GUIAS) + '</div></div></section>'
          f'<section class="bl"><div class="w tx"><h2>Preguntas frecuentes</h2>{faq_html(FAQ_HOME)}</div></section>')
org = {"@context": "https://schema.org", "@type": "OnlineStore", "name": NOM, "url": DOM + "/", "areaServed": {"@type": "Country", "name": "Colombia"}, "currenciesAccepted": "COP", "paymentAccepted": "Tarjeta, PSE, Nequi, contra entrega"}
if D.TEL_REAL:
    org["contactPoint"] = {"@type": "ContactPoint", "telephone": "+" + WA, "contactType": "customer service", "areaServed": "CO", "availableLanguage": "es"}
pagina("/", "Filtros de agua para nevera Samsung en Colombia | Envío gratis", "Filtros de agua para neveras y nevecones Samsung: HAF-CIN, HAF-QIN, Aqua-Pure Plus y externo. Busca tu modelo, envío gratis a todo Colombia y pago seguro.",
       cuerpo, (org, {"@context": "https://schema.org", "@type": "WebSite", "name": NOM, "url": DOM + "/"}, faq_ld(FAQ_HOME)), "1.0")

# ====================================================================== productos, modelos y referencias
PASOS = {"cin": "Es un filtro redondo: se saca girándolo y el nuevo se coloca girándolo hasta que quede firme.",
         "qin": "Es un filtro de forma cuadrada: se saca y se coloca con un empuje recto, sin girar.",
         "cu1": "Sigue el instructivo que trae la caja; el filtro viejo sale y el nuevo se coloca en el mismo compartimento.",
         "ext": "Va en la manguera de agua, por fuera del nevecón. Se corta el flujo, se conecta el filtro en la línea y se purga el aire."}
for p in PROD.values():
    key = "ext" if p["ubic"] == "externo" else p["slug"].split("-")[1]
    mods = "".join(f'<a href="/nevera-samsung/{slug(m)}/">{esc(m)}</a>' for m in p["modelos"])
    fq = [(f"¿Para qué neveras sirve el {p['corto']} {p['ref']}?", ("Sirve para los modelos de la lista de esta página y para los que usan las referencias equivalentes (" + ", ".join(p["alias"]) + ").") if p["modelos"] else "Sirve para nevecones con dispensador que no traen filtro interno, con instalación en la manguera de agua."),
          ("¿Cómo lo instalo?", PASOS[key] + " Después deja correr agua varios minutos para sacar el aire."), ("¿Cada cuánto se cambia?", "Cada 6 meses o cuando el indicador de la nevera lo pida."),
          ("¿Hay envío gratis?", "Sí, a todo Colombia. El tiempo depende del municipio y va de 1 a 8 días hábiles.")]
    cuerpo = (bc([("Inicio", "/"), (f"{p['corto']} {p['ref']}", None)]) +
              f'<div class="w pg"><div class="im"><img src="/{p["img"]}" alt="{esc(p["nombre"])}" width="{TAM[p["pid"]][0]}" height="{TAM[p["pid"]][1]}"></div><div>'
              f'<h1>{esc(p["nombre"])}</h1><p class="lead">{"Filtro externo para nevecones Samsung con dispensador." if p["ubic"] == "externo" else "Filtro de repuesto para tu nevecón Samsung."} Nuevo, con envío gratis a todo Colombia.</p>'
              f'<div class="bx"><div class="pr">{cop(p["precio"])} <small>COP</small></div><div class="ok">Envío gratis · llega en 1 a 8 días hábiles</div>'
              f'<div class="row"><button class="btn" type="button" data-add="{p["pid"]}" data-ir="1">Comprar ahora</button><button class="btn o" type="button" data-add="{p["pid"]}">Agregar al carrito</button></div>'
              f'<p style="margin:14px 0 0"><b>Pack de 2 filtros: {cop(p["pack"])}</b><br><small>Para todo un año de agua limpia.</small> <button class="btn o" style="padding:6px 14px;margin-left:6px" type="button" data-add="{p["pid"]}" data-pack="1">Agregar pack</button></p></div>'
              f'<table class="sp"><tr><th>Referencia</th><td>{esc(p["ref"])}</td></tr><tr><th>También se conoce como</th><td>{esc(", ".join(p["alias"]) or "—")}</td></tr><tr><th>Tipo</th><td>{"Externo (en la manguera)" if p["ubic"] == "externo" else "Interno (dentro de la nevera)"}</td></tr><tr><th>Cambio</th><td>Cada 6 meses</td></tr></table></div></div>'
              f'<div class="w tx"><h2>Cómo se instala</h2><p>{PASOS[key]} Al terminar, deja correr agua varios minutos y reinicia el aviso del filtro si tu nevera lo tiene.</p>'
              + (f'<h2>Neveras Samsung compatibles</h2><div class="chips">{mods}</div>' if mods else f'<h2>Cuándo elegir el externo</h2><p>{esc(p["nota"])}</p>')
              + f'<h2>Preguntas frecuentes</h2>{faq_html(fq)}</div>'
              f'<section class="bl alt"><div class="w"><h2>Otros filtros Samsung</h2>{"<div class=grid>" + "".join(tarjeta(q) for q in PROD.values() if q is not p) + "</div>"}</div></section>')
    pagina(f"/{p['slug']}/", p["nombre"][:64], f"{p['corto']} {p['ref']} para neveras Samsung: {cop(p['precio'])}, envío gratis a todo Colombia, pago en línea o contra entrega. Producto nuevo."[:158],
           cuerpo, (producto_ld(p), crumbs_ld([("Inicio", "/"), (p["nombre"], f"/{p['slug']}/")]), faq_ld(fq)), "0.9", og=p["img"])

for p in PROD.values():
    for m in p["modelos"]:
        ms = slug(m)
        otros = "".join(f'<a href="/nevera-samsung/{slug(x)}/">{esc(x)}</a>' for x in p["modelos"] if x != m)
        fq = [(f"¿Qué filtro lleva la nevera Samsung {m}?", f"Lleva el {p['corto']} {p['ref']}, que también se conoce como {', '.join(p['alias'][:3])}."), ("¿Cuándo debo cambiarlo?", "Cada 6 meses o cuando el indicador de la nevera lo pida.")]
        cuerpo = (bc([("Inicio", "/"), ("Filtros", "/#catalogo"), (m, None)]) + f'<div class="w tx"><h1>Filtro de agua para nevera Samsung {esc(m)}</h1>'
                  f'<p class="lead">La nevera Samsung {esc(m)} usa el filtro {esc(p["corto"])} con referencia {esc(p["ref"])}.</p></div><div class="w"><div class="grid" style="max-width:560px">{tarjeta(p)}</div></div>'
                  f'<div class="w tx"><h2>Otros modelos que usan el mismo filtro</h2><div class="chips">{otros}</div><h2>Preguntas frecuentes</h2>{faq_html(fq)}</div>')
        pagina(f"/nevera-samsung/{ms}/", f"Filtro de agua nevera Samsung {m} | Envío gratis"[:64], f"Filtro de agua para la nevera Samsung {m}: referencia {p['ref']} ({p['corto']}). {cop(p['precio'])}, envío gratis a todo Colombia."[:158],
               cuerpo, (crumbs_ld([("Inicio", "/"), (m, f"/nevera-samsung/{ms}/")]), faq_ld(fq)), "0.7", og=p["img"])
    for a in p["alias"]:
        sa = slug(a)
        fq = [(f"¿{a} es lo mismo que {p['ref']}?", f"En nuestro catálogo, {a} corresponde al mismo filtro {p['corto']} {p['ref']}. Si tienes dudas, confirma con el modelo de tu nevera.")]
        cuerpo = (bc([("Inicio", "/"), ("Filtros", "/#catalogo"), (a, None)]) + f'<div class="w tx"><h1>Filtro Samsung {esc(a)}: qué es y cuál comprar</h1>'
                  f'<p class="lead">{esc(a)} es una de las referencias con las que se conoce el filtro {esc(p["corto"])} {esc(p["ref"])} de las neveras Samsung.</p></div><div class="w"><div class="grid" style="max-width:560px">{tarjeta(p)}</div></div>'
                  f'<div class="w tx"><h2>Preguntas frecuentes</h2>{faq_html(fq)}</div>')
        pagina(f"/referencia/{sa}/", f"Filtro Samsung {a}: equivalencia y precio"[:64], f"{a} es el filtro {p['corto']} {p['ref']} para neveras Samsung. {cop(p['precio'])} con envío gratis a todo Colombia."[:158],
               cuerpo, (crumbs_ld([("Inicio", "/"), (a, f"/referencia/{sa}/")]), faq_ld(fq)), "0.6", og=p["img"])

# ====================================================================== guías y páginas fijas
for g in G.GUIAS:
    rel = "".join(f'<a href="/guias/{x["slug"]}/">{esc(x["titulo"])}</a>' for x in G.GUIAS if x is not g)
    cuerpo = (bc([("Inicio", "/"), ("Guías", "/guias/"), (g["titulo"], None)]) + f'<article class="w tx"><h1>{esc(g["titulo"])}</h1><p class="lead">{esc(g["lead"])}</p>{g["html"]}'
              f'<div class="bx"><b>¿Ya sabes qué filtro necesitas?</b><div class="row"><a class="btn" href="/#catalogo">Ver filtros Samsung</a><a class="btn o" href="/#buscador">Buscar por modelo</a></div></div>'
              f'<h2>Más guías</h2><div class="chips">{rel}</div></article>')
    pagina(f"/guias/{g['slug']}/", g["titulo"][:64], g["desc"][:158], cuerpo,
           ({"@context": "https://schema.org", "@type": "Article", "headline": g["titulo"], "dateModified": HOY, "inLanguage": "es-CO", "publisher": {"@type": "Organization", "name": NOM}}, crumbs_ld([("Inicio", "/"), ("Guías", "/guias/"), (g["titulo"], f"/guias/{g['slug']}/")])), "0.7")
pagina("/guias/", "Guías de filtros de agua para neveras Samsung", "Guías para identificar, cambiar y cuidar el filtro de agua de tu nevera Samsung.",
       bc([("Inicio", "/"), ("Guías", None)]) + '<div class="w tx"><h1>Guías del filtro de agua Samsung</h1><div class="chips">' + "".join(f'<a href="/guias/{g["slug"]}/">{esc(g["titulo"])}</a>' for g in G.GUIAS) + "</div></div>", (), "0.7")

FQ_PF = faq_general() + G.FAQ_EXTRA
pagina("/preguntas-frecuentes/", "Preguntas frecuentes del filtro de agua Samsung", "Respuestas sobre modelos, cambio, envíos, pagos y retracto de los filtros de agua para neveras Samsung.",
       bc([("Inicio", "/"), ("Preguntas", None)]) + f'<div class="w tx"><h1>Preguntas frecuentes</h1>{faq_html(FQ_PF)}</div>', (faq_ld(FQ_PF),), "0.6")
pagina("/contacto/", f"Contacto | {NOM}", "Escríbenos por WhatsApp o llámanos para escoger el filtro de tu nevera Samsung.",
       bc([("Inicio", "/"), ("Contacto", None)]) + f'<div class="w tx"><h1>Contacto</h1><p>Atención por WhatsApp y teléfono: <b>{esc(TEL)}</b>.</p><p>Horario: lunes a sábado, de 8:00 a. m. a 6:00 p. m.</p>'
       f'<p><a class="btn g" href="https://wa.me/{WA}">Escribir por WhatsApp</a></p></div>', (), "0.4")

# ====================================================================== envíos: departamentos y municipios
filas = "".join(f'<a href="/{slug(d)}/">{esc(d)} ({len(POR_DEP[d])})</a>' for d in DEPS)
pagina("/envios/", "Envíos de filtros de agua Samsung a todo Colombia", "Enviamos filtros de agua para neveras Samsung a los 32 departamentos y 1.100 municipios de Colombia, con envío gratis.",
       bc([("Inicio", "/"), ("Envíos", None)]) + f'<div class="w tx"><h1>Envíos a todo Colombia</h1><p class="lead">Enviamos a los 32 departamentos. El envío no tiene costo y el tiempo va de 1 a 8 días hábiles según el municipio.</p><div class="chips">{filas}</div></div>', (), "0.8")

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
    cuerpo = (bc([("Inicio", "/"), ("Envíos", "/envios/"), (d, None)]) + f'<div class="w tx"><h1>Filtro de agua para nevera Samsung en {esc(d)}</h1>'
              f'<p class="lead">Enviamos filtros HAF-CIN, HAF-QIN, Aqua-Pure Plus y externos a los {len(ms)} municipios de {esc(d)}. Envío gratis; la entrega suele tardar cerca de {dm} días hábiles.</p></div>'
              f'<div class="w">{grid_prod()}</div><div class="w tx"><h2>Municipios de {esc(d)} con envío</h2><div class="chips">{ch}</div><h2>Preguntas frecuentes</h2>{faq_html(fq)}</div>')
    pagina(f"/{slug(d)}/", f"Filtro de agua nevera Samsung en {d} | Envío gratis"[:64], f"Filtros de agua para neveras Samsung con envío gratis a los {len(ms)} municipios de {d}. HAF-CIN, HAF-QIN, Aqua-Pure Plus y externo."[:158],
           cuerpo, (crumbs_ld([("Inicio", "/"), ("Envíos", "/envios/"), (d, f"/{slug(d)}/")]), faq_ld(fq)), "0.8")

INTROS = ["Si tu nevecón Samsung está en {c}, no tienes que salir a buscar el filtro: lo recibes en casa con envío gratis.",
          "Pedir el filtro de la nevera Samsung desde {c} toma unos minutos: buscas tu modelo, pagas y esperas el paquete en tu puerta.",
          "En {c} ({d}) puedes comprar el filtro de agua de tu nevera Samsung sin pagar envío y elegir si pagas en línea o al recibir.",
          "Cambiar el filtro de la nevera Samsung a tiempo mantiene limpios el agua y el hielo; desde {c} lo pides en línea y llega a tu dirección."]
for m in MUN:
    c, d = m["label"], m["d"]
    if slug(c) in DEP_SLUGS: c = f"{c} ({d})"
    h = int(hashlib.md5(m["slug"].encode()).hexdigest(), 16)
    vec = [x for x in POR_DEP[d] if x is not m]
    vec = [vec[(h + i * 7) % len(vec)] for i in range(min(10, len(vec)))] if vec else []
    vec = list(dict.fromkeys(x["slug"] for x in vec))
    vecs = "".join(f'<a href="{CIU_URL[s]}">{esc(next(x["label"] for x in POR_DEP[d] if x["slug"] == s))}</a>' for s in vec)
    dias = f"{m['dias']} a {m['dias'] + 1}" if m["dias"] < 8 else "8"
    fq = faq_general(dias, c)
    cuerpo = (bc([("Inicio", "/"), (d, f"/{slug(d)}/"), (c, None)]) + f'<div class="w tx"><h1>Filtro de agua para nevera Samsung en {esc(c)}</h1><p class="lead">{INTROS[h % 4].format(c=esc(c), d=esc(d))}</p></div>'
              f'<div class="w"><div class="ent"><div><b>Gratis</b><span>Envío a {esc(c)}</span></div><div><b>{dias} días</b><span>hábiles de entrega estimada</span></div><div><b>Wompi o contra entrega</b><span>Tú escoges cómo pagar</span></div></div>{grid_prod()}</div>'
              f'<div class="w tx"><h2>Cómo pedirlo desde {esc(c)}</h2><ol><li>Escribe el modelo de tu nevera en el buscador o elige el filtro de arriba.</li><li>Agrega al carrito y escribe tu dirección en {esc(c)}.</li><li>Paga en línea o elige contra entrega.</li></ol>'
              f'<p>{TXT_REG[D.REGION[d]]}</p><h2>Preguntas frecuentes en {esc(c)}</h2>{faq_html(fq)}'
              + (f'<h2>También enviamos a otros municipios de {esc(d)}</h2><div class="chips">{vecs}</div>' if vecs else "") + f'<p><a href="/{slug(d)}/">Ver todos los municipios de {esc(d)}</a></p></div>')
    pagina(CIU_URL[m["slug"]], f"Filtro de agua nevera Samsung en {c} | Envío gratis"[:64], f"Filtro de agua para nevera Samsung en {c}, {d}: HAF-CIN, HAF-QIN, Aqua-Pure Plus y externo. Envío gratis, llega en {dias} días hábiles."[:158],
           cuerpo, (crumbs_ld([("Inicio", "/"), (d, f"/{slug(d)}/"), (c, CIU_URL[m["slug"]])]), faq_ld(fq)), "0.5")

# ====================================================================== 404, mapa, robots, llms, buscador
w("404.html", f'<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Página no encontrada | {esc(NOM)}</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/sb.css"></head><body>{cabeza_html()}<main class="w tx" style="padding:50px 16px"><h1>No encontramos esa página</h1><p>Busca el filtro de tu nevera Samsung por su modelo.</p><a class="btn" href="/#buscador">Buscar mi modelo</a></main></body></html>')
partes = [PAGS[i:i + 40000] for i in range(0, len(PAGS), 40000)]
sm = lambda L: '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority></url>\n" for u, pr in L) + "</urlset>\n"
ciu_set = {CIU_URL[m["slug"]] for m in MUN}
w("sitemap-tienda.xml", sm([x for x in PAGS if x[0] not in ciu_set]))
w("sitemap-municipios.xml", sm([x for x in PAGS if x[0] in ciu_set]))
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<sitemap><loc>{DOM}/{n}</loc><lastmod>{HOY}</lastmod></sitemap>\n" for n in ("sitemap-tienda.xml", "sitemap-municipios.xml")) + "</sitemapindex>\n")
w("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /admin.php\nDisallow: /carrito.php\nDisallow: /gracias.php\nSitemap: {DOM}/sitemap.xml\n")
w("llms.txt", f"# {NOM}\n> Tienda en línea de filtros de agua para neveras y nevecones Samsung en Colombia. Envío gratis a todo el país, pago con Wompi o contra entrega.\n\n## Filtros\n" + "".join(f"- [{p['nombre']}]({DOM}/{p['slug']}/): {cop(p['precio'])}\n" for p in PROD.values()) + f"\n## Ayuda\n- [Guías]({DOM}/guias/)\n- [Envíos]({DOM}/envios/)\n- [Preguntas frecuentes]({DOM}/preguntas-frecuentes/)\n")
w("sb-buscar.json", json.dumps(BUS_CAT, ensure_ascii=False, separators=(",", ":")))
w("img/favicon.svg", LOGO.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" '))
dom_host = DOM.split("//")[1]
w(".htaccess", f"RewriteEngine On\nRewriteCond %{{HTTPS}} !=on\nRewriteCond %{{HTTP:X-Forwarded-Proto}} !https\nRewriteCond %{{HTTP_HOST}} !^$\nRewriteRule ^ https://{dom_host}%{{REQUEST_URI}} [L,R=301]\nRewriteCond %{{HTTP_HOST}} ^www\\. [NC]\nRewriteRule ^ https://{dom_host}%{{REQUEST_URI}} [L,R=301]\nErrorDocument 404 /404.html\nOptions -Indexes\nDirectoryIndex index.html index.php\n"
  '<IfModule mod_headers.c>\nHeader always set X-Content-Type-Options "nosniff"\nHeader always set Referrer-Policy "strict-origin-when-cross-origin"\nHeader always set X-Frame-Options "SAMEORIGIN"\n</IfModule>\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml\n</IfModule>\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/webp "access plus 1 year"\nExpiresByType text/css "access plus 1 month"\nExpiresByType application/javascript "access plus 1 month"\n</IfModule>\n')
shutil.copy(AQUI / "sb.css", OUT / "sb.css")
(OUT / "sb.js").write_text((AQUI / "sb.js").read_text(encoding="utf-8"), encoding="utf-8")

# ====================================================================== servidor (carrito, pedidos, Wompi) tomado de fa/base
BASE = D.RAIZ / "fa" / "base"
for f in BASE.rglob("*"):
    if f.is_file() and f.name not in ("partes.php", "estilo.css", "pasarela.css"):
        d_ = OUT / f.relative_to(BASE)
        d_.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, d_)
MAPA = {"#1428A0": "#0b8aa6", "#1428a0": "#0b8aa6", "#2F5FE0": "#0b8aa6", "#0f1f80": "#07687e", "#0A1628": "#0d2b3e", "#DCE3F2": "#d8e6ec", "#4A5A72": "#3d5566", "#F2F5FC": "#f4f9fb", "#E7ECFB": "#e6f5f8",
        "#8fb0ff": "#9fe3f3", "#0b1f6b": "#0d2b3e", "#1a5cff": "#0b8aa6", "#38d6ff": "#9fe3f3"}
for fcss in ("estilo.css", "pasarela.css"):
    t = (BASE / fcss).read_text(encoding="utf-8")
    for k, v in MAPA.items():
        t = t.replace(k, v)
    (OUT / fcss).write_text(t, encoding="utf-8")
lib = (OUT / "api" / "lib.php").read_text(encoding="utf-8").replace("'82OYND3le6w8UJopCSGa_ge39KLuH_feDaw1AUrFIZU'", "''")
(OUT / "api" / "lib.php").write_text(lib, encoding="utf-8")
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
cfg = "\n".join(l for l in cfg.split("\n") if "738e4767" not in l)
(OUT / "api" / "config.sample.php").write_text(cfg, encoding="utf-8")
(OUT / "api" / "config.php").write_text(cfg.replace("// Copia este archivo como config.php y llena tus datos. config.php nunca se muestra en la web.", "// ARCHIVO DE CONFIGURACIÓN: aquí pegas tus llaves de Wompi, la clave del panel y el correo. Nunca se muestra en la web."), encoding="utf-8")
pr = {pid: {"nombre": p["nombre"], "ref": p["ref"], "marca": "Samsung", "precio": p["precio"], "pack": p["pack"], "slug": p["slug"], "alias": p["alias"], "modelos": p["modelos"], "nota": p["nota"],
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
        . '<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">'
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
