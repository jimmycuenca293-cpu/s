# Instalación de cada filtro: pasos, respuesta rápida (para buscadores y asistentes de IA), errores comunes y preguntas.
# Textos propios. Donde el procedimiento exacto cambia según el modelo, se dice que se siga el manual de la nevera.

INST = {
    "cin": dict(
        corto="HAF-CIN", tiempo="PT5M", tiempo_txt="2 a 5 minutos", herr="Ninguna. Solo un paño para secar un poco de agua.",
        rapida="El filtro HAF-CIN DA29-00020B se instala en unos minutos y sin herramientas: gira el filtro viejo hacia la izquierda para sacarlo, coloca el nuevo alineando las marcas, gíralo hacia la derecha hasta que quede firme, deja correr agua unos minutos y reinicia el aviso del filtro.",
        pasos=[
            ("Ubica el filtro", "En muchos nevecones Samsung está dentro de la nevera, arriba y hacia un lado. Si no lo ves, revisa el manual de tu modelo. No necesitas desenchufar la nevera."),
            ("Saca el filtro viejo", "Gíralo hacia la izquierda (en contra de las manecillas del reloj) hasta que se suelte y tira de él hacia ti, en línea recta. Puede salir un poco de agua: ten un paño a mano."),
            ("Prepara el filtro nuevo", "Sácalo de su empaque y quita las tapas o sellos de protección de las puntas."),
            ("Colócalo", "Alinea las marcas del filtro con las del compartimento, empújalo con suavidad y gíralo hacia la derecha hasta que quede firme."),
            ("Purga el aire", "Deja correr agua del dispensador unos minutos, hasta que salga clara y sin burbujas. Los primeros litros se botan."),
            ("Reinicia el aviso", "Mantén presionado el botón de reinicio del filtro (Filter Reset) unos 3 segundos, hasta que la luz se apague. Si tu modelo no lo tiene, mira el manual."),
        ],
        errores=["Forzar el filtro sin alinear las marcas.", "No purgar el aire: el agua sale con burbujas o a golpes.", "Olvidar reiniciar el aviso, y que la luz siga encendida.", "Comprar una referencia que no es la de tu nevera: confírmala antes en el buscador."],
        faq=[("¿Cuánto se demora en cambiar el filtro HAF-CIN?", "Entre 2 y 5 minutos, contando la purga del agua."),
             ("¿Necesito técnico o herramientas para instalar el HAF-CIN?", "No. Se saca y se coloca girándolo con las manos."),
             ("¿Tengo que cerrar la llave del agua?", "En la mayoría de los modelos no hace falta. Si tu manual lo indica, ciérrala."),
             ("¿Para qué lado se gira el filtro HAF-CIN?", "Hacia la izquierda para sacarlo y hacia la derecha para fijarlo, siguiendo las marcas del filtro y del compartimento.")]),
    "qin": dict(
        corto="HAF-QIN", tiempo="PT5M", tiempo_txt="2 a 5 minutos", herr="Ninguna. Solo un paño para secar un poco de agua.",
        rapida="El filtro HAF-QIN DA97-17376B es cuadrado y se instala sin girar: tira del filtro viejo hacia ti en línea recta, empuja el nuevo recto hasta que quede firme, deja correr agua unos minutos y reinicia el aviso del filtro.",
        pasos=[
            ("Ubica el filtro", "Está dentro de la nevera. Si no lo encuentras, revisa el manual o la tabla de compatibilidad de tu modelo. No necesitas desenchufar la nevera."),
            ("Saca el filtro viejo", "Si tu modelo tiene una pestaña o seguro, suéltalo primero. Luego tira del filtro hacia ti, en línea recta y sin girarlo. Puede salir un poco de agua."),
            ("Prepara el filtro nuevo", "Sácalo de su empaque y quita las tapas o sellos de protección."),
            ("Colócalo", "Empújalo recto y con firmeza dentro del compartimento, sin girarlo, hasta que quede bien asentado."),
            ("Purga el aire", "Deja correr agua del dispensador unos minutos, hasta que salga clara y sin burbujas."),
            ("Reinicia el aviso", "Mantén presionado el botón de reinicio del filtro (Filter Reset) unos 3 segundos, hasta que la luz se apague. Si tu modelo no lo tiene, mira el manual."),
        ],
        errores=["Intentar girarlo: este filtro se coloca con un empuje recto.", "No empujarlo hasta el fondo, y que gotee.", "No purgar el aire.", "Olvidar reiniciar el aviso."],
        faq=[("¿Cuánto se demora en cambiar el filtro HAF-QIN?", "Entre 2 y 5 minutos, contando la purga del agua."),
             ("¿El filtro HAF-QIN se gira o se empuja?", "Se empuja recto, sin girar."),
             ("¿Necesito técnico o herramientas para instalar el HAF-QIN?", "No. Se cambia con las manos."),
             ("¿Qué hago si el HAF-QIN gotea después de instalarlo?", "Sácalo y vuelve a colocarlo empujándolo recto hasta el fondo. Si sigue goteando, escríbenos por WhatsApp.")]),
    "ext": dict(
        corto="Externo", tiempo="PT20M", tiempo_txt="15 a 30 minutos", herr="Según el kit: a veces un cortador de manguera o tijera, y un paño.",
        rapida="El filtro externo DA29-10105J se conecta en la manguera de agua del nevecón: cierra la llave de paso, conecta el filtro respetando la flecha del flujo, abre la llave despacio, revisa que no haya fugas y deja correr agua unos minutos.",
        pasos=[
            ("Cierra el agua", "Cierra la llave de paso del agua que alimenta la nevera. Si debes mover la nevera para llegar a la manguera, desconéctala de la corriente primero."),
            ("Ubica la manguera", "Es la manguera de agua que entra a la nevera, normalmente por la parte de atrás o por abajo."),
            ("Prepara el punto de conexión", "Según tu kit, el filtro se conecta con acople rápido o requiere un corte recto y limpio de la manguera. Sigue las instrucciones de la caja."),
            ("Conecta el filtro", "Respeta la flecha del filtro: debe apuntar en el sentido del flujo del agua, hacia la nevera."),
            ("Revisa los conectores", "Asegúrate de que queden firmes y bien ajustados."),
            ("Abre el agua despacio", "Abre la llave poco a poco y mira los conectores unos minutos: deben quedar secos."),
            ("Purga el aire", "Deja correr agua del dispensador unos minutos, hasta que salga clara y sin burbujas."),
        ],
        errores=["Poner el filtro al revés, con la flecha contra el flujo.", "No cerrar la llave antes de desconectar la manguera.", "Dejar un conector flojo y que haya fugas.", "No purgar el aire."],
        faq=[("¿Cuánto se demora en instalar el filtro externo?", "Entre 15 y 30 minutos, según el acceso a la manguera."),
             ("¿Para qué lado va la flecha del filtro externo?", "En el sentido del flujo del agua: hacia la nevera."),
             ("¿Necesito herramientas para el filtro externo?", "Según el kit: a veces un cortador de manguera o una tijera."),
             ("¿Qué hago si hay una fuga?", "Cierra la llave de paso y revisa que los conectores estén bien ajustados. Si sigue, escríbenos por WhatsApp.")]),
}

# Preguntas generales sobre instalación (portada, página de preguntas frecuentes y archivo para IA)
FAQ_INST = [
    ("¿Cómo se instala el filtro de agua de una nevera Samsung?", "En los filtros internos (HAF-CIN y HAF-QIN) se saca el filtro viejo, se coloca el nuevo, se deja correr agua unos minutos y se reinicia el aviso del filtro. El HAF-CIN se gira y el HAF-QIN se empuja recto. El filtro externo se conecta en la manguera de agua."),
    ("¿Necesito un técnico para cambiar el filtro?", "No. Los filtros internos se cambian con las manos en unos minutos. El externo puede pedir un cortador de manguera, según el kit."),
    ("¿Cómo reinicio la luz del filtro después de cambiarlo?", "Mantén presionado el botón de reinicio del filtro (Filter Reset) unos 3 segundos. Si tu nevera no lo tiene, mira el manual."),
    ("¿Por qué sale agua con burbujas después de cambiar el filtro?", "Es aire dentro del filtro nuevo. Deja correr agua del dispensador unos minutos hasta que salga clara y sin burbujas."),
    ("¿Cada cuánto se cambia el filtro de agua de la nevera Samsung?", "Cada 6 meses o cuando el aviso de tu nevera lo indique."),
]
