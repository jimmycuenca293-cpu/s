# -*- coding: utf-8 -*-
"""Samsung Santiago: sitio "listo para agentes" (asistentes de IA y navegadores con IA).

Qué agrega, sobre el sitio ya construido:
  1. robots.txt con Content-Signal (search=yes, ai-input=yes, ai-train=no).
  2. Nodo LocalBusiness + Organization (un solo nodo, el #negocio de siempre) con logo, contactPoint, zona y sameAs.
  3. sameAs: solo perfiles REALES (el enlace de WhatsApp del negocio y los que se pasen por argumento). No se inventa nada.
  4. Página /samsung/contacto/ y enlaces a Quiénes somos, Contacto, Términos y Privacidad en el pie y en el menú.
  5. Una versión Markdown (index.md) de cada página, servida cuando el agente pide Accept: text/markdown (.htaccess).
  6. Cabecera Link (RFC 8288) hacia llms.txt, sitemap y tarjeta MCP, más <link rel=alternate> en cada página.
  7. WebMCP: /assets/webmcp.js registra 3 herramientas de solo lectura con navigator.modelContext.
  8. Tarjeta MCP en /.well-known/mcp/server-card.json y un servidor MCP real (PHP, sin estado, solo lectura) en /mcp/.

Uso: python3 cst_agentes_scl.py <carpeta_salida> <dominio> <whatsapp_solo_digitos> [sameAs_separados_por_coma]
No lee nada que venga de internet; los datos salen de la carpeta ya construida."""
import html as H
import json
import pathlib
import re
import sys
import unicodedata
import urllib.parse
from html.parser import HTMLParser

OUT = pathlib.Path(sys.argv[1])
DOM = sys.argv[2].rstrip("/")
WA = re.sub(r"\D", "", sys.argv[3])
SAME_EXTRA = [u.strip() for u in (sys.argv[4] if len(sys.argv) > 4 else "").split(",") if u.strip().startswith("https://")]
TEL = "+" + WA
TEL_BONITO = f"+{WA[:2]} {WA[2]} {WA[3:7]} {WA[7:]}"
NOMBRE = "Servicio Técnico Samsung Santiago"
W = OUT / "samsung"
SAMEAS = [f"https://wa.me/{WA}"] + SAME_EXTRA
SIGNAL = "search=yes, ai-input=yes, ai-train=no"
ver = "1.0.0"


def leer(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


def escribir(p, t):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(t, encoding="utf-8")


def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


# ───────────────────────── datos que salen del propio sitio ─────────────────────────
EQUIPOS = [("Refrigeradores", "reparacion-refrigeradores"), ("Lavadoras", "reparacion-lavadoras"),
           ("Secadoras", "reparacion-secadoras"), ("Aires acondicionados", "reparacion-aires-acondicionados"),
           ("Cocinas y hornos", "reparacion-cocinas-y-hornos"), ("Lavavajillas", "reparacion-lavavajillas"),
           ("Microondas", "reparacion-microondas")]
PAGINAS = [("Fallas frecuentes", "fallas"), ("Códigos de error", "codigos-de-error"), ("Garantía", "garantia"),
           ("Cuánto cuesta la reparación", "cuanto-cuesta-la-reparacion"), ("Cuánto demora una reparación", "cuanto-demora-una-reparacion"),
           ("Diagnóstico por síntoma", "diagnostico-por-sintoma"), ("Cobertura y zonas", "cobertura"),
           ("Reparación a domicilio", "reparacion-a-domicilio"), ("Teléfono y WhatsApp", "telefono-servicio-tecnico"),
           ("Quiénes somos", "quienes-somos"), ("Contacto", "contacto"), ("Blog de consejos", "guias")]
for _, s in EQUIPOS:
    assert (W / s / "index.html").exists(), s


def h1_de(p):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", leer(p), re.S)
    return H.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""


COMUNAS = []
for d in sorted(W.glob("servicio-tecnico-*")):
    if not (d / "index.html").exists():
        continue
    nombre = re.sub(r"^Servicio t[ée]cnico Samsung (en )?", "", h1_de(d / "index.html"), flags=re.I).strip() or d.name
    COMUNAS.append((nombre, d.name))
assert len(COMUNAS) >= 40, len(COMUNAS)

# ───────────────────────── 0. <main id="contenido"> en las páginas que no lo tienen ─────────────────────────
# Las páginas de búsquedas y guías no envolvían su contenido en <main>: el enlace "Saltar al contenido" no llevaba a ningún lado
# y los lectores y agentes no distinguían el contenido del menú. Se envuelve desde el final del menú hasta el bloque de búsquedas/pie.
n_main = 0
for f in sorted(OUT.rglob("index.html")):
    t = leer(f)
    if "<main" in t or "</nav>" not in t:
        continue
    cab, resto = t.split("</head>", 1)
    i = resto.index("</nav>") + len("</nav>")
    cortes = [resto.find(x, i) for x in ('<section class="s alt" id="busquedas-populares"', "<footer")]
    cortes = [c for c in cortes if c > -1]
    if not cortes:
        continue
    j = min(cortes)
    escribir(f, cab + "</head>" + resto[:i] + '<main id="contenido">' + resto[i:j] + "</main>" + resto[j:])
    n_main += 1
print("páginas con <main> agregado:", n_main)

# ───────────────────────── 1. robots.txt ─────────────────────────
escribir(OUT / "robots.txt", f"User-agent: *\nAllow: /\nContent-Signal: {SIGNAL}\n\nSitemap: {DOM}/sitemap.xml\n")

# ───────────────────────── logo propio (monograma de texto, sin logos de terceros) ─────────────────────────
escribir(OUT / "img" / "logo-servicio-tecnico-santiago.svg",
         '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" '
         'aria-label="Servicio Técnico Samsung Santiago"><rect width="512" height="512" rx="72" fill="#1428a0"/>'
         '<g fill="#fff" font-family="Arial,Helvetica,sans-serif" text-anchor="middle">'
         '<text x="256" y="196" font-size="64" font-weight="700">Servicio</text>'
         '<text x="256" y="268" font-size="64" font-weight="700">técnico</text>'
         '<text x="256" y="352" font-size="58" font-weight="400">Samsung</text>'
         '<text x="256" y="420" font-size="58" font-weight="400">Santiago</text></g></svg>')

# ───────────────────────── 2 y 3. LocalBusiness + Organization + sameAs ─────────────────────────
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
NEG_ID = f"{DOM}/#negocio"


def mejorar_negocio(m):
    try:
        j = json.loads(m.group(2))
    except ValueError:
        return m.group(0)
    nodos = j.get("@graph", [j])
    cambio = False
    for x in nodos:
        if x.get("@id") != NEG_ID:
            continue
        x["@type"] = ["ProfessionalService", "LocalBusiness", "Organization"]
        x["legalName"] = NOMBRE
        x["logo"] = {"@type": "ImageObject", "url": f"{DOM}/img/logo-servicio-tecnico-santiago.svg", "width": 512, "height": 512}
        x["image"] = f"{DOM}/img/samsung/tecnico-samsung-atendiendo-en-recepcion.webp"
        x["address"] = {"@type": "PostalAddress", "addressLocality": "Santiago", "addressRegion": "Región Metropolitana de Santiago", "addressCountry": "CL"}
        x["contactPoint"] = [{"@type": "ContactPoint", "contactType": "customer service", "telephone": TEL, "areaServed": "CL",
                              "availableLanguage": ["es"], "url": f"{DOM}/samsung/contacto/"}]
        x["sameAs"] = SAMEAS
        x["slogan"] = "Servicio técnico Samsung a domicilio en Santiago"
        area = x.get("areaServed") or []
        if isinstance(area, dict):
            area = [area]
        if not any(a.get("name", "").startswith("Región Metropolitana") for a in area):
            area.insert(0, {"@type": "AdministrativeArea", "name": "Región Metropolitana de Santiago"})
        x["areaServed"] = area
        cambio = True
    return m.group(1) + json.dumps(j, ensure_ascii=False) + m.group(3) if cambio else m.group(0)


# ───────────────────────── 4. página de contacto ─────────────────────────
q = leer(W / "quienes-somos" / "index.html")
cab, resto = q.split("</head>", 1)
i, j = resto.index("<main"), resto.index("</main>") + len("</main>")
antes, despues = resto[:i], resto[j:]
hero_img = re.search(r"<img[^>]*tecnico-samsung-atendiendo-en-recepcion[^>]*>", leer(OUT / "index.html"))
assert hero_img, "no encuentro la foto de recepción en la portada"
img = re.sub(r' fetchpriority="high"', "", hero_img.group(0))
wa_txt = "Hola, necesito servicio técnico Samsung en Santiago"
wa = f"https://wa.me/{WA}?text=" + urllib.parse.quote(wa_txt)
T_CONT = "Contacto | Servicio técnico Samsung Santiago"
D_CONT = ("Contacto del servicio técnico Samsung en Santiago: escríbenos por WhatsApp o llama al "
          f"{TEL_BONITO}. Visita a domicilio en las 52 comunas de la Región Metropolitana.")
cab = cab.replace("Quiénes somos | Servicio técnico Samsung Santiago", T_CONT)
cab = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + D_CONT + m.group(2), cab, count=1)
for k in ("og:description", "twitter:description"):
    cab = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % k, lambda m: m.group(1) + D_CONT + m.group(2), cab, count=1)
cab = cab.replace("/samsung/quienes-somos/", "/samsung/contacto/").replace("Quiénes somos", "Contacto")
cab = re.sub(r'<meta name="robots" content="noindex,follow">', "", cab)
cab = cab.replace('"@type": "WebPage"', '"@type": ["WebPage", "ContactPage"]')
SEC = ("".join(f'<li><a href="/samsung/{s}/">{e}</a></li>' for e, s in EQUIPOS))
main = (
    '<main id="contenido"><section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">Samsung · Contacto</span>'
    '<h1>Contacto: servicio técnico Samsung en Santiago</h1>'
    '<p>Escríbenos por WhatsApp o llámanos para coordinar la visita a domicilio de tu equipo Samsung en la Región Metropolitana.</p>'
    f'<p><a class="btn" href="{wa}" target="_blank" rel="noopener">Escribir por WhatsApp</a> '
    f'<a class="btn o" href="tel:{TEL}">Llamar {TEL_BONITO}</a></p></div>{img}</div></section>'
    '<div class="w bc"><a href="/">Servicio Técnico Samsung en Santiago</a> › Contacto</div>'
    '<section class="s"><div class="w"><h2>Cómo contactarnos</h2>'
    f'<p>Atendemos por <strong>WhatsApp</strong> y por <strong>teléfono</strong>: <a href="tel:{TEL}">{TEL_BONITO}</a>. '
    'Te respondemos por ahí y te indicamos el día y la franja de la visita. El horario de atención se confirma por WhatsApp al escribirnos.</p>'
    '<p>Por ahora no usamos formulario ni correo para pedir visitas: WhatsApp es el canal más rápido porque puedes enviar fotos del equipo y de la etiqueta.</p></div></section>'
    '<section class="s alt"><div class="w"><h2>Qué enviar para agilizar tu visita</h2><ul>'
    '<li><strong>Equipo y modelo:</strong> la etiqueta con el modelo suele estar en el borde interior de la puerta o en la parte trasera.</li>'
    '<li><strong>La falla:</strong> qué hace o deja de hacer el equipo, y desde cuándo.</li>'
    '<li><strong>Código de error:</strong> si la pantalla muestra uno, una foto ayuda al diagnóstico.</li>'
    '<li><strong>Tu comuna:</strong> para confirmar la cobertura y coordinar la visita.</li></ul></div></section>'
    '<section class="s"><div class="w"><h2>Cómo es la visita</h2><ol>'
    '<li>Nos escribes y coordinamos el día y la franja.</li><li>El técnico llega a tu domicilio y revisa el equipo contigo presente.</li>'
    '<li>Te explica la falla y te entrega el valor por escrito antes de reparar.</li><li>Solo reparamos si tú lo apruebas.</li></ol></div></section>'
    '<section class="s alt"><div class="w"><h2>Equipos y zonas que atendemos</h2>'
    f'<p>Reparamos equipos Samsung a domicilio en la Región Metropolitana:</p><ul>{SEC}</ul>'
    '<p>Revisa las comunas en <a href="/samsung/cobertura/">cobertura y zonas</a> o en la página de la '
    '<a href="/samsung/region-metropolitana/">Región Metropolitana</a>.</p></div></section>'
    '<section class="s"><div class="w"><h2>Más información</h2><ul>'
    '<li><a href="/samsung/quienes-somos/">Conoce quiénes somos y cómo trabajamos</a></li><li><a href="/samsung/garantia/">Garantía</a></li>'
    '<li><a href="/samsung/terminos-y-condiciones/">Términos y condiciones</a></li>'
    '<li><a href="/samsung/politica-de-privacidad/">Política de privacidad</a></li></ul></div></section></main>')
escribir(W / "contacto" / "index.html", cab + "</head>" + antes + main + despues)

# ───────────────────────── páginas: enlaces, JSON-LD, <link> y script ─────────────────────────
paginas = sorted(OUT.rglob("index.html"))
n_ld = 0
for f in paginas:
    t = o = leer(f)
    rel = "/" + f.parent.relative_to(OUT).as_posix() + "/" if f.parent != OUT else "/"
    rel = rel.replace("//", "/")
    t = LD.sub(mejorar_negocio, t)
    if f.parent == W / "quienes-somos":
        t = t.replace('"@type": "WebPage"', '"@type": ["WebPage", "AboutPage"]')
    t = t.replace('<li><a href="/samsung/quienes-somos/">Quiénes somos</a></li>',
                  '<li><a href="/samsung/quienes-somos/" rel="about">Quiénes somos</a></li><li><a href="/samsung/contacto/">Contacto</a></li>')
    t = t.replace('<li><a href="/samsung/politica-de-privacidad/">', '<li><a href="/samsung/politica-de-privacidad/" rel="privacy-policy">')
    t = t.replace('<li><a href="/samsung/terminos-y-condiciones/">', '<li><a href="/samsung/terminos-y-condiciones/" rel="terms-of-service">')
    t = t.replace('<a href="/samsung/telefono-servicio-tecnico/">Teléfono</a>',
                  '<a href="/samsung/telefono-servicio-tecnico/">Teléfono</a><a href="/samsung/contacto/">Contacto</a>', 1)
    extra = (f'<link rel="alternate" type="text/markdown" href="{rel}index.md" title="Versión en Markdown">'
             '<link rel="describedby" type="text/plain" href="/llms.txt">'
             '<script src="/assets/webmcp.js" defer></script>')
    if "/assets/webmcp.js" not in t:
        t = t.replace("</head>", extra + "</head>", 1)
    if t != o:
        escribir(f, t)
        n_ld += 1

# ───────────────────────── 5. versión Markdown de cada página ─────────────────────────
class MD(HTMLParser):
    SALTAR = {"script", "style", "svg", "noscript", "button", "template", "iframe", "form", "select", "option"}

    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base, self.out, self.skip, self.href, self.ol = base, [], 0, [], []
        self.celdas, self.filas, self.en_tabla, self.cab = [], [], False, False

    def abs(self, u):
        if u.startswith("//"):
            return "https:" + u
        if u.startswith("/"):
            return DOM + u
        if u.startswith(("http://", "https://", "tel:", "mailto:")):
            return u
        if u.startswith("#"):
            return self.base + u
        return self.base.rsplit("/", 1)[0] + "/" + u

    def w(self, s):
        self.out.append(s)

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag in self.SALTAR:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.w("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "p" or tag == "section" or tag == "figure":
            self.w("\n\n")
        elif tag == "br":
            self.w("\n")
        elif tag in ("ul", "ol"):
            self.ol.append([tag, 0])
            self.w("\n")
        elif tag == "li":
            if self.ol and self.ol[-1][0] == "ol":
                self.ol[-1][1] += 1
                self.w("\n" + "  " * max(len(self.ol) - 1, 0) + f"{self.ol[-1][1]}. ")
            else:
                self.w("\n" + "  " * max(len(self.ol) - 1, 0) + "- ")
        elif tag in ("strong", "b"):
            self.w("**")
        elif tag in ("em", "i"):
            self.w("*")
        elif tag == "a" and a.get("href"):
            self.href.append(self.abs(a["href"]))
            self.w("[")
        elif tag == "table":
            self.en_tabla, self.filas = True, []
        elif tag == "tr":
            self.celdas = []
        elif tag in ("td", "th"):
            self.cab = tag == "th"
            self.w("\x00")
        elif tag == "blockquote":
            self.w("\n\n> ")

    def handle_endtag(self, tag):
        if tag in self.SALTAR:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag in ("strong", "b"):
            self.w("**")
        elif tag in ("em", "i"):
            self.w("*")
        elif tag == "a" and self.href:
            self.w(f"]({self.href.pop()})")
        elif tag in ("ul", "ol"):
            if self.ol:
                self.ol.pop()
            self.w("\n")
        elif tag in ("td", "th"):
            self.w("\x01")
        elif tag == "tr":
            self.w("\x02")
        elif tag == "table":
            self.w("\x03")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6", "p", "section", "figure"):
            self.w("\n")

    def handle_data(self, d):
        if not self.skip:
            self.w(re.sub(r"\s+", " ", d))

    def texto(self):
        t = "".join(self.out)

        def tabla(m):
            filas = []
            for fila in re.findall(r"\x00(.*?)\x02", m.group(0), re.S):
                filas.append([re.sub(r"\s+", " ", c.replace("\x00", "")).strip().replace("|", "/") for c in fila.split("\x01")[:-1]][:12])
            filas = [r for r in filas if any(r)]
            if not filas:
                return ""
            n = max(len(r) for r in filas)
            filas = [r + [""] * (n - len(r)) for r in filas]
            L = ["| " + " | ".join(filas[0]) + " |", "|" + " --- |" * n] + ["| " + " | ".join(r) + " |" for r in filas[1:]]
            return "\n\n" + "\n".join(L) + "\n\n"
        t = re.sub(r"\x00.*?\x03", tabla, t, flags=re.S)
        t = re.sub(r"\x00|\x01|\x02|\x03", "", t)
        t = re.sub(r"[ \t]+\n", "\n", t)
        t = re.sub(r"\n{3,}", "\n\n", t)
        t = re.sub(r"\*\*\s*\*\*", "", t)
        return t.strip()


tot_html = tot_md = 0
n_md = 0
for f in paginas:
    t = leer(f)
    m = re.search(r"<main[^>]*>(.*?)</main>", t, re.S)
    if not m:
        continue
    rel = "/" + f.parent.relative_to(OUT).as_posix() + "/" if f.parent != OUT else "/"
    rel = rel.replace("//", "/")
    titulo = H.unescape(re.search(r"<title>(.*?)</title>", t, re.S).group(1))
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    p = MD(DOM + rel)
    p.feed(m.group(1))
    cuerpo = p.texto()
    md = (f"<!-- Versión Markdown de {DOM}{rel} -->\n\n> {H.unescape(desc.group(1)) if desc else titulo}\n\n{cuerpo}\n\n---\n"
          f"{NOMBRE}. Servicio a domicilio en la Región Metropolitana de Santiago, Chile.\n"
          f"WhatsApp: https://wa.me/{WA} · Teléfono: {TEL_BONITO} · Contacto: {DOM}/samsung/contacto/\n")
    escribir(f.parent / "index.md", md)
    tot_html += len(t.encode())
    tot_md += len(md.encode())
    n_md += 1

# ───────────────────────── 7 y 8. datos, WebMCP, servidor MCP y tarjeta ─────────────────────────
datos = {"nombre": NOMBRE, "telefono": TEL, "telefono_visible": TEL_BONITO, "whatsapp": WA, "dominio": DOM,
         "zona": "Región Metropolitana de Santiago, Chile (52 comunas)",
         "equipos": [{"nombre": e, "ruta": f"/samsung/{s}/"} for e, s in EQUIPOS],
         "comunas": [{"nombre": n, "ruta": f"/samsung/{s}/"} for n, s in COMUNAS],
         "paginas": [{"nombre": n, "ruta": f"/samsung/{s}/"} for n, s in PAGINAS]}
escribir(OUT / "mcp" / "datos.json", json.dumps(datos, ensure_ascii=False, separators=(",", ":")))

WEBMCP = r"""/* WebMCP: herramientas de solo lectura para agentes del navegador (navigator.modelContext).
   No envía datos a ningún sitio: arma enlaces que la persona decide abrir. */
(function () {
  "use strict";
  try {
    var mc = navigator.modelContext;
    if (!mc || window.__stsWebMCP) return;
    window.__stsWebMCP = true;
    var D = __DATOS__;
    function norm(s) { return String(s == null ? "" : s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/\s+/g, " ").trim(); }
    function limpia(s, n) { return String(s == null ? "" : s).replace(/[\u0000-\u001f\u007f]/g, " ").replace(/\s+/g, " ").trim().slice(0, n || 120); }
    function ok(obj) { return { content: [{ type: "text", text: typeof obj === "string" ? obj : JSON.stringify(obj, null, 2) }] }; }
    function abs(r) { return D.dominio + r; }
    var tools = [
      {
        name: "datos_de_contacto",
        description: "Devuelve el nombre, teléfono, WhatsApp y zona de atención del servicio técnico Samsung en Santiago de Chile.",
        inputSchema: { type: "object", properties: {}, additionalProperties: false },
        annotations: { readOnlyHint: true },
        execute: async function () {
          return ok({ nombre: D.nombre, telefono: D.telefono, whatsapp: "https://wa.me/" + D.whatsapp, zona: D.zona,
            contacto: abs("/samsung/contacto/"), horario: "No publicado: se confirma por WhatsApp al escribir." });
        }
      },
      {
        name: "buscar_pagina_del_sitio",
        description: "Busca en este sitio la página de un equipo Samsung (refrigerador, lavadora, secadora, aire acondicionado, cocina u horno, lavavajillas, microondas), de una comuna de Santiago o un tema (garantía, códigos de error, cobertura, costos). Devuelve hasta 5 enlaces.",
        inputSchema: { type: "object", properties: { consulta: { type: "string", description: "Equipo, comuna o tema. Ej: lavadora, Providencia, garantía", maxLength: 80 } }, required: ["consulta"], additionalProperties: false },
        annotations: { readOnlyHint: true },
        execute: async function (a) {
          var q = norm(limpia(a && a.consulta, 80));
          if (!q) return ok("Escribe un equipo, una comuna o un tema.");
          var lista = [].concat(D.equipos, D.comunas, D.paginas), r = [];
          lista.forEach(function (x) { var n = norm(x.nombre); if (n.indexOf(q) > -1 || q.indexOf(n) > -1) r.push({ nombre: x.nombre, url: abs(x.ruta) }); });
          if (!r.length) { q.split(" ").forEach(function (w) { if (w.length > 3) lista.forEach(function (x) { if (norm(x.nombre).indexOf(w) > -1 && !r.some(function (y) { return y.url === abs(x.ruta); })) r.push({ nombre: x.nombre, url: abs(x.ruta) }); }); }); }
          return ok(r.length ? r.slice(0, 5) : "Sin resultados. Prueba con el equipo (por ejemplo lavadora) o la comuna (por ejemplo Ñuñoa).");
        }
      },
      {
        name: "solicitar_visita_whatsapp",
        description: "Arma el mensaje y el enlace de WhatsApp para pedir una visita de servicio técnico Samsung a domicilio en Santiago. No envía nada: la persona debe abrir el enlace y confirmar el envío.",
        inputSchema: { type: "object", properties: {
          equipo: { type: "string", description: "Tipo de equipo", enum: D.equipos.map(function (e) { return e.nombre; }) },
          comuna: { type: "string", description: "Comuna donde está el equipo", maxLength: 60 },
          falla: { type: "string", description: "Qué le pasa al equipo", maxLength: 120 },
          modelo: { type: "string", description: "Modelo del equipo, si lo conoce", maxLength: 40 } }, required: ["equipo"], additionalProperties: false },
        annotations: { readOnlyHint: true },
        execute: async function (a) {
          a = a || {};
          var p = ["Hola, necesito servicio técnico Samsung en " + (limpia(a.comuna, 60) || "Santiago") + "."];
          if (a.equipo) p.push("Equipo: " + limpia(a.equipo, 40) + ".");
          if (a.falla) p.push("Falla: " + limpia(a.falla, 120) + ".");
          if (a.modelo) p.push("Modelo: " + limpia(a.modelo, 40) + ".");
          var msg = p.join(" ");
          return ok({ mensaje: msg, enlace_whatsapp: "https://wa.me/" + D.whatsapp + "?text=" + encodeURIComponent(msg),
            nota: "No se ha enviado nada. La persona debe abrir el enlace y pulsar enviar." });
        }
      }
    ];
    if (typeof mc.registerTool === "function") { tools.forEach(function (t) { try { mc.registerTool(t); } catch (e) { /* ya registrada */ } }); }
    else if (typeof mc.provideContext === "function") { mc.provideContext({ tools: tools }); }
  } catch (e) { /* un fallo aquí nunca debe romper la página */ }
})();
"""
chico = {"nombre": NOMBRE, "telefono": TEL, "whatsapp": WA, "dominio": DOM, "zona": datos["zona"], "equipos": datos["equipos"],
         "comunas": datos["comunas"], "paginas": datos["paginas"]}
escribir(OUT / "assets" / "webmcp.js", WEBMCP.replace("__DATOS__", json.dumps(chico, ensure_ascii=False, separators=(",", ":"))))

PHP = r"""<?php
// Servidor MCP (Model Context Protocol) de solo lectura, sin estado, sin base de datos y sin archivos de entrada.
// Transporte: HTTP, un POST con un mensaje JSON-RPC 2.0 -> una respuesta JSON. Datos: datos.json (estático, de este mismo directorio).
declare(strict_types=1);
header('X-Content-Type-Options: nosniff');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Accept, MCP-Protocol-Version, Mcp-Session-Id');
header('Cache-Control: no-store');
$metodo = $_SERVER['REQUEST_METHOD'] ?? 'GET';
if ($metodo === 'OPTIONS') { http_response_code(204); exit; }
function responde($d, int $c = 200): void { http_response_code($c); header('Content-Type: application/json; charset=utf-8'); echo json_encode($d, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES); exit; }
if ($metodo !== 'POST') { header('Allow: POST, OPTIONS'); responde(['error' => 'Usa POST con un mensaje JSON-RPC 2.0 (MCP). Tarjeta: /.well-known/mcp/server-card.json'], 405); }
$crudo = file_get_contents('php://input', false, null, 0, 20001);
if ($crudo === false || strlen($crudo) > 20000) responde(['jsonrpc' => '2.0', 'id' => null, 'error' => ['code' => -32600, 'message' => 'Mensaje demasiado grande']], 413);
$msg = json_decode($crudo, true, 8);
if (!is_array($msg)) responde(['jsonrpc' => '2.0', 'id' => null, 'error' => ['code' => -32700, 'message' => 'JSON inválido']], 400);
$D = json_decode((string)@file_get_contents(__DIR__ . '/datos.json'), true);
if (!is_array($D)) responde(['jsonrpc' => '2.0', 'id' => null, 'error' => ['code' => -32603, 'message' => 'Datos no disponibles']], 500);

function norm(string $s): string {
    $s = strtr($s, ['á'=>'a','é'=>'e','í'=>'i','ó'=>'o','ú'=>'u','ü'=>'u','ñ'=>'n','Á'=>'a','É'=>'e','Í'=>'i','Ó'=>'o','Ú'=>'u','Ü'=>'u','Ñ'=>'n']);
    return trim(preg_replace('/\s+/', ' ', strtolower($s)) ?? '');
}
function limpia($s, int $n = 120): string {
    if (!is_string($s)) return '';
    $s = preg_replace('/[\x00-\x1F\x7F]/u', ' ', $s);
    if ($s === null) return '';
    $s = trim(preg_replace('/\s+/', ' ', $s) ?? '');
    return function_exists('mb_substr') ? mb_substr($s, 0, $n, 'UTF-8') : substr($s, 0, $n);
}
function texto($v): array { return ['content' => [['type' => 'text', 'text' => is_string($v) ? $v : json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT)]], 'isError' => false]; }
$ABS = function (string $r) use ($D): string { return $D['dominio'] . $r; };
$nombresEquipo = array_map(function ($e) { return $e['nombre']; }, $D['equipos']);
$HERR = [
  ['name' => 'datos_de_contacto', 'title' => 'Datos de contacto', 'description' => 'Nombre, teléfono, WhatsApp y zona de atención del servicio técnico Samsung en Santiago de Chile.',
   'inputSchema' => ['type' => 'object', 'properties' => new stdClass(), 'additionalProperties' => false], 'annotations' => ['readOnlyHint' => true, 'idempotentHint' => true]],
  ['name' => 'buscar_pagina_del_sitio', 'title' => 'Buscar página del sitio', 'description' => 'Busca la página de un equipo Samsung, de una comuna de Santiago o de un tema (garantía, códigos de error, cobertura). Devuelve hasta 5 enlaces.',
   'inputSchema' => ['type' => 'object', 'properties' => ['consulta' => ['type' => 'string', 'maxLength' => 80, 'description' => 'Equipo, comuna o tema']], 'required' => ['consulta'], 'additionalProperties' => false], 'annotations' => ['readOnlyHint' => true, 'idempotentHint' => true]],
  ['name' => 'solicitar_visita_whatsapp', 'title' => 'Armar mensaje de WhatsApp para pedir visita', 'description' => 'Arma el mensaje y el enlace de WhatsApp para pedir una visita a domicilio. No envía nada: la persona debe abrir el enlace y confirmar.',
   'inputSchema' => ['type' => 'object', 'properties' => ['equipo' => ['type' => 'string', 'enum' => $nombresEquipo], 'comuna' => ['type' => 'string', 'maxLength' => 60], 'falla' => ['type' => 'string', 'maxLength' => 120], 'modelo' => ['type' => 'string', 'maxLength' => 40]], 'required' => ['equipo'], 'additionalProperties' => false], 'annotations' => ['readOnlyHint' => true, 'idempotentHint' => true]],
];
function llama(string $nombre, array $a, array $D, callable $ABS): ?array {
    if ($nombre === 'datos_de_contacto') {
        return texto(['nombre' => $D['nombre'], 'telefono' => $D['telefono'], 'whatsapp' => 'https://wa.me/' . $D['whatsapp'], 'zona' => $D['zona'], 'contacto' => $ABS('/samsung/contacto/'), 'horario' => 'No publicado: se confirma por WhatsApp al escribir.']);
    }
    if ($nombre === 'buscar_pagina_del_sitio') {
        $q = norm(limpia($a['consulta'] ?? '', 80));
        if ($q === '') return texto('Escribe un equipo, una comuna o un tema.');
        $todo = array_merge($D['equipos'], $D['comunas'], $D['paginas']); $r = []; $vistos = [];
        foreach ($todo as $x) { $n = norm($x['nombre']); if (strpos($n, $q) !== false || strpos($q, $n) !== false) { $r[] = ['nombre' => $x['nombre'], 'url' => $ABS($x['ruta'])]; $vistos[$x['ruta']] = 1; } }
        if (!$r) foreach (explode(' ', $q) as $w) { if (strlen($w) < 4) continue; foreach ($todo as $x) { if (strpos(norm($x['nombre']), $w) !== false && !isset($vistos[$x['ruta']])) { $r[] = ['nombre' => $x['nombre'], 'url' => $ABS($x['ruta'])]; $vistos[$x['ruta']] = 1; } } }
        return texto($r ? array_slice($r, 0, 5) : 'Sin resultados. Prueba con el equipo (por ejemplo lavadora) o la comuna (por ejemplo Ñuñoa).');
    }
    if ($nombre === 'solicitar_visita_whatsapp') {
        $eq = limpia($a['equipo'] ?? '', 40); $co = limpia($a['comuna'] ?? '', 60) ?: 'Santiago';
        $p = ['Hola, necesito servicio técnico Samsung en ' . $co . '.'];
        if ($eq !== '') $p[] = 'Equipo: ' . $eq . '.';
        if (($f = limpia($a['falla'] ?? '', 120)) !== '') $p[] = 'Falla: ' . $f . '.';
        if (($m = limpia($a['modelo'] ?? '', 40)) !== '') $p[] = 'Modelo: ' . $m . '.';
        $txt = implode(' ', $p);
        return texto(['mensaje' => $txt, 'enlace_whatsapp' => 'https://wa.me/' . $D['whatsapp'] . '?text=' . rawurlencode($txt), 'nota' => 'No se ha enviado nada. La persona debe abrir el enlace y pulsar enviar.']);
    }
    return null;
}
function una(array $m, array $D, array $HERR, callable $ABS): ?array {
    $id = $m['id'] ?? null; $met = $m['method'] ?? null;
    if (!is_string($met)) return ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32600, 'message' => 'Solicitud inválida']];
    if (!array_key_exists('id', $m)) return null; // notificación: sin respuesta
    switch ($met) {
        case 'initialize':
            return ['jsonrpc' => '2.0', 'id' => $id, 'result' => ['protocolVersion' => '2025-06-18', 'capabilities' => ['tools' => ['listChanged' => false]],
                'serverInfo' => ['name' => 'servicio-tecnico-samsung-santiago', 'title' => $D['nombre'], 'version' => '1.0.0'],
                'instructions' => 'Herramientas de solo lectura para encontrar páginas del sitio y armar un mensaje de WhatsApp para pedir visita. No agenda ni envía nada.']];
        case 'ping': return ['jsonrpc' => '2.0', 'id' => $id, 'result' => new stdClass()];
        case 'tools/list': return ['jsonrpc' => '2.0', 'id' => $id, 'result' => ['tools' => $HERR]];
        case 'tools/call':
            $p = $m['params'] ?? []; $n = is_array($p) ? ($p['name'] ?? '') : ''; $a = is_array($p) && is_array($p['arguments'] ?? null) ? $p['arguments'] : [];
            $r = is_string($n) ? llama($n, $a, $D, $ABS) : null;
            return $r === null ? ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32602, 'message' => 'Herramienta desconocida']] : ['jsonrpc' => '2.0', 'id' => $id, 'result' => $r];
        default: return ['jsonrpc' => '2.0', 'id' => $id, 'error' => ['code' => -32601, 'message' => 'Método no soportado']];
    }
}
if (array_keys($msg) === range(0, count($msg) - 1) && $msg) { // lote
    $res = []; foreach (array_slice($msg, 0, 10) as $m) { if (is_array($m)) { $r = una($m, $D, $HERR, $ABS); if ($r !== null) $res[] = $r; } }
    if (!$res) { http_response_code(202); exit; }
    responde($res);
}
$r = una($msg, $D, $HERR, $ABS);
if ($r === null) { http_response_code(202); exit; }
responde($r);
"""
escribir(OUT / "mcp" / "index.php", PHP)
escribir(OUT / ".well-known" / "mcp" / "server-card.json", json.dumps({
    "version": "1.0", "protocolVersion": "2025-06-18",
    "name": "servicio-tecnico-samsung-santiago", "title": NOMBRE,
    "description": "Servicio técnico Samsung a domicilio en Santiago de Chile. Herramientas de solo lectura para encontrar páginas del sitio y armar un mensaje de WhatsApp para pedir una visita.",
    "serverInfo": {"name": "servicio-tecnico-samsung-santiago", "title": NOMBRE, "version": ver},
    "endpoint": f"{DOM}/mcp/",
    "transport": {"type": "streamable-http", "endpoint": f"{DOM}/mcp/"},
    "capabilities": {"tools": {"listChanged": False}},
    "authentication": {"required": False, "schemes": []},
    "documentationUrl": f"{DOM}/llms.txt",
    "tools": ["datos_de_contacto", "buscar_pagina_del_sitio", "solicitar_visita_whatsapp"]}, ensure_ascii=False, indent=2))

# ───────────────────────── 6. .htaccess (Markdown por Accept + cabecera Link) ─────────────────────────
escribir(OUT / ".htaccess", """# === Agentes de IA: bloque agregado. Si ya tienes un .htaccess en public_html, NO lo reemplaces: pega este bloque al final. ===
<IfModule mod_mime.c>
AddType text/markdown .md
AddCharset UTF-8 .md
</IfModule>

# Si el agente pide Accept: text/markdown, se entrega index.md de la misma página.
<IfModule mod_rewrite.c>
RewriteEngine On
RewriteCond %{HTTP:Accept} text/markdown [NC]
RewriteCond %{DOCUMENT_ROOT}/$1index.md -f
RewriteRule ^(|.*/)$ $1index.md [L]
</IfModule>

<IfModule mod_headers.c>
<FilesMatch "\\.(html|md)$">
Header always append Vary Accept
</FilesMatch>
Header always set Link "</llms.txt>; rel=\\"describedby\\"; type=\\"text/plain\\", </sitemap.xml>; rel=\\"sitemap\\"; type=\\"application/xml\\", </.well-known/mcp/server-card.json>; rel=\\"mcp-server-card\\"; type=\\"application/json\\""
</IfModule>
""")

# ───────────────────────── llms.txt y sitemap ─────────────────────────
ll = leer(OUT / "llms.txt").rstrip("\n")
ll += (f"\n\n## Contacto\n- [Contacto]({DOM}/samsung/contacto/): WhatsApp y teléfono {TEL_BONITO}.\n"
       f"- [Quiénes somos]({DOM}/samsung/quienes-somos/)\n- [Términos y condiciones]({DOM}/samsung/terminos-y-condiciones/)\n"
       f"- [Política de privacidad]({DOM}/samsung/politica-de-privacidad/)\n\n"
       "## Para agentes y asistentes de IA\n"
       f"- Cada página tiene versión en Markdown: pide la misma URL con `Accept: text/markdown` o añade `index.md` (ejemplo: {DOM}/index.md).\n"
       f"- Tarjeta MCP: {DOM}/.well-known/mcp/server-card.json · Servidor MCP (solo lectura): {DOM}/mcp/\n"
       "- Herramientas WebMCP en el navegador: datos_de_contacto, buscar_pagina_del_sitio, solicitar_visita_whatsapp.\n"
       f"- Uso del contenido: búsqueda y respuestas permitidas; entrenamiento de modelos no permitido (ver {DOM}/robots.txt).\n")
escribir(OUT / "llms.txt", ll)
sm = leer(OUT / "sitemap-samsung.xml")
if "/samsung/contacto/" not in sm:
    ent = f"<url><loc>{DOM}/samsung/contacto/</loc><lastmod>2026-12-13</lastmod><changefreq>monthly</changefreq><priority>0.6</priority></url>"
    sm = sm.replace("</urlset>", ent + "</urlset>")
    escribir(OUT / "sitemap-samsung.xml", sm)

print(f"páginas tocadas {n_ld} · markdown {n_md} (HTML {tot_html // 1024} KB → MD {tot_md // 1024} KB, {100 - tot_md * 100 // max(tot_html, 1)}% menos) · comunas {len(COMUNAS)}")
