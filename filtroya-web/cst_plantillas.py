# -*- coding: utf-8 -*-
"""Plantillas de página de centrodereparacion.com.
Todas las páginas salían con la misma estructura. Este módulo (se ejecuta al final de cst_centro.py) reparte cada página en una de 5 plantillas
con portada, orden de secciones, estilos de títulos / preguntas / pasos y componentes propios (índice de la página, datos clave, tarjeta de contacto,
cierre de llamada a la acción). La plantilla se elige de forma determinista por ruta, y en una misma ubicación las portadas de las marcas rotan por las 5.

Uso desde cst_centro:  import cst_plantillas; cst_plantillas.aplicar(OUT, marcas_por_dir)
Uso suelto (pruebas):  python3 cst_plantillas.py <carpeta_con_el_sitio> [ruta_relativa_de_una_página ...]
"""
import hashlib, html, os, pathlib, re, sys

NT = 5
esc = html.escape
BRANDS = ["samsung", "lg", "whirlpool", "mabe", "frigidaire", "electrolux", "general-electric", "haceb", "kitchenaid", "sony"]
BN = {"samsung": "Samsung", "lg": "LG", "whirlpool": "Whirlpool", "mabe": "Mabe", "frigidaire": "Frigidaire", "electrolux": "Electrolux", "general-electric": "General Electric", "haceb": "Haceb", "kitchenaid": "KitchenAid", "sony": "Sony"}
H = lambda s: int(hashlib.md5(s.encode()).hexdigest()[:8], 16)

# ------------------------------------------------------------------ clasificación de la ruta
def clasificar(rel):
    """rel: ruta relativa a la carpeta del sitio, p. ej. 'colombia/cali/lg/falla-x' -> (ubicación, marca, slug, tipo)."""
    p = [x for x in rel.split("/") if x]
    i = next((k for k, x in enumerate(p) if x in BRANDS and (k == 0 or p[k - 1] not in ("paises",))), None)
    if i is None:
        return "/".join(p), None, "", ("ubic" if p and p[0] != "paises" else "hub")
    ub = "/".join(p[:i]); marca = p[i]; resto = p[i + 1:]
    if not resto: return ub, marca, "", "marca"
    s = resto[0]
    if s.startswith("falla-"): k = "falla"
    elif s.startswith("reparacion-") and s not in ("reparacion-a-domicilio", "reparacion-fuera-de-garantia", "reparacion-de-pantallas"): k = "equipo"
    elif s.startswith("servicio-tecnico-") and s not in ("servicio-tecnico-autorizado-o-independiente",): k = "zona"
    elif s.startswith("guia"): k = "guia"
    elif s.startswith("pantallas-") or s in ("reparacion-de-pantallas", "instalacion-de-pantallas", "mantenimiento-de-pantallas"): k = "linea"
    else: k = "info"
    return ub, marca, s, k

def elegir(ub, marca, slug, tipo, rel):
    """Plantilla 1..5. Las portadas de marca de una misma ubicación recorren las cinco; el resto reparte por ruta."""
    if os.environ.get("TP_FORZAR"): return int(os.environ["TP_FORZAR"])
    if tipo == "ubic": return H("u:" + ub) % NT + 1
    if tipo == "marca":
        i = BRANDS.index(marca) if marca in BRANDS else 0
        return (H("u:" + ub) + i) % NT + 1
    if tipo == "hub": return H("h:" + rel) % NT + 1
    return (H("p:" + rel) + H("m:" + (marca or ""))) % NT + 1

# ------------------------------------------------------------------ secciones
SEC = re.compile(r"<section\b[^>]*>.*?</section>", re.S)
def datos_sec(h):
    m = re.match(r'<section([^>]*)>', h); at = m.group(1)
    cls = (re.search(r'class="([^"]*)"', at) or [0, ""])[1]; sid = (re.search(r'id="([^"]*)"', at) or [0, ""])[1]
    h2 = re.search(r"<h2[^>]*>(.*?)</h2>", h, re.S); t = re.sub(r"<[^>]+>", "", h2.group(1)).strip() if h2 else ""
    return cls.split(), sid, t

ROLES = {   # (rol, regex sobre id|título en minúsculas)
 "ubic": [("marcas", r"^marcas-centro"), ("rapida", r"^respuesta rápida"), ("equipos", r"^equipos$|qué equipo"), ("pasos", r"así funciona|cómo funciona la visita"), ("esp", r"^especialistas"),
          ("fallas", r"^fallas frecuentes"), ("zonas", r"^zonas de"), ("porque", r"por qué elegirnos"), ("ayuda", r"necesitas ayuda"), ("faq", r"^preguntas frecuentes sobre"),
          ("quienes", r"^quiénes somos"), ("vistazo", r"de un vistazo"), ("cobertura", r"y todo su área|y su área|área metropolitana")],
 "falla": [("rapida", r"^¿qué le pasa|^respuesta rápida"), ("pasos", r"paso a paso"), ("usar", r"seguir usando"), ("revisa", r"qué revisa el técnico"), ("piezas", r"las piezas que pueden"),
           ("dist", r"cómo distinguirla"), ("otras", r"^otras fallas"), ("local", r" en .*: lo q|en .*lo que"), ("faq", r"^preguntas frecuentes"), ("guias", r"^guías útiles")],
 "equipo": [("rapida", r"^respuesta rápida"), ("datos", r"^datos rápidos"), ("cambia", r"cómo cambia la visita"), ("fallas", r"^fallas$|qué le pasa a tu"), ("codigos", r"^codigos$|códigos de error"),
            ("funciona", r"^funciona$|cómo funciona tu"), ("repcamb", r"reparar-o-cambiar|reparar o cambiar"), ("visita", r"^visita$|antes de la visita"), ("mant", r"^mantenimiento$|^mantenimiento de"),
            ("inst", r"^instalacion$|^instalación de"), ("donde", r"^dónde reparamos"), ("faq", r"^preguntas$|^preguntas sobre"), ("guias", r"^guías relacionadas")],
 "zona": [("rapida", r"^respuesta rápida"), ("serv", r"^servicio técnico [^|]* en [^|]*$"), ("fallas", r"fallas de .* que más se reportan"), ("como", r"^cómo funcionan"), ("modelos", r"^modelos "),
          ("equipos", r"^equipos .* que reparamos"), ("cerca", r"cerca de"), ("datos", r"^datos de"), ("faq", r"^preguntas frecuentes")],
}
ROLES["marca"] = ROLES["ubic"]
ORDEN = {   # tipo -> plantilla -> orden relativo de los roles (los demás bloques conservan su lugar)
 "ubic": {2: "rapida equipos marcas fallas pasos porque faq zonas vistazo cobertura esp quienes ayuda",
          3: "rapida porque equipos marcas pasos quienes fallas esp zonas ayuda faq vistazo cobertura",
          4: "equipos rapida marcas zonas vistazo cobertura porque fallas pasos esp faq quienes ayuda",
          5: "equipos fallas marcas esp porque pasos rapida zonas vistazo quienes faq cobertura ayuda"},
 "falla": {2: "rapida revisa pasos usar piezas local faq dist otras guias", 3: "rapida usar pasos piezas revisa dist faq local otras guias",
           4: "rapida piezas revisa pasos local usar faq otras dist guias", 5: "rapida pasos revisa local piezas usar dist faq guias otras"},
 "equipo": {2: "rapida fallas codigos datos visita repcamb funciona cambia mant inst donde faq guias", 3: "rapida cambia fallas funciona datos codigos visita mant repcamb inst faq donde guias",
            4: "rapida datos visita fallas codigos repcamb mant inst funciona cambia donde faq guias", 5: "rapida fallas funciona repcamb datos codigos cambia visita inst mant faq donde guias"},
 "zona": {2: "rapida datos serv equipos fallas modelos como cerca faq", 3: "rapida serv equipos datos fallas como modelos faq cerca",
          4: "rapida equipos datos serv modelos fallas como cerca faq", 5: "rapida fallas serv modelos equipos como datos cerca faq"},
}
ORDEN["marca"] = ORDEN["ubic"]

def rol_de(cls, sid, t, tipo):
    for c in ("hero", "trust", "stats", "band"):
        if c in cls: return c
    if not t: return "foto"
    low = t.lower()
    for r, rx in ROLES.get(tipo, []):
        if re.search(rx, sid.lower()) or re.search(rx, low): return r
    return "otro"

def reordenar(chunks, tipo, n):
    spec = (ORDEN.get(tipo) or {}).get(n)
    if not spec: return chunks
    orden = spec.split()
    idx = [i for i, c in enumerate(chunks) if c["rol"] in orden]
    sel = sorted([chunks[i] for i in idx], key=lambda c: (orden.index(c["rol"]), c["id"]))
    out = list(chunks)
    for slot, c in zip(idx, sel): out[slot] = c
    return out

# ------------------------------------------------------------------ componentes
def facts(tipo, ciudad, marca, zona):
    mb = BN.get(marca, "")
    if tipo == "zona" and zona: return [f"Visita a domicilio en {zona}", "Diagnóstico en tu casa", "Valor por escrito antes de reparar"]
    if tipo == "falla": return ["Diagnóstico en tu casa", "Valor por escrito antes de reparar", "Solo reparamos si tú apruebas"]
    if tipo in ("marca", "ubic") and ciudad: return [f"A domicilio en {ciudad}", "Valor antes de reparar", "Tú apruebas la reparación"]
    return ["Visita a domicilio", "Valor antes de reparar", "Tú apruebas la reparación"]

def hero(chunk, n, tipo, ciudad, marca, zona, tel_txt, wa):
    m = re.match(r'<section class="hero"([^>]*)><div class="w">(.*)</div></section>$', chunk, re.S)
    if not m: return chunk
    at, inner = m.group(1), m.group(2)
    mt = re.match(r"<div>(.*?)</div>(<img[^>]*>)?$", inner, re.S)
    if not mt: return chunk
    texto, img = mt.group(1), mt.group(2) or ""
    fl = "".join(f"<li>{esc(x)}</li>" for x in facts(tipo, ciudad, marca, zona))
    if n == 1: return chunk
    if n == 2:
        return f'<section class="hero hx2"{at}><div class="w"><div class="hx-t">{texto}<ul class="hx-facts">{fl}</ul></div>{img}</div></section>'
    if n == 3:
        return f'<section class="hero hx3"{at}><div class="w"><div class="hx-t">{texto}</div>{img}<ul class="hx-facts">{fl}</ul></div></section>'
    if n == 4:
        t = tel_txt or ""
        card = (f'<aside class="hx-card"><b>Pide tu visita{(" en " + esc(ciudad)) if ciudad else ""}</b><p>Escríbenos con la marca, el modelo y lo que hace el equipo.</p>'
                f'<a class="btn" href="{wa}" target="_blank" rel="noopener">Escribir por WhatsApp</a>' + (f'<span class="hx-tel">{esc(t)}</span>' if t else "") +
                '<ul>' + fl + '</ul></aside>') if wa else ""
        # la tarjeta sustituye a los botones de la portada para no duplicarlos
        texto2 = re.sub(r'<p><a class="btn".*?</p>', "", texto, count=1, flags=re.S) if wa else texto
        return f'<section class="hero hx4"{at}><div class="w"><div class="hx-t">{texto2}</div>{card}{img}</div></section>'
    return f'<section class="hero hx5"{at}><div class="w"><div class="hx-t">{texto}</div>{img}</div></section>'

def slug_id(t, usados):
    b = re.sub(r"[^a-z0-9]+", "-", re.sub(r"[áä]", "a", re.sub(r"[éë]", "e", re.sub(r"[íï]", "i", re.sub(r"[óö]", "o", re.sub(r"[úü]", "u", t.lower())))))).replace("ñ", "n").strip("-")[:30].strip("-") or "sec"
    b = "t-" + b; k = b; i = 2
    while k in usados: k = f"{b}-{i}"; i += 1
    usados.add(k); return k

def corto(t, n=32):
    t = re.sub(r"^[¿«]", "", t).rstrip("?»:")
    if len(t) <= n: return t
    return t[:n].rsplit(" ", 1)[0] + "…"

def cta(n, tipo, ciudad, marca, zona, h1, wa, tel_txt):
    mb = BN.get(marca, "")
    if tipo == "zona" and zona: tt = f"Servicio técnico {mb} en {zona}: agenda tu visita"
    elif tipo == "falla": tt = f"¿Te pasa esto con tu equipo {mb}? Que lo revise un técnico"
    elif tipo == "equipo": tt = f"¿Tu equipo {mb} falla? Pide la visita" + (f" en {ciudad}" if ciudad else "")
    elif tipo in ("marca",): tt = f"Pide un técnico {mb}" + (f" en {ciudad}" if ciudad else "")
    elif ciudad: tt = f"Pide tu visita en {ciudad}"
    else: tt = "Pide tu visita"
    txt = "Cuéntanos la marca, el modelo y lo que hace el equipo. Coordinamos el día y la franja, y el valor te llega por escrito antes de reparar."
    tel = f'<a class="btn o" href="tel:{re.sub(r"[^+0-9]", "", tel_txt)}">Llamar {esc(tel_txt)}</a>' if tel_txt else ""
    return (f'<section class="s tpcta tpcta{n}"><div class="w"><div class="tpcta-in"><div><h2>{esc(tt)}</h2><p>{txt}</p></div>'
            f'<div class="tpcta-b"><a class="btn" href="{wa}" target="_blank" rel="noopener">Escribir por WhatsApp</a>{tel}</div></div></div></section>') if wa else ""

# ------------------------------------------------------------------ página
def procesar(path, rel):
    h = path.read_text(encoding="utf-8")
    if 'class="tp ' in h or "<main" not in h: return False
    ub, marca, slug, tipo = clasificar(rel)
    n = elegir(ub, marca, slug, tipo, rel)
    mm = re.search(r"(<main[^>]*>)(.*)(</main>)", h, re.S)
    if not mm: return False
    inner = mm.group(2)
    if 'class="hero"' not in inner: return False
    # datos de la página
    ciudad = (re.search(r'<meta name="geo.placename" content="([^"]*)"', h) or [0, ""])[1]
    wa = (re.search(r'href="(https://wa\.me/[^"]*)"', inner) or [0, ""])[1]
    tel_txt = (re.search(r"Llamar (\+[\d ]+\d)", inner) or re.search(r"(\+\d{2,3} [\d ]{6,}\d)", h) or [0, ""])[1]
    h1 = re.sub(r"<[^>]+>", "", (re.search(r"<h1[^>]*>(.*?)</h1>", inner, re.S) or [0, ""])[1])
    zona = ""
    if tipo == "zona":
        mz = re.search(r" en (.+)$", h1); zona = mz.group(1) if mz else ""
    # partir el contenido en secciones
    piezas = []; pos = 0
    for s in SEC.finditer(inner):
        if s.start() > pos: piezas.append({"html": inner[pos:s.start()], "rol": "_otro", "id": len(piezas)})
        cls, sid, t = datos_sec(s.group(0))
        piezas.append({"html": s.group(0), "rol": rol_de(cls, sid, t, tipo), "id": len(piezas), "t": t, "sid": sid})
        pos = s.end()
    resto = inner[pos:]
    # separar el cierre (enlaces, recursos, búsquedas) y lo añadido por la capa del centro (últimas secciones)
    cuerpo = [p for p in piezas]
    ihero = next((i for i, p in enumerate(cuerpo) if p["rol"] == "hero"), None)
    if ihero is None: return False
    # límite: el marcador <!--cierre--> (si existe) o el final
    icier = next((i for i, p in enumerate(cuerpo) if p["rol"] == "_otro" and "<!--cierre-->" in p["html"]), len(cuerpo))
    antes, mov, despues = cuerpo[:ihero + 1], cuerpo[ihero + 1:icier], cuerpo[icier:]
    # secciones propias de la capa del centro que no se mueven: preguntas-centro y red-centro
    fijas_fin = [p for p in mov if p.get("sid") in ("preguntas-centro", "red-centro")] ; mov = [p for p in mov if p not in fijas_fin]
    despues = despues + fijas_fin
    # 1) plantillas 3/5 conservan la banda; 2 y 4 la sustituyen por el cierre propio
    if n in (2, 4): mov = [p for p in mov if p["rol"] != "band"]
    mov = reordenar(mov, tipo, n)
    # 2) hero
    hero_html = hero(antes[-1]["html"], n, tipo, ciudad, marca, zona, tel_txt, wa)
    antes[-1]["html"] = hero_html
    # 3) ids + índice de la página (plantillas 2 y 4)
    usados = set(re.findall(r'\bid="([^"]+)"', inner))
    nav = ""
    if n in (2, 4):
        items = []
        for p in mov:
            if p["rol"] in ("foto", "band", "trust", "stats") or not p.get("t"): continue
            if p["rol"] == "_otro": continue
            sid = p["sid"] or slug_id(p["t"], usados)
            if not p["sid"]: p["html"] = re.sub(r"<section\b", f'<section id="{sid}"', p["html"], count=1)
            items.append((sid, corto(p["t"])))
        if len(items) >= 4:
            nav = '<nav class="tpnav" aria-label="En esta página"><div class="w"><b>En esta página</b>' + "".join(f'<a href="#{i}">{esc(t)}</a>' for i, t in items[:9]) + "</div></nav>"
    # 4) preguntas abiertas (2 y 5): el texto de las respuestas queda visible
    for p in mov:
        if p["rol"] == "faq" and "<details" in p["html"]:
            if n in (2, 5): p["html"] = p["html"].replace("<details>", "<details open>")
            p["html"] = re.sub(r"(<details.*</details>)", r'<div class="faqg">\1</div>', p["html"], count=1, flags=re.S)
    # 5) cierre propio (2, 4, 5)
    cierre_html = cta(n, tipo, ciudad, marca, zona, h1, wa, tel_txt) if n in (2, 4, 5) else ""
    if nav and mov and mov[0]["rol"] == "_otro" and 'class="w bc"' in mov[0]["html"]:
        mov[0]["html"] = mov[0]["html"] + nav; nav = ""
    nuevo = "".join(p["html"] for p in antes) + nav + "".join(p["html"] for p in mov) + cierre_html + "".join(p["html"] for p in despues) + resto
    out = h[:mm.start(2)] + nuevo + h[mm.end(2):]
    out = out.replace("<body>", f'<body class="tp tp{n}">', 1)
    out = out.replace("</head>", '<link rel="stylesheet" href="/assets/plantillas.css?v=__V__"></head>', 1)
    tmp = path.with_suffix(".tmp"); tmp.write_text(out, encoding="utf-8"); os.replace(tmp, path)
    return n

def aplicar(OUT, only=None):
    OUT = pathlib.Path(OUT)
    css = (pathlib.Path(__file__).resolve().parent / "cst_plantillas.css").read_text(encoding="utf-8")
    v = hashlib.md5(css.encode()).hexdigest()[:8]
    (OUT / "assets").mkdir(exist_ok=True); (OUT / "assets" / "plantillas.css").write_text(css, encoding="utf-8")
    cuenta = {}
    archivos = [OUT / o for o in only] if only else sorted(OUT.rglob("index.html"))
    for f in archivos:
        rel = str(f.parent.relative_to(OUT)).replace("\\", "/"); rel = "" if rel == "." else rel
        r = procesar(f, rel)
        if r:
            t = f.read_text(encoding="utf-8")
            if "__V__" in t: f.write_text(t.replace("__V__", v), encoding="utf-8")
            cuenta[r] = cuenta.get(r, 0) + 1
    print("plantillas:", dict(sorted(cuenta.items())))
    return cuenta

if __name__ == "__main__":
    aplicar(sys.argv[1], sys.argv[2:] or None)
