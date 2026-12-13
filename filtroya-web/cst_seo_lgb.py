# -*- coding: utf-8 -*-
"""LG Bucaramanga: SEO local ampliado (se corre después de cst_galeria_lgb.py).
Agrega: páginas de búsqueda ("como busca la gente"), índice /lg/busquedas/, 6 guías, página del área metropolitana,
bloque de búsquedas populares en todas las páginas, sitemap y llms.txt.
Uso: python3 cst_seo_lgb.py <carpeta_salida> <dominio> [telefono_wa]"""
import html, json, pathlib, re, sys, datetime
from PIL import Image

OUT = pathlib.Path(sys.argv[1]); DOM = sys.argv[2].rstrip("/")
WA = sys.argv[3] if len(sys.argv) > 3 else "573206317302"
TEL_VIS = "+57 " + WA[2:5] + " " + WA[5:8] + " " + WA[8:]
esc = html.escape; HOY = datetime.date.today().isoformat()
W = OUT / "lg"; IMG = OUT / "img" / "lg"
wa_link = lambda t="Hola, necesito servicio técnico LG en Bucaramanga": "https://wa.me/%s?text=%s" % (WA, __import__("urllib.parse").parse.quote(t))
BASE = (W / "quienes-somos" / "index.html").read_text(encoding="utf-8")

def dim(n):
    w, h = Image.open(IMG / f"{n}.webp").size
    return w, h

def img(n, alt, lazy=True, st="aspect-ratio:auto"):
    w, h = dim(n)
    return f'<img src="/img/lg/{n}.webp" alt="{esc(alt)}" width="{w}" height="{h}" {"loading=\"lazy\" " if lazy else "fetchpriority=\"high\" "}decoding="async" style="{st}">'

# ---------------------------------------------------------------- imágenes
HALT = {"tecnico-lg-domicilio": "Técnico LG saludando a una clienta en la puerta de su casa en Bucaramanga",
        "tecnico-lg-explicando-diagnostico-nevera-cliente": "Técnico LG explicando el diagnóstico de una nevera a la clienta en Bucaramanga",
        "tecnico-lg-reparando-lavadora-cliente-hogar": "Técnico LG reparando una lavadora en la cocina de un hogar de Bucaramanga",
        "tecnico-lg-reparando-lavadora-dos-tecnicos": "Dos técnicos LG reparando una lavadora en Bucaramanga",
        "tecnico-lg-sonriendo-tableta-oficina": "Técnico LG con su tablet, listo para una visita a domicilio en Bucaramanga",
        "tecnico-lg-recepcion-1": "Técnico LG con su maleta de herramientas frente al mostrador de atención en Bucaramanga",
        "recepcion-lg-tecnico-asesora-mostrador-oficina": "Técnico LG coordinando una visita con la asesora de atención en Bucaramanga",
        "asesora-lg-atencion-cliente": "Asesora de atención al cliente LG tomando una solicitud de servicio en Bucaramanga",
        "asesora-lg-escritorio-oficina-sonriendo": "Asesora LG en la oficina de atención del servicio técnico en Bucaramanga",
        "asesora-lg-telefono": "Asesora LG atendiendo por teléfono una solicitud de servicio en Bucaramanga"}
heros_rot = ["tecnico-lg-domicilio", "tecnico-lg-sonriendo-tableta-oficina", "tecnico-lg-recepcion-1", "asesora-lg-atencion-cliente", "recepcion-lg-tecnico-asesora-mostrador-oficina", "asesora-lg-telefono", "asesora-lg-escritorio-oficina-sonriendo"]

# ---------------------------------------------------------------- equipos
EQ = {
 "gen": dict(n="equipo", pl="equipos", pg="reparacion-a-domicilio", prod="producto-nevera-lg-french-door-negra", prod_alt="Nevera LG", hero="tecnico-lg-domicilio",
   checks=["Qué equipo LG es, qué hace y qué deja de hacer", "Si aparece un código o una luz de falla en el panel", "Desde cuándo falla y si pasó algo antes, como un apagón o un traslado",
           "El estado de la conexión eléctrica, el agua o el drenaje, según el equipo", "Las piezas que pueden estar desgastadas y la mejor forma de repararlas"]),
 "nev": dict(n="nevera", pl="neveras", pg="reparacion-neveras", prod="producto-nevera-lg-french-door-negra", prod_alt="Nevera LG", hero="tecnico-lg-explicando-diagnostico-nevera-cliente",
   checks=["La placa inverter y el compresor: si arranca, si se detiene o si trabaja sin parar", "El ventilador del evaporador y la formación de escarcha en el congelador",
           "Los empaques de las puertas: que sellen bien y no dejen entrar aire caliente", "Los sensores de temperatura y el sistema de descongelación",
           "El dispensador de agua y hielo, las mangueras y el filtro en los modelos que lo traen"]),
 "lav": dict(n="lavadora", pl="lavadoras", pg="reparacion-lavadoras", prod="producto-lavadora-lg-carga-frontal-gris", prod_alt="Lavadora LG", hero="tecnico-lg-reparando-lavadora-cliente-hogar",
   checks=["El desagüe: manguera, filtro y bomba", "La entrada de agua: válvula y mallas de las mangueras", "El seguro de la puerta o de la tapa",
           "El motor y el tambor, y el sensor del motor", "La tarjeta de control, el sensor de nivel y los amortiguadores si hay ruido"]),
 "sec": dict(n="secadora", pl="secadoras", pg="reparacion-secadoras", prod="producto-secadora-lg-blanca-carga-frontal", prod_alt="Secadora LG", hero="tecnico-lg-sonriendo-tableta-oficina",
   checks=["El filtro de pelusa y el ducto de salida del aire", "La resistencia o el sistema de calentamiento, según el modelo", "El fusible térmico y los sensores de temperatura",
           "El motor, los rodillos y la correa del tambor", "El condensador y el depósito de agua en los modelos que lo traen"]),
 "lvv": dict(n="lavavajillas", pl="lavavajillas", pg="reparacion-lavavajillas", prod="producto-lavavajillas-lg", prod_alt="Lavavajillas LG", hero="tecnico-lg-domicilio",
   checks=["Los filtros y los brazos aspersores", "La bomba de desagüe y la manguera", "La válvula de entrada de agua y el flotador",
           "La resistencia y la bomba de circulación", "El empaque de la puerta y el dosificador de detergente"]),
 "air": dict(n="aire acondicionado", pl="aires acondicionados", pg="reparacion-aires-acondicionados", prod="producto-aire-lg-dual-inverter", prod_alt="Aire acondicionado LG", hero="tecnico-lg-recepcion-1",
   checks=["Los filtros y el serpentín de la unidad interior", "El drenaje de condensados y la bandeja", "La carga de gas y la presión del sistema",
           "Los sensores de temperatura y el cable de comunicación entre unidades", "La placa de la unidad exterior y el ventilador"]),
 "cen": dict(n="centro de lavado", pl="centros de lavado", pg="reparacion-centros-de-lavado", prod="producto-centro-lavado-lg-washtower", prod_alt="Centro de lavado LG", hero="tecnico-lg-reparando-lavadora-dos-tecnicos",
   checks=["La comunicación entre la lavadora y la secadora de la columna", "El panel de control compartido y sus conectores", "El drenaje y la entrada de agua de la unidad inferior",
           "El filtro de pelusa y el ducto de la unidad superior", "La tarjeta principal y los sensores de cada unidad"]),
}
ZONAS = [("cabecera-del-llano", "Cabecera del Llano"), ("sotomayor", "Sotomayor"), ("la-concordia", "La Concordia"), ("provenza", "Provenza"),
         ("san-francisco", "San Francisco"), ("centro-de-bucaramanga", "Centro de Bucaramanga"), ("canaveral", "Cañaveral"), ("floridablanca", "Floridablanca"),
         ("giron", "Girón"), ("piedecuesta", "Piedecuesta"), ("real-de-minas", "Real de Minas"), ("mutis", "Mutis")]
GEN_FAQ = [("¿Hacen la visita en mi casa en Bucaramanga?", "Sí. El técnico va a tu casa o apartamento en Bucaramanga, Floridablanca, Girón y Piedecuesta. Escríbenos por WhatsApp con tu barrio y el equipo, y coordinamos el día y la franja."),
           ("¿Cuánto cuesta la reparación?", "Depende de la falla y de los repuestos. El técnico revisa el equipo y te confirma el valor por escrito antes de reparar; si no lo aceptas, no se hace la reparación.")]
TIPS = {"nev": ["Verifica que el enchufe y el automático tengan energía.", "No llenes la nevera de más: el aire necesita circular.", "Anota el código o la luz que muestra el panel."],
        "lav": ["Confirma que la llave de agua esté abierta y que la puerta cierre bien.", "No fuerces la puerta ni la tapa si el equipo tiene agua adentro.", "Anota el código que aparece en la pantalla."],
        "sec": ["Limpia el filtro de pelusa antes de cada carga.", "Verifica que el ducto de salida no esté doblado ni tapado.", "No sobrecargues el tambor."],
        "lvv": ["Retira los residuos grandes del filtro del fondo.", "Verifica que la manguera de desagüe no esté doblada.", "Usa detergente para lavavajillas y no jabón común."],
        "air": ["Apaga el aire antes de limpiar cualquier parte.", "Revisa que el filtro no esté lleno de polvo.", "Anota el código que muestra la unidad interior."],
        "cen": ["Anota qué unidad falla y cuál sigue funcionando.", "Apaga y desconecta la columna unos minutos antes de reiniciarla.", "Anota el código que aparece en el panel."],
        "gen": ["Ten a mano el modelo, que está en la etiqueta del equipo.", "Anota el código o la luz que muestra el equipo.", "Libera el espacio alrededor para que el técnico pueda trabajar."]}

# ---------------------------------------------------------------- páginas de búsqueda
# slug: (eq, h1, lead, respuesta, [checks extra], [tips], [faqs])
P = {}
def add(slug, eq, h1, lead, resp, checks=None, tips=None, faqs=None):
    P[slug] = dict(eq=eq, h1=h1, lead=lead, resp=resp, checks=checks or [], tips=tips or TIPS[eq], faqs=faqs or [])

# --- servicio y contacto
add("servicio-tecnico-lg-bucaramanga", "gen", "Servicio técnico LG en Bucaramanga", "Reparamos a domicilio neveras, lavadoras, secadoras, aires acondicionados, centros de lavado y lavavajillas LG en Bucaramanga y su área metropolitana.",
    "Sí. Escríbenos por WhatsApp con el equipo, la falla y tu barrio. Coordinamos la visita, el técnico revisa el equipo en tu casa y te confirma el valor por escrito antes de reparar.",
    faqs=[("¿Qué equipos LG atienden?", "Neveras, lavadoras, secadoras, centros de lavado, aires acondicionados y lavavajillas.")])
add("tecnico-lg-bucaramanga", "gen", "Técnico LG en Bucaramanga", "Un técnico para tus equipos LG, que llega a tu casa, revisa el equipo contigo presente y te explica la falla antes de reparar.",
    "Pide el técnico por WhatsApp con el equipo, la falla y tu barrio. La visita se coordina según tu horario y el técnico te da el valor por escrito antes de empezar.")
add("tecnico-lg-a-domicilio-bucaramanga", "gen", "Técnico LG a domicilio en Bucaramanga", "No tienes que llevar el equipo a ningún lado: el técnico LG va a tu casa o apartamento en Bucaramanga.",
    "El técnico llega con sus herramientas, revisa el equipo en el lugar donde está instalado, te explica qué encontró y te confirma el valor antes de reparar.",
    faqs=[("¿Tengo que llevar mi equipo a un taller?", "No. La revisión y la mayoría de las reparaciones se hacen en tu casa. Si una pieza o el equipo requiere más trabajo, te lo explicamos antes.")])
add("servicio-tecnico-lg-cerca-de-mi", "gen", "Servicio técnico LG cerca de mí en Bucaramanga", "Atendemos a domicilio en los barrios de Bucaramanga, Floridablanca, Girón y Piedecuesta. Dinos dónde estás y coordinamos la visita.",
    "Atendemos en toda el área metropolitana de Bucaramanga. Escríbenos tu barrio por WhatsApp y te confirmamos la visita en tu zona.")
add("servicio-tecnico-lg-urgente-bucaramanga", "gen", "Servicio técnico LG urgente en Bucaramanga", "Si tu equipo LG falla y lo necesitas pronto, escríbenos por WhatsApp y coordinamos la primera visita disponible.",
    "Cuéntanos qué pasa por WhatsApp y coordinamos la visita lo antes posible, según la agenda del día. Si notas olor a quemado, chispas o agua cerca de tomas eléctricas, desconecta el equipo.",
    tips=["Si hay olor a quemado, chispas o humo, desconecta el equipo y no lo vuelvas a encender.", "Si hay agua cerca de enchufes, cierra la llave y no toques el tomacorriente mojado.", "Ten a mano el modelo y el código que muestra el equipo."])
add("telefono-servicio-tecnico-lg-bucaramanga", "gen", "Teléfono del servicio técnico LG en Bucaramanga", f"Llama o escribe por WhatsApp al {TEL_VIS} para pedir tu visita de servicio técnico LG a domicilio en Bucaramanga.",
    f"Puedes llamar o escribir por WhatsApp al {TEL_VIS}. Con el equipo, la falla y tu barrio coordinamos la visita.")
add("whatsapp-servicio-tecnico-lg-bucaramanga", "gen", "WhatsApp del servicio técnico LG en Bucaramanga", f"Escribe por WhatsApp al {TEL_VIS} con una foto de la etiqueta del equipo y cuéntanos qué falla.",
    f"Escríbenos al {TEL_VIS} y envía el equipo, la falla, una foto de la etiqueta del modelo y tu barrio. Con eso coordinamos la visita más rápido.")
add("centro-de-servicio-lg-bucaramanga", "gen", "Centro de servicio LG en Bucaramanga: atención en tu casa", "En vez de llevar tu equipo a un centro, el técnico LG va a tu casa en Bucaramanga, Floridablanca, Girón y Piedecuesta.",
    "Aquí el servicio es a domicilio: el técnico revisa el equipo donde está instalado. Si tu equipo está en garantía de fábrica, consulta primero las condiciones del fabricante o de la tienda.")

# --- reparación por equipo
add("reparacion-nevera-lg-bucaramanga", "nev", "Reparación de nevera LG en Bucaramanga", "Diagnóstico y reparación a domicilio de neveras LG: no enfría, hace ruido, gotea, no despacha agua o muestra un código.",
    "Sí, reparamos neveras LG en tu casa en Bucaramanga. El técnico revisa compresor, placa, ventilador y sellado, te explica la causa y te da el valor por escrito antes de reparar.")
add("reparacion-lavadora-lg-bucaramanga", "lav", "Reparación de lavadora LG en Bucaramanga", "Reparación a domicilio de lavadoras LG de carga frontal y superior: no desagua, no centrifuga, hace ruido o muestra un código de error.",
    "Sí, reparamos lavadoras LG en tu casa. El técnico lee el código, revisa desagüe, entrada de agua, puerta y motor, y te confirma el valor antes de reparar.")
add("reparacion-secadora-lg-bucaramanga", "sec", "Reparación de secadora LG en Bucaramanga", "Reparación a domicilio de secadoras LG: no seca, no calienta, no enciende o hace ruido.",
    "Sí, reparamos secadoras LG en tu casa. El técnico revisa filtro, ducto, calentamiento y sensores, y te confirma el valor por escrito antes de reparar.")
add("reparacion-lavavajillas-lg-bucaramanga", "lvv", "Reparación de lavavajillas LG en Bucaramanga", "Reparación a domicilio de lavavajillas LG: no drena, no lava bien, gotea o no enciende.",
    "Sí, reparamos lavavajillas LG en tu casa. El técnico revisa filtro, bomba, entrada de agua y empaque, y te da el valor por escrito antes de reparar.")
add("reparacion-aire-acondicionado-lg-bucaramanga", "air", "Reparación de aire acondicionado LG en Bucaramanga", "Reparación y revisión a domicilio de aires acondicionados LG: no enfría, gotea agua o muestra un código en la unidad interior.",
    "Sí, revisamos y reparamos aires acondicionados LG en tu casa u oficina. El técnico revisa filtros, drenaje, gas y sensores, y te confirma el valor antes de reparar.")
add("reparacion-centro-de-lavado-lg-bucaramanga", "cen", "Reparación de centro de lavado LG en Bucaramanga", "Reparación a domicilio de centros de lavado LG, la columna que une lavadora y secadora.",
    "Sí, reparamos centros de lavado LG en tu casa. El técnico revisa la comunicación entre las dos unidades y el panel, y te da el valor por escrito antes de reparar.")

# --- nevera
add("nevera-lg-no-enfria-bucaramanga", "nev", "Nevera LG no enfría en Bucaramanga", "Si tu nevera LG dejó de enfriar, la causa puede estar en el compresor, la placa inverter, el ventilador o el sellado de las puertas.",
    "Es una falla frecuente con varias causas posibles. Revisa que el equipo tenga energía y que las puertas cierren bien; si sigue igual, un técnico debe medir compresor, placa y ventilador.",
    ["La salida de la placa inverter hacia el compresor", "El ventilador del evaporador y el hielo acumulado en el ducto"], faqs=[("¿Por qué mi nevera LG no enfría pero hace ruido?", "Puede estar trabajando el ventilador sin que el compresor arranque, o haber hielo tapando el flujo de aire. Se confirma midiendo.")])
add("nevera-lg-hace-ruido-bucaramanga", "nev", "Nevera LG hace ruido en Bucaramanga", "Un zumbido que sube y baja, un golpeteo o un chirrido en una nevera LG suele venir del ventilador, del hielo en el ducto o del compresor.",
    "Un zumbido que cambia de intensidad suele ser el ventilador del evaporador o hielo acumulado. Si el ruido es fuerte y constante, conviene que un técnico revise el compresor.",
    ["El ventilador del evaporador y su sujeción", "La resistencia de deshielo y el ducto"], faqs=[("¿El zumbido de la nevera LG es normal?", "Un sonido suave al arrancar el compresor es normal. Uno que sube y baja, o que es fuerte, merece revisión.")])
add("nevera-lg-gotea-agua-bucaramanga", "nev", "Nevera LG gotea agua en Bucaramanga", "El agua dentro de la nevera o debajo de ella casi siempre viene de un drenaje tapado o congelado, o de una manguera del dispensador.",
    "Normalmente es un drenaje del evaporador congelado o tapado. Se descongela y se revisa la resistencia; si el agua sale por el dispensador, se revisa la manguera y el filtro.",
    ["El drenaje del evaporador y la resistencia que lo descongela", "La manguera y el filtro de agua, si tiene dispensador"])
add("nevera-lg-dispensador-de-agua-no-funciona-bucaramanga", "nev", "Dispensador de agua de nevera LG no funciona en Bucaramanga", "Si el dispensador no despacha, revisa primero el filtro y la presión del agua: son las causas más comunes.",
    "Las causas habituales son el filtro tapado o vencido, la electroválvula o una línea de agua congelada. El técnico revisa filtro, presión y electroválvula.",
    ["El filtro de agua y su fecha de cambio", "La electroválvula y la línea de agua"], faqs=[("¿Cada cuánto se cambia el filtro de agua?", "Revisa el manual de tu modelo; lo habitual es cada seis meses o cuando el equipo lo indique.")])
add("nevera-lg-error-er-ff-bucaramanga", "nev", "Nevera LG muestra Er FF o Er dF en Bucaramanga", "Los códigos Er FF y Er dF apuntan a una falla del ventilador del congelador o del ciclo de deshielo.",
    "Er FF suele indicar una falla en el ventilador del congelador y Er dF una falla en el ciclo de deshielo. El técnico prueba el ventilador y el sensor de deshielo y, si se repite, revisa la placa.",
    ["El ventilador del congelador", "El sensor y la resistencia de deshielo"])
add("nevera-lg-no-hace-hielo-bucaramanga", "nev", "Nevera LG no hace hielo en Bucaramanga", "Si el hielo no sale, el problema puede estar en la entrada de agua, el filtro, la fábrica de hielo o la temperatura del congelador.",
    "Revisa que el congelador esté bien frío y que el filtro no esté tapado. Si sigue sin hacer hielo, el técnico revisa la entrada de agua, la fábrica de hielo y los sensores.",
    ["La entrada de agua y el filtro", "La fábrica de hielo y su motor"])
add("nevera-lg-no-enciende-bucaramanga", "nev", "Nevera LG no enciende en Bucaramanga", "Una nevera LG sin luz ni sonido puede tener un problema de energía, de la placa o del control.",
    "Primero confirma que el tomacorriente tenga energía y que el automático no se haya disparado. Si hay energía y la nevera sigue apagada, un técnico debe revisar placa y fuente.",
    ["La alimentación y la fuente de la placa", "El panel de control y los fusibles"])

# --- lavadora
def _err(slug, cod, h1, lead, resp, checks, faq):
    add(slug, "lav", h1, lead, resp, checks, faqs=[faq])
_err("lavadora-lg-error-oe-bucaramanga", "OE", "Lavadora LG muestra OE en Bucaramanga", "OE significa que la lavadora no logra drenar: casi siempre es el filtro de la bomba tapado, una manguera doblada o la bomba bloqueada.",
     "OE indica un problema de drenaje. Revisa que la manguera no esté doblada; si sigue, se limpia el filtro de la bomba y se mide la bomba.", ["El filtro de la bomba de drenaje", "La bomba de desagüe y la manguera"],
     ("¿Qué hago si mi lavadora LG muestra OE?", "Apaga, desconecta y deja que baje el agua. Revisa la manguera. Si no hay nada, hay que limpiar el filtro de la bomba o llamar al técnico."))
_err("lavadora-lg-error-ie-bucaramanga", "IE", "Lavadora LG muestra IE en Bucaramanga", "IE indica que el agua no entra bien: llave cerrada, mallas de la entrada sucias o una válvula con problema.",
     "Revisa primero que la llave del agua esté abierta y que haya presión. Si sigue, se limpian las mallas de las mangueras y se prueba la válvula de entrada.", ["Las mallas de entrada de las mangueras", "La válvula de entrada de agua"],
     ("¿Por qué mi lavadora LG muestra IE?", "Porque detecta que no entra agua, o que entra muy lento. Casi siempre es la llave, las mallas o la válvula."))
_err("lavadora-lg-error-ue-bucaramanga", "UE", "Lavadora LG muestra UE en Bucaramanga", "UE aparece cuando la carga está desbalanceada y la lavadora no puede centrifugar bien.",
     "Detén el ciclo, redistribuye la ropa y reinicia. Si se repite con poca carga, se revisa el nivel de la lavadora y los amortiguadores.", ["El nivel de la lavadora y sus patas", "Los amortiguadores y el tambor"],
     ("¿Qué hago si sale UE?", "Abre la puerta cuando sea seguro, reparte la ropa y vuelve a centrifugar. Evita lavar una sola prenda pesada."))
_err("lavadora-lg-error-de-bucaramanga", "dE", "Lavadora LG muestra dE en Bucaramanga", "dE significa que la lavadora no detecta la puerta bien cerrada: puede ser la puerta, el cierre o el interruptor.",
     "Cierra la puerta con firmeza y revisa que no quede ropa atrapada. Si sigue, el técnico prueba el interruptor y la cerradura de la puerta.", ["El interruptor y la cerradura de la puerta", "El empaque y la bisagra"],
     ("¿Por qué mi lavadora LG muestra dE?", "Porque el sensor no confirma que la puerta esté cerrada. Puede ser un cierre gastado o un interruptor dañado."))
_err("lavadora-lg-error-le-bucaramanga", "LE", "Lavadora LG muestra LE en Bucaramanga", "LE apunta al motor: puede estar bloqueado o sobrecargado. PE se relaciona con el sensor del nivel de agua.",
     "Reduce la carga y reinicia. Si LE vuelve a aparecer, el técnico mide el motor, el sensor del motor y, si el código es PE, la manguera del presostato.", ["El motor y su sensor", "La manguera y el sensor de nivel de agua"],
     ("¿LE es una falla grave?", "No siempre: a veces es sobrecarga. Si se repite con poca carga, hay que revisar el motor."))
add("lavadora-lg-no-centrifuga-bucaramanga", "lav", "Lavadora LG no centrifuga en Bucaramanga", "Si la ropa sale empapada, la lavadora puede no estar drenando, tener la carga desbalanceada o una falla en el motor o la puerta.",
    "Revisa que haya drenado el agua y que la carga esté repartida. Si no centrifuga ni así, el técnico revisa bomba, seguro de la puerta y motor.", ["El desagüe y la bomba", "El motor y el sensor del tambor"])
add("lavadora-lg-no-desagua-bucaramanga", "lav", "Lavadora LG no desagua en Bucaramanga", "El agua se queda en el tambor cuando el filtro de la bomba está tapado, la manguera doblada o la bomba bloqueada.",
    "Casi siempre es el filtro de la bomba o una manguera obstruida. El técnico limpia el filtro, revisa la manguera y mide la bomba.", ["El filtro de la bomba", "La manguera y la bomba de desagüe"])
add("lavadora-lg-hace-ruido-bucaramanga", "lav", "Lavadora LG hace ruido en Bucaramanga", "Los golpes o el ruido fuerte al centrifugar suelen venir de rodamientos, amortiguadores o un objeto en el tambor.",
    "Antes de llamar, revisa que no haya monedas u objetos en el tambor y que la lavadora esté nivelada. Si el ruido sigue, el técnico revisa rodamientos y amortiguadores.", ["Los rodamientos y los amortiguadores", "El nivel del equipo y el tambor"])
add("lavadora-lg-no-enciende-bucaramanga", "lav", "Lavadora LG no enciende en Bucaramanga", "Una lavadora LG sin respuesta puede tener un problema de energía, de la puerta o de la tarjeta de control.",
    "Confirma que el tomacorriente tenga energía y que la puerta esté bien cerrada. Si sigue sin encender, el técnico revisa la fuente y la tarjeta de control.", ["La alimentación y la tarjeta de control", "El seguro de la puerta"])
add("lavadora-lg-huele-mal-bucaramanga", "lav", "Lavadora LG huele mal en Bucaramanga", "El mal olor suele venir de residuos y humedad en el empaque, el cajón del detergente o el filtro.",
    "Limpia el empaque de la puerta, deja la puerta entreabierta después de lavar y revisa el filtro de la bomba. Si el olor sigue, el técnico revisa el drenaje.", ["El empaque de la puerta y el cajón del detergente", "El filtro de la bomba"],
    tips=["Deja la puerta o la tapa entreabierta después de cada lavado.", "Limpia el empaque con un paño y no dejes ropa mojada dentro.", "Usa la cantidad de detergente que indica el fabricante."])

# --- secadora
add("secadora-lg-no-seca-bien-bucaramanga", "sec", "Secadora LG no seca bien en Bucaramanga", "Si la ropa sale húmeda, lo más común es un filtro o un ducto obstruido, o un problema de calentamiento.",
    "Limpia el filtro de pelusa y revisa que el ducto no esté tapado o doblado. Si sigue igual, el técnico revisa la resistencia y los sensores.", ["El filtro, el ducto y el condensador", "El sistema de calentamiento y los sensores"])
add("secadora-lg-no-enciende-bucaramanga", "sec", "Secadora LG no enciende en Bucaramanga", "Una secadora sin respuesta puede tener un problema de alimentación, de la puerta o del fusible térmico.",
    "Confirma que el tomacorriente tenga energía y que la puerta cierre. Si no enciende, el técnico prueba el fusible térmico y la placa.", ["El fusible térmico y la alimentación", "La puerta y la placa de control"])
add("secadora-lg-tarda-en-secar-bucaramanga", "sec", "Secadora LG tarda mucho en secar en Bucaramanga", "Los ciclos largos casi siempre vienen de pelusa acumulada o de un ducto que no deja salir el aire.",
    "Limpia el filtro de pelusa en cada carga y revisa el ducto. Si los ciclos siguen largos, el técnico revisa el flujo de aire y el calentamiento.", ["El filtro y el ducto de salida", "El flujo de aire y el calentamiento"])
add("secadora-lg-hace-ruido-bucaramanga", "sec", "Secadora LG hace ruido en Bucaramanga", "Un golpeteo o chirrido en la secadora puede venir de los rodillos, la correa o un objeto dentro del tambor.",
    "Revisa que no haya objetos dentro del tambor. Si el ruido sigue, el técnico revisa rodillos, correa y motor.", ["Los rodillos y la correa del tambor", "El motor y el soporte del tambor"])

# --- aire acondicionado
add("aire-acondicionado-lg-no-enfria-bucaramanga", "air", "Aire acondicionado LG no enfría en Bucaramanga", "Si el aire no enfría, puede ser un filtro sucio, poco gas o un problema del serpentín o de la placa.",
    "Limpia los filtros y revisa que el equipo esté en modo frío. Si sigue sin enfriar, el técnico mide presión y temperatura de salida.", ["La carga de gas y la presión", "El serpentín y los filtros"])
add("aire-acondicionado-lg-gotea-agua-bucaramanga", "air", "Aire acondicionado LG gotea agua en Bucaramanga", "El goteo de la unidad interior casi siempre viene de un drenaje tapado o mal inclinado.",
    "El técnico destapa el drenaje, revisa la inclinación de la unidad y la bandeja, y comprueba que el filtro no esté tapado.", ["El drenaje y la bandeja", "La inclinación de la unidad interior"])
add("aire-acondicionado-lg-muestra-codigo-bucaramanga", "air", "Aire acondicionado LG muestra un código en Bucaramanga", "Un código en la unidad interior suele indicar un problema de comunicación o de sensor.",
    "Anota el código y apaga el equipo unos minutos. Si vuelve a aparecer, el técnico revisa el cable de comunicación entre unidades y los sensores.", ["El cable entre unidades", "Los sensores de temperatura"])

# --- lavavajillas
add("lavavajillas-lg-no-drena-bucaramanga", "lvv", "Lavavajillas LG no drena en Bucaramanga", "Si queda agua en el fondo, revisa el filtro y la manguera: son las causas más comunes.",
    "Limpia el filtro del fondo y revisa la manguera de desagüe. Si sigue con agua, el técnico mide la bomba de drenaje.", ["El filtro y la bomba de drenaje", "La manguera de desagüe"])
add("lavavajillas-lg-no-lava-bien-bucaramanga", "lvv", "Lavavajillas LG no lava bien en Bucaramanga", "Los platos salen sucios cuando los brazos aspersores o el filtro están tapados, o falta presión de agua.",
    "Limpia filtros y brazos aspersores y usa detergente para lavavajillas. Si sigue, el técnico revisa la bomba de circulación y la entrada de agua.", ["Los brazos aspersores y los filtros", "La bomba de circulación y la entrada de agua"])
add("lavavajillas-lg-gotea-bucaramanga", "lvv", "Lavavajillas LG gotea en Bucaramanga", "El agua en el piso suele venir del empaque de la puerta, una manguera floja o un exceso de jabón.",
    "Revisa que la puerta cierre bien y que no uses demasiado jabón. Si gotea, el técnico revisa el empaque y las conexiones.", ["El empaque de la puerta", "Las mangueras y las conexiones"])

# --- centro de lavado y mantenimiento
add("centro-de-lavado-lg-una-unidad-no-funciona-bucaramanga", "cen", "Centro de lavado LG: una unidad funciona y la otra no", "En un WashTower, una falla de comunicación puede apagar una de las dos unidades aunque la otra esté bien.",
    "Apaga y desconecta la columna unos minutos y vuelve a encenderla. Si una unidad sigue sin responder, el técnico prueba el cableado y la placa principal.", ["El cableado entre las dos unidades", "La placa principal y el panel central"])
add("mantenimiento-nevera-lg-bucaramanga", "nev", "Mantenimiento de nevera LG en Bucaramanga", "Una revisión preventiva ayuda a que la nevera enfríe mejor y gaste menos energía.",
    "El mantenimiento incluye limpiar el condensador, revisar empaques y drenaje y comprobar el funcionamiento. Se recomienda hacerlo una vez al año.", ["La limpieza del condensador", "Los empaques y el drenaje"])
add("mantenimiento-lavadora-lg-bucaramanga", "lav", "Mantenimiento de lavadora LG en Bucaramanga", "Limpiar filtros y revisar mangueras evita fallas y malos olores.",
    "El mantenimiento incluye limpiar el filtro de la bomba, el cajón del detergente y el empaque, y revisar las mangueras y el nivel.", ["El filtro de la bomba y el cajón del detergente", "Las mangueras y el nivel del equipo"])
# --- tanda 2: más búsquedas locales (textos generales; sin precios, horarios ni cifras)
add("mejor-servicio-tecnico-lg-bucaramanga", "gen", "Mejor servicio técnico LG en Bucaramanga: cómo elegir", "Cómo saber si un servicio técnico es confiable: diagnóstico antes de reparar, valor por escrito y visita en tu casa.",
    "Un buen servicio técnico revisa el equipo contigo presente, te explica la falla, te da el valor por escrito antes de empezar y solo repara si tú lo apruebas. Así trabajamos en Bucaramanga.",
    tips=["Pide que te expliquen la falla antes de reparar.", "Exige el valor por escrito antes de aprobar.", "Pregunta si la reparación tiene garantía y qué cubre."])
add("tecnico-nevera-lg-bucaramanga", "nev", "Técnico de neveras LG en Bucaramanga", "Un técnico para tu nevera LG, que va a tu casa, revisa el equipo y te explica la falla antes de reparar.",
    "Escríbenos por WhatsApp con el modelo, la falla y tu barrio. El técnico revisa la nevera en tu casa y te confirma el valor por escrito antes de reparar.")
add("tecnico-lavadora-lg-bucaramanga", "lav", "Técnico de lavadoras LG en Bucaramanga", "Un técnico para tu lavadora LG de carga frontal o superior, a domicilio en Bucaramanga.",
    "Cuéntanos el código o la falla por WhatsApp. El técnico revisa desagüe, entrada de agua, puerta y motor, y te da el valor por escrito antes de reparar.")
add("tecnico-secadora-lg-bucaramanga", "sec", "Técnico de secadoras LG en Bucaramanga", "Un técnico para tu secadora LG, a domicilio en Bucaramanga y su área metropolitana.",
    "Escríbenos con la falla y tu barrio. El técnico revisa filtro, ducto, calentamiento y sensores en tu casa y te confirma el valor antes de reparar.")
add("tecnico-aire-acondicionado-lg-bucaramanga", "air", "Técnico de aires acondicionados LG en Bucaramanga", "Un técnico para revisar y reparar tu aire acondicionado LG, a domicilio en Bucaramanga.",
    "Cuéntanos qué hace el aire o qué código muestra. El técnico revisa filtros, drenaje, sensores y presión, y te da el valor por escrito antes de reparar.")
add("tecnico-lavavajillas-lg-bucaramanga", "lvv", "Técnico de lavavajillas LG en Bucaramanga", "Un técnico para tu lavavajillas LG, a domicilio en Bucaramanga.",
    "Escríbenos con la falla y tu barrio. El técnico revisa filtro, bomba, entrada de agua y empaque, y te confirma el valor antes de reparar.")
add("diagnostico-nevera-lg-bucaramanga", "nev", "Diagnóstico de nevera LG en Bucaramanga", "Antes de cambiar piezas, el técnico revisa la nevera y te explica qué falla y por qué.",
    "El diagnóstico revisa enfriamiento, ventilador, sellado de puertas, deshielo y la placa. Con eso te explicamos la causa y te damos el valor por escrito antes de reparar.", ["El sellado de las puertas", "El ventilador y el deshielo"])
add("cuanto-cuesta-reparar-nevera-lg-bucaramanga", "nev", "¿Cuánto cuesta reparar una nevera LG en Bucaramanga?", "El valor depende de la falla, de la pieza y de si el equipo tiene arreglo. Te lo confirmamos por escrito antes de empezar.",
    "No hay un valor único: depende de qué falla, de la pieza que se cambie y del modelo. Por eso primero se revisa la nevera y, antes de reparar, recibes el valor por escrito para aprobarlo o no.",
    tips=["El valor depende de la falla y de la pieza.", "Pide siempre el valor por escrito antes de aprobar.", "Ten a mano el modelo y lo que hace la nevera."])
add("cuanto-cuesta-reparar-lavadora-lg-bucaramanga", "lav", "¿Cuánto cuesta reparar una lavadora LG en Bucaramanga?", "El valor depende del código, de la pieza y del modelo. Se confirma por escrito antes de reparar.",
    "Depende de la falla: no es lo mismo limpiar un filtro que cambiar una bomba o una placa. El técnico revisa y te da el valor por escrito antes de empezar.",
    tips=["Anota el código que muestra la lavadora.", "Pide el valor por escrito antes de aprobar.", "Ten a mano el modelo de la etiqueta."])
add("garantia-reparacion-lg-bucaramanga", "gen", "Garantía de reparación de equipos LG en Bucaramanga", "Qué es la garantía de una reparación a domicilio y cómo se diferencia de la garantía de fábrica de tu equipo.",
    "La garantía de la reparación cubre el trabajo y la pieza cambiada, según se te confirme por escrito. La garantía de fábrica es del fabricante o de la tienda y se consulta con ellos.",
    faqs=[("¿Una reparación a domicilio afecta la garantía de fábrica?", "Consulta primero las condiciones de tu garantía con la marca o la tienda donde compraste el equipo, antes de aprobar una reparación.")])
add("repuestos-lg-bucaramanga", "gen", "Repuestos para equipos LG en Bucaramanga", "Si tu equipo necesita una pieza, el técnico te dice cuál es y te confirma el valor antes de cambiarla.",
    "El técnico identifica la pieza que falla con el modelo de tu equipo. Mándanos una foto de la etiqueta por WhatsApp y así llegamos con el repuesto correcto.",
    tips=["Envía una foto nítida de la etiqueta del modelo.", "Anota el código o el síntoma.", "No compres la pieza sin confirmar que corresponde a tu modelo."])
add("nevera-lg-congela-los-alimentos-bucaramanga", "nev", "Nevera LG congela los alimentos en Bucaramanga", "Si la verdura se congela en la parte de abajo, el termostato, el sensor o el ventilador pueden estar fallando.",
    "Baja el nivel de frío en el panel y revisa que no haya alimentos tapando las salidas de aire. Si sigue, el técnico revisa el sensor de temperatura y el ventilador.", ["El sensor de temperatura", "El ventilador y las salidas de aire"])
add("nevera-lg-forma-escarcha-bucaramanga", "nev", "Nevera LG forma escarcha en Bucaramanga", "La escarcha en el congelador suele venir de un empaque que no sella o de un deshielo que no funciona.",
    "Revisa que las puertas cierren bien y que el empaque no esté roto. Si la escarcha vuelve, el técnico revisa el sistema de deshielo y el drenaje.", ["Los empaques de las puertas", "El sistema de deshielo y el drenaje"])
add("nevera-lg-huele-mal-bucaramanga", "nev", "Nevera LG huele mal en Bucaramanga", "El mal olor viene casi siempre de alimentos, de un drenaje con agua estancada o de falta de limpieza.",
    "Retira los alimentos, limpia las repisas y el drenaje y deja la nevera ventilada. Si el olor sigue, el técnico revisa el drenaje y el filtro de aire, si tu modelo lo trae.", ["El drenaje de agua del fondo", "Los empaques y las repisas"])
add("nevera-lg-prende-y-apaga-bucaramanga", "nev", "Nevera LG prende y apaga todo el tiempo en Bucaramanga", "Si el motor arranca y se detiene seguido, puede ser el relé, el sensor o el compresor.",
    "Anota cada cuánto se apaga y confirma que el enchufe y el automático estén bien. Si se repite, el técnico revisa el relé de arranque, el sensor y el compresor.", ["El relé y el arranque del compresor", "El sensor de temperatura"])
add("nevera-lg-puerta-no-cierra-bien-bucaramanga", "nev", "Nevera LG: la puerta no cierra bien en Bucaramanga", "Una puerta que no sella deja pasar aire caliente y la nevera trabaja de más.",
    "Revisa que no haya objetos trabando la puerta y que la nevera esté nivelada. Si el empaque está roto o la bisagra floja, hay que cambiarlos.", ["El empaque y las bisagras", "El nivel de la nevera"])
add("nevera-lg-luz-no-enciende-bucaramanga", "nev", "Nevera LG: la luz interior no enciende en Bucaramanga", "Puede ser el bombillo, el interruptor de la puerta o la conexión.",
    "Prueba cambiar el bombillo por uno del mismo tipo. Si no enciende, el técnico revisa el interruptor de la puerta y el cableado.", ["El bombillo o el LED", "El interruptor de la puerta"])
add("lavadora-lg-no-llena-de-agua-bucaramanga", "lav", "Lavadora LG no llena de agua en Bucaramanga", "Si la lavadora no toma agua, revisa la llave, las mangueras y las mallas de la entrada.",
    "Abre bien la llave y revisa que las mangueras no estén dobladas. Si sigue sin llenar, se limpian las mallas de entrada y se prueba la válvula.", ["Las mallas y mangueras de entrada", "La válvula de entrada de agua"])
add("lavadora-lg-puerta-no-abre-bucaramanga", "lav", "Lavadora LG: la puerta no abre en Bucaramanga", "La puerta queda bloqueada si hay agua dentro, si el ciclo no ha terminado o si el seguro falla.",
    "Espera a que termine el ciclo y a que el agua baje. Si sigue bloqueada, no fuerces la puerta: el técnico revisa el seguro y el desagüe.", ["El seguro de la puerta", "El desagüe del tambor"])
add("lavadora-lg-vibra-mucho-bucaramanga", "lav", "Lavadora LG vibra o se mueve mucho en Bucaramanga", "La vibración fuerte suele venir de una carga desbalanceada, de un piso desnivelado o de amortiguadores gastados.",
    "Reparte la ropa, evita cargas muy pequeñas con prendas pesadas y revisa que las cuatro patas apoyen. Si sigue, se revisan los amortiguadores.", ["El nivel y las patas", "Los amortiguadores y el tambor"])
add("lavadora-lg-no-lava-bien-bucaramanga", "lav", "Lavadora LG no lava bien en Bucaramanga", "La ropa sale sucia cuando hay exceso de carga, de detergente o poca entrada de agua.",
    "Usa la cantidad de detergente que indica el fabricante y no sobrecargues. Si sigue, se revisa la entrada de agua y se limpia el cajón y el filtro.", ["El cajón del detergente y el filtro", "La entrada de agua"])
add("lavadora-lg-gotea-agua-bucaramanga", "lav", "Lavadora LG gotea agua en Bucaramanga", "El agua en el piso puede venir de una manguera floja, del empaque de la puerta o del cajón del detergente.",
    "Revisa las conexiones de las mangueras y el empaque. Si no ves el origen, el técnico lo busca con la lavadora en funcionamiento.", ["Las mangueras y sus conexiones", "El empaque de la puerta y el cajón"])
_err("lavadora-lg-error-fe-bucaramanga", "FE", "Lavadora LG muestra FE en Bucaramanga", "FE indica exceso de agua en el tambor: puede ser la válvula de entrada o el sensor de nivel.",
     "Apaga la lavadora, cierra la llave y deja que el agua baje. Si FE vuelve a aparecer, el técnico revisa la válvula de entrada y el sensor de nivel.", ["La válvula de entrada de agua", "El sensor de nivel"],
     ("¿Qué significa FE en mi lavadora LG?", "Que detecta más agua de la que debería. Cierra la llave, apaga el equipo y llama al técnico si se repite."))
_err("lavadora-lg-error-pf-bucaramanga", "PF", "Lavadora LG muestra PF en Bucaramanga", "PF significa que hubo un corte de energía durante el ciclo.",
     "Reinicia el ciclo. Si PF aparece sin cortes de luz, el técnico revisa el enchufe, el cable y la placa.", ["El enchufe y el cable de alimentación", "La placa principal"],
     ("¿Por qué sale PF?", "Normalmente es un corte de energía. Si no hubo cortes y sigue apareciendo, conviene revisar la alimentación."))
add("secadora-lg-no-calienta-bucaramanga", "sec", "Secadora LG no calienta en Bucaramanga", "Si da vueltas pero la ropa sale fría, puede fallar la resistencia o el calentamiento, o estar tapado el ducto.",
    "Limpia el filtro de pelusa y revisa que el ducto no esté doblado ni tapado. Si sigue fría, el técnico mide el calentamiento y los sensores.", ["El filtro y el ducto", "El calentamiento y los sensores"])
add("secadora-lg-huele-a-quemado-bucaramanga", "sec", "Secadora LG huele a quemado en Bucaramanga", "El olor a quemado puede ser pelusa acumulada o una pieza recalentada. Por seguridad, apágala.",
    "Apaga y desconecta la secadora, no la uses y espera a que se enfríe. Limpia el filtro; si el olor sigue, no la vuelvas a usar hasta que el técnico la revise.", ["El filtro y el ducto con pelusa", "El motor y el calentamiento"],
    tips=["Desconecta la secadora y no la uses.", "Limpia la pelusa del filtro.", "No la enciendas hasta que la revise el técnico."])
add("secadora-lg-se-apaga-sola-bucaramanga", "sec", "Secadora LG se apaga sola en Bucaramanga", "Se apaga por recalentamiento, un ducto tapado o un sensor que falla.",
    "Limpia filtro y ducto y revisa que no esté sobrecargada. Si se apaga igual, el técnico revisa el termostato y los sensores.", ["El ducto y el filtro", "El termostato y los sensores"])
add("aire-acondicionado-lg-hace-ruido-bucaramanga", "air", "Aire acondicionado LG hace ruido en Bucaramanga", "Un zumbido o golpeteo puede venir de un filtro sucio, de la hélice o de piezas flojas en la unidad exterior.",
    "Limpia los filtros y mira que no haya objetos cerca de la unidad exterior. Si el ruido sigue, el técnico revisa el ventilador y la fijación.", ["El ventilador interior y exterior", "La fijación de las unidades"])
add("aire-acondicionado-lg-huele-mal-bucaramanga", "air", "Aire acondicionado LG huele mal en Bucaramanga", "El mal olor viene de filtros con polvo, humedad en la bandeja o un drenaje que no desagua.",
    "Limpia los filtros y deja el equipo en ventilación un rato después de usarlo. Si el olor vuelve, hace falta una limpieza de serpentín y bandeja.", ["Los filtros y la bandeja", "El drenaje y el serpentín"])
add("aire-acondicionado-lg-no-enciende-bucaramanga", "air", "Aire acondicionado LG no enciende en Bucaramanga", "Revisa pilas del control, energía y el automático antes de llamar al técnico.",
    "Cambia las pilas del control y confirma que el automático esté arriba. Si sigue apagado, el técnico revisa la tarjeta y la alimentación.", ["La alimentación y el automático", "La tarjeta de la unidad interior"])
add("lavavajillas-lg-no-seca-bucaramanga", "lvv", "Lavavajillas LG no seca los platos en Bucaramanga", "Si los platos salen mojados, puede faltar abrillantador o fallar el calentamiento o la ventilación.",
    "Revisa que haya abrillantador y que la puerta cierre bien. Si sigue húmedo, el técnico revisa el calentamiento.", ["El abrillantador y el empaque", "El calentamiento"])
add("lavavajillas-lg-no-enciende-bucaramanga", "lvv", "Lavavajillas LG no enciende en Bucaramanga", "Revisa que la puerta quede bien cerrada y que haya energía antes de llamar al técnico.",
    "Cierra la puerta con firmeza y confirma el enchufe o el automático. Si no responde, el técnico revisa el seguro de la puerta y la placa.", ["El seguro de la puerta", "La placa y la alimentación"])
add("lavavajillas-lg-deja-residuos-blancos-bucaramanga", "lvv", "Lavavajillas LG deja residuos blancos en Bucaramanga", "La capa blanca suele ser dureza del agua, falta de abrillantador o filtro sucio.",
    "Limpia el filtro, usa abrillantador y sal si tu modelo lo pide, y prueba un ciclo de limpieza. Si persiste, se revisan la bomba y los aspersores.", ["El filtro y los aspersores", "El abrillantador"])
add("mantenimiento-secadora-lg-bucaramanga", "sec", "Mantenimiento de secadora LG en Bucaramanga", "Limpiar el filtro y el ducto evita recalentamiento y ciclos largos.",
    "El mantenimiento incluye limpiar filtro y ducto, revisar el calentamiento y los rodillos, y comprobar el funcionamiento.", ["El filtro y el ducto", "Los rodillos y el calentamiento"])
add("mantenimiento-aire-acondicionado-lg-bucaramanga", "air", "Mantenimiento de aire acondicionado LG en Bucaramanga", "La limpieza de filtros, bandeja y drenaje ayuda a enfriar mejor y a evitar goteos y olores.",
    "El mantenimiento incluye limpiar filtros, bandeja, drenaje y serpentín y revisar el funcionamiento. Conviene hacerlo antes de la temporada de más calor.", ["Los filtros y la bandeja", "El drenaje y el serpentín"])

TERM_ORDER = list(P)  # servicio primero, fallas después
LBL = {s: P[s]["h1"].replace(" en Bucaramanga", "").replace(" Bucaramanga", "").lower() + " Bucaramanga" for s in P}
LBL["servicio-tecnico-lg-bucaramanga"] = "servicio técnico LG Bucaramanga"
LBL["tecnico-lg-bucaramanga"] = "técnico LG Bucaramanga"

def exists(*p): return (W.joinpath(*p) / "index.html").exists()
def zonas_eq(eq):
    pg = EQ[eq]["pg"]; out = []
    for z, nom in ZONAS:
        if exists(f"{pg}-{z}"): out.append((f"/lg/{pg}-{z}/", f"{EQ[eq]['pl'].capitalize()} LG en {nom}"))
        elif exists(f"servicio-tecnico-{z}"): out.append((f"/lg/servicio-tecnico-{z}/", f"Servicio técnico LG en {nom}"))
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
    t = t.replace(f"{DOM}/lg/quienes-somos/", url)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    t = t.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
    return t

def write(slug_dir, html_text):
    d = W / slug_dir; d.mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(html_text, encoding="utf-8")

def hero(h1, lead, himg, halt, badge="LG · Bucaramanga"):
    return (f'<section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">{esc(badge)}</span><h1>{esc(h1)}</h1><p>{esc(lead)}</p>'
            f'<p><a class="btn" href="{wa_link()}" target="_blank" rel="noopener">Escribir por WhatsApp</a> <a class="btn o" href="tel:+{WA}">Llamar {TEL_VIS}</a></p></div>'
            f'{img(himg, halt, lazy=False)}</div></section>')

def faq_html(faqs): return "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
def pills(items): return '<div class="pills">' + "".join(f'<a class="pill" href="{h}">{esc(t)}</a>' for h, t in items) + "</div>"
def ld_page(url, title, desc, crumbs, faqs, service=None):
    g = [{"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": title, "description": desc, "inLanguage": "es-CO", "isPartOf": {"@type": "WebSite", "url": DOM + "/"}},
         {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]},
         {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    if service: g.append({"@type": "Service", "name": service, "serviceType": service, "areaServed": [{"@type": "City", "name": c} for c in ("Bucaramanga", "Floridablanca", "Girón", "Piedecuesta")],
                          "url": url, "provider": {"@type": "LocalBusiness", "name": "Servicio técnico LG Bucaramanga", "telephone": "+" + WA, "url": DOM + "/", "areaServed": "Bucaramanga, Santander, Colombia"}})
    return {"@context": "https://schema.org", "@graph": g}

HUB = "/lg/busquedas/"
urls = []; guias_urls = []
for i, slug in enumerate(TERM_ORDER):
    d = P[slug]; e = EQ[d["eq"]]
    himg = e["hero"] if d["eq"] != "gen" else heros_rot[i % len(heros_rot)]
    title = d["h1"] if len(d["h1"]) > 40 else d["h1"] + " | A domicilio"
    if "LG" not in title: title += " | LG"
    title = title[:68]
    desc = mkdesc(d["lead"]); url = f"{DOM}{HUB}{slug}/"
    allchecks = d["checks"] + [c for c in e["checks"] if c not in d["checks"]][: max(0, 5 - len(d["checks"]))]
    faqs = d["faqs"] + GEN_FAQ
    rel = [s for s in TERM_ORDER if s != slug and P[s]["eq"] == d["eq"]][:5]
    if len(rel) < 5: rel += [s for s in TERM_ORDER if s != slug and s not in rel][: 5 - len(rel)]
    himg2 = next(n for n in heros_rot[(i + 2) % len(heros_rot):] + heros_rot if n != himg)
    fig2 = '<figure style="margin:0 0 16px">' + img(himg2, HALT[himg2], st="aspect-ratio:auto;max-height:340px;width:auto;max-width:100%;border-radius:14px;display:block") + "</figure>"
    main = (hero(d["h1"], d["lead"], himg, HALT[himg]) +
            f'<div class="w bc"><a href="/">Servicio técnico LG en Bucaramanga</a> › <a href="{HUB}">Búsquedas</a> › {esc(d["h1"])}</div>'
            f'<section class="s"><div class="w"><h2>Respuesta rápida</h2><p>{esc(d["resp"])}</p>'
            f'<p><a class="btn" href="{wa_link("Hola, necesito: " + d["h1"])}" target="_blank" rel="noopener">Pedir visita por WhatsApp</a></p></div></section>'
            f'<section class="s alt"><div class="w"><h2>Qué revisa el técnico</h2><ul>' + "".join(f"<li>{esc(c)}</li>" for c in allchecks) + "</ul>"
            f'<figure style="margin:16px 0 0">{img(e["prod"], e["prod_alt"] + " en Bucaramanga", st="aspect-ratio:auto;max-height:360px;width:auto;max-width:100%;margin:0 auto;display:block")}</figure></div></section>'
            f'<section class="s"><div class="w"><h2>Qué puedes hacer antes de la visita</h2><ul>' + "".join(f"<li>{esc(t)}</li>" for t in d["tips"]) + "</ul></div></section>"
            f'<section class="s alt"><div class="w"><h2>Cómo pedir la visita en Bucaramanga</h2>{fig2}<ol><li>Escríbenos por WhatsApp al {TEL_VIS} con el equipo, la falla y tu barrio.</li>'
            "<li>Coordinamos el día y la franja que te sirvan en tu zona.</li><li>El técnico revisa el equipo, te explica la falla y te da el valor por escrito antes de reparar.</li></ol></div></section>"
            f'<section class="s"><div class="w"><h2>Zonas donde atendemos {esc(e["pl"])} LG</h2>' + pills(zonas_eq(d["eq"])) + "</div></section>"
            f'<section class="s alt"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(faqs)}</div></section>'
            f'<section class="s"><div class="w"><h2>Más información</h2>' + pills([(f"/lg/{e['pg']}/", f"Reparación de {e['pl']} LG"), ("/lg/codigos-de-error/", "Códigos de error LG"), ("/lg/fallas/", "Fallas frecuentes"),
                                                                                   ("/lg/cuanto-cuesta-la-reparacion/", "Cuánto cuesta la reparación"), ("/lg/garantia/", "Garantía"), ("/lg/galeria/", "Galería de fotos")] + [(f"{HUB}{s}/", LBL[s]) for s in rel]) + "</div></section></main>")
    crumbs = [("Inicio", DOM + "/"), ("Búsquedas", DOM + HUB), (d["h1"], url)]
    write(f"busquedas/{slug}", shell(url, title, desc, main, ld_page(url, title, desc, crumbs, faqs, service=d["h1"]))); urls.append(url)

# ---------------------------------------------------------------- índice de búsquedas
GRUPOS = [("Servicio y contacto", [s for s in P if P[s]["eq"] == "gen"]), ("Reparación por equipo", [s for s in P if s.startswith("reparacion-")]),
          ("Neveras LG", [s for s in P if P[s]["eq"] == "nev" and not s.startswith("reparacion-")]),
          ("Lavadoras LG", [s for s in P if P[s]["eq"] == "lav" and not s.startswith("reparacion-")]),
          ("Secadoras LG", [s for s in P if P[s]["eq"] == "sec" and not s.startswith("reparacion-")]),
          ("Aires acondicionados LG", [s for s in P if P[s]["eq"] == "air" and not s.startswith("reparacion-")]),
          ("Lavavajillas y centros de lavado LG", [s for s in P if P[s]["eq"] in ("lvv", "cen") and not s.startswith("reparacion-")])]
assert sorted(sum((g[1] for g in GRUPOS), [])) == sorted(P), set(P) ^ set(sum((g[1] for g in GRUPOS), []))
url = f"{DOM}{HUB}"; title = "Búsquedas sobre servicio técnico LG en Bucaramanga"
desc = "Encuentra rápido lo que buscas: técnico LG, teléfono, fallas de nevera, lavadora, secadora, aire acondicionado y lavavajillas en Bucaramanga."
main = (hero("Búsquedas sobre servicio técnico LG en Bucaramanga", "Lo que más buscan los clientes en Bucaramanga, ordenado por equipo y falla. Elige tu caso y pide la visita.", "recepcion-lg-tecnico-asesora-mostrador-oficina", HALT["recepcion-lg-tecnico-asesora-mostrador-oficina"]) +
        '<div class="w bc"><a href="/">Servicio técnico LG en Bucaramanga</a> › Búsquedas</div>' +
        "".join(f'<section class="s{" alt" if k % 2 else ""}"><div class="w"><h2>{esc(g)}</h2>' + pills([(f"{HUB}{s}/", P[s]["h1"]) for s in lst]) + "</div></section>" for k, (g, lst) in enumerate(GRUPOS)) +
        f'<section class="s"><div class="w"><h2>Zonas de Bucaramanga y su área metropolitana</h2>' + pills([("/lg/area-metropolitana/", "Área metropolitana de Bucaramanga")] + [(f"/lg/servicio-tecnico-{z}/", f"Servicio técnico LG en {n}") for z, n in ZONAS if exists(f"servicio-tecnico-{z}")]) + "</div></section></main>")
hub_faq = GEN_FAQ + [("¿Cómo elijo mi caso?", "Busca tu equipo y la falla en las listas. Si no la encuentras, escríbenos por WhatsApp y te orientamos.")]
write("busquedas", shell(url, title, desc, main, ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Búsquedas", url)], hub_faq))); urls.append(url)

# ---------------------------------------------------------------- guías (6)
GUIAS = [
 ("guia-como-identificar-el-modelo-de-tu-equipo-lg", "Cómo identificar el modelo de tu equipo LG", "El modelo y el número de serie ayudan al técnico a llegar con la pieza correcta.", "tecnico-lg-sonriendo-tableta-oficina",
  [("Dónde está la etiqueta", ["Nevera: dentro del compartimiento de alimentos, en una pared lateral o junto a los controles, y a veces en la parte trasera.", "Lavadora y secadora de carga frontal: en el borde interno de la puerta o en el marco.", "Lavadora de carga superior: bajo la tapa o en el marco del panel.", "Aire acondicionado: en un costado de la unidad interior o bajo la tapa frontal.", "Lavavajillas: en el borde o el marco interior de la puerta."]),
   ("Qué datos anotar", ["El modelo completo, tal como aparece, con letras y números.", "El número de serie, si está visible.", "El código que aparece en pantalla cuando hay una falla."]),
   ("Cómo enviarlo", ["Toma una foto nítida de la etiqueta, con luz suficiente.", "Envíala por WhatsApp junto con el barrio y la falla.", "Con eso confirmamos si la visita es de diagnóstico o si hay que preparar un repuesto."])],
  [("¿Por qué importa el modelo?", "Porque las piezas y los códigos de error cambian por modelo y por serie."), ("¿Y si la etiqueta está borrada?", "Mándanos una foto del equipo y de sus controles; igual podemos orientarte.")]),
 ("guia-como-limpiar-el-filtro-de-la-bomba-de-tu-lavadora-lg", "Cómo limpiar el filtro de la bomba de tu lavadora LG", "Un filtro tapado es la causa más común del código OE. Limpiarlo cada cierto tiempo evita el problema.", "tecnico-lg-reparando-lavadora-cliente-hogar",
  [("Antes de empezar", ["Apaga la lavadora y desconéctala de la corriente.", "Ten a mano toallas y un recipiente plano, porque sale agua.", "Si hay agua dentro del tambor, déjala bajar o sácala con paciencia."]),
   ("Cómo limpiarlo", ["En muchas lavadoras de carga frontal el filtro está detrás de una tapa pequeña, abajo y al frente.", "Gira el filtro con cuidado en sentido contrario a las manecillas y deja salir el agua.", "Retira pelusa, monedas y residuos, enjuágalo y vuelve a colocarlo bien apretado."]),
   ("Cuándo llamar al técnico", ["Si el código OE vuelve a aparecer después de limpiar el filtro.", "Si no encuentras el filtro o no gira.", "Si el agua no sale ni siquiera con el filtro limpio."])],
  [("¿Cada cuánto limpio el filtro?", "Cada dos o tres meses con uso normal. Si lavas ropa con mucha pelusa o pelo de mascotas, con más frecuencia."), ("¿Todas las lavadoras LG lo tienen en el mismo lugar?", "No. Revisa el manual de tu modelo para ubicarlo.")]),
 ("guia-como-limpiar-el-filtro-de-pelusa-de-tu-secadora-lg", "Cómo limpiar el filtro de pelusa de tu secadora LG", "Un filtro limpio hace que la ropa seque más rápido y evita que la secadora trabaje forzada.", "tecnico-lg-domicilio",
  [("Cada carga", ["Retira el filtro de pelusa y quita la pelusa con la mano.", "Vuelve a colocarlo hasta que quede firme.", "Revisa que no haya pelusa suelta en la apertura."]),
   ("Una vez al mes", ["Lava el filtro con agua tibia y un cepillo suave, y déjalo secar por completo.", "Limpia el ducto de salida y revisa que no esté doblado o aplastado.", "Aspira la zona del filtro con cuidado."]),
   ("Señales de que algo falla", ["La ropa sale húmeda después de un ciclo completo.", "La secadora se calienta más de lo normal por fuera.", "Los ciclos duran cada vez más."])],
  [("¿Por qué la secadora tarda más en secar?", "Casi siempre por el filtro o el ducto con pelusa, que dejan salir mal el aire."), ("¿Puedo usar la secadora si el filtro está roto?", "No conviene: la pelusa llegaría a zonas que no deben ensuciarse.")]),
 ("guia-cada-cuanto-hacer-mantenimiento-a-tu-nevera-lg", "Cada cuánto hacer mantenimiento a tu nevera LG", "Unos hábitos simples y una revisión periódica ayudan a que la nevera dure más y gaste menos.", "tecnico-lg-explicando-diagnostico-nevera-cliente",
  [("En casa", ["Limpia los empaques de las puertas con un paño húmedo y revisa que sellen bien.", "No llenes la nevera de más: el aire necesita circular.", "Cambia el filtro de agua según indique el manual de tu modelo."]),
   ("Con el técnico", ["Limpieza del condensador y de la zona del compresor.", "Revisión de empaques, drenaje y ventilador.", "Comprobación de temperaturas y del dispensador."]),
   ("Señales para llamar antes", ["La nevera no enfría como antes o el congelador forma mucha escarcha.", "Hay agua dentro o debajo del equipo.", "Aparece un código en el panel o el ruido cambió."])],
  [("¿Cada cuánto conviene la revisión?", "Una vez al año es una pauta razonable, o antes si notas alguna señal."), ("¿Puedo limpiar el condensador yo mismo?", "Depende del modelo; si no estás seguro, es mejor que lo haga el técnico.")]),
 ("guia-como-limpiar-el-filtro-de-tu-aire-acondicionado-lg", "Cómo limpiar el filtro de tu aire acondicionado LG", "Los filtros sucios hacen que el aire enfríe menos y que el equipo gaste más.", "tecnico-lg-recepcion-1",
  [("Antes de empezar", ["Apaga el aire y desconéctalo o baja el automático.", "Abre la tapa frontal de la unidad interior con cuidado.", "Retira los filtros sin forzarlos."]),
   ("Limpieza", ["Aspira el polvo o enjuaga los filtros con agua tibia.", "Déjalos secar a la sombra, sin sol directo.", "Colócalos de nuevo y cierra la tapa."]),
   ("Cuándo llamar al técnico", ["El aire sigue sin enfriar con los filtros limpios.", "La unidad interior gotea agua.", "Aparece un código en la unidad interior."])],
  [("¿Cada cuánto limpio los filtros?", "Con uso diario, cada dos a cuatro semanas es una pauta común."), ("¿Puedo mojar el serpentín?", "No: el serpentín debe limpiarlo el técnico.")]),
 ("guia-cuando-llamar-al-tecnico-por-un-codigo-de-error-lg", "Cuándo llamar al técnico por un código de error LG", "Un código en la pantalla es una pista, no una sentencia. Esto puedes revisar antes de pedir la visita.", "asesora-lg-atencion-cliente",
  [("Qué hacer primero", ["Anota el código tal como aparece en la pantalla.", "Apaga el equipo, desconéctalo unos minutos y vuelve a encenderlo.", "Revisa lo básico: llave de agua abierta, puerta bien cerrada, carga repartida."]),
   ("Cuándo pedir la visita", ["Si el código vuelve a aparecer después de reiniciar.", "Si hay agua, humo, olor a quemado o ruidos fuertes.", "Si el equipo se apaga solo o no vuelve a encender."]),
   ("Qué enviarnos por WhatsApp", ["El código y una foto de la pantalla.", "El modelo del equipo, de la etiqueta.", "Tu barrio, para coordinar la visita."])],
  [("¿Los códigos significan lo mismo en todos los modelos?", "No siempre. Algunos se repiten entre modelos, pero el significado exacto está en el manual del tuyo."), ("¿Qué pasa si ignoro el código?", "Algunas fallas empeoran si se sigue usando el equipo, así que conviene revisarlo.")]),
]
GPROD = {"nivelar": "lav", "bomba": "lav", "pelusa": "sec", "nevera": "nev", "aire": "air", "modelo": "gen", "codigo": "gen"}
GUIAS += [
 ("guia-que-hacer-si-tu-nevera-lg-deja-de-enfriar", "Qué hacer si tu nevera LG deja de enfriar", "Antes de llamar al técnico, hay revisiones sencillas que puedes hacer sin riesgo.", "tecnico-lg-explicando-diagnostico-nevera-cliente",
  [("Revisiones rápidas", ["Confirma que la nevera esté enchufada y que el automático tenga energía.", "Mira que el panel no esté en un modo de demostración o de ahorro.", "Revisa que las puertas cierren bien y que el empaque no esté roto.", "No tapes las salidas de aire con alimentos."]),
   ("Lo que no debes hacer", ["No desarmes cubiertas ni toques el compresor.", "No saques y pongas el enchufe varias veces seguidas.", "No dejes la puerta abierta para ver si enfría."]),
   ("Cuándo llamar al técnico", ["Si todo lo anterior está bien y sigue sin enfriar.", "Si oyes golpeteos fuertes o el motor arranca y se apaga seguido.", "Si hay agua o escarcha que no se va."])],
  [("¿Cuánto tarda en volver a enfriar?", "Depende de la causa. Si fue una puerta mal cerrada, en unas horas. Si hay una falla, hay que revisarla."), ("¿Pierdo los alimentos?", "Si la nevera lleva horas sin enfriar, revisa su estado antes de consumirlos.")]),
 ("guia-como-cuidar-tu-lavadora-lg-y-evitar-fallas", "Cómo cuidar tu lavadora LG y evitar fallas", "Hábitos simples que alargan la vida útil de la lavadora y evitan olores y códigos de error.", "tecnico-lg-reparando-lavadora-cliente-hogar",
  [("Cada semana", ["Deja la puerta entreabierta para que se seque el tambor.", "Limpia el empaque de la puerta con un paño.", "No dejes ropa mojada dentro."]),
   ("Cada mes", ["Limpia el cajón del detergente.", "Usa el ciclo de limpieza de tina si tu modelo lo trae.", "Revisa las mangueras y las conexiones."]),
   ("Cada 3 a 6 meses", ["Limpia el filtro de la bomba de drenaje.", "Revisa que la lavadora siga nivelada.", "Mira si las mallas de entrada tienen sedimento."])],
  [("¿Cuánto detergente uso?", "El que indica el fabricante para el tamaño de carga. Más jabón no lava mejor y deja residuos."), ("¿Puedo lavar una sola prenda pesada?", "Mejor no: desbalancea la carga y puede mostrar un código de error.")]),
 ("guia-como-cuidar-tu-secadora-lg-y-evitar-fallas", "Cómo cuidar tu secadora LG y evitar fallas", "La pelusa acumulada es la causa de muchos ciclos largos y recalentamientos.", "tecnico-lg-sonriendo-tableta-oficina",
  [("En cada uso", ["Limpia el filtro de pelusa.", "No sobrecargues el tambor.", "Separa las prendas muy mojadas."]),
   ("De vez en cuando", ["Revisa que el ducto de salida no esté doblado ni tapado.", "Limpia el entorno de la secadora de polvo y pelusa.", "Aspira la zona del filtro."]),
   ("Señales de que algo falla", ["Los ciclos se alargan sin motivo.", "La ropa sale caliente pero húmeda.", "Hay olor a quemado: desconecta y no la uses."])],
  [("¿Cada cuánto limpio el ducto?", "Depende del uso. Si los ciclos se alargan, revísalo antes."), ("¿Puedo secar cualquier prenda?", "Sigue las etiquetas de la ropa: algunas no soportan calor.")]),
 ("guia-como-cuidar-tu-lavavajillas-lg", "Cómo cuidar tu lavavajillas LG", "Un filtro limpio y buen abrillantador evitan platos sucios y malos olores.", "asesora-lg-atencion-cliente",
  [("Mantenimiento básico", ["Limpia el filtro del fondo con regularidad.", "Revisa que los brazos aspersores giren y no estén tapados.", "Limpia el empaque de la puerta."]),
   ("Para mejores resultados", ["Quita los restos grandes de comida antes de cargar.", "Usa detergente para lavavajillas y abrillantador.", "No bloquees los aspersores con ollas o bandejas."]),
   ("Cuándo revisar", ["Si queda agua en el fondo al terminar.", "Si los platos salen sucios o con capa blanca.", "Si gotea por la puerta."])],
  [("¿Puedo usar detergente de loza a mano?", "No: hace demasiada espuma y puede dañar el equipo."), ("¿Cada cuánto limpio el filtro?", "Con regularidad, según el uso; si ves residuos, límpialo.")]),
 ("guia-que-informacion-dar-al-tecnico-lg-en-la-primera-visita", "Qué información dar al técnico LG antes de la primera visita", "Con algunos datos llegamos mejor preparados y la visita rinde más.", "asesora-lg-atencion-cliente",
  [("Datos del equipo", ["El tipo de equipo: nevera, lavadora, secadora, aire, lavavajillas o centro de lavado.", "El modelo de la etiqueta, en foto.", "Hace cuánto la compraste, si lo sabes."]),
   ("La falla", ["Qué hace o qué no hace el equipo.", "El código que aparece, si hay uno.", "Desde cuándo pasa y si fue después de algo, como un corte de luz."]),
   ("La visita", ["Tu barrio o dirección.", "Los días y las franjas en que puedes recibir al técnico.", "Quién va a estar en casa durante la revisión."])],
  [("¿Debo tener el equipo despejado?", "Sí, ayuda que el técnico pueda moverlo y acceder a la parte de atrás."), ("¿Puedo estar presente en la revisión?", "Sí, y es lo recomendado: el técnico te explica lo que encuentra.")]),
 ("guia-cuando-reparar-o-cambiar-tu-equipo-lg", "¿Reparar o cambiar tu equipo LG? Cómo decidir", "No siempre conviene cambiar el equipo: depende de la falla, de la edad y del valor de la reparación.", "tecnico-lg-explicando-diagnostico-nevera-cliente",
  [("Cuándo suele convenir reparar", ["Cuando la falla es de una pieza concreta y el resto del equipo está bien.", "Cuando el equipo es relativamente reciente.", "Cuando el valor de la reparación es razonable frente al de un equipo nuevo."]),
   ("Cuándo conviene pensar en cambiar", ["Cuando el equipo falla seguido por causas distintas.", "Cuando la reparación se acerca al valor de uno nuevo.", "Cuando el equipo ya no tiene la pieza que necesita."]),
   ("Cómo decidir con datos", ["Pide el diagnóstico y el valor por escrito.", "Compáralo con el valor de un equipo nuevo similar.", "Pregunta qué garantía tiene la reparación."])],
  [("¿El diagnóstico me obliga a reparar?", "No. Tú decides con el valor por escrito."), ("¿Me dicen si no vale la pena reparar?", "Sí: si el equipo no tiene arreglo razonable, te lo decimos.")]),
]

def gfig(i, k, hero_name, slug=""):
    key = next((v for kk, v in GPROD.items() if kk in slug), "gen")
    if k == 1 and key != "gen": n, alt = EQ[key]["prod"], EQ[key]["prod_alt"] + " en Bucaramanga"
    else:
        n = next(x for x in heros_rot[(i * 2 + k * 3) % len(heros_rot):] + heros_rot if x != hero_name); alt = HALT[n]
    return '<figure style="margin:0 0 14px">' + img(n, alt, st="aspect-ratio:auto;max-height:300px;width:auto;max-width:100%;border-radius:14px;display:block") + "</figure>"
for i, (slug, h1, lead, himg, secs, faqs) in enumerate(GUIAS):
    url = f"{DOM}/lg/{slug}/"; title = f"{h1} | LG Bucaramanga"[:68]; desc = mkdesc(lead, " Servicio técnico LG a domicilio en Bucaramanga.")
    main = (hero(h1, lead, himg, HALT[himg], "LG · Guía") +
            f'<div class="w bc"><a href="/">Servicio técnico LG en Bucaramanga</a> › <a href="/lg/guias/">Guías</a> › {esc(h1)}</div>' +
            "".join(f'<section class="s{" alt" if k % 2 else ""}"><div class="w"><h2>{esc(h)}</h2>{gfig(i, k, himg, slug)}<ul>' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul></div></section>" for k, (h, items) in enumerate(secs)) +
            f'<section class="s"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(faqs + GEN_FAQ)}</div></section>'
            f'<section class="s alt"><div class="w"><h2>Más información</h2>' + pills([("/lg/guias/", "Todas las guías"), (HUB, "Búsquedas frecuentes"), ("/lg/codigos-de-error/", "Códigos de error"), ("/lg/fallas/", "Fallas frecuentes"), ("/lg/cuanto-cuesta-la-reparacion/", "Cuánto cuesta la reparación")]) +
            f'<p><a class="btn" href="{wa_link()}" target="_blank" rel="noopener">Pedir visita por WhatsApp</a></p></div></section></main>')
    ld = ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Guías", DOM + "/lg/guias/"), (h1, url)], faqs + GEN_FAQ)
    write(slug, shell(url, title, desc, main, ld)); urls.append(url); guias_urls.append((f"/lg/{slug}/", h1))

# ---------------------------------------------------------------- área metropolitana
url = f"{DOM}/lg/area-metropolitana/"; title = "Servicio técnico LG en el área metropolitana de Bucaramanga"
desc = "Técnico LG a domicilio en Bucaramanga, Floridablanca, Girón y Piedecuesta. Elige tu municipio y pide la visita por WhatsApp."
mun = [("floridablanca", "Floridablanca"), ("giron", "Girón"), ("piedecuesta", "Piedecuesta")]
blocks = ""
for z, n in mun:
    if exists(f"servicio-tecnico-{z}"):
        blocks += f'<section class="s{" alt" if blocks.count("<section")%2 else ""}"><div class="w"><h2>{esc(n)}</h2><p>Atendemos equipos LG a domicilio en {esc(n)}. Elige tu equipo o escribe tu barrio por WhatsApp.</p>' + pills([(f"/lg/servicio-tecnico-{z}/", f"Servicio técnico LG en {n}")] + [(f"/lg/{EQ[k]['pg']}-{z}/", f"{EQ[k]['pl'].capitalize()} LG en {n}") for k in EQ if k != "gen" and exists(f"{EQ[k]['pg']}-{z}")]) + "</div></section>"
main = (hero("Servicio técnico LG en el área metropolitana de Bucaramanga", "Bucaramanga, Floridablanca, Girón y Piedecuesta: un mismo servicio a domicilio para tus equipos LG.", "tecnico-lg-sonriendo-tableta-oficina", HALT["tecnico-lg-sonriendo-tableta-oficina"]) +
        '<div class="w bc"><a href="/">Servicio técnico LG en Bucaramanga</a> › Área metropolitana</div>' +
        '<section class="s"><div class="w"><h2>Bucaramanga y sus barrios</h2>' + pills([(f"/lg/servicio-tecnico-{z}/", f"Servicio técnico LG en {n}") for z, n in ZONAS if exists(f"servicio-tecnico-{z}") and z not in dict(mun)]) + "</div></section>" + blocks +
        f'<section class="s"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(GEN_FAQ)}</div></section></main>')
write("area-metropolitana", shell(url, title, desc, main, ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Área metropolitana", url)], GEN_FAQ, service="Servicio técnico LG a domicilio"))); urls.append(url)

# ---------------------------------------------------------------- bloque de búsquedas populares en TODAS las páginas + portada
POP = ["servicio-tecnico-lg-bucaramanga", "tecnico-lg-bucaramanga", "tecnico-lg-a-domicilio-bucaramanga", "servicio-tecnico-lg-cerca-de-mi", "telefono-servicio-tecnico-lg-bucaramanga",
       "reparacion-nevera-lg-bucaramanga", "reparacion-lavadora-lg-bucaramanga", "reparacion-secadora-lg-bucaramanga", "reparacion-aire-acondicionado-lg-bucaramanga", "reparacion-lavavajillas-lg-bucaramanga",
       "nevera-lg-no-enfria-bucaramanga", "lavadora-lg-error-oe-bucaramanga", "lavadora-lg-no-centrifuga-bucaramanga", "secadora-lg-no-seca-bien-bucaramanga", "aire-acondicionado-lg-no-enfria-bucaramanga",
       "lavavajillas-lg-no-drena-bucaramanga", "nevera-lg-error-er-ff-bucaramanga", "centro-de-lavado-lg-una-unidad-no-funciona-bucaramanga", "mantenimiento-nevera-lg-bucaramanga", "centro-de-servicio-lg-bucaramanga"]
assert all(s in P for s in POP), [s for s in POP if s not in P]
bloque_pie = ('<section class="s alt" id="busquedas-populares"><div class="w"><h2>Búsquedas populares en Bucaramanga</h2>' +
              pills([(f"{HUB}{s}/", LBL[s]) for s in POP] + [(HUB, "Ver todas las búsquedas"), ("/lg/area-metropolitana/", "Área metropolitana")]) + "</div></section>")
bloque_home = ('<section class="s alt" id="lo-que-mas-buscan"><div class="w"><h2>Lo que más buscan en Bucaramanga</h2><p>Frases como las escribe la gente: elige la tuya y ve directo a la página que la responde.</p>' +
               pills([(f"{HUB}{s}/", LBL[s]) for s in TERM_ORDER]) + f'<p><a class="btn o" href="{HUB}">Ver todas las búsquedas</a></p></div></section>')
nuevos = 0
for f in OUT.rglob("index.html"):
    t = f.read_text(encoding="utf-8")
    if "id=\"busquedas-populares\"" in t or "id=\"lo-que-mas-buscan\"" in t or "<footer" not in t: continue
    if f == OUT / "index.html":
        k = '<section class="s"><div class="w"><h2>Búsquedas relacionadas con LG'
        assert k in t; t = t.replace(k, bloque_home + k, 1)
    else:
        t = t.replace("<footer>", bloque_pie + "<footer>", 1)
    f.write_text(t, encoding="utf-8"); nuevos += 1
g = W / "guias" / "index.html"; t = g.read_text(encoding="utf-8")
k = '<section class="band"'
assert k in t
t = t.replace(k, '<section class="s alt"><div class="w"><h2>Guías prácticas</h2>' + pills(guias_urls + [(HUB, "Búsquedas frecuentes")]) + "</div></section>" + k, 1)
g.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- sitemap y llms.txt
sm = OUT / "sitemap-lg.xml"; s = sm.read_text(encoding="utf-8")
s = s.replace("</urlset>", "".join(f"<url><loc>{u}</loc><lastmod>{HOY}</lastmod><priority>{'0.7' if '/busquedas/' in u else '0.6'}</priority></url>" for u in urls) + "</urlset>"); sm.write_text(s, encoding="utf-8")
ll = OUT / "llms.txt"
if ll.exists():
    ll.write_text(ll.read_text(encoding="utf-8").rstrip() + f"\n\n## Búsquedas frecuentes\n- [Índice de búsquedas sobre servicio técnico LG en Bucaramanga]({DOM}{HUB})\n- [Área metropolitana]({DOM}/lg/area-metropolitana/)\n", encoding="utf-8")
print(len(urls), "páginas nuevas;", nuevos, "páginas con bloque de búsquedas")
