# Instalación de cada filtro LG: pasos, respuesta rápida (para buscadores y asistentes de IA), errores comunes y preguntas.
# Textos propios. Donde el procedimiento exacto cambia según el modelo de nevera, se dice que se siga el manual.


def _interno(corto, ref, donde):
    return dict(
        corto=corto, tiempo="PT5M", tiempo_txt="2 a 5 minutos", herr="Ninguna. Solo un paño para secar un poco de agua.",
        rapida=f"El filtro {corto} ({ref}) se cambia en unos minutos y sin herramientas: gira el filtro viejo un cuarto de vuelta hacia la izquierda y sácalo, coloca el nuevo y gíralo hacia la derecha hasta que quede firme, deja correr agua unos minutos y reinicia el aviso del filtro. En algunos modelos el movimiento cambia; sigue el manual de tu nevera.",
        pasos=[
            ("Ubica el filtro", donde + " No necesitas desenchufar la nevera."),
            ("Saca el filtro viejo", "Gíralo un cuarto de vuelta hacia la izquierda (en contra de las manecillas del reloj) hasta que se suelte y tira de él hacia ti, en línea recta. Puede salir un poco de agua: ten un paño a mano."),
            ("Prepara el filtro nuevo", "Sácalo de su empaque y quita las tapas o sellos de protección de las puntas."),
            ("Colócalo", "Alinea el filtro con las marcas del compartimento, empújalo con suavidad y gíralo hacia la derecha hasta que quede firme y trabado."),
            ("Purga el aire", "Deja correr agua del dispensador unos minutos, hasta que salga clara y sin burbujas. Los primeros litros se botan."),
            ("Reinicia el aviso", "Mantén presionado unos 3 segundos el botón del filtro de agua (o «Reset filter») del panel, hasta que la luz se apague. Si tu modelo funciona distinto, mira el manual."),
        ],
        errores=["Forzar el filtro sin alinear las marcas.", "No purgar el aire: el agua sale con burbujas o a golpes.", "Olvidar reiniciar el aviso, y que la luz siga encendida.", "Comprar una referencia que no es la de tu nevera: confirma el modelo en su etiqueta."],
        faq=[(f"¿Cuánto se demora en cambiar el filtro {corto}?", "Entre 2 y 5 minutos, contando la purga del agua."),
             (f"¿Necesito técnico o herramientas para instalar el {corto}?", "No. Se saca y se coloca con las manos."),
             ("¿Tengo que cerrar la llave del agua?", "En la mayoría de los modelos no hace falta. Si tu manual lo indica, ciérrala."),
             (f"¿Para qué lado se gira el filtro {corto}?", "En muchos modelos, hacia la izquierda para sacarlo y hacia la derecha para fijarlo, siguiendo las marcas del filtro y del compartimento. Si tu nevera es distinta, mira el manual.")])


_DONDE_ARRIBA = "En muchos nevecones LG está dentro de la nevera, arriba y hacia un lado. Si no lo ves, revisa el manual de tu modelo."
_DONDE_ABAJO = "En algunos nevecones LG está dentro de la nevera, arriba y hacia un lado, y en otros va abajo, detrás de la rejilla frontal. Revisa el manual de tu modelo."

INST = {
    "lt1000p": _interno("LT1000P", "ADQ74793501", _DONDE_ARRIBA),
    "lt700p": _interno("LT700P", "ADQ36006101", _DONDE_ARRIBA),
    "lt800p": _interno("LT800P", "ADQ73613401", _DONDE_ARRIBA),
    "lt500p": _interno("LT500P", "5231JA2002A", _DONDE_ABAJO),
    "lt600p": _interno("LT600P", "5231JA2006", _DONDE_ABAJO),
    "ext": dict(
        corto="Externo", tiempo="PT20M", tiempo_txt="15 a 30 minutos", herr="Según el kit: a veces un cortador de manguera o tijera, y un paño.",
        rapida="El filtro externo ADQ73693903 se conecta en la manguera de agua del nevecón: cierra la llave de paso, conecta el filtro respetando la flecha del flujo, abre la llave despacio, revisa que no haya fugas y deja correr agua unos minutos para purgar el aire.",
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
    ("¿Cómo se instala el filtro de agua de una nevera LG?", "En los filtros internos (LT1000P, LT700P, LT800P, LT500P y LT600P) se gira el filtro viejo un cuarto de vuelta y se saca, se coloca el nuevo girándolo hasta que quede firme, se deja correr agua unos minutos y se reinicia el aviso del filtro. El externo se conecta en la manguera de agua. Si tu modelo funciona distinto, mira el manual."),
    ("¿Necesito un técnico para cambiar el filtro?", "No. Los filtros internos se cambian con las manos en unos minutos. El externo puede pedir un cortador de manguera, según el kit."),
    ("¿Cómo reinicio la luz del filtro después de cambiarlo?", "Mantén presionado unos 3 segundos el botón del filtro de agua (o «Reset filter») del panel. Si tu nevera funciona distinto, mira el manual."),
    ("¿Por qué sale agua con burbujas después de cambiar el filtro?", "Es aire dentro del filtro nuevo. Deja correr agua del dispensador unos minutos hasta que salga clara y sin burbujas."),
    ("¿Cada cuánto se cambia el filtro de agua de la nevera LG?", "Cada 6 meses o cuando el aviso de tu nevera lo indique."),
]
