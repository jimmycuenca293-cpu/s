# SEO local del área metropolitana (Bucaramanga): páginas propias de Floridablanca, Girón y Piedecuesta (municipios, no barrios),
# un hub del área metropolitana y un bloque de búsquedas frecuentes en la portada. Solo para sitios con SOLO_CFG[...]["metro"].
if SOLO and SOLO_CFG[SOLO].get("metro"):
    _c = CIU[0]; _pk = _c["pk"]; _P = PAISES[_pk]; _nom = _c["n"]; _wa = wa_vis(_pk); _dep = _c["dep"]
    METRO = SOLO_CFG[SOLO]["metro"]            # {slug: (nombre, [sectores], dato local)}
    R_AM = f"{_pk}/{_c['d']}/area-metropolitana/index.html"
    R_MU = lambda s: f"{_pk}/{_c['d']}/{s}/index.html"
    _eq_links = lambda: "".join(f'<a href="{R_CS(_c, s_)}">{esc(cap(pal(_pk, s_)[1]))} Samsung en {esc(_nom)}</a>' for s_ in SERV_PAIS[_pk])
    _eq_txt = ", ".join(pal(_pk, s_)[1] for s_ in SERV_PAIS[_pk])
    for _ms, (mn, sect, dato) in METRO.items():
        h1 = f"Servicio técnico Samsung en {mn}"; tit = f"{h1} | {_nom}"
        preg = [(f"¿Hay servicio técnico Samsung a domicilio en {mn}?", f"Sí. Atendemos {mn} con visita a domicilio. Escribe al {_wa} con tu barrio, el equipo y la falla, y coordinamos la visita."),
                (f"¿Qué electrodomésticos Samsung reparan en {mn}?", f"{cap(_eq_txt)}."),
                (f"¿Cobran la visita en {mn}?", "El valor se confirma por WhatsApp antes de ir, según el equipo y la zona. El técnico diagnostica y te informa el costo antes de reparar."),
                (f"¿Tengo que llevar el equipo a Bucaramanga?", f"No. El técnico va a tu casa en {mn}. Si la reparación necesita una pieza o un taller, te lo explica antes de continuar."),
                (f"¿Cómo pido la visita en {mn}?", f"Por WhatsApp al {_wa}: envía el barrio, la marca y el modelo del equipo, y una foto de la etiqueta si puedes.")]
        cuerpo = (hero_simple(f"{mn} · {_dep}", h1, f"Visita a domicilio para neveras, lavadoras, secadoras y más en {mn}, parte del área metropolitana de {_nom}.", acciones(_pk, f"Hola, necesito servicio técnico Samsung en {mn}"))
                  + qa(f"¿Hay técnico Samsung a domicilio en {mn}?", f"Sí. Atendemos <b>{esc(mn)}</b> y el resto del área metropolitana de {esc(_nom)}. Escribe al {esc(_wa)} con tu barrio y coordinamos la visita; el valor se confirma antes de reparar.",
                       [("Municipio", mn), ("Departamento", _dep), ("Atención", "A domicilio"), ("WhatsApp", _wa)])
                  + seccion(f"Atención en {esc(mn)}", f"<p>{esc(dato)}</p><p>Si tu equipo Samsung falla en {esc(mn)}, no necesitas ir hasta {esc(_nom)}: coordinamos la visita en tu casa o apartamento. Cuéntanos el barrio y el conjunto o la calle para organizar la ruta.</p>")
                  + seccion(f"Sectores de {esc(mn)} que atendemos", '<div class="city-tags">' + "".join(f"<span>{esc(x)}</span>" for x in sect) + "</div><p>Si tu sector no está en la lista, escríbenos igual: atendemos todo el municipio.</p>", alt=True)
                  + seccion(f"Equipos Samsung que reparamos en {esc(mn)}", '<div class="city-tags">' + _eq_links() + "</div>")
                  + seccion("Cómo pedir la visita", '<ol class="vl"><li>Escribe por WhatsApp con tu barrio y municipio.</li><li>Cuéntanos el equipo, el modelo y la falla.</li><li>Coordinamos el día de la visita.</li><li>El técnico diagnostica y confirma el valor antes de reparar.</li></ol>', alt=True)
                  + faq_html(preg, f"Preguntas sobre el servicio en {mn}")
                  + seccion("Otros municipios del área metropolitana", '<div class="city-tags">' + f'<a href="{R_CIU(_c)}">Bucaramanga</a>' + "".join(f'<a href="{R_MU(s2)}">{esc(m2[0])}</a>' for s2, m2 in METRO.items() if s2 != _ms) + f'<a href="{R_AM}"><b>Área metropolitana →</b></a></div>', alt=True))
        SOLO_EXTRA.append((tit, R_MU(_ms), "Municipio"))
        pagina(R_MU(_ms), tit, f"Servicio técnico Samsung a domicilio en {mn}, {_dep}: neveras, lavadoras, secadoras, lavavajillas, estufas y microondas. WhatsApp {_wa}.", f"servicio tecnico samsung {mn.lower()}, tecnico samsung {mn.lower()}, reparacion nevera samsung {mn.lower()}, reparacion lavadora samsung {mn.lower()}",
               [("Inicio", "index.html"), (_P["nombre"], R_PAIS(_pk)), (_nom, R_CIU(_c)), (mn, None)], cuerpo, preg,
               [{"@type": "Service", "name": tit, "provider": {"@id": f"{DOMINIO}/#negocio"}, "areaServed": {"@type": "City", "name": mn, "containedInPlace": {"@type": "AdministrativeArea", "name": _dep}}}], prio="0.8", pk=_pk, tipo="ciudades", ctx=_c, compacto=True)
    # municipio × equipo: «reparación de nevera samsung floridablanca» y similares (texto de cada equipo + el municipio y sus sectores)
    R_ME = lambda ms, sv: f"{_pk}/{_c['d']}/{slug(pal(_pk, sv)[1])}-samsung-{ms}/index.html"
    for _ms, (mn, sect, dato) in METRO.items():
        for sv in SERV_PAIS[_pk]:
            s1, s2 = pal(_pk, sv); sd = SERVICIOS[sv]
            h1 = f"Reparación de {s2} Samsung en {mn}"; tit = f"{h1} | {_nom}" if len(f"{h1} | {_nom}") <= 66 else f"{cap(s2)} Samsung en {mn} | {_nom}"
            clave = f"me|{_ms}|{sv}"
            sin = mix(clave + "|sy", sd["sintomas"], 5); rev = mix(clave + "|rv", sd["revisa"], 4)
            preg = [(f"¿Reparan {s2} Samsung en {mn}?", f"Sí. Vamos a {mn} con visita a domicilio. Escribe al {_wa} con tu barrio, el modelo y la falla."),
                    (f"¿Qué fallas atienden en {s2} Samsung?", ", ".join(sin).capitalize() + "."),
                    (f"¿Cuánto cuesta reparar {s1} Samsung en {mn}?", "El valor depende de la falla y de la pieza. El técnico revisa el equipo, te dice el costo y solo repara si tú lo apruebas."),
                    (f"¿Qué necesito para pedir la visita en {mn}?", "El barrio y el municipio, la marca y el modelo del equipo, la falla y, si puedes, una foto de la etiqueta.")]
            msg = f"Hola, necesito reparar mi {s1} Samsung en {mn}"
            cuerpo = (hero_simple(f"{mn} · {cap(s2)} Samsung", h1, f"Técnico a domicilio para tu {s1} Samsung en {mn}, parte del área metropolitana de {_nom}.", acciones(_pk, msg))
                      + qa(f"¿Hay técnico de {s2} Samsung en {mn}?", f"Sí. Reparamos {esc(s2)} Samsung en <b>{esc(mn)}</b> con visita a domicilio. Escribe al {esc(_wa)}; el valor se confirma antes de reparar.", [("Municipio", mn), ("Equipo", cap(s2)), ("Atención", "A domicilio"), ("WhatsApp", _wa)])
                      + seccion(f"Fallas de {esc(s2)} Samsung que atendemos en {esc(mn)}", '<ul class="spec-list">' + "".join(f"<li>Tu {esc(s1)} Samsung {esc(x)}.</li>" for x in sin) + "</ul>")
                      + seccion("Qué revisa el técnico", '<ul class="spec-list">' + "".join(f"<li>{esc(x)}</li>" for x in rev) + "</ul>", alt=True)
                      + seccion(f"Sectores de {esc(mn)} donde llegamos", "<p>" + esc(dato) + "</p><div class=\"city-tags\">" + "".join(f"<span>{esc(x)}</span>" for x in sect) + "</div>")
                      + seccion("Cómo pedir la visita", '<ol class="vl"><li>Escribe por WhatsApp con tu barrio y municipio.</li><li>Cuéntanos el modelo y la falla.</li><li>Coordinamos el día de la visita.</li><li>El técnico diagnostica y confirma el valor antes de reparar.</li></ol>', alt=True)
                      + faq_html(preg, f"Preguntas sobre {s2} Samsung en {mn}")
                      + seccion("Más información", '<div class="city-tags">' + f'<a href="{R_MU(_ms)}">Servicio técnico Samsung en {esc(mn)}</a><a href="{R_CS(_c, sv)}">{esc(cap(s2))} Samsung en {esc(_nom)}</a>' + "".join(f'<a href="{R_ME(_ms, o)}">{esc(cap(pal(_pk, o)[1]))} en {esc(mn)}</a>' for o in SERV_PAIS[_pk] if o != sv) + f'<a href="{R_AM}">Área metropolitana</a></div>', alt=True))
            SOLO_EXTRA.append((tit, R_ME(_ms, sv), "Municipio"))
            pagina(R_ME(_ms, sv), tit, f"Reparación de {s2} Samsung a domicilio en {mn}, {_dep}: fallas, qué revisa el técnico y cómo pedir la visita. WhatsApp {_wa}.", f"reparacion de {s2} samsung {mn.lower()}, tecnico {s1} samsung {mn.lower()}, arreglo {s1} samsung {mn.lower()}",
                   [("Inicio", "index.html"), (_P["nombre"], R_PAIS(_pk)), (_nom, R_CIU(_c)), (mn, R_MU(_ms)), (cap(s2), None)], cuerpo, preg,
                   [{"@type": "Service", "name": tit, "provider": {"@id": f"{DOMINIO}/#negocio"}, "areaServed": {"@type": "City", "name": mn}}], prio="0.7", pk=_pk, tipo="ciudades", ctx=_c, compacto=True)
        _ins(R_MU(_ms), seccion(f"Reparación por equipo en {esc(mn)}", '<div class="city-tags">' + "".join(f'<a href="{R_ME(_ms, o)}">Reparación de {esc(pal(_pk, o)[1])} Samsung en {esc(mn)}</a>' for o in SERV_PAIS[_pk]) + "</div>"))
    # barrio × equipo para los sectores con más demanda: «reparación de nevera samsung cabecera del llano»
    TOP_B = SOLO_CFG[SOLO].get("barrios_top", [])
    R_BE = lambda b, sv: f"{_pk}/{_c['d']}/{slug(pal(_pk, sv)[1])}-samsung-{slug(b)}/index.html"
    for b in TOP_B:
        for sv in SERV_PAIS[_pk]:
            s1, s2 = pal(_pk, sv); sd = SERVICIOS[sv]
            h1 = f"Reparación de {s2} Samsung en {b}"; tit = f"{h1} | {_nom}" if len(f"{h1} | {_nom}") <= 66 else f"{cap(s2)} Samsung en {b} | {_nom}"
            clave = f"be|{slug(b)}|{sv}"
            sin = mix(clave + "|sy", sd["sintomas"], 5); rev = mix(clave + "|rv", sd["revisa"], 4)
            preg = [(f"¿Hay técnico de {s2} Samsung en {b}?", f"Sí. Vamos a {b}, en {_nom}, con visita a domicilio. Escribe al {_wa} con el modelo y la falla."),
                    (f"¿Qué fallas atienden en {s2} Samsung?", ", ".join(sin).capitalize() + "."),
                    (f"¿Cuánto cuesta reparar {s1} Samsung en {b}?", "El valor depende de la falla y de la pieza. El técnico revisa el equipo, te dice el costo y solo repara si tú lo apruebas."),
                    (f"¿Qué necesito para pedir la visita en {b}?", "La dirección o el conjunto, la marca y el modelo del equipo, la falla y, si puedes, una foto de la etiqueta.")]
            cuerpo = (hero_simple(f"{b} · {cap(s2)} Samsung", h1, f"Técnico a domicilio para tu {s1} Samsung en {b}, {_nom}.", acciones(_pk, f"Hola, necesito reparar mi {s1} Samsung en {b}, {_nom}"))
                      + qa(f"¿Reparan {s2} Samsung en {b}?", f"Sí. Reparamos {esc(s2)} Samsung en <b>{esc(b)}</b>, {esc(_nom)}, con visita a domicilio. Escribe al {esc(_wa)}; el valor se confirma antes de reparar.", [("Barrio", b), ("Ciudad", _nom), ("Equipo", cap(s2)), ("WhatsApp", _wa)])
                      + seccion(f"Fallas de {esc(s2)} Samsung que atendemos en {esc(b)}", '<ul class="spec-list">' + "".join(f"<li>Tu {esc(s1)} Samsung {esc(x)}.</li>" for x in sin) + "</ul>")
                      + seccion("Qué revisa el técnico", '<ul class="spec-list">' + "".join(f"<li>{esc(x)}</li>" for x in rev) + "</ul>", alt=True)
                      + seccion("Cómo pedir la visita", '<ol class="vl"><li>Escribe por WhatsApp con tu barrio y conjunto o calle.</li><li>Cuéntanos el modelo y la falla.</li><li>Coordinamos el día de la visita.</li><li>El técnico diagnostica y confirma el valor antes de reparar.</li></ol>')
                      + faq_html(preg, f"Preguntas sobre {s2} Samsung en {b}")
                      + seccion("Más información", '<div class="city-tags">' + f'<a href="{R_Z(_c, b)}">Servicio técnico Samsung en {esc(b)}</a><a href="{R_CS(_c, sv)}">{esc(cap(s2))} Samsung en {esc(_nom)}</a>' + "".join(f'<a href="{R_BE(b, o)}">{esc(cap(pal(_pk, o)[1]))} en {esc(b)}</a>' for o in SERV_PAIS[_pk] if o != sv) + f'<a href="{R_CIU(_c)}">Todo {esc(_nom)}</a></div>', alt=True))
            SOLO_EXTRA.append((tit, R_BE(b, sv), "Barrio"))
            pagina(R_BE(b, sv), tit, f"Reparación de {s2} Samsung a domicilio en {b}, {_nom}: fallas, qué revisa el técnico y cómo pedir la visita. WhatsApp {_wa}.", f"reparacion de {s2} samsung {b.lower()}, tecnico {s1} samsung {b.lower()} {_nom.lower()}, arreglo {s1} samsung {b.lower()}",
                   [("Inicio", "index.html"), (_P["nombre"], R_PAIS(_pk)), (_nom, R_CIU(_c)), (b, R_Z(_c, b)), (cap(s2), None)], cuerpo, preg,
                   [{"@type": "Service", "name": tit, "provider": {"@id": f"{DOMINIO}/#negocio"}, "areaServed": {"@type": "Place", "name": b + ", " + _nom}}], prio="0.7", pk=_pk, tipo="zonas", ctx=_c, compacto=True)
        _ins(R_Z(_c, b), seccion(f"Reparación por equipo en {esc(b)}", '<div class="city-tags">' + "".join(f'<a href="{R_BE(b, o)}">Reparación de {esc(pal(_pk, o)[1])} Samsung en {esc(b)}</a>' for o in SERV_PAIS[_pk]) + "</div>"))
    _mn_list = [m[0] for m in METRO.values()]
    _nm = ", ".join(_mn_list[:-1]) + " y " + _mn_list[-1]
    tit = f"Servicio técnico Samsung en el área metropolitana de {_nom}"
    preg = [(f"¿Atienden en el área metropolitana de {_nom}?", f"Sí: {_nom}, {_nm}. Escribe al {_wa} con tu barrio y municipio."),
            ("¿Qué municipios cubren?", f"{_nom}, {_nm}."),
            ("¿Cómo sé si llegan a mi barrio?", f"Escríbenos con el nombre del barrio y el municipio. Si el sector tiene acceso difícil, te lo decimos antes de agendar.")]
    cuerpo = (hero_simple(f"Área metropolitana · {_nom}", tit, f"Visita a domicilio en {_nom}, {_nm}.", acciones(_pk, f"Hola, necesito servicio técnico Samsung en el área metropolitana de {_nom}"))
              + qa(f"¿Dónde atienden en el área metropolitana de {_nom}?", f"En {esc(_nom)}, {esc(_nm)}, con visita a domicilio. WhatsApp {esc(_wa)}.", [("Municipios", _nom + ", " + _nm), ("Atención", "A domicilio"), ("WhatsApp", _wa)])
              + seccion("Municipios que atendemos", '<div class="city-tags">' + f'<a href="{R_CIU(_c)}">Servicio técnico Samsung en {esc(_nom)}</a>' + "".join(f'<a href="{R_MU(s2)}">Servicio técnico Samsung en {esc(m2[0])}</a>' for s2, m2 in METRO.items()) + "</div>")
              + seccion("Equipos que reparamos", '<div class="city-tags">' + _eq_links() + "</div>", alt=True)
              + seccion("Cómo funciona", '<ol class="vl"><li>Escribe por WhatsApp con tu barrio y municipio.</li><li>Cuéntanos el equipo, el modelo y la falla.</li><li>Coordinamos el día de la visita.</li><li>El técnico diagnostica y confirma el valor antes de reparar.</li></ol>')
              + faq_html(preg, "Preguntas sobre el área metropolitana"))
    SOLO_EXTRA.append((tit, R_AM, "Municipio"))
    pagina(R_AM, tit, f"Servicio técnico Samsung a domicilio en {_nom}, {_nm}: neveras, lavadoras, secadoras y más. WhatsApp {_wa}.", f"servicio tecnico samsung area metropolitana de bucaramanga, tecnico samsung {_nom.lower()} floridablanca giron piedecuesta",
           [("Inicio", "index.html"), (_P["nombre"], R_PAIS(_pk)), (_nom, R_CIU(_c)), ("Área metropolitana", None)], cuerpo, preg, [], prio="0.8", pk=_pk, tipo="ciudades", ctx=_c, compacto=True)
    # portada: búsquedas frecuentes (frases como las escribe la gente) y enlaces a municipios
    _kw = [(f"servicio técnico samsung {_nom.lower()}", R_CIU(_c)), (f"técnico samsung a domicilio {_nom.lower()}", R_WA(_c)), (f"técnico samsung cerca de mí {_nom.lower()}", R_WA(_c))]
    _kw += [(f"reparación de {pal(_pk, s_)[1]} samsung {_nom.lower()}", R_CS(_c, s_)) for s_ in SERV_PAIS[_pk]]
    _kw += [(f"reparación de {pal(_pk, SERV_PAIS[_pk][0])[1]} samsung {b.lower()}", R_BE(b, SERV_PAIS[_pk][0])) for b in TOP_B[:6]]
    _kw += [(f"técnico samsung {m2[0].lower()}", R_MU(s2)) for s2, m2 in METRO.items()] + [(f"reparación de {pal(_pk, o)[1]} samsung {m2[0].lower()}", R_ME(s2, o)) for s2, m2 in METRO.items() for o in SERV_PAIS[_pk][:2]] + [("servicio técnico samsung área metropolitana de bucaramanga", R_AM)]
    _ins(R_CIU(_c), seccion(f"Lo que más buscan en {esc(_nom)}", '<div class="city-tags">' + "".join(f'<a href="{u}">{esc(t)}</a>' for t, u in _kw) + "</div>"))
