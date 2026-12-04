# -*- coding: utf-8 -*-
"""Datos del sitio de instalación de nevecones en Cali (Google Ads + SEO). Sin precios."""
DOM = "https://instalacionnevecones.com"          # dominio provisional: cámbialo aquí y regenera
NOMBRE = "Instalación de Nevecones Cali"
TEL, WA = "301 381 0242", "573013810242"
GTM = "GTM-XXXXXXX"                                 # tu contenedor de Google Tag Manager (opcional)
GSC = ""                                            # etiqueta de Search Console (contenido de la meta)
ZONAS = ["Ciudad Jardín", "Pance", "Valle del Lili", "San Fernando", "Granada", "Tequendama", "Versalles", "Santa Mónica", "Cañasgordas", "El Ingenio", "Chipichape", "Menga", "Limonar", "San Antonio", "Normandía"]
MUNICIPIOS = ["Jamundí", "Yumbo", "Palmira"]

# slug, nombre, modelos habituales (genérico y verdadero), nota de marca, 3 detalles prácticos propios, pregunta propia
MARCAS = [
 dict(s="samsung", n="Samsung", mod="French Door, Side by Side y los de pantalla en la puerta", color="#1428a0",
      nota="Los nevecones Samsung de varias puertas suelen traer dispensador de agua y hielo, y en muchos modelos la conexión de agua con su filtro interno.",
      det=["Revisamos que el filtro y la conexión de agua del dispensador queden bien asentados antes de encender.", "Nivelamos las patas para que las puertas cierren solas y el dispensador no gotee.", "Si el modelo lleva pantalla o conexión Wi-Fi, te dejamos el equipo encendido y funcionando antes de irnos."],
      q=("¿Instalan nevecones Samsung con dispensador de agua y hielo?", "Sí. Conectamos la entrada de agua, revisamos el filtro, purgamos la línea y verificamos que el dispensador y el hielo funcionen sin fugas.")),
 dict(s="lg", n="LG", mod="Door-in-Door, InstaView, French Door y Side by Side", color="#a50034",
      nota="Los nevecones LG de varias puertas (Door-in-Door, InstaView y Side by Side) pesan bastante y suelen tener puertas anchas: por eso conviene medir el acceso antes de entrarlos.",
      det=["Medimos el recorrido (puerta, pasillo, ascensor o escalera) antes del traslado para saber si hay que retirar las puertas.", "Conectamos la línea de agua del dispensador y purgamos el filtro nuevo.", "Dejamos el equipo nivelado y con el espacio de ventilación que pide el fabricante."],
      q=("¿Pueden instalar un nevecón LG si no pasa por la puerta?", "Muchas veces sí: en varios modelos se retiran las puertas para pasar el cuerpo del equipo, y luego se montan de nuevo y se revisa el cierre. Escríbenos con el modelo y las medidas del acceso.")),
 dict(s="whirlpool", n="Whirlpool", mod="Side by Side y French Door", color="#8a5a00",
      nota="Whirlpool tiene nevecones side by side y French Door con dispensador; la instalación se centra en la toma de agua, el nivelado y la ventilación.",
      det=["Verificamos la toma de agua y el filtro del dispensador antes de enchufar.", "Ajustamos nivelación y separación de paredes para que el compresor trabaje con ventilación.", "Probamos puertas, luz interior y dispensador al terminar."],
      q=("¿Instalan Whirlpool side by side nuevos?", "Sí. Entramos el equipo, lo ubicamos, conectamos agua si tiene dispensador, nivelamos y lo dejamos funcionando.")),
 dict(s="mabe", n="Mabe", mod="Side by Side, French Door y de varias puertas", color="#0b3d91",
      nota="Mabe es una marca muy común en hogares de Cali; sus equipos grandes con dispensador necesitan buena conexión de agua y nivelación.",
      det=["Revisamos el punto de agua y la manguera antes de conectar.", "Nivelamos y ajustamos las puertas para que sellen bien.", "Te explicamos el primer encendido y los tiempos de enfriamiento."],
      q=("¿Instalan nevecones Mabe con dispensador?", "Sí. Instalamos el equipo, conectamos el agua, purgamos la línea y comprobamos que no haya fugas.")),
 dict(s="haceb", n="Haceb", mod="neveras grandes de varias puertas", color="#d71920",
      nota="Haceb es una marca colombiana; en sus equipos grandes cuidamos la conexión de agua (si el modelo la trae), el nivelado y la ventilación.",
      det=["Confirmamos si tu modelo trae conexión de agua y la instalamos con su filtro.", "Nivelamos y revisamos el cierre de las puertas.", "Probamos el funcionamiento antes de despedirnos."],
      q=("¿Instalan neveras Haceb grandes?", "Sí. Escríbenos con el modelo y te decimos qué incluye la instalación en tu caso.")),
 dict(s="electrolux", n="Electrolux", mod="Side by Side, French Door y de varias puertas", color="#041e42",
      nota="Los equipos Electrolux grandes con dispensador requieren buena toma de agua y espacio de ventilación; los instalamos y los dejamos funcionando.",
      det=["Revisamos la toma de agua y el filtro.", "Ubicamos y nivelamos con la ventilación que pide el equipo.", "Verificamos puertas, dispensador y funcionamiento."],
      q=("¿Instalan Electrolux side by side?", "Sí, con conexión de agua si el equipo la tiene. Cuéntanos el modelo por WhatsApp.")),
 dict(s="general-electric", n="General Electric", mod="Side by Side y French Door", color="#005eb8",
      nota="Los nevecones General Electric (GE Appliances) son equipos grandes y pesados; planificamos el acceso y la conexión de agua antes de entrarlos.",
      det=["Medimos el acceso para decidir si hay que retirar puertas.", "Conectamos el agua del dispensador y purgamos el filtro.", "Nivelamos y comprobamos que cierre y enfríe correctamente."],
      q=("¿Instalan nevecones General Electric?", "Sí. Revisamos el acceso, instalamos, conectamos el agua y lo dejamos funcionando.")),
 dict(s="frigidaire", n="Frigidaire", mod="Side by Side y French Door", color="#c8102e",
      nota="Frigidaire tiene nevecones side by side y French Door con dispensador; los instalamos con su conexión de agua y filtro.",
      det=["Revisamos toma de agua, manguera y filtro.", "Ubicamos y nivelamos el equipo.", "Probamos dispensador, hielo y cierre de puertas."],
      q=("¿Instalan Frigidaire con dispensador?", "Sí. Conectamos el agua, purgamos y probamos el dispensador.")),
 dict(s="bosch", n="Bosch", mod="French Door y Side by Side", color="#c8102e",
      nota="Los nevecones Bosch suelen ser equipos grandes y de diseño integrado a la cocina; cuidamos el nivelado, el espacio de ventilación y la conexión de agua.",
      det=["Verificamos medidas del nicho o espacio antes de entrar el equipo.", "Conectamos el agua si el modelo la trae.", "Nivelamos y dejamos puertas y cajones alineados."],
      q=("¿Instalan nevecones Bosch?", "Sí. Escríbenos con el modelo y las medidas del espacio para planear la instalación.")),
 dict(s="hisense", n="Hisense", mod="Side by Side y French Door", color="#00a19c",
      nota="Hisense ofrece nevecones side by side y French Door; los instalamos con conexión de agua si el modelo la trae.",
      det=["Revisamos el punto de agua y el filtro del dispensador.", "Nivelamos y ajustamos las puertas.", "Verificamos funcionamiento antes de irnos."],
      q=("¿Instalan Hisense side by side?", "Sí. Instalamos, conectamos el agua si aplica y lo dejamos funcionando.")),
 dict(s="midea", n="Midea", mod="Side by Side y French Door", color="#00a0e9",
      nota="Midea tiene nevecones side by side y French Door; la instalación cubre ubicación, nivelado y, si aplica, la conexión de agua.",
      det=["Confirmamos si tu modelo lleva dispensador de agua.", "Nivelamos y revisamos el sellado de puertas.", "Probamos que enfríe y funcione bien."],
      q=("¿Instalan nevecones Midea?", "Sí. Cuéntanos el modelo y te decimos qué incluye la instalación.")),
 dict(s="challenger", n="Challenger", mod="neveras de varias puertas", color="#e30613",
      nota="Challenger es una marca colombiana; en sus equipos grandes revisamos conexión de agua (si el modelo la trae), nivelado y ventilación.",
      det=["Confirmamos si el modelo trae conexión de agua.", "Nivelamos y revisamos puertas.", "Probamos funcionamiento al terminar."],
      q=("¿Instalan neveras Challenger?", "Sí. Escríbenos con el modelo para coordinar la instalación.")),
]
