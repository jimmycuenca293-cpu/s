"""Textos de tufiltronevecon.com (redacción propia, distinta a la de otras tiendas del mismo dueño).
Solo se afirma lo general y verificable (cambio cada 6 meses, filtro interno o externo, compatibilidad según catálogo); no se inventan reseñas, cifras ni certificaciones."""
import datetime
import hashlib

ANIO = datetime.date.today().year


def pick(clave, lista, k=1):
    h = int(hashlib.md5(clave.encode()).hexdigest()[:8], 16)
    n = len(lista)
    return [lista[(h + i * 7) % n] for i in range(k)] if k > 1 else lista[h % n]


def cop(n):
    return "$" + f"{n:,}".replace(",", ".")


import tn_data as _d
WA = _d.WA
TEL = _d.TEL


def faq_producto(p, marca):
    r, n, m = p["ref"], p["nombre"], p["marca_n"]
    ext = p["ubic"] == "externo"
    l = [(f"¿En cuánto está el {n}?", f"Hoy el {n} vale {cop(p['precio'])} en Tu Filtro Nevecón y el envío no tiene costo. El precio que ves es el que pagas."),
         (f"¿Cuándo toca cambiar el {r}?", "La pauta habitual es cada 6 meses o cuando la luz de tu nevera avise, lo primero que ocurra. Si en casa se consume mucha agua, conviene adelantarlo."),
         (f"¿Cómo verifico que el {r} es el de mi nevera?", "Compara el código grabado en tu filtro actual con el de esta página, o busca el modelo de tu nevecón en la etiqueta interior y revisa la lista de modelos compatibles. ¿Sigues con dudas? Mándanos una foto por WhatsApp y te respondemos antes de que pagues.")]
    if p["alias"]:
        l.append((f"¿{p['alias'][0]} y {r} son el mismo filtro?", f"Sí, {p['alias'][0]} es otro de los códigos con los que circula este filtro (también: {', '.join(p['alias'][:5])}). Lo importante es que coincida con el de tu equipo."))
    if ext:
        l.append(("¿En qué parte se conecta un filtro externo?", "En la manguera que lleva el agua a la nevera, por fuera del equipo. Es la salida cuando tu nevera con dispensador no tiene filtro interno. Cierra la llave de paso antes de conectarlo."))
    else:
        l.append(("¿Lo puedo cambiar yo mismo?", "En la mayoría de nevecones el filtro interno se saca con un giro y se reemplaza sin herramientas. Sigue el manual de tu modelo y, al terminar, deja correr agua unos minutos."))
    l.append(("¿En cuántos días llega?", "A las ciudades principales suele llegar en 2 a 4 días hábiles tras aprobar el pago, con guía de seguimiento en tu correo. Mira el tiempo de tu municipio en la sección de cobertura."))
    l.append(("¿Se puede pagar al recibir?", "Sí. Al finalizar la compra escoges entre pagar en línea (tarjeta, PSE, Nequi o Bancolombia, vía Wompi) o pagar en efectivo a la transportadora cuando llegue."))
    return l


# ---- páginas por intención de búsqueda de cada referencia -----------------------------------------------------------------------
def terminos(p):
    """Lista de (slug, title, h1, descripción, secciones[(h2, html)])."""
    r, n, m = p["ref"], p["nombre"], p["marca_n"]
    ext = p["ubic"] == "externo"
    al = ", ".join(p["alias"][:6]) or r
    mod = ", ".join(p["modelos"][:8])
    precio = cop(p["precio"])
    tipo = "externo (va en la manguera del agua)" if ext else "interno (va dentro de la nevera)"
    out = []
    out.append(("precio", f"Precio del filtro {m} {r} hoy: {precio} con envío gratis", f"Cuánto vale el filtro {m} {r}",
                f"El filtro {m} {r} cuesta {precio} en Colombia, con envío gratis a todo el país. Paga en línea o contra entrega.",
                [(f"El valor del filtro {m} {r}", f"<p>Hoy el {n} está en <b>{precio}</b>. No se suma flete: el envío a cualquier municipio de Colombia es gratis y el total que ves en el carrito es el que se paga.</p>"),
                 ("Formas de pago", "<ul><li><b>Pago en línea (Wompi):</b> tarjeta débito o crédito, PSE, Nequi o botón Bancolombia.</li><li><b>Pago contra entrega:</b> efectivo a la transportadora al recibir el pedido.</li></ul><p>El método lo eliges en el último paso de la compra.</p>"),
                 ("Qué recibes", f"<p>Un filtro nuevo en su empaque, referencia {r}" + (f" (otros códigos: {al})" if p["alias"] else "") + f", tipo {tipo}.</p>"),
                 ("Un consejo antes de pagar", "<p>Revisa que el código de tu filtro viejo coincida con el de esta página. Si no lo encuentras, una foto por WhatsApp basta para que te confirmemos.</p>")]))
    out.append(("donde-comprar", f"Dónde comprar el filtro {m} {r} en Colombia", f"Dónde comprar el filtro {m} {r}",
                f"Compra el filtro {m} {r} en Colombia sin salir de casa: pago seguro, contra entrega y envío gratis a todo el país.",
                [("Comprarlo en cuatro pasos", f"<ol><li>Verifica que tu nevera use el <b>{r}</b>.</li><li>Pulsa «Comprar ahora» o agrégalo al carrito.</li><li>Escribe tus datos y elige cómo pagar.</li><li>Recibe la guía en tu correo y sigue el envío.</li></ol>"),
                 ("Cobertura", "<p>Despachamos a todo el país. En ciudades principales el pedido suele tardar de 2 a 4 días hábiles; en municipios más apartados puede ser algo más. Busca el tuyo en <a href='/ciudades/'>cobertura por ciudad</a>.</p>"),
                 ("Pago protegido", "<p>El pago en línea ocurre dentro de Wompi: esta tienda no ve ni guarda los datos de tu tarjeta. Y si prefieres, pagas al recibir.</p>"),
                 ("Garantía", "<p>Aplica la garantía legal (Ley 1480 de 2011) y tienes 5 días hábiles de retracto con el filtro sin instalar y en su empaque. Detalle en <a href='/garantia-y-retracto.php'>garantía y retracto</a>.</p>")]))
    out.append(("como-instalar", f"Cómo instalar el filtro {m} {r} sin técnico", f"Cómo instalar el filtro {m} {r}",
                f"Instalación del filtro {m} {r}: qué preparar, los pasos para cambiarlo y qué revisar después de instalarlo.",
                [("Prepara esto", "<ul><li>El filtro nuevo, un paño y un recipiente pequeño.</li><li>El manual de tu nevera: la posición del filtro cambia con el modelo.</li></ul>"),
                 ("Instalación de filtro externo" if ext else "Instalación de filtro interno",
                  ("<ol><li>Cierra la llave de paso que alimenta la nevera.</li><li>Localiza el filtro en la manguera de agua.</li><li>Suelta los conectores y retira el filtro usado.</li><li>Instala el nuevo siguiendo la flecha de sentido del agua.</li><li>Abre el paso y busca goteos en las uniones.</li></ol>" if ext else
                   "<ol><li>Ubica el compartimento del filtro (arriba, en la pared interior o abajo tras la rejilla).</li><li>Gira el filtro usado hasta liberarlo y sácalo.</li><li>Quita las tapas protectoras del nuevo y alinéalo.</li><li>Gíralo hasta que quede firme.</li><li>Deja correr agua del dispensador unos minutos y reinicia el indicador, si tu modelo lo tiene.</li></ol>")),
                 ("Después de instalar", "<p>Descarta los primeros vasos de agua y los primeros cubos de hielo, y revisa que no haya goteos ese día y al siguiente. Anota la fecha: el próximo cambio es en 6 meses.</p>"),
                 ("Si algo no cuadra", "<p>Fugas: revisa que el filtro esté bien asentado. Poca presión: purga un poco más. Cualquier otra duda, escríbenos con el modelo de tu nevera.</p>")]))
    out.append(("cuando-cambiar", f"Cuándo cambiar el filtro {r}: señales y frecuencia", f"Cuándo toca cambiar el filtro {r}",
                f"Cada cuánto se cambia el filtro {m} {r} y cómo notar que ya está saturado: sabor, presión del agua y luz de aviso.",
                [("La pauta: cada 6 meses", f"<p>Para el {r}, los fabricantes sugieren reemplazarlo <b>cada 6 meses</b> o cuando el indicador se encienda. Más consumo de agua o agua con sedimentos pueden adelantar la fecha.</p>"),
                 ("Cómo notar que ya venció", "<ul><li>Se enciende la luz de cambio de filtro.</li><li>El agua o el hielo cambian de sabor u olor.</li><li>El dispensador entrega menos caudal.</li><li>Ves partículas o turbidez en el vaso.</li></ul>"),
                 ("Qué pasa si te pasas de fecha", "<p>El carbón y el medio filtrante se saturan: retienen menos, el agua pierde calidad y el flujo se reduce.</p>"),
                 ("Truco de calendario", "<p>Escribe la fecha de instalación en el filtro o agenda un recordatorio a 6 meses.</p>")]))
    if mod:
        out.append(("neveras-compatibles", f"Neveras que usan el filtro {m} {r}: lista de modelos", f"Modelos de nevera que usan el filtro {r}",
                    f"Lista de modelos de nevecón {m} compatibles con el filtro {r}: {', '.join(p['modelos'][:4])} y más.",
                    [("Modelos del catálogo", f"<p>Según el catálogo, el filtro {r} lo usan: <b>{mod}</b>. Si tu modelo no aparece, no descartes: compara el código de tu filtro actual.</p>"),
                     ("Dónde ver el modelo de tu nevera", "<p>Está en una etiqueta dentro del refrigerador (pared lateral o techo del compartimento) y en el manual. Con ese dato te confirmamos el filtro por WhatsApp.</p>")]))
    if p["alias"]:
        out.append(("otros-codigos", f"Otros códigos del filtro {m} {r}: {al}", f"Códigos con los que se conoce el filtro {r}",
                    f"El filtro {m} {r} también se vende como {al}. Aprende a reconocerlo aunque el código sea distinto.",
                    [("Mismo filtro, varios nombres", f"<p>En manuales, cajas y tiendas este filtro aparece como <b>{r}</b>, {al}. Si tu filtro actual lleva uno de esos códigos, este es el repuesto.</p>"),
                     ("Por qué cambian los códigos", "<p>Cada fabricante o distribuidor puede rotular la misma pieza con su propia referencia, o la referencia cambia entre generaciones del empaque.</p>"),
                     ("Verifícalo con nosotros", "<p>Envía por WhatsApp el código que ves en tu filtro y te decimos si coincide.</p>")]))
    out.append(("agua-con-mal-sabor", f"Agua con mal sabor: filtro {m} {r}", f"Agua con sabor raro en tu nevera {m}",
                f"Agua u hielo con mal sabor en tu nevera {m}: causas frecuentes y cómo resolverlo con el filtro {r}.",
                [("Lo que suele pasar", "<ul><li>El filtro ya cumplió su vida útil.</li><li>El filtro nuevo no se purgó.</li><li>Hielo guardado demasiado tiempo.</li><li>Depósito o manguera con residuos.</li></ul>"),
                 ("Qué hacer", f"<p>Cambia a un {r} nuevo, purga con agua unos minutos, bota el hielo viejo y reinicia el indicador.</p>"),
                 ("Si persiste", "<p>Limpia el depósito de hielo y revisa la manguera de entrada; si continúa, consulta con un técnico de tu marca.</p>")]))
    return out


# ---- guías ---------------------------------------------------------------------------------------------------------------------
def G(slug, title, h1, desc, secs):
    return (slug, title, h1, desc, secs)


GUIAS = [
    G("como-saber-que-filtro-lleva-tu-nevecon", "Qué filtro lleva tu nevecón: 3 formas de saberlo en minutos", "Qué filtro lleva tu nevecón",
      "Tres formas rápidas de saber qué filtro de agua usa tu nevecón Samsung, LG o Whirlpool: filtro usado, etiqueta del modelo o una foto.",
      [("1. Lee el filtro que ya tienes", "<p>El código suele estar grabado en el cuerpo o en la caja: <b>DA29-00020B</b> en Samsung, <b>LT1000P</b> en LG, <b>EDR1RXD1</b> en Whirlpool, por ejemplo.</p>"),
       ("2. Busca la etiqueta del modelo", "<p>Está dentro del refrigerador (pared lateral o techo) y en el manual. Con ese modelo, entra a <a href='/nevecon/'>modelos de nevecón</a> y mira qué filtro le corresponde.</p>"),
       ("3. Mándanos una foto", f"<p>Escríbenos por WhatsApp al {TEL} con la foto del filtro o de la etiqueta. Te respondemos antes de que pagues.</p>"),
       ("¿Interno o externo?", "<p>Si el filtro va dentro de la nevera, es interno; si está en la manguera, por fuera, es externo. Más en <a href='/guias/filtro-interno-vs-externo/'>interno vs externo</a>.</p>")]),
    G("filtro-interno-vs-externo", "Filtro interno vs externo para nevera: diferencias y cuál te conviene", "Filtro interno o externo: cuál elegir",
      "Qué cambia entre un filtro interno y uno externo para nevera con dispensador, cómo se instalan y en qué caso usar cada uno.",
      [("El interno", "<p>Se aloja en un compartimento de la nevera diseñado para él. Es el tipo que trae el equipo de fábrica y se cambia con un giro.</p>"),
       ("El externo", "<p>Se instala en la manguera de agua, fuera de la nevera. Es la salida cuando el equipo no trae filtro interno. Mira los <a href='/filtros-externos/'>filtros externos</a>.</p>"),
       ("Cómo decidir", "<p>Si tu nevera tiene compartimento de filtro, compra el mismo tipo que usa. Si no lo tiene, el externo resuelve.</p>")]),
    G("cada-cuanto-cambiar-el-filtro-de-la-nevera", "Cada cuánto cambiar el filtro de la nevera (y cómo saber que ya toca)", "Cada cuánto cambiar el filtro de la nevera",
      "La frecuencia de cambio del filtro de agua de la nevera, señales de saturación y hábitos para no olvidarlo.",
      [("La regla de los 6 meses", "<p>Es la pauta más repetida por los fabricantes para filtros internos y externos de neveras con dispensador.</p>"),
       ("Señales", "<ul><li>Luz de aviso encendida.</li><li>Sabor u olor extraño en agua o hielo.</li><li>Caudal más lento.</li></ul>"),
       ("Hábitos", "<ul><li>Agenda el siguiente cambio apenas instales el nuevo.</li><li>Purga siempre unos minutos.</li><li>Cambia antes si usas mucha agua.</li></ul>")]),
    G("por-que-el-agua-de-la-nevera-sabe-raro", "Por qué el agua de la nevera sabe raro y cómo arreglarlo", "El agua de tu nevera sabe raro",
      "Causas más comunes del mal sabor del agua y el hielo en una nevera con dispensador y soluciones paso a paso.",
      [("Causas", "<ul><li>Filtro saturado.</li><li>Filtro nuevo sin purgar.</li><li>Hielo almacenado por mucho tiempo.</li><li>Depósito o manguera sucios.</li></ul>"),
       ("Solución", "<ol><li>Cambia el filtro.</li><li>Purga unos minutos.</li><li>Vacía y limpia el depósito de hielo.</li><li>Revisa la manguera si el sabor sigue.</li></ol>")]),
    G("que-pasa-si-no-cambias-el-filtro", "Qué pasa si no cambias el filtro de la nevera", "Qué pasa si no cambias el filtro",
      "Consecuencias de dejar vencido el filtro de agua de la nevera: sabor, caudal, hielo y calidad del agua.",
      [("El filtro se satura", "<p>Con el uso retiene cada vez menos sedimentos y cloro; el agua y el hielo lo notan.</p>"),
       ("Menos caudal", "<p>Un filtro obstruido reduce el flujo del dispensador y puede ralentizar el hielo.</p>"),
       ("Qué hacer", "<p>Reemplázalo cada 6 meses. Encuentra el tuyo en la <a href='/#catalogo'>tienda</a>.</p>")]),
    G("como-cambiar-el-filtro-de-una-nevera-samsung", "Cómo cambiar el filtro de una nevera Samsung: guía con referencias", "Cambiar el filtro de una nevera Samsung",
      "Guía para cambiar el filtro de tu nevecón Samsung: referencias HAF-CIN, HAF-QIN y Aqua-Pure Plus, ubicación, pasos y reinicio del indicador.",
      [("Identifica tu referencia", "<p>En Samsung son frecuentes <b>DA29-00020B (HAF-CIN)</b>, <b>DA97-17376B (HAF-QIN)</b> y <b>DA29-00003G (Aqua-Pure Plus)</b>. Compáralas en <a href='/filtros-samsung/'>filtros Samsung</a>.</p>"),
       ("Dónde queda", "<p>Según el modelo: esquina superior del refrigerador tras una tapa, o abajo tras la rejilla. El manual lo indica.</p>"),
       ("Pasos", "<ol><li>Abre la tapa si la hay.</li><li>Gira y retira el filtro usado.</li><li>Quita las tapas del nuevo e insértalo.</li><li>Gíralo hasta que asegure.</li><li>Purga agua unos minutos.</li></ol>"),
       ("Reinicio del indicador", "<p>Muchos modelos piden mantener pulsado el botón de filtro unos 3 segundos; confirma en tu manual.</p>")]),
    G("como-cambiar-el-filtro-de-una-nevera-lg", "Cómo cambiar el filtro de una nevera LG: LT1000P, LT700P, LT800P", "Cambiar el filtro de una nevera LG",
      "Cómo cambiar el filtro de agua de tu nevecón LG: referencias LT1000P, LT700P, LT800P, LT500P y LT600P, dónde está y cómo instalarlo.",
      [("Identifica tu referencia", "<p>En LG las más comunes son <b>LT1000P</b>, <b>LT700P</b>, <b>LT800P</b>, <b>LT500P</b> y <b>5231JA2006 (LT600P)</b>. Míralas en <a href='/filtros-lg/'>filtros LG</a>.</p>"),
       ("Dónde queda", "<p>En muchos nevecones LG, arriba dentro del refrigerador; en otros, en la base tras la rejilla.</p>"),
       ("Pasos", "<ol><li>Abre la tapa si existe.</li><li>Gira y retira el filtro usado.</li><li>Instala el nuevo hasta que asegure.</li><li>Purga agua unos minutos.</li></ol>"),
       ("Luz del filtro", "<p>Mantén pulsado el botón de filtro unos 3 segundos hasta que el indicador cambie (varía por modelo).</p>")]),
    G("como-cambiar-el-filtro-de-una-nevera-whirlpool", "Cómo cambiar el filtro EveryDrop de una nevera Whirlpool", "Cambiar el filtro de una nevera Whirlpool",
      "Cambia el filtro EveryDrop de tu nevera Whirlpool, Maytag, KitchenAid o Amana: cómo saber cuál es, instalación y reinicio.",
      [("Cuál es el tuyo", "<p>Whirlpool usa <b>EveryDrop 1 al 5</b> (EDR1RXD1 a EDR5RXD1) y no son intercambiables. Revisa el código de tu filtro y la lista de <a href='/filtros-whirlpool/'>filtros Whirlpool</a>.</p>"),
       ("Ubicación", "<p>Esquina superior del refrigerador, pared lateral o base, según el modelo.</p>"),
       ("Pasos", "<ol><li>Abre el compartimento.</li><li>Retira el filtro usado con un giro suave.</li><li>Inserta el nuevo y gíralo hasta que asegure.</li><li>Purga agua unos minutos.</li></ol>"),
       ("Indicador", "<p>Mantén pulsado el botón de reinicio del filtro unos 3 segundos (según el modelo).</p>")]),
    G("cuanto-cuesta-un-filtro-de-agua-para-nevera", f"Cuánto cuesta un filtro de agua para nevera en Colombia ({ANIO})", "Cuánto cuesta un filtro de agua para nevera",
      "Precios de los filtros de agua para nevera Samsung, LG y Whirlpool en Colombia, internos y externos, y qué mirar antes de comprar.",
      [("Precios en Tu Filtro Nevecón", f"<ul><li>Samsung internos (HAF-CIN, HAF-QIN, Aqua-Pure Plus): <b>{cop(129900)}</b>.</li><li>LG LT1000P: <b>{cop(119900)}</b>.</li><li>Otros LG internos (LT700P, LT800P, LT500P, LT600P): <b>{cop(150900)}</b>.</li><li>Whirlpool EveryDrop 1 al 5: <b>{cop(154900)}</b>.</li><li>Externos Samsung, LG y Whirlpool: <b>{cop(84900)}</b>.</li></ul><p>Todos con envío gratis a Colombia.</p>"),
       ("Qué mueve el precio", "<p>La marca y la referencia, y si es interno o externo. Lo importante es que la referencia sea la de tu equipo.</p>"),
       ("Para no pagar de más", "<p>Cambiarlo a tiempo evita problemas de caudal y de calidad. Compara en <a href='/comparar-filtros/'>el comparador</a>.</p>")]),
    G("como-reiniciar-la-luz-del-filtro", "La luz del filtro sigue encendida: cómo reiniciarla", "Cómo reiniciar la luz del filtro de la nevera",
      "Qué hacer cuando la luz de cambio de filtro de tu nevera Samsung, LG o Whirlpool sigue encendida después de instalar el filtro nuevo.",
      [("Por qué sigue prendida", "<p>El indicador mide tiempo o consumo y no detecta que cambiaste el filtro; hay que reiniciarlo.</p>"),
       ("Cómo", "<p>En muchos modelos se mantiene pulsado el botón de filtro («reset filter») unos 3 segundos. El botón exacto varía por marca y modelo.</p>"),
       ("Si no se apaga", f"<ul><li>Verifica que el filtro esté bien asegurado.</li><li>Confirma que sea la referencia correcta.</li><li>Repite el reinicio.</li><li>Escríbenos por <a href='https://wa.me/{WA}'>WhatsApp</a> con tu modelo.</li></ul>")]),
    G("como-encontrar-el-modelo-de-tu-nevera", "Dónde está el modelo de tu nevera (etiqueta) y para qué sirve", "Cómo encontrar el modelo de tu nevera",
      "Dónde buscar el número de modelo de tu nevecón Samsung, LG o Whirlpool y cómo usarlo para encontrar el filtro correcto.",
      [("Lugares habituales", "<ul><li>Pared lateral interior del refrigerador.</li><li>Techo del compartimento de frescos.</li><li>Marco de la puerta o parte trasera.</li><li>La primera página del manual.</li></ul>"),
       ("Qué hacer con el modelo", "<p>Escríbelo en el buscador de la tienda o revisa <a href='/nevecon/'>la lista de modelos</a>; si no aparece, mándanos una foto de la etiqueta.</p>")]),
    G("como-limpiar-el-deposito-de-hielo", "Cómo limpiar el depósito de hielo de la nevera", "Limpiar el depósito de hielo",
      "Pasos para limpiar el depósito de hielo de una nevera con dispensador y evitar sabores u olores extraños.",
      [("Cuándo hacerlo", "<p>Al cambiar el filtro y siempre que el hielo huela o sepa raro.</p>"),
       ("Pasos", "<ol><li>Vacía el hielo.</li><li>Retira el depósito según el manual.</li><li>Lávalo con agua tibia y jabón suave; enjuaga bien.</li><li>Sécalo y colócalo de nuevo.</li><li>Desecha los primeros cubos nuevos.</li></ol>")]),
    G("nevecon-o-nevera-con-dispensador", "Nevecón, nevera side by side y French door: qué filtro usa cada una", "Nevecón, side by side y French door",
      "Qué es un nevecón, en qué se diferencia de una nevera convencional y cómo identificar su filtro de agua.",
      [("Qué es un nevecón", "<p>En Colombia se le llama así a las neveras grandes, típicamente de dos puertas (side by side) o French door, que suelen traer dispensador de agua y hielo.</p>"),
       ("Su filtro", "<p>Casi siempre incorpora un filtro interno de repuesto periódico; cuando no, se puede conectar un <a href='/filtros-externos/'>filtro externo</a>.</p>"),
       ("Cómo identificarlo", "<p>Por la marca y el modelo: entra a <a href='/nevecon/'>modelos de nevecón</a>.</p>")]),
]
