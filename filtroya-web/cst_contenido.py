# -*- coding: utf-8 -*-
"""Contenido SEO extra para el sitio de Samsung en Santiago de Chile.
Agrega bloques con jerarquía H2/H3 a la portada, a cada página de comuna y a cada página de equipo, escritos con las frases con que
se busca en Chile y armados SOLO con los datos reales del sitio (fallas, causas, series, comunas, clima). No inventa precios, plazos ni garantías.
La inyección va justo antes de la sección de preguntas frecuentes de cada página."""
import re
import pathlib


def _bajar(t):
    t = (t or "").strip().rstrip(".")
    return t[:1].lower() + t[1:] if len(t) > 1 and t[1].islower() else t


def _oraciones(t, n=2):
    p = [x.strip() for x in re.split(r"(?<=[.!?])\s+", (t or "").strip()) if x.strip()]
    return " ".join(p[:n])


def inyectar(g):
    OUT, ROOTM, M, EQ, CFG = g["OUT"], g["ROOTM"], g["M"], g["EQ"], g["CFG"]
    ZONAS, ZX, CLIMA = g["ZONAS"], g["ZX"], g["CLIMA"]
    esc, cap, junta, pathb, slug, L, faq_html = g["esc"], g["cap"], g["junta"], g["pathb"], g["slug"], g["L"], g["faq_html"]
    POOLS, KW, copia, alt_de, alt_en = g["POOLS"], g["KW"], g["copia"], g["alt_de"], g["alt_en"]
    m = ROOTM; d = M[m]; N = d["nombre"]; ciu = CFG["ciudad"]
    _GENTE = re.compile(r"tecnico|asesora|recepcion|equipo-de|saluda|agente|secretaria|mostrador|cliente|centro-lavado|servicio-secadoras|servicio-centro")
    def _foto(f, lugar=None, cls="", est=""):
        """<img> con alt propio (marca + equipo + lugar); width/height y srcset los pone dimensiones_img()."""
        u = copia(m, f); al = alt_de(m, f)
        if lugar: al = alt_en(al, lugar)
        return f'<img loading="lazy" src="{u}" alt="{al}"' + (f' class="{cls}"' if cls else "") + (f' style="{est}"' if est else "") + ">"
    def _prod(e, k=0):
        c = [f for f in POOLS[m] if re.search(KW.get(e, "$^"), f.name) and not _GENTE.search(f.name)]
        return c[k % len(c)] if c else None
    def _gente(k, eq=None):
        c = [f for f in POOLS[m] if _GENTE.search(f.name) and (not eq or re.search(KW.get(eq, "$^"), f.name))] or [f for f in POOLS[m] if _GENTE.search(f.name)]
        return c[k % len(c)] if c else None
    def _dos(texto, foto_html, k=0):
        """Texto + foto en dos columnas (alterna el lado); la foto de producto va completa sobre fondo blanco."""
        return f'<div class="two"><div{(" style=" + chr(34) + "order:2" + chr(34)) if k % 2 else ""}>{texto}</div>{foto_html}</div>'

    E = [e for e in d["equipos"] if not e.startswith("tv-")]
    TV = [e for e in d["equipos"] if e.startswith("tv-")]
    sec = lambda h2, cuerpo, alt=False, id_=None: f'<section class="s{" alt" if alt else ""}"{(" id=" + chr(34) + id_ + chr(34)) if id_ else ""}><div class="w"><h2>{h2}</h2>{cuerpo}</div></section>'
    fal_href = lambda e, f: pathb(m, "falla-" + slug(EQ[e][1] + " " + f[0]))
    ejemplos = lambda e, k=3: [f for f in (d["fallas"].get(e) or [])][:k]

    # ---------------------------------------------------------------- portada
    def home():
        h = ""
        # 1) qué reparamos, equipo por equipo
        bl = ""
        for e in E:
            pl, sing = EQ[e][2], EQ[e][1]
            fs = ejemplos(e, 3)
            lo = "; ".join(_bajar(f[0]) for f in fs)
            _tx = (f'<h3>Servicio técnico de {esc(pl)} {esc(N)} en {esc(ciu)}</h3><p>{esc(_oraciones(d["tech"][e], 2))}</p>'
                   f'<p>Lo que más vemos en {esc(pl)} {esc(N)}: {esc(lo)}. En la visita {esc(_bajar(fs[0][2]))}. '
                   f'<a href="{pathb(m, "reparacion-" + EQ[e][0])}">Ver la reparación de {esc(pl)} {esc(N)}</a>.</p>')
            _f = _prod(e)
            bl += _dos(_tx, _foto(_f, None, "", "width:100%;height:auto;border-radius:16px"), E.index(e)) if _f else _tx
        if False:
            bl += (f'<h3>Servicio técnico de televisores {esc(N)} en {esc(ciu)}</h3><p>Reparamos televisores {esc(N)} LED, QLED y OLED: pantalla sin imagen, '
                   f'no enciende, líneas, fuente de poder, retroiluminación, Wi‑Fi y aplicaciones. Diagnóstico en tu casa y valor antes de reparar. '
                   f'<a href="{pathb(m, "reparacion-de-pantallas")}">Ver la reparación de televisores {esc(N)}</a>.</p>')
        h += sec(f"Servicio técnico {esc(N)} en {esc(ciu)}: qué reparamos", bl)
        # 2) búsquedas frecuentes como preguntas de problema
        top = []
        for e in E:
            for f in ejemplos(e, 2): top.append((e, f))
        bl = ""
        for e, f in top[:14]:
            bl += (f'<h3>{esc(cap(EQ[e][1]))} {esc(N)}: {esc(_bajar(f[0]))}</h3><p>Causa más probable: {esc(_bajar(f[1]))}. '
                   f'En la visita en {esc(ciu)}: {esc(_bajar(f[2]))}. <a href="{fal_href(e, f)}">Qué puedes revisar tú antes de llamar</a>.</p>')
        h += sec(f"Fallas de equipos {esc(N)} que más se buscan en {esc(ciu)}", bl, alt=True)
        # 3) cómo elegir
        h += sec(f"Cómo elegir un servicio técnico {esc(N)} en {esc(ciu)}", (
            f"<h3>Diagnóstico primero, valor por escrito</h3><p>Un buen servicio técnico revisa el equipo, te explica la causa y te da el valor antes de empezar. En nuestro caso solo se repara si tú lo apruebas.</p>"
            f"<h3>Servicio independiente o servicio oficial</h3><p>Somos un servicio técnico independiente: no somos {esc(N)} ni un servicio oficial. Si tu equipo está en garantía de fábrica, consulta primero con {esc(N)} Chile o con la tienda donde lo compraste; "
            f"si ya terminó la garantía, o quieres una visita a domicilio y una segunda opinión, podemos revisarlo. Más detalle en <a href=\"{pathb(m, 'servicio-tecnico-autorizado-o-independiente')}\">autorizado o independiente</a>.</p>"
            f"<h3>Atención en tu comuna</h3><p>Atendemos las 52 comunas de la Región Metropolitana. Al escribir por WhatsApp con tu comuna, el modelo y lo que le pasa al equipo, coordinamos el día y la franja de la visita.</p>"
            f"<h3>Qué datos tener a mano</h3><ul><li>La marca y el modelo del equipo (suele estar en una etiqueta; te decimos dónde mirar).</li><li>Lo que hace el equipo, el código de error si lo muestra y desde cuándo ocurre.</li><li>Tu comuna y un horario cómodo para la visita.</li></ul>"))
        # 4) cobertura por sector
        bl = ""
        for sl, v in CFG["sectores"].items():
            zs = [z for z in v[2] if z in ZONAS]
            bl += (f'<h3>Servicio técnico {esc(N)} en {esc(v[0])}</h3><p>{esc(v[1])}</p><p>' + " · ".join(
                f'<a href="{pathb(m, "servicio-tecnico-" + z)}">{esc(ZONAS[z][0])}</a>' for z in zs) + "</p>")
        h += sec(f"Comunas de {esc(ciu)} donde hacemos servicio técnico {esc(N)}", bl, alt=True)
        # 5) cuidados por temporada
        h += sec(f"Cuidados de tus equipos {esc(N)} según la temporada en {esc(ciu)}", (
            f"<h3>Verano: calor y polvo en suspensión</h3><p>El polvo en suspensión tapa filtros y condensadores, y los veranos secos y calurosos exigen más a refrigeradores y aires acondicionados. Limpia los filtros, deja ventilación libre alrededor de los equipos y no los tapes con cortinas ni muebles.</p>"
            f"<h3>Invierno: lluvias, frío y cortes de luz</h3><p>Los temporales pueden provocar cortes de luz y picos de voltaje al volver el suministro, que dañan las placas electrónicas de refrigeradores, lavadoras y aires. "
            f"Un protector de voltaje adecuado y desconectar los equipos sensibles durante los cortes ayudan a evitar fallas.</p>"
            f"<h3>Mantenimiento que sí puedes hacer tú</h3><ul>" + "".join(f"<li>{esc(x)}</li>" for x in d["mantenimiento"][:5]) + "</ul>"))
        h += busq_home()
        return h

    def _bq(titulo, pares):
        li = "".join(f'<li><a href="{u}">{esc(t)}</a></li>' for t, u in pares)
        return sec(titulo, f'<ul class="bq">{li}</ul>')

    def busq_home():
        pr = []
        for e in E:
            pl, sing = EQ[e][2], EQ[e][1]; u = pathb(m, "reparacion-" + EQ[e][0])
            pr += [(f"Reparación de {pl} {N} en {ciu}", u), (f"Técnico {N} para {sing} a domicilio", u), (f"Arreglo de {sing} {N}", u)]
        u0 = pathb(m, "cobertura")
        pr += [(f"Servicio técnico {N} Chile", u0), (f"Servicio técnico {N} Región Metropolitana", u0), (f"Técnico {N} cerca de mí", u0), (f"Técnico {N} urgente en {ciu}", u0), (f"Presupuesto de reparación {N}", u0)]
        return _bq(f"Búsquedas frecuentes de servicio técnico {esc(N)} en {esc(ciu)}", pr)

    def busq_comuna(z):
        zn = ZONAS[z][0]; pr = [(f"Servicio técnico {N} {zn}", pathb(m, "servicio-tecnico-" + z)), (f"Técnico {N} a domicilio en {zn}", pathb(m, "servicio-tecnico-" + z))]
        for e in E: pr.append((f"Reparación de {EQ[e][2]} {N} en {zn}", pathb(m, "reparacion-" + EQ[e][0] + "-" + z)))
        pr += [(f"Servicio técnico {N} {zn} {ciu}", pathb(m, "servicio-tecnico-" + z)), (f"Técnico {N} cerca de mí en {zn}", pathb(m, "servicio-tecnico-" + z))]
        return _bq(f"Lo que buscan en {esc(zn)}: servicio técnico {esc(N)}", pr)

    def busq_equipo(e, z=None):
        pl, sing = EQ[e][2], EQ[e][1]; u = pathb(m, "reparacion-" + EQ[e][0] + ("-" + z if z else "")); lugar = ZONAS[z][0] if z else ciu
        pr = [(f"Servicio técnico de {pl} {N} en {lugar}", u), (f"Reparación de {sing} {N} a domicilio", u), (f"Arreglo de {sing} {N} en {lugar}", u),
              (f"Técnico de {pl} {N} cerca de mí", u), (f"{cap(sing)} {N} no funciona", u), (f"Mantención de {pl} {N}", u), (f"Presupuesto para reparar {sing} {N}", u), (f"Diagnóstico de {sing} {N} en {lugar}", u)]
        return _bq(f"Cómo lo buscan: {esc(sing)} {esc(N)} en {esc(lugar)}", pr)

    # ---------------------------------------------------------------- comuna
    def comuna(z):
        zn, barrios, rasgo = ZONAS[z]
        viv, acc, sect = ZX[z]
        cl = (CLIMA[z] or "").rstrip(" .,;")
        bl = ""
        for i, e in enumerate(E):
            pl, sing = EQ[e][2], EQ[e][1]
            fs = ejemplos(e, 3); f = fs[i % len(fs)]
            var = (i + len(z)) % 3
            if var == 0: txt = f"En {zn} ({barrios}) predominan {viv}. Para {pl} {N} lo que más vemos es «{_bajar(f[0])}»: {_bajar(f[1])}."
            elif var == 1: txt = f"Si tu {sing} {N} falla en {zn}, lo más común es «{_bajar(f[0])}» ({_bajar(f[1])}). Coordinamos la visita contando con {acc}."
            else: txt = f"{zn}: {_bajar(rasgo)}. Entre las fallas de {pl} {N} que atendemos aquí está «{_bajar(f[0])}»."
            _tx = (f'<h3>{esc(cap(pl))} {esc(N)} en {esc(zn)}</h3><p>{esc(txt)} En la visita {esc(_bajar(f[2]))}. '
                   f'<a href="{pathb(m, "reparacion-" + EQ[e][0] + "-" + z)}">Reparación de {esc(pl)} {esc(N)} en {esc(zn)}</a>.</p>')
            _f = _prod(e, len(z))
            bl += _dos(_tx, _foto(_f, zn, "", "width:100%;height:auto;border-radius:16px"), i) if _f else _tx
        if False:
            bl += (f'<h3>Televisores {esc(N)} en {esc(zn)}</h3><p>También reparamos televisores {esc(N)} LED, QLED y OLED en {esc(zn)}: sin imagen, no enciende, líneas, Wi‑Fi y aplicaciones. '
                   f'<a href="{pathb(m, "reparacion-de-pantallas")}">Ver televisores {esc(N)}</a>.</p>')
        h = sec(f"Servicio técnico {esc(N)} en {esc(zn)}: guía por equipo", bl)
        fq = [(f"¿Cuánto demora el técnico {N} en llegar a {zn}?", f"Depende de la agenda del día. Escríbenos por WhatsApp con tu comuna ({zn}), el modelo y la falla, y coordinamos el día y la franja de la visita."),
              (f"¿Atienden en {barrios.split(',')[0].strip()} y otros sectores de {zn}?", f"Sí, visitamos {zn} completa, incluidos {barrios}. En esta comuna se tiene en cuenta {acc}."),
              (f"¿Qué pasa si mi equipo {N} no se puede reparar en la visita?", "El técnico te explica la causa y qué pieza o servicio se necesita. Si hace falta un repuesto o llevar el equipo a taller, te lo informamos antes de empezar y solo se avanza si tú lo apruebas."),
              (f"¿Por qué fallan más los equipos {N} en {zn}?", f"En {zn} influyen {cl}. Eso se nota en placas electrónicas, compresores y motores; por eso conviene un protector de voltaje y mantener limpios filtros y condensadores.")]
        _k = sum(map(ord, z)); _gs = [_gente(_k + j) for j in range(3)]
        _gal = '<div class="g c3">' + "".join(_foto(x, zn, "", "width:100%;height:auto;border-radius:16px") for x in _gs if x) + "</div>"
        h += sec(f"Cómo es una visita de servicio técnico {esc(N)} en {esc(zn)}", _gal + f"<p>El técnico llega a tu domicilio en {esc(zn)}, revisa el equipo, te explica la causa y te da el valor antes de reparar. Solo se repara si tú lo apruebas.</p>")
        h += sec(f"Preguntas que nos hacen en {esc(zn)}", faq_html(fq), alt=True)
        h += busq_comuna(z)
        return h

    # ---------------------------------------------------------------- equipo
    def equipo(e):
        pl, sing = EQ[e][2], EQ[e][1]
        fs = ejemplos(e, 4)
        h = f"<h3>Señales de que tu {esc(sing)} {esc(N)} necesita servicio técnico</h3><ul>" + "".join(f'<li><a href="{fal_href(e, f)}">{esc(f[0])}</a>: {esc(_bajar(f[1]))}</li>' for f in fs) + "</ul>"
        h += f"<h3>Series y modelos {esc(N)} que atendemos</h3><p>Atendemos líneas como {esc(junta(d['lineas'][:8]))}. " + (f"El modelo de tu {esc(sing)} está {esc(_bajar(d.get('etiqueta', {}).get(e, 'en la etiqueta del equipo')))}." if d.get("etiqueta", {}).get(e) else "Con el modelo exacto confirmamos la pieza antes de la visita.") + "</p>"
        _t = f"<h3>Qué revisamos en la visita</h3><ul>" + "".join(f"<li>{esc(f[2])}</li>" for f in fs) + "</ul>"
        _g = _gente(E.index(e), e); _p = _prod(e, 1)
        h += _dos(_t, _foto(_g, None, "", "width:100%;height:auto;border-radius:16px") if _g else "", 1) if _g else _t
        if _p: h += _dos(f"<h3>{esc(cap(sing))} {esc(N)}: dónde está el modelo</h3><p>{esc(d.get('etiqueta', {}).get(e, 'En la etiqueta del equipo.'))} Con el modelo exacto confirmamos la pieza antes de la visita.</p>", _foto(_p, None, "", "width:100%;height:auto;border-radius:16px"), 0)
        zs = [z for z in CFG.get("comunas_eq", []) if z in ZONAS][:16]
        h += (f"<h3>Reparación de {esc(pl)} {esc(N)} por comuna</h3><p>" + " · ".join(f'<a href="{pathb(m, "reparacion-" + EQ[e][0] + "-" + z)}">{esc(ZONAS[z][0])}</a>' for z in zs) + "</p>")
        return sec(f"{esc(cap(pl))} {esc(N)} en {esc(ciu)}: señales, modelos y comunas", h) + busq_equipo(e)

    # ---------------------------------------------------------------- equipo en una comuna: fotos y cómo trabajamos
    def eqcom(e, z):
        zn, barrios, rasgo = ZONAS[z]; viv, acc, sect = ZX[z]; pl, sing = EQ[e][2], EQ[e][1]
        fs = ejemplos(e, 3); k = sum(map(ord, z)) + E.index(e)
        g1 = _gente(k, e); g2 = _gente(k + 1); pr = _prod(e, k)
        h = _dos(f"<h3>Así es la visita para tu {esc(sing)} {esc(N)} en {esc(zn)}</h3><p>El técnico llega a tu domicilio en {esc(zn)}, revisa el {esc(sing)} {esc(N)}, te explica la causa y te da el valor por escrito antes de empezar. "
                 f"Para coordinar la entrada ten en cuenta {esc(acc)}. Entre los sectores que visitamos están {esc(sect)}.</p>", _foto(g1, zn, "", "width:100%;height:auto;border-radius:16px") if g1 else "", 0) if g1 else ""
        if pr: h += _dos(f"<h3>Modelos y fallas de {esc(pl)} {esc(N)} que atendemos en {esc(zn)}</h3><ul>" + "".join(f"<li>{esc(f[0])}: {esc(_bajar(f[1]))}</li>" for f in fs) + "</ul>",
                         _foto(pr, zn, "", "width:100%;height:auto;border-radius:16px"), 1)
        if g2: h += f'<p>{_foto(g2, zn, "", "width:100%;height:auto;border-radius:16px")}</p>'
        return sec(f"{esc(cap(pl))} {esc(N)} en {esc(zn)}: así trabajamos", h, alt=True) + busq_equipo(e, z)

    # ---------------------------------------------------------------- inyección
    def meter(path, html, marcador="Preguntas"):
        if not path.exists(): return False
        t = path.read_text(encoding="utf-8"); html = L(html)
        i = t.find("<h2>" + marcador)
        if i < 0: i = t.find("<h2>Más información")
        if i < 0: return False
        j = t.rfind("<section", 0, i)
        if j < 0: return False
        path.write_text(t[:j] + html + t[j:], encoding="utf-8"); return True

    def alt_local(path, zn):
        """Pone la comuna en el alt de cada foto de contenido (palabras clave locales)."""
        if not path.exists(): return
        h = path.read_text(encoding="utf-8")
        def fx(mm):
            tag = mm.group(0)
            if "/img/logos/" in tag or "/img/flags/" in tag or zn in tag: return tag
            return re.sub(r'alt="([^"]*?)\b(?:en|de) ' + re.escape(ciu) + r'(, Chile)?', lambda a: f'alt="{a.group(1)}en {zn}, {ciu}, Chile', tag, count=1)
        n_ = re.sub(r"<img\b[^>]*>", fx, h)
        if n_ != h: path.write_text(n_, encoding="utf-8")

    n = 0
    n += meter(OUT / "index.html", home())
    for z in ZONAS:
        n += meter(OUT / m / ("servicio-tecnico-" + z) / "index.html", comuna(z))
    for e in E:
        n += meter(OUT / m / ("reparacion-" + EQ[e][0]) / "index.html", equipo(e), "Preguntas")
    for z in ZONAS:
        for e in E: n += meter(OUT / m / ("reparacion-" + EQ[e][0] + "-" + z) / "index.html", eqcom(e, z), "Preguntas frecuentes:")
    for z in ZONAS:                                   # el nombre de la comuna también en el alt de las fotos
        alt_local(OUT / m / ("servicio-tecnico-" + z) / "index.html", ZONAS[z][0])
        for e in E: alt_local(OUT / m / ("reparacion-" + EQ[e][0] + "-" + z) / "index.html", ZONAS[z][0])
    return n
