# Bloque SEO ampliado para las ciudades principales (se ejecuta dentro de ads_lg_paginas.py)
# Datos de agua: solo hechos generales y prudentes; no se afirma calidad ni cifras.
_TOPD = {
    "bogota": ("el Acueducto de Bogotá", "páramos de Chingaza y Sumapaz", "frio"),
    "medellin": ("EPM", "embalses y quebradas del Valle de Aburrá y el oriente antioqueño", "templado"),
    "cali": ("Emcali", "los ríos Cauca y Cali", "calido"),
    "barranquilla": ("Triple A", "el río Magdalena", "calido"),
    "cartagena": ("Aguas de Cartagena", "el Canal del Dique", "calido"),
    "bucaramanga": ("el Acueducto Metropolitano de Bucaramanga", "los ríos Tona y Suratá", "templado"),
    "cucuta": ("Aguas Kpital", "el río Pamplonita", "calido"),
    "pereira": ("Aguas y Aguas de Pereira", "el río Otún", "templado"),
    "santa-marta": ("Essmar", "los ríos Manzanares, Piedras y Gaira", "calido"),
    "ibague": ("el IBAL", "el río Combeima", "templado"),
    "manizales": ("Aguas de Manizales", "Río Blanco y otras fuentes de la zona", "templado"),
    "villavicencio": ("la EAAV", "el piedemonte llanero (río Guatiquía)", "calido"),
    "pasto": ("Empopasto", "fuentes andinas de Nariño", "frio"),
    "monteria": ("el acueducto de Montería", "el río Sinú", "calido"),
    "neiva": ("Empresas Públicas de Neiva", "el río Las Ceibas", "calido"),
    "armenia": ("Empresas Públicas de Armenia", "fuentes del Quindío", "templado"),
    "soacha": ("el acueducto de Soacha", "la red del sur de la sabana de Bogotá", "frio"),
    "valledupar": ("Emdupar", "el río Guatapurí", "calido"),
    "popayan": ("el acueducto de Popayán", "fuentes del Cauca andino", "templado"),
    "tunja": ("el acueducto de Tunja", "fuentes del altiplano boyacense", "frio"),
}
_CLIMA = {
    "calido": "En ciudades de clima cálido se toma más agua y se usa más hielo, así que el filtro trabaja más: lo prudente es cambiarlo cada 6 meses, o antes si el dispensador baja el caudal o el agua cambia de sabor.",
    "templado": "Con un uso familiar normal el filtro se cambia cada 6 meses. Si el agua llega con sedimentos o el dispensador sale lento, cámbialo antes.",
    "frio": "En clima frío se consume menos agua y hielo, pero el filtro igual se vence por tiempo: cámbialo cada 6 meses aunque parezca que rinde, porque el carbón activado se satura con los meses.",
}


def top_bloque(c, s, corto, d_):
    op, fuente, clima = _TOPD.get(s, ("el acueducto de tu ciudad", "fuentes locales", "templado"))
    lt = next((p for p in PS if p["ref"] == "LT1000P"), PS[0])
    ext = next((p for p in PS if p["ubic"] == "externo"), None)
    precio_min = cop(min(p["precio"] for p in PS))
    guia = (
        f'<p>Si vives en {esc(corto)} y el dispensador de tu nevecón LG ya no sale como antes, el agua huele o sabe raro, o la nevera muestra el aviso de cambio de filtro, lo que necesitas es el repuesto original para tu modelo. '
        f'Desde {esc(corto)} lo pides en línea, lo recibes en {esc(d_)} con <b>envío gratis</b> y puedes pagar con Wompi (tarjeta, PSE, Nequi) o <b>contra entrega</b>. Los filtros van desde {precio_min}.</p>'
        f'<p><b>El agua en {esc(corto)}.</b> El servicio lo presta {esc(op)} y el agua se capta de {esc(fuente)}. Aun siendo agua tratada, en la red de edificios y casas pueden aparecer sedimentos, cloro o sabores por tuberías y tanques. '
        f'El filtro del nevecón LG retiene partículas y mejora olor y sabor; no reemplaza el tratamiento del acueducto. Puedes consultar el índice IRCA de tu municipio en la <a href="https://www.superservicios.gov.co/" target="_blank" rel="noopener">Superintendencia de Servicios Públicos</a> y en el <a href="https://www.ins.gov.co/" target="_blank" rel="noopener">Instituto Nacional de Salud</a>.</p>'
        f'<p><b>Cada cuánto cambiarlo en {esc(corto)}.</b> {_CLIMA[clima]} Mira la guía de <a href="cada-cuanto-cambiar-el-filtro-de-agua-de-la-nevera-lg.html">cada cuánto cambiar el filtro</a> y cómo <a href="como-purgar-filtro-nuevo-nevera-lg.html">purgar el filtro nuevo</a>.</p>')
    filas = "".join(f'<tr><td><a href="{R_MOD(m)}">{esc(m)}</a></td><td><a href="{p["url"]}">{esc(p["corto"])}</a> · {esc(p["ref"])}</td><td><b>{cop(p["precio"])}</b></td></tr>' for m, p in MODELOS[:10])
    tabla = (f'<div class="tbl-wrap"><table class="spec-table"><tr><th>Nevecón LG</th><th>Filtro que usa</th><th>Precio en {esc(corto)}</th></tr>{filas}</table></div>'
             f'<p class="note" style="margin-top:12px">¿Tu modelo no aparece? Mira el código impreso en el filtro viejo o usa <a href="cual-es-mi-filtro.html">¿cuál es mi filtro?</a>. Los filtros son para nevecones (French door y side by side): las neveras de congelador arriba no llevan filtro de agua.</p>')
    pasos = ('<ol class="pasos">'
             '<li><b>Identifica tu filtro.</b> Revisa el código del filtro viejo (LT1000P, LT700P, LT800P, LT500P, LT600P o el externo ADQ73693903) o el modelo de tu nevecón.</li>'
             f'<li><b>Agrégalo al carrito.</b> Ves el precio final sin costo de envío para {esc(corto)}.</li>'
             '<li><b>Elige cómo pagar.</b> En línea con Wompi o contra entrega en efectivo al recibir.</li>'
             f'<li><b>Recíbelo en {esc(d_)}.</b> Cambias el filtro en un minuto, sin herramientas; te dejamos la <a href="como-reiniciar-el-aviso-del-filtro-de-la-nevera-lg.html">guía para reiniciar el aviso</a>.</li></ol>')
    enl = ('<div class="city-tags">'
           f'<a href="{lt["url"]}">Filtro {esc(lt["corto"])} (el más vendido)</a>'
           + (f'<a href="{ext["url"]}">Filtro externo {esc(ext["ref"])}</a>' if ext else "")
           + f'<a href="filtro-lt1000p-{s}.html">LT1000P en {esc(corto)}</a><a href="precio-filtro-lg-{s}.html">Precio del filtro LG en {esc(corto)}</a>'
           '<a href="filtro-lg-original-vs-generico.html">Original vs genérico</a><a href="envio-filtros-lg-colombia.html">Envíos a toda Colombia</a>'
           '<a href="garantia-cambio-y-devolucion-filtro-lg.html">Garantía y cambios</a></div>')
    sec = (seccion(f"Guía del filtro de agua LG en {esc(corto)}", guia)
           + seccion(f"Qué filtro necesita tu nevecón LG en {esc(corto)}", tabla, alt=True)
           + seccion(f"Cómo comprar tu filtro LG desde {esc(corto)} en 4 pasos", pasos)
           + seccion(f"Más información para {esc(corto)}", enl, alt=True))
    q = [(f"¿Cuánto tarda el envío del filtro LG a {corto}?", f"La entrega a {corto} tarda {d_} y el envío no tiene costo. Te confirmamos el despacho por correo y WhatsApp."),
         (f"¿Puedo pagar contra entrega el filtro LG en {corto}?", f"Sí. En {corto} puedes pagar en efectivo al recibir, sin recargo, o en línea con Wompi (tarjeta, PSE, Nequi)."),
         (f"¿Cuál es el filtro LG más vendido en {corto}?", f"El LT1000P, a {cop2(lt['precio'])}, porque lo usan muchos nevecones French door e InstaView. Revisa que el código de tu filtro viejo coincida."),
         (f"¿Los filtros que venden para {corto} son originales?", "Sí. Son filtros nuevos y originales, en su empaque sellado, vendidos por un distribuidor autorizado."),
         (f"¿Cada cuánto debo cambiar el filtro de agua de mi nevecón en {corto}?", f"Cada 6 meses como regla general; antes si el agua en {corto} llega con sedimentos o el dispensador sale lento."),
         (f"¿Instalan el filtro en {corto}?", "No hace falta técnico: el cambio toma un minuto, sin herramientas y sin cerrar llaves. Mira la guía de instalación en la página de cada filtro.")]
    return sec, q
