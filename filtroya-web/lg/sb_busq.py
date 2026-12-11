"""Páginas de términos de búsqueda de la tienda de filtros de agua LG (Colombia).
Son las frases con las que la gente busca el filtro de su nevera LG: comprar, precio, referencia, cambio, luz del filtro, sabor del agua, original o compatible.
No salen de Google Keyword Planner ni de capturas de autocompletado: son frases de uso común que conviene medir luego en Search Console.
Tokens: {p1} precio del LT1000P, {pr} precio de los demás filtros internos, {pe} precio del externo, {pk} pack de 2 LT1000P."""

LG_SOP = ("LG Colombia: soporte y manuales", "https://www.lg.com/co/support/")
SIC = ("Superintendencia de Industria y Comercio (derechos del consumidor)", "https://www.sic.gov.co/")
WOMPI = ("Wompi: pagos en línea", "https://wompi.com/")

T = []


def _p(slug, h1, title, prod, desc, resp, secs, faq, rel, ext=()):
    T.append(dict(slug=slug, h1=h1, title=title, prod=prod, desc=desc, resp=resp, secs=secs, faq=faq, rel=list(rel), ext=list(ext)))


_p("filtro-de-agua-para-nevera-lg", "Filtro de agua para nevera LG", "Filtro de agua para nevera LG | Envío gratis", "todos",
   "Qué filtro de agua lleva tu nevera LG: LT1000P, LT700P, LT800P, LT500P, LT600P o externo. Cómo elegir, precios y envío gratis a toda Colombia.",
   "Las neveras LG usan varios filtros: los internos LT1000P, LT700P, LT800P, LT500P y LT600P, y el externo ADQ73693903 que va en la manguera. Cuál necesitas depende del modelo de tu nevera.",
   [("Los tipos de filtro", ["Los filtros internos van dentro de la nevera y se cambian cada seis meses. El externo no va dentro del equipo: se conecta a la línea de agua que llega a la nevera.",
                             "Cada referencia es distinta y no son intercambiables: un filtro que ajusta en un modelo puede no servir en otro."]),
    ("Cómo saber cuál es el tuyo", ["Abre la nevera y busca la etiqueta con el modelo, que empieza por L (por ejemplo LRMVS3006S o LFXS28968S). Escríbelo en el buscador de la tienda y te mostramos el filtro que le corresponde.",
                                     "Si ya sacaste el filtro viejo, mira el código impreso en su cuerpo (LT1000P, LT700P, ADQ74793501…). Si dudas, mándanos la foto de la etiqueta por WhatsApp."])],
   [("¿Todos los filtros sirven para todas las neveras LG?", "No. Cada modelo usa una referencia. Por eso conviene buscar primero el modelo de tu nevera."),
    ("¿El filtro se cambia solo?", "No. Lo cambias tú en pocos minutos y reinicias el aviso del panel."), ("¿Cuánto cuesta?", "El LT1000P cuesta {p1} y los demás {pr}, con envío gratis.")],
   ["filtro-nevera-lg-precio-colombia", "filtro-nevera-lg-por-modelo", "cambio-filtro-nevera-lg-cada-6-meses"], [LG_SOP])
_p("filtro-nevera-lg-precio-colombia", "Precio filtro nevera LG Colombia", "Precio filtro nevera LG Colombia | Envío gratis", "todos",
   "Precio del filtro de agua para nevera LG en Colombia: LT1000P a {p1}, los demás internos y el externo a {pr}, pack de 2 con descuento y envío gratis.",
   "En esta tienda el filtro LT1000P cuesta {p1}; el LT700P, LT800P, LT500P, LT600P y el externo cuestan {pr} cada uno. El envío es gratis a todo el país y se paga en línea.",
   [("Precios de cada filtro", ["LT1000P (ADQ74793501): {p1}. LT700P (ADQ36006101): {pr}. LT800P (ADQ73613401): {pr}. LT500P (5231JA2002A): {pr}. LT600P (5231JA2006): {pr}. Filtro externo (ADQ73693903): {pe}. Son precios en pesos colombianos, con envío incluido.",
                                 "El pack de 2 filtros tiene 5 % de descuento y cubre un año completo de cambios."]),
    ("Por qué el precio puede variar entre tiendas", ["Cambia según si el filtro es del fabricante o compatible, si incluye envío y si es un filtro solo o un juego. Antes de comparar, mira que el código sea exactamente el de tu nevera."]),
    ("Cuánto sale cambiarlo", ["Si lo cambias tú, pagas solo el filtro: no hay mano de obra. Es un trabajo de unos minutos."])],
   [("¿El envío tiene costo?", "No. El envío es gratis a todos los municipios de Colombia."), ("¿Se puede pagar con PSE o Nequi?", "Sí. El pago es en línea con Wompi: tarjeta, PSE, Nequi o Bancolombia."),
    ("¿Hay descuento por comprar dos?", "Sí, el pack de 2 filtros tiene 5 % de descuento.")],
   ["filtro-de-agua-para-nevera-lg", "comprar-filtro-nevera-lg", "pagar-filtro-nevera-lg-pse-nequi"], [WOMPI])
_p("comprar-filtro-nevera-lg", "Comprar filtro de nevera LG", "Comprar filtro nevera LG en Colombia | Envío gratis", "todos",
   "Dónde comprar el filtro de agua de tu nevera LG en Colombia: tienda en línea con envío gratis, pago seguro y asesoría por WhatsApp.",
   "Puedes comprarlo aquí en línea y recibirlo en tu casa en cualquier ciudad de Colombia, con envío gratis, pago seguro con Wompi y ayuda por WhatsApp para confirmar tu referencia.",
   [("Dónde se consigue", ["Se vende en almacenes de cadena, tiendas de repuestos, mercados en línea y tiendas especializadas. La diferencia está en quién te asegura que el filtro sea el de tu modelo y en cuánto tarda en llegar.",
                           "En esta tienda eliges el filtro, pagas en línea y lo recibes en tu dirección en 1 a 8 días hábiles según el municipio."]),
    ("Qué revisar antes de comprar", ["Que el código coincida con el de tu nevera (LT1000P, LT700P, LT800P, LT500P, LT600P o ADQ73693903). Que el precio incluya envío. Que el sitio diga quién vende y cómo contactarlo. Y que tengas derecho de retracto."])],
   [("¿Puedo comprarlo desde cualquier ciudad?", "Sí. Enviamos a todos los municipios de Colombia con envío gratis."), ("¿Y si no sé cuál necesito?", "Escribe el modelo en el buscador o mándanos la foto de la etiqueta por WhatsApp."),
    ("¿Puedo pagar contra entrega?", "No. El pago es solo en línea con Wompi.")],
   ["filtro-nevera-lg-precio-colombia", "filtro-nevera-lg-por-modelo", "filtro-nevera-lg-envio-gratis"], [SIC])
for _k, _c, _r, _al, _md, _px in (
        ("lt1000p", "LT1000P", "ADQ74793501", "LT1000PC, LT1000PCS, ADQ74793502, ADQ747935 y MDJ64844601", "LRMVS3006S, LRFVS3006S y LRMVC2306S", "{p1}"),
        ("lt700p", "LT700P", "ADQ36006101", "LT700PC, ADQ36006102, ADQ360061 y 46-9690", "LFX28968ST, LFX25973ST, LMX25964ST y LFX31925ST", "{pr}"),
        ("lt800p", "LT800P", "ADQ73613401", "LT800PC, LT800PCS, ADQ73613402 y ADQ75795104", "LFXS26973S, LFXS28968S y LMXS28626S", "{pr}"),
        ("lt500p", "LT500P", "5231JA2002A", "5231JA2002B, GEN11042F-08, GEN11042FR-08, ADQ72910901 y 46-9890", "LRSC26925TT, LSC27925ST y LSC27910ST", "{pr}")):
    _p(f"filtro-lg-{_k}", f"Filtro LG {_c} {_r}", f"Filtro LG {_c} {_r} | Precio y envío", _k,
       f"Filtro LG {_c} ({_r}): para qué neveras sirve, referencias equivalentes, precio {_px} y envío gratis a toda Colombia.",
       f"El {_c} es un filtro interno de agua para neveras LG. También se conoce como {_al}. Cuesta {_px} con envío gratis.",
       [("Qué es y cómo se reconoce", [f"Es un filtro de repuesto que va dentro de la nevera. La referencia {_c} aparece impresa en el cuerpo del filtro; si tienes el viejo, compara el código.",
                                        f"Otras formas de nombrarlo: {_r}, {_al}. Son nombres de la misma referencia."]),
        ("Modelos de nevera donde se usa", [f"Entre otros, {_md}. La lista completa está en la tabla de compatibilidad de la tienda. Confirma siempre con la etiqueta de tu nevera, porque el modelo exacto puede cambiar el filtro."])],
       [(f"¿{_r} y {_c} son lo mismo?", "En nuestro catálogo corresponden a la misma referencia."), ("¿Se instala sin técnico?", "Sí, en pocos minutos y sin herramientas especiales; sigue el manual de tu nevera."),
        ("¿Cuándo se cambia?", "Cada seis meses o cuando el panel de la nevera lo pida.")],
       ["filtro-nevera-lg-por-modelo", "lt1000p-vs-lt700p", "cambiar-filtro-agua-nevera-lg"], [LG_SOP])
_p("filtro-lg-lt600p", "Filtro LG LT600P 5231JA2006", "Filtro LG LT600P 5231JA2006 | Precio y envío", "lt600p",
   "Filtro LG LT600P (5231JA2006): referencias equivalentes, cómo confirmar si es el de tu nevera, precio {pr} y envío gratis.",
   "El LT600P es un filtro interno largo para neveras LG. También se conoce como 5231JA2006, 5231JA2006A, 5231JA2006B, 5231JA2006F, LT600 y 46-9990. Cuesta {pr} con envío gratis.",
   [("Cómo se reconoce", ["Es un filtro interno más largo que otros. Mira el código impreso en el filtro que tienes puesto y compáralo con las referencias de arriba."]),
    ("Antes de comprarlo", ["No tenemos una lista fija de modelos para esta referencia. Por eso, mándanos por WhatsApp la foto de la etiqueta de tu nevera o del filtro viejo y te confirmamos antes de que pagues."])],
   [("¿5231JA2006A y LT600P son lo mismo?", "En nuestro catálogo corresponden a la misma referencia."), ("¿Cuánto tarda el envío?", "De 1 a 8 días hábiles según tu municipio."), ("¿Cuánto cuesta?", "{pr} con envío gratis.")],
   ["filtro-nevera-lg-por-modelo", "lt1000p-vs-lt700p", "cambiar-filtro-agua-nevera-lg"], [])
_p("filtro-externo-lg-adq73693903", "Filtro externo LG ADQ73693903", "Filtro externo LG ADQ73693903 FSS-002 | Precio", "ext",
   "Filtro externo LG ADQ73693903 (FSS-002): va en la manguera de agua de neveras sin filtro interno. Precio {pe} y envío gratis.",
   "El ADQ73693903, también llamado FSS-002, 5231JA2012A o 5231JA2012B, es el filtro externo que se conecta a la manguera de agua de la nevera. Cuesta {pe} con envío gratis.",
   [("Cómo funciona un filtro externo", ["Se instala en la manguera de agua que llega a la nevera, por fuera del equipo. Filtra el agua antes de que entre al dispensador y a la fábrica de hielo.",
                                          "Se usa en equipos cuyo diseño no incluye compartimento de filtro interno."]),
    ("Qué debes saber", ["Cierra la llave del agua antes de instalarlo y revisa que no haya fugas al abrirla. Si no te sientes cómodo con tuberías, pide ayuda a un plomero.", "Cámbialo cada seis meses o cuando el agua cambie de sabor."])],
   [("¿Es más fácil o más difícil que el interno?", "Algo más trabajo, porque se conecta a la manguera."), ("¿Necesito herramientas?", "Normalmente un cortador de manguera, según el kit."), ("¿Cuánto cuesta?", "{pe} con envío gratis.")],
   ["filtro-de-agua-para-nevera-lg", "filtro-nevera-lg-por-modelo", "cambiar-filtro-agua-nevera-lg"])
_p("cambiar-filtro-agua-nevera-lg", "Cambiar filtro de agua nevera LG", "Cambiar filtro de agua nevera LG paso a paso", "todos",
   "Paso a paso para cambiar el filtro de agua de tu nevera LG sin técnico: cerrar el agua, quitar el viejo, poner el nuevo y reiniciar la luz.",
   "Cierra la llave del agua, saca el filtro viejo con un cuarto de vuelta, coloca el nuevo hasta que quede firme, abre el agua, deja correr unos litros y reinicia la luz del panel.",
   [("Paso a paso", ["1. Cierra la llave del agua de la nevera. 2. Abre la tapa del compartimento del filtro. 3. Saca el filtro viejo. 4. Coloca el nuevo hasta que quede firme. 5. Abre el agua y revisa que no gotee. 6. Deja correr unos litros para sacar el aire. 7. Reinicia el aviso del panel."]),
    ("Errores comunes", ["Dejar el agua abierta al cambiar el filtro, no purgar los primeros litros y olvidar reiniciar el aviso del panel.", "El botón de reinicio cambia según el modelo; mira el manual de tu nevera."])],
   [("¿Necesito un técnico?", "No. Es un trabajo de pocos minutos."), ("¿Por qué sale agua con burbujas?", "Es aire en la línea. Déjala correr unos minutos."), ("¿Cada cuánto?", "Cada seis meses.")],
   ["luz-roja-filtro-nevera-lg", "reiniciar-indicador-filtro-lg", "cambio-filtro-nevera-lg-cada-6-meses"], [LG_SOP])
_p("luz-roja-filtro-nevera-lg", "Luz roja filtro nevera LG", "Luz roja filtro nevera LG | Solución", "todos",
   "Qué significa la luz roja o naranja del filtro en una nevera LG, qué hacer y cómo apagarla después de cambiar el filtro.",
   "La luz del filtro avisa que ya pasó el tiempo de uso, normalmente cerca de los seis meses. Cambia el filtro y reinicia el aviso desde el panel.",
   [("Qué significa", ["No es una falla de la nevera: es un recordatorio de cambio. No mide el estado real del agua, solo el tiempo."]),
    ("Qué hacer", ["Compra el filtro de tu referencia, cámbialo y reinicia el aviso. En muchos modelos se mantiene presionado el botón del filtro unos segundos. Confirma el paso exacto en el manual de tu nevera."])],
   [("¿La luz se apaga sola?", "No. Seguirá encendida hasta que reinicies el aviso."), ("¿Necesito técnico?", "No."), ("¿Qué pasa si la ignoro?", "El agua y el hielo pueden empeorar poco a poco.")],
   ["reiniciar-indicador-filtro-lg", "cambiar-filtro-agua-nevera-lg", "filtro-nevera-lg-por-modelo"], [LG_SOP])
_p("reiniciar-indicador-filtro-lg", "Reiniciar indicador filtro LG", "Reiniciar indicador filtro LG | Botón y tiempo", "todos",
   "Cómo reiniciar el indicador del filtro de agua en una nevera LG después del cambio: botón, tiempo y qué hacer si no se apaga.",
   "Después de cambiar el filtro, mantén presionado unos segundos el botón del filtro del panel hasta que la luz se apague. El botón exacto cambia según el modelo; revisa el manual.",
   [("Cómo hacerlo", ["Cambia primero el filtro. Luego busca en el panel el botón del filtro o de la alarma y manténlo presionado unos segundos. La luz debe apagarse o cambiar de color."]),
    ("Si no se apaga", ["Verifica que el filtro quede bien colocado y repite el paso. Si sigue encendida, consulta el manual de tu modelo o al servicio técnico."])],
   [("¿Reiniciar el aviso limpia el agua?", "No. Primero hay que cambiar el filtro."), ("¿Cuánto debo presionar?", "Unos segundos, según el modelo."), ("¿Dónde está el manual?", "En la caja de la nevera o en el soporte de LG Colombia.")],
   ["luz-roja-filtro-nevera-lg", "cambiar-filtro-agua-nevera-lg", "cambio-filtro-nevera-lg-cada-6-meses"], [LG_SOP])
_p("cambio-filtro-nevera-lg-cada-6-meses", "Cambio de filtro nevera LG cada 6 meses", "Cambio filtro nevera LG cada 6 meses | Señales", "todos",
   "Cada cuánto cambiar el filtro de agua de la nevera LG: lo habitual es cada seis meses. Señales de que ya toca y qué pasa si lo estiras.",
   "Lo habitual es cambiar el filtro de la nevera LG cada seis meses, o antes si el agua cambia de sabor o el dispensador sale débil.",
   [("Señales de que toca", ["El indicador del panel se enciende, el agua o el hielo saben distinto, el chorro sale más débil o pasaron seis meses desde el último cambio."]),
    ("Si lo usas poco", ["Aunque uses poco el dispensador, el filtro también envejece. No conviene estirarlo mucho más de seis meses."])],
   [("¿Puedo cambiarlo cada año?", "No es lo recomendable."), ("¿El aviso se enciende solo?", "Depende del modelo."), ("¿Hay recordatorio?", "Sí, en la sección de herramientas puedes crear uno.")],
   ["luz-roja-filtro-nevera-lg", "cambiar-filtro-agua-nevera-lg", "agua-nevera-lg-mal-sabor"])
_p("agua-nevera-lg-mal-sabor", "Agua de nevera LG con mal sabor", "Agua de nevera LG con mal sabor | Solución", "todos",
   "Causas del mal sabor del agua en una nevera LG y cómo solucionarlo: filtro vencido, aire en la línea, depósito sucio u olores del congelador.",
   "Casi siempre es el filtro: si pasaron seis meses, cámbialo. Si es nuevo, deja correr agua unos minutos para sacar el aire y revisa el depósito de hielo.",
   [("Causas más comunes", ["Filtro vencido, filtro nuevo sin purgar, depósito de hielo con olores y alimentos sin tapar en el congelador."]),
    ("Qué hacer", ["Cambia el filtro, deja correr agua varios minutos, lava el depósito de hielo y tapa los alimentos."])],
   [("¿Es peligroso?", "Un mal sabor no siempre implica un riesgo, pero conviene resolverlo."), ("¿Cuántos vasos debo botar?", "Los primeros después del cambio."), ("¿Y si sigue igual?", "Escríbenos o consulta al servicio técnico.")],
   ["cambiar-filtro-agua-nevera-lg", "hielo-nevera-lg-opaco", "cambio-filtro-nevera-lg-cada-6-meses"])
_p("hielo-nevera-lg-opaco", "Hielo de nevera LG opaco o con mal sabor", "Hielo nevera LG opaco o con mal sabor", "todos",
   "Por qué el hielo de la nevera LG sale opaco, huele o sabe mal y cómo mejorarlo: filtro, limpieza del depósito y olores.",
   "El hielo absorbe lo que hay alrededor. Cambia el filtro, vacía y lava el depósito de hielo y tapa los alimentos del congelador.",
   [("Causas", ["Filtro vencido, hielo viejo guardado mucho tiempo, olores del congelador y agua con aire."]),
    ("Solución", ["Cambia el filtro, bota las primeras tandas de hielo y limpia el depósito con un paño húmedo."])],
   [("¿Cuántas tandas debo botar?", "Las primeras después del cambio."), ("¿Es normal que sea opaco?", "A veces por el aire disuelto; si persiste, cambia el filtro."), ("¿Cada cuánto limpio el depósito?", "Cada vez que cambies el filtro.")],
   ["agua-nevera-lg-mal-sabor", "cambiar-filtro-agua-nevera-lg", "dispensador-nevera-lg-no-sale-agua"])
_p("dispensador-nevera-lg-no-sale-agua", "Dispensador nevera LG no sale agua", "Dispensador nevera LG no sale agua | Causas", "todos",
   "La nevera LG no saca agua del dispensador: revisa la llave de paso, el filtro, la manguera y el congelado antes de llamar al técnico.",
   "Revisa en orden: la llave de agua abierta, el filtro (cámbialo si pasó de seis meses o ponlo de nuevo bien firme), la manguera sin dobleces y que no haya hielo congelado en la línea.",
   [("Qué revisar primero", ["La llave de paso, el filtro y la manguera. Muchas veces el problema es un filtro saturado o mal colocado."]),
    ("Cuándo llamar al técnico", ["Si ya cambiaste el filtro, purgaste el aire y sigue sin salir agua, puede ser la válvula de entrada o una congelación en la línea."])],
   [("¿Puede ser solo el filtro?", "Sí, es una de las causas más comunes."), ("¿Cuánto debo dejar correr el agua?", "Unos minutos tras el cambio."), ("¿Cómo sé qué filtro lleva mi nevera?", "Con el modelo en el buscador de la tienda.")],
   ["cambiar-filtro-agua-nevera-lg", "luz-roja-filtro-nevera-lg", "filtro-nevera-lg-por-modelo"])
_p("filtro-nevera-lg-original", "Filtro nevera LG original", "Filtro nevera LG original | Cómo reconocerlo", "todos",
   "Qué revisar para saber si el filtro de tu nevera LG es del fabricante o compatible: referencia, empaque, vendedor y garantía.",
   "Para saber si un filtro es del fabricante, compara la referencia exacta, mira el empaque sellado, pregunta quién vende y revisa la garantía y el retracto.",
   [("Los filtros de esta tienda", ["Los filtros que vendemos son originales de LG y los vendemos como distribuidor autorizado. Llegan nuevos, en su empaque y con la referencia que escogiste."]), ("Señales a revisar", ["La referencia debe coincidir con la de tu nevera. El empaque debe llegar sellado. El vendedor debe decir claramente quién es y cómo contactarlo."]),
    ("Sobre la garantía de tu nevera", ["Revisa el manual de tu nevera y la información de LG sobre el uso de filtros. Antes de comprar, pregúntanos por WhatsApp qué filtro enviamos."])],
   [("¿Todos los filtros con la misma referencia son iguales?", "Pueden verse parecidos, pero el empaque, el vendedor y la garantía no siempre lo son."), ("¿Qué hago si el filtro no sirve?", "Si es un producto sin usar, aplica el retracto."), ("¿Qué filtro venden?", "Filtros originales de LG, nuevos y en su empaque. Si tienes dudas del modelo, escríbenos antes de pagar.")],
   ["filtro-compatible-nevecon-lg", "comprar-filtro-nevera-lg", "garantia-filtro-nevera-lg"], [SIC])
_p("filtro-nevera-lg-por-modelo", "Filtro nevera LG por modelo", "Filtro nevera LG por modelo | Tabla", "todos",
   "Qué filtro de agua lleva tu nevera LG según el modelo: LRMVS3006S, LFXS28968S, LFX28968ST y más. Escribe tu modelo y confírmalo.",
   "Escribe el modelo de tu nevera LG (empieza por L) en el buscador de la tienda y te mostramos el filtro que le corresponde. Si no está en la lista, mándanos la foto de la etiqueta por WhatsApp.",
   [("Dónde está el modelo", ["En una etiqueta dentro de la nevera, normalmente en una pared lateral del compartimento de refrigeración, o en el marco interior de la puerta."]),
    ("Ejemplos de modelos", ["LRMVS3006S, LRFVS3006S y LRMVC2306S usan el LT1000P. LFX28968ST, LFX25973ST, LMX25964ST y LFX31925ST usan el LT700P. LFXS26973S, LFXS28968S y LMXS28626S usan el LT800P. LRSC26925TT, LSC27925ST y LSC27910ST usan el LT500P. Confirma siempre con tu etiqueta."])],
   [("¿Y si mi modelo no aparece?", "Mándanos la foto de la etiqueta por WhatsApp."), ("¿El número de serie sirve?", "No. Necesitamos el modelo."), ("¿Cuánto cuesta el filtro?", "El LT1000P cuesta {p1}; los demás {pr}.")],
   ["filtro-de-agua-para-nevera-lg", "lt1000p-vs-lt700p", "filtro-nevecon-lg"])
_p("lt1000p-vs-lt700p", "LT1000P vs LT700P", "LT1000P vs LT700P | Diferencias filtro LG", "todos",
   "Qué diferencia hay entre el filtro LG LT1000P (ADQ74793501) y el LT700P (ADQ36006101) y cuál lleva tu nevera.",
   "El LT1000P (ADQ74793501) y el LT700P (ADQ36006101) son referencias distintas y no son intercambiables: cada una corresponde a otros modelos de nevera.",
   [("La referencia", ["Cada filtro tiene un código propio. Mira el que está impreso en el filtro que tienes puesto."]),
    ("Las neveras", ["El LT1000P lo usan modelos como LRMVS3006S y LRFVS3006S. El LT700P, modelos como LFX28968ST y LFX25973ST. Confirma el tuyo en el buscador."])],
   [("¿Son intercambiables?", "No."), ("¿Cuál es más barato?", "El LT1000P cuesta {p1} y el LT700P {pr}."), ("¿Cómo confirmo el mío?", "Con la etiqueta de la nevera o la foto por WhatsApp.")],
   ["filtro-lg-lt1000p", "filtro-lg-lt700p", "filtro-nevera-lg-por-modelo"])
_p("filtro-nevera-lg-envio-gratis", "Filtro nevera LG envío gratis Colombia", "Filtro nevera LG envío gratis Colombia", "todos",
   "Filtro de agua para nevera LG con envío gratis a todos los municipios de Colombia: tiempos de entrega, cómo pagar y qué incluye el pedido.",
   "El envío es gratis a los 32 departamentos y a todos los municipios. Tarda de 1 a 8 días hábiles según el lugar y se paga solo en línea con Wompi.",
   [("Cuánto tarda", ["Las ciudades principales reciben primero; los municipios pequeños y las zonas apartadas pueden tardar más. En cada página de ciudad ves el tiempo estimado."]),
    ("Qué incluye", ["El filtro nuevo en su empaque, el envío sin costo y ayuda por WhatsApp para confirmar tu referencia."])],
   [("¿Cobran envío?", "No."), ("¿Envían a municipios pequeños?", "Sí, a todos los municipios de los 32 departamentos."), ("¿Puedo pagar contra entrega?", "No. El pago es en línea.")],
   ["filtro-nevera-lg-precio-colombia", "comprar-filtro-nevera-lg", "pagar-filtro-nevera-lg-pse-nequi"])
_p("pagar-filtro-nevera-lg-pse-nequi", "Pagar filtro nevera LG PSE Nequi tarjeta", "Pagar filtro nevera LG PSE, Nequi o tarjeta", "todos",
   "Paga el filtro de tu nevera LG en línea con tarjeta, PSE, Nequi o Bancolombia en Wompi: pasos, medios de pago y qué pasa después.",
   "El pago es solo en línea, en la pasarela de Wompi: eliges el filtro, pagas con tarjeta, PSE, Nequi o Bancolombia y recibes la confirmación en tu correo.",
   [("Cómo pagar", ["Elige el filtro, agrégalo al carrito, escribe tu dirección y pulsa pagar. Te llevamos a la pasarela de Wompi."]),
    ("Seguridad", ["Los datos de la tarjeta se escriben en la página de Wompi. La tienda no los ve ni los guarda."])],
   [("¿Puedo pagar sin tarjeta?", "Sí, con PSE, Nequi o Bancolombia."), ("¿Hay contra entrega?", "No."), ("¿Me llega confirmación?", "Sí, por correo y puedes pedirla por WhatsApp.")],
   ["filtro-nevera-lg-precio-colombia", "comprar-filtro-nevera-lg", "garantia-filtro-nevera-lg"], [WOMPI])
_p("garantia-filtro-nevera-lg", "Garantía y devolución filtro nevera LG", "Garantía y devolución filtro nevera LG", "todos",
   "Garantía, retracto y devolución del filtro de agua para nevera LG: plazos, condiciones y cómo pedirlo.",
   "Tienes 5 días hábiles de retracto desde que recibes el filtro, con el producto sin usar y en su empaque. También aplica la garantía legal.",
   [("Retracto", ["Aplica a compras a distancia. El producto debe estar sin usar y en su empaque original."]), ("Cómo pedirlo", ["Escríbenos por WhatsApp con tu número de pedido. Revisa los términos de la tienda para los detalles."])],
   [("¿Cuántos días tengo?", "5 días hábiles desde que recibes el filtro."), ("¿Y si llega equivocado?", "Escríbenos con tu número de pedido para resolverlo."), ("¿Quién cubre el envío de devolución?", "Está detallado en los términos de la tienda.")],
   ["filtro-nevera-lg-original", "pagar-filtro-nevera-lg-pse-nequi", "comprar-filtro-nevera-lg"], [SIC])
_p("pack-2-filtros-nevera-lg", "Pack 2 filtros nevera LG", "Pack 2 filtros nevera LG | 5 % descuento", "todos",
   "Pack de 2 filtros para nevera LG con 5 % de descuento: cubre un año completo de cambios cada seis meses.",
   "El pack de 2 filtros del mismo modelo tiene 5 % de descuento y cubre un año de cambios, uno cada seis meses.",
   [("Por qué conviene", ["Cambias el filtro cada seis meses; con dos tienes el año resuelto y no te quedas sin repuesto."]), ("Cómo guardarlo", ["Déjalo en su empaque cerrado, en un lugar fresco y seco, hasta el día del cambio."])],
   [("¿Cuánto ahorro?", "5 % sobre el precio de dos filtros."), ("¿Los dos son iguales?", "Sí, el pack es de la misma referencia."), ("¿El envío es gratis?", "Sí.")],
   ["filtro-nevera-lg-precio-colombia", "cambio-filtro-nevera-lg-cada-6-meses", "comprar-filtro-nevera-lg"])
_p("filtro-agua-nevera-lg-puertas-francesas", "Filtro agua nevera LG puertas francesas", "Filtro agua nevera LG puertas francesas", "todos",
   "Qué filtro de agua usa una nevera LG de puertas francesas (french door): cómo confirmar la referencia por modelo y comprar con envío gratis.",
   "Muchas neveras LG de puertas francesas usan filtros internos como el LT1000P, LT700P o LT800P, según el modelo. Confírmalo con la etiqueta.",
   [("Cómo confirmarlo", ["Busca la etiqueta con el modelo y escríbelo en el buscador. Los modelos que empiezan por LRMVS, LRFVS, LFX o LFXS son ejemplos de esta familia."])],
   [("¿Todas las french door usan el mismo filtro?", "No. Depende del modelo exacto."), ("¿Dónde está el filtro?", "Dentro del compartimento de alimentos en la mayoría; revisa el manual."), ("¿Hay envío gratis?", "Sí.")],
   ["filtro-nevera-lg-por-modelo", "lt1000p-vs-lt700p", "filtro-nevecon-lg"])
_p("filtro-nevecon-lg", "Filtro nevecón LG", "Filtro nevecón LG precio | LT1000P y más", "todos",
   "Filtro para nevecón LG: LT1000P, LT700P, LT800P y externo. Cómo elegir por modelo, precio con envío gratis y pago en línea.",
   "Para un nevecón LG el filtro depende del modelo: LT1000P, LT700P, LT800P u otro. Escribe tu modelo en el buscador y confírmalo antes de pagar.",
   [("Cómo elegir", ["Busca el modelo en la etiqueta interna. Si tu nevecón no tiene compartimento de filtro, puede usar el filtro externo."]), ("Precios", ["El LT1000P cuesta {p1}; los demás filtros {pr}. Envío gratis."])],
   [("¿Cuál es el más pedido?", "El LT1000P."), ("¿Y si no tiene filtro interno?", "Consulta el filtro externo."), ("¿Cuánto tarda?", "De 1 a 8 días hábiles.")],
   ["filtro-nevera-lg-por-modelo", "lt1000p-vs-lt700p", "filtro-externo-lg-adq73693903"])
_p("mantenimiento-dispensador-agua-nevera-lg", "Mantenimiento dispensador agua nevera LG", "Mantenimiento dispensador agua nevera LG", "todos",
   "Cómo cuidar el dispensador de agua de la nevera LG: cambio de filtro, limpieza de la bandeja, depósito de hielo y revisión de la manguera.",
   "Cambia el filtro cada seis meses, limpia la bandeja y el depósito de hielo, revisa la manguera y los empaques de las puertas.",
   [("Lista rápida", ["Filtro nuevo, aviso reiniciado, depósito de hielo lavado, compartimento del filtro limpio, manguera sin dobleces y empaques limpios."])],
   [("¿Cada cuánto?", "Aprovecha el día del cambio de filtro, cada seis meses."), ("¿Puedo programar un recordatorio?", "Sí, hay una herramienta en la tienda."), ("¿Necesito técnico?", "No para esto.")],
   ["cambio-filtro-nevera-lg-cada-6-meses", "cambiar-filtro-agua-nevera-lg", "hielo-nevera-lg-opaco"])
_p("filtro-nevera-lg-cerca-de-mi", "Filtro nevera LG cerca de mí", "Filtro nevera LG cerca de mí | Envío a tu ciudad", "todos",
   "Filtro de agua para nevera LG en tu ciudad: enviamos a todos los municipios de Colombia con envío gratis y pago en línea.",
   "No necesitas buscar una tienda cerca: el filtro llega a tu casa en cualquier municipio de Colombia, con envío gratis y pago en línea.",
   [("Cómo funciona", ["Busca tu ciudad en la tienda, elige el filtro de tu nevera, paga en línea y recíbelo en 1 a 8 días hábiles."])],
   [("¿Tienen tienda física?", "Es una tienda en línea con envíos a todo el país."), ("¿Envían a mi municipio?", "Sí, a todos."), ("¿Cuánto tarda?", "Según tu municipio; lo ves en su página.")],
   ["filtro-nevera-lg-envio-gratis", "comprar-filtro-nevera-lg", "filtro-nevera-lg-por-modelo"])
_p("filtro-lg-lrmvs3006s", "Filtro LG LRMVS3006S", "Filtro LG LRMVS3006S | LT1000P", "lt1000p",
   "Filtro de agua para la nevera LG LRMVS3006S: referencia LT1000P (ADQ74793501), precio {p1} y envío gratis a toda Colombia.",
   "En nuestro catálogo, el LRMVS3006S usa el filtro LT1000P (ADQ74793501). Confirma el modelo completo en tu etiqueta antes de pagar. Cuesta {p1} con envío gratis.",
   [("Qué filtro lleva", ["El LT1000P también se conoce como ADQ74793501, LT1000PC y LT1000PCS. Se cambia cada seis meses."]), ("Cómo confirmarlo", ["Mira la etiqueta dentro de la nevera o escríbenos por WhatsApp con la foto."])],
   [("¿Mi modelo termina distinto?", "Confírmalo con la etiqueta; el sufijo puede cambiar el filtro."), ("¿Cuánto cuesta?", "{p1} con envío gratis."), ("¿Cómo lo instalo?", "Mira la guía de instalación del LT1000P en el blog.")],
   ["filtro-lg-lt1000p", "filtro-nevera-lg-por-modelo", "cambiar-filtro-agua-nevera-lg"])
_p("comprar-filtro-nevera-lg-online", "Comprar filtro nevera LG online", "Comprar filtro nevera LG online | Pago seguro", "todos",
   "Cómo comprar el filtro de tu nevera LG por internet con seguridad: confirma la referencia, revisa quién vende y paga en pasarela.",
   "Confirma la referencia con el modelo de tu nevera, revisa que la tienda diga quién es y pague solo en una pasarela reconocida como Wompi.",
   [("Pasos", ["Busca el modelo, elige el filtro, revisa el envío y el retracto y paga en línea."]), ("Señales de alerta", ["Precios muy bajos, datos de contacto ausentes o pedirte consignar a una cuenta personal."])],
   [("¿Es seguro pagar en línea?", "El pago se hace en Wompi, no en la tienda."), ("¿Y si pido el filtro equivocado?", "Hay 5 días de retracto con el producto sin usar."), ("¿Hay ayuda?", "Sí, por WhatsApp.")],
   ["comprar-filtro-nevera-lg", "pagar-filtro-nevera-lg-pse-nequi", "garantia-filtro-nevera-lg"], [SIC, WOMPI])
_p("nevera-lg-sin-filtro-de-agua", "Nevera LG sin filtro de agua", "Nevera LG sin filtro de agua | Qué pasa", "todos",
   "Qué pasa si usas la nevera LG sin filtro de agua: el agua y el hielo ya no se filtran. Cuándo conviene volver a ponerlo.",
   "La nevera sigue enfriando, pero el agua y el hielo del dispensador dejan de pasar por el filtro. Conviene volver a instalar uno pronto.",
   [("Qué cambia", ["El agua puede saber distinto y el hielo se hace con esa misma agua."]), ("Qué hacer", ["Instala el filtro de tu referencia o, si tu modelo lo trae, el tapón de repuesto según el manual."])],
   [("¿Se daña la nevera?", "No por unos días."), ("¿Qué filtro necesito?", "El que corresponde a tu modelo."), ("¿Puedo usar el externo?", "Solo si tu equipo se conecta a la línea de agua.")],
   ["filtro-nevera-lg-por-modelo", "cambiar-filtro-agua-nevera-lg", "filtro-externo-lg-adq73693903"])
_p("repuesto-filtro-nevera-lg", "Repuesto filtro nevera LG", "Repuesto filtro nevera LG | LT1000P y más", "todos",
   "Repuesto de filtro de agua para nevera LG: LT1000P, LT700P, LT800P, LT500P, LT600P y externo con envío gratis a toda Colombia.",
   "Los repuestos disponibles son LT1000P, LT700P, LT800P, LT500P, LT600P y el externo ADQ73693903. Se piden por modelo de nevera y llegan con envío gratis.",
   [("Repuestos disponibles", ["LT1000P a {p1}. LT700P, LT800P, LT500P, LT600P y externo a {pr}. Pack de 2 con 5 % de descuento."]),
    ("Cómo elegir", ["Busca el modelo en la etiqueta interna de la nevera y compáralo con la tabla de compatibilidad, o mira el código impreso en el filtro viejo."])],
   [("¿El repuesto trae instrucciones?", "El paso a paso está en el blog para cada filtro."), ("¿Hay repuesto para todas las neveras?", "Para los modelos de la tabla de compatibilidad; si el tuyo no está, escríbenos."), ("¿Cuánto tarda?", "De 1 a 8 días hábiles.")],
   ["filtro-nevera-lg-por-modelo", "filtro-nevera-lg-precio-colombia", "comprar-filtro-nevera-lg"])
_p("filtro-compatible-nevecon-lg", "Filtro compatible nevecón LG", "Filtro compatible nevecón LG | Qué revisar", "todos",
   "Qué es un filtro compatible para nevecón LG, en qué se diferencia del original y qué revisar antes de comprarlo: código, forma y garantía.",
   "Un filtro compatible lo fabrica un tercero para encajar en tu nevecón. Antes de comprar uno, revisa código, forma, quién vende y la garantía de tu nevera.",
   [("Qué revisar", ["Que el código sea el de tu nevera, que la forma coincida, que el vendedor diga si es original o compatible y que tengas factura y retracto."]),
    ("Diferencia de precio", ["Los compatibles suelen costar menos. Compara la misma referencia y mira qué tanto ajusta y filtra, no solo el precio."])],
   [("¿Un compatible anula la garantía?", "Revisa la garantía de tu nevera en su manual."), ("¿Cómo sé si es original?", "Pide factura, mira el empaque y pregunta al vendedor."), ("¿Qué filtro venden?", "Vendemos filtros originales de LG, no compatibles. Si prefieres confirmarlo, escríbenos por WhatsApp.")],
   ["filtro-nevera-lg-original", "comprar-filtro-nevera-lg", "filtro-nevera-lg-precio-colombia"], [SIC])
_p("filtro-lg-adq74793501", "Filtro LG ADQ74793501", "Filtro LG ADQ74793501 | Es el LT1000P", "lt1000p",
   "Filtro LG ADQ74793501: es la referencia del LT1000P. Neveras compatibles, otros códigos (LT1000PC, MDJ64844601), precio {p1} y envío gratis.",
   "El ADQ74793501 es otro nombre del filtro LT1000P. También aparece como ADQ74793502, LT1000PC, LT1000PCS y MDJ64844601. Cuesta {p1} con envío gratis.",
   [("Por qué hay tantos códigos", ["Un mismo filtro se publica con varios códigos: el del fabricante, el de repuesto y los de tiendas. Mira siempre el impreso en el filtro viejo."]), ("Cómo no equivocarte", ["Si tu filtro dice LT1000P o ADQ74793501, es esta referencia. Si dudas, mándanos la foto por WhatsApp."])],
   [("¿ADQ74793501 y LT1000P son lo mismo?", "Sí, en nuestro catálogo."), ("¿Y el MDJ64844601?", "También aparece como equivalente del LT1000P."), ("¿Cuánto cuesta?", "{p1} con envío gratis.")],
   ["filtro-lg-lt1000p", "lt1000p-vs-lt700p", "filtro-nevera-lg-por-modelo"])
_p("filtro-lg-5231ja2002a", "Filtro LG 5231JA2002A", "Filtro LG 5231JA2002A | Es el LT500P", "lt500p",
   "Filtro LG 5231JA2002A: es la referencia del LT500P. Otros códigos (5231JA2002B, GEN11042F-08), neveras y precio {pr} con envío gratis.",
   "El 5231JA2002A es otro nombre del filtro LT500P. También aparece como 5231JA2002B, GEN11042F-08, GEN11042FR-08, ADQ72910901 y 46-9890. Cuesta {pr} con envío gratis.",
   [("Cómo reconocerlo", ["Mira el código impreso en el filtro que tienes puesto y compáralo con esta lista."]), ("Neveras", ["Entre otras, LRSC26925TT, LSC27925ST y LSC27910ST. Confirma con la etiqueta de tu nevera."])],
   [("¿5231JA2002A y LT500P son lo mismo?", "Sí, en nuestro catálogo."), ("¿Cuánto cuesta?", "{pr} con envío gratis."), ("¿Cómo lo cambio?", "Mira la guía de instalación del LT500P en el blog.")],
   ["filtro-lg-lt500p", "filtro-nevera-lg-por-modelo", "cambiar-filtro-agua-nevera-lg"])

_M = {t["slug"]: t["slug"] for t in T}
BYSLUG = {t["slug"]: t for t in T}
for _t in T:
    for _s in _t["rel"]:
        assert _s in BYSLUG, (_t["slug"], _s)

# Frases de búsqueda frecuentes, con la página que responde cada una
VERBATIM = [
 ("filtro nevera lg", "filtro-de-agua-para-nevera-lg"), ("filtro de agua lg", "filtro-de-agua-para-nevera-lg"), ("filtro nevera lg original", "filtro-nevera-lg-original"),
 ("filtro lt1000p", "filtro-lg-lt1000p"), ("filtro lg lt1000p precio", "filtro-lg-lt1000p"), ("filtro lg adq74793501", "filtro-lg-adq74793501"),
 ("filtro lg lt700p", "filtro-lg-lt700p"), ("filtro lg lt800p", "filtro-lg-lt800p"), ("filtro lg lt500p", "filtro-lg-lt500p"), ("filtro lg 5231ja2002a", "filtro-lg-5231ja2002a"),
 ("filtro lg lt600p", "filtro-lg-lt600p"), ("filtro externo lg", "filtro-externo-lg-adq73693903"), ("filtro lg adq73693903", "filtro-externo-lg-adq73693903"),
 ("filtro nevecon lg", "filtro-nevecon-lg"), ("filtro nevecon lg precio", "filtro-nevecon-lg"), ("filtro de agua lg precio", "filtro-nevera-lg-precio-colombia"),
 ("filtro nevera lg puertas francesas", "filtro-agua-nevera-lg-puertas-francesas"), ("filtro lg lrmvs3006s", "filtro-lg-lrmvs3006s"),
 ("filtro compatible nevera lg", "filtro-compatible-nevecon-lg"), ("comprar filtro nevera lg", "comprar-filtro-nevera-lg"), ("repuesto filtro nevera lg", "repuesto-filtro-nevera-lg"),
 ("cambiar filtro nevera lg", "cambiar-filtro-agua-nevera-lg"), ("luz roja filtro nevera lg", "luz-roja-filtro-nevera-lg"), ("lt1000p vs lt700p", "lt1000p-vs-lt700p"),
]
