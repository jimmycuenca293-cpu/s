# Páginas del proyecto de servicio técnico (se ejecuta dentro de st_samsung.py, después de st_base.py).
def cap(t):
    return t[:1].upper() + t[1:]


def H(clave):
    return int(hashlib.md5(clave.encode()).hexdigest()[:8], 16)


def pick(clave, lista):
    return lista[H(clave) % len(lista)]


def zonas_txt(c, n=3):
    return ", ".join(c["zonas"][:n])


GUIAS_PK = lambda pk: [g for g in GUIAS if g["serv"] in SERV_PAIS[pk]]


def guias_de(sv):
    return [g for g in GUIAS if g["serv"] == sv]


# ------------------------------------------------------------------ ciudad × servicio (una página con contenido propio por ciudad y equipo)
for c in CIU:
    pk = c["pk"]; P = PAISES[pk]
    for sv in SERV_PAIS[pk]:
        S = SERVICIOS[sv]; s1, s2 = pal(pk, sv)
        nom = c["n"]; z3 = zonas_txt(c)
        tit = pick(f"t|{c['s']}|{sv}", [f"Reparación de {s2} Samsung en {nom} | A domicilio", f"Servicio técnico de {s2} Samsung en {nom}", f"Técnico de {s2} Samsung en {nom} | Visita a domicilio", f"{cap(s2)} Samsung en {nom}: reparación y mantenimiento", f"Arreglo de {s2} Samsung en {nom} | Servicio técnico"])
        intro = pick(f"i|{c['s']}|{sv}", [
            f"Si tu {s1} Samsung falla en {nom}, vamos a tu casa: revisamos el equipo, te decimos qué tiene y te confirmamos el valor antes de reparar.",
            f"En {nom} ({c['dep']}) atendemos {s2} Samsung a domicilio. Coordinas por WhatsApp y un técnico revisa tu equipo en tu hogar.",
            f"¿Tu {s1} Samsung dejó de funcionar en {nom}? Te ayudamos con el diagnóstico y la reparación, sin que tengas que mover el equipo.",
            f"Reparamos y damos mantenimiento a {s2} Samsung en {nom}, en zonas como {z3} y alrededores."])
        nota = pick(f"n|{c['s']}|{sv}", [
            f"Atendemos {nom} y sus zonas: {', '.join(c['zonas'])}.", f"Hacemos visitas en {', '.join(c['zonas'][:5])} y otros sectores de {nom}.", f"Si estás en {z3} u otro sector de {nom}, escríbenos y coordinamos la visita."])
        msg = f"Hola, necesito servicio técnico para mi {s1} Samsung en {nom}"
        preg = [(f"¿Reparan {s2} Samsung en {nom}?", f"Sí. Atendemos {s2} Samsung en {nom} con visita a domicilio; escríbenos por WhatsApp para coordinar."),
                (f"¿Cuánto cuesta reparar una {s1} Samsung en {nom}?" if sv != "tv" else f"¿Cuánto cuesta reparar un {s1} Samsung en {nom}?", "Depende de la falla y del repuesto. Primero se hace el diagnóstico y te confirmamos el valor antes de reparar."),
                (f"¿Van a domicilio en {nom}?", f"Sí, atendemos en tu casa en {z3} y otras zonas de {nom}."),
                (f"¿Qué líneas Samsung atienden?", f"{S['lineas'].capitalize()}."),
                ("¿Cómo agendo la visita?", f"Escríbenos por WhatsApp al {wa_vis(pk)} o usa el formulario de solicitud de visita.")] + faq_cs(c, sv) + preguntas_ia(c, f"aq|{c['s']}|{sv}", 2)
        otros = [x for x in SERV_PAIS[pk] if x != sv]
        veci = [x for x in CIU_PAIS[pk] if x is not c][:6]
        cuerpo = (hero_simple(f"{nom} · {P['nombre']}", f"Reparación de {s2} Samsung en {nom}", f"Servicio técnico a domicilio para {s2} Samsung en {nom}, {c['dep']}.", acciones(pk, msg))
                  + qa(f"¿Reparan {s2} Samsung en {nom}?", f"Sí. Reparamos y damos mantenimiento a {esc(s2)} Samsung en <b>{esc(nom)}</b> ({esc(z3)} y más) con visita a domicilio. Escríbenos, hacemos el diagnóstico y te confirmamos el valor antes de reparar.",
                       [("Ciudad", f"{nom}, {P['nombre']}"), ("Equipo", cap(s2) + " Samsung"), ("Atención", "A domicilio" + (" (cobertura ampliada)" if c["amp"] else "")), ("WhatsApp", wa_vis(pk))])
                  + seccion(f"{esc(cap(s2))} Samsung en {esc(nom)}", f"<p>{esc(intro)}</p><p>{esc(nota + nota_amp(c))}</p><p>Líneas Samsung que atendemos: {esc(S['lineas'])}.</p>")
                  + seccion(f"Fallas que reparamos en {esc(s2)} Samsung", "<ul class=\"spec-list\">" + "".join(f"<li>Tu {esc(s1)} {esc(x)}.</li>" for x in S["sintomas"]) + "</ul>", alt=True)
                  + bloque_local(c, sv, f"bl|{c['s']}|{sv}") + bloque_snippets(c, f"ss|{c['s']}|{sv}", 1, False) + bloque_mitos(f"mt|{c['s']}|{sv}", [sv], 1)
                  + seccion("Qué revisa el técnico", "<ul class=\"spec-list\">" + "".join(f"<li>{esc(x)}</li>" for x in S["revisa"]) + "</ul>" + (f'<p style="margin-top:14px">Si quieres adelantar algo: <a href="{R_G(guias_de(sv)[0], pk)}">guía de fallas de {esc(s2)} Samsung</a>.</p>' if guias_de(sv) else ""))
                  + seccion(f"Sectores de {esc(nom)} donde damos servicio", '<div class="city-tags">' + "".join(zlink(c, z) for z in c["zonas"]) + "</div>")
                  + faq_html(preg, f"Preguntas sobre {s2} Samsung en {nom}")
                  
                  + seccion("Más información", '<div class="city-tags">' + f'<a href="{R_CIU(c)}">Servicio técnico Samsung en {esc(nom)}</a><a href="{R_PAIS(pk)}">Servicio en {esc(P["nombre"])}</a><a href="{R_SERV(pk, sv)}">{esc(cap(s2))} Samsung en {esc(P["nombre"])}</a>'
                            + "".join(f'<a href="{R_G(g, pk)}">{esc(g["tit"])}</a>' for g in guias_de(sv)[:3]) + "".join(f'<a href="{R_CS(v, sv)}">{esc(cap(s2))} Samsung en {esc(v["n"])}</a>' for v in veci) + "</div>"))
        pagina(R_CS(c, sv), tit, f"Reparación de {s2} Samsung en {nom}, {P['nombre']}: servicio técnico a domicilio, diagnóstico primero y valor confirmado antes de reparar.",
               f"reparacion {s2} samsung {nom.lower()}, servicio tecnico {s2} samsung {nom.lower()}, tecnico {s1} samsung {nom.lower()}", [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), (nom, R_CIU(c)), (cap(s2), None)], cuerpo, preg,
               [{"@type": "Service", "name": f"Reparación de {s2} Samsung en {nom}", "serviceType": f"Reparación de {s2}", "provider": {"@id": f"{DOMINIO}/#negocio"}, "areaServed": {"@type": "City", "name": nom}}], prio="0.6", pk=pk, tipo="ciudades", ctx=c, compacto=True)

# ------------------------------------------------------------------ página de cada ciudad
for c in CIU:
    pk = c["pk"]; P = PAISES[pk]; nom = c["n"]
    tit = pick(f"c|{c['s']}", [f"Soporte Técnico Samsung en {nom}", f"Soporte Samsung en {nom} | A domicilio", f"Servicio técnico Samsung en {nom} | Soporte técnico", f"Técnico Samsung en {nom} | Soporte Técnico"])
    if SOLO:
        tit = f"Servicio técnico Samsung en {nom} | A domicilio"
    if len(tit) > 66:
        tit = f"Soporte técnico Samsung en {nom}"
    if len(tit) > 66:
        tit = f"Servicio técnico Samsung en {nom}"
    nombres = ", ".join(pal(pk, s)[1] for s in SERV_PAIS[pk])
    preg = [(f"¿Hay servicio técnico Samsung en {nom}?", f"Sí. Atendemos {nombres} Samsung en {nom} con visita a domicilio."),
            (f"¿Qué electrodomésticos Samsung reparan en {nom}?", f"{cap(nombres)}."),
            ("¿Cómo pido una visita?", f"Por WhatsApp al {wa_vis(pk)} o desde el formulario de solicitud de visita."), ("¿Cuánto cuesta?", "Se cotiza después del diagnóstico; te confirmamos el valor antes de reparar.")] + preguntas_ia(c, f"ac|{c['s']}", 4)
    msg = f"Hola, necesito servicio técnico Samsung en {nom}"
    cuerpo = (hero_simple(f"{nom} · {P['nombre']}", f"Soporte técnico Samsung en {nom}", f"Reparación y mantenimiento de línea blanca Samsung a domicilio en {nom}, {c['dep']}.", acciones(pk, msg))
              + qa(f"¿Hay servicio técnico Samsung en {nom}?", f"Sí. En <b>{esc(nom)}</b> reparamos {esc(nombres)} Samsung a domicilio, en zonas como {esc(zonas_txt(c, 4))}. Escríbenos por WhatsApp, hacemos el diagnóstico y te confirmamos el valor antes de reparar.",
                   [("Ciudad", f"{nom}, {P['nombre']}"), ("Equipos", f"{len(SERV_PAIS[pk])} tipos"), ("Atención", "A domicilio"), ("WhatsApp", wa_vis(pk))])
              + seccion(f"Sectores de {esc(nom)} que atendemos", '<div class="city-tags">' + "".join(zlink(c, z, f"Servicio técnico Samsung en {z}") for z in c["zonas"]) + f'<a href="{R_MANT(c)}">Mantenimiento según el clima de {esc(nom)}</a></div>')
              + seccion(f"{esc(nom)}: clima, electricidad y electrodomésticos", f"<p>{esc(parrafo_clima(c, c['zonas'][0], uno('cs|' + c['s'], SERV_PAIS[pk]), 'cp|' + c['s']))}</p><p>{esc('En ' + nom + ' la red eléctrica es de ' + VOLT[pk][0] + ' a ' + VOLT[pk][1] + '. ' + cap(CLIMA[c['s']]['riesgo']) + ': por eso recomendamos protector de voltaje y mantenimiento preventivo.')}</p>"
                        + f'<p><a href="{R_MANT(c)}">Guía de mantenimiento para {esc(nom)}</a> · <a href="{R_VOLT(pk)}">Voltaje en {esc(P["nombre"])}</a></p>')
              + bloque_snippets(c, f"sc|{c['s']}", 3, True)
              + seccion("Fallas más comunes", "<ul class=\"spec-list\">" + "".join(f'<li><a href="{R_G(g, pk)}">{esc(g["tit"])}</a></li>' for g in mix("fm|" + c["s"], GUIAS_PK(pk), 8)) + "</ul>", alt=True)
              + faq_html(preg) + ("" if SOLO else seccion("Otras ciudades", '<div class="city-tags">' + "".join(f'<a href="{R_CIU(v)}">{esc(v["n"])}</a>' for v in CIU_PAIS[pk] if v is not c) + f'</div><p style="margin-top:12px"><a href="{R_PAIS(pk)}">Servicio técnico Samsung en {esc(P["nombre"])}</a></p>')))
    pagina(R_CIU(c), tit, f"Soporte técnico Samsung en {nom}, {P['nombre']}: {nombres}. Visita a domicilio, diagnóstico primero y valor confirmado antes de reparar.", f"centro de servicio tecnico samsung {nom.lower()}, centro de servicio samsung {nom.lower()}, servicio tecnico samsung {nom.lower()}, tecnico samsung {nom.lower()}, reparacion electrodomesticos samsung {nom.lower()}",
           [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), (nom, None)], cuerpo, preg,
           [{"@type": "Service", "name": f"Servicio técnico Samsung en {nom}", "provider": {"@id": f"{DOMINIO}/#negocio"}, "areaServed": {"@type": "City", "name": nom, "containedInPlace": {"@type": "Country", "name": P["nombre"]}}}], prio="0.8", pk=pk, tipo="ciudades", ctx=c)

# ------------------------------------------------------------------ países
for pk, P in PAISES.items():
    cs = CIU_PAIS[pk]; nombres = ", ".join(pal(pk, s)[1] for s in SERV_PAIS[pk]); ciudades_txt = ", ".join(c["n"] for c in cs[:10]) + (f" y {len(cs) - 10} ciudades más" if len(cs) > 10 else "")
    preg = [(f"¿Hay servicio técnico Samsung en {P['nombre']}?", f"Sí, atendemos en {ciudades_txt}: {nombres} Samsung a domicilio."), (f"¿Cómo se dice «refrigerador» en {P['nombre']}?", f"En {P['nombre']} se usa «{pal(pk, 'nevera')[0]}»; por eso nuestras páginas usan ese término."),
            ("¿Cómo pido una visita?", f"Por WhatsApp al {wa_vis(pk)} o con el formulario de solicitud."), ("¿Cuánto cuesta?", "Se cotiza tras el diagnóstico; te confirmamos el valor antes de reparar.")]
    cuerpo = (hero_simple(f"{P['bandera']} {P['nombre']}", f"Soporte técnico Samsung en {P['nombre']}", f"Reparación de {nombres} Samsung a domicilio en {ciudades_txt}.", acciones(pk, f"Hola, necesito servicio técnico Samsung en {P['nombre']}").replace('</div>', '<button type="button" class="st-btn" data-geo>Usar mi ubicación</button></div><p class="st-aviso" data-geo-msg style="color:#d5dcff">Con tu permiso abrimos la página de tu ciudad. Tu ubicación solo se usa en tu navegador.</p>', 1))
              + seccion(f"Ciudades de {esc(P['nombre'])} donde damos servicio", '<div class="st-paises">' + "".join(f'<a class="st-pais" href="{R_CIU(c)}"><h3><span class="st-flag">{P["bandera"]}</span>{esc(c["n"])}</h3><div class="city-tags">' + "".join(f"<span>{esc(z)}</span>" for z in c["zonas"][:4]) + '</div><span class="st-btn st-go">Ver servicio técnico →</span></a>' for c in cs) + "</div>")
              + qa(f"¿Hay servicio técnico Samsung en {P['nombre']}?", f"Sí. En {esc(P['nombre'])} atendemos {esc(ciudades_txt)}: reparamos {esc(nombres)} Samsung a domicilio. Escríbenos por WhatsApp para coordinar la visita.", [("País", P["nombre"]), ("Ciudades", str(len(cs))), ("WhatsApp", wa_vis(pk))])
              + faq_html(preg))
    pagina(R_PAIS(pk), f"Soporte Técnico Samsung en {P['nombre']}", f"Soporte técnico Samsung en {P['nombre']}: {nombres} en {ciudades_txt}. Visita a domicilio y valor confirmado antes de reparar.", f"centro de servicio tecnico samsung {P['nombre'].lower()}, servicio tecnico samsung {P['nombre'].lower()}, reparacion electrodomesticos samsung {P['nombre'].lower()}",
           [("Inicio", "index.html"), (P["nombre"], None)], cuerpo, preg, [], prio="0.9", pk=pk, tipo="paises", ctx=cs[0] if len(cs) == 1 else None)

# ------------------------------------------------------------------ servicios, uno por país (cada país con sus ciudades y su vocabulario)
for pk, P in PAISES.items():
    cs = CIU_PAIS[pk]
    for sv in SERV_PAIS[pk]:
        S = SERVICIOS[sv]; s1, s2 = pal(pk, sv)
        ciu_clima = [c for c in cs if not c["amp"]][:3] or cs[:3]
        efectos = " ".join(f"En {c['n']}, {efecto_de(c, sv)}." for c in ciu_clima[:2])
        preg = [(f"¿Reparan {s2} Samsung en {P['nombre']}?", f"Sí: {S['lineas']}. Visita a domicilio en " + ", ".join(c["n"] for c in cs[:8]) + (" y más ciudades." if len(cs) > 8 else ".")),
                (f"¿Cuánto cuesta reparar una {s1} Samsung en {P['nombre']}?" if sv != "tv" else f"¿Cuánto cuesta reparar un {s1} Samsung en {P['nombre']}?", "Depende de la falla y el repuesto; primero el diagnóstico y te confirmamos el valor antes de reparar."),
                ("¿Cómo agendo?", f"Por WhatsApp al {wa_vis(pk)} o con el formulario de solicitud de visita.")]
        cuerpo = (hero_simple(f"{P['nombre']}", f"Servicio técnico de {s2} Samsung en {P['nombre']}", f"Diagnóstico y reparación a domicilio de {s2} Samsung en {len(cs)} ciudades de {P['nombre']}.", acciones(pk, f"Hola, necesito servicio técnico para mi {s1} Samsung en {P['nombre']}"))
                  + qa(f"¿Reparan {s2} Samsung en {P['nombre']}?", f"Sí. Reparamos {esc(s2)} Samsung ({esc(S['lineas'])}) a domicilio en {esc(P['nombre'])}. Escríbenos por WhatsApp: hacemos el diagnóstico y te confirmamos el valor antes de reparar.", [("Equipo", cap(s2) + " Samsung"), ("País", P["nombre"]), ("Atención", "A domicilio"), ("WhatsApp", wa_vis(pk))])
                  + seccion(f"{esc(cap(s2))} Samsung: ciudades de {esc(P['nombre'])}", '<div class="city-tags">' + "".join(f'<a href="{R_CS(c, sv)}">{esc(cap(s2))} Samsung en {esc(c["n"])}</a>' for c in cs) + "</div>")
                  + seccion("Fallas que reparamos", f'<div class="st-split"><div class="st-foto">{foto_serv(sv, 320)}</div><ul class="spec-list" style="margin:0">' + "".join(f"<li>Tu {esc(s1)} {esc(x)}.</li>" for x in S["sintomas"]) + "</ul></div>", alt=True)
                  + seccion("Qué revisa el técnico", "<ul class=\"spec-list\">" + "".join(f"<li>{esc(x)}</li>" for x in S["revisa"]) + "</ul>" + f"<p>{esc(efectos)}</p>")
                  + (seccion("Guías de fallas", '<div class="city-tags">' + "".join(f'<a href="{R_G(g, pk)}">{esc(g["tit"])}</a>' for g in guias_de(sv)) + "</div>", alt=True) if guias_de(sv) else "") + faq_html(preg))
        pagina(R_SERV(pk, sv), f"Servicio técnico de {s2} Samsung en {P['nombre']}", f"Reparación de {s2} Samsung a domicilio en {P['nombre']} ({S['lineas']}). Diagnóstico primero y valor confirmado antes de reparar.", f"servicio tecnico {s2} samsung {P['nombre'].lower()}, reparacion {s2} samsung {P['nombre'].lower()}",
               [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), (cap(s2), None)], cuerpo, preg, [{"@type": "Service", "name": f"Servicio técnico de {s2} Samsung en {P['nombre']}", "provider": {"@id": f"{DOMINIO}/#negocio"}, "areaServed": {"@type": "Country", "name": P["nombre"]}}], prio="0.8", pk=pk, tipo="paises")

# ------------------------------------------------------------------ guías de fallas, una colección propia por país
from st_clima import VOLT
_VOC = {"nevera": ("nevera", "neveras"), "lava": ("lavadora", "lavadoras"), "seca": ("secadora", "secadoras"), "lavaplatos": ("lavaplatos", "lavavajillas")}


def loc(t, pk):
    """Adapta el vocabulario de un texto escrito en español neutro al del país (heladera, refrigeradora, lavarropas…)."""
    for sv, (s_, p_) in _VOC.items():
        n1, n2 = pal(pk, sv)
        if (n1, n2) == (s_, p_):
            continue
        t = re.sub(rf"\b{p_}\b", n2, t); t = re.sub(rf"\b{p_.capitalize()}\b", n2.capitalize(), t)
        t = re.sub(rf"\b{s_}\b", n1, t); t = re.sub(rf"\b{s_.capitalize()}\b", n1.capitalize(), t)
    if pal(pk, "cocina")[0] != "estufa":
        t = re.sub(r"\bestufas\b", "cocinas", t); t = re.sub(r"\bestufa\b", "cocina", t); t = re.sub(r"\bEstufas\b", "Cocinas", t)
    return t


LOCAL_G = ["En {pais} la red eléctrica es de {v0} y {v1}: antes de culpar al equipo, confirma que el voltaje de tu casa sea estable y que el enchufe tenga buen contacto.",
           "Atendemos esta falla en {ciu} con visita a domicilio. Si prefieres confirmar primero, escribe al {wa} con la foto del código o del problema.",
           "En {pais} muchos clientes nos escriben por este mismo problema. Con el modelo exacto y una foto de la etiqueta el diagnóstico es más rápido.",
           "Si vives en {ciu} o en otra ciudad de {pais}, coordinamos la visita por WhatsApp ({wa}) y el valor se confirma antes de reparar.",
           "Un corte de luz o un pico de voltaje es una causa frecuente en {pais} ({v0}). Si el problema apareció después de uno, cuéntalo al técnico."]


def guia_pais(g, pk):
    P = PAISES[pk]; cs = CIU_PAIS[pk]; v = VOLT[pk]; sv = g["serv"]
    tit = loc(g["tit"], pk); desc = loc(g["desc"], pk); res = loc(g["res"], pk); cuerpo_g = loc(g["cuerpo"], pk); preg = [(loc(q, pk), loc(a, pk)) for q, a in g["preg"]]
    preg = [(q, a_.replace("En Costa Rica, sí, a domicilio.", "Sí, a domicilio en " + (CIU[0]["n"] if SOLO else P["nombre"]) + ".")) for q, a_ in preg]
    otros = [x for x in mix(f"og|{pk}|{g['slug']}", [x for x in GUIAS_PK(pk) if x is not g], 4)]
    f = dict(pais=P["nombre"], v0=v[0], v1=v[1], ciu=", ".join(c["n"] for c in mix(f"gc|{pk}|{g['slug']}", cs, 3)), wa=wa_vis(pk))
    local = "<p>" + esc(uno(f"gl|{pk}|{g['slug']}", LOCAL_G).format(**f)) + "</p>"
    hub = (f'<p><a href="{R_SERV(pk, sv)}">Servicio técnico de {esc(pal(pk, sv)[1])} Samsung en {esc(P["nombre"])}</a></p>' if sv in SERV_PAIS[pk] else "")
    cuerpo = (hero_simple(f"{P['bandera']} Guía de fallas · {P['nombre']}", tit, desc, acciones(pk, f"Hola, mi equipo Samsung tiene este problema: {tit}"))
              + qa(tit, esc(res)) + seccion(esc(tit), '<div class="prose">' + cuerpo_g + "</div>")
              + seccion(f"¿Prefieres que lo revise un técnico en {esc(P['nombre'])}?", local + hub + acciones(pk, f"Hola, necesito revisar mi equipo Samsung: {tit}") + '<h3 style="margin:22px 0 10px">Ciudades donde atendemos</h3><div class="city-tags">' + "".join(f'<a href="{R_CIU(c)}">{esc(c["n"])}</a>' for c in cs) + "</div>", alt=True)
              + faq_html(preg) + seccion("Sigue leyendo", '<div class="city-tags">' + "".join(f'<a href="{R_G(o, pk)}">{esc(loc(o["tit"], pk))}</a>' for o in otros) + "</div>"))
    art = {"@type": "Article", "headline": tit, "description": desc, "inLanguage": P["cod"], "datePublished": HOY, "dateModified": HOY, "author": {"@type": "Organization", "name": NOMBRE}, "publisher": {"@id": f"{DOMINIO}/#negocio"}}
    pagina(R_G(g, pk), f"{tit} | {P['nombre']}", desc, tit.lower() + f", samsung, {P['nombre'].lower()}", [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), ("Guías", R_GUIAS(pk)), (tit, None)], cuerpo, preg, [art], prio="0.7", pk=pk, tipo="guias")


for pk in PAISES:
    for g in GUIAS_PK(pk):
        guia_pais(g, pk)



# ------------------------------------------------------------------ selector de país (solo la portada lo usa)
def selector_paises():
    return '<div class="st-paises">' + "".join(
        f'<a class="st-pais" href="{R_PAIS(pk)}"><h3><span class="st-flag">{P["bandera"]}</span>{esc(P["nombre"])}</h3><div class="city-tags">' + "".join(f"<span>{esc(c['n'])}</span>" for c in CIU_PAIS[pk][:3]) + f'</div><span class="st-btn st-go">Ver {esc(P["nombre"])} →</span></a>' for pk, P in PAISES.items()) + "</div>"


# ------------------------------------------------------------------ por país: portada de guías, quiénes somos, contacto, solicitar visita
def fig(img, alt, pie=""):
    return f'<figure style="margin:0"><img src="img/{img}.webp" alt="{esc(alt)}" width="1024" height="572" loading="lazy" style="width:100%;height:auto;border-radius:16px">' + (f'<figcaption style="color:#5a6873;font-size:14px;margin-top:8px">{esc(pie)}</figcaption>' if pie else "") + "</figure>"


def _ol(l):
    return '<ol class="vl">' + "".join(f"<li>{esc(x)}</li>" for x in l) + "</ol>"


for pk, P in PAISES.items():
    cs = CIU_PAIS[pk]; ciu_txt = ", ".join(c["n"] for c in cs[:12]) + (f" y {len(cs) - 12} más" if len(cs) > 12 else "")
    eq = ", ".join(pal(pk, s)[1] for s in SERV_PAIS[pk])
    # guías
    pagina(R_GUIAS(pk), f"Guías de fallas Samsung en {P['nombre']}", f"Guías prácticas de fallas en {eq} Samsung en {P['nombre']}: códigos de error, causas y qué hacer antes de llamar al técnico.", f"guias fallas samsung {P['nombre'].lower()}, codigos error lavadora samsung",
           [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), ("Guías", None)], hero_simple(f"{P['bandera']} Guías · {P['nombre']}", f"Guías de fallas de electrodomésticos Samsung en {P['nombre']}", "Códigos de error, causas y qué hacer antes de llamar al técnico.")
           + qa(f"¿Qué hago si mi electrodoméstico Samsung falla en {P['nombre']}?", loc("Revisa la guía de tu falla: muchos problemas (códigos 4E, 5E, UE, dE, LE en lavadoras; escarcha o falta de frío en neveras) tienen pasos de revisión. Si persiste, pide una visita técnica.", pk) + f" Atendemos en {esc(ciu_txt)}.")
           + seccion("Todas las guías", '<div class="city-tags">' + "".join(f'<a href="{R_G(g, pk)}">{esc(loc(g["tit"], pk))}</a>' for g in GUIAS_PK(pk)) + "</div>")
           + seccion("Más guías", '<div class="city-tags">' + f'<a href="{R_COD_LISTA(pk)}">Códigos de error de lavadoras Samsung</a>' + "".join(f'<a href="{R_MOD(pk, sv)}">Cómo leer el modelo de tu {esc(pal(pk, sv)[0])} Samsung</a>' for sv in SERV_PAIS[pk]) + "</div>", alt=True), [], [], prio="0.7", pk=pk, tipo="guias")
    # quiénes somos
    pq = [("¿Son el servicio oficial de Samsung?", "No: somos un servicio técnico especializado independiente. Samsung es una marca de Samsung Electronics Co., Ltd."), (f"¿Dónde atienden en {P['nombre']}?", f"En {ciu_txt}."), ("¿Cómo trabajan?", "Diagnóstico a domicilio y valor confirmado antes de reparar.")]
    pagina(R_INST(pk, "quienes-somos"), f"Quiénes somos | Servicio técnico Samsung en {P['nombre']}", f"Servicio técnico especializado en electrodomésticos Samsung en {P['nombre']}: cómo trabajamos y qué reparamos.", f"quienes somos servicio tecnico samsung {P['nombre'].lower()}",
           [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), ("Quiénes somos", None)],
           hero_simple(f"{P['bandera']} Quiénes somos", f"Técnicos especializados en Samsung en {P['nombre']}", f"Reparamos {eq}.") + qa(f"¿Quiénes somos en {P['nombre']}?", f"Un equipo de técnicos especializados en electrodomésticos Samsung que atiende a domicilio en {esc(ciu_txt)}. Somos independientes: no somos Samsung Electronics ni su canal oficial de soporte.")
           + seccion("Cómo trabajamos", _ol(["Escribes por WhatsApp con el equipo, el modelo y la falla.", "Coordinamos la visita a domicilio.", "El técnico hace el diagnóstico y te confirma el valor antes de reparar.", "Reparamos y probamos el equipo contigo."]))
           + seccion(f"Atención en {esc(P['nombre'])}", fig("atencion-al-cliente-servicio-samsung", f"Atención al cliente del servicio técnico Samsung en {P['nombre']}", "Te atendemos por WhatsApp y coordinamos la visita.") + "<br>" + fig("tecnico-samsung-saluda-en-la-puerta", f"Técnico Samsung llegando a domicilio en {P['nombre']}"), alt=True)
           + faq_html(pq), pq, [{"@type": "AboutPage", "name": "Quiénes somos", "about": {"@id": f"{DOMINIO}/#negocio"}}], prio="0.5", pk=pk, tipo="guias")
    # contacto
    pagina(R_INST(pk, "contacto"), f"Contacto | Servicio técnico Samsung en {P['nombre']}", f"Escríbenos por WhatsApp al {wa_vis(pk)} para solicitar servicio técnico Samsung a domicilio en {P['nombre']}.", f"contacto servicio tecnico samsung {P['nombre'].lower()}",
           [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), ("Contacto", None)],
           hero_simple(f"{P['bandera']} Contacto", f"Escríbenos por WhatsApp en {P['nombre']}", "Te respondemos para coordinar tu visita.") + qa(f"¿Cómo contacto al servicio técnico Samsung en {P['nombre']}?", f"Escribe por WhatsApp al {esc(wa_vis(pk))} o usa el formulario de solicitud de visita.")
           + seccion("Canales", '<ul class="spec-list">' + f'<li>{P["bandera"]} <b>WhatsApp {esc(P["nombre"])}:</b> <a href="{wa_link(pk, f"Hola, necesito servicio técnico Samsung en {P['nombre']}")}" target="_blank" rel="noopener">{esc(wa_vis(pk))}</a></li>' + "</ul>" + acciones(pk, f"Hola, necesito servicio técnico Samsung en {P['nombre']}")) + seccion("Así es la visita", fig("tecnico-samsung-entrega-orden-de-servicio", f"Técnico Samsung entregando la orden de servicio en {P['nombre']}"), alt=True),
           [], [{"@type": "ContactPage", "name": "Contacto", "about": {"@id": f"{DOMINIO}/#negocio"}}], prio="0.5", pk=pk, tipo="guias")
    # solicitar visita (solo ciudades y WhatsApp de este país)
    opts_e = "".join(f'<option>{esc(cap(pal(pk, s)[0]))}</option>' for s in SERV_PAIS[pk])
    opts_c = "".join(f'<option>{esc(c["n"])}</option>' for c in cs)
    form = (f'<form class="st-form" id="sv-form" novalidate><input class="st-hp" name="web" tabindex="-1" autocomplete="off" aria-hidden="true"><label>Nombre<input name="nombre" required maxlength="80" autocomplete="name"></label><label>Celular / WhatsApp<input name="tel" type="tel" required maxlength="30" autocomplete="tel"></label>'
            f'<label>Correo (opcional)<input name="email" type="email" maxlength="100"></label><input type="hidden" name="pais" id="sv-pais" value="{esc(P["nombre"])}"><label>Ciudad<select name="ciudad" id="sv-ciudad">{opts_c}</select></label>'
            f'<label>Equipo Samsung<select name="equipo">{opts_e}</select></label><label>Modelo (opcional)<input name="modelo" maxlength="60" placeholder="Ej. RF28T5001SR"></label><label>¿Qué le pasa?<textarea name="problema" maxlength="600" placeholder="Cuéntanos la falla o el código de error"></textarea></label>'
            '<button class="st-btn sol" type="submit">Solicitar visita</button><div id="sv-res" aria-live="polite"></div></form>'
            f'<script>window.SV_CIU={json.dumps({P["nombre"]: [c["n"] for c in cs]}, ensure_ascii=False)};window.SV_WA={json.dumps({P["nombre"]: wa_num(pk)}, ensure_ascii=False)};</script><script src="solicitar.js" defer></script>')
    pagina(R_SOL(pk), f"Solicitar visita | Servicio técnico Samsung en {P['nombre']}", f"Pide una visita a domicilio para tu electrodoméstico Samsung en {P['nombre']}: cuéntanos el equipo, la ciudad y la falla, y te contactamos.", f"solicitar visita tecnico samsung {P['nombre'].lower()}",
           [("Inicio", "index.html"), (P["nombre"], R_PAIS(pk)), ("Solicitar visita", None)],
           hero_simple(f"{P['bandera']} Solicitar visita", f"Pide tu visita técnica en {P['nombre']}", "Cuéntanos el equipo y la falla; te contactamos para coordinar.") + qa(f"¿Cómo pido una visita técnica Samsung en {P['nombre']}?", f"Llena el formulario o escríbenos por WhatsApp al {esc(wa_vis(pk))} con el equipo, el modelo y la falla. Coordinamos la visita y te confirmamos el valor tras el diagnóstico.")
           + seccion("Formulario de solicitud", form + '<p class="st-aviso">Tus datos se usan solo para contactarte por esta solicitud.</p>'), [], [], prio="0.7", pk=pk, tipo="guias")

(OUT / "404.html").write_text("<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><meta name='robots' content='noindex'><title>Página no encontrada</title></head><body style='font-family:sans-serif;padding:40px'><h1>Página no encontrada</h1><p><a href='/'>Ir al inicio</a></p></body></html>", encoding="utf-8")

# ------------------------------------------------------------------ portada (solo para elegir país)
paises_html = selector_paises()
FOTOS_HERO = [("nevera-family-hub-m.webp", "Nevera Samsung"), ("lavadora-superior-m.webp", "Lavadora Samsung"), ("secadora-m.webp", "Secadora Samsung"), ("torre-lavado-m.webp", "Torre de lavado y secado Samsung")]
hero = ('<section class="aq-hero compacto" id="inicio"><div class="wrap"><div><span class="kicker">Samsung · línea blanca</span><h1>Soporte técnico Samsung a domicilio</h1>'
        '<p class="lead">Neveras, lavadoras, secadoras, lavavajillas, estufas, hornos y microondas Samsung. Elige tu país, tu ciudad y el equipo.</p>'
        + acciones(None, "Hola, necesito servicio técnico para mi electrodoméstico Samsung").replace('</div>', '<button type="button" class="st-btn" data-geo>Usar mi ubicación</button></div><p class="st-aviso" data-geo-msg style="color:#d5dcff">Tu ubicación solo se usa en tu navegador para llevarte a tu ciudad.</p>', 1) + '</div><div class="st-hero-art">' + "".join(f'<span><img src="img/{f}" alt="{esc(a)}" loading="eager" width="150" height="150"></span>' for f, a in FOTOS_HERO) + '</div></div></section>')
pasos = '<div class="st-pasos"><div class="st-paso"><b>Escríbenos</b>Cuéntanos el equipo, el modelo y la falla por WhatsApp o con el formulario.</div><div class="st-paso"><b>Visita a domicilio</b>Coordinamos el día y el técnico revisa tu equipo en tu casa.</div><div class="st-paso"><b>Valor claro</b>Te confirmamos el valor antes de reparar. Sin sorpresas.</div></div>'
filtros = '<div class="st-filtros">' + "".join(f'<a href="https://filtrodeaguasamsung.com/" target="_blank" rel="noopener"><img src="img/{k}-400.webp" alt="{esc(a)}" loading="lazy" width="150" height="130">{esc(a)}</a>' for k, a in FILTROS_IMG if (OUT / "img" / f"{k}-400.webp").exists()) + "</div>"
preg_home = [("¿Reparan electrodomésticos Samsung a domicilio?", "Sí: neveras, lavadoras, secadoras, lavavajillas, estufas, hornos y microondas; en Costa Rica también televisores."), ("¿Cómo encuentro mi ciudad?", "Elige tu país y entra a la página de tu ciudad."),
             ("¿Cuánto cuesta?", "Depende de la falla; primero el diagnóstico y te confirmamos el valor antes de reparar."), ("¿Cómo pido la visita?", "Por WhatsApp o con el formulario."), ("¿Son el servicio oficial de Samsung?", "No, somos un servicio técnico especializado independiente.")]
cuerpo_home = (hero + '<div id="paises"></div>' + seccion("¿En qué país estás?", paises_html, sub="Elige tu país: cada uno tiene su propia página con sus ciudades, sus equipos y su WhatsApp.")
               + panel_equipos(None, None, "Electrodomésticos Samsung que reparamos").replace('class="aq-sec estante-top st-equipos"', 'class="aq-sec alt st-equipos"')
               + qa("¿Dónde hay servicio técnico Samsung a domicilio?", "Elige tu país: en cada uno atendemos las ciudades que verás en su página, con neveras, lavadoras, secadoras, lavavajillas, estufas, hornos y microondas Samsung. Visita a domicilio y valor confirmado antes de reparar.", [("Atención", "A domicilio"), ("Diagnóstico", "Primero"), ("Valor", "Confirmado antes de reparar")])
               + seccion("Cómo funciona", pasos) + faq_html(preg_home))
pagina("index.html", "Soporte Técnico Samsung | A Domicilio", "Soporte técnico Samsung a domicilio: neveras, lavadoras, secadoras, lavavajillas, estufas, hornos y microondas. Elige tu país y tu ciudad.", "centro de servicio tecnico samsung, servicio tecnico samsung, reparacion electrodomesticos samsung, tecnico samsung a domicilio",
       [("Inicio", None)], cuerpo_home, preg_home, [], prio="1.0", tipo="paises")

exec(open(AQUI / "st_extra.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra2.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra3.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra4.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra5.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra6.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra7.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra8.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra9.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra10.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra11.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra12.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra13.py", encoding="utf-8").read())
exec(open(AQUI / "st_extra14.py", encoding="utf-8").read())
exec(open(AQUI / "st_blog.py", encoding="utf-8").read())
exec(open(AQUI / "st_salida.py", encoding="utf-8").read())
