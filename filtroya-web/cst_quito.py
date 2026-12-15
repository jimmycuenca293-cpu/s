# -*- coding: utf-8 -*-
"""servicio-tecnico-en-cartagena.com: sitio MULTIMARCA de una sola ciudad (Quito, Ecuador).

Se ejecuta DESPUÉS de cst_build.py (CST_CENTRO=1 CST_RAIZ=cartagena CST_INTL=1 CST_SITIO=i_cartagena), que deja las 9 marcas
(cada una con su carpeta /<marca>/ y sus páginas por equipo y por zona) y la portada de Samsung en la raíz.

Qué hace:
  1. Quita "independiente" y la página "autorizado o independiente" (la identidad es "servicio técnico", sin afirmar ni negar nada).
  2. La portada es la de Samsung (marca principal) y lleva la sección de refrigeradoras y refrigeradoras de todas las marcas.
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
TEL = sys.argv[3] if len(sys.argv) > 3 else "+593 98 039 8179"
WA = re.sub(r"\D", "", TEL)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cst_sitio import DOM_INTL as DOM          # noqa: E402
from cst_datos import M as _M, BRANDS_ORDER as _BO   # noqa: E402
from cst_quito_datos import ZONAS as _ZQ, SECTORES as _SQ   # noqa: E402

esc = H.escape
HOY = datetime.date.today().isoformat()
NOMBRE = "Servicio Técnico Quito"
BL = [b for b in _BO if (OUT / b).exists()]
BN = {b: _M[b]["nombre"] for b in BL}
ZONAS = _ZQ          # (slug, nombre, texto, tipo)
SECTORES = _SQ    # slug -> (frase, texto, [slugs de zonas])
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
    (re.compile(r"zonas y zonas con visita a domicilio"), "zonas y municipios con visita a domicilio"),
    (re.compile(r"\b24 zonas y municipios"), "29 zonas y municipios"),                       # el sitio tiene 29 zonas con página propia
    (re.compile(r"<b>24</b><span>zonas y municipios"), "<b>29</b><span>zonas y municipios"),
    (re.compile(r"Servicio técnico independiente\. "), ""),
    (re.compile(r"Somos un servicio técnico independiente en Quito, "), "Somos un servicio técnico en Quito, "),
    (re.compile(r" Somos un servicio técnico independiente: no somos el fabricante de (?:%s), y el nombre de la marca se usa solo para indicar qué equipos reparamos\." % B),
     " Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos."),
    (re.compile(r"Somos un servicio técnico independiente: no pertenecemos a (?:%s) ni estamos designados por la marca\." % B), "Los nombres de marca pertenecen a sus propietarios."),
    (re.compile(r"Quiénes somos: servicio técnico independiente de equipos ((?:%s)) a domicilio en Quito\." % B), r"Quiénes somos: servicio técnico de equipos \1 a domicilio en Quito."),
    (re.compile(r"Un servicio técnico independiente para equipos ((?:%s))" % B), r"Servicio técnico para equipos \1 en Quito"),
    (re.compile(r"¿Son el servicio técnico oficial de ((?:%s))\?" % B), r"¿Quién atiende mi equipo \1 en Quito?"),
    (re.compile(r"No\. Somos un servicio técnico independiente\. El nombre ((?:%s)) se usa solo para indicar qué equipos reparamos\." % B),
     r"Te atiende nuestro servicio técnico a domicilio en Quito. El nombre \1 se usa solo para indicar qué equipos reparamos."),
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
    dict(k="refrigeradoras", n="refrigeradoras", ns="refrigeradora", t="Refrigeradoras", art="la refrigeradora",
         f=["no enfría o enfría poco", "forma escarcha o hielo de más", "gotea agua por dentro o por debajo", "hace ruido o un zumbido fuerte",
            "el compresor arranca y se apaga a cada rato", "no sale agua ni hielo del dispensador"],
         nota="En Quito la altura y los cambios de temperatura exigen al compresor; dejar espacio de ventilación detrás de la refrigeradora y limpiar el condensador ayuda a evitar fallas, y un protector de voltaje la cuida en las tormentas de la temporada de lluvias.",
         faq=("¿Por qué mi refrigeradora no enfría en Quito?", "Las causas más comunes son un ventilador del evaporador detenido, hielo que tapa el paso de aire, un sensor de temperatura dañado o un compresor que no arranca. El técnico lo confirma en tu casa antes de dar el valor.")),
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
         nota="En Quito el aire acondicionado se usa menos que en la costa, pero el polvo de los meses secos y la humedad de las lluvias ensucian filtros y unidad exterior: el mantenimiento periódico evita fallas.",
         faq=("¿Cada cuánto debo darle mantenimiento a mi aire acondicionado en Quito?", "Con el uso habitual, el polvo y las lluvias conviene una revisión periódica de filtros, serpentines, drenaje y unidad exterior. El técnico te indica cada cuánto según tu equipo y tu zona.")),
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
         faq=("¿Reparan centros de lavado en Quito?", "Sí, a domicilio, según la marca y el modelo. Escríbenos por WhatsApp con la marca, el modelo y la falla, y coordinamos la visita.")),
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
    "alta": "En {z} predominan los edificios y torres de apartamentos, muchos con portería y parqueo limitado. Para coordinar la visita, avísanos el nombre del edificio o conjunto y el piso: así el técnico llega preparado para la portería y el parqueadero.",
    "hist": "En {z} abundan las casas y los edificios antiguos de calles angostas y empinadas. Cuéntanos la dirección exacta y si hay escaleras o un piso sin ascensor, para que el técnico lleve lo necesario.",
    "media": "En {z} hay casas y edificios residenciales. Escríbenos la dirección y el barrio, y coordinamos la franja de la visita.",
    "res": "En {z} hay conjuntos y urbanizaciones, muchos con control de acceso. Danos el nombre del conjunto y la torre o casa para avisar a la portería.",
    "pop": "En {z} atendemos casas y apartamentos en barrios populosos. Para llegar sin demoras, envíanos la dirección completa y un punto de referencia.",
    "ext": "{z} queda algo alejada del casco urbano de Quito, por eso la visita se coordina con más anticipación. Confirma tu dirección por WhatsApp y te indicamos la franja disponible.",
}

# ═══════════════════════════ cabeza, cabecera y pie neutros ═══════════════════════════
ICON = re.search(r'<link rel="icon" href="[^"]*">', HEAD_TPL).group(0).replace("%231428a0", "%230b4f6c").replace("%3ES%3C", "%3ET%3C")
CSS = re.search(r'<link rel="stylesheet" href="[^"]*">', HEAD_TPL).group(0)
TOP = re.search(r'<div class="top">.*?</div></div>', BODY_TPL, re.S).group(0)
FB = re.search(r'<div class="fb">.*?</div>', BODY_TPL, re.S).group(0)
WA_BASE = wa_url("Hola, necesito servicio técnico en Quito")
THEME = "body{--c:#0b4f6c;--a:#f2a900;--ab:#1a1a1a;--bg:#f0f7fa;--soft:#dcecf3;--hd:#06344a}"
LOGO = f"{DOM}/img/logo-servicio-tecnico-quito.svg"
escribir(OUT / "img" / "logo-servicio-tecnico-quito.svg",
         '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="Servicio técnico en Quito">'
         '<rect width="512" height="512" rx="72" fill="#0b4f6c"/><g fill="#fff" font-family="Arial,Helvetica,sans-serif" text-anchor="middle">'
         '<text x="256" y="206" font-size="68" font-weight="700">Servicio</text><text x="256" y="282" font-size="68" font-weight="700">técnico</text>'
         '<text x="256" y="372" font-size="60" font-weight="400" fill="#f2a900">Quito</text></g></svg>')
HEADER = (f'<header class="h"><div class="w"><a class="logo" href="/"><span>Servicio Técnico<small>en Quito</small></span>'
          f'<img class="flag" src="/img/flags/ec.svg" alt="Bandera de Ecuador" width="33" height="22"></a>'
          f'<a class="btn s" href="{WA_BASE}" target="_blank" rel="noopener">Pedir visita</a></div></header>')
NAV = ('<nav class="chips" aria-label="Menú"><div class="w"><a href="/">Inicio</a><a href="/reparacion-de-refrigeradoras-en-quito/">Refrigeradoras</a><a href="/marcas/">Marcas</a>'
       '<a href="/zonas/">Zonas</a><a href="/busquedas/">Búsquedas</a><a href="/guias/">Guías</a><a href="/quienes-somos/">Quiénes somos</a><a href="/contacto/">Contacto</a></div></nav>')


def ulinks(items):
    return "<ul>" + "".join(f'<li><a href="{u}">{esc(n)}</a></li>' for u, n in items) + "</ul>"


FOOTER = ('<footer><div class="w"><span class="fl"><b>Servicio Técnico en Quito</b></span><div class="g c4">'
          "<div><h3>Equipos</h3>" + ulinks([(f"/reparacion-de-{e['k']}-en-quito/", f"Reparación de {e['n']}") for e in EQ]) + "</div>"
          "<div><h3>Marcas</h3>" + ulinks([(BU(b), f"Servicio técnico {BN[b]}") for b in BL]) + "</div>"
          "<div><h3>Zonas</h3>" + ulinks([(f"/servicio-tecnico-en-{z[0]}-quito/", z[1]) for z in ZONAS[:8]] + [("/zonas/", "Todas las zonas")]) + "</div>"
          "<div><h3>Información</h3>" + ulinks([("/quienes-somos/", "Quiénes somos"), ("/contacto/", "Contacto"), ("/terminos-y-condiciones/", "Términos y condiciones"),
                                                  ("/politica-de-privacidad/", "Política de privacidad"), ("/busquedas/", "Búsquedas populares"), ("/guias/", "Guías"), ("/fallas-y-codigos-de-error/", "Fallas y códigos de error"), ("/preguntas-frecuentes/", "Preguntas frecuentes")])
          + "<p><small>Los nombres de marcas pertenecen a sus propietarios y se usan solo para indicar los equipos que reparamos.</small></p>"
          f"<p>{esc(TEL)}</p></div></div></div></footer>")


def ld_script(graph):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"



# ═══════════════════════════ fotos y contenido extra (equipos, zonas, guías) ═══════════════════════════
from PIL import Image as _PI          # noqa: E402
from cst_sitio import QUITO as _Q     # noqa: E402

EXTRA_CSS = (".fig{margin:0}.fig img{width:100%;height:auto;border-radius:16px;display:block}.fig figcaption{font-size:.9rem;color:#5a6b85;margin-top:8px}"
             ".gal{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:16px;margin:12px 0}"
             ".gal figure{background:#fff;border-radius:16px;padding:12px;margin:0;box-shadow:0 2px 10px rgba(6,52,74,.1)}"
             ".gal img{width:100%!important;height:190px!important;aspect-ratio:auto!important;object-fit:contain!important;display:block;border-radius:0!important}.gal figcaption{font-size:.88rem;color:#5a6b85;margin-top:8px;text-align:center}"
             ".split{display:grid;grid-template-columns:1.15fr 1fr;gap:28px;align-items:center}.split>div>ul:first-child{margin-top:0}@media(max-width:760px){.split{grid-template-columns:1fr}}"
             ".logos{display:flex;gap:10px;align-items:center;margin-bottom:6px}.logos img{height:30px;width:auto}")
THEME = THEME + EXTRA_CSS
_DIM = {}


def foto(rel, alt, cls="", lazy=True, w_attr=None):
    """<img> con srcset si existe la versión liviana. rel: 'marca/archivo.webp' (dentro de /img/)."""
    p = OUT / "img" / rel
    if rel not in _DIM:
        _DIM[rel] = _PI.open(p).size
    w, h = _DIM[rel]
    base = rel[:-5]
    ligera = OUT / "img" / f"{base}-w640.webp"
    ss = f' srcset="/img/{base}-w640.webp 640w, /img/{rel} {w}w" sizes="(max-width:700px) 92vw, 520px"' if ligera.exists() and w > 640 else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="/img/{rel}" alt="{esc(alt, True)}" width="{w}" height="{h}"{" loading=\"lazy\"" if lazy else ""} decoding="async"{ss}>'


def figura(rel, alt, cap=""):
    return f'<figure class="fig">{foto(rel, alt)}' + (f"<figcaption>{esc(cap)}</figcaption>" if cap else "") + "</figure>"


# fotos de personas sin logo visible de marca, para las páginas multimarca (nombre en /img/, texto alternativo)
F = {
    "familia-nevera": ("electrolux/clientes-familia-refrigeradora-electrolux-dispensador.webp", "Familia en su cocina sirviéndose agua de una refrigeradora de puertas dobles"),
    "lavadora-diag": ("electrolux/tecnico-electrolux-diagnostico-lavadora-multimetro.webp", "Técnico revisando con un multímetro una lavadora de carga frontal en una cocina"),
    "explica-clienta": ("electrolux/tecnico-electrolux-explicando-diagnostico-a-clienta.webp", "Técnico explicando el diagnóstico de una lavadora a una clienta en su cocina"),
    "explica-cliente": ("frigidaire/tecnico-frigidaire-explicando-diagnostico-cliente-hogar.webp", "Técnicos explicando el diagnóstico a un cliente en su cocina"),
    "llegada": ("frigidaire/tecnico-frigidaire-llegada-hogar-herramientas.webp", "Técnico con su maletín de herramientas llegando a una cocina para una visita a domicilio"),
    "sala": ("samsung/tecnico-explicando-diagnostico-con-tablet.webp", "Técnico explicando un diagnóstico con una tableta a un cliente en la sala de su casa"),
    "lavanderia": ("whirlpool/familia-whirlpool-lavanderia.webp", "Familia en su cuarto de lavandería junto a una lavadora y una secadora"),
    "secadora-rep": ("whirlpool/tecnico-whirlpool-reparando-secadora.webp", "Técnico reparando una secadora en la lavandería de una casa"),
}
POOLS = {"refrigeradoras": ["familia-nevera", "explica-cliente", "llegada"], "lavadoras": ["lavadora-diag", "explica-clienta", "lavanderia"],
         "secadoras": ["secadora-rep", "lavanderia", "lavadora-diag"], "centros-de-lavado": ["lavadora-diag", "lavanderia", "explica-clienta"],
         "default": ["explica-cliente", "llegada", "sala", "explica-clienta", "lavanderia", "secadora-rep", "familia-nevera", "lavadora-diag"]}


def pick_foto(ruta, salto=0):
    pool = POOLS["default"]
    for k in ("refrigeradoras", "lavadoras", "secadoras", "centros-de-lavado"):
        if k in ruta:
            pool = POOLS[k]
            break
    h = sum(ord(c) for c in ruta)
    return F[pool[(h + salto) % len(pool)]]


# fotos de producto por equipo (las marcas salen en la foto): archivo, texto alternativo, pie
GAL = {
    "refrigeradoras": [("general-electric/producto-refrigeradora-ge-side-by-side-inox.webp", "Refrigeradora side by side de acero inoxidable", "Side by side"),
                       ("lg/producto-nevera-lg-french-door-negra.webp", "Refrigeradora French Door de acabado oscuro", "French Door"),
                       ("general-electric/producto-refrigeradora-ge-negra-dispensador-agua.webp", "Refrigeradora negra con dispensador de agua", "Con dispensador")],
    "lavadoras": [("electrolux/producto-lavadora-carga-frontal-electrolux.webp", "Lavadora de carga frontal gris", "Carga frontal"),
                  ("lg/producto-lavadora-lg-carga-frontal-gris.webp", "Lavadora de carga frontal de acero", "Carga frontal"),
                  ("lg/producto-lavadora-lg-carga-superior-negra.webp", "Lavadora de carga superior negra", "Carga superior")],
    "secadoras": [("electrolux/producto-secadora-electrolux.webp", "Secadora blanca de carga frontal", "Secadora a gas o eléctrica"),
                  ("whirlpool/producto-secadora-whirlpool.webp", "Secadora blanca de carga superior", "Carga superior"),
                  ("lg/producto-secadora-lg-blanca-carga-frontal.webp", "Secadora blanca de carga frontal con puerta de vidrio", "Carga frontal")],
    "aires-acondicionados": [("general-electric/producto-aire-acondicionado-ge-split-blanco.webp", "Aire acondicionado tipo split de pared", "Tipo split")],
    "cocinas-y-hornos": [("electrolux/producto-estufa-electrolux.webp", "Cocina empotrable a gas de vidrio negro", "Cubierta a gas"),
                         ("mabe/producto-horno-empotrado-mabe.webp", "Horno empotrado eléctrico", "Horno empotrado"),
                         ("whirlpool/producto-estufa-whirlpool.webp", "Estufa a gas con horno de acero", "Estufa con horno")],
    "lavavajillas": [("lg/producto-lavavajillas-lg.webp", "Lavavajillas de acero inoxidable", "Acero inoxidable"),
                     ("whirlpool/producto-lavavajillas-whirlpool.webp", "Lavavajillas empotrable plateado", "Empotrable")],
    "microondas": [("general-electric/producto-microondas-ge-espejo-digital.webp", "Microondas digital con puerta de espejo", "Digital")],
    "centros-de-lavado": [("lg/producto-centro-lavado-lg-torre-gris.webp", "Centro de lavado en torre gris", "Torre lavadora y secadora")],
}
REVISA = {
    "refrigeradoras": (["Sensor de temperatura, termostato y placa de control.", "Ventilador del evaporador y sistema de deshielo.", "Compresor, relé de arranque y protector térmico.", "Sellos de las puertas, drenaje y válvula de agua del dispensador."],
                       ["Enfría poco o nada, o forma hielo en el fondo.", "Hace un zumbido, chasquido o ruido nuevo.", "Gotea agua por dentro o por debajo.", "El compresor arranca y se detiene a cada rato."]),
    "lavadoras": (["Bomba de desagüe y manguera.", "Válvula de entrada de agua y presostato.", "Rodamientos, amortiguadores y correa o motor.", "Sensor de la puerta y placa electrónica."],
                  ["No llena de agua o no desagua.", "No centrifuga o vibra con fuerza.", "La puerta no abre o no cierra.", "Muestra un código de error que se repite."]),
    "secadoras": (["Resistencia o quemador y fusible térmico.", "Termostato y sensor de humedad.", "Correa, rodillos y motor.", "Filtro de pelusa y ducto de salida."],
                  ["No calienta o tarda mucho en secar.", "Se apaga sola o se recalienta.", "Hace ruido al girar.", "Huele a quemado."]),
    "aires-acondicionados": (["Filtros, serpentines y drenaje.", "Nivel de gas, presiones y fugas.", "Compresor, capacitor y ventiladores.", "Tarjeta electrónica y sensores."],
                             ["No enfría como antes.", "Gotea agua dentro de la casa.", "Tiene mal olor o hace ruido.", "Se apaga solo o muestra un código."]),
    "cocinas-y-hornos": (["Encendedores, quemadores y válvulas de gas.", "Resistencias, termostato y ventilador del horno.", "Perillas, selectores y placa de control.", "Empaque y bisagras de la puerta del horno."],
                         ["Los quemadores no encienden o la llama es irregular.", "El horno no calienta o calienta mal.", "La puerta no cierra bien.", "La placa de inducción marca error."]),
    "lavavajillas": (["Bomba de drenaje y filtro inferior.", "Brazos de lavado y boquillas.", "Válvula de entrada de agua y sensores de nivel.", "Resistencia de secado y placa de control."],
                     ["No drena y deja agua en el fondo.", "No lava bien o deja residuos blancos.", "Gotea.", "No enciende o no avanza el ciclo."]),
    "microondas": (["Magnetrón, capacitor y diodo de alta tensión.", "Fusibles, interruptores y seguro de la puerta.", "Motor del plato giratorio.", "Panel de control."],
                   ["No calienta.", "Hace chispas dentro.", "El plato no gira.", "La puerta no cierra bien."]),
    "centros-de-lavado": (["Bomba de desagüe y válvulas de la parte de lavado.", "Ventilación y sensores de la parte de secado.", "Rodamientos, correa y motor.", "Placa electrónica común a las dos partes."],
                          ["No centrifuga o no seca bien.", "Hace ruido o vibra.", "Muestra un código de error.", "Una parte funciona y la otra no."]),
}


def extra_equipo(e):
    rev, sen = REVISA[e["k"]]
    gal = GAL.get(e["k"], [])
    marcas = ", ".join(BN[b] for b in BRAND_EQ[e["k"]])
    s1 = sec(f"Qué revisa el técnico en {e['art']}", '<div class="split"><div><ul>' + "".join(f"<li>{esc(x)}</li>" for x in rev) + "</ul>"
             f"<p>En la visita el técnico revisa el equipo contigo presente, te explica la causa y te da el valor por escrito antes de reparar.</p></div>" + figura(*pick_foto(R_EQ(e), 1), "Diagnóstico a domicilio en Quito") + "</div>")
    s2 = sec(f"Señales de que {e['art']} necesita un técnico", "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in sen) + "</ul>"
             "<p>Si notas una de estas señales, deja de usar el equipo si hay olor a quemado o chispas y pide una revisión: una falla pequeña es más barata de reparar que una grande.</p>", alt=True)
    s3 = ""
    if gal:
        s3 = sec(f"Tipos de {e['n']} que reparamos", f"<p>Atendemos {e['n']} de {marcas}. Algunos tipos frecuentes:</p>"
                 '<div class="gal">' + "".join(f"<figure>{foto(r, a)}<figcaption>{esc(c)}</figcaption></figure>" for r, a, c in gal) + "</div>")
    return s1 + s2 + s3


def extra_zona(zs):
    zn = ZN[zs]
    k = Z2S.get(zs, (None, ""))[0]
    zx = _Q["zx"].get(k) if k else None
    cl = _Q["clima"].get(k) if k else None
    if not zx:
        return ""
    viv, acc, barrios = zx
    t1 = (f"<p>En {zn} predominan {viv}. Para que la visita sea ágil conviene tener en cuenta {acc}.</p>"
          f"<p>En este sector atendemos barrios como {barrios}. Escríbenos con tu dirección y la marca del equipo y coordinamos el día y la franja.</p>")
    t2 = (f"<p>En esta parte de Quito pesan {cl}. Por eso, además de reparar, el técnico te recomienda cómo proteger tus equipos: protector de voltaje, ventilación y limpieza periódica.</p>"
          + f"<p>{esc(_Q['intro_clima'])}</p>")
    return sec(f"Cómo es la visita en {zn}", '<div class="split"><div>' + t1 + "</div>" + figura(*pick_foto(R_ZN(zs), 1), f"Visita a domicilio en {zn}") + "</div>") \
        + sec(f"El clima de Quito y tus equipos en {zn}", t2, alt=True)


def enriquecer(ruta, main):
    # foto a la derecha del título en las páginas multimarca (misma estructura que las páginas de marca)
    if '<section class="hero" style="--bgi:none"><div class="w"><div>' in main and "<img" not in main.split("</section>", 1)[0]:
        rel, alt = pick_foto(ruta)
        main = main.replace("</div></div></section>", "</div>" + foto(rel, alt, lazy=False) + "</div></section>", 1)
    ex = ""
    if ruta in EQ_RUTA:
        ex = extra_equipo(EQ_RUTA[ruta])
    elif ruta in ZN_RUTA:
        ex = extra_zona(ZN_RUTA[ruta])
    if ex:
        m = re.search(r'<section class="s(?: alt)?"[^>]*><div class="w"><h2>Preguntas frecuentes</h2>', main)
        if m:
            main = main[:m.start()] + ex + main[m.start():]
        else:
            main += ex
    return main


def pagina(ruta, titulo, desc, main, graph, home=False, image=None):
    url = DOM + ruta
    main = enriquecer(ruta, main)
    gsc = "".join(f'<meta name="google-site-verification" content="{g}">' for g in GSC) if home else ""
    img = image or LOGO
    head = ('<!doctype html><html lang="es-EC"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{esc(titulo)}</title><meta name=\"description\" content=\"{esc(desc, True)}\">"
            f'<link rel="canonical" href="{url}"><link rel="alternate" hreflang="es-EC" href="{url}"><link rel="alternate" hreflang="x-default" href="{url}">'
            '<meta name="geo.region" content="EC-P"><meta name="geo.placename" content="Quito"><meta name="twitter:card" content="summary_large_image">'
            '<meta name="theme-color" content="#0b4f6c"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">' + gsc +
            f'<meta property="og:type" content="website"><meta property="og:title" content="{esc(titulo, True)}"><meta property="og:description" content="{esc(desc, True)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:locale" content="es_EC"><meta property="og:site_name" content="{NOMBRE}">'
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
           "logo": {"@type": "ImageObject", "url": LOGO, "width": 512, "height": 512}, "image": LOGO, "slogan": "Servicio técnico a domicilio en Quito, todas las marcas",
           "address": {"@type": "PostalAddress", "addressLocality": "Quito", "addressRegion": "Pichincha", "addressCountry": "EC"},
           "areaServed": [{"@type": "City", "name": "Quito"}] + [{"@type": "Place", "name": z[1] + ", Quito"} for z in ZONAS],
           "knowsAbout": [f"Reparación de {e['n']}" for e in EQ] + [f"Servicio técnico {BN[b]}" for b in BL], "inLanguage": "es-EC",
           "contactPoint": [{"@type": "ContactPoint", "contactType": "customer service", "telephone": "+" + WA, "areaServed": "EC", "availableLanguage": ["es"], "url": DOM + "/contacto/"}],
           "sameAs": [f"https://wa.me/{WA}"]}
PUB = {"@id": NEG_ID}


def page_ld(ruta, titulo, desc, crumbs, faqs, servicio=None):
    url = DOM + ruta
    g = [{"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": titulo, "description": desc, "inLanguage": "es-EC", "dateModified": HOY, "isPartOf": {"@id": DOM + "/#sitio"}, "about": PUB},
         bc_ld(crumbs)]
    if servicio:
        g.append({"@type": "Service", "name": servicio, "serviceType": servicio, "provider": PUB, "areaServed": {"@type": "City", "name": "Quito"}})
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
FAQ_GEN = [("¿Cómo pido un técnico en Quito?", "Escríbenos por WhatsApp con la marca, el modelo, lo que hace el equipo y tu barrio. Coordinamos el día y la franja, el técnico revisa el equipo en tu casa y te da el valor por escrito antes de reparar."),
           ("¿Qué marcas atienden?", "Samsung, LG, Whirlpool, Mabe, Frigidaire, Electrolux, General Electric, Haceb y KitchenAid, en refrigeradoras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas, según la marca."),
           ("¿En qué zonas de Quito atienden?", "En La Carolina, Iñaquito, La Mariscal, González Suárez, La Floresta, el Centro Histórico, el sur (Quitumbe y Chillogallo), el Valle de Los Chillos (Sangolquí y Conocoto), Cumbayá, Tumbaco, Calderón y Pomasqui."),
           ("¿Cuánto cuesta una reparación?", NEVER_PRICE),
           ("¿Qué pasa si no quiero reparar?", "Nada: solo se repara con tu aprobación. Si el valor no te conviene, no tienes que continuar con la reparación."),
           ("¿La garantía de fábrica se pierde?", "La garantía de fábrica es del fabricante o del vendedor. Si tu equipo está en garantía, consulta primero con ellos; la reparación que hacemos tiene su propia garantía por escrito.")]

paginas_nuevas = []   # (ruta, prioridad)


def reg(ruta, pr="0.6"):
    paginas_nuevas.append((ruta, pr))


# ═══════════════════════════ portada ═══════════════════════════
R_EQ = lambda e: f"/reparacion-de-{e['k']}-en-quito/"            # noqa: E731
R_ZN = lambda z: f"/servicio-tecnico-en-{z}-quito/"              # noqa: E731
R_EZ = lambda e, z: f"/reparacion-de-{e['k']}-en-{z}-quito/"     # noqa: E731
EQ_RUTA = {R_EQ(e): e for e in EQ}
ZN_RUTA = {R_ZN(z[0]): z[0] for z in ZONAS}
cards_marca = "".join(f'<a class="card l" href="{BU(b)}"><span class="t">Servicio técnico {esc(BN[b])}</span><br><small>Equipos, fallas, códigos de error y zonas de {esc(BN[b])} en Quito</small></a>' for b in BL)
cards_eq = "".join(f'<a class="card l" href="{R_EQ(e)}"><span class="t">{esc(e["t"])}</span><br><small>{esc(e["f"][0].capitalize())}, {esc(e["f"][1])} y más</small></a>' for e in EQ)
pills_zona = "".join(f'<a class="pill" href="{R_ZN(z[0])}">{esc(z[1])}</a>' for z in ZONAS)
BUSQ = [("servicio técnico en Quito", "/"), ("servicio técnico de electrodomésticos en Quito", "/"), ("técnico de refrigeradoras en Quito", R_EQ(EQD["refrigeradoras"])),
        ("reparación de lavadoras a domicilio en Quito", R_EQ(EQD["lavadoras"]))]
BUSQ += [(f"técnico de {EQD[k]['n']} en Quito", R_EQ(EQD[k])) for k in ("secadoras", "aires-acondicionados", "lavavajillas") if k in EQD]
BUSQ += [(f"servicio técnico {BN[b]} en Quito", BU(b)) for b in BL]
BUSQ += [(f"reparación de {EQD['refrigeradoras']['n']} en {ZN[z]}", R_EZ(EQD["refrigeradoras"], z)) for z in ("la-carolina", "la-mariscal", "cumbaya", "quitumbe", "sangolqui")]
pills_busq = "".join(f'<a class="pill" href="{u}">{esc(t)}</a>' for t, u in BUSQ)
FAQ_HOME = FAQ_GEN
home_main = (hero("Servicio técnico en Quito: refrigeradoras, lavadoras, secadoras y más",
                  "Reparación a domicilio de refrigeradoras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas de todas las marcas. Diagnóstico en tu casa y valor por escrito antes de reparar.",
                  "Quito · todas las marcas", "Hola, necesito servicio técnico en Quito", '<a class="btn o" href="#equipos">Elegir mi equipo ↓</a>')
             + '<section class="trust"><div class="w"><ul class="tr"><li><b>Visita a domicilio</b><span>El técnico llega a tu casa</span></li><li><b>Diagnóstico primero</b><span>Te explicamos la causa antes del valor</span></li>'
               f'<li><b>Tú apruebas</b><span>Solo se repara con tu autorización</span></li><li><b>{len(ZONAS)} zonas</b><span>Quito y los valles</span></li></ul></div></section>'
             + sec("¿Qué equipo quieres reparar?", f'<div class="g c3">{cards_eq}</div>', ident="equipos")
             + sec("Elige tu marca", f"<p>Cada marca tiene su propia página con sus equipos, fallas frecuentes, códigos de error y zonas de Quito.</p><div class=\"g c3\">{cards_marca}</div>", alt=True)
             + sec("Así funciona la visita", PASOS)
             + sec("Zonas de Quito donde atendemos", f'<p>Atendemos en las zonas y municipios del área de Quito. Elige la tuya para ver los equipos y marcas que atendemos allí.</p><div class="pills">{pills_zona}<a class="pill" href="/zonas/">Ver todas las zonas</a></div>', alt=True)
             + sec("Lo que más buscan los clientes en Quito", f'<div class="pills">{pills_busq}<a class="pill" href="/busquedas/">Ver todas las búsquedas</a></div>')
             + sec("Preguntas frecuentes", faq_html(FAQ_HOME), alt=True))
T_HOME = "Servicio Técnico en Quito | Refrigeradoras, lavadoras y todas las marcas"
D_HOME = "Servicio técnico en Quito de todas las marcas: reparación a domicilio de refrigeradoras, lavadoras, secadoras, aires y más. Diagnóstico en tu casa y WhatsApp."
g_home = [NEGOCIO, {"@type": "WebSite", "@id": DOM + "/#sitio", "url": DOM + "/", "name": NOMBRE, "inLanguage": "es-EC", "publisher": PUB},
          {"@type": "WebPage", "@id": DOM + "/#pagina", "url": DOM + "/", "name": T_HOME, "description": D_HOME, "inLanguage": "es-EC", "dateModified": HOY, "isPartOf": {"@id": DOM + "/#sitio"}, "about": PUB},
          {"@type": "ItemList", "name": "Marcas que reparamos en Quito", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f"Servicio técnico {BN[b]}", "url": DOM + BU(b)} for i, b in enumerate(BL)]},
          faq_ld(FAQ_HOME)]
# la portada es la de Samsung; la neutra ya no se escribe

# ═══════════════════════════ portada = Samsung, con la oferta de refrigeradoras de todas las marcas ═══════════════════════════
_home = leer(OUT / "index.html")
# La portada es solo de Samsung: sin enlaces ni nombres de otras marcas (cada marca tiene su propia página).
_home = _home.replace('<a href="/marcas/">Todas las marcas</a>', "")
escribir(OUT / "index.html", _home)

# ═══════════════════════════ /marcas/ ═══════════════════════════
crumbs = [("/", "Servicio técnico en Quito"), ("/marcas/", "Marcas")]
t_ = "Marcas que reparamos en Quito | Servicio técnico a domicilio"
d_ = "Elige tu marca en Quito: cada una tiene su página de servicio técnico a domicilio con equipos, fallas frecuentes, códigos de error y zonas."
faq_m = [("¿Por qué cada marca tiene su propia página?", "Porque cada marca tiene sus modelos, códigos de error y fallas frecuentes. En la página de tu marca ves solo lo que aplica a tu equipo."),
         ("¿Reparan todas las marcas?", "Atendemos las nueve marcas de esta lista. Si tu marca no aparece, escríbenos por WhatsApp y te decimos si podemos atenderla.")]
main = (hero("Marcas que reparamos en Quito", "Reparación a domicilio de electrodomésticos de nueve marcas. Elige la marca de tu equipo para ver sus fallas y códigos de error.", "Quito · marcas", "Hola, necesito servicio técnico en Quito")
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
    crumbs = [("/", "Servicio técnico en Quito"), (ruta, f"Reparación de {e['n']}")]
    t_ = f"Reparación de {e['n']} en Quito | A domicilio"
    d_ = f"Reparación de {e['n']} a domicilio en Quito de todas las marcas. Diagnóstico en tu casa y valor por escrito antes de reparar."
    faqs = [e["faq"], ("¿Cuánto cuesta reparar " + e["art"].replace("la ", "una ").replace("el ", "un ") + " en Quito?", NEVER_PRICE),
            (f"¿En qué zonas de Quito reparan {e['n']}?", "En " + ", ".join(z[1] for z in ZONAS[:8]) + " y el resto de zonas de la lista de esta página.")]
    marcas = BRAND_EQ[e["k"]]
    main = (hero(f"Reparación de {e['n']} en Quito: todas las marcas", f"Técnico a domicilio para {e['n']} en Quito. Revisamos el equipo en tu casa, te explicamos la causa y te damos el valor por escrito antes de reparar.", f"Quito · {e['t']}", f"Hola, necesito reparar {e['art']} en Quito")
            + crumbs_html(crumbs)
            + sec(f"Fallas frecuentes en {e['n']}", "<ul>" + "".join(f"<li>{esc(x[0].upper() + x[1:])}.</li>" for x in e["f"]) + f"</ul><p>{esc(e['nota'])}</p>")
            + sec(f"Marcas de {e['n']} que reparamos", f"<p>Elige tu marca para ver la página con sus modelos, códigos de error y zonas.</p>{brand_links_eq(e)}", alt=True)
            + sec(f"Reparación de {e['n']} por zona de Quito", f'<div class="pills">{"".join(f'<a class="pill" href="{R_EZ(e, z[0])}">{esc(z[1])}</a>' for z in ZONAS)}</div>')
            + sec("Así funciona la visita", PASOS, alt=True) + sec("Preguntas frecuentes", faq_html(faqs)))
    pagina(ruta, t_, d_, main, [NEGOCIO] + page_ld(ruta, t_, d_, crumbs, faqs, f"Reparación de {e['n']} a domicilio")); reg(ruta, "0.8")

for z in ZONAS:
    zs, zn, ztxt, ztipo = z
    ruta = R_ZN(zs)
    sector = Z2S.get(zs, (None, "Quito"))[1]
    crumbs = [("/", "Servicio técnico en Quito"), ("/zonas/", "Zonas"), (ruta, zn)]
    t_ = f"Servicio técnico en {zn}, Quito | Todas las marcas"
    d_ = f"Servicio técnico a domicilio en {zn}, Quito: refrigeradoras, lavadoras, secadoras, aires y más. Todas las marcas y valor antes de reparar."
    faqs = [(f"¿Atienden en {zn}?", f"Sí. Atendemos a domicilio en {zn} ({ztxt}) y en el resto de {sector}. Escríbenos por WhatsApp con tu dirección y el equipo."),
            (f"¿Qué equipos reparan en {zn}?", "Refrigeradoras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas, según la marca."),
            ("¿Cuánto cuesta la visita?", NEVER_PRICE)]
    marcas = BRAND_ZONA[zs]
    veci = vecinas(zs)
    cuerpo_mar = ulinks([(f"/{b}/servicio-tecnico-{zs}/", f"Servicio técnico {BN[b]} en {zn}") for b in marcas]) if marcas else "<p>Escríbenos por WhatsApp para confirmar la marca de tu equipo.</p>"
    main = (hero(f"Servicio técnico en {zn}, Quito: todas las marcas", f"Reparación a domicilio en {zn} de refrigeradoras, lavadoras, secadoras, aires acondicionados y más. El técnico revisa el equipo en tu casa y te da el valor por escrito antes de reparar.", f"Quito · {zn}", f"Hola, necesito servicio técnico en {zn}, Quito")
            + crumbs_html(crumbs)
            + sec(f"Cómo atendemos en {zn}", f"<p>{esc(TIPO_TXT[ztipo].format(z=zn))}</p><p>{esc(zn)} hace parte de {esc(sector)}.</p>")
            + sec(f"Equipos que reparamos en {zn}", ulinks([(R_EZ(e, zs), f"Reparación de {e['n']} en {zn}") for e in EQ]), alt=True)
            + sec(f"Marcas que atendemos en {zn}", cuerpo_mar)
            + (sec("Zonas cercanas", f'<div class="pills">{"".join(f'<a class="pill" href="{R_ZN(v)}">{esc(ZN[v])}</a>' for v in veci)}</div>', alt=True) if veci else "")
            + sec("Así funciona la visita", PASOS) + sec("Preguntas frecuentes", faq_html(faqs), alt=True))
    pagina(ruta, t_, d_, main, [NEGOCIO] + page_ld(ruta, t_, d_, crumbs, faqs, f"Servicio técnico a domicilio en {zn}")); reg(ruta, "0.8")

    for e in EQ:
        ruta2 = R_EZ(e, zs)
        crumbs = [("/", "Servicio técnico en Quito"), (R_EQ(e), f"Reparación de {e['n']}"), (ruta2, zn)]
        t_ = f"Reparación de {e['n']} en {zn}, Quito | A domicilio"
        d_ = f"Reparación de {e['n']} a domicilio en {zn}, Quito. Todas las marcas, diagnóstico en tu casa y valor por escrito antes de reparar."
        faqs = [(f"¿Reparan {e['n']} en {zn}?", f"Sí, a domicilio en {zn} ({ztxt}). Escríbenos con la marca, el modelo, la falla y tu dirección para coordinar la visita."),
                e["faq"]]
        marcas = BRAND_EQZ[(e["k"], zs)] or []
        cuerpo_m = ulinks([(f"/{b}/reparacion-{e['k']}-{zs}/", f"{e['t']} {BN[b]} en {zn}") for b in marcas]) if marcas else brand_links_eq(e)
        main = (hero(f"Reparación de {e['n']} en {zn}, Quito", f"Técnico a domicilio en {zn} para {e['n']} de todas las marcas. Revisamos el equipo en tu casa y te damos el valor por escrito antes de reparar.", f"{zn} · {e['t']}", f"Hola, necesito reparar {e['art']} en {zn}, Quito")
                + crumbs_html(crumbs)
                + sec(f"Fallas frecuentes en {e['n']} en {zn}", "<ul>" + "".join(f"<li>{esc(x[0].upper() + x[1:])}.</li>" for x in e["f"]) + f"</ul><p>{esc(e['nota'])}</p><p>{esc(TIPO_TXT[ztipo].format(z=zn))}</p>")
                + sec(f"Marcas de {e['n']} que reparamos en {zn}", cuerpo_m, alt=True)
                + sec("Más en la zona", ulinks([(R_ZN(zs), f"Servicio técnico en {zn}: todos los equipos"), (R_EQ(e), f"Reparación de {e['n']} en toda Quito")] + [(R_EZ(e, v), f"Reparación de {e['n']} en {ZN[v]}") for v in vecinas(zs)[:4]]))
                + sec("Así funciona la visita", PASOS, alt=True) + sec("Preguntas frecuentes", faq_html(faqs)))
        pagina(ruta2, t_, d_, main, [NEGOCIO] + page_ld(ruta2, t_, d_, crumbs, faqs, f"Reparación de {e['n']} a domicilio en {zn}")); reg(ruta2, "0.6")

# ═══════════════════════════ /zonas/ y /busquedas/ ═══════════════════════════
crumbs = [("/", "Servicio técnico en Quito"), ("/zonas/", "Zonas")]
t_ = "Zonas de Quito donde atendemos | Servicio técnico a domicilio"
d_ = "Zonas y barrios de Quito donde hacemos servicio técnico a domicilio: La Carolina, La Mariscal, Centro Histórico, Quitumbe, Cumbayá, Sangolquí y más."
bloques = "".join(f"<h3>{esc(v[0][0].upper() + v[0][1:])}</h3><p>{esc(v[1])}</p><div class=\"pills\">" + "".join(f"<a class=\"pill\" href=\"{R_ZN(x)}\">{esc(ZN[x])}</a>" for x in v[2]) + "</div>" for v in SECTORES.values())
faq_z = [("¿Atienden fuera de Quito?", "Atendemos las zonas y los valles de esta lista. Para otro municipio, escríbenos por WhatsApp y te confirmamos si podemos llegar."),
         ("¿Cómo sé si atienden mi barrio?", "Escríbenos tu dirección por WhatsApp. Si tu barrio no aparece en la lista pero está cerca de una zona, te confirmamos la disponibilidad.")]
main = (hero("Zonas de Quito donde atendemos", "Servicio técnico a domicilio en las zonas y barrios de Quito y en los valles. Elige tu zona.", "Quito · zonas", "Hola, necesito servicio técnico en Quito")
        + crumbs_html(crumbs) + sec("Zonas por sector", bloques) + sec("Preguntas frecuentes", faq_html(faq_z), alt=True))
pagina("/zonas/", t_, d_, main, [NEGOCIO] + page_ld("/zonas/", t_, d_, crumbs, faq_z)); reg("/zonas/", "0.7")

crumbs = [("/", "Servicio técnico en Quito"), ("/busquedas/", "Búsquedas")]
t_ = "Búsquedas populares de servicio técnico en Quito"
d_ = "Lo que más buscan los clientes en Quito: técnico de refrigeradoras, lavadoras, secadoras, aires acondicionados y servicio técnico por marca y por zona."
bloq = "".join(f"<h3>{esc(e['t'])}</h3><div class=\"pills\"><a class=\"pill\" href=\"{R_EQ(e)}\">reparación de {esc(e['n'])} en Quito</a>" + "".join(f"<a class=\"pill\" href=\"{R_EZ(e, z[0])}\">{esc(e['n'])} en {esc(z[1])}</a>" for z in ZONAS) + "</div>" for e in EQ)
main = (hero("Búsquedas populares en Quito", "Encuentra rápido la página de tu equipo, tu marca o tu zona.", "Quito · búsquedas", "Hola, necesito servicio técnico en Quito")
        + crumbs_html(crumbs) + sec("Lo que más se busca", f'<div class="pills">{pills_busq}</div>') + sec("Por equipo y por zona", bloq, alt=True)
        + sec("Por marca", f'<div class="pills">{"".join(f'<a class="pill" href="{BU(b)}">servicio técnico {esc(BN[b])} en Quito</a>' for b in BL)}</div>'))
pagina("/busquedas/", t_, d_, main, [NEGOCIO] + page_ld("/busquedas/", t_, d_, crumbs, None)); reg("/busquedas/", "0.7")

# ═══════════════════════════ contacto, quiénes somos, términos y privacidad ═══════════════════════════
def simple(ruta, titulo, desc, h1, lead, kicker, cuerpo, tipo="WebPage"):
    crumbs = [("/", "Servicio técnico en Quito"), (ruta, h1.split(":")[0])]
    g = page_ld(ruta, titulo, desc, crumbs, None)
    g[0]["@type"] = ["WebPage", tipo] if tipo != "WebPage" else "WebPage"
    main = hero(h1, lead, kicker, "Hola, necesito servicio técnico en Quito", f'<a class="btn o" href="tel:+{WA}">Llamar {esc(TEL)}</a>') + crumbs_html(crumbs) + cuerpo
    pagina(ruta, titulo, desc, main, [NEGOCIO] + g)
    reg(ruta, "0.5")


simple("/contacto/", "Contacto | Servicio técnico en Quito", f"Contacto del servicio técnico en Quito: escríbenos por WhatsApp o llama al {TEL}. Visita a domicilio de todas las marcas.",
       "Contacto: servicio técnico en Quito", "Escríbenos por WhatsApp o llámanos para coordinar la visita a domicilio de tu equipo.", "Quito · contacto",
       sec("Cómo contactarnos", f'<p>Atendemos por <strong>WhatsApp</strong> y por <strong>teléfono</strong>: <a href="tel:+{WA}">{esc(TEL)}</a>. Te respondemos por ahí y te indicamos el día y la franja de la visita. El horario de atención se confirma por WhatsApp al escribirnos.</p>')
       + sec("Qué enviar para agilizar tu visita", "<ul><li><strong>Marca y modelo:</strong> la etiqueta con el modelo suele estar en el borde interior de la puerta o en la parte trasera.</li><li><strong>La falla:</strong> qué hace o deja de hacer el equipo, y desde cuándo.</li><li><strong>Código de error:</strong> si la pantalla muestra uno, una foto ayuda.</li><li><strong>Tu barrio y dirección:</strong> para confirmar la cobertura y coordinar la visita.</li></ul>", alt=True)
       + sec("Cómo es la visita", PASOS), "ContactPage")
simple("/quienes-somos/", "Quiénes somos | Servicio técnico en Quito", "Quiénes somos: servicio técnico a domicilio en Quito para refrigeradoras, lavadoras, secadoras, aires y más de todas las marcas. Diagnóstico en tu casa.",
       "Quiénes somos: servicio técnico en Quito", "Quiénes somos y cómo reparamos tus electrodomésticos.", "Quito · nosotros",
       sec("Servicio técnico a domicilio en Quito", "<p>Reparamos a domicilio en Quito refrigeradoras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas de varias marcas. Nos enfocamos en explicar con claridad qué falla, dar el valor por escrito antes de reparar y probar el equipo contigo al terminar.</p><p>Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos.</p>")
       + sec("Cómo trabajamos", PASOS, alt=True), "AboutPage")
simple("/terminos-y-condiciones/", "Términos y condiciones | Servicio técnico en Quito", "Términos y condiciones del servicio técnico en Quito: diagnóstico, valores, aprobación, garantía de la reparación y derechos del consumidor.",
       "Términos y condiciones del servicio", "Diagnóstico, valores, garantía de la reparación y derechos del consumidor.", "Quito · legal",
       sec("Condiciones del servicio", "<p>El valor del diagnóstico y de la reparación de tu equipo se informa antes de empezar y solo se repara con tu aprobación. Cada reparación incluye garantía sobre la pieza y la mano de obra, con plazo por escrito.</p>"
           "<p>La garantía de fábrica es del fabricante o vendedor. Tus derechos como consumidor están protegidos por la Ley Orgánica de Defensa del Consumidor del Ecuador. Última actualización: diciembre de 2026.</p>"
           "<p>Los nombres de marcas pertenecen a sus propietarios y se usan solo para indicar los equipos que reparamos.</p>")
       + sec("Recursos de interés", '<ul><li><a href="https://www.defensoria.gob.ec/" target="_blank" rel="noopener">Defensoría del Pueblo de Ecuador</a>: información sobre derechos del consumidor.</li></ul><p><small>Es un sitio externo que no es nuestro; lo enlazamos solo como información.</small></p>', alt=True))
simple("/politica-de-privacidad/", "Política de privacidad | Servicio técnico en Quito", "Política de privacidad del servicio técnico en Quito: datos que recibimos, para qué los usamos y tus derechos según la Ley Orgánica de Protección de Datos Personales del Ecuador.",
       "Política de privacidad", "Datos que recibimos, uso y tus derechos.", "Quito · legal",
       sec("Datos personales", "<p>Cuando nos escribes por WhatsApp o teléfono para reparar un equipo recibimos tu nombre, número, zona y datos del equipo. Los usamos solo para coordinar la visita.</p>"
           "<p>No vendemos tus datos. Puedes pedirnos que los corrijamos o eliminemos por el mismo número de contacto. Esta política se rige por la Ley Orgánica de Protección de Datos Personales del Ecuador. Última actualización: diciembre de 2026.</p>"))

# ═══════════════════════════ guías y preguntas frecuentes (contenido útil para buscar en Quito) ═══════════════════════════
def pg(ruta, titulo, desc, h1, lead, kicker, cuerpo, faqs=None, crumbs_extra=None):
    crumbs = [("/", "Servicio técnico en Quito")] + (crumbs_extra or []) + [(ruta, h1.split(":")[0])]
    g = page_ld(ruta, titulo, desc, crumbs, faqs)
    main = hero(h1, lead, kicker, "Hola, necesito servicio técnico en Quito", f'<a class="btn o" href="tel:+{WA}">Llamar {esc(TEL)}</a>') + crumbs_html(crumbs) + cuerpo
    pagina(ruta, titulo, desc, main, [NEGOCIO] + g)
    reg(ruta, "0.7")


CTA = ('<p><a class="btn" href="' + WA_BASE + '" target="_blank" rel="noopener">Escribir por WhatsApp</a></p>')
GUIAS = [
    ("/guias/altura-frio-y-lluvias-en-tus-electrodomesticos-en-quito/", "Altura, frío y lluvias: cómo afectan tus electrodomésticos en Quito",
     "Altura, frío y lluvias de Quito: cómo afectan a refrigeradoras, lavadoras y secadoras, qué fallas provocan y cómo prevenirlas.",
     "Altura, frío y lluvias: cómo afectan tus electrodomésticos en Quito", "Quito está a unos 2.850 metros de altura, con clima fresco y una temporada de lluvias con tormentas. Esto cambia cómo trabajan tus equipos.",
     [("Qué cambia en Quito", "<p>No hay calor húmedo como en la costa, pero la altura, los cambios de temperatura entre el día y la noche y la humedad de las lluvias afectan a los equipos de otra manera: condensación, polvo en los meses secos y picos de voltaje en las tormentas.</p>"),
      ("Refrigeradoras", "<ul><li>Deja unos centímetros de espacio detrás y a los lados para que el condensador ventile.</li><li>Limpia el polvo del condensador y revisa el sello de las puertas.</li><li>Si forma escarcha de más o gotea, no esperes: pide una revisión.</li></ul>"),
      ("Lavadoras y secadoras", "<ul><li>Limpia el filtro de la lavadora y revisa que la manguera de desagüe no esté doblada.</li><li>En la secadora, limpia el filtro de pelusa después de cada ciclo y revisa el ducto de salida.</li><li>Evita sobrecargar el tambor: acorta la vida de los rodamientos.</li></ul>"),
      ("Cuándo pedir una revisión", "<p>Si el equipo hace ruidos nuevos, se apaga solo, tarda más de lo normal o muestra un código de error que se repite, es mejor revisarlo antes de que la falla crezca. " + "Escríbenos con la marca, el modelo y lo que hace el equipo.</p>" + CTA)],
     [("¿Afecta la altura de Quito a mi refrigeradora?", "Los equipos funcionan en Quito sin problema, pero el clima fresco, el polvo y las tormentas hacen que convenga mantener limpio el condensador y proteger el equipo de picos de voltaje."),
      ("¿Cada cuánto debo limpiar el filtro de mi secadora?", "Después de cada ciclo. La pelusa acumulada es la causa más frecuente de que seque mal y se recaliente.")]),
    ("/guias/protege-tus-electrodomesticos-de-los-picos-de-voltaje/", "Cómo proteger tus electrodomésticos de los picos de voltaje",
     "Tormentas y cortes de energía pueden dañar refrigeradoras, lavadoras y televisores: qué hacer antes, durante y después de un corte.",
     "Cómo proteger tus electrodomésticos de los picos de voltaje", "En la temporada de lluvias las tormentas y los cortes de energía son más comunes. Estos hábitos protegen tus equipos.",
     [("Antes de la tormenta", "<ul><li>Conecta equipos delicados a un protector de voltaje o regulador adecuado a su consumo.</li><li>No uses extensiones sobrecargadas ni conectes varios equipos grandes a una misma toma.</li><li>Verifica que las tomas estén firmes y sin partes quemadas.</li></ul>"),
      ("Durante un corte", "<ul><li>Desconecta lavadoras, secadoras y televisores si hay tormenta eléctrica fuerte.</li><li>Mantén cerrada la refrigeradora: conserva el frío varias horas.</li></ul>"),
      ("Cuando vuelve la energía", "<p>Espera unos minutos antes de volver a conectar la refrigeradora, para que el compresor no arranque de golpe con picos de voltaje. Si un equipo no enciende o muestra un error, no insistas: pide una revisión.</p>" + CTA)],
     [("¿Una refrigeradora puede dañarse por un corte de luz?", "Puede, sobre todo por los picos de voltaje al volver la energía. Un protector adecuado y esperar unos minutos antes de reconectarla ayudan a evitarlo.")]),
    ("/guias/reparar-o-cambiar-un-electrodomestico/", "¿Reparar o cambiar un electrodoméstico? Cómo decidir",
     "Cómo decidir si conviene reparar o cambiar tu refrigeradora, lavadora o secadora: qué mirar y qué pedir al técnico antes de decidir.",
     "¿Reparar o cambiar un electrodoméstico? Cómo decidir", "No siempre conviene cambiar. Estas preguntas te ayudan a decidir con el valor de la reparación en la mano.",
     [("Qué pedir al técnico", "<ul><li>El diagnóstico: qué falla tiene el equipo y por qué.</li><li>El valor de la reparación por escrito, antes de empezar.</li><li>La garantía de la reparación, con plazo por escrito.</li></ul>"),
      ("Qué mirar para decidir", "<ul><li>La edad del equipo y su estado general.</li><li>Si la falla es de una pieza concreta o de varias a la vez.</li><li>Si el valor de la reparación se acerca al de un equipo nuevo.</li></ul>"),
      ("Nuestro enfoque", "<p>Solo se repara con tu aprobación. Si el valor no te conviene, no tienes que continuar.</p>" + CTA)],
     [("¿Pagan por el diagnóstico si no reparo?", "El valor del diagnóstico y de la reparación se informa antes de empezar. Pregunta por ese valor al coordinar la visita.")]),
    ("/guias/que-datos-enviar-para-pedir-un-tecnico/", "Qué datos enviar para pedir un técnico a domicilio",
     "Qué datos enviar por WhatsApp para que el técnico llegue preparado: marca, modelo, falla, foto de la etiqueta y tu zona.",
     "Qué datos enviar para pedir un técnico a domicilio", "Con estos datos el técnico llega preparado y la visita es más rápida.",
     [("Lo que necesitamos", "<ul><li><strong>Marca y tipo de equipo:</strong> por ejemplo, refrigeradora o lavadora.</li><li><strong>Modelo:</strong> la etiqueta suele estar en el borde interior de la puerta o en la parte trasera. Una foto basta.</li><li><strong>Qué hace el equipo:</strong> ruidos, códigos de error en la pantalla, desde cuándo.</li><li><strong>Tu zona y dirección:</strong> barrio, conjunto o edificio y piso.</li></ul>"),
      ("Después de escribirnos", "<p>Coordinamos el día y la franja. El técnico revisa el equipo contigo presente, te explica la causa y te da el valor por escrito antes de reparar.</p>" + CTA)],
     [("¿Dónde encuentro el modelo de mi equipo?", "En una etiqueta: en la refrigeradora suele estar en el borde interior de la puerta o en el costado; en la lavadora, en la parte trasera o en el borde de la puerta.")]),
    ("/guias/mantenimiento-de-refrigeradoras-lavadoras-y-secadoras/", "Mantenimiento básico de refrigeradoras, lavadoras y secadoras",
     "Hábitos sencillos para alargar la vida de refrigeradoras, lavadoras y secadoras: limpieza, ventilación y uso correcto.",
     "Mantenimiento básico de refrigeradoras, lavadoras y secadoras", "Unos minutos de cuidado cada cierto tiempo evitan muchas fallas.",
     [("Refrigeradora", "<ul><li>Limpia el condensador y los sellos de las puertas.</li><li>No la llenes de más: el aire debe circular.</li><li>Descongela y limpia si forma hielo en exceso.</li></ul>"),
      ("Lavadora", "<ul><li>Limpia el filtro y deja la puerta entreabierta al terminar.</li><li>Usa la cantidad de detergente que indica el fabricante.</li></ul>"),
      ("Secadora", "<ul><li>Limpia el filtro de pelusa después de cada ciclo.</li><li>Revisa que el ducto de salida no esté doblado ni tapado.</li></ul>"
       + CTA)],
     [("¿Cada cuánto conviene revisar mis equipos?", "Con el uso diario conviene una limpieza básica cada cierto tiempo y una revisión técnica cuando notes ruidos, fallas o un consumo distinto al habitual.")]),
    ("/guias/senales-de-que-tu-refrigeradora-necesita-un-tecnico/", "Señales de que tu refrigeradora necesita un técnico",
     "Seis señales de que tu refrigeradora necesita revisión: no enfría, hielo de más, goteo, ruidos, compresor que no para o dispensador que no sirve.",
     "Señales de que tu refrigeradora necesita un técnico", "Detectar la falla a tiempo evita perder alimentos y que el daño crezca.",
     [("Las señales más comunes", "<ul><li><strong>No enfría o enfría poco:</strong> el congelador puede enfriar y la parte de abajo no, por ejemplo cuando el ventilador del evaporador se detiene.</li><li><strong>Forma hielo de más:</strong> escarcha en el fondo o en las paredes suele indicar un problema de deshielo o de sellos.</li><li><strong>Gotea agua:</strong> por dentro o por debajo, casi siempre es un drenaje tapado o una válvula de agua.</li><li><strong>Ruidos nuevos:</strong> zumbidos, chasquidos o golpes rítmicos.</li><li><strong>El compresor no para o arranca a cada rato.</strong></li><li><strong>El dispensador no saca agua o hielo.</strong></li></ul>"),
      ("Qué puedes hacer antes de llamar", "<ul><li>Revisa que esté enchufada y que la temperatura esté bien configurada.</li><li>Limpia el polvo del condensador y deja espacio de ventilación.</li><li>Saca los alimentos que se puedan dañar si el equipo lleva horas sin enfriar.</li></ul>"),
      ("Cuándo pedir un técnico", "<p>Si las señales se repiten después de revisar lo básico, pide una visita. El técnico diagnostica en tu casa y te da el valor por escrito antes de reparar.</p>" + CTA)],
     [("¿Qué hago si mi refrigeradora dejó de enfriar y tengo alimentos adentro?", "Mantén las puertas cerradas para conservar el frío, pasa lo que puedas a una nevera portátil con hielo y pide una revisión lo antes posible.")]),
    ("/guias/lavadora-no-centrifuga-o-no-desagua-que-revisar/", "Lavadora que no centrifuga o no desagua: qué revisar",
     "Qué revisar si tu lavadora no centrifuga, no desagua o deja agua en el tambor: filtro, manguera, carga y cuándo llamar al técnico.",
     "Lavadora que no centrifuga o no desagua: qué revisar", "Casi siempre es algo sencillo de revisar antes de llamar; si persiste, hay que mirar bomba, sensores o placa.",
     [("Revisa esto primero", "<ul><li>Que la manguera de desagüe no esté doblada ni tapada.</li><li>El filtro de la bomba: pelusas, monedas o prendas pequeñas pueden bloquearlo.</li><li>Que la carga esté bien repartida: una carga pesada de un solo lado impide centrifugar.</li><li>Que la puerta cierre bien.</li></ul>"),
      ("Si sigue fallando", "<p>Puede ser la bomba de desagüe, el sensor de nivel o de la puerta, un rodamiento o la placa electrónica. Si la lavadora muestra un código de error que se repite al reiniciar, anótalo y envíanoslo.</p>" + CTA)],
     [("¿Por qué mi lavadora deja agua en el tambor?", "Suele ser un desagüe o un filtro tapado, o una bomba que no funciona. Si ya revisaste el filtro y la manguera, pide una revisión.")]),
    ("/guias/secadora-que-no-seca-o-se-recalienta/", "Secadora que no seca o se recalienta: causas y qué hacer",
     "Por qué una secadora no seca o se recalienta: filtro de pelusa, ducto de salida, resistencia o sensor, y cuándo desconectarla.",
     "Secadora que no seca o se recalienta: causas y qué hacer", "La pelusa acumulada es la causa más común; otras causas son la resistencia, el termostato o el sensor.",
     [("Causas frecuentes", "<ul><li><strong>Filtro de pelusa lleno:</strong> límpialo después de cada ciclo.</li><li><strong>Ducto de salida doblado o tapado:</strong> la humedad no sale y el ciclo se alarga.</li><li><strong>Resistencia o quemador, termostato o sensor</strong> con falla.</li></ul>"),
      ("Seguridad", "<p>Si la secadora huele a quemado o se recalienta, desconéctala y no la uses hasta que un técnico la revise.</p>" + CTA)],
     [("¿Es seguro usar una secadora que huele a quemado?", "No. Desconéctala y pide una revisión: puede haber pelusa acumulada o una pieza recalentada.")]),
    ("/guias/cocinas-y-hornos-cuidados-y-senales-de-alerta/", "Cocinas y hornos: cuidados y señales de alerta",
     "Cuidados básicos para cocinas y hornos y qué hacer si hueles a gas, los quemadores no encienden o el horno calienta mal.",
     "Cocinas y hornos: cuidados y señales de alerta", "La seguridad con el gas va primero; el resto son revisiones sencillas.",
     [("Si hueles a gas", "<p>Cierra la llave de paso, abre ventanas, no accciones interruptores ni enciendas llamas y llama a tu proveedor de gas. No uses la cocina hasta que la revise un técnico.</p>".replace("accciones", "accione")),
      ("Señales de que necesita revisión", "<ul><li>Los quemadores no encienden o la llama es amarilla o irregular.</li><li>El horno no calienta o calienta mal.</li><li>La puerta del horno no cierra bien.</li><li>La perilla no gira o la placa marca error.</li></ul>" + CTA)],
     [("¿Cada cuánto debo limpiar los quemadores?", "Con cada derrame y a fondo cada cierto tiempo: los residuos tapan los orificios y hacen que la llama sea irregular.")]),
]
for ruta, t_, d_, h1, lead, secs, faqs in GUIAS:
    _fr, _fa = pick_foto(ruta, 1)
    cuerpo = "".join(sec(h, (('<div class="split"><div>' + c + "</div>" + figura(_fr, _fa) + "</div>") if i == 0 else c), alt=(i % 2 == 1)) for i, (h, c) in enumerate(secs)) + sec("Preguntas frecuentes", faq_html(faqs), alt=True) \
        + sec("Más guías", ulinks([(g[0], g[1]) for g in GUIAS if g[0] != ruta] + [("/preguntas-frecuentes/", "Preguntas frecuentes")]))
    pg(ruta, t_ + " | Quito", d_, h1, lead, "Quito · guía", cuerpo, faqs, [("/guias/", "Guías")])
pg("/guias/", "Guías para el cuidado de tus electrodomésticos en Quito", "Guías prácticas para Quito: altura, frío y lluvias, picos de voltaje, reparar o cambiar y qué datos enviar para pedir un técnico.",
   "Guías de cuidado de electrodomésticos en Quito", "Consejos prácticos para cuidar tus equipos y pedir el servicio técnico a domicilio.", "Quito · guías",
   sec("Todas las guías", '<div class="g c3">' + "".join(f'<a class="card l" href="{g[0]}"><span class="t">{esc(g[1])}</span><br><small>{esc(g[2])}</small></a>' for g in GUIAS) + "</div>"))
def _hub():
    bloques = ""
    for b in BL:
        enl = []
        for sl, tx in (("codigos-de-error", "Códigos de error"), ("fallas", "Fallas frecuentes"), ("cuanto-cuesta-la-reparacion", "Cuánto cuesta la reparación"),
                       ("cuanto-demora-una-reparacion", "Cuánto demora"), ("garantia", "Garantía"), ("preguntas-frecuentes", "Preguntas frecuentes"), ("guia-de-cuidado", "Guía de cuidado")):
            if (OUT / b / sl / "index.html").exists():
                enl.append((f"/{b}/{sl}/", f"{tx} {BN[b]}"))
        lg = f'<div class="logos"><img src="/img/logos/{b}.png" alt="Logo {esc(BN[b], True)}" height="30" loading="lazy"></div>' if (OUT / "img" / "logos" / f"{b}.png").exists() else ""
        bloques += f'<div class="card">{lg}<h3>{esc(BN[b])}</h3>' + ulinks([(BU(b), f"Servicio técnico {BN[b]} en Quito")] + enl) + "</div>"
    return '<div class="g c3">' + bloques + "</div>"


pg("/fallas-y-codigos-de-error/", "Fallas y códigos de error por marca en Quito", "Fallas frecuentes y códigos de error de Samsung, LG, Whirlpool, Mabe, Frigidaire, Electrolux, General Electric, Haceb y KitchenAid: qué significan y cuándo llamar al técnico.",
   "Fallas y códigos de error por marca", "Encuentra la página de tu marca para ver sus fallas, códigos de error, garantía y cuánto demora una reparación.", "Quito · fallas y códigos",
   sec("Elige tu marca", "<p>Cada marca tiene sus propias páginas de fallas y códigos de error, con pasos para revisar antes de llamar.</p>" + _hub())
   + sec("Si el equipo muestra un código", "<p>Anota el código tal como aparece en la pantalla, la marca y el modelo, y envíanoslos por WhatsApp. Si el código se repite después de reiniciar el equipo, es mejor pedir una revisión.</p>" + CTA, alt=True)
   + sec("Guías para revisar antes de llamar", ulinks([(g[0], g[1]) for g in GUIAS])))
FAQ_P = FAQ_GEN + [
    ("¿Atienden fuera de Quito?", "Atendemos las zonas y los valles de la lista de zonas. Para otro lugar, escríbenos por WhatsApp y te confirmamos si podemos llegar."),
    ("¿Cuánto demora la visita?", "Coordinamos por WhatsApp el día y la franja según tu zona; te confirmamos la disponibilidad al escribirnos."),
    ("¿Qué equipos reparan?", "Refrigeradoras, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas, según la marca."),
    ("¿Cómo sé el modelo de mi equipo?", "Está en una etiqueta: en la refrigeradora suele estar en el borde interior de la puerta; en la lavadora, en la parte trasera. Una foto por WhatsApp basta."),
    ("¿Reparan con piezas de otras marcas?", "El técnico te explica en el diagnóstico qué pieza necesita tu equipo y su disponibilidad antes de que apruebes la reparación."),
    ("¿Puedo pedir el servicio por teléfono?", f"Sí, por WhatsApp o llamando al {TEL}."),
]
pg("/preguntas-frecuentes/", "Preguntas frecuentes del servicio técnico en Quito", "Respuestas a las preguntas más comunes sobre el servicio técnico a domicilio en Quito: marcas, zonas, valores, garantía y cómo pedir una visita.",
   "Preguntas frecuentes: servicio técnico en Quito", "Lo que más nos preguntan antes de pedir una visita.", "Quito · preguntas",
   sec("Preguntas frecuentes", faq_html(FAQ_P)) + sec("Guías", ulinks([(g[0], g[1]) for g in GUIAS]), alt=True), FAQ_P)

# ═══════════════════════════ enlaces desde las páginas de cada marca hacia el sitio multimarca ═══════════════════════════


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
        mm = re.search(r'<meta %s content="(Quiénes somos: servicio técnico de equipos [^"]*a domicilio en Quito\.)"' % re.escape(k), t)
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
    # datos para Google de las páginas de marca: solo la marca de la página (sin la lista de las otras marcas)
    rel = f.relative_to(OUT).parts
    own = rel[0] if rel and rel[0] in BL else ("samsung" if len(rel) == 1 else None)
    if own:
        otras = {f"Servicio técnico {BN[x]}" for x in BL if x != own}

        def _ld(mm):
            try:
                j = json.loads(mm.group(1))
            except Exception:
                return mm.group(0)

            def limpia(o):
                if isinstance(o, dict):
                    for k, v in list(o.items()):
                        if k == "knowsAbout" and isinstance(v, list):
                            o[k] = [x for x in v if x not in otras]
                        else:
                            limpia(v)
                elif isinstance(o, list):
                    for v in o:
                        limpia(v)
            limpia(j)
            return '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + "</script>"
        t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _ld, t, flags=re.S)
    if t != o:
        escribir(f, t)
print(f"ajustes: títulos acortados {n_t} · descripciones ampliadas {n_d} · fotos repetidas quitadas {n_i}")

# ═══════════════════════════ búsquedas por marca: /<marca>/busquedas/ (solo esa marca) ═══════════════════════════
_EQS = {"refrigeradoras": ("refrigeradoras", "refrigeradora"), "lavadoras": ("lavadoras", "lavadora"), "secadoras": ("secadoras", "secadora"),
        "aires-acondicionados": ("aires acondicionados", "aire acondicionado"), "cocinas-y-hornos": ("cocinas y hornos", "cocina"),
        "lavavajillas": ("lavavajillas", "lavavajillas"), "microondas": ("microondas", "microondas"), "centros-de-lavado": ("centros de lavado", "centro de lavado")}
_ZSET = {z[0]: z[1] for z in ZONAS}

def _busquedas_marca(b):
    N = BN[b]; D = OUT / b; base = f"/{b}/"; home = BU(b)
    plantilla = D / "cobertura" / "index.html"
    if not plantilla.exists(): return
    t = leer(plantilla)
    nombres = {p.name for p in D.iterdir() if p.is_dir()}
    ex = lambda slug: slug in nombres                                           # noqa: E731
    pill = lambda txt, slug: f'<a class="pill" href="{base}{slug}/">{esc(txt)}</a>'   # noqa: E731
    # 1) lo que más se busca (solo páginas que existen en esta marca)
    gen = [(f"servicio técnico {N} Quito", None), (f"técnico {N} a domicilio en Quito", None), (f"reparación de electrodomésticos {N} en Quito", None)]
    ps = [f'<a class="pill" href="{home}">{esc(x)}</a>' for x, _ in gen]
    for txt, sl in [(f"servicio técnico {N} cerca de mí", "centro-de-servicio-cerca-de-mi"), (f"teléfono servicio técnico {N} Quito", "telefono-servicio-tecnico"),
                    (f"cuánto cuesta reparar un equipo {N} en Quito", "cuanto-cuesta-la-reparacion"), (f"cuánto demora una reparación {N}", "cuanto-demora-una-reparacion"),
                    (f"garantía {N} en Quito", "garantia"), (f"repuestos {N} Quito", "repuestos"), (f"cobertura servicio técnico {N} en Quito", "cobertura"),
                    (f"códigos de error {N}", "codigos-de-error"), (f"diagnóstico por síntoma {N}", "diagnostico-por-sintoma")]:
        if ex(sl): ps.append(pill(txt, sl))
    cuerpo = sec(f"Lo que más se busca de {N} en Quito", f'<p>Así buscan los clientes de {esc(N)} en Quito. Toca la búsqueda que más se parece a la tuya y entras directo a esa página.</p><div class="pills">{"".join(ps)}</div>')
    # 2) por equipo
    eqs = [k for k in _EQS if ex(f"reparacion-{k}")]
    bl = ""
    for k in eqs:
        pl, sg = _EQS[k]
        bl += f'<h3 style="margin:22px 0 10px">{esc(pl.capitalize())} {esc(N)}</h3><div class="pills">' + "".join(pill(x, f"reparacion-{k}") for x in (
            f"reparación de {pl} {N} en Quito", f"técnico de {sg} {N} en Quito", f"arreglar {sg} {N} Quito", f"{sg} {N} a domicilio")) + "</div>"
    if bl: cuerpo += sec(f"Búsquedas por equipo {N}", bl, alt=True)
    # 3) por zona
    zs = [z for z in _ZSET if ex(f"servicio-tecnico-{z}")]
    if zs: cuerpo += sec(f"Servicio técnico {N} por zona de Quito", '<div class="pills">' + "".join(pill(f"servicio técnico {N} en {_ZSET[z]}", f"servicio-tecnico-{z}") for z in zs) + "</div>")
    # 4) equipo x zona
    ez = ""
    for k in eqs:
        pl, sg = _EQS[k]
        pz = [z for z in _ZSET if ex(f"reparacion-{k}-{z}")]
        if pz: ez += f'<details><summary>{esc(pl.capitalize())} {esc(N)} por zona ({len(pz)})</summary><div class="pills">' + "".join(pill(f"{pl} {N} en {_ZSET[z]}", f"reparacion-{k}-{z}") for z in pz) + "</div></details>"
    if ez: cuerpo += sec(f"{N}: equipo y zona", ez, alt=True)
    # 5) fallas de esta marca (títulos de sus propias páginas)
    fl = []
    for sl in sorted(n for n in nombres if n.startswith("falla-")):
        mh = re.search(r"<h1>(.*?)</h1>", leer(D / sl / "index.html"), re.S)
        if mh: fl.append(pill(re.sub(r"<[^>]+>", "", mh.group(1)).strip(), sl))
    if fl: cuerpo += sec(f"Fallas de equipos {N} que más se buscan", f'<div class="pills">{"".join(fl[:24])}</div>')
    # 6) preguntas
    faqs = [(f"¿Cómo encuentro el servicio técnico {N} en mi zona de Quito?", f"Elige tu zona en esta página o escríbenos tu dirección por WhatsApp. Te confirmamos si llegamos a tu barrio con equipos {N}."),
            (f"¿Qué datos necesito para pedir una visita de {N}?", f"El tipo de equipo, el modelo (está en la etiqueta del equipo), lo que hace o el código que muestra, y tu zona de Quito."),
            (f"¿Atienden todos los equipos {N}?", f"Atendemos los equipos {N} de las categorías que ves en esta página. Si dudas, escríbenos el modelo y te decimos si podemos revisarlo.")]
    cuerpo += sec("Preguntas frecuentes", faq_html(faqs), alt=True)
    # plantilla: cabecera, hero, migas, datos para Google
    ti = f"Búsquedas de servicio técnico {N} en Quito"
    de = f"Lo que más buscan los clientes de {N} en Quito: técnico a domicilio, reparación por equipo, fallas y zonas. Entra directo a la página que necesitas."
    ant = {"ti": re.search(r"<title>(.*?)</title>", t).group(1), "de": re.search(r'<meta name="description" content="([^"]*)"', t).group(1)}
    cab, resto = t.split("</head>", 1)
    cab = cab.replace(ant["ti"], esc(ti)).replace(ant["de"], esc(de)).replace(f"{DOM}{base}cobertura/", f"{DOM}{base}busquedas/")
    m = re.search(r'(<main id="contenido">)(<section class="hero".*?</section>)<div class="w bc">.*?</div>(.*)<!--/cierre--></main>', resto, re.S)
    if not m: return
    hero_n = re.sub(r'<span class="bd">[^<]*</span>', f'<span class="bd">{esc(N)} · Búsquedas</span>', m.group(2), count=1)
    hero_n = re.sub(r"<h1>[^<]*</h1><p>[^<]*</p>", f"<h1>Búsquedas de servicio técnico {esc(N)} en Quito</h1><p>Encuentra rápido la página de tu equipo {esc(N)} o de tu zona de Quito.</p>", hero_n, count=1)
    mig = f'<div class="w bc"><a href="{home}">Servicio Técnico {esc(N)} en Quito</a> › Búsquedas</div>'
    resto = resto.replace(m.group(0), m.group(1) + hero_n + mig + cuerpo + "<!--/cierre--></main>")
    def _ld(mm):
        j = json.loads(mm.group(1)); g = j.get("@graph", [j])
        for n in g:
            if n.get("@type") == "WebPage": n.update({"@id": f"{DOM}{base}busquedas/#pagina", "url": f"{DOM}{base}busquedas/", "name": ti, "description": de})
            elif n.get("@type") == "BreadcrumbList":
                n["itemListElement"] = [{"@type": "ListItem", "position": 1, "name": f"Servicio Técnico {N} en Quito", "item": DOM + home},
                                        {"@type": "ListItem", "position": 2, "name": "Búsquedas", "item": f"{DOM}{base}busquedas/"}]
            elif n.get("@type") == "FAQPage":
                n["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
        return '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False) + "</script>"
    out = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _ld, cab + "</head>" + resto, flags=re.S)
    escribir(D / "busquedas" / "index.html", out)
    # enlace desde la portada y la cobertura de la propia marca, y mapa del sitio de la marca
    for pth in (D / "index.html" if b != "samsung" else OUT / "index.html", D / "cobertura" / "index.html"):
        h = leer(pth); a = f"<h2>Búsquedas relacionadas con {N} en Quito</h2>"
        if a in h and f'href="{base}busquedas/"' not in h:
            escribir(pth, h.replace(a, a + f'<a class="pill" href="{base}busquedas/">todas las búsquedas de {esc(N)} en Quito</a>', 1))
    sm = OUT / f"sitemap-{b}.xml"
    if sm.exists():
        x = leer(sm)
        if f"{base}busquedas/" not in x:
            escribir(sm, x.replace("</urlset>", f"<url><loc>{DOM}{base}busquedas/</loc><lastmod>{HOY}</lastmod><priority>0.7</priority></url></urlset>"))

for _b in BL: _busquedas_marca(_b)
print("búsquedas por marca:", sum((OUT / b / "busquedas" / "index.html").exists() for b in BL), "páginas")

# ═══════════════════════════ tarjetas de equipo: iconos en vez de letras, fondo limpio y fotos de producto más nítidas ═══════════════════════════
from PIL import ImageFilter as _IF   # noqa: E402

_SV = 'fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
ICONOS = {
    "refrigeradoras": '<rect x="26" y="8" width="44" height="80" rx="6"/><path d="M26 38h44M34 18v14M34 46v18"/>',
    "lavadoras": '<rect x="18" y="8" width="60" height="80" rx="6"/><path d="M18 26h60"/><circle cx="30" cy="17" r="2.5"/><circle cx="48" cy="58" r="19"/><circle cx="48" cy="58" r="11"/>',
    "secadoras": '<rect x="18" y="8" width="60" height="80" rx="6"/><path d="M18 26h60"/><circle cx="30" cy="17" r="2.5"/><circle cx="48" cy="58" r="19"/><path d="M38 58q5-7 10 0t10 0"/>',
    "centros-de-lavado": '<rect x="26" y="6" width="44" height="84" rx="5"/><path d="M26 48h44"/><circle cx="48" cy="27" r="11"/><circle cx="48" cy="69" r="13"/>',
    "aires-acondicionados": '<rect x="8" y="22" width="80" height="30" rx="7"/><path d="M16 44h64M28 64q-4 7 0 14M48 64q-4 7 0 14M68 64q-4 7 0 14"/>',
    "cocinas-y-hornos": '<rect x="16" y="10" width="64" height="76" rx="5"/><path d="M16 42h64"/><circle cx="36" cy="26" r="7"/><circle cx="60" cy="26" r="7"/><rect x="26" y="52" width="44" height="26" rx="3"/>',
    "lavavajillas": '<rect x="16" y="8" width="64" height="80" rx="5"/><path d="M16 24h64M28 44h40M28 58h40M28 72h40"/><circle cx="28" cy="16" r="2.5"/><circle cx="68" cy="16" r="2.5"/>',
    "microondas": '<rect x="8" y="24" width="80" height="48" rx="5"/><rect x="16" y="32" width="46" height="32" rx="3"/><path d="M69 28v40"/><circle cx="79" cy="40" r="3.5"/><circle cx="79" cy="56" r="3.5"/>',
    "batidoras": '<rect x="22" y="74" width="52" height="10" rx="3"/><path d="M64 74V42q0-14-14-14"/><rect x="16" y="18" width="46" height="16" rx="6"/><path d="M26 58h28q0 16-14 16t-14-16z"/><path d="M38 34v14"/>',
}
CSS_TILES = (".tile .ti-img{background:#fff!important}.tile .ti-img:has(svg){background:linear-gradient(160deg,#fff,var(--soft))!important}"
             ".tile .ti-img:has(svg){display:grid!important;place-items:center}.tile .ti-img svg{width:112px;height:112px;color:var(--c);display:block}.tile:hover .ti-img svg{transform:scale(1.06);transition:transform .2s}")
_css = OUT / "assets" / "site.css"
if _css.exists() and ".ti-img svg" not in leer(_css):
    escribir(_css, leer(_css) + "\n" + CSS_TILES)
TILE = re.compile(r'(<a class="tile[^"]*" href="[^"]*?reparacion-([a-z-]+)/">)<span class="ti-img">[A-Z]</span>')
n_ic = 0
for f in OUT.rglob("index.html"):
    rel = f.relative_to(OUT).parts
    if not (len(rel) == 1 or rel[0] in BL):
        continue
    t = o = leer(f)
    if 'class="tile' not in t:
        continue

    def _ic(mm):
        global n_ic
        k = mm.group(2)
        if k not in ICONOS:
            return mm.group(0)
        n_ic += 1
        return mm.group(1) + f'<span class="ti-img"><svg viewBox="0 0 96 96" aria-hidden="true" {_SV}>{ICONOS[k]}</svg></span>'
    t = TILE.sub(_ic, t)
    t = t.replace("producto-refrigeradora-ge-profile-acero-combo", "producto-refrigeradora-ge-side-by-side-inox")
    if t != o:
        escribir(f, t)
print("tarjetas de equipo con icono en vez de letra:", n_ic)

# fotos de producto: el doble de tamaño con nitidez suave (mismos nombres de archivo)
_prod = {}
for p in sorted((OUT / "img").glob("*/producto-*.webp")):
    if p.name.endswith("-w640.webp"):
        continue
    im = _PI.open(p).convert("RGB")
    if im.width < 1000:
        im = im.resize((im.width * 2, im.height * 2), _PI.LANCZOS).filter(_IF.UnsharpMask(radius=1.2, percent=70, threshold=3))
        im.save(p, "WEBP", quality=90, method=6)
    _prod[f"/img/{p.parent.name}/{p.name}"] = im.size
_IMGP = re.compile(r'(<img\b[^>]*\bsrc=")(/img/[^"]+/producto-[^"]+\.webp)("[^>]*?)\bwidth="\d+" height="\d+"')
for f in OUT.rglob("index.html"):
    t = o = leer(f)
    if "/producto-" not in t:
        continue
    t = _IMGP.sub(lambda mm: f'{mm.group(1)}{mm.group(2)}{mm.group(3)}width="{_prod[mm.group(2)][0]}" height="{_prod[mm.group(2)][1]}"' if mm.group(2) in _prod else mm.group(0), t)
    if t != o:
        escribir(f, t)
print("fotos de producto afinadas:", len(_prod))

# ═══════════════════════════ sitemap, robots, llms.txt, IndexNow ═══════════════════════════
urls = [("/", "1.0")] + paginas_nuevas
escribir(OUT / "sitemap-principal.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
         + "".join(f"<url><loc>{DOM}{u}</loc><lastmod>{HOY}</lastmod><priority>{p}</priority></url>" for u, p in urls) + "</urlset>")
sm = leer(OUT / "sitemap.xml")
if "sitemap-principal.xml" not in sm:
    sm = sm.replace("</sitemapindex>", f"<sitemap><loc>{DOM}/sitemap-principal.xml</loc><lastmod>{HOY}</lastmod></sitemap></sitemapindex>")
    escribir(OUT / "sitemap.xml", sm)
escribir(OUT / "robots.txt", f"User-agent: *\nAllow: /\nContent-Signal: search=yes, ai-input=yes, ai-train=no\n\nSitemap: {DOM}/sitemap.xml\n")
L = [f"# {NOMBRE}", f"> Servicio técnico a domicilio en Quito, Ecuador, de todas las marcas. WhatsApp {TEL}.", "", "## Equipos"]
L += [f"- [Reparación de {e['n']} en Quito]({DOM}{R_EQ(e)})" for e in EQ]
L += ["", "## Marcas"] + [f"- [Servicio técnico {BN[b]} en Quito]({DOM}/{b}/)" for b in BL]
L += ["", "## Zonas", f"- [Todas las zonas de Quito]({DOM}/zonas/)"] + [f"- [{z[1]}]({DOM}{R_ZN(z[0])})" for z in ZONAS]
L += ["", "## Información", f"- [Contacto]({DOM}/contacto/)", f"- [Quiénes somos]({DOM}/quienes-somos/)", f"- [Búsquedas populares]({DOM}/busquedas/)", f"- [Guías]({DOM}/guias/)", f"- [Fallas y códigos de error]({DOM}/fallas-y-codigos-de-error/)", f"- [Preguntas frecuentes]({DOM}/preguntas-frecuentes/)"]
escribir(OUT / "llms.txt", "\n".join(L) + "\n")
ex = [q.stem for q in OUT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", q.stem)]
key = ex[0] if ex else secrets.token_hex(16)
escribir(OUT / f"{key}.txt", key)
print(f"{len(BL)} marcas · {len(EQ)} equipos · {len(ZONAS)} zonas · páginas multimarca nuevas {len(paginas_nuevas) + 1}")
