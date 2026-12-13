# -*- coding: utf-8 -*-
"""Whirlpool Bucaramanga: SEO local ampliado (se corre después de cst_galeria_wbga.py).
Agrega: 36 páginas de búsqueda ("como busca la gente"), índice /whirlpool/busquedas/, 6 guías, página del área metropolitana,
bloque de búsquedas populares en todas las páginas, sitemap y llms.txt.
Uso: python3 cst_seo_wbga.py <carpeta_salida> <dominio> [telefono_wa]"""
import html, json, pathlib, re, sys, datetime
from PIL import Image

OUT = pathlib.Path(sys.argv[1]); DOM = sys.argv[2].rstrip("/")
WA = sys.argv[3] if len(sys.argv) > 3 else "573013810242"
TEL_VIS = "+57 " + WA[2:5] + " " + WA[5:8] + " " + WA[8:]
esc = html.escape; HOY = datetime.date.today().isoformat()
W = OUT / "whirlpool"; IMG = OUT / "img" / "whirlpool"
wa_link = lambda t="Hola, necesito servicio técnico Whirlpool en Bucaramanga": "https://wa.me/%s?text=%s" % (WA, __import__("urllib.parse").parse.quote(t))
BASE = (W / "quienes-somos" / "index.html").read_text(encoding="utf-8")

def dim(n):
    w, h = Image.open(IMG / f"{n}.webp").size
    return w, h

def img(n, alt, lazy=True, st="aspect-ratio:auto"):
    w, h = dim(n)
    return f'<img src="/img/whirlpool/{n}.webp" alt="{esc(alt)}" width="{w}" height="{h}" {"loading=\"lazy\" " if lazy else "fetchpriority=\"high\" "}decoding="async" style="{st}">'

# ---------------------------------------------------------------- equipos
EQ = {
 "nev": dict(n="nevera", pl="neveras", pg="reparacion-neveras", prod="producto-nevera-whirlpool", prod_alt="Nevera Whirlpool", hero="tecnico-whirlpool-diagnostico-nevera",
   checks=["Si el compresor arranca y se detiene con normalidad o trabaja sin parar", "El ventilador del evaporador y la formación de escarcha en el congelador",
           "Los empaques de las puertas: que sellen bien y no dejen entrar aire caliente", "Los sensores de temperatura y el sistema de descongelación",
           "El dispensador de agua y hielo, las mangueras y el filtro en los modelos que lo traen"]),
 "lav": dict(n="lavadora", pl="lavadoras", pg="reparacion-lavadoras", prod="producto-lavadora-whirlpool", prod_alt="Lavadora Whirlpool", hero="tecnico-whirlpool-diagnostico-lavadora-1",
   checks=["El desagüe: manguera, filtro y bomba", "La entrada de agua: válvula y mallas de las mangueras", "El seguro o switch de la tapa o puerta",
           "El motor, el acople o la correa, según el modelo", "La tarjeta de control, los sensores y los amortiguadores o rodamientos si hay ruido"]),
 "sec": dict(n="secadora", pl="secadoras", pg="reparacion-secadoras", prod="producto-secadora-whirlpool", prod_alt="Secadora Whirlpool", hero="tecnico-whirlpool-diagnostico-lavadora-2",
   checks=["El ducto de salida y el filtro de pelusa", "La resistencia (eléctrica) o el quemador (a gas)", "El fusible térmico y los termostatos",
           "El motor, los rodillos y la correa del tambor", "El sensor de humedad y el control"]),
 "coc": dict(n="estufa u horno", pl="cocinas y hornos", pg="reparacion-cocinas-y-hornos", prod="producto-estufa-whirlpool", prod_alt="Estufa Whirlpool", hero="tecnico-whirlpool-perfil",
   checks=["Los quemadores y el chispero, con las precauciones de seguridad que exige el gas", "Las resistencias del horno, la superior y la inferior",
           "El sensor de temperatura y el termostato", "Las perillas, los interruptores y el control electrónico", "El empaque y el cierre de la puerta del horno"]),
 "lvv": dict(n="lavavajillas", pl="lavavajillas", pg="reparacion-lavavajillas", prod="producto-lavavajillas-whirlpool", prod_alt="Lavavajillas Whirlpool", hero="tecnico-whirlpool-diagnostico-cliente",
   checks=["Los filtros y los brazos aspersores", "La bomba de desagüe y la manguera", "La válvula de entrada de agua y el flotador",
           "La resistencia y la bomba de circulación", "El empaque de la puerta y el dosificador de detergente"]),
}
ZONAS = [("cabecera-del-llano", "Cabecera del Llano"), ("sotomayor", "Sotomayor"), ("la-concordia", "La Concordia"), ("provenza", "Provenza"),
         ("san-francisco", "San Francisco"), ("centro-de-bucaramanga", "Centro de Bucaramanga"), ("canaveral", "Cañaveral"), ("floridablanca", "Floridablanca"),
         ("giron", "Girón"), ("piedecuesta", "Piedecuesta"), ("real-de-minas", "Real de Minas"), ("mutis", "Mutis")]
GEN_FAQ = [("¿Hacen la visita en mi casa en Bucaramanga?", "Sí. El técnico va a tu casa o apartamento en Bucaramanga, Floridablanca, Girón y Piedecuesta. Escríbenos por WhatsApp con tu barrio y el equipo, y coordinamos el día y la franja."),
           ("¿Cuánto cuesta la reparación?", "Depende de la falla y de los repuestos. El técnico revisa el equipo y te confirma el valor por escrito antes de reparar; si no lo aceptas, no se hace la reparación.")]

# ---------------------------------------------------------------- páginas de búsqueda
# slug: (eq, h1, lead, respuesta, [checks extra], [tips], [faqs])
P = {}
def add(slug, eq, h1, lead, resp, checks, tips, faqs): P[slug] = dict(eq=eq, h1=h1, lead=lead, resp=resp, checks=checks, tips=tips, faqs=faqs)

# --- servicio y contacto
add("servicio-tecnico-whirlpool-bucaramanga", "lav", "Servicio técnico Whirlpool Bucaramanga",
    "Visita a domicilio para neveras, lavadoras, secadoras, cocinas y hornos y lavavajillas Whirlpool en Bucaramanga y su área metropolitana.",
    "Atendemos equipos Whirlpool en toda el área de Bucaramanga: el técnico va a tu casa, diagnostica la falla, te da el valor por escrito y repara si lo aceptas.",
    [], ["Ten a mano el modelo y la marca del equipo: están en una etiqueta dentro de la puerta o en la parte de atrás.", "Anota desde cuándo falla y qué pasa exactamente: ruido, luz, código en la pantalla.", "Si puedes, mándanos una foto de la etiqueta por WhatsApp."],
    [("¿Qué equipos Whirlpool atienden?", "Neveras, lavadoras, secadoras, cocinas y hornos y lavavajillas."), ("¿Dónde atienden?", "En Bucaramanga, Floridablanca, Girón y Piedecuesta, a domicilio.")])
add("tecnico-whirlpool-bucaramanga", "lav", "Técnico Whirlpool en Bucaramanga",
    "Un técnico que llega a tu casa, revisa el equipo contigo presente y te explica la falla con palabras simples.",
    "Si buscas un técnico Whirlpool en Bucaramanga, escríbenos por WhatsApp con el equipo, la falla y tu barrio: coordinamos la visita en tu zona.",
    [], ["Despeja el espacio alrededor del equipo para que el técnico llegue a la parte trasera.", "No abras paneles ni toques conexiones eléctricas.", "Ten un enchufe cerca para las pruebas."],
    [("¿El técnico explica la falla?", "Sí. Te cuenta qué encontró, qué hay que cambiar y por qué, antes de que decidas."), ("¿Sirve para cualquier modelo Whirlpool?", "Atendemos las líneas más comunes. Si tu modelo es muy particular, lo confirmamos por WhatsApp con la foto de la etiqueta.")])
add("tecnico-whirlpool-a-domicilio-bucaramanga", "nev", "Técnico Whirlpool a domicilio en Bucaramanga",
    "No tienes que desmontar ni cargar nada: el técnico va hasta tu casa con las herramientas y revisa el equipo donde está instalado.",
    "La visita a domicilio evita transportar neveras, lavadoras o secadoras. El técnico diagnostica en tu casa y, cuando es posible, repara en la misma visita.",
    [], ["Avísanos si vives en conjunto cerrado o torre: hay que dejar el ingreso autorizado.", "Si el equipo es una nevera, no la desconectes con anticipación si no te lo pedimos.", "Ten a mano el recibo de compra si aún tienes garantía."],
    [("¿Reparan en la misma visita?", "Muchas fallas sí, cuando el repuesto está disponible. Si hay que pedir una pieza, el técnico te dice el plazo."), ("¿Tengo que estar presente?", "Sí, o alguien de confianza: el técnico te explica el diagnóstico y necesita tu aprobación del valor.")])
add("servicio-tecnico-whirlpool-cerca-de-mi", "nev", "Servicio técnico Whirlpool cerca de mí en Bucaramanga",
    "Cuéntanos en qué barrio estás y te decimos cuándo puede llegar el técnico más cercano a tu zona.",
    "Atendemos Cabecera del Llano, Sotomayor, La Concordia, Provenza, San Francisco, el Centro, Cañaveral, Floridablanca, Girón, Piedecuesta y más. Escribe tu barrio por WhatsApp.",
    [], ["Dinos barrio, conjunto o torre: la ruta del técnico cambia según la zona.", "Si tu casa es difícil de ubicar, comparte la ubicación por WhatsApp.", "Mencionar la franja que te sirve (mañana o tarde) agiliza la cita."],
    [("¿Tienen local para llevar el equipo?", "No es necesario: el servicio es a domicilio, el técnico va a tu casa."), ("¿Atienden fuera de Bucaramanga?", "Atendemos Floridablanca, Girón y Piedecuesta, que forman el área metropolitana.")])
add("telefono-servicio-tecnico-whirlpool-bucaramanga", "lav", "Teléfono del servicio técnico Whirlpool en Bucaramanga",
    f"Línea de atención y WhatsApp: {TEL_VIS}. Escríbenos o llámanos para pedir la visita.",
    f"El teléfono y WhatsApp del servicio técnico Whirlpool en Bucaramanga es {TEL_VIS}. Por WhatsApp puedes enviar foto de la etiqueta y del código de error.",
    [], ["Por WhatsApp envía: equipo, falla, barrio y una foto de la etiqueta del modelo.", "Si prefieres llamar, ten el equipo cerca para describir qué ocurre.", "Guarda el número para futuras consultas."],
    [("¿Es el mismo número para llamar y para WhatsApp?", f"Sí, usa {TEL_VIS}."), ("¿Puedo mandar fotos?", "Sí. Una foto de la etiqueta y del código en pantalla ayuda a preparar la visita.")])
add("whatsapp-servicio-tecnico-whirlpool-bucaramanga", "lav", "WhatsApp del servicio técnico Whirlpool en Bucaramanga",
    "Escríbenos por WhatsApp y recibe ayuda para identificar la falla y agendar la visita sin llamadas largas.",
    "Escribe al WhatsApp con tu equipo, el barrio y lo que pasa. Te respondemos con las opciones de visita y el siguiente paso.",
    [], ["Describe la falla en una frase y manda una foto de la etiqueta.", "Si el equipo muestra un código, anótalo.", "Indica la franja del día que prefieres."],
    [("¿Qué mensaje debo enviar?", "Equipo, marca, falla, barrio y, si puedes, una foto de la etiqueta del modelo."), ("¿Puedo cambiar la cita por WhatsApp?", "Sí, avísanos con tiempo y la reprogramamos.")])
add("servicio-tecnico-whirlpool-urgente-bucaramanga", "nev", "Servicio técnico Whirlpool urgente en Bucaramanga",
    "Cuando la nevera deja de enfriar o la lavadora se detiene con ropa mojada, cada hora cuenta. Pide una visita prioritaria.",
    "Escríbenos por WhatsApp e indica que es urgente: buscamos la primera franja disponible en tu zona, sin prometer una hora que no podamos cumplir.",
    [], ["Si la nevera dejó de enfriar, mantén las puertas cerradas para conservar el frío.", "Si hueles a gas en la cocina: cierra la llave, ventila y no uses llama ni interruptores.", "Si hay fuga de agua, cierra el registro del equipo."],
    [("¿Cuánto tardan en llegar?", "Depende de la zona y de la agenda del día; por WhatsApp te confirmamos la primera franja disponible."), ("¿Cobran más por urgente?", "El valor lo confirma el técnico por escrito antes de reparar; consúltalo al coordinar.")])
add("centro-de-servicio-whirlpool-bucaramanga", "lav", "Centro de servicio Whirlpool en Bucaramanga: cómo funciona",
    "Servicio técnico Whirlpool a domicilio en Bucaramanga: en vez de llevar el equipo a un centro, el técnico va a tu casa, diagnostica y repara.",
    "Quien busca un centro de servicio Whirlpool en Bucaramanga puede pedir aquí la visita a domicilio: el técnico revisa tu equipo en casa y te da el valor por escrito antes de reparar. Si tu equipo está en garantía de fábrica, esa garantía se consulta con la marca.",
    [], ["Revisa en tu factura si el equipo sigue en garantía de fábrica.", "Si la garantía está vigente, consúltala primero con la marca para no perderla.", "Si ya venció o no aplica, escríbenos y coordinamos la visita."],
    [("¿Qué diferencia hay con llevar el equipo a un centro?", "El técnico va a tu casa en Bucaramanga, diagnostica el equipo donde está instalado y, cuando es posible, lo repara en la misma visita; no tienes que cargarlo ni transportarlo."), ("¿Perdería la garantía si los llamo?", "Si tu equipo está en garantía de fábrica, consúltala primero con la marca. Para equipos fuera de garantía no hay inconveniente.")])
add("repuestos-whirlpool-bucaramanga", "lav", "Repuestos para equipos Whirlpool en Bucaramanga",
    "Cambiamos piezas durante la visita: bombas, válvulas, resistencias, empaques, sensores y más, según la falla.",
    "El técnico confirma la referencia exacta de la pieza con el modelo de tu equipo antes de cambiarla. Te dice si el repuesto es original o alterno y cuánto cuesta.",
    [], ["Ten el modelo y el número de serie a mano: aseguran la pieza correcta.", "Pregunta siempre si el repuesto es original o alterno.", "Pide que te muestren la pieza reemplazada."],
    [("¿Los repuestos son originales?", "Depende de la pieza y de la disponibilidad. El técnico te informa si es original o alterno y el valor antes de instalar."), ("¿Tienen repuestos en la visita?", "Llevamos los más comunes; si una pieza no está, el técnico te dice el plazo para conseguirla.")])
add("filtro-de-agua-nevera-whirlpool-bucaramanga", "nev", "Filtro de agua para nevera Whirlpool en Bucaramanga",
    "El filtro de agua del dispensador se cambia con el tiempo. Si el agua sabe distinto o sale poca, es momento de revisarlo.",
    "En las neveras Whirlpool con dispensador, el filtro de agua se reemplaza periódicamente. El técnico confirma la referencia que corresponde a tu modelo.",
    ["El estado del filtro y la referencia compatible con tu modelo", "El caudal del dispensador y las mangueras", "Fugas en las conexiones del filtro"],
    ["Mira el manual o la etiqueta para identificar la referencia del filtro.", "Si el agua sale con poco caudal o sabor extraño, avísanos.", "Después de cambiar un filtro, deja correr agua unos minutos, como indica el fabricante."],
    [("¿Cada cuánto se cambia el filtro?", "Según el fabricante, de forma periódica; el intervalo exacto lo indica el manual de tu modelo."), ("¿Cómo sé qué filtro lleva mi nevera?", "Por el modelo de la nevera. Mándanos la foto de la etiqueta por WhatsApp y lo confirmamos.")])
# --- reparación por equipo
add("reparacion-nevera-whirlpool-bucaramanga", "nev", "Reparación de neveras Whirlpool en Bucaramanga",
    "Diagnóstico y reparación a domicilio de neveras Whirlpool: no enfría, hace ruido, forma hielo o el dispensador falla.",
    "El técnico revisa el sistema de frío completo en tu casa y te explica qué falla y cuánto cuesta antes de reparar.",
    [], ["Descongela solo si el fabricante lo indica; no pinches el hielo con objetos.", "Mantén la nevera separada de la pared como indica el manual.", "No sobrecargues los estantes: el aire debe circular."],
    [("¿Qué fallas reparan en neveras?", "No enfría, escarcha, ruidos, dispensador de agua, compresor que arranca y se apaga, y fugas de agua."), ("¿Puedo seguir usando la nevera mientras llega el técnico?", "Si dejó de enfriar, pasa los alimentos delicados a otra nevera y mantén las puertas cerradas.")])
add("reparacion-lavadora-whirlpool-bucaramanga", "lav", "Reparación de lavadoras Whirlpool en Bucaramanga",
    "Lavadoras de carga superior o frontal: no centrifuga, no desagua, no llena, hace ruido o no enciende.",
    "El técnico diagnostica en tu casa si el problema está en el desagüe, la entrada de agua, el motor o la tarjeta y te da el valor por escrito.",
    [], ["No sobrecargues el tambor: el balance afecta el centrifugado.", "Limpia el filtro de pelusas si tu modelo lo tiene.", "Si ves un código en la pantalla, anótalo."],
    [("¿Reparan lavadoras de carga frontal y superior?", "Sí, ambos tipos."), ("¿Qué hago si tiene agua adentro y no desagua?", "Apaga y desenchufa. No intentes forzar la puerta; escríbenos para guiarte.")])
add("reparacion-secadora-whirlpool-bucaramanga", "sec", "Reparación de secadoras Whirlpool en Bucaramanga",
    "Secadoras eléctricas y a gas: no calienta, tarda en secar, el tambor no gira o se apaga sola.",
    "La mayoría de las secadoras que tardan en secar tienen el ducto obstruido o una pieza de calefacción por revisar. El técnico lo comprueba en tu casa.",
    [], ["Limpia el filtro de pelusa antes de cada ciclo.", "Verifica que el ducto de salida no esté aplastado.", "No llenes el tambor hasta el tope."],
    [("¿Reparan secadoras a gas?", "Sí. Las revisamos con las precauciones de seguridad propias del gas."), ("¿Por qué tarda tanto en secar?", "Suele ser el ducto obstruido, el filtro de pelusa saturado o una falla en el calentamiento; el técnico lo identifica.")])
add("reparacion-estufa-whirlpool-bucaramanga", "coc", "Reparación de estufas y hornos Whirlpool en Bucaramanga",
    "Quemadores que no encienden, hornos que no calientan o perillas que fallan: revisión a domicilio.",
    "Si hueles a gas, cierra la llave y ventila. Para la reparación, el técnico revisa quemadores, resistencias y controles y te confirma el valor antes de intervenir.",
    [], ["No uses llama ni interruptores si hueles a gas.", "Limpia los quemadores según el manual; la suciedad impide la chispa.", "No uses productos abrasivos en los controles."],
    [("¿Reparan hornos empotrables?", "Sí, hornos y cocinas, a gas y eléctricos."), ("¿Qué hago si huele a gas?", "Cierra la llave, abre ventanas, no enciendas luces ni llamas y llama al servicio de emergencia de gas de tu proveedor.")])
add("reparacion-lavavajillas-whirlpool-bucaramanga", "lvv", "Reparación de lavavajillas Whirlpool en Bucaramanga",
    "Lavavajillas que no drena, gotea, no lava bien o no enciende: diagnóstico a domicilio.",
    "El técnico revisa filtros, bomba y entradas de agua en tu casa y te dice qué cambiar antes de reparar.",
    [], ["Limpia el filtro del fondo con regularidad.", "Revisa que los brazos giren sin obstrucciones.", "Usa el detergente y el abrillantador recomendados por el fabricante."],
    [("¿Por qué queda agua en el fondo?", "Suele ser el filtro tapado o la bomba de desagüe; el técnico lo comprueba."), ("¿Reparan fugas por la puerta?", "Sí, revisamos el empaque y el cierre de la puerta.")])
# --- mantenimiento
add("mantenimiento-lavadora-whirlpool-bucaramanga", "lav", "Mantenimiento de lavadoras Whirlpool en Bucaramanga",
    "El mantenimiento preventivo alarga la vida de tu lavadora y evita malos olores y fallas de desagüe.",
    "Limpiar filtros, mangueras y tambor a tiempo evita muchas visitas. El técnico revisa el estado general y te recomienda cada cuánto repetir.",
    ["El estado de las mangueras y de las mallas de la válvula", "La limpieza del filtro de desagüe y del dosificador", "Moho y depósitos en el tambor y en el empaque de la puerta", "El nivel de la lavadora y el estado de los amortiguadores"],
    ["Deja la puerta o la tapa entreabierta tras el lavado para que se seque.", "Usa la cantidad de detergente recomendada.", "Limpia el empaque de la puerta de vez en cuando."],
    [("¿Cada cuánto hay que hacer mantenimiento?", "Depende del uso; con uso familiar suele convenir una revisión periódica, y el técnico te recomienda el intervalo."), ("¿El mantenimiento quita el mal olor?", "Ayuda mucho: se limpian el empaque, el filtro y el tambor, que es donde se acumulan los residuos.")])
add("mantenimiento-nevera-whirlpool-bucaramanga", "nev", "Mantenimiento de neveras Whirlpool en Bucaramanga",
    "Limpiar el condensador y revisar los empaques reduce el consumo y previene fallas.",
    "El mantenimiento de la nevera incluye limpieza de la parte trasera o inferior, revisión de empaques, drenaje y funcionamiento del ventilador.",
    ["La limpieza del condensador y del área del compresor", "El drenaje de agua de descongelación", "El estado de los empaques", "El funcionamiento del ventilador y de los sensores"],
    ["Aspira el polvo de la parte trasera o inferior si el manual lo permite.", "Separa la nevera de la pared lo que indica el fabricante.", "No la ubiques junto a hornos o al sol directo."],
    [("¿Por qué conviene limpiar el condensador?", "El polvo hace que el compresor trabaje más y consuma más energía."), ("¿Cuánto tarda un mantenimiento?", "Depende del modelo y del estado del equipo; el técnico te lo indica al llegar.")])
add("cuanto-cuesta-reparar-lavadora-whirlpool-bucaramanga", "lav", "Cuánto cuesta reparar una lavadora Whirlpool en Bucaramanga",
    "El valor depende de la falla, del repuesto y del modelo; por eso no damos precios al azar.",
    "No hay un precio único: una manguera no cuesta lo mismo que una tarjeta de control. El técnico diagnostica y te da el valor por escrito antes de reparar.",
    [], ["Pregunta qué incluye el valor: visita, mano de obra y repuestos.", "Pide la cotización por escrito.", "Compara contra el costo de un equipo nuevo cuando la falla sea grande."],
    [("¿Cobran por la visita de diagnóstico?", "Consúltalo al coordinar por WhatsApp; el técnico te informa antes de ir."), ("¿Cuándo no conviene reparar?", "Cuando el costo se acerca al de un equipo nuevo o el equipo tiene muchas fallas; el técnico te orienta con honestidad.")])
# --- fallas
FALLAS = [
 ("nevera-whirlpool-no-enfria-bucaramanga", "nev", "Nevera Whirlpool no enfría en Bucaramanga", "Si la nevera no enfría, lo primero es confirmar si el compresor trabaja y si el aire circula por el evaporador.",
  "Una nevera Whirlpool que no enfría puede tener el compresor, el ventilador, el sensor o el sistema de descongelación con falla. El técnico lo identifica en tu casa.",
  ["Si el compresor arranca y mantiene el ciclo", "El ventilador del evaporador y la escarcha acumulada", "El termostato o sensor y la tarjeta de control"],
  ["Verifica que esté enchufada y que el control no esté en el mínimo.", "No la sobrecargues: el aire necesita circular.", "Pasa lo delicado a otra nevera si la falla es total."],
  [("¿Por qué el congelador enfría y la nevera no?", "Suele ser el ventilador, un conducto con escarcha o el sistema de descongelación."), ("¿Se puede reparar en la casa?", "Casi siempre sí; solo en fallas mayores del sistema sellado puede ser más complejo, y el técnico te lo explica.")]),
 ("nevera-whirlpool-hace-hielo-en-el-congelador-bucaramanga", "nev", "Nevera Whirlpool con escarcha o hielo en el congelador", "Una capa de hielo en el congelador indica que el agua no se está drenando o que el sistema de descongelación falla.",
  "La acumulación de hielo suele venir de un empaque que no sella, de una resistencia de descongelación dañada o de un drenaje obstruido.",
  ["La resistencia y el sensor de descongelación", "El drenaje del evaporador", "El empaque y el cierre de las puertas"],
  ["No raspes el hielo con objetos punzantes.", "Cierra bien la puerta y evita abrirla seguido.", "Apaga y descongela solo si el fabricante lo indica."],
  [("¿Por qué se forma hielo en el fondo?", "Normalmente es un drenaje tapado que deja el agua acumularse y congelarse."), ("¿Descongelarla manualmente resuelve?", "Solo temporalmente: si la causa sigue, el hielo vuelve.")]),
 ("nevera-whirlpool-hace-ruido-bucaramanga", "nev", "Nevera Whirlpool hace ruido: causas y revisión", "Zumbidos, golpes o chirridos pueden venir del ventilador, del compresor o de piezas sueltas.",
  "Algunos ruidos son normales, como el click del ciclo o el sonido del agua. Un zumbido fuerte o un golpeteo constante merece revisión.",
  ["El ventilador del evaporador y del condensador", "El compresor y sus amortiguadores", "Piezas sueltas o tuberías que rozan"],
  ["Verifica que la nevera esté nivelada.", "Revisa que nada esté rozando en la parte trasera.", "Anota cuándo suena: al arrancar, constante o a ratos."],
  [("¿Es normal que la nevera haga ruido?", "Ciertos sonidos del ciclo son normales; los golpes, chirridos o un zumbido fuerte constante no lo son."), ("¿Puede ser el compresor?", "Puede ser, pero muchas veces es el ventilador o una pieza suelta; por eso se diagnostica antes de reemplazar.")]),
 ("nevera-whirlpool-dispensador-de-agua-no-funciona-bucaramanga", "nev", "Dispensador de agua de nevera Whirlpool no funciona", "Si el dispensador gotea, sale poca agua o no despacha, el filtro, la válvula o las mangueras pueden ser la causa.",
  "En neveras con dispensador, la falla suele estar en el filtro de agua, la válvula de entrada o una manguera congelada u obstruida.",
  ["El filtro de agua y su referencia", "La válvula de entrada y las mangueras", "El interruptor del dispensador"],
  ["Revisa si el filtro ya cumplió su tiempo.", "Verifica que el registro del agua esté abierto.", "Si gotea, coloca un recipiente y avísanos."],
  [("¿Por qué sale poca agua?", "Suele ser el filtro saturado o la manguera con restricción."), ("¿Puede congelarse la manguera?", "Sí, si hay escarcha o el congelador está muy frío; el técnico revisa la causa.")]),
 ("nevera-whirlpool-compresor-se-enciende-y-apaga-bucaramanga", "nev", "Compresor de nevera Whirlpool se enciende y se apaga", "Si el compresor arranca y se detiene cada pocos minutos, puede haber falla en el arranque o en el control.",
  "Un compresor que arranca y se detiene repetidamente puede indicar un componente de arranque dañado, un sensor o un exceso de calor en la parte trasera.",
  ["Los componentes de arranque del compresor", "El sensor de temperatura y el control", "La limpieza del condensador y la ventilación"],
  ["Despeja el espacio a los lados y atrás de la nevera.", "No la conectes a extensiones delgadas.", "Anota cada cuántos minutos se enciende y se apaga."],
  [("¿Puede ser un problema de voltaje?", "Puede; por eso el técnico verifica el voltaje y el enchufe."), ("¿Es peligroso seguir usándola?", "Conviene que la revisen pronto; un arranque repetido desgasta el compresor.")]),
 ("lavadora-whirlpool-no-centrifuga-bucaramanga", "lav", "Lavadora Whirlpool no centrifuga", "La lavadora llena, lava y desagua pero la ropa sale empapada. Hay varias causas posibles.",
  "Una lavadora que no centrifuga puede tener carga desbalanceada, el desagüe obstruido, el seguro de la tapa o la puerta fallando, o el motor y el control con avería.",
  ["El desagüe y la bomba", "El seguro de la tapa o puerta", "El motor, el acople o la correa y el control"],
  ["Reparte la ropa dentro del tambor y vuelve a intentar.", "Revisa que la manguera de desagüe no esté doblada.", "Si ves un código en la pantalla, anótalo."],
  [("¿Por qué no centrifuga si sí lava?", "El centrifugado exige que el desagüe, el balance y el seguro de la puerta estén bien; si uno falla, la lavadora no gira rápido."), ("¿Es el motor?", "A veces, pero muchas veces es el seguro de la tapa o la bomba, que son más económicos.")]),
 ("lavadora-whirlpool-no-desagua-bucaramanga", "lav", "Lavadora Whirlpool no desagua", "El agua queda en el tambor al terminar el ciclo: suele ser filtro, manguera o bomba.",
  "Si el agua no sale, revisa primero que la manguera no esté doblada. Si sigue igual, el filtro de desagüe o la bomba pueden estar tapados o dañados.",
  ["El filtro de desagüe y la manguera", "La bomba de desagüe", "Objetos atascados: monedas, medias, botones"],
  ["Apaga y desenchufa antes de tocar el filtro.", "Coloca toallas: puede salir agua al abrir el filtro.", "No fuerces la puerta con agua adentro."],
  [("¿Por qué se queda el agua sucia en el tambor?", "Normalmente el desagüe está obstruido o la bomba no gira."), ("¿Puedo abrir el filtro yo mismo?", "En muchos modelos sí, siguiendo el manual; si no estás seguro, es mejor que lo haga el técnico.")]),
 ("lavadora-whirlpool-no-llena-de-agua-bucaramanga", "lav", "Lavadora Whirlpool no llena de agua", "La lavadora enciende pero no toma agua, o llena muy lento.",
  "Cuando la lavadora no llena, revisa primero que la llave esté abierta. Si sí lo está, la válvula de entrada, las mallas o el sensor de nivel pueden estar fallando.",
  ["Las mallas de las mangueras de entrada", "La válvula de entrada de agua", "El sensor de nivel"],
  ["Verifica que la llave del agua esté abierta.", "Comprueba que las mangueras no estén dobladas.", "Revisa si hay agua en el edificio."],
  [("¿Por qué llena muy lento?", "Suele ser la presión baja del agua o las mallas de la válvula tapadas por sedimento."), ("¿Se limpia la válvula o se cambia?", "Depende de su estado; el técnico lo determina al revisar.")]),
 ("lavadora-whirlpool-hace-ruido-al-lavar-bucaramanga", "lav", "Lavadora Whirlpool hace ruido al lavar o centrifugar", "Golpes, chirridos o vibración fuerte pueden venir de amortiguadores, rodamientos o la carga.",
  "Un ruido fuerte al centrifugar suele indicar desbalance o piezas desgastadas. Si es metálico y constante, conviene revisarla pronto.",
  ["Los amortiguadores o suspensión", "Los rodamientos del tambor", "Objetos atrapados y nivelación"],
  ["Nivela la lavadora sobre el piso.", "Revisa bolsillos: monedas y llaves hacen ruido.", "No laves piezas muy pesadas solas."],
  [("¿Por qué vibra tanto al centrifugar?", "Por carga desbalanceada, mala nivelación o amortiguadores desgastados."), ("¿Es grave un ruido de rodamientos?", "Puede dañar el tambor si se ignora; conviene revisarlo.")]),
 ("lavadora-whirlpool-no-enciende-bucaramanga", "lav", "Lavadora Whirlpool no enciende", "Sin luces ni respuesta al presionar los botones: se revisa alimentación, seguro de la tapa y tarjeta.",
  "Antes de la visita, confirma que el tomacorriente tenga energía. Si sí, el cable, el seguro de la tapa o la tarjeta de control pueden ser la causa.",
  ["La alimentación y el cable de poder", "El seguro de la tapa o puerta", "La tarjeta de control y el panel"],
  ["Prueba otro tomacorriente con otro aparato.", "Cierra bien la puerta o la tapa.", "Apaga y espera unos minutos antes de volver a conectar."],
  [("¿Puede ser el tomacorriente?", "Sí, por eso conviene probar con otro aparato primero."), ("¿Es la tarjeta?", "A veces; el técnico lo comprueba antes de cambiar piezas costosas.")]),
 ("secadora-whirlpool-no-calienta-bucaramanga", "sec", "Secadora Whirlpool no calienta", "La secadora gira pero la ropa sale húmeda y fría: se revisa la resistencia o el quemador y los termostatos.",
  "Una secadora que gira pero no calienta suele tener el fusible térmico, la resistencia o el quemador con falla, o un ducto muy obstruido.",
  ["La resistencia o el quemador", "El fusible térmico y los termostatos", "El ducto de salida"],
  ["Limpia el filtro de pelusa.", "Revisa que el ducto no esté aplastado.", "En secadoras a gas, verifica que la llave esté abierta."],
  [("¿La secadora gira pero no calienta, qué es?", "Lo más común: fusible térmico, resistencia o quemador, o un termostato."), ("¿Puede ser el ducto?", "Un ducto obstruido hace que la secadora se sobrecaliente y proteja el sistema, y deje de calentar.")]),
 ("secadora-whirlpool-tarda-en-secar-bucaramanga", "sec", "Secadora Whirlpool tarda mucho en secar", "Si un ciclo ya no alcanza, el problema casi siempre está en el aire de salida o en el calentamiento.",
  "Con ductos obstruidos o filtro saturado, el aire no sale y la ropa queda húmeda. También puede haber un sensor de humedad o una resistencia debilitada.",
  ["El filtro de pelusa y el ducto", "El sensor de humedad", "La resistencia o el quemador"],
  ["Limpia el filtro cada ciclo.", "No sobrecargues el tambor.", "Revisa que el ducto sea corto y sin curvas cerradas."],
  [("¿Por qué ya no seca como antes?", "Por pelusa acumulada en el filtro y el ducto, o por una pieza de calentamiento desgastada."), ("¿Cada cuánto limpiar el ducto?", "Con regularidad, según el uso; una limpieza periódica mejora el secado y la seguridad.")]),
 ("secadora-whirlpool-tambor-no-gira-bucaramanga", "sec", "Secadora Whirlpool: el tambor no gira", "El motor suena pero el tambor no se mueve, o ni siquiera arranca.",
  "Si el tambor no gira, la correa puede estar rota, el motor sin arrancar o un rodillo trabado.",
  ["La correa del tambor", "El motor y el interruptor de puerta", "Los rodillos y la polea tensora"],
  ["Gira el tambor con la mano: si no se mueve, hay un atasco.", "No la uses si huele a quemado.", "Verifica que la puerta cierre bien."],
  [("¿Se rompió la correa?", "Es la causa más común cuando el motor suena pero el tambor no gira."), ("¿Se repara en la casa?", "Sí, normalmente es una intervención en el sitio.")]),
 ("estufa-whirlpool-no-enciende-bucaramanga", "coc", "Estufa Whirlpool: el quemador no enciende", "Si no hay chispa o la llama no se sostiene, se revisan el chispero, el quemador y la válvula.",
  "Los quemadores sucios o húmedos no encienden bien. Si el chispero hace ruido pero la llama no aparece, puede ser la boquilla o la válvula.",
  ["El chispero y el quemador", "La boquilla de gas y la válvula", "La limpieza y el estado de la tapa del quemador"],
  ["Si hueles a gas: cierra la llave, ventila, no uses llama ni interruptores.", "Seca bien los quemadores tras limpiarlos.", "Verifica que la tapa del quemador esté bien asentada."],
  [("¿Por qué no sale chispa?", "Puede ser el chispero, el cable o la humedad; el técnico lo identifica."), ("¿Es seguro seguir usándola?", "Si hay olor a gas, no. Cierra la llave y llama al técnico.")]),
 ("horno-whirlpool-no-calienta-bucaramanga", "coc", "Horno Whirlpool no calienta", "El horno enciende pero la temperatura no sube, o calienta de forma pareja: resistencia, sensor o termostato.",
  "Un horno que no calienta puede tener la resistencia quemada, el sensor de temperatura descalibrado o el control con falla.",
  ["Las resistencias superior e inferior", "El sensor de temperatura y el termostato", "El control electrónico"],
  ["Comprueba que el horno esté programado en modo hornear.", "Verifica que la puerta cierre bien.", "No uses papel de aluminio cubriendo las resistencias."],
  [("¿Por qué el horno no sube de temperatura?", "Lo más común es una resistencia dañada o un sensor mal."), ("¿Es seguro usarlo así?", "Si no calienta, no es peligroso por esa razón, pero conviene revisarlo pronto.")]),
 ("lavavajillas-whirlpool-no-drena-bucaramanga", "lvv", "Lavavajillas Whirlpool no drena", "Queda agua sucia en el fondo después del ciclo: filtro tapado, manguera doblada o bomba.",
  "Cuando el lavavajillas no drena, el filtro del fondo suele estar lleno de residuos. También puede estar la manguera doblada o la bomba trabada.",
  ["El filtro del fondo y la manguera de desagüe", "La bomba de desagüe", "El sifón o la conexión al lavaplatos"],
  ["Retira y limpia el filtro con regularidad.", "Verifica que la manguera no esté doblada.", "Revisa que el sifón del lavaplatos no esté tapado."],
  [("¿Por qué huele mal?", "El agua estancada acumula residuos; limpiar el filtro suele mejorarlo."), ("¿Se repara en la casa?", "Sí, normalmente es una revisión en el sitio.")]),
 ("lavavajillas-whirlpool-no-lava-bien-bucaramanga", "lvv", "Lavavajillas Whirlpool no lava bien", "La loza sale con residuos o manchas: aspersores tapados, poca presión o detergente.",
  "Si los platos salen sucios, los brazos aspersores pueden estar obstruidos, el filtro saturado o la entrada de agua con baja presión.",
  ["Los brazos aspersores y los filtros", "La bomba de circulación", "La válvula de entrada y la temperatura del agua"],
  ["Limpia los orificios de los aspersores.", "No cargues de más ni tapes los brazos.", "Usa el detergente y abrillantador adecuados."],
  [("¿Por qué quedan residuos en los platos?", "Por aspersores obstruidos, filtro saturado o carga mal distribuida."), ("¿El agua dura afecta?", "Puede dejar sarro y manchas; ayuda el abrillantador y la limpieza periódica.")]),
 ("codigo-de-error-lavadora-whirlpool-bucaramanga", "lav", "Código de error en lavadora Whirlpool: qué hacer", "La pantalla muestra un código y la lavadora se detiene. Anótalo y escríbenos: el significado depende del modelo.",
  "Los códigos de error varían según el modelo y la serie. Lo importante es anotarlo exactamente, apagar el equipo unos minutos y enviarnos una foto por WhatsApp.",
  ["El código exacto y el momento del ciclo en que aparece", "El sensor o componente al que corresponde en tu modelo", "El cableado y la tarjeta de control"],
  ["Anota o fotografía el código.", "Apaga, espera unos minutos y reinicia para ver si reaparece.", "Revisa el manual de tu modelo para el significado oficial."],
  [("¿Todos los modelos usan los mismos códigos?", "No; los códigos cambian por serie y modelo. Por eso pedimos la foto de la etiqueta."), ("¿Reiniciar la lavadora resuelve el error?", "A veces es un error pasajero; si reaparece, hay una falla real por revisar.")]),
]
for s, eq, h1, lead, resp, checks, tips, faqs in FALLAS: add(s, eq, h1, lead, resp, checks, tips, faqs)
NUEVAS = [
 ("nevera-whirlpool-no-congela-bucaramanga", "nev", "Nevera Whirlpool no congela: causas y revisión", "El congelador no llega a la temperatura y los alimentos se descongelan, aunque la parte de abajo enfríe.",
  "Si el congelador no congela, suele fallar el flujo de aire hacia él, la descongelación o el sensor. El técnico lo comprueba en tu casa y te da el valor por escrito.",
  ["El ventilador que lleva el aire frío al congelador", "El sistema de descongelación y la escarcha acumulada", "El sensor de temperatura del congelador y el control"],
  ["No guardes alimentos a punto de descongelarse: pásalos a otra nevera.", "Verifica que el control de temperatura del congelador no esté en el mínimo.", "Revisa que las salidas de aire no estén tapadas por paquetes."],
  [("¿Por qué la nevera enfría y el congelador no?", "El aire frío llega al congelador primero y se reparte después; si el ventilador, el conducto o la descongelación fallan, el congelador es el primero que lo nota."), ("¿Se pierden los alimentos?", "Si estuvieron descongelados mucho tiempo, conviene no volver a congelarlos; ante la duda, consulta las recomendaciones de conservación de alimentos.")]),
 ("nevera-whirlpool-gotea-agua-por-dentro-bucaramanga", "nev", "Nevera Whirlpool con agua en el fondo o goteando", "Charcos de agua dentro o debajo de la nevera suelen venir del desagüe de descongelación o de una manguera.",
  "El agua en el fondo de la nevera casi siempre indica un drenaje de descongelación tapado. Si el agua sale por fuera, puede ser una conexión del dispensador o del filtro.",
  ["El orificio y el conducto de drenaje de descongelación", "La bandeja de evaporación y las mangueras", "Las conexiones del dispensador y del filtro de agua"],
  ["Seca el agua para evitar resbalones y humedad.", "Anota si el agua aparece dentro, atrás o frente a la nevera.", "No taponees el drenaje con objetos."],
  [("¿Por qué se acumula agua bajo los cajones?", "Normalmente el drenaje está obstruido y el agua de la descongelación no sale."), ("¿Es peligroso?", "El agua cerca de la conexión eléctrica es un riesgo: si llega al enchufe, desconecta la nevera con cuidado y avísanos.")]),
 ("nevera-whirlpool-puerta-no-cierra-bien-bucaramanga", "nev", "Nevera Whirlpool: la puerta no cierra bien o el empaque está dañado", "Una puerta que no sella deja entrar aire caliente, forma escarcha y sube el consumo.",
  "Si la puerta queda entreabierta o el empaque se ve deformado, la nevera trabaja de más. Muchas veces se resuelve ajustando o cambiando el empaque.",
  ["El empaque: estado, rigidez y ajuste", "Las bisagras y la nivelación de la nevera", "La alineación de la puerta y los cajones"],
  ["Limpia el empaque con agua tibia y jabón suave.", "Verifica que nada impida el cierre.", "Comprueba que la nevera esté nivelada."],
  [("¿Cómo sé si el empaque sella?", "Cierra la puerta sobre una hoja de papel: si sale con facilidad, el sello es débil."), ("¿Afecta el consumo de energía?", "Sí, un mal sello hace que el compresor trabaje más.")]),
 ("lavadora-whirlpool-se-detiene-a-mitad-del-ciclo-bucaramanga", "lav", "Lavadora Whirlpool se detiene a mitad del ciclo", "La lavadora arranca y se queda quieta con ropa mojada: se revisan tapa, nivel de agua y control.",
  "Una lavadora que se detiene a mitad del ciclo puede tener un problema de seguro de la tapa, de entrada o desagüe de agua, o un código de protección en el control.",
  ["El seguro de la tapa o la puerta", "El sensor de nivel y la entrada de agua", "El desagüe, el motor y el control"],
  ["Anota en qué fase se detiene: llenado, lavado o centrifugado.", "Apunta el código si aparece.", "No fuerces la puerta con agua adentro."],
  [("¿Por qué se para sola?", "Puede ser protección por desbalance, falta de agua o un seguro que no cierra."), ("¿Puedo reiniciarla?", "Puedes apagar y probar de nuevo, siguiendo el manual; si se repite, hay una falla real.")]),
 ("lavadora-whirlpool-huele-mal-bucaramanga", "lav", "Lavadora Whirlpool huele mal", "El olor a humedad o moho viene del empaque, del dosificador o del agua estancada.",
  "El mal olor se acumula con la humedad y los residuos de detergente. Una limpieza a fondo y dejar la tapa entreabierta suele mejorarlo.",
  ["El empaque de la puerta y el dosificador", "El filtro de desagüe y el agua estancada", "La limpieza del tambor y las mangueras"],
  ["Deja la puerta o la tapa abierta tras lavar.", "Usa la cantidad de detergente recomendada.", "Limpia el empaque y el dosificador con regularidad."],
  [("¿Por qué huele a humedad si lavo con agua caliente?", "El olor viene de residuos y moho, no solo de la temperatura."), ("¿Cuándo llamar al técnico?", "Si el olor sigue tras limpiar, o si queda agua estancada en el tambor.")]),
 ("lavadora-whirlpool-carga-frontal-reparacion-bucaramanga", "lav", "Reparación de lavadora Whirlpool de carga frontal en Bucaramanga", "Las lavadoras de carga frontal tienen puerta con empaque y seguro: revisamos empaque, bomba, amortiguadores y control.",
  "En una lavadora de carga frontal las fallas típicas son el empaque de la puerta, el filtro y la bomba de desagüe, los amortiguadores y los rodamientos.",
  ["El empaque de la puerta y el seguro", "El filtro, la bomba y la manguera de desagüe", "Los amortiguadores, el contrapeso y los rodamientos"],
  ["Limpia el empaque después del lavado.", "No sobrecargues el tambor.", "Nivela la lavadora para reducir la vibración."],
  [("¿Se cambia el empaque en la casa?", "Sí, normalmente es una reparación en el sitio."), ("¿Por qué vibra más al centrifugar?", "Por desbalance de carga, mala nivelación o amortiguadores desgastados.")]),
 ("lavadora-whirlpool-carga-superior-reparacion-bucaramanga", "lav", "Reparación de lavadora Whirlpool de carga superior en Bucaramanga", "En las lavadoras con tapa arriba revisamos el agitador, la transmisión, el seguro de la tapa y el desagüe.",
  "Las lavadoras de carga superior fallan con frecuencia en el agitador, el acople del motor, el interruptor de la tapa y el desagüe.",
  ["El agitador, el acople y la transmisión", "El interruptor o seguro de la tapa", "La bomba y la manguera de desagüe"],
  ["Revisa que la tapa cierre bien.", "Reparte la ropa en el tambor.", "No uses cantidades excesivas de detergente."],
  [("¿El agitador no se mueve, qué puede ser?", "Puede ser el acople del agitador o la transmisión; el técnico lo comprueba."), ("¿Vale la pena repararla?", "Depende de la falla y de la edad del equipo; el técnico te orienta con el valor por escrito.")]),
 ("secadora-whirlpool-hace-ruido-bucaramanga", "sec", "Secadora Whirlpool hace ruido", "Chirridos, golpes o raspado al girar suelen venir de rodillos, correa o piezas sueltas.",
  "El ruido al girar casi siempre es desgaste de rodillos o de la polea, o un objeto atrapado entre el tambor y la carcasa.",
  ["Los rodillos del tambor y la polea tensora", "La correa y el motor", "Objetos atrapados y piezas flojas"],
  ["Revisa los bolsillos antes de secar: monedas y llaves hacen ruido.", "No uses la secadora si el ruido es metálico y fuerte.", "Anota cuándo suena: al arrancar o todo el tiempo."],
  [("¿Es normal que chirríe?", "Un chirrido constante indica desgaste; conviene revisarlo antes de que dañe otra pieza."), ("¿Cuánto tarda la revisión?", "Depende del modelo; el técnico te indica al llegar.")]),
 ("secadora-whirlpool-se-apaga-sola-bucaramanga", "sec", "Secadora Whirlpool se apaga sola", "Se detiene a los pocos minutos con la ropa húmeda: se revisa el ducto, el termostato y el control.",
  "Una secadora que se apaga sola suele estar protegiéndose de un sobrecalentamiento por ducto obstruido o por un termostato con falla.",
  ["El ducto de salida y el filtro de pelusa", "Los termostatos y el fusible térmico", "El control y el interruptor de la puerta"],
  ["Limpia el filtro de pelusa.", "Revisa que el ducto no esté aplastado.", "Deja enfriar la secadora antes de reintentar."],
  [("¿Por qué se apaga y luego enciende?", "Puede ser la protección térmica que actúa por exceso de calor."), ("¿Es un riesgo?", "Un ducto obstruido puede sobrecalentar el equipo; conviene limpiarlo y revisarlo.")]),
 ("estufa-whirlpool-huele-a-gas-bucaramanga", "coc", "Estufa Whirlpool huele a gas: qué hacer", "Si hueles gas, la seguridad va primero: cierra la llave, ventila y no uses llama ni interruptores.",
  "Un olor a gas en la cocina nunca se ignora. Cierra la llave de paso, abre las ventanas y llama al servicio de emergencia de gas de tu proveedor antes de cualquier reparación.",
  ["Las conexiones y mangueras de gas, con las precauciones del caso", "Las válvulas y los quemadores", "El estado general de la estufa y el sitio de instalación"],
  ["Cierra la llave de paso del gas y ventila el lugar.", "No uses llama, encendedores ni interruptores eléctricos.", "Llama al servicio de emergencia de gas de tu proveedor."],
  [("¿Puedo seguir usando la estufa?", "No hasta que se revise: con olor a gas no se debe usar."), ("¿Quién revisa una fuga?", "El proveedor de gas atiende la emergencia; luego un técnico revisa la estufa. Sigue siempre las normas de seguridad vigentes.")]),
 ("horno-whirlpool-no-enciende-bucaramanga", "coc", "Horno Whirlpool no enciende", "El horno no responde o no muestra encendido: se revisa la alimentación, el control y la resistencia.",
  "Si el horno no enciende, puede ser un problema de alimentación, del control electrónico o de la resistencia, según el modelo.",
  ["La alimentación eléctrica o de gas del horno", "El control electrónico y los interruptores", "La resistencia o el encendedor del horno"],
  ["Comprueba que el automático de la casa esté arriba.", "Verifica que la puerta cierre bien.", "En hornos a gas, confirma que la llave esté abierta."],
  [("¿Puede ser el automático?", "Sí, revísalo primero; si salta de nuevo, no lo fuerces y avísanos."), ("¿Es seguro intentar encenderlo varias veces?", "Con hornos a gas, no insistas si hueles gas; ventila y llama al técnico.")]),
 ("lavavajillas-whirlpool-gotea-bucaramanga", "lvv", "Lavavajillas Whirlpool gotea o pierde agua", "Agua en el piso bajo el lavavajillas: se revisa el empaque de la puerta y las mangueras.",
  "Las fugas del lavavajillas suelen venir del empaque de la puerta, de una manguera suelta o de un exceso de espuma.",
  ["El empaque y el cierre de la puerta", "Las mangueras de entrada y de desagüe", "La bomba y las conexiones internas"],
  ["Cierra la llave de agua si ves una fuga.", "Usa solo detergente para lavavajillas.", "Seca el piso para evitar accidentes."],
  [("¿Por qué sale espuma?", "Por usar jabón de platos a mano en lugar de detergente para lavavajillas."), ("¿Se repara en casa?", "Sí, normalmente es una revisión en el sitio.")]),
 ("centro-de-lavado-whirlpool-reparacion-bucaramanga", "lav", "Reparación de centro de lavado Whirlpool en Bucaramanga", "El centro de lavado junta lavadora y secadora en una columna: revisamos las dos partes.",
  "En un centro de lavado se atienden la lavadora y la secadora, con acceso más limitado. El técnico confirma el modelo y revisa cada parte por separado.",
  ["La lavadora: desagüe, entrada de agua y control", "La secadora: ducto, calefacción y termostatos", "La estructura y la ventilación de la columna"],
  ["Anota qué parte falla: la inferior, la superior o ambas.", "Despeja el espacio frente al equipo.", "Ten a mano el modelo de la etiqueta."],
  [("¿Reparan lavadora y secadora en una visita?", "Sí, el técnico revisa ambas partes si hace falta."), ("¿Se puede mover la columna?", "Es pesada; deja que lo haga el técnico para evitar daños.")]),
]
for s, eq, h1, lead, resp, checks, tips, faqs in NUEVAS: add(s, eq, h1, lead, resp, checks, tips, faqs)

TERM_ORDER = list(P)  # servicio primero, fallas después
# etiquetas cortas para enlaces
LBL = {s: P[s]["h1"].replace(" en Bucaramanga", "").replace(" Bucaramanga", "").lower() + " Bucaramanga" for s in P}
LBL["servicio-tecnico-whirlpool-bucaramanga"] = "servicio técnico Whirlpool Bucaramanga"
LBL["tecnico-whirlpool-bucaramanga"] = "técnico Whirlpool Bucaramanga"

def exists(*p): return (W.joinpath(*p) / "index.html").exists()
def zonas_eq(eq):
    pg = EQ[eq]["pg"]; out = []
    for z, nom in ZONAS:
        if exists(f"{pg}-{z}"): out.append((f"/whirlpool/{pg}-{z}/", f"{EQ[eq]['n'].capitalize() if eq!='coc' else 'Estufas y hornos'} Whirlpool en {nom}"))
        elif exists(f"servicio-tecnico-{z}"): out.append((f"/whirlpool/servicio-tecnico-{z}/", f"Servicio técnico Whirlpool en {nom}"))
    return out[:12]

def mkdesc(lead, tail=None):
    tail = tail or f" Pide tu visita por WhatsApp {TEL_VIS}."
    d = lead if len(lead) + len(tail) > 158 else lead + tail
    if len(d) > 158:
        d = d[:d.rfind(" ", 0, 155)].rstrip(",;:") + "."
    return d

def shell(url, title, desc, main, ld):
    t = re.sub(r"<main id=\"contenido\">.*?</main>", lambda m: main, BASE, flags=re.S)
    t = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", t, count=1)
    t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), t, count=1)
    t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*', lambda m: m.group(1) + esc(desc), t)
    t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + esc(title), t)
    t = t.replace(f"{DOM}/whirlpool/quienes-somos/", url)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    t = t.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
    return t

def write(slug_dir, html_text):
    d = W / slug_dir; d.mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(html_text, encoding="utf-8")

def hero(h1, lead, himg, halt, badge="Whirlpool · Bucaramanga"):
    w, h = dim(himg)
    return (f'<section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">{esc(badge)}</span><h1>{esc(h1)}</h1><p>{esc(lead)}</p>'
            f'<p><a class="btn" href="{wa_link()}" target="_blank" rel="noopener">Escribir por WhatsApp</a> <a class="btn o" href="tel:+{WA}">Llamar {TEL_VIS}</a></p></div>'
            f'{img(himg, halt, lazy=False)}</div></section>')

def faq_html(faqs): return "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
def pills(items): return '<div class="pills">' + "".join(f'<a class="pill" href="{h}">{esc(t)}</a>' for h, t in items) + "</div>"
def ld_page(url, title, desc, crumbs, faqs, service=None):
    g = [{"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": title, "description": desc, "inLanguage": "es-CO", "isPartOf": {"@id": DOM + "/#sitio"} if False else {"@type": "WebSite", "url": DOM + "/"}},
         {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]},
         {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    if service: g.append({"@type": "Service", "name": service, "serviceType": service, "areaServed": [{"@type": "City", "name": c} for c in ("Bucaramanga", "Floridablanca", "Girón", "Piedecuesta")],
                          "url": url, "provider": {"@type": "LocalBusiness", "name": "Servicio técnico Whirlpool Bucaramanga", "telephone": "+" + WA, "url": DOM + "/", "areaServed": "Bucaramanga, Santander, Colombia"}})
    return {"@context": "https://schema.org", "@graph": g}

HUB = f"/whirlpool/busquedas/"
urls = []
heros_rot = ["tecnico-whirlpool-reparando-secadora", "familia-whirlpool-lavanderia", "tecnico-whirlpool-perfil", "tecnico-whirlpool-diagnostico-cliente", "tecnico-whirlpool-diagnostico-nevera", "tecnico-whirlpool-diagnostico-lavadora-1", "tecnico-whirlpool-diagnostico-lavadora-2", "recepcion-whirlpool-1"]
HALT = {"tecnico-whirlpool-con-camioneta": "Técnico Whirlpool con su tablet y su maleta de herramientas junto a la camioneta, listo para una visita a domicilio en Bucaramanga", "tecnico-whirlpool-reparando-secadora": "Técnico Whirlpool reparando una secadora en Bucaramanga", "familia-whirlpool-lavanderia": "Familia con su lavadora y secadora Whirlpool funcionando bien en Bucaramanga", "tecnico-whirlpool-perfil": "Técnico Whirlpool listo para una visita a domicilio en Bucaramanga", "tecnico-whirlpool-diagnostico-cliente": "Técnico Whirlpool explicando el diagnóstico a un cliente en Bucaramanga",
        "tecnico-whirlpool-diagnostico-nevera": "Técnico Whirlpool revisando una nevera en Bucaramanga", "tecnico-whirlpool-diagnostico-lavadora-1": "Técnico Whirlpool diagnosticando una lavadora en Bucaramanga",
        "tecnico-whirlpool-diagnostico-lavadora-2": "Técnico Whirlpool abriendo una lavadora de carga frontal en Bucaramanga", "recepcion-whirlpool-1": "Asesora del servicio técnico Whirlpool atendiendo a un cliente en Bucaramanga"}

for i, slug in enumerate(TERM_ORDER):
    d = P[slug]; e = EQ[d["eq"]]
    himg = heros_rot[i % len(heros_rot)]
    if d["eq"] == "sec": himg = "tecnico-whirlpool-reparando-secadora"
    elif himg in ("tecnico-whirlpool-reparando-secadora", "familia-whirlpool-lavanderia"): himg = "tecnico-whirlpool-perfil"
    title = d["h1"] if len(d["h1"]) > 40 else d["h1"] + " | A domicilio"
    if "Whirlpool" not in title: title += " | Whirlpool"
    title = title[:68]
    desc = mkdesc(d["lead"])
    url = f"{DOM}{HUB}{slug}/"
    checks = d["checks"] or []
    allchecks = checks if len(checks) >= 3 else checks + [c for c in e["checks"] if c not in checks][: max(0, 5 - len(checks))]
    faqs = d["faqs"] + GEN_FAQ
    rel = [s for s in TERM_ORDER if s != slug and P[s]["eq"] == d["eq"]][:5]
    if len(rel) < 5: rel += [s for s in TERM_ORDER if s != slug and s not in rel][: 5 - len(rel)]
    himg2 = heros_rot[(i + 3) % len(heros_rot)]
    if d["eq"] == "lav": himg2 = "familia-whirlpool-lavanderia"
    if slug in ("tecnico-whirlpool-bucaramanga", "tecnico-whirlpool-a-domicilio-bucaramanga", "servicio-tecnico-whirlpool-urgente-bucaramanga", "servicio-tecnico-whirlpool-cerca-de-mi", "servicio-tecnico-whirlpool-bucaramanga"): himg2 = "tecnico-whirlpool-con-camioneta"
    elif himg2 == "familia-whirlpool-lavanderia" or himg2 == himg: himg2 = "tecnico-whirlpool-diagnostico-cliente" if himg != "tecnico-whirlpool-diagnostico-cliente" else "tecnico-whirlpool-perfil"
    fig2 = '<figure style="margin:0 0 16px">' + img(himg2, HALT[himg2], st="aspect-ratio:auto;max-height:340px;width:auto;max-width:100%;border-radius:14px;display:block") + "</figure>"
    main = (hero(d["h1"], d["lead"], himg, HALT[himg]) +
            f'<div class="w bc"><a href="/">Servicio técnico Whirlpool en Bucaramanga</a> › <a href="{HUB}">Búsquedas</a> › {esc(d["h1"])}</div>'
            f'<section class="s"><div class="w"><h2>Respuesta rápida</h2><p>{esc(d["resp"])}</p>'
            f'<p><a class="btn" href="{wa_link("Hola, necesito: " + d["h1"])}" target="_blank" rel="noopener">Pedir visita por WhatsApp</a></p></div></section>'
            f'<section class="s alt"><div class="w"><h2>Qué revisa el técnico</h2><ul>' + "".join(f"<li>{esc(c)}</li>" for c in allchecks) + "</ul>"
            f'<figure style="margin:16px 0 0">{img(e["prod"], e["prod_alt"] + " en Bucaramanga", st="aspect-ratio:auto;max-height:360px;width:auto;max-width:100%;margin:0 auto;display:block")}</figure></div></section>'
            f'<section class="s"><div class="w"><h2>Qué puedes hacer antes de la visita</h2><ul>' + "".join(f"<li>{esc(t)}</li>" for t in d["tips"]) + "</ul></div></section>"
            f'<section class="s alt"><div class="w"><h2>Cómo pedir la visita en Bucaramanga</h2>{fig2}<ol><li>Escríbenos por WhatsApp al {TEL_VIS} con el equipo, la falla y tu barrio.</li>'
            "<li>Coordinamos el día y la franja que te sirvan en tu zona.</li><li>El técnico revisa el equipo, te explica la falla y te da el valor por escrito antes de reparar.</li></ol></div></section>"
            f'<section class="s"><div class="w"><h2>Zonas donde atendemos {esc(e["pl"])} Whirlpool</h2>' + pills(zonas_eq(d["eq"])) + "</div></section>"
            f'<section class="s alt"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(faqs)}</div></section>'
            f'<section class="s"><div class="w"><h2>Más información</h2>' + pills([(f"/whirlpool/{e['pg']}/", f"Reparación de {e['pl']} Whirlpool"), ("/whirlpool/codigos-de-error/", "Códigos de error Whirlpool"), ("/whirlpool/fallas/", "Fallas frecuentes"),
                                                                                   ("/whirlpool/cuanto-cuesta-la-reparacion/", "Cuánto cuesta la reparación"), ("/whirlpool/garantia/", "Garantía"), ("/whirlpool/galeria/", "Galería de fotos")] + [(f"{HUB}{s}/", LBL[s]) for s in rel]) + "</div></section></main>")
    crumbs = [("Inicio", DOM + "/"), ("Búsquedas", DOM + HUB), (d["h1"], url)]
    t = shell(url, title, desc, main, ld_page(url, title, desc, crumbs, faqs, service=d["h1"]))
    write(f"busquedas/{slug}", t); urls.append(url)

# ---------------------------------------------------------------- índice de búsquedas
GRUPOS = [("Servicio y contacto", ["servicio-tecnico-whirlpool-bucaramanga", "tecnico-whirlpool-bucaramanga", "tecnico-whirlpool-a-domicilio-bucaramanga", "servicio-tecnico-whirlpool-cerca-de-mi", "telefono-servicio-tecnico-whirlpool-bucaramanga", "whatsapp-servicio-tecnico-whirlpool-bucaramanga", "servicio-tecnico-whirlpool-urgente-bucaramanga", "centro-de-servicio-whirlpool-bucaramanga", "repuestos-whirlpool-bucaramanga", "cuanto-cuesta-reparar-lavadora-whirlpool-bucaramanga"]),
          ("Neveras Whirlpool", ["reparacion-nevera-whirlpool-bucaramanga", "nevera-whirlpool-no-enfria-bucaramanga", "nevera-whirlpool-hace-hielo-en-el-congelador-bucaramanga", "nevera-whirlpool-hace-ruido-bucaramanga", "nevera-whirlpool-dispensador-de-agua-no-funciona-bucaramanga", "nevera-whirlpool-compresor-se-enciende-y-apaga-bucaramanga", "filtro-de-agua-nevera-whirlpool-bucaramanga", "mantenimiento-nevera-whirlpool-bucaramanga"]),
          ("Lavadoras Whirlpool", ["reparacion-lavadora-whirlpool-bucaramanga", "lavadora-whirlpool-no-centrifuga-bucaramanga", "lavadora-whirlpool-no-desagua-bucaramanga", "lavadora-whirlpool-no-llena-de-agua-bucaramanga", "lavadora-whirlpool-hace-ruido-al-lavar-bucaramanga", "lavadora-whirlpool-no-enciende-bucaramanga", "codigo-de-error-lavadora-whirlpool-bucaramanga", "mantenimiento-lavadora-whirlpool-bucaramanga"]),
          ("Secadoras Whirlpool", ["reparacion-secadora-whirlpool-bucaramanga", "secadora-whirlpool-no-calienta-bucaramanga", "secadora-whirlpool-tarda-en-secar-bucaramanga", "secadora-whirlpool-tambor-no-gira-bucaramanga"]),
          ("Estufas, hornos y lavavajillas Whirlpool", ["reparacion-estufa-whirlpool-bucaramanga", "estufa-whirlpool-no-enciende-bucaramanga", "horno-whirlpool-no-calienta-bucaramanga", "reparacion-lavavajillas-whirlpool-bucaramanga", "lavavajillas-whirlpool-no-drena-bucaramanga", "lavavajillas-whirlpool-no-lava-bien-bucaramanga"])]
_g = dict((g[0], g[1]) for g in GRUPOS)
_g["Neveras Whirlpool"] += ["nevera-whirlpool-no-congela-bucaramanga", "nevera-whirlpool-gotea-agua-por-dentro-bucaramanga", "nevera-whirlpool-puerta-no-cierra-bien-bucaramanga"]
_g["Lavadoras Whirlpool"] += ["lavadora-whirlpool-se-detiene-a-mitad-del-ciclo-bucaramanga", "lavadora-whirlpool-huele-mal-bucaramanga", "lavadora-whirlpool-carga-frontal-reparacion-bucaramanga", "lavadora-whirlpool-carga-superior-reparacion-bucaramanga", "centro-de-lavado-whirlpool-reparacion-bucaramanga"]
_g["Secadoras Whirlpool"] += ["secadora-whirlpool-hace-ruido-bucaramanga", "secadora-whirlpool-se-apaga-sola-bucaramanga"]
_g["Estufas, hornos y lavavajillas Whirlpool"] += ["estufa-whirlpool-huele-a-gas-bucaramanga", "horno-whirlpool-no-enciende-bucaramanga", "lavavajillas-whirlpool-gotea-bucaramanga"]
GRUPOS = [(k, v) for k, v in _g.items()]
assert sorted(sum((g[1] for g in GRUPOS), [])) == sorted(P), set(P) ^ set(sum((g[1] for g in GRUPOS), []))
url = f"{DOM}{HUB}"; title = "Búsquedas sobre servicio técnico Whirlpool en Bucaramanga"
desc = "Encuentra rápido lo que buscas: técnico Whirlpool, teléfono, fallas de nevera, lavadora, secadora, estufa y lavavajillas en Bucaramanga."
main = (hero("Búsquedas sobre servicio técnico Whirlpool en Bucaramanga", "Lo que más buscan los clientes en Bucaramanga, ordenado por equipo y falla. Elige tu caso y pide la visita.", "tecnico-whirlpool-diagnostico-cliente", HALT["tecnico-whirlpool-diagnostico-cliente"]) +
        '<div class="w bc"><a href="/">Servicio técnico Whirlpool en Bucaramanga</a> › Búsquedas</div>' +
        "".join(f'<section class="s{" alt" if k % 2 else ""}"><div class="w"><h2>{esc(g)}</h2>' + pills([(f"{HUB}{s}/", P[s]["h1"]) for s in lst]) + "</div></section>" for k, (g, lst) in enumerate(GRUPOS)) +
        f'<section class="s"><div class="w"><h2>Zonas de Bucaramanga y su área metropolitana</h2>' + pills([("/whirlpool/area-metropolitana/", "Área metropolitana de Bucaramanga")] + [(f"/whirlpool/servicio-tecnico-{z}/", f"Servicio técnico Whirlpool en {n}") for z, n in ZONAS if exists(f"servicio-tecnico-{z}")]) + "</div></section></main>")
hub_faq = GEN_FAQ + [("¿Cómo elijo mi caso?", "Busca tu equipo y la falla en las listas. Si no la encuentras, escríbenos por WhatsApp y te orientamos.")]
write("busquedas", shell(url, title, desc, main, ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Búsquedas", url)], hub_faq))); urls.append(url)

# ---------------------------------------------------------------- guías (6)
GUIAS = [
 ("guia-como-identificar-el-modelo-de-tu-equipo-whirlpool", "Cómo identificar el modelo de tu equipo Whirlpool", "El modelo y el número de serie ayudan al técnico a llegar con la pieza correcta.", "tecnico-whirlpool-diagnostico-cliente",
  [("Dónde está la etiqueta", ["Nevera: dentro del compartimiento de alimentos, en una pared lateral o junto a los controles, y a veces en la parte trasera.", "Lavadora de carga superior: bajo la tapa o en el marco del panel.", "Lavadora de carga frontal: en el borde interno de la puerta o en el marco.", "Secadora: en el borde interno de la puerta o en la parte trasera.", "Estufa u horno: en el marco de la puerta del horno o en el borde del panel frontal."]),
   ("Qué datos anotar", ["El modelo completo, tal como aparece, con letras y números.", "El número de serie, si está visible.", "El código que aparece en pantalla cuando hay una falla."]),
   ("Cómo enviarlo", ["Toma una foto nítida de la etiqueta, con luz suficiente.", "Envíala por WhatsApp junto con el barrio y la falla.", "Con eso confirmamos si la visita es de diagnóstico o si hay que preparar un repuesto."])],
  [("¿Por qué importa el modelo?", "Porque las piezas y los códigos de error cambian por modelo y por serie."), ("¿Y si la etiqueta está borrada?", "Mándanos una foto del equipo y de sus controles; igual podemos orientarte.")]),
 ("guia-que-hacer-antes-de-llamar-al-tecnico-whirlpool", "Qué hacer antes de llamar al técnico Whirlpool", "Una revisión básica a veces resuelve el problema, o al menos ayuda al técnico a diagnosticar más rápido.", "tecnico-whirlpool-perfil",
  [("Revisiones seguras", ["Confirma que el equipo esté enchufado y que el tomacorriente tenga energía probando otro aparato.", "Revisa que no se haya disparado el automático de la casa.", "Verifica que las llaves de agua o de gas estén abiertas, según el equipo."]),
   ("Lo que conviene anotar", ["Qué hace el equipo y qué no.", "Desde cuándo falla y si pasó algo antes: un apagón, una tormenta, un traslado.", "Cualquier código o luz que aparezca."]),
   ("Lo que no debes hacer", ["Abrir paneles eléctricos o manipular conexiones.", "Forzar puertas con agua adentro.", "Usar llama si hueles a gas."])],
  [("¿Puedo arreglarlo yo?", "Revisiones simples sí; cualquier cosa que implique abrir el equipo o manipular electricidad o gas debe hacerla un técnico."), ("¿Qué información ayuda más al técnico?", "El modelo, la falla exacta y el código si lo hay.")]),
 ("guia-cada-cuanto-hacer-mantenimiento-a-tu-nevera-whirlpool", "Cada cuánto hacer mantenimiento a tu nevera Whirlpool", "Una revisión periódica ayuda a que la nevera consuma menos y falle menos.", "tecnico-whirlpool-diagnostico-nevera",
  [("Qué incluye un mantenimiento", ["Limpieza del condensador y de la zona del compresor.", "Revisión del drenaje de agua de descongelación.", "Estado de los empaques de las puertas.", "Funcionamiento de ventiladores y sensores."]),
   ("Cada cuánto", ["La frecuencia depende del uso, del polvo y de si hay mascotas.", "Como referencia general, una revisión periódica es suficiente para un hogar promedio; el técnico te indica el intervalo según tu caso."]),
   ("Cuidados diarios", ["No introduzcas alimentos calientes.", "No bloquees las salidas de aire.", "Cierra bien las puertas y evita abrirlas por mucho tiempo."])],
  [("¿Qué pasa si nunca se limpia el condensador?", "El compresor trabaja más y el consumo sube."), ("¿Sirve un mantenimiento aunque funcione bien?", "Sí, ayuda a detectar problemas antes de que se conviertan en una falla.")]),
 ("guia-por-que-tu-secadora-whirlpool-tarda-en-secar", "Por qué tu secadora Whirlpool tarda en secar", "Casi siempre el problema no es el calor, sino el aire que no puede salir.", "tecnico-whirlpool-reparando-secadora",
  [("Causas más comunes", ["Filtro de pelusa saturado.", "Ducto de salida largo, aplastado o con pelusa acumulada.", "Carga excesiva que impide que la ropa se mueva.", "Una pieza de calefacción debilitada."]),
   ("Qué puedes hacer", ["Limpiar el filtro después de cada ciclo.", "Revisar que el ducto esté libre y lo más corto y recto posible.", "Dividir las cargas grandes."]),
   ("Cuándo llamar", ["Si la ropa sigue húmeda tras ajustar lo anterior.", "Si la secadora se calienta de más o huele a quemado: apágala y escríbenos."])],
  [("¿Es peligroso un ducto obstruido?", "Puede sobrecalentar la secadora y es un riesgo; por eso conviene limpiarlo."), ("¿Cada cuánto limpiar el ducto?", "Con regularidad según el uso; el técnico puede revisarlo en una visita.")]),
 ("guia-lavadora-whirlpool-cuidados-para-evitar-mal-olor", "Cómo evitar el mal olor en tu lavadora Whirlpool", "La humedad y los residuos de detergente son los culpables del olor.", "tecnico-whirlpool-diagnostico-lavadora-1",
  [("Por qué huele", ["Humedad atrapada tras el lavado.", "Exceso de detergente o suavizante que deja residuos.", "Moho en el empaque de la puerta o en el dosificador."]),
   ("Cómo prevenirlo", ["Deja la puerta o la tapa entreabierta después de lavar.", "Usa la cantidad de detergente recomendada.", "Limpia el empaque y el dosificador con regularidad."]),
   ("Cuándo pedir ayuda", ["Si el olor persiste tras la limpieza.", "Si queda agua estancada en el tambor o el filtro."])],
  [("¿El vinagre sirve?", "Algunos fabricantes recomiendan productos específicos; revisa el manual de tu modelo antes de usar químicos."), ("¿Cada cuánto limpiar el filtro?", "Con regularidad, según el uso, siguiendo el manual.")]),
 ("guia-como-cuidar-tu-estufa-y-horno-whirlpool", "Cómo cuidar tu estufa y horno Whirlpool", "Una limpieza correcta evita fallas de encendido y mejora la combustión.", "tecnico-whirlpool-perfil",
  [("Cuidados de la estufa", ["Limpia los quemadores y sus tapas cuando estén fríos.", "Seca bien antes de volver a usar.", "No tapes los orificios del quemador."]),
   ("Cuidados del horno", ["Retira derrames con regularidad.", "Evita productos abrasivos en el interior y en los controles.", "Revisa que la puerta cierre bien."]),
   ("Seguridad con gas", ["Si hueles gas: cierra la llave, ventila y no uses llama ni interruptores.", "Pide siempre a un técnico revisar conexiones y mangueras."])],
  [("¿Con qué limpio los quemadores?", "Con agua tibia y jabón suave, siguiendo el manual; evita estropajos que raspen."), ("¿Cada cuánto revisar las conexiones?", "Conviene una revisión periódica por un técnico.")]),
]
GUIAS += [
 ("guia-como-nivelar-tu-lavadora-whirlpool", "Cómo nivelar tu lavadora Whirlpool", "Una lavadora bien nivelada vibra menos, hace menos ruido y dura más.", "tecnico-whirlpool-diagnostico-lavadora-1",
  [("Por qué importa", ["Una lavadora inclinada vibra más al centrifugar.", "La vibración desgasta amortiguadores y rodamientos.", "Puede mover el equipo y golpear paredes o muebles."]),
   ("Cómo revisarla", ["Coloca un nivel de burbuja sobre la parte superior.", "Revisa que las cuatro patas apoyen en el piso.", "Empuja una esquina: la lavadora no debe balancearse."]),
   ("Cómo ajustarla", ["Gira las patas niveladoras hasta que la burbuja quede centrada.", "Asegura las contratuercas si el modelo las tiene.", "Prueba un ciclo de centrifugado y vuelve a revisar."])],
  [("¿Y si el piso está inclinado?", "Las patas ajustables compensan pequeñas diferencias; si el piso está muy desnivelado, pide una revisión."), ("¿Vibra aunque esté nivelada?", "Puede ser carga desbalanceada o amortiguadores desgastados.")]),
 ("guia-como-limpiar-el-filtro-de-pelusa-de-tu-secadora-whirlpool", "Cómo limpiar el filtro de pelusa de tu secadora Whirlpool", "Es la limpieza más simple y la que más evita fallas y riesgos.", "tecnico-whirlpool-reparando-secadora",
  [("Cuándo limpiarlo", ["Después de cada ciclo de secado.", "Siempre que notes que la ropa tarda más en secar.", "Antes de lavar mantas o toallas gruesas, que sueltan más pelusa."]),
   ("Cómo hacerlo", ["Retira el filtro siguiendo el manual de tu modelo.", "Quita la pelusa a mano o con un cepillo suave.", "Si está opaco o con película, lávalo con agua tibia y déjalo secar por completo."]),
   ("Qué más revisar", ["El ducto de salida: sin dobleces y lo más corto posible.", "La rejilla de salida al exterior.", "Si el ducto tiene mucha pelusa acumulada, pide una limpieza."])],
  [("¿Qué pasa si no lo limpio?", "La secadora tarda más, consume más y puede sobrecalentarse."), ("¿Puedo usar la secadora sin filtro?", "No: la pelusa iría al ducto y al motor.")]),
 ("guia-como-organizar-tu-nevera-whirlpool-para-que-enfrie-mejor", "Cómo organizar tu nevera Whirlpool para que enfríe mejor", "El orden de los alimentos y el aire que circula influyen en el frío.", "tecnico-whirlpool-diagnostico-nevera",
  [("Circulación de aire", ["No tapes las salidas de aire con paquetes grandes.", "Deja espacio entre los alimentos.", "Evita llenarla por completo."]),
   ("Dónde guardar cada cosa", ["Lo que más se enfría y menos se abre, al fondo.", "Frutas y verduras en sus cajones.", "Lo que se consume a diario, cerca de la puerta."]),
   ("Hábitos que ayudan", ["No guardes alimentos calientes.", "Abre la puerta lo menos posible.", "Revisa el empaque y limpia el condensador cuando el manual lo indique."])],
  [("¿Qué temperatura debo usar?", "Sigue lo que indica el manual de tu modelo para cada compartimiento."), ("¿Por qué hay zonas más frías?", "El aire frío sale por puntos específicos y la ubicación cambia la temperatura.")]),
 ("guia-como-cargar-bien-tu-lavavajillas-whirlpool", "Cómo cargar bien tu lavavajillas Whirlpool", "Una buena carga mejora la limpieza y evita daños en los aspersores.", "tecnico-whirlpool-diagnostico-cliente",
  [("Antes de cargar", ["Retira los restos grandes de comida.", "No hace falta enjuagar de más.", "Usa detergente para lavavajillas, no jabón de platos."]),
   ("Cómo acomodar", ["Platos grandes al fondo, inclinados.", "Vasos boca abajo en la canasta superior.", "Que nada bloquee los brazos aspersores."]),
   ("Mantenimiento simple", ["Limpia el filtro del fondo con regularidad.", "Revisa que los orificios de los aspersores no estén tapados.", "Deja la puerta entreabierta al terminar para ventilar."])],
  [("¿Por qué quedan residuos?", "Casi siempre por carga mal distribuida o aspersores con obstrucciones."), ("¿Debo usar abrillantador?", "Ayuda a secar y evitar manchas; sigue la recomendación del manual.")]),
 ("guia-senales-de-que-tu-lavadora-whirlpool-necesita-revision", "Señales de que tu lavadora Whirlpool necesita revisión", "Detectar a tiempo un ruido o un olor evita una avería mayor.", "tecnico-whirlpool-diagnostico-lavadora-1",
  [("Ruidos y vibración", ["Golpes fuertes al centrifugar.", "Chirridos o ruido metálico constante.", "Vibración que mueve el equipo."]),
   ("Agua y olores", ["Agua que queda en el tambor.", "Mal olor persistente tras limpiar.", "Fugas por la puerta o por las mangueras."]),
   ("Funcionamiento", ["Ciclos que se alargan o se detienen.", "Ropa muy mojada al terminar.", "Códigos de error que aparecen con frecuencia."])],
  [("¿Cuándo es urgente?", "Si hay fuga, olor a quemado o ruido metálico fuerte, apaga y desconecta el equipo."), ("¿Se puede esperar?", "Un ruido leve puede esperar, pero conviene revisarlo antes de que empeore.")]),
 ("guia-cuando-llamar-al-tecnico-por-ruidos-en-equipos-whirlpool", "Cuándo llamar al técnico por ruidos en equipos Whirlpool", "Algunos ruidos son normales y otros avisan de una falla: aprende a diferenciarlos.", "tecnico-whirlpool-diagnostico-nevera",
  [("Ruidos normales", ["Un click al arrancar o parar el compresor de la nevera.", "El sonido del agua al llenar la lavadora.", "Un zumbido suave de la secadora al girar."]),
   ("Ruidos que avisan", ["Golpeteo constante en la nevera.", "Chirrido o raspado al girar el tambor.", "Zumbido fuerte con el equipo trabado."]),
   ("Qué hacer", ["Apaga el equipo si el ruido es fuerte.", "Anota cuándo suena y desde dónde.", "Escríbenos con un audio o un video corto del ruido."])],
  [("¿Un video ayuda?", "Sí: oír o ver el ruido ayuda al técnico a preparar la visita."), ("¿Cuándo es normal que la nevera suene?", "Al arrancar y parar el compresor y al descongelar; un golpe seco constante no lo es.")]),
]
guias_urls = []
GIMG = [("tecnico-whirlpool-perfil", HALT["tecnico-whirlpool-perfil"]), ("producto-nevera-whirlpool", "Nevera Whirlpool en Bucaramanga"), ("tecnico-whirlpool-diagnostico-cliente", HALT["tecnico-whirlpool-diagnostico-cliente"]),
        ("producto-lavadora-whirlpool", "Lavadora Whirlpool en Bucaramanga"), ("recepcion-whirlpool-2", "Recepción del servicio técnico Whirlpool en Bucaramanga"), ("producto-secadora-whirlpool", "Secadora Whirlpool en Bucaramanga"),
        ("tecnico-whirlpool-diagnostico-lavadora-2", HALT["tecnico-whirlpool-diagnostico-lavadora-2"]), ("producto-estufa-whirlpool", "Estufa Whirlpool en Bucaramanga"), ("tecnico-whirlpool-diagnostico-nevera", HALT["tecnico-whirlpool-diagnostico-nevera"]),
        ("producto-lavavajillas-whirlpool", "Lavavajillas Whirlpool en Bucaramanga"), ("recepcion-whirlpool-1", HALT["recepcion-whirlpool-1"]), ("producto-horno-empotrable-whirlpool", "Horno empotrable Whirlpool en Bucaramanga"),
        ("tecnico-whirlpool-diagnostico-lavadora-1", HALT["tecnico-whirlpool-diagnostico-lavadora-1"]), ("producto-centro-lavado-whirlpool", "Centro de lavado Whirlpool en Bucaramanga")]
GPROD = {"nivelar": ("producto-lavadora-whirlpool", "Lavadora Whirlpool en Bucaramanga"), "pelusa": ("producto-secadora-whirlpool", "Secadora Whirlpool en Bucaramanga"),
         "organizar-tu-nevera": ("producto-nevera-whirlpool", "Nevera Whirlpool en Bucaramanga"), "cargar-bien": ("producto-lavavajillas-whirlpool", "Lavavajillas Whirlpool en Bucaramanga"),
         "senales": ("producto-lavadora-whirlpool", "Lavadora Whirlpool en Bucaramanga"), "ruidos": ("producto-nevera-whirlpool", "Nevera Whirlpool en Bucaramanga"),
         "mantenimiento-a-tu-nevera": ("producto-nevera-whirlpool", "Nevera Whirlpool en Bucaramanga"), "tarda-en-secar": ("producto-secadora-whirlpool", "Secadora Whirlpool en Bucaramanga"),
         "mal-olor": ("producto-lavadora-whirlpool", "Lavadora Whirlpool en Bucaramanga"), "estufa-y-horno": ("producto-estufa-whirlpool", "Estufa Whirlpool en Bucaramanga")}
TECG = [("tecnico-whirlpool-con-camioneta", HALT["tecnico-whirlpool-con-camioneta"]), ("tecnico-whirlpool-perfil", HALT["tecnico-whirlpool-perfil"]), ("tecnico-whirlpool-diagnostico-cliente", HALT["tecnico-whirlpool-diagnostico-cliente"]), ("recepcion-whirlpool-2", "Recepción del servicio técnico Whirlpool en Bucaramanga"),
        ("tecnico-whirlpool-diagnostico-nevera", HALT["tecnico-whirlpool-diagnostico-nevera"]), ("tecnico-whirlpool-diagnostico-lavadora-1", HALT["tecnico-whirlpool-diagnostico-lavadora-1"]), ("recepcion-whirlpool-1", HALT["recepcion-whirlpool-1"]),
        ("tecnico-whirlpool-diagnostico-lavadora-2", HALT["tecnico-whirlpool-diagnostico-lavadora-2"])]
def gfig(i, k, hero_name, slug=""):
    prod = next((v for kk, v in GPROD.items() if kk in slug), None)
    if k == 1 and prod: n, alt = prod
    elif k == 2 and prod and prod[0] == "producto-lavadora-whirlpool": n, alt = "familia-whirlpool-lavanderia", HALT["familia-whirlpool-lavanderia"]
    else:
        n, alt = TECG[(i * 2 + k * 3) % len(TECG)]
        if n == hero_name: n, alt = TECG[(i * 2 + k * 3 + 1) % len(TECG)]
    return '<figure style="margin:0 0 14px">' + img(n, alt, st="aspect-ratio:auto;max-height:300px;width:auto;max-width:100%;border-radius:14px;display:block") + "</figure>"
for i, (slug, h1, lead, himg, secs, faqs) in enumerate(GUIAS):
    url = f"{DOM}/whirlpool/{slug}/"; title = f"{h1} | Whirlpool Bucaramanga"[:68]; desc = mkdesc(lead, " Servicio técnico Whirlpool a domicilio en Bucaramanga.")
    main = (hero(h1, lead, himg, HALT[himg], "Whirlpool · Guía") +
            f'<div class="w bc"><a href="/">Servicio técnico Whirlpool en Bucaramanga</a> › <a href="/whirlpool/guias/">Guías</a> › {esc(h1)}</div>' +
            "".join(f'<section class="s{" alt" if k % 2 else ""}"><div class="w"><h2>{esc(h)}</h2>{gfig(i, k, himg, slug)}<ul>' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul></div></section>" for k, (h, items) in enumerate(secs)) +
            f'<section class="s"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(faqs + GEN_FAQ)}</div></section>'
            f'<section class="s alt"><div class="w"><h2>Más información</h2>' + pills([("/whirlpool/guias/", "Todas las guías"), (HUB, "Búsquedas frecuentes"), ("/whirlpool/codigos-de-error/", "Códigos de error"), ("/whirlpool/fallas/", "Fallas frecuentes"), ("/whirlpool/cuanto-cuesta-la-reparacion/", "Cuánto cuesta la reparación")]) +
            f'<p><a class="btn" href="{wa_link()}" target="_blank" rel="noopener">Pedir visita por WhatsApp</a></p></div></section></main>')
    ld = ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Guías", DOM + "/whirlpool/guias/"), (h1, url)], faqs + GEN_FAQ)
    write(slug, shell(url, title, desc, main, ld)); urls.append(url); guias_urls.append((f"/whirlpool/{slug}/", h1))

# ---------------------------------------------------------------- área metropolitana
url = f"{DOM}/whirlpool/area-metropolitana/"; title = "Servicio técnico Whirlpool en el área metropolitana de Bucaramanga"
desc = "Técnico Whirlpool a domicilio en Bucaramanga, Floridablanca, Girón y Piedecuesta. Elige tu municipio y pide la visita por WhatsApp."
mun = [("floridablanca", "Floridablanca"), ("giron", "Girón"), ("piedecuesta", "Piedecuesta")]
blocks = ""
for z, n in mun:
    if exists(f"servicio-tecnico-{z}"):
        blocks += f'<section class="s{" alt" if blocks.count("<section")%2 else ""}"><div class="w"><h2>{esc(n)}</h2><p>Atendemos equipos Whirlpool a domicilio en {esc(n)}. Elige tu equipo o escribe tu barrio por WhatsApp.</p>' + pills([(f"/whirlpool/servicio-tecnico-{z}/", f"Servicio técnico Whirlpool en {n}")] + [(f"/whirlpool/{EQ[k]['pg']}-{z}/", f"{EQ[k]['pl'].capitalize()} Whirlpool en {n}") for k in EQ if exists(f"{EQ[k]['pg']}-{z}")]) + "</div></section>"
main = (hero("Servicio técnico Whirlpool en el área metropolitana de Bucaramanga", "Bucaramanga, Floridablanca, Girón y Piedecuesta: un mismo servicio a domicilio para tus equipos Whirlpool.", "tecnico-whirlpool-perfil", HALT["tecnico-whirlpool-perfil"]) +
        '<div class="w bc"><a href="/">Servicio técnico Whirlpool en Bucaramanga</a> › Área metropolitana</div>' +
        '<section class="s"><div class="w"><h2>Bucaramanga y sus barrios</h2>' + pills([(f"/whirlpool/servicio-tecnico-{z}/", f"Servicio técnico Whirlpool en {n}") for z, n in ZONAS if exists(f"servicio-tecnico-{z}") and z not in dict(mun)]) + "</div></section>" + blocks +
        f'<section class="s"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(GEN_FAQ)}</div></section></main>')
write("area-metropolitana", shell(url, title, desc, main, ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Área metropolitana", url)], GEN_FAQ, service="Servicio técnico Whirlpool a domicilio"))); urls.append(url)

# ---------------------------------------------------------------- bloque de búsquedas populares en TODAS las páginas + portada
POP = [s for s in TERM_ORDER][:0] or ["servicio-tecnico-whirlpool-bucaramanga", "tecnico-whirlpool-bucaramanga", "tecnico-whirlpool-a-domicilio-bucaramanga", "servicio-tecnico-whirlpool-cerca-de-mi", "telefono-servicio-tecnico-whirlpool-bucaramanga",
       "reparacion-nevera-whirlpool-bucaramanga", "reparacion-lavadora-whirlpool-bucaramanga", "reparacion-secadora-whirlpool-bucaramanga", "reparacion-estufa-whirlpool-bucaramanga", "reparacion-lavavajillas-whirlpool-bucaramanga",
       "nevera-whirlpool-no-enfria-bucaramanga", "lavadora-whirlpool-no-centrifuga-bucaramanga", "lavadora-whirlpool-no-desagua-bucaramanga", "secadora-whirlpool-no-calienta-bucaramanga", "horno-whirlpool-no-calienta-bucaramanga",
       "lavavajillas-whirlpool-no-drena-bucaramanga", "codigo-de-error-lavadora-whirlpool-bucaramanga", "filtro-de-agua-nevera-whirlpool-bucaramanga", "mantenimiento-lavadora-whirlpool-bucaramanga", "repuestos-whirlpool-bucaramanga"]
bloque_pie = ('<section class="s alt" id="busquedas-populares"><div class="w"><h2>Búsquedas populares en Bucaramanga</h2>' +
              pills([(f"{HUB}{s}/", LBL[s]) for s in POP] + [(HUB, "Ver todas las búsquedas"), ("/whirlpool/area-metropolitana/", "Área metropolitana")]) + "</div></section>")
bloque_home = ('<section class="s alt" id="lo-que-mas-buscan"><div class="w"><h2>Lo que más buscan en Bucaramanga</h2><p>Frases como las escribe la gente: elige la tuya y ve directo a la página que la responde.</p>' +
               pills([(f"{HUB}{s}/", LBL[s]) for s in TERM_ORDER]) + f'<p><a class="btn o" href="{HUB}">Ver todas las búsquedas</a></p></div></section>')
nuevos = 0
for f in OUT.rglob("index.html"):
    t = f.read_text(encoding="utf-8")
    if "id=\"busquedas-populares\"" in t or "id=\"lo-que-mas-buscan\"" in t or "<footer" not in t: continue
    if f == OUT / "index.html":
        k = '<section class="s"><div class="w"><h2>Búsquedas relacionadas con Whirlpool'
        assert k in t; t = t.replace(k, bloque_home + k, 1)
    else:
        t = t.replace("<footer>", bloque_pie + "<footer>", 1)
    f.write_text(t, encoding="utf-8"); nuevos += 1
# guías nuevas en el índice de guías
g = W / "guias" / "index.html"; t = g.read_text(encoding="utf-8")
k = '<section class="band"'
assert k in t
t = t.replace(k, '<section class="s alt"><div class="w"><h2>Guías prácticas</h2>' + pills(guias_urls + [(HUB, "Búsquedas frecuentes")]) + "</div></section>" + k, 1)
g.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- sitemap y llms.txt
sm = OUT / "sitemap-whirlpool.xml"; s = sm.read_text(encoding="utf-8")
s = s.replace("</urlset>", "".join(f"<url><loc>{u}</loc><lastmod>{HOY}</lastmod><priority>{'0.7' if '/busquedas/' in u else '0.6'}</priority></url>" for u in urls) + "</urlset>"); sm.write_text(s, encoding="utf-8")
ll = OUT / "llms.txt"
if ll.exists():
    ll.write_text(ll.read_text(encoding="utf-8").rstrip() + f"\n\n## Búsquedas frecuentes\n- [Índice de búsquedas sobre servicio técnico Whirlpool en Bucaramanga]({DOM}{HUB})\n- [Área metropolitana]({DOM}/whirlpool/area-metropolitana/)\n", encoding="utf-8")
print(len(urls), "páginas nuevas;", nuevos, "páginas con bloque de búsquedas")
