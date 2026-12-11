"""Páginas legales de la Tienda B (PHP, leen los datos del negocio desde api/config.php).
Se escriben tal cual en la carpeta de salida: terminos.php, privacidad.php, garantia-y-retracto.php, pqr.php.
Son una base redactada con la normativa colombiana vigente al escribirla; deben ser revisadas por un abogado o el contador del titular."""
import datetime

_M = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_es(d=None):
    d = d or datetime.date.today()
    return f"{d.day} de {_M[d.month - 1]} de {d.year}"


# Datos de contacto sin dejar "Correo: ." cuando el correo aún no está en config.php
CONTACTO = ("WhatsApp y teléfono: <?= h($n['telefono']) ?>. <?= trim((string) $n['correo']) !== '' ? 'Correo: ' . h($n['correo']) . '. ' : '' ?>"
            "Atención: <?= h(rtrim($n['horario'], '.')) ?>.")
CORREO_O_WA = "<?= trim((string) $n['correo']) !== '' ? 'al correo ' . h($n['correo']) . ' o ' : '' ?>por WhatsApp al <?= h($n['telefono']) ?>"


def _cab(titulo, desc, ruta, ley, vig):
    return (f"<?php require __DIR__ . '/partes.php'; $n = cfg()['negocio']; cabeza('{titulo} | ' . $n['nombre'], '{desc}', '{ruta}'); ?>\n"
            f"<article class=\"legal\">\n<h1>{titulo}</h1>\n<p class=\"m\">{ley} Vigente desde el {vig}.</p>\n")


PIE = "</article>\n<?php pie(); ?>\n"


def terminos(vig):
    return _cab("Términos y condiciones", "Términos y condiciones de compra: medios de pago, envíos, garantía, derecho de retracto, reversión del pago y datos del vendedor.",
                "/terminos.php", "Ley 1480 de 2011 (Estatuto del Consumidor), Ley 527 de 1999 y Decreto 587 de 2016.", vig) + f"""<nav class="toc" aria-label="Contenido"><a href="#vendedor">Vendedor</a> · <a href="#compra">Compra y pago</a> · <a href="#envios">Envíos</a> · <a href="#garantia">Garantía</a> · <a href="#retracto">Retracto</a> · <a href="#reversion">Reversión</a> · <a href="#pqr">Reclamos</a> · <a href="/privacidad.php">Datos personales</a></nav>
<h2 id="vendedor">1. Quién vende</h2><p><?= identificacion() ?> {CONTACTO}</p>
<p>Esta tienda en línea vende filtros de agua de repuesto para neveras LG. Estos términos regulan todas las compras hechas en este sitio y se entienden aceptados al pagar el pedido. Si no estás de acuerdo con ellos, no hagas la compra.</p>
<h2 id="compra">2. Cómo se compra y cómo se paga</h2>
<ol><li>Escoges el filtro y lo agregas al carrito.</li><li>Escribes tus datos de contacto y la dirección de entrega.</li><li>Te llevamos a la página de pago de la pasarela Wompi (Bancolombia), donde pagas con tarjeta débito o crédito, PSE, Nequi o botón Bancolombia.</li><li>Cuando el banco aprueba el pago, te llega la confirmación al correo y preparamos el despacho.</li></ol>
<p><b>El pago es solo en línea.</b> No hay pago contra entrega ni se aceptan consignaciones o transferencias a cuentas personales. Los datos de tu tarjeta los recibe y procesa la pasarela de pagos; la tienda no los ve ni los guarda. Si el pago es rechazado o queda pendiente, el pedido no se despacha hasta que la pasarela lo apruebe. Podemos verificar tus datos antes de despachar y cancelar, con devolución total, un pedido que no podamos confirmar o entregar.</p>
<h2>3. Precios</h2><p>Los precios están en pesos colombianos (COP), incluyen los impuestos aplicables y el envío a todo Colombia no tiene costo para ti. El precio que ves en el carrito antes de pagar es el que se cobra. Podemos cambiar los precios en cualquier momento, pero no afectan un pedido que ya pagaste.</p>
<h2>4. Antes de comprar, confirma tu referencia</h2><p>Compara la referencia impresa en tu filtro actual, o el modelo de tu nevera (la etiqueta está en el interior), con la del producto. Las fotos son de referencia y el empaque puede variar. Si tienes dudas, escríbenos por WhatsApp antes de pagar y te ayudamos a identificar el filtro. Las listas de modelos del sitio son una guía y no reemplazan la confirmación con la etiqueta de tu nevera.</p>
<h2 id="envios">5. Envíos y entrega</h2><p>Despachamos a todo Colombia con transportadoras aliadas. Los plazos que ves en cada ciudad y en la página de <a href="/envios/">envíos</a> son estimados, en días hábiles, y empiezan a contar desde que la pasarela aprueba el pago. Pueden variar por la transportadora, el clima, el orden público o fechas especiales. Te enviamos el número de guía para que sigas tu pedido.</p>
<p>La dirección y el teléfono los escribes tú: revísalos antes de pagar. Si la transportadora no puede entregar por datos errados, ausencia o rechazo del paquete, puede generar un nuevo intento o devolverlo. Cuando recibas el paquete, revísalo en presencia del mensajero: si llega abierto, golpeado o con un producto distinto, no lo recibas o déjalo anotado en la guía y avísanos el mismo día.</p>
<h2 id="garantia">6. Garantía legal</h2><p>Todos los productos tienen la garantía legal de la Ley 1480 de 2011: si el filtro llega con un defecto de calidad, no es idóneo para lo que se vende o no corresponde a lo que pediste, lo reparamos, lo cambiamos por otro igual o, si no es posible, te devolvemos el dinero. Para pedirla escríbenos {CORREO_O_WA} con tu número de pedido, fotos o un video corto del filtro y de su etiqueta. <b>No cubre</b> daños por mala instalación, golpes, mal uso, uso en una nevera para la que el filtro no sirve, ni el desgaste normal del filtro, que se debe cambiar cada 6 meses o cuando se encienda el aviso de la nevera. Más detalle en <a href="/garantia-y-retracto.php">Garantía y retracto</a>.</p>
<h2 id="retracto">7. Derecho de retracto</h2><p>Como es una compra a distancia, puedes retractarte dentro de los <b>5 días hábiles siguientes a la entrega</b> del producto, sin dar explicaciones (art. 47 de la Ley 1480). Para devolverlo, el filtro debe estar <b>sin instalar, sin uso y en su empaque original</b>, porque un filtro usado ya no se puede vender como nuevo. Avísanos por los mismos canales de atención. El transporte de la devolución es por tu cuenta, y te devolvemos todo el dinero, sin descuentos, en máximo 30 días calendario desde que recibimos tu aviso de retracto y el producto, por el mismo medio de pago que usaste.</p>
<h2 id="reversion">8. Reversión del pago</h2><p>Si pagaste con tarjeta, PSE u otro medio electrónico y fuiste víctima de fraude, hubo una operación no solicitada, el producto no llegó, no es el que pediste o llegó defectuoso, puedes pedir la reversión del pago dentro de los 5 días hábiles siguientes a que te enteraste o recibiste el producto (art. 51 de la Ley 1480 y Decreto 587 de 2016). Debes avisarle por escrito a tu banco o al emisor de tu medio de pago y también a nosotros. Si hay un reclamo por reversión, lo atendemos de buena fe y te respondemos por escrito.</p>
<h2>9. Cancelación antes del despacho</h2><p>Puedes pedir la cancelación de tu pedido mientras no haya sido despachado, escribiéndonos con tu número de pedido; te devolvemos el dinero por el mismo medio de pago. Si ya está en camino, aplican el retracto y la garantía descritos arriba.</p>
<h2>10. Marcas</h2><p>LG y los nombres y referencias de sus productos son marcas de sus propietarios y se usan solo para indicar en qué neveras sirve cada filtro. <b>Este no es el sitio oficial de LG.</b> <?= h($n['nombre']) ?> es la tienda en línea de un distribuidor autorizado de filtros de agua para esas neveras. Los filtros que vendemos son originales. Si necesitas servicio técnico o información de tu nevera, puedes acudir a los canales oficiales del fabricante. El uso de un filtro puede afectar la garantía de tu nevera según las condiciones del fabricante: consulta el manual.</p>
<h2>11. Uso del sitio y propiedad intelectual</h2><p>El contenido del sitio (textos, fotografías, diseño y herramientas) es de su titular o se usa con permiso, y no puede copiarse ni reutilizarse sin autorización. Está prohibido usar el sitio para fines ilícitos, intentar vulnerarlo o alterar su funcionamiento. Aunque cuidamos que la información sea correcta, puede haber errores de digitación o de disponibilidad; si ocurre uno, te lo avisamos antes de despachar y puedes cancelar con devolución total.</p>
<h2>12. Responsabilidad</h2><p>Respondemos por la calidad, idoneidad y entrega de lo que vendemos en los términos de la ley. No respondemos por daños causados por la instalación hecha de forma distinta a la indicada por el fabricante, ni por demoras que dependan de terceros fuera de nuestro control. Nada de estos términos limita los derechos que la ley te da como consumidor.</p>
<h2 id="pqr">13. Peticiones, quejas y reclamos</h2><p>Escríbenos {CORREO_O_WA}. Radicamos tu solicitud, te damos un número de seguimiento y respondemos en máximo 15 días hábiles. Más información en <a href="/pqr.php">Peticiones, quejas y reclamos</a>. Si no quedas conforme puedes acudir a la Superintendencia de Industria y Comercio (SIC): <a href="https://www.sic.gov.co" rel="nofollow noopener noreferrer" target="_blank">www.sic.gov.co</a>.</p>
<h2>14. Datos personales</h2><p>Tratamos tus datos conforme a la Ley 1581 de 2012. Lee la <a href="/privacidad.php">Política de tratamiento de datos</a>.</p>
<h2>15. Ley aplicable y cambios</h2><p>Estos términos se rigen por las leyes de la República de Colombia. Los pedidos se rigen por la versión vigente el día en que los pagaste. Podemos actualizar estos términos y publicaremos la nueva versión en esta página con su fecha.</p>
""" + PIE


def privacidad(vig):
    return _cab("Política de tratamiento de datos personales", "Cómo se tratan tus datos personales al comprar: finalidades, derechos como titular (Ley 1581 de 2012), consultas y reclamos.",
                "/privacidad.php", "Ley 1581 de 2012, Decreto 1074 de 2015 (arts. 2.2.2.25.1.1 y siguientes) y Ley 2300 de 2023.", vig) + f"""<h2>1. Responsable del tratamiento</h2><p><?= identificacion() ?> {CONTACTO} Este es también el canal para ejercer tus derechos como titular.</p>
<h2>2. Qué datos recogemos</h2><p>Nombre, correo electrónico, número de celular, departamento, ciudad, barrio, dirección e indicaciones de entrega, los productos que pides y, si lo escribes, el modelo de tu nevera. Si dejas una opinión, su texto, tu nombre y tu ciudad. No pedimos datos sensibles ni datos de niños, niñas o adolescentes; esta tienda es para mayores de edad. Los datos de tu tarjeta o cuenta los escribes en la página de la pasarela de pagos: nosotros no los vemos ni los guardamos.</p>
<h2>3. Para qué los usamos</h2><ul><li>Procesar el pago, despachar y entregar tu pedido.</li><li>Enviarte la confirmación, el número de guía y avisos sobre tu pedido.</li><li>Atender garantías, retractos, reversiones, peticiones, quejas y reclamos.</li><li>Cumplir obligaciones legales, contables y tributarias, y prevenir fraudes.</li><li>Publicar tu opinión de la compra, solo si tú la escribes.</li><li>Solo si lo autorizas al comprar (es opcional): avisarte cuando toque cambiar el filtro.</li></ul><p>No usamos tus datos para enviarte publicidad sin tu autorización. Cuando nos contactes o te contactemos por motivos comerciales lo hacemos en el horario de atención y por los canales que tú nos diste, respetando la Ley 2300 de 2023.</p>
<h2>4. Autorización</h2><p>Al hacer el pedido y tocar el botón de pago, nos autorizas de manera previa, expresa e informada para tratar tus datos para estas finalidades. Puedes revocar la autorización o pedir que borremos tus datos, salvo cuando la ley nos obligue a conservarlos.</p>
<h2>5. Con quién los compartimos</h2><ul><li><b>Pasarela de pagos</b> (Wompi, de Bancolombia), que procesa tu pago.</li><li><b>Transportadoras</b>, para entregarte el pedido.</li><li><b>Proveedores de correo y de formularios</b> que nos hacen llegar los datos del pedido y te envían la confirmación.</li><li>Autoridades, cuando la ley lo exija.</li></ul><p>No vendemos ni alquilamos tus datos. Algunos de estos proveedores pueden tener sus servidores fuera de Colombia; al comprar autorizas esa transmisión, solo para atender tu pedido.</p>
<h2>6. Cuánto tiempo los guardamos</h2><p>Mientras dure la relación comercial y el tiempo que exijan la garantía, las obligaciones contables y tributarias, y los reclamos que puedan presentarse. Después los eliminamos o anonimizamos.</p>
<h2>7. Tus derechos</h2><p>Como titular puedes: conocer, actualizar y rectificar tus datos; pedir prueba de tu autorización; ser informado del uso que damos a tus datos; presentar quejas ante la Superintendencia de Industria y Comercio (SIC); revocar la autorización y pedir la supresión de tus datos; y acceder gratis a ellos.</p>
<h2>8. Cómo ejercerlos</h2><p>Escríbenos {CORREO_O_WA} con tu nombre, tu número de documento o de pedido y lo que necesitas. <b>Consultas:</b> las respondemos en máximo 10 días hábiles (prorrogables 5 días hábiles, avisándote el motivo). <b>Reclamos</b> de rectificación, actualización o supresión: máximo 15 días hábiles (prorrogables 8 días hábiles). Antes de acudir a la SIC debes haber agotado este trámite con nosotros.</p>
<h2>9. Medición del sitio y almacenamiento en tu navegador</h2><p>La tienda guarda en tu navegador tu carrito, tu ciudad y tus datos de entrega para que no los escribas otra vez; puedes borrarlos borrando los datos del sitio. Si el sitio tiene activada la medición de visitas (Google Analytics o similares), se usan cookies para contar visitas y compras de forma agregada, sin tu nombre ni tus datos de entrega; puedes bloquearlas en la configuración de tu navegador.</p>
<h2>10. Seguridad</h2><p>Aplicamos medidas razonables para proteger tus datos: el sitio se sirve por una conexión cifrada (https), los pagos se hacen en la pasarela, y el acceso a los pedidos está protegido por clave. Ningún sistema es infalible; si ocurre un incidente que afecte tus datos, lo informaremos a quien corresponda conforme a la ley.</p>
<h2>11. Cambios a esta política</h2><p>Si cambiamos esta política, publicaremos la nueva versión en esta página con su fecha y, si el cambio es importante, te lo avisaremos. Mira también los <a href="/terminos.php">Términos y condiciones</a> y la página de <a href="/pqr.php">peticiones, quejas y reclamos</a>.</p>
""" + PIE


def garantia(vig):
    return _cab("Garantía y derecho de retracto", "Garantía legal, derecho de retracto de 5 días hábiles y reversión del pago de tu compra de filtros LG, según la Ley 1480 de 2011.",
                "/garantia-y-retracto.php", "Según la Ley 1480 de 2011 (Estatuto del Consumidor).", vig) + f"""<h2>Antes de comprar</h2><p>La forma más fácil de no tener problemas es comprar el filtro correcto. Compara la referencia impresa en tu filtro viejo, o el modelo de tu nevera (etiqueta en el interior), con la del producto. Si tienes dudas escríbenos por WhatsApp al <?= h($n['telefono']) ?> y te confirmamos antes de pagar.</p>
<h2>Garantía legal</h2><p>Si el filtro llega con un defecto de calidad o no corresponde a lo que pediste, avísanos con fotos o un video corto del filtro y de su etiqueta, y lo reparamos, cambiamos o te devolvemos el dinero según la ley. <b>La garantía no cubre</b> daños por mala instalación, golpes o mal uso, uso en una nevera para la que el filtro no sirve, ni el desgaste normal: el filtro se cambia cada 6 meses o cuando la nevera lo indique.</p>
<h2>Derecho de retracto: 5 días hábiles</h2><p>Como es una compra a distancia, tienes <b>5 días hábiles desde que recibes el filtro</b> para retractarte, sin dar explicaciones. El filtro debe estar <b>sin instalar, sin uso y en su empaque original</b>. El transporte de la devolución corre por tu cuenta y te devolvemos todo el dinero en máximo 30 días calendario, por el mismo medio de pago.</p>
<h2>Reversión del pago</h2><p>Si pagaste con un medio electrónico y fuiste víctima de fraude, no autorizaste la compra, el producto no llegó, no es el que pediste o está defectuoso, puedes pedir la reversión dentro de los 5 días hábiles siguientes a que te enteres o lo recibas. Avísale por escrito a tu banco y también a nosotros.</p>
<h2>Cómo pedir la garantía, el retracto o la reversión</h2>
<ol><li>Escríbenos {CORREO_O_WA} con tu número de pedido (llega en el correo de confirmación).</li><li>Cuéntanos qué pasó y manda una foto del filtro y de su etiqueta.</li><li>Te damos un número de radicado y te respondemos en máximo 15 días hábiles con la solución y, si hay que devolverlo, cómo enviarlo.</li></ol>
<p>Si no quedas conforme, puedes acudir a la Superintendencia de Industria y Comercio: <a href="https://www.sic.gov.co" rel="nofollow noopener noreferrer" target="_blank">www.sic.gov.co</a>. Lee también los <a href="/terminos.php">Términos y condiciones</a> y la <a href="/pqr.php">página de peticiones, quejas y reclamos</a>.</p>
""" + PIE


def pqr(vig):
    return _cab("Peticiones, quejas y reclamos (PQR)", "Cómo presentar una petición, queja, reclamo o sugerencia sobre tu compra: canales de atención, plazos de respuesta y la Superintendencia de Industria y Comercio.",
                "/pqr.php", "Ley 1480 de 2011 y Ley 1755 de 2015.", vig) + f"""<h2>Canales de atención</h2><p><?= identificacion() ?> {CONTACTO}</p>
<h2>Qué puedes presentar</h2><ul><li><b>Petición o consulta:</b> pedir información sobre un pedido o un producto.</li><li><b>Queja:</b> inconformidad con la atención o el servicio.</li><li><b>Reclamo:</b> inconformidad con el producto o la entrega, garantía, retracto, reversión o devolución del dinero.</li><li><b>Sugerencia o felicitación.</b></li></ul>
<h2>Cómo hacerlo</h2><ol><li>Escríbenos {CORREO_O_WA} con tu nombre, tu número de pedido (si tienes uno), tu celular y lo que ocurrió. Si es sobre el producto, manda fotos o un video corto.</li><li>Te damos un número de radicado para el seguimiento.</li><li>Respondemos por escrito en máximo <b>15 días hábiles</b>. Si necesitamos más tiempo te avisamos el motivo y la nueva fecha.</li></ol>
<h2>Si no quedas conforme</h2><p>Puedes acudir a la <b>Superintendencia de Industria y Comercio (SIC)</b>, autoridad de protección al consumidor en Colombia: <a href="https://www.sic.gov.co" rel="nofollow noopener noreferrer" target="_blank">www.sic.gov.co</a>. Para reclamos sobre tus datos personales, mira la <a href="/privacidad.php">política de tratamiento de datos</a>.</p>
<p>Lee también los <a href="/terminos.php">Términos y condiciones</a> y la <a href="/garantia-y-retracto.php">garantía y retracto</a>.</p>
""" + PIE


def todas():
    vig = fecha_es()
    return {"terminos.php": terminos(vig), "privacidad.php": privacidad(vig), "garantia-y-retracto.php": garantia(vig), "pqr.php": pqr(vig)}
