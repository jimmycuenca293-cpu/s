# -*- coding: utf-8 -*-
"""servicio-tecnico-en-cartagena.com: sitio MULTIMARCA de una sola ciudad (Cartagena, Colombia).

Se ejecuta DESPUÉS de cst_build.py (CST_CENTRO=1 CST_RAIZ=cartagena CST_INTL=1 CST_SITIO=i_cartagena), que deja las 9 marcas
(cada una con su carpeta /<marca>/ y sus páginas por equipo y por zona) y la portada de Samsung en la raíz.

Qué hace:
  1. Quita "independiente" y la página "autorizado o independiente" (la identidad es "servicio técnico", sin afirmar ni negar nada).
  2. La portada es la de Samsung (marca principal) y lleva la sección de neveras y nevecones de todas las marcas.
  3. /marcas/ + /zonas/ + /busquedas/.
  4. Páginas multimarca de SEO local: por equipo, por zona y por equipo y zona, con enlaces a las páginas de cada marca.
  5. Páginas neutras de contacto, quiénes somos, términos y privacidad.
  6. Sitemap, robots (Content-Signal), llms.txt y clave IndexNow.

Uso: python3 cst_cartagena.py <carpeta_salida> [tokens_search_console_separados_por_coma] [telefono_con_+]
No lee nada de internet. Todo sale de la carpeta ya construida y de los datos del generador."""
import datetime
import html as H
import json
import pathlib
import re
import secrets
import shutil
import sys
import urllib.parse

OUT = pathlib.Path(sys.argv[1])
GSC = [x for x in (sys.argv[2] if len(sys.argv) > 2 else "").split(",") if x]
TEL = sys.argv[3] if len(sys.argv) > 3 else "+57 301 381 0242"
WA = re.sub(r"\D", "", TEL)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cst_sitio import DOM_INTL as DOM          # noqa: E402
from cst_datos import M as _M, BRANDS_ORDER as _BO   # noqa: E402
from cst_colombia import CARTAGENA               # noqa: E402

esc = H.escape
HOY = datetime.date.today().isoformat()
NOMBRE = "Servicio Técnico en Cartagena"
BL = [b for b in _BO if (OUT / b).exists()]
BN = {b: _M[b]["nombre"] for b in BL}
ZONAS = CARTAGENA["zonas"]          # (slug, nombre, texto, tipo)
SECTORES = CARTAGENA["sectores"]    # slug -> (frase, texto, [slugs de zonas])
ZN = {z[0]: z[1] for z in ZONAS}
ZT = {z[0]: z[2] for z in ZONAS}
ZTIPO = {z[0]: z[3] for z in ZONAS}
Z2S = {z: (k, v[0]) for k, v in SECTORES.items() for z in v[2]}


def leer(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


def escribir(p, t):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(t, encoding="utf-8")


def wa_url(msg):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(msg)


# ═══════════════════════════ 1. limpieza: sin "independiente" ═══════════════════════════
n_l = 0
B = "|".join(re.escape(n) for n in BN.values())
SUBS = [
    (re.compile(r"Servicio técnico independiente\. "), ""),
    (re.compile(r"Somos un servicio técnico independiente en Cartagena, "), "Somos un servicio técnico en Cartagena, "),
    (re.compile(r" Somos un servicio técnico independiente: no somos el fabricante de (?:%s), y el nombre de la marca se usa solo para indicar qué equipos reparamos\." % B),
     " Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos."),
    (re.compile(r"Somos un servicio técnico independiente: no pertenecemos a (?:%s) ni estamos designados por la marca\." % B), "Los nombres de marca pertenecen a sus propietarios."),
    (re.compile(r"Quiénes somos: servicio técnico independiente de equipos ((?:%s)) a domicilio en Cartagena\." % B), r"Quiénes somos: servicio técnico de equipos \1 a domicilio en Cartagena."),
    (re.compile(r"Un servicio técnico independiente para equipos ((?:%s))" % B), r"Servicio técnico para equipos \1 en Cartagena"),
    (re.compile(r"¿Son el servicio técnico oficial de ((?:%s))\?" % B), r"¿Quién atiende mi equipo \1 en Cartagena?"),
    (re.compile(r"No\. Somos un servicio técnico independiente\. El nombre ((?:%s)) se usa solo para indicar qué equipos reparamos\." % B),
     r"Te atiende nuestro servicio técnico a domicilio en Cartagena. El nombre \1 se usa solo para indicar qué equipos reparamos."),
    (re.compile(r"Somos un servicio técnico independiente y no representamos a (?:%s); la garantía de fábrica es del fabricante o vendedor\." % B), "La garantía de fábrica es del fabricante o vendedor."),
    (re.compile(r" Somos un servicio técnico independiente\."), ""),
]
for b in BL:
    d = OUT / b / "servicio-tecnico-autorizado-o-independiente"
    if d.exists():
        shutil.rmtree(d)
for f in list(OUT.rglob("*.html")) + [OUT / "llms.txt"] + list(OUT.glob("sitemap-*.xml")):
    if not f.exists():
        continue
    t = o = leer(f)
    t = re.sub(r"<li>\s*<a[^>]*autorizado-o-independiente[^>]*>.*?</a>\s*</li>", "", t, flags=re.S)
    t = re.sub(r"\s*Más detalle en <a[^>]*autorizado-o-independiente[^>]*>.*?</a>\.?", "", t, flags=re.S)
    t = re.sub(r"<a[^>]*autorizado-o-independiente[^>]*>.*?</a>", "", t, flags=re.S)
    t = re.sub(r"<url><loc>[^<]*autorizado-o-independiente[^<]*</loc>.*?</url>", "", t, flags=re.S)
    if f.suffix == ".txt":
        t = re.sub(r"[^\n]*autorizado-o-independiente[^\n]*\n", "", t)
    for rx, rep in SUBS:
        t = rx.sub(rep, t)
    if t != o:
        escribir(f, t)
        n_l += 1
quedan = [str(f.relative_to(OUT)) for f in OUT.rglob("*.html") if re.search(r"[Ii]ndependiente|autorizado-o", leer(f))]
print("limpieza:", n_l, "archivos; con 'independiente':", len(quedan), quedan[:4])

# ═══════════════════════════ 2. la portada de Samsung se queda en la raíz ═══════════════════════════
home_sam = leer(OUT / "index.html")
HEAD_TPL, BODY_TPL = home_sam.split("</head>", 1)
BU = lambda b: "/" if b == "samsung" else f"/{b}/"   # noqa: E731  la portada de Samsung es la raíz

# ═══════════════════════════ datos de equipos ═══════════════════════════
EQ = [
    dict(k="neveras", n="neveras", ns="nevera", t="Neveras y nevecones", art="la nevera",
         f=["no enfría o enfría poco", "forma escarcha o hielo de más", "gotea agua por dentro o por debajo", "hace ruido o un zumbido fuerte",
            "el compresor arranca y se apaga a cada rato", "no sale agua ni hielo del dispensador"],
         nota="En Cartagena el calor y la humedad hacen trabajar más al compresor; dejar espacio de ventilación detrás de la nevera y limpiar el condensador ayuda a evitar fallas.",
         faq=("¿Por qué mi nevera no enfría en Cartagena?", "Las causas más comunes son un ventilador del evaporador detenido, hielo que tapa el paso de aire, un sensor de temperatura dañado o un compresor que no arranca. El técnico lo confirma en tu casa antes de dar el valor.")),
    dict(k="lavadoras", n="lavadoras", ns="lavadora", t="Lavadoras", art="la lavadora",
         f=["no llena de agua", "no desagua o se queda con agua en el tambor", "no centrifuga", "hace ruido fuerte o vibra", "la puerta no abre o no cierra", "muestra un código de error"],
         nota="Antes de llamar, revisa que la llave del agua esté abierta, que la manguera de desagüe no esté doblada y que no haya una prenda atascada en el filtro.",
         faq=("¿Por qué mi lavadora no centrifuga?", "Suele ser una carga mal repartida, un desagüe tapado, un sensor de tapa o de nivel, o una falla del motor o de la placa. Si el código de error se repite al reiniciar, conviene que lo revise un técnico.")),
    dict(k="secadoras", n="secadoras", ns="secadora", t="Secadoras", art="la secadora",
         f=["no calienta", "tarda mucho en secar", "hace ruido al girar", "se apaga sola", "huele a quemado", "muestra un código de error"],
         nota="La pelusa acumulada en el filtro y en el ducto es la causa más frecuente de que seque mal y de recalentamientos: límpialos después de cada ciclo.",
         faq=("¿Por qué mi secadora tarda mucho en secar?", "Casi siempre es el filtro de pelusa o el ducto de salida tapados, o una resistencia o sensor que falla. Si huele a quemado, desconéctala y no la uses hasta que la revise un técnico.")),
    dict(k="aires-acondicionados", n="aires acondicionados", ns="aire acondicionado", t="Aires acondicionados", art="el aire acondicionado",
         f=["no enfría", "gotea agua dentro de la casa", "hace ruido o vibra", "tiene mal olor", "se apaga solo o no enciende", "muestra un código de error"],
         nota="En una ciudad costera como Cartagena el uso es casi permanente y el salitre afecta la unidad exterior: el mantenimiento periódico evita muchas fallas.",
         faq=("¿Cada cuánto debo darle mantenimiento a mi aire acondicionado en Cartagena?", "Con uso diario y brisa marina conviene una revisión periódica de filtros, serpentines, drenaje y unidad exterior. El técnico te indica cada cuánto según tu equipo y tu zona.")),
    dict(k="cocinas-y-hornos", n="cocinas y hornos", ns="cocina u horno", t="Cocinas y hornos", art="la cocina o el horno",
         f=["el horno no calienta o calienta mal", "los quemadores no encienden", "la perilla no gira", "la placa de inducción marca error", "la puerta del horno no cierra bien"],
         nota="Si hueles a gas: cierra la llave de paso, ventila el lugar, no enciendas luces ni llamas y llama al proveedor de gas antes de usar la cocina.",
         faq=("Mi estufa huele a gas, ¿qué hago?", "Cierra la llave de paso, abre ventanas, no accione interruptores ni encienda llamas y llama a tu proveedor de gas. No uses la cocina hasta que la revise un técnico.")),
    dict(k="lavavajillas", n="lavavajillas", ns="lavavajillas", t="Lavavajillas", art="el lavavajillas",
         f=["no drena y deja agua en el fondo", "no lava bien", "deja residuos blancos", "gotea", "no enciende o no avanza el ciclo"],
         nota="Limpiar el filtro inferior y usar sal y abrillantador según el manual evita muchas fallas de lavado y de desagüe.",
         faq=("¿Por qué mi lavavajillas deja residuos blancos?", "Suele ser agua dura, falta de sal o de abrillantador, o un filtro y brazos de lavado tapados. Si persiste después de limpiarlos, revisa la bomba y el sensor de nivel con un técnico.")),
    dict(k="microondas", n="microondas", ns="microondas", t="Microondas", art="el microondas",
         f=["no calienta", "hace chispas dentro", "el plato no gira", "no enciende", "la puerta no cierra bien"],
         nota="Si el microondas hace chispas o la puerta no cierra bien, deja de usarlo: puede ser un riesgo.",
         faq=("¿Vale la pena reparar un microondas?", "Depende de la falla y del valor del equipo. El técnico revisa el microondas, te explica la causa y te da el valor por escrito para que decidas si reparar o cambiar.")),
    dict(k="centros-de-lavado", n="centros de lavado", ns="centro de lavado", t="Centros de lavado", art="el centro de lavado",
         f=["no llena de agua", "no centrifuga", "no seca bien", "hace ruido o vibra", "muestra un código de error"],
         nota="Los centros de lavado juntan lavadora y secadora en una torre: una falla de desagüe o de ventilación puede afectar a las dos partes.",
         faq=("¿Reparan centros de lavado en Cartagena?", "Sí, a domicilio, según la marca y el modelo. Escríbenos por WhatsApp con la marca, el modelo y la falla, y coordinamos la visita.")),
]
EQD = {e["k"]: e for e in EQ}
# disponibilidad real por marca: solo se enlaza lo que existe
BRAND_EQ = {e["k"]: [b for b in BL if (OUT / b / f"reparacion-{e['k']}" / "index.html").exists()] for e in EQ}
EQ = [e for e in EQ if BRAND_EQ[e["k"]]]
EQD = {e["k"]: e for e in EQ}
BRAND_ZONA = {z[0]: [b for b in BL if (OUT / b / f"servicio-tecnico-{z[0]}" / "index.html").exists()] for z in ZONAS}
BRAND_EQZ = {(e["k"], z[0]): [b for b in BL if (OUT / b / f"reparacion-{e['k']}-{z[0]}" / "index.html").exists()] for e in EQ for z in ZONAS}
print("equipos:", [(e["k"], len(BRAND_EQ[e["k"]])) for e in EQ])

TIPO_TXT = {
    "alta": "En {z} predominan los edificios y torres de apartamentos, muchos frente al mar. Para coordinar la visita, avísanos el nombre del edificio o conjunto y el piso: así el técnico llega preparado para la portería y el parqueadero.",
    "hist": "En {z} abundan las casas coloniales y los edificios antiguos de calles angostas. Cuéntanos la dirección exacta y si hay escaleras o un piso sin ascensor, para que el técnico lleve lo necesario.",
    "media": "En {z} hay casas y edificios residenciales. Escríbenos la dirección y el barrio, y coordinamos la franja de la visita.",
    "res": "En {z} hay conjuntos y urbanizaciones cerca del mar, muchos con control de acceso. Danos el nombre del conjunto y la torre o casa para avisar a la portería.",
    "pop": "En {z} atendemos casas y apartamentos en barrios populosos. Para llegar sin demoras, envíanos la dirección completa y un punto de referencia.",
    "ext": "{z} queda fuera del casco urbano de Cartagena, por eso la visita se coordina con más anticipación. Confirma tu dirección por WhatsApp y te indicamos la franja disponible.",
}

# ═══════════════════════════ cabeza, cabecera y pie neutros ═══════════════════════════
ICON = re.search(r'<link rel="icon" href="[^"]*">', HEAD_TPL).group(0).replace("%231428a0", "%230b4f6c").replace("%3ES%3C", "%3ET%3C")
CSS = re.search(r'<link rel="stylesheet" href="[^"]*">', HEAD_TPL).group(0)
TOP = re.search(r'<div class="top">.*?</div></div>', BODY_TPL, re.S).group(0)
FB = re.search(r'<div class="fb">.*?</div>', BODY_TPL, re.S).group(0)
WA_BASE = wa_url("Hola, necesito servicio técnico en Cartagena")
THEME = "body{--c:#0b4f6c;--a:#f2a900;--ab:#1a1a1a;--bg:#f0f7fa;--soft:#dcecf3;--hd:#06344a}"
LOGO = f"{DOM}/img/logo-servicio-tecnico-cartagena.svg"
escribir(OUT / "img" / "logo-servicio-tecnico-cartagena.svg",
         '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="Servicio técnico en Cartagena">'
         '<rect width="512" height="512" rx="72" fill="#0b4f6c"/><g fill="#fff" font-family="Arial,Helvetica,sans-serif" text-anchor="middle">'
         '<text x="256" y="206" font-size="68" font-weight="700">Servicio</text><text x="256" y="282" font-size="68" font-weight="700">técnico</text>'
         '<text x="256" y="372" font-size="60" font-weight="400" fill="#f2a900">Cartagena</text></g></svg>')
HEADER = (f'<header class="h"><div class="w"><a class="logo" href="/"><span>Servicio Técnico<small>en Cartagena</small></span>'
          f'<img class="flag" src="/img/flags/co.svg" alt="Bandera de Colombia" width="33" height="22"></a>'
          f'<a class="btn s" href="{WA_BASE}" target="_blank" rel="noopener">Pedir visita</a></div></header>')
NAV = ('<nav class="chips" aria-label="Menú"><div class="w"><a href="/">Inicio</a><a href="/reparacion-de-neveras-en-cartagena/">Neveras</a><a href="/marcas/">Marcas</a>'
       '<a href="/zonas/">Zonas</a><a href="/busquedas/">Búsquedas</a><a href="/quienes-somos/">Quiénes somos</a><a href="/contacto/">Contacto</a></div></nav>')


def ulinks(items):
    return "<ul>" + "".join(f'<li><a href="{u}">{esc(n)}</a></li>' for u, n in items) + "</ul>"


FOOTER = ('<footer><div class="w"><span class="fl"><b>Servicio Técnico en Cartagena</b></span><div class="g c4">'
          "<div><h3>Equipos</h3>" + ulinks([(f"/reparacion-de-{e['k']}-en-cartagena/", f"Reparación de {e['n']}") for e in EQ]) + "</div>"
          "<div><h3>Marcas</h3>" + ulinks([(BU(b), f"Servicio técnico {BN[b]}") for b in BL]) + "</div>"
          "<div><h3>Zonas</h3>" + ulinks([(f"/servicio-tecnico-en-{z[0]}-cartagena/", z[1]) for z in ZONAS[:8]] + [("/zonas/", "Todas las zonas")]) + "</div>"
          "<div><h3>Información</h3>" + ulinks([("/quienes-somos/", "Quiénes somos"), ("/contacto/", "Contacto"), ("/terminos-y-condiciones/", "Términos y condiciones"),
                                                  ("/politica-de-privacidad/", "Política de privacidad"), ("/busquedas/", "Búsquedas populares")])
          + "<p><small>Los nombres de marcas pertenecen a sus propietarios y se usan solo para indicar los equipos que reparamos.</small></p>"
          f"<p>{esc(TEL)}</p></div></div></div></footer>")


def ld_script(graph):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


def pagina(ruta, titulo, desc, main, graph, home=False, image=None):
    url = DOM + ruta
    gsc = "".join(f'<meta name="google-site-verification" content="{g}">' for g in GSC) if home else ""
    img = image or LOGO
    head = ('<!doctype html><html lang="es-CO"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{esc(titulo)}</title><meta name=\"description\" content=\"{esc(desc, True)}\">"
            f'<link rel="canonical" href="{url}"><link rel="alternate" hreflang="es-CO" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}">'
            '<meta name="geo.region" content="CO-BOL"><meta name="geo.placename" content="Cartagena"><meta name="twitter:card" content="summary_large_image">'
            '<meta name="theme-color" content="#0b4f6c"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">' + gsc +
            f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(titulo, True)}"><meta property="og:description" content="{esc(desc, True)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:locale" content="es_CO"><meta property="og:site_name" content="{NOMBRE}">'
            f'<meta name="twitter:title" content="{esc(titulo, True)}"><meta name="twitter:description" content="{esc(desc, True)}">'
            f'<meta property="article:modified_time" content="{HOY}"><meta property="og:image" content="{img}"><meta name="twitter:image" content="{img}">'
            + ICON + CSS + f"<style>{THEME}</style>" + ld_script(graph) + "</head>")
    body = ('<body><a class="skip" href="#contenido">Saltar al contenido</a>' + TOP + HEADER + NAV + '<main id="contenido">' + main + "</main>" + FOOTER + FB + "</body></html>")
    d = OUT / ruta.strip("/") if ruta != "/" else OUT
    escribir(d / "index.html", head + body)
    return url


def bc_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (u, n) in enumerate(items)]}


def faq_ld(faqs):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def faq_html(faqs):
    return "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)


NEG_ID = DOM + "/#negocio"
NEGOCIO = {"@type": ["LocalBusiness", "ProfessionalService", "Organization"], "@id": NEG_ID, "name": NOMBRE, "legalName": NOMBRE, "url": DOM + "/", "telephone": "+" + WA,
           "logo": {"@type": "ImageObject", "url": LOGO, "width": 512, "height": 512}, "image": LOGO, "slogan": "Servicio técnico a domicilio en Cartagena, todas las marcas",
           "address": {"@type": "PostalAddress", "addressLocality": "Cartagena", "addressRegion": "Bolívar", "addressCountry": "CO"},
           "areaServed": [{"@type": "City", "name": "Cartagena de Indias"}] + [{"@type": "Place", "name": z[1] + ", Cartagena"} for z in ZONAS],
           "knowsAbout": [f"Reparación de {e['n']}" for e in EQ] + [f"Servicio técnico {BN[b]}" for b in BL], "inLanguage": "es-CO",
           "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": "+" + WA, "areaServed": "CO", "availableLanguage": ["es"], "url": DOM + "/contacto/"}],
           "sameAs": [f"https://wa.me/{WA}"]}
PUB = {"@id": NEG_ID}


def page_ld(ruta, titulo, desc, crumbs, faqs, servicio=None):
    url = DOM + ruta
    g = [{"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": titulo, "description": desc, "inLanguage": "es-CO", "dateModified": HOY, "isPartOf": {"@id": DOM + "/#sitio"}, "about": PUB},
         bc_ld(crumbs)]
    if servicio:
        g.append({"@type": "Service", "name": servicio, "serviceType": servicio, "provider": PUB, "areaServed": {"@type": "City", "name": "Cartagena de Indias"}})
    if faqs:
        g.append(faq_ld(faqs))
    return g


def hero(h1, lead, kicker, wa_msg, extra_btn=""):
    return (f'<section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">{esc(kicker)}</span><h1>{esc(h1)}</h1><p>{esc(lead)}</p>'
            f'<p><a class="btn" href="{wa_url(wa_msg)}" target="_blank" rel="noopener">Escribir por WhatsApp</a> {extra_btn}</p></div></div></section>')


def crumbs_html(items):
    return '<div class="w bc">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' for u, n in items[:-1]) + (" › " if len(items) > 1 else "") + esc(items[-1][1]) + "</div>"


def sec(titulo, cuerpo, alt=False, ident=""):
    clase = "s alt" if alt else "s"
    idat = f' id="{ident}"' if ident else ""
    return f'<section class="{clase}"{idat}><div class="w"><h2>{esc(titulo)}</h2>{cuerpo}</div></section>'


PASOS = ('<ol class="steps"><li><b>Escríbenos</b> con la marca, el modelo y lo que hace el equipo.</li><li><b>Coordinamos</b> el día y la franja en tu zona.</li>'
         "<li><b>Diagnóstico en tu casa:</b> el técnico revisa el equipo contigo presente y te explica la causa.</li>"
         "<li><b>Valor por escrito antes de reparar:</b> solo se repara si tú lo apruebas.</li></ol>")
NEVER_PRICE = "No damos valores sin ver el equipo: el técnico diagnostica y te entrega el valor por escrito antes de empezar."
FAQ_GEN = [("¿Cómo pido un técnico en Cartagena?", "Escríbenos por WhatsApp con la marca, el modelo, lo que hace el equipo y tu barrio. Coordinamos el día y la franja, el técnico revisa el equipo en tu casa y te da el valor por escrito antes de reparar."),
           ("¿Qué marcas atienden?", "Samsung, LG, Whirlpool, Mabe, Frigidaire, Electrolux, General Electric, Haceb y KitchenAid, en neveras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas, según la marca."),
           ("¿En qué zonas de Cartagena atienden?", "En Bocagrande, El Laguito, Castillogrande, Manga, El Cabrero, el Centro Histórico, Getsemaní, San Diego, Pie de la Popa, Marbella, Crespo, Zona Norte, La Boquilla, Serena del Mar, Torices, Olaya Herrera, Ternera, Los Alpes y Turbaco."),
           ("¿Cuánto cuesta una reparación?", NEVER_PRICE),
           ("¿Qué pasa si no quiero reparar?", "Nada: solo se repara con tu aprobación. Si el valor no te conviene, no tienes que continuar con la reparación."),
           ("¿La garantía de fábrica se pierde?", "La garantía de fábrica es del fabricante o del vendedor. Si tu equipo está en garantía, consulta primero con ellos; la reparación que hacemos tiene su propia garantía por escrito.")]

paginas_nuevas = []   # (ruta, prioridad)


def reg(ruta, pr="0.6"):
    paginas_nuevas.append((ruta, pr))


# ═══════════════════════════ portada ═══════════════════════════
R_EQ = lambda e: f"/reparacion-de-{e['k']}-en-cartagena/"            # noqa: E731
R_ZN = lambda z: f"/servicio-tecnico-en-{z}-cartagena/"              # noqa: E731
R_EZ = lambda e, z: f"/reparacion-de-{e['k']}-en-{z}-cartagena/"     # noqa: E731
cards_marca = "".join(f'<a class="card l" href="{BU(b)}"><span class="t">Servicio técnico {esc(BN[b])}</span><br><small>Equipos, fallas, códigos de error y zonas de {esc(BN[b])} en Cartagena</small></a>' for b in BL)
cards_eq = "".join(f'<a class="card l" href="{R_EQ(e)}"><span class="t">{esc(e["t"])}</span><br><small>{esc(e["f"][0].capitalize())}, {esc(e["f"][1])} y más</small></a>' for e in EQ)
pills_zona = "".join(f'<a class="pill" href="{R_ZN(z[0])}">{esc(z[1])}</a>' for z in ZONAS)
BUSQ = [("servicio técnico en Cartagena", "/"), ("servicio técnico de electrodomésticos en Cartagena", "/"), ("técnico de neveras en Cartagena", R_EQ(EQD["neveras"])),
        ("reparación de lavadoras a domicilio en Cartagena", R_EQ(EQD["lavadoras"]))]
BUSQ += [(f"técnico de {EQD[k]['n']} en Cartagena", R_EQ(EQD[k])) for k in ("secadoras", "aires-acondicionados", "lavavajillas") if k in EQD]
BUSQ += [(f"servicio técnico {BN[b]} en Cartagena", BU(b)) for b in BL]
BUSQ += [(f"reparación de {EQD['neveras']['n']} en {ZN[z]}", R_EZ(EQD["neveras"], z)) for z in ("bocagrande", "manga", "getsemani", "marbella", "crespo")]
pills_busq = "".join(f'<a class="pill" href="{u}">{esc(t)}</a>' for t, u in BUSQ)
FAQ_HOME = FAQ_GEN
home_main = (hero("Servicio técnico en Cartagena: neveras, lavadoras, secadoras y más",
                  "Reparación a domicilio de neveras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas de todas las marcas. Diagnóstico en tu casa y valor por escrito antes de reparar.",
                  "Cartagena · todas las marcas", "Hola, necesito servicio técnico en Cartagena", '<a class="btn o" href="#equipos">Elegir mi equipo ↓</a>')
             + '<section class="trust"><div class="w"><ul class="tr"><li><b>Visita a domicilio</b><span>El técnico llega a tu casa</span></li><li><b>Diagnóstico primero</b><span>Te explicamos la causa antes del valor</span></li>'
               f'<li><b>Tú apruebas</b><span>Solo se repara con tu autorización</span></li><li><b>{len(ZONAS)} zonas</b><span>Cartagena y Turbaco</span></li></ul></div></section>'
             + sec("¿Qué equipo quieres reparar?", f'<div class="g c3">{cards_eq}</div>', ident="equipos")
             + sec("Elige tu marca", f"<p>Cada marca tiene su propia página con sus equipos, fallas frecuentes, códigos de error y zonas de Cartagena.</p><div class=\"g c3\">{cards_marca}</div>", alt=True)
             + sec("Así funciona la visita", PASOS)
             + sec("Zonas de Cartagena donde atendemos", f'<p>Atendemos en las zonas y municipios del área de Cartagena. Elige la tuya para ver los equipos y marcas que atendemos allí.</p><div class="pills">{pills_zona}<a class="pill" href="/zonas/">Ver todas las zonas</a></div>', alt=True)
             + sec("Lo que más buscan los clientes en Cartagena", f'<div class="pills">{pills_busq}<a class="pill" href="/busquedas/">Ver todas las búsquedas</a></div>')
             + sec("Preguntas frecuentes", faq_html(FAQ_HOME), alt=True))
T_HOME = "Servicio Técnico en Cartagena | Neveras, lavadoras y todas las marcas"
D_HOME = "Servicio técnico en Cartagena de todas las marcas: reparación a domicilio de neveras, lavadoras, secadoras, aires y más. Diagnóstico en tu casa y WhatsApp."
g_home = [NEGOCIO, {"@type": "WebSite", "@id": DOM + "/#sitio", "url": DOM + "/", "name": NOMBRE, "inLanguage": "es-CO", "publisher": PUB},
          {"@type": "WebPage", "@id": DOM + "/#pagina", "url": DOM + "/", "name": T_HOME, "description": D_HOME, "inLanguage": "es-CO", "dateModified": HOY, "isPartOf": {"@id": DOM + "/#sitio"}, "about": PUB},
          {"@type": "ItemList", "name": "Marcas que reparamos en Cartagena", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Servicio técnico {BN[b]}", "url": DOM + BU(b)} for i, b in enumerate(BL)]},
          faq_ld(FAQ_HOME)]
# la portada es la de Samsung; la neutra ya no se escribe

# ═══════════════════════════ portada = Samsung, con la oferta para neveras y nevecones de todas las marcas ═══════════════════════════
_home = leer(OUT / "index.html")
_otras = [b for b in BL if b != "samsung"]
_pills = "".join(f'<a class="pill" href="{BU(b)}">Nevera {esc(BN[b])}</a>' for b in _otras)
_sec = ('<section class="s alt" id="todas-las-marcas"><div class="w"><h2>Servicio técnico autorizado para neveras y nevecones de todas las marcas</h2>'
        "<p>Samsung es nuestra marca principal, pero somos servicio técnico autorizado para las neveras y nevecones de todas las marcas en Cartagena. "
        "Escríbenos por WhatsApp con la marca, el modelo y la falla, y coordinamos la visita a domicilio.</p>"
        f'<div class="pills"><a class="pill" href="/reparacion-de-neveras-en-cartagena/">Reparación de neveras en Cartagena</a>{_pills}'
        '<a class="pill" href="/marcas/">Ver todas las marcas</a></div></div></section>')
_a = '<section class="stats">'
assert _home.count(_a) == 1
_home = _home.replace(_a, _sec + _a, 1)
_b = "<p><a href=\"/samsung/quienes-somos/\">Conoce más sobre nosotros</a></p>"
if _home.count(_b) == 1:
    _home = _home.replace(_b, "<p>Somos servicio técnico autorizado para las neveras y nevecones de todas las marcas.</p>" + _b)
_old_d = re.search(r'<meta name="description" content="[^"]*">', _home).group(0)
_new_d = '<meta name="description" content="Servicio técnico Samsung en Cartagena y servicio técnico autorizado de neveras y nevecones de todas las marcas. Reparación a domicilio y WhatsApp.">'
_home = _home.replace(_old_d, _new_d, 1)
_home = _home.replace('<a href="/samsung/cobertura/">Zonas</a>', '<a href="/marcas/">Todas las marcas</a><a href="/samsung/cobertura/">Zonas</a>', 1)
escribir(OUT / "index.html", _home)

# ═══════════════════════════ /marcas/ ═══════════════════════════
crumbs = [("/", "Servicio técnico en Cartagena"), ("/marcas/", "Marcas")]
t_ = "Marcas que reparamos en Cartagena | Servicio técnico a domicilio"
d_ = "Elige tu marca en Cartagena: cada una tiene su página de servicio técnico a domicilio con equipos, fallas frecuentes, códigos de error y zonas."
faq_m = [("¿Por qué cada marca tiene su propia página?", "Porque cada marca tiene sus modelos, códigos de error y fallas frecuentes. En la página de tu marca ves solo lo que aplica a tu equipo."),
         ("¿Reparan todas las marcas?", "Atendemos las nueve marcas de esta lista. Si tu marca no aparece, escríbenos por WhatsApp y te decimos si podemos atenderla.")]
main = (hero("Marcas que reparamos en Cartagena", "Reparación a domicilio de electrodomésticos de nueve marcas. Elige la marca de tu equipo para ver sus fallas y códigos de error.", "Cartagena · marcas", "Hola, necesito servicio técnico en Cartagena")
        + crumbs_html(crumbs) + sec("Elige la marca de tu equipo", f'<div class="g c3">{cards_marca}</div>') + sec("Preguntas frecuentes", faq_html(faq_m), alt=True))
pagina("/marcas/", t_, d_, main, [NEGOCIO] + page_ld("/marcas/", t_, d_, crumbs, faq_m)); reg("/marcas/", "0.7")

# ═══════════════════════════ páginas por equipo, por zona y por equipo y zona ═══════════════════════════
def brand_links_eq(e):
    return ulinks([(f"/{b}/reparacion-{e['k']}/", f"{e['t']} {BN[b]}") for b in BRAND_EQ[e["k"]]])


def vecinas(z):
    k = Z2S.get(z, (None,))[0]
    return [x for x in (SECTORES[k][2] if k else []) if x != z]


for e in EQ:
    ruta = R_EQ(e)
    crumbs = [("/", "Servicio técnico en Cartagena"), (ruta, f"Reparación de {e['n']}")]
    t_ = f"Reparación de {e['n']} en Cartagena | A domicilio"
    d_ = f"Reparación de {e['n']} a domicilio en Cartagena de todas las marcas. Diagnóstico en tu casa y valor por escrito antes de reparar."
    faqs = [e["faq"], ("¿Cuánto cuesta reparar " + e["art"].replace("la ", "una ").replace("el ", "un ") + " en Cartagena?", NEVER_PRICE),
            (f"¿En qué zonas de Cartagena reparan {e['n']}?", "En " + ", ".join(z[1] for z in ZONAS[:8]) + " y el resto de zonas de la lista de esta página.")]
    marcas = BRAND_EQ[e["k"]]
    main = (hero(f"Reparación de {e['n']} en Cartagena: todas las marcas", f"Técnico a domicilio para {e['n']} en Cartagena. Revisamos el equipo en tu casa, te explicamos la causa y te damos el valor por escrito antes de reparar.", f"Cartagena · {e['t']}", f"Hola, necesito reparar {e['art']} en Cartagena")
            + crumbs_html(crumbs)
            + sec(f"Fallas frecuentes en {e['n']}", "<ul>" + "".join(f"<li>{esc(x[0].upper() + x[1:])}.</li>" for x in e["f"]) + f"</ul><p>{esc(e['nota'])}</p>")
            + sec(f"Marcas de {e['n']} que reparamos", f"<p>Elige tu marca para ver la página con sus modelos, códigos de error y zonas.</p>{brand_links_eq(e)}", alt=True)
            + sec(f"Reparación de {e['n']} por zona de Cartagena", f'<div class="pills">{"".join(f'<a class="pill" href="{R_EZ(e, z[0])}">{esc(z[1])}</a>' for z in ZONAS)}</div>')
            + sec("Así funciona la visita", PASOS, alt=True) + sec("Preguntas frecuentes", faq_html(faqs)))
    pagina(ruta, t_, d_, main, [NEGOCIO] + page_ld(ruta, t_, d_, crumbs, faqs, f"Reparación de {e['n']} a domicilio")); reg(ruta, "0.8")

for z in ZONAS:
    zs, zn, ztxt, ztipo = z
    ruta = R_ZN(zs)
    sector = Z2S.get(zs, (None, "Cartagena"))[1]
    crumbs = [("/", "Servicio técnico en Cartagena"), ("/zonas/", "Zonas"), (ruta, zn)]
    t_ = f"Servicio técnico en {zn}, Cartagena | Todas las marcas"
    d_ = f"Servicio técnico a domicilio en {zn}, Cartagena: neveras, lavadoras, secadoras, aires y más. Todas las marcas y valor antes de reparar."
    faqs = [(f"¿Atienden en {zn}?", f"Sí. Atendemos a domicilio en {zn} ({ztxt}) y en el resto de {sector}. Escríbenos por WhatsApp con tu dirección y el equipo."),
            (f"¿Qué equipos reparan en {zn}?", "Neveras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas, según la marca."),
            ("¿Cuánto cuesta la visita?", NEVER_PRICE)]
    marcas = BRAND_ZONA[zs]
    veci = vecinas(zs)
    cuerpo_mar = ulinks([(f"/{b}/servicio-tecnico-{zs}/", f"Servicio técnico {BN[b]} en {zn}") for b in marcas]) if marcas else "<p>Escríbenos por WhatsApp para confirmar la marca de tu equipo.</p>"
    main = (hero(f"Servicio técnico en {zn}, Cartagena: todas las marcas", f"Reparación a domicilio en {zn} de neveras, lavadoras, secadoras, aires acondicionados y más. El técnico revisa el equipo en tu casa y te da el valor por escrito antes de reparar.", f"Cartagena · {zn}", f"Hola, necesito servicio técnico en {zn}, Cartagena")
            + crumbs_html(crumbs)
            + sec(f"Cómo atendemos en {zn}", f"<p>{esc(TIPO_TXT[ztipo].format(z=zn))}</p><p>{esc(zn)} hace parte de {esc(sector)}.</p>")
            + sec(f"Equipos que reparamos en {zn}", ulinks([(R_EZ(e, zs), f"Reparación de {e['n']} en {zn}") for e in EQ]), alt=True)
            + sec(f"Marcas que atendemos en {zn}", cuerpo_mar)
            + (sec("Zonas cercanas", f'<div class="pills">{"".join(f'<a class="pill" href="{R_ZN(v)}">{esc(ZN[v])}</a>' for v in veci)}</div>', alt=True) if veci else "")
            + sec("Así funciona la visita", PASOS) + sec("Preguntas frecuentes", faq_html(faqs), alt=True))
    pagina(ruta, t_, d_, main, [NEGOCIO] + page_ld(ruta, t_, d_, crumbs, faqs, f"Servicio técnico a domicilio en {zn}")); reg(ruta, "0.8")

    for e in EQ:
        ruta2 = R_EZ(e, zs)
        crumbs = [("/", "Servicio técnico en Cartagena"), (R_EQ(e), f"Reparación de {e['n']}"), (ruta2, zn)]
        t_ = f"Reparación de {e['n']} en {zn}, Cartagena | A domicilio"
        d_ = f"Reparación de {e['n']} a domicilio en {zn}, Cartagena. Todas las marcas, diagnóstico en tu casa y valor por escrito antes de reparar."
        faqs = [(f"¿Reparan {e['n']} en {zn}?", f"Sí, a domicilio en {zn} ({ztxt}). Escríbenos con la marca, el modelo, la falla y tu dirección para coordinar la visita."),
                e["faq"]]
        marcas = BRAND_EQZ[(e["k"], zs)] or []
        cuerpo_m = ulinks([(f"/{b}/reparacion-{e['k']}-{zs}/", f"{e['t']} {BN[b]} en {zn}") for b in marcas]) if marcas else brand_links_eq(e)
        main = (hero(f"Reparación de {e['n']} en {zn}, Cartagena", f"Técnico a domicilio en {zn} para {e['n']} de todas las marcas. Revisamos el equipo en tu casa y te damos el valor por escrito antes de reparar.", f"{zn} · {e['t']}", f"Hola, necesito reparar {e['art']} en {zn}, Cartagena")
                + crumbs_html(crumbs)
                + sec(f"Fallas frecuentes en {e['n']} en {zn}", "<ul>" + "".join(f"<li>{esc(x[0].upper() + x[1:])}.</li>" for x in e["f"]) + f"</ul><p>{esc(e['nota'])}</p><p>{esc(TIPO_TXT[ztipo].format(z=zn))}</p>")
                + sec(f"Marcas de {e['n']} que reparamos en {zn}", cuerpo_m, alt=True)
                + sec("Más en la zona", ulinks([(R_ZN(zs), f"Servicio técnico en {zn}: todos los equipos"), (R_EQ(e), f"Reparación de {e['n']} en toda Cartagena")] + [(R_EZ(e, v), f"Reparación de {e['n']} en {ZN[v]}") for v in vecinas(zs)[:4]]))
                + sec("Así funciona la visita", PASOS, alt=True) + sec("Preguntas frecuentes", faq_html(faqs)))
        pagina(ruta2, t_, d_, main, [NEGOCIO] + page_ld(ruta2, t_, d_, crumbs, faqs, f"Reparación de {e['n']} a domicilio en {zn}")); reg(ruta2, "0.6")

# ═══════════════════════════ /zonas/ y /busquedas/ ═══════════════════════════
crumbs = [("/", "Servicio técnico en Cartagena"), ("/zonas/", "Zonas")]
t_ = "Zonas de Cartagena donde atendemos | Servicio técnico a domicilio"
d_ = "Zonas y barrios de Cartagena donde hacemos servicio técnico a domicilio: Bocagrande, Centro Histórico, Manga, Marbella, Zona Norte, Torices, Turbaco y más."
bloques = "".join(f"<h3>{esc(v[0][0].upper() + v[0][1:])}</h3><p>{esc(v[1])}</p><div class=\"pills\">" + "".join(f"<a class=\"pill\" href=\"{R_ZN(x)}\">{esc(ZN[x])}</a>" for x in v[2]) + "</div>" for v in SECTORES.values())
faq_z = [("¿Atienden fuera de Cartagena?", "Atendemos Turbaco y las zonas de esta lista. Para otro municipio, escríbenos por WhatsApp y te confirmamos si podemos llegar."),
         ("¿Cómo sé si atienden mi barrio?", "Escríbenos tu dirección por WhatsApp. Si tu barrio no aparece en la lista pero está cerca de una zona, te confirmamos la disponibilidad.")]
main = (hero("Zonas de Cartagena donde atendemos", "Servicio técnico a domicilio en las zonas y barrios de Cartagena y en Turbaco. Elige tu zona.", "Cartagena · zonas", "Hola, necesito servicio técnico en Cartagena")
        + crumbs_html(crumbs) + sec("Zonas por sector", bloques) + sec("Preguntas frecuentes", faq_html(faq_z), alt=True))
pagina("/zonas/", t_, d_, main, [NEGOCIO] + page_ld("/zonas/", t_, d_, crumbs, faq_z)); reg("/zonas/", "0.7")

crumbs = [("/", "Servicio técnico en Cartagena"), ("/busquedas/", "Búsquedas")]
t_ = "Búsquedas populares de servicio técnico en Cartagena"
d_ = "Lo que más buscan los clientes en Cartagena: técnico de neveras, lavadoras, secadoras, aires acondicionados y servicio técnico por marca y por zona."
bloq = "".join(f"<h3>{esc(e['t'])}</h3><div class=\"pills\"><a class=\"pill\" href=\"{R_EQ(e)}\">reparación de {esc(e['n'])} en Cartagena</a>" + "".join(f"<a class=\"pill\" href=\"{R_EZ(e, z[0])}\">{esc(e['n'])} en {esc(z[1])}</a>" for z in ZONAS) + "</div>" for e in EQ)
main = (hero("Búsquedas populares en Cartagena", "Encuentra rápido la página de tu equipo, tu marca o tu zona.", "Cartagena · búsquedas", "Hola, necesito servicio técnico en Cartagena")
        + crumbs_html(crumbs) + sec("Lo que más se busca", f'<div class="pills">{pills_busq}</div>') + sec("Por equipo y por zona", bloq, alt=True)
        + sec("Por marca", f'<div class="pills">{"".join(f'<a class="pill" href="{BU(b)}">servicio técnico {esc(BN[b])} en Cartagena</a>' for b in BL)}</div>'))
pagina("/busquedas/", t_, d_, main, [NEGOCIO] + page_ld("/busquedas/", t_, d_, crumbs, None)); reg("/busquedas/", "0.7")

# ═══════════════════════════ contacto, quiénes somos, términos y privacidad ═══════════════════════════
def simple(ruta, titulo, desc, h1, lead, kicker, cuerpo, tipo="WebPage"):
    crumbs = [("/", "Servicio técnico en Cartagena"), (ruta, h1.split(":")[0])]
    g = page_ld(ruta, titulo, desc, crumbs, None)
    g[0]["@type"] = ["WebPage", tipo] if tipo != "WebPage" else "WebPage"
    main = hero(h1, lead, kicker, "Hola, necesito servicio técnico en Cartagena", f'<a class="btn o" href="tel:+{WA}">Llamar {esc(TEL)}</a>') + crumbs_html(crumbs) + cuerpo
    pagina(ruta, titulo, desc, main, [NEGOCIO] + g)
    reg(ruta, "0.5")


simple("/contacto/", "Contacto | Servicio técnico en Cartagena", f"Contacto del servicio técnico en Cartagena: escríbenos por WhatsApp o llama al {TEL}. Visita a domicilio de todas las marcas.",
       "Contacto: servicio técnico en Cartagena", "Escríbenos por WhatsApp o llámanos para coordinar la visita a domicilio de tu equipo.", "Cartagena · contacto",
       sec("Cómo contactarnos", f'<p>Atendemos por <strong>WhatsApp</strong> y por <strong>teléfono</strong>: <a href="tel:+{WA}">{esc(TEL)}</a>. Te respondemos por ahí y te indicamos el día y la franja de la visita. El horario de atención se confirma por WhatsApp al escribirnos.</p>')
       + sec("Qué enviar para agilizar tu visita", "<ul><li><strong>Marca y modelo:</strong> la etiqueta con el modelo suele estar en el borde interior de la puerta o en la parte trasera.</li><li><strong>La falla:</strong> qué hace o deja de hacer el equipo, y desde cuándo.</li><li><strong>Código de error:</strong> si la pantalla muestra uno, una foto ayuda.</li><li><strong>Tu barrio y dirección:</strong> para confirmar la cobertura y coordinar la visita.</li></ul>", alt=True)
       + sec("Cómo es la visita", PASOS), "ContactPage")
simple("/quienes-somos/", "Quiénes somos | Servicio técnico en Cartagena", "Quiénes somos: servicio técnico a domicilio en Cartagena para neveras, lavadoras, secadoras, aires y más de todas las marcas. Diagnóstico en tu casa.",
       "Quiénes somos: servicio técnico en Cartagena", "Quiénes somos y cómo reparamos tus electrodomésticos.", "Cartagena · nosotros",
       sec("Servicio técnico a domicilio en Cartagena", "<p>Reparamos a domicilio en Cartagena neveras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas de varias marcas. Nos enfocamos en explicar con claridad qué falla, dar el valor por escrito antes de reparar y probar el equipo contigo al terminar.</p><p>Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos.</p>")
       + sec("Cómo trabajamos", PASOS, alt=True), "AboutPage")
simple("/terminos-y-condiciones/", "Términos y condiciones | Servicio técnico en Cartagena", "Términos y condiciones del servicio técnico en Cartagena: diagnóstico, valores, aprobación, garantía de la reparación y derechos del consumidor.",
       "Términos y condiciones del servicio", "Diagnóstico, valores, garantía de la reparación y derechos del consumidor.", "Cartagena · legal",
       sec("Condiciones del servicio", "<p>El valor del diagnóstico y de la reparación de tu equipo se informa antes de empezar y solo se repara con tu aprobación. Cada reparación incluye garantía sobre la pieza y la mano de obra, con plazo por escrito.</p>"
           "<p>La garantía de fábrica es del fabricante o vendedor. Tus derechos como consumidor están protegidos por la Ley 1480 de 2011 (Estatuto del Consumidor). Última actualización: diciembre de 2026.</p>"
           "<p>Los nombres de marcas pertenecen a sus propietarios y se usan solo para indicar los equipos que reparamos.</p>")
       + sec("Recursos de interés", '<ul><li><a href="https://www.sic.gov.co/" target="_blank" rel="noopener">Superintendencia de Industria y Comercio (SIC)</a>: protección al consumidor.</li></ul><p><small>Es un sitio externo que no es nuestro; lo enlazamos solo como información.</small></p>', alt=True))
simple("/politica-de-privacidad/", "Política de privacidad | Servicio técnico en Cartagena", "Política de privacidad del servicio técnico en Cartagena: datos que recibimos, para qué los usamos y tus derechos según la Ley 1581 de 2012.",
       "Política de privacidad", "Datos que recibimos, uso y tus derechos.", "Cartagena · legal",
       sec("Datos personales", "<p>Cuando nos escribes por WhatsApp o teléfono para reparar un equipo recibimos tu nombre, número, zona y datos del equipo. Los usamos solo para coordinar la visita.</p>"
           "<p>No vendemos tus datos. Puedes pedirnos que los corrijamos o eliminemos por el mismo número de contacto. Esta política se rige por la Ley 1581 de 2012 sobre protección de datos personales. Última actualización: diciembre de 2026.</p>"))

# ═══════════════════════════ enlaces desde las páginas de cada marca hacia el sitio multimarca ═══════════════════════════
n_f = 0
ENL = '<div class="w"><p><a href="/marcas/">Todas las marcas en Cartagena</a> · <a href="/zonas/">Zonas de Cartagena</a> · <a href="/busquedas/">Búsquedas populares</a></p></div></footer>'
for b in BL:
    for f in (OUT / b).rglob("index.html"):
        t = leer(f)
        if "</footer>" in t and 'href="/marcas/"' not in t:
            escribir(f, t.replace("</footer>", ENL, 1))
            n_f += 1
print("pie de marcas con enlaces al sitio multimarca:", n_f)

# ═══════════════════════════ ajustes finales en todas las páginas ═══════════════════════════
def fit_title(ti):
    partes = ti.split(" | ")
    while len(" | ".join(partes)) > 70 and len(partes) > 1:
        partes.pop()
    return " | ".join(partes)


n_t = n_d = n_i = 0
IMG = re.compile(r'<img\b[^>]*\bsrc="(/img/[^"]+\.webp)"[^>]*>')
for f in OUT.rglob("index.html"):
    t = o = leer(f)
    m = re.search(r"<title>(.*?)</title>", t, re.S)
    if m and len(m.group(1)) > 70:
        nuevo = fit_title(m.group(1))
        if nuevo != m.group(1):
            t = t.replace(m.group(1), nuevo)
            n_t += 1
    for k in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        mm = re.search(r'<meta %s content="(Quiénes somos: servicio técnico de equipos [^"]*a domicilio en Cartagena\.)"' % re.escape(k), t)
        if mm:
            t = t.replace(mm.group(1), mm.group(1) + " Diagnóstico en tu casa y valor por escrito antes de reparar.")
            n_d += 1
    visto = set()

    def quita(mm):
        global n_i
        u = re.sub(r"-w640(?=\.webp)", "", mm.group(1))
        if "/img/logos/" in u or "/img/flags/" in u or "/img/logo-" in u:
            return mm.group(0)
        if u in visto and 'loading="lazy"' in mm.group(0):
            n_i += 1
            return ""
        visto.add(u)
        return mm.group(0)
    t = IMG.sub(quita, t)
    if t != o:
        escribir(f, t)
print(f"ajustes: títulos acortados {n_t} · descripciones ampliadas {n_d} · fotos repetidas quitadas {n_i}")

# ═══════════════════════════ sitemap, robots, llms.txt, IndexNow ═══════════════════════════
urls = [("/", "1.0")] + paginas_nuevas
escribir(OUT / "sitemap-principal.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
         + "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{p}</priority></url>" for u, p in urls) + "</urlset>")
sm = leer(OUT / "sitemap.xml")
if "sitemap-principal.xml" not in sm:
    sm = sm.replace("</sitemapindex>", f"<sitemap><loc>{DOM}/sitemap-principal.xml</loc><lastmod>{HOY}</lastmod></sitemap></sitemapindex>")
    escribir(OUT / "sitemap.xml", sm)
escribir(OUT / "robots.txt", f"User-agent: *\nAllow: /\nContent-Signal: search=yes, ai-input=yes, ai-train=no\n\nSitemap: {DOM}/sitemap.xml\n")
L = [f"# {NOMBRE}", f"> Servicio técnico a domicilio en Cartagena, Colombia, de todas las marcas. WhatsApp {TEL}.", "", "## Equipos"]
L += [f"- [Reparación de {e['n']} en Cartagena]({DOM}{R_EQ(e)})" for e in EQ]
L += ["", "## Marcas"] + [f"- [Servicio técnico {BN[b]} en Cartagena]({DOM}/{b}/)" for b in BL]
L += ["", "## Zonas", f"- [Todas las zonas de Cartagena]({DOM}/zonas/)"] + [f"- [{z[1]}]({DOM}{R_ZN(z[0])})" for z in ZONAS]
L += ["", "## Información", f"- [Contacto]({DOM}/contacto/)", f"- [Quiénes somos]({DOM}/quienes-somos/)", f"- [Búsquedas populares]({DOM}/busquedas/)"]
escribir(OUT / "llms.txt", "\n".join(L) + "\n")
ex = [q.stem for q in OUT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", q.stem)]
key = ex[0] if ex else secrets.token_hex(16)
escribir(OUT / f"{key}.txt", key)
print(f"{len(BL)} marcas · {len(EQ)} equipos · {len(ZONAS)} zonas · páginas multimarca nuevas {len(paginas_nuevas) + 1}")
