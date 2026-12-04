"""Textos de filtrosdeaguanevera.com: términos de búsqueda por referencia, guías y preguntas frecuentes.
Todo lo que se afirma es general y verificable (cambio cada 6 meses, filtro interno o externo, etc.); no se inventan reseñas, cifras ni certificaciones."""
import hashlib


def pick(clave, lista, k=1):
    h = int(hashlib.md5(clave.encode()).hexdigest()[:8], 16)
    n = len(lista)
    return [lista[(h + i * 7) % n] for i in range(k)] if k > 1 else lista[h % n]


def cop(n):
    return "$" + f"{n:,}".replace(",", ".")


def faq_producto(p, marca, dias="2 a 4"):
    r, n, m = p["ref"], p["nombre"], p["marca_n"]
    ext = p["ubic"] == "externo"
    l = [(f"¿Cuánto cuesta el {n}?", f"El {n} cuesta {cop(p['precio'])} en filtrosdeaguanevera.com. " + ("El envío es gratis." if not p["envio"] else "El envío se suma al pagar (tarifa fija por pedido) y lo ves antes de confirmar.") + " Pagas en línea con Wompi o contra entrega."),
         (f"¿Cada cuánto se cambia el filtro {r}?", "Los fabricantes recomiendan cambiarlo cada 6 meses o cuando el indicador de tu nevera lo pida, lo que ocurra primero. Si usas mucha agua o el agua de tu ciudad trae sedimentos, conviene cambiarlo antes."),
         (f"¿Cómo sé si el {r} es el filtro de mi nevera?", "Compara la referencia impresa en tu filtro viejo (o la del manual y la etiqueta interna de la nevera) con la de este producto. Si tienes dudas, escríbenos por WhatsApp con una foto del filtro o de la etiqueta y lo confirmamos antes de que pagues.")]
    if p["alias"]:
        l.append((f"¿El {r} es lo mismo que {p['alias'][0]}?", f"{p['alias'][0]} es otra referencia con la que se conoce este mismo filtro (también: {', '.join(p['alias'][:5])}). Revisa que coincida con la de tu filtro actual."))
    if ext:
        l.append(("¿Dónde se instala un filtro externo?", "Va en la manguera de agua que entra a la nevera, por fuera del equipo. Sirve cuando tu nevera con dispensador no trae filtro interno. Cierra la llave del agua antes de instalarlo."))
    else:
        l.append(("¿Se puede instalar sin técnico?", "En la mayoría de neveras el filtro interno se cambia sin herramientas: se gira, se retira el viejo y se pone el nuevo. Sigue el manual de tu nevera y, al terminar, deja correr agua unos minutos para purgar el filtro."))
    l.append(("¿Cuánto demora el envío?", f"A las ciudades principales suele tardar unos {dias} días hábiles después de aprobado el pago; te enviamos la guía por correo. El tiempo exacto para tu ciudad lo ves en la página de tu ciudad."))
    l.append(("¿Puedo pagar contra entrega?", "Sí. Puedes pagar en línea (tarjeta, PSE, Nequi o Bancolombia) o contra entrega, pagando en efectivo a la transportadora al recibir."))
    return l


# ---- páginas por término de búsqueda de cada referencia -----------------------------------------------------------------------
def terminos(p):
    """Devuelve la lista de (slug, titulo, h1, descripcion, secciones[(h2, html)]) de las páginas por intención de búsqueda de una referencia."""
    r, n, m = p["ref"], p["nombre"], p["marca_n"]
    ext = p["ubic"] == "externo"
    al = ", ".join(p["alias"][:6]) or r
    mod = ", ".join(p["modelos"][:8])
    precio, envio = cop(p["precio"]), (p["envio"])
    env_txt = "con envío gratis" if not envio else "más envío (tarifa fija por pedido, visible antes de pagar)"
    out = []
    out.append(("precio", f"Precio del filtro {m} {r} en Colombia", f"Precio del filtro {m} {r}",
                f"Precio del filtro {m} {r} en Colombia: {precio} {env_txt}. Compra en línea con Wompi o pago contra entrega.",
                [(f"¿Cuánto cuesta el filtro {m} {r}?", f"<p>El {n} cuesta <b>{precio}</b> en filtrosdeaguanevera.com, {env_txt}. Es el valor total del filtro; no hay cargos ocultos y el envío siempre se muestra antes de pagar.</p>"),
                 ("Cómo pagar", "<ul><li><b>En línea</b> con Wompi: tarjeta débito o crédito, PSE, Nequi o botón Bancolombia, en una página segura.</li><li><b>Contra entrega</b>: pagas en efectivo a la transportadora cuando recibes el pedido.</li></ul>"),
                 ("Qué incluye", f"<p>Un filtro nuevo, en su empaque, referencia {r}" + (f" (también conocido como {al})" if p["alias"] else "") + ". " + ("Es un filtro externo: se instala en la manguera de agua." if ext else "Es un filtro interno de repuesto para el dispensador de agua de tu nevera.") + "</p>"),
                 ("Antes de pagar", "<p>Compara la referencia de tu filtro viejo con la de este producto. Si no estás seguro, escríbenos por WhatsApp con una foto y te confirmamos si es el correcto.</p>")]))
    out.append(("comprar", f"Comprar filtro {m} {r}: dónde y cómo", f"Comprar el filtro {m} {r}",
                f"Compra el filtro {m} {r} para tu nevera en Colombia: pago seguro con Wompi, contra entrega y envío a todo el país.",
                [("Cómo comprar el filtro paso a paso", f"<ol><li>Confirma que tu nevera usa la referencia <b>{r}</b>.</li><li>Agrégalo al carrito y escribe tus datos de envío.</li><li>Paga en línea o elige contra entrega.</li><li>Recibe el número de guía en tu correo y espera el envío.</li></ol>"),
                 ("Envíos a toda Colombia", "<p>Enviamos por transportadora a todo el país. En las ciudades principales el pedido suele llegar en 2 a 4 días hábiles después de aprobado el pago; en municipios más lejanos puede tardar algo más. Consulta tu ciudad en <a href='/ciudades/'>la lista de ciudades</a>.</p>"),
                 ("Pago seguro", "<p>El pago en línea se hace en Wompi, la pasarela de Bancolombia: nosotros no vemos ni guardamos los datos de tu tarjeta. También puedes pagar contra entrega.</p>"),
                 ("Garantía y retracto", "<p>Tienes la garantía legal de la Ley 1480 de 2011 y 5 días hábiles de retracto si el filtro llega sin instalar y en su empaque. Más en <a href='/garantia-y-retracto.php'>garantía y retracto</a>.</p>")]))
    out.append(("como-cambiar", f"Cómo cambiar el filtro {m} {r} paso a paso", f"Cómo cambiar el filtro {m} {r}",
                f"Cómo cambiar el filtro de agua {m} {r}: pasos simples, qué hacer después y cada cuánto repetirlo.",
                [("Antes de empezar", "<ul><li>Ten a mano el filtro nuevo y un paño o recipiente por si cae agua.</li><li>Revisa el manual de tu nevera: la ubicación del filtro cambia según el modelo.</li></ul>"),
                 ("Pasos para un filtro externo" if ext else "Pasos para un filtro interno",
                  ("<ol><li>Cierra la llave de paso del agua que va a la nevera.</li><li>Ubica el filtro en la manguera, por fuera de la nevera.</li><li>Desconecta los acoples con cuidado y retira el filtro viejo.</li><li>Conecta el nuevo respetando la flecha de sentido del agua.</li><li>Abre la llave y revisa que no haya fugas.</li></ol>" if ext else
                   "<ol><li>Abre la puerta y ubica el compartimento del filtro (arriba, en la pared interior o en la base, según el modelo).</li><li>Gira el filtro viejo hasta liberarlo y retíralo.</li><li>Quita las tapas del filtro nuevo, alinéalo y gíralo hasta que quede firme.</li><li>Cierra y deja correr agua del dispensador unos minutos para purgar el aire y el carbón suelto.</li><li>Reinicia el indicador de cambio de filtro si tu nevera lo tiene (mira el manual).</li></ol>")),
                 ("Cada cuánto cambiarlo", "<p>Cada 6 meses o cuando el indicador de tu nevera lo pida. Un filtro vencido deja pasar más sedimentos y sabor, y puede reducir el flujo de agua.</p>"),
                 ("Qué hacer si algo falla", "<p>Si ves fugas, revisa que el filtro esté bien asentado y que los acoples estén en su lugar. Si el agua sale lenta, purga el sistema un poco más. Ante cualquier duda escríbenos por WhatsApp.</p>")]))
    out.append(("cada-cuanto", f"Cada cuánto cambiar el filtro {r} de la nevera", f"Cada cuánto cambiar el filtro {r}",
                f"Cada cuánto se cambia el filtro {m} {r}: cada 6 meses o según el indicador. Señales de que ya toca y qué pasa si lo dejas vencido.",
                [("La regla general: cada 6 meses", f"<p>Para el filtro {r} la recomendación habitual de los fabricantes es cambiarlo <b>cada 6 meses</b> o cuando la luz de tu nevera lo indique, lo que pase primero. Con mucho consumo de agua o agua con sedimentos, puede tocar antes.</p>"),
                 ("Señales de que ya toca", "<ul><li>La luz o el aviso de cambio de filtro está encendido.</li><li>El agua o el hielo saben o huelen raro.</li><li>El agua sale con menos presión.</li><li>El agua se ve turbia o con partículas.</li></ul>"),
                 ("Qué pasa si no lo cambias", "<p>El filtro se satura: deja de retener bien el cloro y los sedimentos, el agua pierde calidad y el flujo baja. Cambiarlo a tiempo protege el sabor del agua y el hielo.</p>"),
                 ("Recordatorio", "<p>Anota la fecha del cambio en el empaque o en tu calendario y programa el siguiente a 6 meses.</p>")]))
    if mod:
        out.append(("compatibilidad", f"Neveras compatibles con el filtro {m} {r}", f"Neveras compatibles con el filtro {r}",
                    f"Modelos de nevera compatibles con el filtro {m} {r}: {', '.join(p['modelos'][:4])} y más. Confirma el tuyo antes de comprar.",
                    [("Modelos que usan este filtro", f"<p>Estos son algunos modelos que usan el filtro {r}: <b>{mod}</b>. La lista no es completa: si tu modelo no aparece, compara la referencia de tu filtro actual.</p>"),
                     ("Cómo confirmar tu modelo", "<p>El modelo está en una etiqueta dentro de la nevera (pared lateral o techo del compartimento de frescos) y en el manual. Si nos lo escribes por WhatsApp, te decimos qué filtro lleva.</p>")]))
    if len(p["alias"]) > 0:
        out.append(("equivalencias", f"Equivalencias y referencias del filtro {m} {r}", f"Referencias equivalentes del filtro {r}",
                    f"Referencias con las que se conoce el filtro {m} {r}: {al}. Cómo saber cuál necesitas.",
                    [("Otras referencias del mismo filtro", f"<p>Este filtro aparece en manuales, tiendas y repuestos con varios códigos: <b>{r}</b>, {al}. Si el código de tu filtro viejo es uno de estos, este es el filtro que buscas.</p>"),
                     ("Por qué hay tantos códigos", "<p>Los fabricantes cambian el empaque o el número de parte, y los distribuidores usan sus propios códigos. Por eso la misma pieza puede venderse con nombres distintos.</p>"),
                     ("Confírmalo antes de pagar", "<p>Envíanos por WhatsApp la referencia que ves en tu filtro viejo y te confirmamos si coincide.</p>")]))
    out.append(("sintomas", f"Agua con mal sabor en nevera {m}: cambia el filtro {r}", f"Nevera {m}: agua con mal sabor o luz de filtro encendida",
                f"Agua con mal sabor, hielo con olor o luz de cambio de filtro en nevera {m}: causas y cuándo cambiar el filtro {r}.",
                [("Causas más comunes", "<ul><li>Filtro vencido o saturado.</li><li>Filtro nuevo sin purgar (aire o carbón suelto).</li><li>Hielo guardado mucho tiempo que absorbe olores.</li><li>Agua de entrada con cloro o sedimentos altos.</li></ul>"),
                 ("Qué hacer", f"<p>Cambia el filtro por un {r} nuevo, deja correr agua unos minutos para purgarlo y desecha el hielo viejo. Reinicia el indicador de filtro según el manual.</p>"),
                 ("Si el problema sigue", "<p>Si después del cambio el agua sigue con mal sabor, revisa la manguera de entrada y la limpieza del depósito de hielo, o consulta a un técnico de tu nevera.</p>")]))
    return out


# ---- guías generales -------------------------------------------------------------------------------------------------------------
GUIAS = [
    ("como-saber-que-filtro-lleva-mi-nevera", "Cómo saber qué filtro lleva mi nevera (Samsung, LG o Whirlpool)", "Cómo saber qué filtro lleva mi nevera",
     "Aprende a identificar el filtro de tu nevera Samsung, LG o Whirlpool: por la referencia del filtro viejo, el modelo o una foto.",
     [("Método 1: mira el filtro viejo", "<p>La referencia suele estar impresa en el cuerpo del filtro o en su empaque: por ejemplo DA29-00020B en Samsung, LT1000P en LG o EDR1RXD1 en Whirlpool.</p>"),
      ("Método 2: busca el modelo de tu nevera", "<p>Está en una etiqueta interna (pared lateral o techo del compartimento de frescos) y en el manual. Con el modelo puedes buscar el filtro en <a href='/'>nuestro buscador</a> o escribirnos.</p>"),
      ("Método 3: una foto por WhatsApp", "<p>Mándanos la foto del filtro viejo o de la etiqueta y te decimos cuál es el correcto antes de que pagues.</p>"),
      ("Filtro interno o externo", "<p>Si tu nevera tiene el filtro dentro, necesitas un filtro interno; si el agua pasa por un filtro en la manguera (por fuera), es externo. Mira la guía de <a href='/guias/filtro-interno-o-externo/'>filtro interno vs externo</a>.</p>")]),
    ("filtro-interno-o-externo", "Filtro interno o externo para nevera: diferencias y cuál elegir", "Filtro interno vs filtro externo",
     "Diferencias entre un filtro interno y uno externo para nevera con dispensador, cuándo usar cada uno y cómo se instalan.",
     [("Filtro interno", "<p>Va dentro de la nevera, en un compartimento hecho para él. Es el que recomienda el fabricante de tu modelo y se cambia sin herramientas.</p>"),
      ("Filtro externo", "<p>Va en la manguera de agua, por fuera de la nevera. Es la opción cuando tu equipo con dispensador no trae filtro interno o cuando buscas una alternativa. Lo encuentras en <a href='/filtros-externos/'>filtros externos</a>.</p>"),
      ("Cuál elegir", "<p>Si tu nevera trae filtro interno, cámbialo por el mismo tipo. Si no lo trae, el externo es la solución.</p>")]),
    ("cada-cuanto-cambiar-el-filtro-de-agua-de-la-nevera", "Cada cuánto cambiar el filtro de agua de la nevera", "Cada cuánto cambiar el filtro de agua",
     "Cada cuánto se cambia el filtro de agua de la nevera, señales de que ya venció y consejos para que dure.",
     [("Cada 6 meses", "<p>Es la recomendación más común de los fabricantes para filtros internos y externos de neveras.</p>"),
      ("Señales de cambio", "<ul><li>Luz de filtro encendida.</li><li>Agua o hielo con sabor u olor.</li><li>Menos presión de agua.</li></ul>"),
      ("Consejos", "<ul><li>Anota la fecha del cambio.</li><li>Purga el filtro nuevo con agua unos minutos.</li><li>Cambia antes si usas mucha agua.</li></ul>")]),
    ("agua-de-la-nevera-sabe-mal", "El agua de la nevera sabe mal: causas y solución", "El agua de la nevera sabe mal",
     "Por qué el agua o el hielo de la nevera saben mal y cómo solucionarlo cambiando el filtro y limpiando el depósito de hielo.",
     [("Causas", "<ul><li>Filtro vencido.</li><li>Filtro nuevo sin purgar.</li><li>Hielo viejo.</li><li>Manguera o depósito sucios.</li></ul>"),
      ("Solución paso a paso", "<ol><li>Cambia el filtro.</li><li>Purga unos minutos.</li><li>Bota el hielo viejo y limpia el depósito.</li><li>Si persiste, revisa la manguera.</li></ol>")]),
    ("que-pasa-si-no-cambio-el-filtro-de-la-nevera", "¿Qué pasa si no cambio el filtro de la nevera?", "Qué pasa si no cambias el filtro",
     "Qué pasa si no cambias el filtro de agua de la nevera: sabor, flujo, hielo y la calidad del agua.",
     [("El filtro se satura", "<p>Con el tiempo retiene menos sedimentos y cloro, y el agua pierde calidad.</p>"),
      ("Menos agua y hielo", "<p>Un filtro tapado reduce el caudal del dispensador y la producción de hielo.</p>"),
      ("Solución", "<p>Cambiarlo cada 6 meses. Encuentra el tuyo en <a href='/'>la tienda</a>.</p>")]),
]

GUIAS += [
    ("como-cambiar-el-filtro-de-agua-de-una-nevera-samsung", "Cómo cambiar el filtro de agua de una nevera Samsung paso a paso", "Cómo cambiar el filtro de una nevera Samsung",
     "Guía para cambiar el filtro de agua de tu nevera o nevecón Samsung: dónde está, cómo sacarlo, cómo instalar el nuevo y cómo reiniciar el indicador.",
     [("Antes de empezar", "<p>Confirma la referencia de tu filtro: en Samsung son comunes <b>DA29-00020B (HAF-CIN)</b>, <b>DA97-17376B (HAF-QIN)</b> y <b>DA29-00003G (Aqua-Pure Plus / HAF-CU1)</b>. Mira la <a href='/filtros-samsung/'>lista de filtros Samsung</a> o compara con tu filtro viejo.</p>"),
      ("Dónde está el filtro", "<p>Según el modelo, el filtro de los nevecones Samsung está en la esquina superior del compartimento de refrigerador, detrás de una tapa, o abajo, detrás de la rejilla frontal. Si no lo encuentras, mira el manual de tu modelo.</p>"),
      ("Pasos", "<ol><li>Abre la tapa del compartimento (si la tiene).</li><li>Gira el filtro viejo hasta liberarlo y retíralo con cuidado.</li><li>Retira las tapas protectoras del filtro nuevo.</li><li>Introduce el filtro nuevo y gíralo hasta que quede firme.</li><li>Cierra la tapa y deja correr agua del dispensador unos minutos para purgar el aire.</li></ol>"),
      ("Reiniciar el indicador", "<p>En muchos modelos se reinicia manteniendo presionado el botón del filtro o de reinicio unos 3 segundos. El botón y el tiempo cambian según el modelo: confirma en tu manual.</p>"),
      ("Cada cuánto", "<p>Cada 6 meses o cuando el indicador lo pida. Compra el repuesto en <a href='/filtros-samsung/'>filtros Samsung</a>.</p>")]),
    ("como-cambiar-el-filtro-de-agua-de-una-nevera-lg", "Cómo cambiar el filtro de agua de una nevera LG paso a paso", "Cómo cambiar el filtro de una nevera LG",
     "Guía para cambiar el filtro de agua de tu nevera o nevecón LG: referencias LT1000P, LT700P, LT800P, LT500P y LT600P, dónde está y cómo instalarlo.",
     [("Antes de empezar", "<p>Las referencias más comunes en LG son <b>LT1000P</b>, <b>LT700P</b>, <b>LT800P</b>, <b>LT500P</b> y <b>5231JA2006 (LT600P)</b>. Compara con tu filtro viejo o mira los <a href='/filtros-lg/'>filtros LG</a>.</p>"),
      ("Dónde está el filtro", "<p>En muchos nevecones LG está en la parte superior interior del refrigerador; en otros, en la base, detrás de la rejilla. Revisa tu manual si no lo ves.</p>"),
      ("Pasos", "<ol><li>Ubica el filtro y, si hay tapa, ábrela.</li><li>Gira el filtro viejo para liberarlo y retíralo.</li><li>Instala el nuevo y gíralo hasta que quede asegurado.</li><li>Cierra la tapa y deja correr agua del dispensador unos minutos.</li></ol>"),
      ("Reiniciar la luz del filtro", "<p>Mantén presionado el botón de filtro o de reinicio unos 3 segundos hasta que el indicador cambie (varía según el modelo).</p>"),
      ("Cada cuánto", "<p>Cada 6 meses. Encuentra tu referencia en <a href='/filtros-lg/'>filtros LG</a>. El <a href='/filtro-lg-lt1000p/'>LT1000P tiene envío gratis</a>.</p>")]),
    ("como-cambiar-el-filtro-de-agua-de-una-nevera-whirlpool", "Cómo cambiar el filtro de agua de una nevera Whirlpool (EveryDrop)", "Cómo cambiar el filtro de una nevera Whirlpool",
     "Guía para cambiar el filtro EveryDrop de tu nevera Whirlpool, Maytag, KitchenAid o Amana: cómo saber cuál es, instalación y reinicio.",
     [("Antes de empezar", "<p>Whirlpool usa los filtros <b>EveryDrop 1 al 5</b> (EDR1RXD1, EDR2RXD1, EDR3RXD1, EDR4RXD1, EDR5RXD1). No son intercambiables: mira la referencia de tu filtro viejo o la lista de <a href='/filtros-whirlpool/'>filtros Whirlpool</a>.</p>"),
      ("Dónde está el filtro", "<p>Según el modelo está en la esquina superior del refrigerador, en la pared lateral, o en la base. Revisa el manual de tu equipo.</p>"),
      ("Pasos", "<ol><li>Ubica y abre el compartimento del filtro.</li><li>Retira el filtro viejo con un giro suave.</li><li>Inserta el nuevo y gíralo hasta que quede firme.</li><li>Deja correr agua del dispensador unos minutos.</li></ol>"),
      ("Reiniciar el indicador", "<p>Mantén presionado el botón de reinicio del filtro unos 3 segundos (cambia según el modelo).</p>"),
      ("Cada cuánto", "<p>Cada 6 meses o cuando el indicador lo pida.</p>")]),
    ("cuanto-cuesta-un-filtro-de-agua-para-nevera", "¿Cuánto cuesta un filtro de agua para nevera en Colombia?", "Cuánto cuesta un filtro de agua para nevera",
     "Precios de los filtros de agua para nevera Samsung, LG y Whirlpool en Colombia: internos y externos, y qué mirar antes de comprar.",
     [("Precios en esta tienda", f"<ul><li>Samsung interno (HAF-CIN, HAF-QIN, Aqua-Pure Plus): <b>{cop(139900)}</b>.</li><li>LG LT1000P: <b>{cop(129900)}</b> con <b>envío gratis</b>.</li><li>Otros filtros LG internos: <b>{cop(160900)}</b>.</li><li>Whirlpool EveryDrop 1 al 5: <b>{cop(164900)}</b>.</li><li>Filtros externos Samsung, LG y Whirlpool: <b>{cop(94900)}</b>.</li></ul><p>El envío, cuando aplica, se calcula antes de pagar.</p>"),
      ("Qué influye en el precio", "<p>La marca y la referencia, si es filtro interno o externo, y el envío. Compra siempre la referencia exacta de tu nevera para que el filtro encaje y funcione bien.</p>"),
      ("Cómo ahorrar", "<p>Cambiar el filtro a tiempo (cada 6 meses) evita problemas de caudal y de calidad del agua. Mira los <a href='/filtros-internos/'>filtros internos</a> y los <a href='/filtros-externos/'>externos</a>.</p>")]),
    ("como-reiniciar-la-luz-del-filtro-de-la-nevera", "Cómo reiniciar la luz o el indicador del filtro de la nevera", "Cómo reiniciar la luz del filtro de la nevera",
     "Qué hacer cuando la luz de cambio de filtro de tu nevera Samsung, LG o Whirlpool sigue encendida después de instalar el filtro nuevo.",
     [("Por qué se queda encendida", "<p>El indicador cuenta el tiempo o el consumo de agua y no sabe que cambiaste el filtro: hay que reiniciarlo.</p>"),
      ("Cómo reiniciarlo", "<p>En muchos modelos se mantiene presionado el botón del filtro o «reset filter» durante unos 3 segundos hasta que la luz cambie o se apague. El botón exacto varía según la marca y el modelo; confirma en tu manual.</p>"),
      ("Si sigue encendida", "<ul><li>Confirma que el filtro quedó bien asegurado.</li><li>Verifica que sea la referencia correcta para tu modelo.</li><li>Prueba de nuevo el reinicio.</li><li>Si persiste, escríbenos por <a href='https://wa.me/573107147299'>WhatsApp</a> con el modelo de tu nevera.</li></ul>")]),
]
