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
    m = ROOTM; d = M[m]; N = d["nombre"]; ciu = CFG["ciudad"]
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
            bl += (f'<h3>Servicio técnico de {esc(pl)} {esc(N)} en {esc(ciu)}</h3><p>{esc(_oraciones(d["tech"][e], 2))}</p>'
                   f'<p>Lo que más vemos en {esc(pl)} {esc(N)}: {esc(lo)}. En la visita {esc(_bajar(fs[0][2]))}. '
                   f'<a href="{pathb(m, "reparacion-" + EQ[e][0])}">Ver la reparación de {esc(pl)} {esc(N)}</a>.</p>')
        if TV:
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
        return h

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
            bl += (f'<h3>{esc(cap(pl))} {esc(N)} en {esc(zn)}</h3><p>{esc(txt)} En la visita {esc(_bajar(f[2]))}. '
                   f'<a href="{pathb(m, "reparacion-" + EQ[e][0] + "-" + z)}">Reparación de {esc(pl)} {esc(N)} en {esc(zn)}</a>.</p>')
        if TV:
            bl += (f'<h3>Televisores {esc(N)} en {esc(zn)}</h3><p>También reparamos televisores {esc(N)} LED, QLED y OLED en {esc(zn)}: sin imagen, no enciende, líneas, Wi‑Fi y aplicaciones. '
                   f'<a href="{pathb(m, "reparacion-de-pantallas")}">Ver televisores {esc(N)}</a>.</p>')
        h = sec(f"Servicio técnico {esc(N)} en {esc(zn)}: guía por equipo", bl)
        fq = [(f"¿Cuánto demora el técnico {N} en llegar a {zn}?", f"Depende de la agenda del día. Escríbenos por WhatsApp con tu comuna ({zn}), el modelo y la falla, y coordinamos el día y la franja de la visita."),
              (f"¿Atienden en {barrios.split(',')[0].strip()} y otros sectores de {zn}?", f"Sí, visitamos {zn} completa, incluidos {barrios}. En esta comuna se tiene en cuenta {acc}."),
              (f"¿Qué pasa si mi equipo {N} no se puede reparar en la visita?", "El técnico te explica la causa y qué pieza o servicio se necesita. Si hace falta un repuesto o llevar el equipo a taller, te lo informamos antes de empezar y solo se avanza si tú lo apruebas."),
              (f"¿Por qué fallan más los equipos {N} en {zn}?", f"En {zn} influyen {cl}. Eso se nota en placas electrónicas, compresores y motores; por eso conviene un protector de voltaje y mantener limpios filtros y condensadores.")]
        h += sec(f"Preguntas que nos hacen en {esc(zn)}", faq_html(fq), alt=True)
        return h

    # ---------------------------------------------------------------- equipo
    def equipo(e):
        pl, sing = EQ[e][2], EQ[e][1]
        fs = ejemplos(e, 4)
        h = f"<h3>Señales de que tu {esc(sing)} {esc(N)} necesita servicio técnico</h3><ul>" + "".join(f'<li><a href="{fal_href(e, f)}">{esc(f[0])}</a>: {esc(_bajar(f[1]))}</li>' for f in fs) + "</ul>"
        h += f"<h3>Series y modelos {esc(N)} que atendemos</h3><p>Atendemos líneas como {esc(junta(d['lineas'][:8]))}. " + (f"El modelo de tu {esc(sing)} está {esc(_bajar(d.get('etiqueta', {}).get(e, 'en la etiqueta del equipo')))}." if d.get("etiqueta", {}).get(e) else "Con el modelo exacto confirmamos la pieza antes de la visita.") + "</p>"
        h += (f"<h3>Qué revisamos en la visita</h3><ul>" + "".join(f"<li>{esc(f[2])}</li>" for f in fs) + "</ul>")
        zs = [z for z in CFG.get("comunas_eq", []) if z in ZONAS][:16]
        h += (f"<h3>Reparación de {esc(pl)} {esc(N)} por comuna</h3><p>" + " · ".join(f'<a href="{pathb(m, "reparacion-" + EQ[e][0] + "-" + z)}">{esc(ZONAS[z][0])}</a>' for z in zs) + "</p>")
        return sec(f"{esc(cap(pl))} {esc(N)} en {esc(ciu)}: señales, modelos y comunas", h)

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

    n = 0
    n += meter(OUT / "index.html", home())
    for z in ZONAS:
        n += meter(OUT / m / ("servicio-tecnico-" + z) / "index.html", comuna(z))
    for e in E:
        n += meter(OUT / m / ("reparacion-" + EQ[e][0]) / "index.html", equipo(e), "Preguntas")
    return n
