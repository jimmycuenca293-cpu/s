# -*- coding: utf-8 -*-
"""Samsung Santiago de Chile: SEO local ampliado ("como busca la gente en Chile").
Agrega: páginas de búsqueda, índice /samsung/busquedas/, guías, página de la Región Metropolitana, bloque de búsquedas populares
en todas las páginas y bloques "Lo que buscan en {comuna}", sitemap y llms.txt.
Uso: python3 cst_seo_scl.py <carpeta_salida> <dominio> <telefono_wa sin +>"""
import html, json, pathlib, re, sys, datetime
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from cst_chile_datos import ZONAS_CL, SECTORES_CL

OUT = pathlib.Path(sys.argv[1]); DOM = sys.argv[2].rstrip("/"); WA = sys.argv[3]
TEL_VIS = "+" + WA[:2] + " " + WA[2:3] + " " + WA[3:7] + " " + WA[7:]
esc = html.escape; HOY = datetime.date.today().isoformat()
W = OUT / "samsung"; IMG = OUT / "img" / "samsung"
wa_link = lambda t="Hola, necesito servicio técnico Samsung en Santiago": "https://wa.me/%s?text=%s" % (WA, __import__("urllib.parse").parse.quote(t))
BASE = (W / "quienes-somos" / "index.html").read_text(encoding="utf-8")
def dim(n): return Image.open(IMG / f"{n}.webp").size
def img(n, alt, lazy=True, st="aspect-ratio:auto"):
    w, h = dim(n)
    return f'<img src="/img/samsung/{n}.webp" alt="{esc(alt)}" width="{w}" height="{h}" {"loading=\"lazy\" " if lazy else "fetchpriority=\"high\" "}decoding="async" style="{st}">'
def exists(*p): return (W.joinpath(*p) / "index.html").exists()

# ---------------------------------------------------------------- imágenes (solo fotos sin rótulos de "autorizado")
HALT = {"tecnico-samsung-saluda-en-la-puerta": "Técnico Samsung saludando a un cliente en la puerta de su casa en Santiago",
        "tecnico-explicando-diagnostico-con-tablet": "Técnico explicando el diagnóstico con una tablet a un cliente en su living en Santiago",
        "tecnico-saluda-al-cliente-en-su-casa": "Técnico dando la mano a un cliente en la entrada de su casa en Santiago",
        "tecnico-samsung-visita-a-domicilio-1": "Técnico Samsung revisando un refrigerador en una cocina de Santiago",
        "asesora-servicio-tecnico-samsung-por-telefono": "Asesora tomando por teléfono una solicitud de servicio técnico Samsung en Santiago",
        "asesora-atendiendo-cliente-en-mostrador": "Asesora atendiendo a un cliente en el mostrador del servicio técnico en Santiago",
        "tecnico-reparando-refrigeradora-samsung-en-cocina": "Técnico reparando un refrigerador Samsung en la cocina de un hogar de Santiago",
        "tecnico-samsung-reparando-lavadora-a-domicilio": "Técnico Samsung reparando una lavadora a domicilio en Santiago",
        "tecnico-samsung-revision-en-casa": "Técnico Samsung revisando un equipo en la cocina de un cliente en Santiago",
        "tecnico-samsung-visita-a-domicilio-3": "Técnico Samsung saludando desde la puerta de una casa en Santiago",
        "tecnico-samsung-visita-a-domicilio-2": "Técnico Samsung revisando un refrigerador con el cliente presente en Santiago",
        "tecnico-samsung-visita-a-domicilio-7": "Técnico Samsung saludando a un cliente en la entrada de su casa en Santiago",
        "tecnico-samsung-revisando-compresor": "Técnico revisando el compresor de un refrigerador Samsung en Santiago",
        "tecnico-samsung-midiendo-circuito-de-lavadora": "Técnico Samsung midiendo el circuito de una lavadora con la clienta en Santiago",
        "tecnico-samsung-revisando-lavadora-con-clienta-en-cocina": "Técnico Samsung revisando una lavadora con la clienta en su cocina en Santiago"}
heros_rot = ["tecnico-samsung-saluda-en-la-puerta", "tecnico-explicando-diagnostico-con-tablet", "tecnico-saluda-al-cliente-en-su-casa", "tecnico-samsung-visita-a-domicilio-1",
             "tecnico-samsung-visita-a-domicilio-7", "tecnico-samsung-visita-a-domicilio-3", "asesora-servicio-tecnico-samsung-por-telefono", "asesora-atendiendo-cliente-en-mostrador"]
assert all((IMG / f"{n}.webp").exists() for n in HALT), [n for n in HALT if not (IMG / f"{n}.webp").exists()]

# ---------------------------------------------------------------- equipos (vocabulario chileno)
EQ = {
 "gen": dict(n="equipo", pl="equipos", pg="reparacion-a-domicilio", prod="producto-nevera-side-by-side-acero", prod_alt="Refrigerador Samsung", hero="tecnico-samsung-saluda-en-la-puerta",
   checks=["Qué equipo Samsung es, qué hace y qué dejó de hacer", "Si aparece un código o una luz de falla en el panel", "Desde cuándo falla y si pasó algo antes, como un corte de luz o una mudanza",
           "El estado de la conexión eléctrica, el agua o el desagüe, según el equipo", "Las piezas que pueden estar desgastadas y la mejor forma de repararlas"]),
 "ref": dict(n="refrigerador", pl="refrigeradores", pg="reparacion-refrigeradores", prod="producto-nevera-side-by-side-acero", prod_alt="Refrigerador Samsung", hero="tecnico-reparando-refrigeradora-samsung-en-cocina",
   checks=["El compresor y la placa: si arranca, si se detiene o si trabaja sin parar", "El ventilador del evaporador y el hielo en el congelador",
           "Los sellos de las puertas: que cierren bien y no dejen entrar aire caliente", "Los sensores de temperatura y el sistema de descongelación",
           "El dispensador de agua y hielo, las mangueras y el filtro en los modelos que lo traen"]),
 "lav": dict(n="lavadora", pl="lavadoras", pg="reparacion-lavadoras", prod="producto-lavadora-carga-frontal", prod_alt="Lavadora Samsung", hero="tecnico-samsung-reparando-lavadora-a-domicilio",
   checks=["El desagüe: manguera, filtro y bomba", "La entrada de agua: electroválvula y filtros de las mangueras", "El seguro de la puerta o de la tapa",
           "El motor, el tambor y el sensor del motor", "La tarjeta, el sensor de nivel y los amortiguadores si hay ruido"]),
 "sec": dict(n="secadora", pl="secadoras", pg="reparacion-secadoras", prod="secadora-samsung-carga-frontal", prod_alt="Secadora Samsung", hero="tecnico-samsung-visita-a-domicilio-7",
   checks=["El filtro de pelusa y el ducto de salida del aire", "La resistencia o la bomba de calor, según el modelo", "El fusible térmico y los sensores de temperatura",
           "El motor, los rodillos y la correa del tambor", "El depósito y la bomba del condensado en los modelos que lo traen"]),
 "air": dict(n="aire acondicionado", pl="aires acondicionados", pg="reparacion-aires-acondicionados", prod="producto-aire-windfree", prod_alt="Aire acondicionado Samsung", hero="tecnico-samsung-visita-a-domicilio-3",
   checks=["Los filtros y el serpentín de la unidad interior", "El drenaje del condensado y la bandeja", "La carga de gas y la presión del sistema",
           "Los sensores y el cable de comunicación entre unidades", "La placa de la unidad exterior y el ventilador"]),
 "coc": dict(n="cocina u horno", pl="cocinas y hornos", pg="reparacion-cocinas-y-hornos", prod="horno-empotrado-samsung-acero", prod_alt="Horno Samsung", hero="tecnico-samsung-revision-en-casa",
   checks=["Los quemadores, el encendido y las válvulas, en cocinas a gas", "La resistencia, el sensor de temperatura y el termostato del horno", "El ventilador de convección y las bisagras de la puerta",
           "El panel de control y el reloj", "Las zonas y la placa, en cocinas de inducción"]),
 "lvv": dict(n="lavavajillas", pl="lavavajillas", pg="reparacion-lavavajillas", prod="lavavajillas-samsung-acero-inoxidable", prod_alt="Lavavajillas Samsung", hero="tecnico-samsung-visita-a-domicilio-1",
   checks=["Los filtros y los brazos aspersores", "La bomba de desagüe y la manguera", "La electroválvula de entrada de agua y el flotador",
           "La resistencia y la bomba de circulación", "El sello de la puerta y el dosificador de detergente"]),
 "mic": dict(n="microondas", pl="microondas", pg="reparacion-microondas", prod="microondas-samsung-ceramic-inside", prod_alt="Microondas Samsung", hero="tecnico-samsung-revision-en-casa",
   checks=["La puerta, sus seguros y el interruptor de la puerta", "El magnetrón y el transformador, por técnico", "El plato giratorio y su motor",
           "El panel y la placa de control", "El fusible y la alimentación"]),
}
# comunas: nombre y barrios desde los datos del sitio
COM = {k: v[0] for k, v in ZONAS_CL.items()}
COM = {k: n for k, n in COM.items() if exists(f"servicio-tecnico-{k}")}
TOP = [k for k in ["las-condes", "providencia", "nunoa", "santiago-centro", "maipu", "la-florida", "puente-alto", "san-miguel", "vitacura", "penalolen", "la-reina", "macul"] if k in COM]
GEN_FAQ = [("¿Hacen la visita en mi casa o departamento en Santiago?", "Sí. El técnico va a tu casa o departamento en las 52 comunas de la Región Metropolitana. Escríbenos por WhatsApp con tu comuna y el equipo, y coordinamos el día y la franja."),
           ("¿Cuánto cuesta la reparación?", "Depende de la falla y de los repuestos. El técnico revisa el equipo y te da el valor por escrito antes de reparar; si no lo aceptas, no se hace la reparación.")]
TIPS = {"ref": ["Verifica que el enchufe y el automático tengan energía.", "No llenes el refrigerador de más: el aire necesita circular.", "Anota el código o la luz que muestra el panel."],
        "lav": ["Confirma que la llave de agua esté abierta y que la puerta cierre bien.", "No fuerces la puerta ni la tapa si el equipo tiene agua adentro.", "Anota el código que aparece en la pantalla."],
        "sec": ["Limpia el filtro de pelusa antes de cada carga.", "Verifica que el ducto de salida no esté doblado ni tapado.", "No sobrecargues el tambor."],
        "lvv": ["Retira los residuos grandes del filtro del fondo.", "Verifica que la manguera de desagüe no esté doblada.", "Usa detergente para lavavajillas y no jabón común."],
        "air": ["Apaga el aire antes de limpiar cualquier parte.", "Revisa que el filtro no esté lleno de polvo.", "Anota el código que muestra la unidad interior."],
        "coc": ["Si hueles gas, cierra la llave, ventila y no enciendas nada: llama a tu proveedor de gas.", "Verifica que el equipo tenga energía y que el automático esté arriba.", "Anota qué quemador, zona o función falla."],
        "mic": ["No uses el microondas si la puerta no cierra bien o hay chispas.", "Desconéctalo antes de revisar cualquier cosa.", "Anota si calienta poco, nada o hace ruido."],
        "gen": ["Ten a mano el modelo, que está en la etiqueta del equipo.", "Anota el código o la luz que muestra el equipo.", "Libera el espacio alrededor para que el técnico pueda trabajar."]}

# ---------------------------------------------------------------- páginas de búsqueda
P = {}
def add(slug, eq, h1, lead, resp, checks=None, tips=None, faqs=None):
    P[slug] = dict(eq=eq, h1=h1, lead=lead, resp=resp, checks=checks or [], tips=tips or TIPS[eq], faqs=faqs or [])
# --- servicio y contacto
add("servicio-tecnico-samsung-santiago", "gen", "Servicio técnico Samsung en Santiago", "Reparamos a domicilio refrigeradores, lavadoras, secadoras, aires acondicionados, cocinas, hornos, lavavajillas y microondas Samsung en las 52 comunas de Santiago.",
    "Sí. Escríbenos por WhatsApp con el equipo, la falla y tu comuna. Coordinamos la visita, el técnico revisa el equipo en tu casa y te confirma el valor por escrito antes de reparar.",
    faqs=[("¿Qué equipos Samsung atienden?", "Refrigeradores, lavadoras, secadoras, aires acondicionados, cocinas y hornos, lavavajillas y microondas.")])
add("tecnico-samsung-santiago", "gen", "Técnico Samsung en Santiago", "Un técnico para tus equipos Samsung, que llega a tu casa o departamento, revisa el equipo contigo presente y te explica la falla antes de reparar.",
    "Pide el técnico por WhatsApp con el equipo, la falla y tu comuna. La visita se coordina según tu horario y el técnico te da el valor por escrito antes de empezar.")
add("tecnico-samsung-a-domicilio-santiago", "gen", "Técnico Samsung a domicilio en Santiago", "No tienes que llevar el equipo a ningún lado: el técnico Samsung va a tu casa o departamento en Santiago.",
    "El técnico llega con sus herramientas, revisa el equipo donde está instalado, te explica qué encontró y te confirma el valor antes de reparar.",
    faqs=[("¿Tengo que llevar mi equipo a un taller?", "No. La revisión y la mayoría de las reparaciones se hacen en tu casa. Si una pieza o el equipo requiere más trabajo, te lo explicamos antes.")])
add("servicio-tecnico-samsung-cerca-de-mi-santiago", "gen", "Servicio técnico Samsung cerca de mí en Santiago", "Atendemos a domicilio en las 52 comunas de la Región Metropolitana. Dinos en cuál estás y coordinamos la visita.",
    "Atendemos en toda la Región Metropolitana. Escríbenos tu comuna por WhatsApp y te confirmamos la visita en tu zona.")
add("servicio-tecnico-samsung-urgente-santiago", "gen", "Servicio técnico Samsung urgente en Santiago", "Si tu equipo Samsung falla y lo necesitas pronto, escríbenos por WhatsApp y coordinamos la primera visita disponible.",
    "Cuéntanos qué pasa por WhatsApp y coordinamos la visita lo antes posible, según la agenda del día. Si notas olor a quemado, chispas o agua cerca de enchufes, desconecta el equipo.",
    tips=["Si hay olor a quemado, chispas o humo, desconecta el equipo y no lo vuelvas a encender.", "Si hay agua cerca de enchufes, cierra la llave y no toques el enchufe mojado.", "Ten a mano el modelo y el código que muestra el equipo."])
add("telefono-servicio-tecnico-samsung-santiago", "gen", "Teléfono del servicio técnico Samsung en Santiago", f"Llama o escribe por WhatsApp al {TEL_VIS} para pedir tu visita de servicio técnico Samsung a domicilio en Santiago.",
    f"Puedes llamar o escribir por WhatsApp al {TEL_VIS}. Con el equipo, la falla y tu comuna coordinamos la visita.")
add("whatsapp-servicio-tecnico-samsung-santiago", "gen", "WhatsApp del servicio técnico Samsung en Santiago", f"Escribe por WhatsApp al {TEL_VIS} con una foto de la etiqueta del equipo y cuéntanos qué falla.",
    f"Escríbenos al {TEL_VIS} y envía el equipo, la falla, una foto de la etiqueta del modelo y tu comuna. Con eso coordinamos la visita más rápido.")
add("centro-de-servicio-samsung-santiago", "gen", "Centro de servicio Samsung en Santiago: atención en tu casa", "En vez de llevar tu equipo a un centro, el técnico Samsung va a tu casa o departamento en las comunas de Santiago.",
    "Aquí el servicio es a domicilio: el técnico revisa el equipo donde está instalado. Si tu equipo está en garantía de fábrica, consulta primero las condiciones de Samsung Chile o de la tienda.")
add("mejor-servicio-tecnico-samsung-santiago", "gen", "Mejor servicio técnico Samsung en Santiago: cómo elegir", "Cómo saber si un servicio técnico es confiable: diagnóstico antes de reparar, valor por escrito y visita en tu casa.",
    "Un buen servicio técnico revisa el equipo contigo presente, te explica la falla, te da el valor por escrito antes de empezar y solo repara si tú lo apruebas. Así trabajamos en Santiago.",
    tips=["Pide que te expliquen la falla antes de reparar.", "Exige el valor por escrito antes de aprobar.", "Pregunta si la reparación tiene garantía y qué cubre."])
add("cotizar-reparacion-samsung-santiago", "gen", "Cotizar la reparación de un equipo Samsung en Santiago", "Cómo pedir una cotización: dinos el equipo, el modelo, la falla y tu comuna, y coordinamos la revisión.",
    "La cotización definitiva se da después de revisar el equipo en tu casa, porque depende de la falla y de la pieza. Antes de reparar recibes el valor por escrito.",
    tips=["Ten a mano el modelo de la etiqueta.", "Anota el código o lo que hace el equipo.", "Envía una foto por WhatsApp si puedes."])
add("garantia-reparacion-samsung-santiago", "gen", "Garantía de reparación de equipos Samsung en Santiago", "Qué es la garantía de una reparación a domicilio y cómo se diferencia de la garantía de fábrica de tu equipo.",
    "La garantía de la reparación cubre el trabajo y la pieza cambiada, según se te confirme por escrito. La garantía de fábrica es del fabricante o de la tienda y se consulta con ellos.",
    faqs=[("¿Una reparación a domicilio afecta la garantía de fábrica?", "Consulta primero las condiciones de tu garantía con Samsung Chile o con la tienda donde compraste el equipo, antes de aprobar una reparación.")])
add("repuestos-samsung-santiago", "gen", "Repuestos para equipos Samsung en Santiago", "Si tu equipo necesita una pieza, el técnico te dice cuál es y te confirma el valor antes de cambiarla.",
    "El técnico identifica la pieza que falla con el modelo de tu equipo. Mándanos una foto de la etiqueta por WhatsApp y así llegamos con el repuesto correcto.",
    tips=["Envía una foto nítida de la etiqueta del modelo.", "Anota el código o el síntoma.", "No compres la pieza sin confirmar que corresponde a tu modelo."])
add("cuanto-cuesta-reparar-refrigerador-samsung-santiago", "ref", "¿Cuánto cuesta reparar un refrigerador Samsung en Santiago?", "El valor depende de la falla, de la pieza y de si el equipo tiene arreglo. Te lo confirmamos por escrito antes de empezar.",
    "No hay un valor único: depende de qué falla, de la pieza que se cambie y del modelo. Primero se revisa el refrigerador y, antes de reparar, recibes el valor por escrito para aprobarlo o no.",
    tips=["El valor depende de la falla y de la pieza.", "Pide siempre el valor por escrito antes de aprobar.", "Ten a mano el modelo y lo que hace el equipo."])
add("cuanto-cuesta-reparar-lavadora-samsung-santiago", "lav", "¿Cuánto cuesta reparar una lavadora Samsung en Santiago?", "El valor depende del código, de la pieza y del modelo. Se confirma por escrito antes de reparar.",
    "Depende de la falla: no es lo mismo limpiar un filtro que cambiar una bomba o una tarjeta. El técnico revisa y te da el valor por escrito antes de empezar.",
    tips=["Anota el código que muestra la lavadora.", "Pide el valor por escrito antes de aprobar.", "Ten a mano el modelo de la etiqueta."])
# --- reparación por equipo
add("reparacion-refrigerador-samsung-santiago", "ref", "Reparación de refrigerador Samsung en Santiago", "Diagnóstico y reparación a domicilio de refrigeradores Samsung: no enfría, hace ruido, gotea, no despacha agua o muestra un código.",
    "Sí, reparamos refrigeradores Samsung en tu casa en Santiago. El técnico revisa compresor, tarjeta, ventilador y sellos, te explica la causa y te da el valor por escrito antes de reparar.")
add("reparacion-lavadora-samsung-santiago", "lav", "Reparación de lavadora Samsung en Santiago", "Reparación a domicilio de lavadoras Samsung de carga frontal y superior: no desagua, no centrifuga, hace ruido o muestra un código de error.",
    "Sí, reparamos lavadoras Samsung en tu casa. El técnico lee el código, revisa desagüe, entrada de agua, puerta y motor, y te confirma el valor antes de reparar.")
add("reparacion-secadora-samsung-santiago", "sec", "Reparación de secadora Samsung en Santiago", "Reparación a domicilio de secadoras Samsung: no seca, no calienta, no enciende o hace ruido.",
    "Sí, reparamos secadoras Samsung en tu casa. El técnico revisa filtro, ducto, calentamiento y sensores, y te confirma el valor por escrito antes de reparar.")
add("reparacion-aire-acondicionado-samsung-santiago", "air", "Reparación de aire acondicionado Samsung en Santiago", "Reparación y revisión a domicilio de aires acondicionados Samsung: no enfría, gotea agua o muestra un código en la unidad interior.",
    "Sí, revisamos y reparamos aires acondicionados Samsung en tu casa. El técnico revisa filtros, drenaje, sensores y presión, y te da el valor por escrito antes de reparar.")
add("reparacion-cocina-samsung-santiago", "coc", "Reparación de cocina u horno Samsung en Santiago", "Reparación a domicilio de cocinas y hornos Samsung: el horno no calienta, los quemadores no encienden o la inducción marca error.",
    "Sí, reparamos cocinas y hornos Samsung en tu casa. El técnico revisa encendido, resistencia, sensores y panel, y te confirma el valor antes de reparar.")
add("reparacion-lavavajillas-samsung-santiago", "lvv", "Reparación de lavavajillas Samsung en Santiago", "Reparación a domicilio de lavavajillas Samsung: no drena, no lava bien, gotea o no enciende.",
    "Sí, reparamos lavavajillas Samsung en tu casa. El técnico revisa filtro, bomba, entrada de agua y sello, y te da el valor por escrito antes de reparar.")
add("reparacion-microondas-samsung-santiago", "mic", "Reparación de microondas Samsung en Santiago", "Reparación de microondas Samsung: no calienta, hace chispas, no gira el plato o no enciende.",
    "Sí, reparamos microondas Samsung. El técnico revisa puerta, seguros, magnetrón y panel, y te confirma el valor antes de reparar.")
for eq, nom in [("ref", "refrigeradores"), ("lav", "lavadoras"), ("sec", "secadoras"), ("air", "aires acondicionados"), ("lvv", "lavavajillas")]:
    sing = {"ref": "refrigeradores", "lav": "lavadoras", "sec": "secadoras", "air": "aires acondicionados", "lvv": "lavavajillas"}[eq]
    add(f"tecnico-{sing.replace(' ', '-')}-samsung-santiago", eq, f"Técnico de {nom} Samsung en Santiago", f"Un técnico para tu {EQ[eq]['n']} Samsung, a domicilio en las comunas de Santiago.",
        f"Escríbenos por WhatsApp con el modelo, la falla y tu comuna. El técnico revisa el {EQ[eq]['n']} en tu casa y te confirma el valor por escrito antes de reparar.")
# --- refrigeradores
add("refrigerador-samsung-no-enfria-santiago", "ref", "Refrigerador Samsung no enfría en Santiago", "Si el refrigerador no enfría, puede ser el ventilador, un sensor, la tarjeta o el compresor. Algunas revisiones las puedes hacer tú.",
    "Verifica que tenga energía, que las puertas cierren bien y que las salidas de aire no estén tapadas. Si sigue sin enfriar, el técnico revisa ventilador, sensores y compresor.", ["El ventilador del evaporador", "El compresor y la tarjeta"])
add("refrigerador-samsung-hace-ruido-santiago", "ref", "Refrigerador Samsung hace ruido en Santiago", "Un zumbido, chasquido o golpeteo puede venir del ventilador, del compresor o de hielo acumulado.",
    "Revisa que el refrigerador esté nivelado y que no haya objetos tocando la parte de atrás. Si el ruido sigue, el técnico revisa ventilador y compresor.", ["El ventilador del congelador", "El compresor y sus soportes"])
add("refrigerador-samsung-gotea-agua-santiago", "ref", "Refrigerador Samsung gotea agua en Santiago", "El agua en el piso suele venir del desagüe del descongelamiento, de una manguera del dispensador o del filtro de agua.",
    "Revisa el desagüe del fondo, las mangueras del dispensador y el filtro de agua. Si no encuentras el origen, el técnico lo busca con el equipo en funcionamiento.", ["El desagüe del descongelamiento", "Las mangueras del dispensador y el filtro"])
add("refrigerador-samsung-dispensador-no-sale-agua-santiago", "ref", "Refrigerador Samsung: el dispensador no sale agua en Santiago", "Si no sale agua ni hielo, puede ser el filtro, una manguera congelada o la electroválvula.",
    "Cambia el filtro si ya pasó el tiempo recomendado y revisa que la llave de agua esté abierta. Si sigue sin salir, el técnico revisa la manguera y la electroválvula.", ["El filtro y la llave de agua", "La manguera y la electroválvula"])
add("refrigerador-samsung-no-hace-hielo-santiago", "ref", "Refrigerador Samsung no hace hielo en Santiago", "La fábrica de hielo necesita agua, frío suficiente y un motor que funcione.",
    "Revisa que la llave de agua esté abierta y que el congelador enfríe. Si sigue sin hacer hielo, el técnico revisa la fábrica de hielo y la electroválvula.", ["La fábrica de hielo y su motor", "La entrada de agua"])
add("refrigerador-samsung-codigo-de-error-santiago", "ref", "Refrigerador Samsung muestra un código de error en Santiago", "Códigos como 22E, 5E u 84C apuntan al ventilador, a un sensor o a la tarjeta.",
    "Anota el código tal como aparece, apaga y desconecta unos minutos y vuelve a encender. Si el código vuelve, hace falta una revisión técnica.", ["El sensor y el ventilador asociados al código", "La tarjeta de control"],
    faqs=[("¿Qué significa 22E en un refrigerador Samsung?", "Suele apuntar al ventilador del congelador, a menudo por hielo acumulado. Si vuelve tras reiniciar, requiere revisión.")])
add("refrigerador-samsung-congela-los-alimentos-santiago", "ref", "Refrigerador Samsung congela los alimentos en Santiago", "Si la verdura se congela, el termostato, el sensor o el ventilador pueden estar fallando.",
    "Baja el nivel de frío y revisa que no haya alimentos tapando las salidas de aire. Si sigue, el técnico revisa el sensor de temperatura y el ventilador.", ["El sensor de temperatura", "El ventilador y las salidas de aire"])
add("refrigerador-samsung-forma-hielo-santiago", "ref", "Refrigerador Samsung forma hielo o escarcha en Santiago", "La escarcha suele venir de un sello que no cierra o de un descongelamiento que no funciona.",
    "Revisa que las puertas cierren bien y que el sello no esté roto. Si la escarcha vuelve, el técnico revisa el descongelamiento y el desagüe.", ["Los sellos de las puertas", "El descongelamiento y el desagüe"])
add("refrigerador-samsung-huele-mal-santiago", "ref", "Refrigerador Samsung huele mal en Santiago", "El mal olor viene casi siempre de alimentos, de un desagüe con agua estancada o de falta de limpieza.",
    "Retira los alimentos, limpia las repisas y el desagüe y deja ventilar. Si el olor sigue, el técnico revisa el desagüe y el filtro de aire, si tu modelo lo trae.", ["El desagüe del fondo", "Los sellos y las repisas"])
add("refrigerador-samsung-prende-y-apaga-santiago", "ref", "Refrigerador Samsung prende y apaga todo el tiempo en Santiago", "Si el motor arranca y se detiene seguido, puede ser el relé, el sensor o el compresor.",
    "Anota cada cuánto se apaga y confirma que el enchufe y el automático estén bien. Si se repite, el técnico revisa el relé, el sensor y el compresor.", ["El relé de arranque", "El sensor de temperatura"])
add("refrigerador-samsung-puerta-no-cierra-santiago", "ref", "Refrigerador Samsung: la puerta no cierra bien en Santiago", "Una puerta que no sella deja pasar aire caliente y el refrigerador trabaja de más.",
    "Revisa que no haya objetos trabando la puerta y que el equipo esté nivelado. Si el sello está roto o la bisagra floja, hay que cambiarlos.", ["El sello y las bisagras", "El nivel del refrigerador"])
# --- lavadoras
def _err(slug, cod, h1, lead, resp, checks, faq): add(slug, "lav", h1, lead, resp, checks, faqs=[faq])
_err("lavadora-samsung-error-4e-santiago", "4E", "Lavadora Samsung muestra 4E en Santiago", "4E (o 4C) indica que no entra agua: llave cerrada, filtros de la entrada sucios o una electroválvula con problema.",
     "Revisa que la llave de agua esté abierta y que haya presión. Si sigue, se limpian los filtros de las mangueras y se prueba la electroválvula.", ["Los filtros de las mangueras", "La electroválvula de entrada"],
     ("¿Qué significa 4E en una lavadora Samsung?", "Que no detecta entrada de agua. Casi siempre es la llave, los filtros de la manguera o la electroválvula."))
_err("lavadora-samsung-error-5e-santiago", "5E", "Lavadora Samsung muestra 5E en Santiago", "5E (o 5C) significa que la lavadora no logra drenar: filtro de la bomba tapado, manguera doblada o bomba bloqueada.",
     "Revisa que la manguera de desagüe no esté doblada; si sigue, se limpia el filtro de la bomba y se mide la bomba.", ["El filtro de la bomba de desagüe", "La bomba y la manguera"],
     ("¿Qué hago si mi lavadora Samsung muestra 5E?", "Apaga, desconecta y deja que baje el agua. Revisa la manguera. Si no hay nada, hay que limpiar el filtro de la bomba o llamar al técnico."))
_err("lavadora-samsung-error-ue-santiago", "UE", "Lavadora Samsung muestra UE en Santiago", "UE aparece cuando la carga está desbalanceada y la lavadora no puede centrifugar bien.",
     "Detén el ciclo, reparte la ropa y reinicia. Si se repite con poca carga, se revisa el nivel de la lavadora y los amortiguadores.", ["El nivel y las patas de la lavadora", "Los amortiguadores y el tambor"],
     ("¿Qué hago si sale UE?", "Abre la puerta cuando sea seguro, reparte la ropa y vuelve a centrifugar. Evita lavar una sola prenda pesada."))
_err("lavadora-samsung-error-de-santiago", "dE", "Lavadora Samsung muestra dE en Santiago", "dE (o dC) significa que la lavadora no detecta la puerta bien cerrada: puede ser la puerta, el cierre o el interruptor.",
     "Cierra la puerta con firmeza y revisa que no quede ropa atrapada. Si sigue, el técnico prueba el interruptor y la cerradura de la puerta.", ["El interruptor y la cerradura de la puerta", "El sello y la bisagra"],
     ("¿Por qué mi lavadora Samsung muestra dE?", "Porque el sensor no confirma que la puerta esté cerrada. Puede ser un cierre gastado o un interruptor dañado."))
_err("lavadora-samsung-error-le-santiago", "LE", "Lavadora Samsung muestra LE en Santiago", "LE (o LC) indica que la lavadora detectó agua de más o una fuga.",
     "Apaga la lavadora, cierra la llave y revisa mangueras y conexiones. Si LE vuelve a aparecer, el técnico revisa el sensor de nivel y las mangueras.", ["Las mangueras y sus conexiones", "El sensor de nivel y la bandeja"],
     ("¿LE es una falla grave?", "Puede ser una fuga real. Cierra la llave y revisa el piso; si se repite, hay que llamar al técnico."))
add("lavadora-samsung-no-centrifuga-santiago", "lav", "Lavadora Samsung no centrifuga en Santiago", "Si la ropa sale empapada, puede que la lavadora no esté drenando, tenga la carga desbalanceada o una falla en el motor o la puerta.",
    "Revisa que haya drenado el agua y que la carga esté repartida. Si no centrifuga ni así, el técnico revisa bomba, seguro de la puerta y motor.", ["El desagüe y la bomba", "El motor y el sensor del tambor"])
add("lavadora-samsung-no-desagua-santiago", "lav", "Lavadora Samsung no desagua en Santiago", "El agua se queda en el tambor cuando el filtro de la bomba está tapado, la manguera doblada o la bomba bloqueada.",
    "Revisa la manguera y el filtro de la bomba. Si el agua sigue sin salir, el técnico mide la bomba de desagüe.", ["El filtro de la bomba", "La bomba y la manguera de desagüe"])
add("lavadora-samsung-hace-ruido-santiago", "lav", "Lavadora Samsung hace ruido en Santiago", "Un golpeteo o chirrido al centrifugar puede venir de la carga, del nivel o de los amortiguadores.",
    "Reparte la ropa y revisa que la lavadora apoye en sus cuatro patas. Si el ruido sigue, el técnico revisa amortiguadores, rodamientos y motor.", ["Los amortiguadores y los rodamientos", "El motor y las poleas"])
add("lavadora-samsung-no-enciende-santiago", "lav", "Lavadora Samsung no enciende en Santiago", "Si la lavadora no da señales de vida, revisa el enchufe, el automático y la puerta antes de llamar al técnico.",
    "Confirma que haya energía y que la puerta cierre. Si no responde, el técnico revisa el filtro de línea, la tarjeta y el seguro de la puerta.", ["La alimentación y el filtro de línea", "La tarjeta y el seguro de la puerta"])
add("lavadora-samsung-huele-mal-santiago", "lav", "Lavadora Samsung huele mal en Santiago", "El mal olor viene de residuos de detergente, humedad en el sello o filtro sucio.",
    "Deja la puerta entreabierta, limpia el sello y el cajón del detergente y corre un ciclo de limpieza de tambor. Si persiste, se limpia el filtro de la bomba.", ["El sello de la puerta y el cajón", "El filtro de la bomba"])
add("lavadora-samsung-no-llena-de-agua-santiago", "lav", "Lavadora Samsung no llena de agua en Santiago", "Si no toma agua, revisa la llave, las mangueras y los filtros de la entrada.",
    "Abre bien la llave y revisa que las mangueras no estén dobladas. Si sigue sin llenar, se limpian los filtros y se prueba la electroválvula.", ["Los filtros y las mangueras de entrada", "La electroválvula"])
add("lavadora-samsung-puerta-no-abre-santiago", "lav", "Lavadora Samsung: la puerta no abre en Santiago", "La puerta queda bloqueada si hay agua dentro, si el ciclo no terminó o si el seguro falla.",
    "Espera a que termine el ciclo y a que el agua baje. Si sigue bloqueada, no fuerces la puerta: el técnico revisa el seguro y el desagüe.", ["El seguro de la puerta", "El desagüe del tambor"])
add("lavadora-samsung-vibra-mucho-santiago", "lav", "Lavadora Samsung vibra o se mueve mucho en Santiago", "La vibración fuerte suele venir de una carga desbalanceada, de un piso desnivelado o de amortiguadores gastados.",
    "Reparte la ropa, evita cargas muy pequeñas con prendas pesadas y revisa que las cuatro patas apoyen. Si sigue, se revisan los amortiguadores.", ["El nivel y las patas", "Los amortiguadores y el tambor"])
add("lavadora-samsung-gotea-agua-santiago", "lav", "Lavadora Samsung gotea agua en Santiago", "El agua en el piso puede venir de una manguera floja, del sello de la puerta o del cajón del detergente.",
    "Revisa las conexiones de las mangueras y el sello. Si no ves el origen, el técnico lo busca con la lavadora en funcionamiento.", ["Las mangueras y sus conexiones", "El sello de la puerta y el cajón"])
add("lavadora-samsung-espuma-sud-santiago", "lav", "Lavadora Samsung muestra SUD por exceso de espuma en Santiago", "SUD indica demasiada espuma: se usó demasiado detergente o no era el adecuado.",
    "Deja que baje la espuma y no vuelvas a agregar detergente. En el próximo lavado usa la dosis indicada y detergente apto para lavadoras.", ["El exceso de detergente", "El desagüe y el sensor de nivel"])
# --- secadoras
add("secadora-samsung-no-seca-bien-santiago", "sec", "Secadora Samsung no seca bien en Santiago", "Si la ropa sale húmeda, suele ser el filtro, el ducto tapado o el calentamiento.",
    "Limpia el filtro de pelusa y revisa que el ducto no esté doblado ni tapado. Si sigue húmeda, el técnico revisa el calentamiento y los sensores.", ["El filtro y el ducto", "El calentamiento y los sensores"])
add("secadora-samsung-no-enciende-santiago", "sec", "Secadora Samsung no enciende en Santiago", "Si la secadora no parte, revisa el enchufe, el automático y la puerta; el fusible térmico también puede ser la causa.",
    "Confirma que haya energía y que la puerta cierre. Si no responde, el técnico revisa el fusible térmico, la tarjeta y el seguro de la puerta.", ["El fusible térmico", "La tarjeta y el seguro de la puerta"])
add("secadora-samsung-tarda-en-secar-santiago", "sec", "Secadora Samsung tarda en secar en Santiago", "Los ciclos largos suelen venir de un filtro o ducto con pelusa o de un calentamiento que rinde menos.",
    "Limpia el filtro en cada carga y revisa el ducto. Si los ciclos siguen largos, el técnico revisa el flujo de aire y el calentamiento.", ["El filtro y el ducto de salida", "El flujo de aire y el calentamiento"])
add("secadora-samsung-hace-ruido-santiago", "sec", "Secadora Samsung hace ruido en Santiago", "Un golpeteo o chirrido puede venir de los rodillos, la correa o un objeto dentro del tambor.",
    "Revisa que no haya objetos dentro del tambor. Si el ruido sigue, el técnico revisa rodillos, correa y motor.", ["Los rodillos y la correa del tambor", "El motor y el soporte del tambor"])
add("secadora-samsung-no-calienta-santiago", "sec", "Secadora Samsung no calienta en Santiago", "Si da vueltas pero la ropa sale fría, puede fallar el calentamiento o estar tapado el ducto.",
    "Limpia el filtro de pelusa y revisa que el ducto no esté doblado ni tapado. Si sigue fría, el técnico mide el calentamiento y los sensores.", ["El filtro y el ducto", "El calentamiento y los sensores"])
add("secadora-samsung-huele-a-quemado-santiago", "sec", "Secadora Samsung huele a quemado en Santiago", "El olor a quemado puede ser pelusa acumulada o una pieza recalentada. Por seguridad, apágala.",
    "Apaga y desconecta la secadora, no la uses y espera a que se enfríe. Limpia el filtro; si el olor sigue, no la vuelvas a usar hasta que el técnico la revise.", ["El filtro y el ducto con pelusa", "El motor y el calentamiento"],
    tips=["Desconecta la secadora y no la uses.", "Limpia la pelusa del filtro.", "No la enciendas hasta que la revise el técnico."])
add("secadora-samsung-se-apaga-sola-santiago", "sec", "Secadora Samsung se apaga sola en Santiago", "Se apaga por recalentamiento, un ducto tapado o un sensor que falla.",
    "Limpia filtro y ducto y revisa que no esté sobrecargada. Si se apaga igual, el técnico revisa el termostato y los sensores.", ["El ducto y el filtro", "El termostato y los sensores"])
# --- aire acondicionado
add("aire-acondicionado-samsung-no-enfria-santiago", "air", "Aire acondicionado Samsung no enfría en Santiago", "Si el aire no enfría, puede ser un filtro sucio, poco gas o un problema del serpentín o del compresor.",
    "Limpia los filtros y revisa que el equipo esté en modo frío. Si sigue sin enfriar, el técnico mide presión y temperatura de salida.", ["La carga de gas y la presión", "El serpentín y los filtros"])
add("aire-acondicionado-samsung-gotea-agua-santiago", "air", "Aire acondicionado Samsung gotea agua en Santiago", "El goteo de la unidad interior casi siempre viene de un desagüe tapado o mal inclinado.",
    "El técnico destapa el desagüe, revisa la inclinación de la unidad y la bandeja, y comprueba que el filtro no esté tapado.", ["El desagüe y la bandeja", "La inclinación de la unidad interior"])
add("aire-acondicionado-samsung-codigo-de-error-santiago", "air", "Aire acondicionado Samsung muestra un código en Santiago", "Un código en la unidad interior suele indicar un problema de comunicación o de un sensor.",
    "Anota el código y apaga el equipo unos minutos. Si vuelve a aparecer, el técnico revisa el cable de comunicación entre unidades y los sensores.", ["El cable entre unidades", "Los sensores de temperatura"])
add("aire-acondicionado-samsung-hace-ruido-santiago", "air", "Aire acondicionado Samsung hace ruido en Santiago", "Un zumbido o golpeteo puede venir de un filtro sucio, de la hélice o de piezas sueltas en la unidad exterior.",
    "Limpia los filtros y mira que no haya objetos cerca de la unidad exterior. Si el ruido sigue, el técnico revisa el ventilador y la fijación.", ["El ventilador interior y exterior", "La fijación de las unidades"])
add("aire-acondicionado-samsung-huele-mal-santiago", "air", "Aire acondicionado Samsung huele mal en Santiago", "El mal olor viene de filtros con polvo, humedad en la bandeja o un desagüe que no drena.",
    "Limpia los filtros y deja el equipo en ventilación un rato después de usarlo. Si el olor vuelve, hace falta una limpieza de serpentín y bandeja.", ["Los filtros y la bandeja", "El desagüe y el serpentín"])
add("aire-acondicionado-samsung-no-enciende-santiago", "air", "Aire acondicionado Samsung no enciende en Santiago", "Revisa pilas del control, energía y el automático antes de llamar al técnico.",
    "Cambia las pilas del control y confirma que el automático esté arriba. Si sigue apagado, el técnico revisa la tarjeta y la alimentación.", ["La alimentación y el automático", "La tarjeta de la unidad interior"])
# --- cocinas, lavavajillas, microondas
add("horno-samsung-no-calienta-santiago", "coc", "Horno Samsung no calienta en Santiago", "Si el horno no calienta o calienta mal, puede ser la resistencia, el sensor de temperatura o el termostato.",
    "Verifica que tenga energía y que el programa esté bien puesto. Si sigue, el técnico revisa resistencia, sensor y termostato.", ["La resistencia", "El sensor de temperatura y el termostato"])
add("cocina-samsung-no-enciende-quemadores-santiago", "coc", "Cocina Samsung: los quemadores no encienden en Santiago", "Si el quemador no enciende, puede estar sucio, húmedo o fallar el encendedor.",
    "Limpia la corona y el quemador y déjalos secar. Si no enciende, el técnico revisa el encendedor y la válvula.", ["El quemador y el encendedor", "La válvula de gas"])
add("cocina-samsung-huele-a-gas-santiago", "coc", "Cocina Samsung huele a gas en Santiago", "Si hueles gas, la prioridad es la seguridad: cierra la llave, ventila y no enciendas nada.",
    "Cierra la llave del gas, abre ventanas y puertas, no enciendas luces ni artefactos y llama a tu proveedor de gas. Después de que se confirme que no hay fuga, el técnico revisa la cocina.",
    tips=["Cierra la llave del gas.", "Ventila y no enciendas luces ni artefactos eléctricos.", "Llama a tu proveedor de gas antes de volver a usar la cocina."])
add("cocina-samsung-induccion-marca-error-santiago", "coc", "Cocina de inducción Samsung marca error en Santiago", "Una zona que se apaga o un error en el panel puede venir del recalentamiento, de un sensor o de la placa.",
    "Usa ollas aptas para inducción y revisa que el ventilador no esté tapado. Si el error vuelve, el técnico revisa la placa y los sensores.", ["Las ollas y el ventilador", "La placa y los sensores"])
add("lavavajillas-samsung-no-drena-santiago", "lvv", "Lavavajillas Samsung no drena en Santiago", "Si queda agua en el fondo, revisa el filtro y la manguera: son las causas más comunes.",
    "Limpia el filtro del fondo y revisa la manguera de desagüe. Si sigue con agua, el técnico mide la bomba de desagüe.", ["El filtro y la bomba de desagüe", "La manguera de desagüe"])
add("lavavajillas-samsung-no-lava-bien-santiago", "lvv", "Lavavajillas Samsung no lava bien en Santiago", "Los platos salen sucios cuando los brazos aspersores o el filtro están tapados, o falta presión de agua.",
    "Limpia filtros y brazos aspersores y usa detergente para lavavajillas. Si sigue, el técnico revisa la bomba de circulación y la entrada de agua.", ["Los brazos aspersores y los filtros", "La bomba de circulación"])
add("lavavajillas-samsung-gotea-santiago", "lvv", "Lavavajillas Samsung gotea en Santiago", "El agua en el piso suele venir del sello de la puerta, una manguera floja o un exceso de jabón.",
    "Revisa que la puerta cierre bien y que no uses demasiado jabón. Si gotea, el técnico revisa el sello y las conexiones.", ["El sello de la puerta", "Las mangueras y las conexiones"])
add("lavavajillas-samsung-no-seca-santiago", "lvv", "Lavavajillas Samsung no seca los platos en Santiago", "Si los platos salen mojados, puede faltar abrillantador o fallar el calentamiento.",
    "Revisa que haya abrillantador y que la puerta cierre bien. Si sigue húmedo, el técnico revisa el calentamiento.", ["El abrillantador y el sello", "El calentamiento"])
add("microondas-samsung-no-calienta-santiago", "mic", "Microondas Samsung no calienta en Santiago", "Si gira pero no calienta, puede ser el magnetrón, el fusible o el interruptor de la puerta.",
    "No intentes abrirlo: tiene partes con alto voltaje. El técnico revisa la puerta, el fusible y el magnetrón.", ["El interruptor de la puerta", "El fusible y el magnetrón"],
    tips=["No abras el microondas ni lo uses si hay chispas.", "Desconéctalo y anota qué hace.", "Ten a mano el modelo de la etiqueta."])
add("microondas-samsung-hace-chispas-santiago", "mic", "Microondas Samsung hace chispas en Santiago", "Las chispas pueden venir de metal dentro, de residuos o de la cubierta de la guía de ondas.",
    "Desconecta el microondas y no lo uses. Revisa que no haya metal o papel aluminio dentro; si las chispas siguen, requiere técnico.", ["La cubierta de la guía de ondas", "Los residuos y las paredes interiores"],
    tips=["Desconéctalo y no lo uses.", "Retira cualquier metal o papel aluminio.", "Si las chispas siguen, llama al técnico."])
add("microondas-samsung-no-gira-el-plato-santiago", "mic", "Microondas Samsung: el plato no gira en Santiago", "Si el plato se queda quieto, puede ser el soporte, el aro o el motor.",
    "Revisa que el plato y el aro estén bien puestos. Si sigue sin girar, el técnico revisa el motor del plato.", ["El soporte y el aro", "El motor del plato"])
# --- mantenimiento
add("mantenimiento-refrigerador-samsung-santiago", "ref", "Mantenimiento de refrigerador Samsung en Santiago", "Una revisión preventiva ayuda a que el refrigerador enfríe mejor y gaste menos energía.",
    "El mantenimiento incluye limpiar el condensador, revisar sellos y desagüe y comprobar el funcionamiento. Se recomienda hacerlo una vez al año.", ["La limpieza del condensador", "Los sellos y el desagüe"])
add("mantenimiento-lavadora-samsung-santiago", "lav", "Mantenimiento de lavadora Samsung en Santiago", "Limpiar filtros y revisar mangueras evita fallas y malos olores.",
    "El mantenimiento incluye limpiar el filtro de la bomba, el cajón del detergente y el sello, y revisar las mangueras y el nivel.", ["El filtro de la bomba y el cajón del detergente", "Las mangueras y el nivel del equipo"])
add("mantenimiento-secadora-samsung-santiago", "sec", "Mantenimiento de secadora Samsung en Santiago", "Limpiar el filtro y el ducto evita recalentamiento y ciclos largos.",
    "El mantenimiento incluye limpiar filtro y ducto, revisar el calentamiento y los rodillos, y comprobar el funcionamiento.", ["El filtro y el ducto", "Los rodillos y el calentamiento"])
add("mantenimiento-aire-acondicionado-samsung-santiago", "air", "Mantenimiento de aire acondicionado Samsung en Santiago", "La limpieza de filtros, bandeja y desagüe ayuda a enfriar mejor y a evitar goteos y olores.",
    "El mantenimiento incluye limpiar filtros, bandeja, desagüe y serpentín y revisar el funcionamiento. Conviene hacerlo antes del verano.", ["Los filtros y la bandeja", "El desagüe y el serpentín"])

TERM_ORDER = list(P)
LBL = {s: P[s]["h1"].replace(" en Santiago", "").replace(" Santiago", "").lower() + " Santiago" for s in P}
LBL["servicio-tecnico-samsung-santiago"] = "servicio técnico Samsung Santiago"
LBL["tecnico-samsung-santiago"] = "técnico Samsung Santiago"

def zonas_eq(eq):
    pg = EQ[eq]["pg"]; out = []
    for z in TOP:
        if exists(f"{pg}-{z}"): out.append((f"/samsung/{pg}-{z}/", f"{EQ[eq]['pl'].capitalize()} Samsung en {COM[z]}"))
        elif exists(f"servicio-tecnico-{z}"): out.append((f"/samsung/servicio-tecnico-{z}/", f"Servicio técnico Samsung en {COM[z]}"))
    return out[:12]
def mkdesc(lead, tail=None):
    tail = tail or f" Pide tu visita por WhatsApp {TEL_VIS}."
    d = lead if len(lead) + len(tail) > 158 else lead + tail
    if len(d) > 158: d = d[:d.rfind(" ", 0, 155)].rstrip(",;:") + "."
    return d
def shell(url, title, desc, main, ld):
    t = re.sub(r"<main id=\"contenido\">.*?</main>", lambda m: main, BASE, flags=re.S)
    t = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", t, count=1)
    t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), t, count=1)
    t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*', lambda m: m.group(1) + esc(desc), t)
    t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + esc(title), t)
    t = t.replace(f"{DOM}/samsung/quienes-somos/", url)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    return t.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
def write(slug_dir, html_text):
    d = W / slug_dir; d.mkdir(parents=True, exist_ok=True); (d / "index.html").write_text(html_text, encoding="utf-8")
def hero(h1, lead, himg, halt, badge="Samsung · Santiago"):
    return (f'<section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">{esc(badge)}</span><h1>{esc(h1)}</h1><p>{esc(lead)}</p>'
            f'<p><a class="btn" href="{wa_link()}" target="_blank" rel="noopener">Escribir por WhatsApp</a> <a class="btn o" href="tel:+{WA}">Llamar {TEL_VIS}</a></p></div>'
            f'{img(himg, halt, lazy=False)}</div></section>')
def faq_html(faqs): return "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faqs)
def pills(items): return '<div class="pills">' + "".join(f'<a class="pill" href="{h}">{esc(t)}</a>' for h, t in items) + "</div>"
AREA = [{"@type": "AdministrativeArea", "name": "Región Metropolitana de Santiago"}, {"@type": "City", "name": "Santiago"}]
def ld_page(url, title, desc, crumbs, faqs, service=None):
    g = [{"@type": "WebPage", "@id": url + "#pagina", "url": url, "name": title, "description": desc, "inLanguage": "es-CL", "isPartOf": {"@type": "WebSite", "url": DOM + "/"}},
         {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]},
         {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}]
    if service: g.append({"@type": "Service", "name": service, "serviceType": service, "areaServed": AREA, "url": url,
                          "provider": {"@type": "LocalBusiness", "name": "Servicio técnico Samsung Santiago", "telephone": "+" + WA, "url": DOM + "/", "areaServed": "Región Metropolitana de Santiago, Chile"}})
    return {"@context": "https://schema.org", "@graph": g}

HUB = "/samsung/busquedas/"
urls = []; guias_urls = []
for i, slug in enumerate(TERM_ORDER):
    d = P[slug]; e = EQ[d["eq"]]
    himg = e["hero"] if d["eq"] != "gen" else heros_rot[i % len(heros_rot)]
    title = d["h1"] if len(d["h1"]) > 40 else d["h1"] + " | A domicilio"
    if "Samsung" not in title: title += " | Samsung"
    title = title[:66]
    desc = mkdesc(d["lead"]); url = f"{DOM}{HUB}{slug}/"
    _clave = lambda c: " ".join(c.lower().split()[1:3])
    _ya = {_clave(c) for c in d["checks"]}
    allchecks = d["checks"] + [c for c in e["checks"] if _clave(c) not in _ya and c not in d["checks"]][: max(0, 5 - len(d["checks"]))]
    faqs = d["faqs"] + GEN_FAQ
    rel = [s for s in TERM_ORDER if s != slug and P[s]["eq"] == d["eq"]][:5]
    if len(rel) < 5: rel += [s for s in TERM_ORDER if s != slug and s not in rel][: 5 - len(rel)]
    himg2 = next(n for n in heros_rot[(i + 2) % len(heros_rot):] + heros_rot if n != himg)
    fig2 = '<figure style="margin:0 0 16px">' + img(himg2, HALT[himg2], st="width:min(100%,560px);height:auto;border-radius:14px;display:block") + "</figure>"
    main = (hero(d["h1"], d["lead"], himg, HALT[himg]) +
            f'<div class="w bc"><a href="/">Servicio técnico Samsung en Santiago</a> › <a href="{HUB}">Búsquedas</a> › {esc(d["h1"])}</div>'
            f'<section class="s"><div class="w"><h2>Respuesta rápida</h2><p>{esc(d["resp"])}</p>'
            f'<p><a class="btn" href="{wa_link("Hola, necesito: " + d["h1"])}" target="_blank" rel="noopener">Pedir visita por WhatsApp</a></p></div></section>'
            f'<section class="s alt"><div class="w"><h2>Qué revisa el técnico</h2><ul>' + "".join(f"<li>{esc(c)}</li>" for c in allchecks) + "</ul>"
            f'<figure style="margin:16px 0 0">{img(e["prod"], e["prod_alt"] + " en Santiago", st="width:min(100%,340px);height:auto;margin:0 auto;display:block")}</figure></div></section>'
            f'<section class="s"><div class="w"><h2>Qué puedes hacer antes de la visita</h2><ul>' + "".join(f"<li>{esc(t)}</li>" for t in d["tips"]) + "</ul></div></section>"
            f'<section class="s alt"><div class="w"><h2>Cómo pedir la visita en Santiago</h2>{fig2}<ol><li>Escríbenos por WhatsApp al {TEL_VIS} con el equipo, la falla y tu comuna.</li>'
            "<li>Coordinamos el día y la franja que te sirvan.</li><li>El técnico revisa el equipo, te explica la falla y te da el valor por escrito antes de reparar.</li></ol></div></section>"
            f'<section class="s"><div class="w"><h2>Comunas donde atendemos {esc(e["pl"])} Samsung</h2>' + pills(zonas_eq(d["eq"])) + "</div></section>"
            f'<section class="s alt"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(faqs)}</div></section>'
            f'<section class="s"><div class="w"><h2>Más información</h2>' + pills([(f"/samsung/{e['pg']}/", f"Reparación de {e['pl']} Samsung"), ("/samsung/codigos-de-error/", "Códigos de error Samsung"), ("/samsung/fallas/", "Fallas frecuentes"),
                                                                                   ("/samsung/cuanto-cuesta-la-reparacion/", "Cuánto cuesta la reparación"), ("/samsung/garantia/", "Garantía")] + [(f"{HUB}{s}/", LBL[s]) for s in rel]) + "</div></section></main>")
    crumbs = [("Inicio", DOM + "/"), ("Búsquedas", DOM + HUB), (d["h1"], url)]
    write(f"busquedas/{slug}", shell(url, title, desc, main, ld_page(url, title, desc, crumbs, faqs, service=d["h1"]))); urls.append(url)

# ---------------------------------------------------------------- índice
GRUPOS = [("Servicio y contacto", [s for s in P if P[s]["eq"] == "gen"]), ("Reparación por equipo", [s for s in P if s.startswith(("reparacion-", "tecnico-")) and P[s]["eq"] != "gen"]),
          ("Refrigeradores Samsung", [s for s in P if P[s]["eq"] == "ref" and not s.startswith(("reparacion-", "tecnico-"))]),
          ("Lavadoras Samsung", [s for s in P if P[s]["eq"] == "lav" and not s.startswith(("reparacion-", "tecnico-"))]),
          ("Secadoras Samsung", [s for s in P if P[s]["eq"] == "sec" and not s.startswith(("reparacion-", "tecnico-"))]),
          ("Aires acondicionados Samsung", [s for s in P if P[s]["eq"] == "air" and not s.startswith(("reparacion-", "tecnico-"))]),
          ("Cocinas, hornos, lavavajillas y microondas Samsung", [s for s in P if P[s]["eq"] in ("coc", "lvv", "mic") and not s.startswith(("reparacion-", "tecnico-"))])]
assert sorted(sum((g[1] for g in GRUPOS), [])) == sorted(P), set(P) ^ set(sum((g[1] for g in GRUPOS), []))
url = f"{DOM}{HUB}"; title = "Búsquedas sobre servicio técnico Samsung en Santiago"
desc = "Encuentra rápido lo que buscas: técnico Samsung, teléfono, fallas de refrigerador, lavadora, secadora, aire acondicionado, cocina y lavavajillas en Santiago."
main = (hero("Búsquedas sobre servicio técnico Samsung en Santiago", "Lo que más buscan los clientes en Santiago, ordenado por equipo y falla. Elige tu caso y pide la visita.", "asesora-atendiendo-cliente-en-mostrador", HALT["asesora-atendiendo-cliente-en-mostrador"]) +
        '<div class="w bc"><a href="/">Servicio técnico Samsung en Santiago</a> › Búsquedas</div>' +
        "".join(f'<section class="s{" alt" if k % 2 else ""}"><div class="w"><h2>{esc(g)}</h2>' + pills([(f"{HUB}{s}/", P[s]["h1"]) for s in lst]) + "</div></section>" for k, (g, lst) in enumerate(GRUPOS)) +
        f'<section class="s"><div class="w"><h2>Comunas de la Región Metropolitana</h2>' + pills([("/samsung/region-metropolitana/", "Región Metropolitana de Santiago")] + [(f"/samsung/servicio-tecnico-{z}/", f"Servicio técnico Samsung en {COM[z]}") for z in TOP]) + "</div></section></main>")
hub_faq = GEN_FAQ + [("¿Cómo elijo mi caso?", "Busca tu equipo y la falla en las listas. Si no la encuentras, escríbenos por WhatsApp y te orientamos.")]
write("busquedas", shell(url, title, desc, main, ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Búsquedas", url)], hub_faq))); urls.append(url)

# ---------------------------------------------------------------- guías
GUIAS = [
 ("guia-como-identificar-el-modelo-de-tu-equipo-samsung", "Cómo identificar el modelo de tu equipo Samsung", "El modelo y el número de serie ayudan al técnico a llegar con la pieza correcta.", "tecnico-explicando-diagnostico-con-tablet",
  [("Dónde está la etiqueta", ["Refrigerador: dentro, en una pared lateral o junto a los controles, y a veces en la parte trasera.", "Lavadora y secadora de carga frontal: en el borde interno de la puerta o en el marco.", "Lavadora de carga superior: bajo la tapa o en el marco del panel.", "Aire acondicionado: en un costado de la unidad interior o bajo la tapa frontal.", "Lavavajillas y horno: en el borde o el marco interior de la puerta."]),
   ("Qué datos anotar", ["El modelo completo, tal como aparece, con letras y números.", "El número de serie, si está visible.", "El código que aparece en pantalla cuando hay una falla."]),
   ("Cómo enviarlo", ["Toma una foto nítida de la etiqueta, con luz suficiente.", "Envíala por WhatsApp junto con tu comuna y la falla.", "Con eso confirmamos si la visita es de diagnóstico o si hay que preparar un repuesto."])],
  [("¿Por qué importa el modelo?", "Porque las piezas y los códigos de error cambian por modelo y por serie."), ("¿Y si la etiqueta está borrada?", "Mándanos una foto del equipo y de sus controles; igual podemos orientarte.")]),
 ("guia-como-limpiar-el-filtro-de-la-bomba-de-tu-lavadora-samsung", "Cómo limpiar el filtro de la bomba de tu lavadora Samsung", "Un filtro tapado es la causa más común del código 5E. Limpiarlo cada cierto tiempo evita el problema.", "tecnico-samsung-reparando-lavadora-a-domicilio",
  [("Antes de empezar", ["Apaga la lavadora y desconéctala de la corriente.", "Ten a mano toallas y un recipiente plano, porque sale agua.", "Si hay agua dentro del tambor, déjala bajar con paciencia."]),
   ("Cómo limpiarlo", ["En muchas lavadoras de carga frontal el filtro está detrás de una tapa pequeña, abajo y al frente.", "Gira el filtro con cuidado en sentido contrario a las manecillas del reloj y deja salir el agua.", "Retira pelusa, monedas y residuos, enjuágalo y vuelve a colocarlo bien apretado."]),
   ("Cuándo llamar al técnico", ["Si el código 5E vuelve a aparecer después de limpiar el filtro.", "Si no encuentras el filtro o no gira.", "Si el agua no sale ni siquiera con el filtro limpio."])],
  [("¿Cada cuánto limpio el filtro?", "Cada dos o tres meses con uso normal. Si lavas ropa con mucha pelusa o pelos de mascota, con más frecuencia."), ("¿Todas las lavadoras Samsung lo tienen en el mismo lugar?", "No. Revisa el manual de tu modelo para ubicarlo.")]),
 ("guia-como-limpiar-el-filtro-de-pelusa-de-tu-secadora-samsung", "Cómo limpiar el filtro de pelusa de tu secadora Samsung", "Un filtro limpio hace que la ropa seque más rápido y evita que la secadora trabaje forzada.", "tecnico-explicando-diagnostico-con-tablet",
  [("Cada carga", ["Retira el filtro de pelusa y quita la pelusa con la mano.", "Vuelve a colocarlo hasta que quede firme.", "Revisa que no haya pelusa suelta en la apertura."]),
   ("Una vez al mes", ["Lava el filtro con agua tibia y un cepillo suave, y déjalo secar por completo.", "Limpia el ducto de salida y revisa que no esté doblado o aplastado.", "Aspira la zona del filtro con cuidado."]),
   ("Señales de que algo falla", ["La ropa sale húmeda después de un ciclo completo.", "La secadora se calienta más de lo normal por fuera.", "Los ciclos duran cada vez más."])],
  [("¿Por qué la secadora tarda más en secar?", "Casi siempre por el filtro o el ducto con pelusa, que dejan salir mal el aire."), ("¿Puedo usar la secadora si el filtro está roto?", "No conviene: la pelusa llegaría a zonas que no deben ensuciarse.")]),
 ("guia-cada-cuanto-hacer-mantenimiento-a-tu-refrigerador-samsung", "Cada cuánto hacer mantenimiento a tu refrigerador Samsung", "Unos hábitos simples y una revisión periódica ayudan a que el refrigerador dure más y gaste menos.", "tecnico-samsung-visita-a-domicilio-2",
  [("En casa", ["Limpia los sellos de las puertas con un paño húmedo y revisa que cierren bien.", "No llenes el refrigerador de más: el aire necesita circular.", "Cambia el filtro de agua según indique el manual de tu modelo."]),
   ("Con el técnico", ["Limpieza del condensador y de la zona del compresor.", "Revisión de sellos, desagüe y ventilador.", "Comprobación de temperaturas y del dispensador."]),
   ("Señales para llamar antes", ["El refrigerador no enfría como antes o el congelador forma mucho hielo.", "Hay agua dentro o debajo del equipo.", "Aparece un código en el panel o el ruido cambió."])],
  [("¿Cada cuánto conviene la revisión?", "Una vez al año es una pauta razonable, o antes si notas alguna señal."), ("¿Puedo limpiar el condensador yo mismo?", "Depende del modelo; si no estás seguro, es mejor que lo haga el técnico.")]),
 ("guia-como-limpiar-el-filtro-de-tu-aire-acondicionado-samsung", "Cómo limpiar el filtro de tu aire acondicionado Samsung", "Los filtros sucios hacen que el aire enfríe menos y que el equipo gaste más.", "tecnico-samsung-visita-a-domicilio-3",
  [("Antes de empezar", ["Apaga el aire y baja el automático.", "Abre la tapa frontal de la unidad interior con cuidado.", "Retira los filtros sin forzarlos."]),
   ("Limpieza", ["Aspira el polvo o enjuaga los filtros con agua tibia.", "Déjalos secar a la sombra, sin sol directo.", "Colócalos de nuevo y cierra la tapa."]),
   ("Cuándo llamar al técnico", ["El aire sigue sin enfriar con los filtros limpios.", "La unidad interior gotea agua.", "Aparece un código en la unidad interior."])],
  [("¿Cada cuánto limpio los filtros?", "Con uso diario, cada dos a cuatro semanas es una pauta común."), ("¿Puedo mojar el serpentín?", "No: el serpentín debe limpiarlo el técnico.")]),
 ("guia-cuando-llamar-al-tecnico-por-un-codigo-de-error-samsung", "Cuándo llamar al técnico por un código de error Samsung", "Un código en la pantalla es una pista, no una sentencia. Esto puedes revisar antes de pedir la visita.", "asesora-servicio-tecnico-samsung-por-telefono",
  [("Qué hacer primero", ["Anota el código tal como aparece en la pantalla.", "Apaga el equipo, desconéctalo unos minutos y vuelve a encenderlo.", "Revisa lo básico: llave de agua abierta, puerta bien cerrada, carga repartida."]),
   ("Cuándo pedir la visita", ["Si el código vuelve a aparecer después de reiniciar.", "Si hay agua, humo, olor a quemado o ruidos fuertes.", "Si el equipo se apaga solo o no vuelve a encender."]),
   ("Qué enviarnos por WhatsApp", ["El código y una foto de la pantalla.", "El modelo del equipo, de la etiqueta.", "Tu comuna, para coordinar la visita."])],
  [("¿Los códigos significan lo mismo en todos los modelos?", "No siempre. Algunos se repiten entre modelos, pero el significado exacto está en el manual del tuyo."), ("¿Qué pasa si ignoro el código?", "Algunas fallas empeoran si se sigue usando el equipo, así que conviene revisarlo.")]),
 ("guia-que-informacion-dar-al-tecnico-samsung-en-la-primera-visita", "Qué información dar al técnico Samsung antes de la primera visita", "Con algunos datos llegamos mejor preparados y la visita rinde más.", "asesora-atendiendo-cliente-en-mostrador",
  [("Datos del equipo", ["El tipo de equipo: refrigerador, lavadora, secadora, aire, cocina, lavavajillas o microondas.", "El modelo de la etiqueta, en foto.", "Hace cuánto lo compraste, si lo sabes."]),
   ("La falla", ["Qué hace o qué no hace el equipo.", "El código que aparece, si hay uno.", "Desde cuándo pasa y si fue después de algo, como un corte de luz."]),
   ("La visita", ["Tu comuna y dirección.", "Los días y las franjas en que puedes recibir al técnico.", "Quién va a estar en casa durante la revisión."])],
  [("¿Debo tener el equipo despejado?", "Sí, ayuda que el técnico pueda moverlo y acceder a la parte de atrás."), ("¿Puedo estar presente en la revisión?", "Sí, y es lo recomendado: el técnico te explica lo que encuentra.")]),
 ("guia-que-hacer-si-tu-refrigerador-samsung-deja-de-enfriar", "Qué hacer si tu refrigerador Samsung deja de enfriar", "Antes de llamar al técnico, hay revisiones sencillas que puedes hacer sin riesgo.", "tecnico-samsung-visita-a-domicilio-1",
  [("Revisiones rápidas", ["Confirma que esté enchufado y que el automático tenga energía.", "Mira que el panel no esté en un modo de ahorro o demostración.", "Revisa que las puertas cierren bien y que el sello no esté roto.", "No tapes las salidas de aire con alimentos."]),
   ("Lo que no debes hacer", ["No desarmes cubiertas ni toques el compresor.", "No saques y pongas el enchufe varias veces seguidas.", "No dejes la puerta abierta para ver si enfría."]),
   ("Cuándo llamar al técnico", ["Si todo lo anterior está bien y sigue sin enfriar.", "Si oyes golpeteos fuertes o el motor arranca y se apaga seguido.", "Si hay agua o hielo que no se va."])],
  [("¿Cuánto tarda en volver a enfriar?", "Depende de la causa. Si fue una puerta mal cerrada, en unas horas. Si hay una falla, hay que revisarla."), ("¿Pierdo los alimentos?", "Si el refrigerador lleva horas sin enfriar, revisa su estado antes de consumirlos.")]),
]
GPROD = {"bomba": "lav", "pelusa": "sec", "refrigerador": "ref", "aire": "air", "modelo": "gen", "codigo": "gen"}
def gfig(i, k, hero_name, slug=""):
    key = next((v for kk, v in GPROD.items() if kk in slug), "gen")
    if k == 1 and key != "gen": n, alt = EQ[key]["prod"], EQ[key]["prod_alt"] + " en Santiago"
    else:
        n = next(x for x in heros_rot[(i * 2 + k * 3) % len(heros_rot):] + heros_rot if x != hero_name); alt = HALT[n]
    return '<figure style="margin:0 0 14px">' + img(n, alt, st="width:min(100%,520px);height:auto;border-radius:14px;display:block") + "</figure>"
for i, (slug, h1, lead, himg, secs, faqs) in enumerate(GUIAS):
    url = f"{DOM}/samsung/{slug}/"; title = f"{h1} | Samsung Santiago"[:66]; desc = mkdesc(lead, " Servicio técnico Samsung a domicilio en Santiago.")
    main = (hero(h1, lead, himg, HALT[himg], "Samsung · Guía") +
            f'<div class="w bc"><a href="/">Servicio técnico Samsung en Santiago</a> › <a href="/samsung/guias/">Guías</a> › {esc(h1)}</div>' +
            "".join(f'<section class="s{" alt" if k % 2 else ""}"><div class="w"><h2>{esc(h)}</h2>{gfig(i, k, himg, slug)}<ul>' + "".join(f"<li>{esc(x)}</li>" for x in items) + "</ul></div></section>" for k, (h, items) in enumerate(secs)) +
            f'<section class="s"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(faqs + GEN_FAQ)}</div></section>'
            f'<section class="s alt"><div class="w"><h2>Más información</h2>' + pills([("/samsung/guias/", "Todas las guías"), (HUB, "Búsquedas frecuentes"), ("/samsung/codigos-de-error/", "Códigos de error"), ("/samsung/fallas/", "Fallas frecuentes"), ("/samsung/cuanto-cuesta-la-reparacion/", "Cuánto cuesta la reparación")]) +
            f'<p><a class="btn" href="{wa_link()}" target="_blank" rel="noopener">Pedir visita por WhatsApp</a></p></div></section></main>')
    ld = ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Guías", DOM + "/samsung/guias/"), (h1, url)], faqs + GEN_FAQ)
    write(slug, shell(url, title, desc, main, ld)); urls.append(url); guias_urls.append((f"/samsung/{slug}/", h1))

# ---------------------------------------------------------------- Región Metropolitana
url = f"{DOM}/samsung/region-metropolitana/"; title = "Servicio técnico Samsung en la Región Metropolitana de Santiago"
desc = mkdesc("Atendemos a domicilio las 52 comunas de la Región Metropolitana: oriente, centro, norte, poniente y sur de Santiago.")
sec_blocks = ""
for k, (sk, (nom, txt, lst)) in enumerate(SECTORES_CL.items()):
    items = [(f"/samsung/servicio-tecnico-{c}/", f"Servicio técnico Samsung en {COM[c]}") for c in lst if c in COM]
    if items: sec_blocks += f'<section class="s{" alt" if k % 2 else ""}"><div class="w"><h2>Servicio técnico Samsung en {esc(nom)}</h2><p>{esc(txt)}</p>' + pills(items) + "</div></section>"
main = (hero("Servicio técnico Samsung en la Región Metropolitana", "Las 52 comunas de Santiago con un mismo servicio a domicilio para tus equipos Samsung.", "tecnico-saluda-al-cliente-en-su-casa", HALT["tecnico-saluda-al-cliente-en-su-casa"]) +
        '<div class="w bc"><a href="/">Servicio técnico Samsung en Santiago</a> › Región Metropolitana</div>' + sec_blocks +
        f'<section class="s"><div class="w"><h2>Preguntas frecuentes</h2>{faq_html(GEN_FAQ)}</div></section></main>')
write("region-metropolitana", shell(url, title, desc, main, ld_page(url, title, desc, [("Inicio", DOM + "/"), ("Región Metropolitana", url)], GEN_FAQ, service="Servicio técnico Samsung a domicilio"))); urls.append(url)

# ---------------------------------------------------------------- búsquedas populares en todas las páginas + portada
POP = ["servicio-tecnico-samsung-santiago", "tecnico-samsung-santiago", "tecnico-samsung-a-domicilio-santiago", "servicio-tecnico-samsung-cerca-de-mi-santiago", "telefono-servicio-tecnico-samsung-santiago",
       "reparacion-refrigerador-samsung-santiago", "reparacion-lavadora-samsung-santiago", "reparacion-secadora-samsung-santiago", "reparacion-aire-acondicionado-samsung-santiago", "reparacion-lavavajillas-samsung-santiago",
       "refrigerador-samsung-no-enfria-santiago", "lavadora-samsung-error-5e-santiago", "lavadora-samsung-no-centrifuga-santiago", "secadora-samsung-no-seca-bien-santiago", "aire-acondicionado-samsung-no-enfria-santiago",
       "lavavajillas-samsung-no-drena-santiago", "refrigerador-samsung-codigo-de-error-santiago", "horno-samsung-no-calienta-santiago", "mantenimiento-refrigerador-samsung-santiago", "centro-de-servicio-samsung-santiago"]
assert all(s in P for s in POP), [s for s in POP if s not in P]
bloque_pie = ('<section class="s alt" id="busquedas-populares"><div class="w"><h2>Búsquedas populares en Santiago</h2>' +
              pills([(f"{HUB}{s}/", LBL[s]) for s in POP] + [(HUB, "Ver todas las búsquedas"), ("/samsung/region-metropolitana/", "Región Metropolitana")]) + "</div></section>")
bloque_home = ('<section class="s alt" id="lo-que-mas-buscan"><div class="w"><h2>Lo que más buscan en Santiago</h2><p>Frases como las escribe la gente: elige la tuya y ve directo a la página que la responde.</p>' +
               pills([(f"{HUB}{s}/", LBL[s]) for s in TERM_ORDER]) + f'<p><a class="btn o" href="{HUB}">Ver todas las búsquedas</a></p></div></section>')
nuevos = 0
for f in OUT.rglob("index.html"):
    t = f.read_text(encoding="utf-8")
    if "id=\"busquedas-populares\"" in t or "id=\"lo-que-mas-buscan\"" in t or "<footer" not in t: continue
    if f == OUT / "index.html":
        k = '<section class="s alt" id="preguntas-santiago">'
        assert k in t; t = t.replace(k, bloque_home + k, 1)
    else:
        t = t.replace("<footer>", bloque_pie + "<footer>", 1)
    f.write_text(t, encoding="utf-8"); nuevos += 1
g = W / "guias" / "index.html"; t = g.read_text(encoding="utf-8")
k = '<section class="band"'
assert k in t
t = t.replace(k, '<section class="s alt"><div class="w"><h2>Guías prácticas</h2>' + pills(guias_urls + [(HUB, "Búsquedas frecuentes")]) + "</div></section>" + k, 1)
g.write_text(t, encoding="utf-8")

# ---------------------------------------------------------------- bloques "Lo que buscan en {comuna}"
BY_EQ = {e: [s for s in TERM_ORDER if P[s]["eq"] == e and not s.startswith(("reparacion-", "tecnico-", "mantenimiento-", "cuanto-"))] for e in EQ}
PAGEEQ = {EQ[e]["pg"]: e for e in EQ if e != "gen"}
nb = 0
for z, nom in COM.items():
    for pg_ in [f"servicio-tecnico-{z}"] + [f"{pg}-{z}" for pg in PAGEEQ]:
        f = W / pg_ / "index.html"
        if not f.exists(): continue
        t = f.read_text(encoding="utf-8")
        if 'id="buscan-en-comuna"' in t or "</main>" not in t: continue
        eq = next((e for pg, e in PAGEEQ.items() if pg_ == f"{pg}-{z}"), None)
        otros = [(f"/samsung/{pg}-{z}/", f"{EQ[e]['pl'].capitalize()} Samsung en {nom}") for pg, e in PAGEEQ.items() if pg_ != f"{pg}-{z}" and exists(f"{pg}-{z}")]
        fallas = [(f"{HUB}{s}/", LBL[s].replace(" Santiago", f" {nom}")) for s in (BY_EQ[eq][:5] if eq else BY_EQ["ref"][:2] + BY_EQ["lav"][:2] + BY_EQ["sec"][:1] + BY_EQ["air"][:1])]
        blk = (f'<section class="s alt" id="buscan-en-comuna"><div class="w"><h2>Lo que buscan en {esc(nom)}</h2><p>Frases como las escribe la gente en {esc(nom)}: elige la tuya y ve a la página que la responde.</p>' +
               pills([(f"{HUB}tecnico-samsung-a-domicilio-santiago/", f"técnico Samsung a domicilio en {nom}"), (f"{HUB}servicio-tecnico-samsung-cerca-de-mi-santiago/", f"servicio técnico Samsung cerca de mí en {nom}")] + fallas + otros[:6]) + "</div></section>")
        t = t.replace("</main>", blk + "</main>", 1); f.write_text(t, encoding="utf-8"); nb += 1

# ---------------------------------------------------------------- sitemap y llms.txt
sm = OUT / "sitemap-samsung.xml"; s = sm.read_text(encoding="utf-8")
s = s.replace("</urlset>", "".join(f"<url><loc>{u}</loc><lastmod>{HOY}</lastmod><priority>{'0.7' if '/busquedas/' in u else '0.6'}</priority></url>" for u in urls) + "</urlset>"); sm.write_text(s, encoding="utf-8")
ll = OUT / "llms.txt"
if ll.exists():
    ll.write_text(ll.read_text(encoding="utf-8").rstrip() + f"\n\n## Búsquedas frecuentes\n- [Índice de búsquedas sobre servicio técnico Samsung en Santiago]({DOM}{HUB})\n- [Región Metropolitana]({DOM}/samsung/region-metropolitana/)\n", encoding="utf-8")
print(len(urls), "páginas nuevas;", nuevos, "páginas con bloque de búsquedas;", nb, "bloques de comuna")
