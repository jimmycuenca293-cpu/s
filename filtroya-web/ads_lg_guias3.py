# Guías de información esencial (calidad del agua, certificaciones, derechos del consumidor, primer uso). Se ejecuta dentro de ads_lg_paginas.py.
_G3 = []


def _g(sl, titulo, desc, resumen, cuerpo, preg):
    _G3.append((sl, titulo, desc, resumen, cuerpo, preg))


_L = lambda h, t: f'<a href="{h}">{t}</a>'

_g("que-significa-nsf-ansi-42-53-401-filtro-agua",
   "Qué significan NSF/ANSI 42, 53 y 401 en un filtro de agua para nevera",
   "Guía clara de las normas NSF/ANSI 42, 53 y 401: qué mide cada una, cómo leer el empaque de tu filtro LG y qué no debes asumir.",
   "NSF/ANSI 42 se refiere a efectos estéticos del agua (sabor y olor a cloro, partículas); la 53, a efectos sobre la salud (por ejemplo, ciertos contaminantes como plomo o quistes, según lo que declare cada filtro); y la 401, a contaminantes incidentales o emergentes. Cada filtro certifica solo lo que dice su empaque o su ficha técnica.",
   _h("Qué es NSF y por qué aparece en el empaque", "NSF International es una organización independiente que prueba y certifica productos. En los filtros de agua para refrigerador verás un sello «NSF» junto a los números de las normas que el fabricante declara cumplir.")
   + _h("Las tres normas más comunes", _ul(["<b>NSF/ANSI 42:</b> efectos estéticos, como el sabor y el olor a cloro y la reducción de partículas.", "<b>NSF/ANSI 53:</b> efectos sobre la salud; cada filtro indica qué sustancias específicas reduce (por ejemplo, plomo o quistes).", "<b>NSF/ANSI 401:</b> contaminantes incidentales o emergentes presentes en cantidades muy pequeñas."]))
   + _h("Cómo leer el empaque de tu filtro", "Busca el número de norma y la lista de sustancias junto al sello. Si una norma no aparece impresa, no la des por hecha. Para confirmar una certificación puedes consultar el sitio de NSF International (enlace al final de esta página) o la ficha técnica del fabricante.")
   + _h("Lo que ninguna certificación garantiza", "Un filtro certificado mejora el agua que pasa por él, pero no reemplaza el mantenimiento: cambia el cartucho cada 6 meses o antes si notas sabor raro o poco caudal. Más detalles en " + _L("cuanto-dura-el-filtro-de-agua-lg.html", "cuánto dura el filtro de agua LG") + ".")
   + _CTA(PS[0]),
   [("¿Todos los filtros de nevera tienen certificación NSF?", "No. Solo los que lo declaran en su empaque o ficha técnica; revisa las normas impresas."), ("¿Qué diferencia hay entre la norma 42 y la 53?", "La 42 trata efectos estéticos (sabor, olor); la 53 trata efectos sobre la salud para sustancias específicas."), ("¿Dónde confirmo una certificación?", "En el empaque, en la ficha técnica del fabricante y en el sitio de NSF International.")])

_g("agua-del-grifo-vs-agua-filtrada-nevera",
   "Agua del grifo vs agua filtrada de la nevera: qué cambia en sabor y olor",
   "Qué hace el filtro de la nevera con el agua del grifo, qué mejora (cloro, sedimentos) y qué no, para decidir cada cuánto cambiarlo.",
   "El filtro de la nevera retiene sedimentos y reduce el cloro que da sabor y olor al agua del grifo, y por eso el agua y el hielo suelen saber mejor. No convierte cualquier agua en potable: si dudas de la calidad del agua de tu edificio, consulta a tu empresa de acueducto.",
   _h("Qué trae el agua del grifo", "Según la ciudad y la red, el agua puede traer cloro (que se usa para desinfectarla), partículas finas y minerales. Eso puede notarse en el sabor, el olor o en un hielo turbio.")
   + _h("Qué mejora el filtro", _ul(["Sabor y olor a cloro.", "Partículas y sedimentos visibles.", "Hielo más claro y con menos olor, cuando el filtro está nuevo."]))
   + _h("Qué no hace", "Un filtro de cartucho no sustituye el tratamiento del acueducto ni garantiza que el agua sea potable. Si tienes dudas sobre la calidad del agua de tu zona, la OMS y las autoridades de salud de tu país publican información de referencia (enlaces al final de la página).")
   + _h("Cuándo cambiarlo", "Si el sabor vuelve, el hielo sale turbio o el caudal baja, probablemente el filtro está saturado. Guía: " + _L("como-saber-si-el-filtro-de-la-nevera-lg-esta-vencido.html", "cómo saber si el filtro está vencido") + ".") + _CTA(PS[1]),
   [("¿El agua filtrada de la nevera es potable?", "El filtro mejora el agua que recibe, pero no la vuelve potable; parte de agua potable de la red."), ("¿Por qué el agua de la nevera sabe distinto?", "Porque el filtro reduce el cloro y las partículas que dan sabor y olor."), ("¿Cuándo debo cambiar el filtro?", "Cada 6 meses de uso normal o antes si notas sabor raro, hielo turbio o poca presión.")])

_g("como-purgar-filtro-nuevo-nevera-lg",
   "Cómo purgar el filtro nuevo de la nevera LG y cuánta agua dejar correr",
   "Después de cambiar el filtro de la nevera LG hay que purgar la línea para sacar el aire y los residuos del cartucho. Paso a paso.",
   "Después de instalar un filtro nuevo, deja correr agua por el dispensador, sin parar, hasta eliminar el aire y los residuos del cartucho; una referencia práctica es unos 6 litros. El agua puede salir con burbujas o ligeramente turbia al principio; es normal y desaparece.",
   _h("Por qué se purga", "El cartucho nuevo y las mangueras tienen aire. Si no lo sacas, el dispensador escupe o gotea, y el agua puede verse turbia al principio.")
   + _h("Paso a paso", _ul(["Instala el filtro hasta que quede firme y alineado.", "Coloca un recipiente grande bajo el dispensador.", "Presiona el dispensador y deja correr agua de forma continua (unos 6 litros, en tandas si el equipo lo requiere).", "Reinicia el aviso del filtro: " + _L("como-reiniciar-el-aviso-del-filtro-de-la-nevera-lg.html", "cómo reiniciar el aviso del filtro LG") + ".", "Desecha el hielo que se hizo antes del cambio."]))
   + _h("Si algo no se ve bien", "Si el agua sigue con burbujas después de varias tandas, o hay goteo junto al filtro, revisa que el cartucho esté bien asentado. Más en " + _L("filtro-de-nevera-lg-gotea-o-tiene-fuga.html", "filtro de nevera LG que gotea") + ".") + _CTA(PS[0]),
   [("¿Cuántos litros hay que purgar?", "Como referencia, unos 6 litros; revisa el manual de tu modelo."), ("¿Es normal que salga agua turbia al inicio?", "Sí, por el aire y los residuos del cartucho; debe aclararse tras la purga."), ("¿Hay que botar el hielo viejo?", "Sí, el que se produjo antes del cambio de filtro.")])

_g("calidad-del-agua-colombia-sedimentos-cloro-dureza",
   "Calidad del agua en Colombia: sedimentos, cloro y dureza y cómo afectan tu filtro",
   "Qué factores del agua de tu ciudad acortan la vida del filtro de la nevera: sedimentos, cloro y dureza, y qué hacer.",
   "La vida útil del filtro depende del agua que recibe: más sedimentos, más cloro o más consumo lo saturan antes de los 6 meses. Si vives en una zona con agua turbia o con obras en la red, conviene revisar el filtro con más frecuencia.",
   _h("Sedimentos", "Son partículas que arrastra la red de agua, sobre todo después de obras o cortes. Saturan el filtro más rápido y bajan el caudal.")
   + _h("Cloro", "Se usa para desinfectar el agua; es lo que suele dar olor y sabor. El filtro lo reduce, pero se va agotando con el uso.")
   + _h("Dureza (minerales)", "El agua con muchos minerales deja incrustaciones con el tiempo en electrodomésticos y mangueras. Un filtro de cartucho de nevera no es un suavizador de agua.")
   + _h("Qué hacer", _ul(["Cambia el filtro antes de los 6 meses si notas sabor raro o poco caudal.", "Si tu edificio tiene tanque, límpialo con la frecuencia que indica la ley y tu administración.", "Consulta a tu empresa de acueducto sobre la calidad del agua de tu sector."])) + "<p>Más en " + _L("cuanto-dura-el-filtro-de-agua-lg.html", "cuánto dura el filtro de agua LG") + ".</p>" + _CTA(PS[2]),
   [("¿El agua de todas las ciudades de Colombia es igual?", "No. Cambia según la fuente, el tratamiento y la red; por eso la vida del filtro varía."), ("¿Un filtro de nevera sirve para agua muy dura?", "Reduce olor, sabor y partículas, pero no es un suavizador de agua."), ("¿Con qué frecuencia cambiarlo si el agua viene turbia?", "Antes de los 6 meses: apenas notes poco caudal o sabor raro.")])

_g("derecho-de-retracto-compras-en-linea-colombia-filtro",
   "Derecho de retracto en compras en línea en Colombia: qué debes saber al comprar un filtro",
   "Qué es el retracto en ventas a distancia en Colombia (Ley 1480 de 2011), en cuántos días se puede ejercer y cómo aplica a un filtro de agua.",
   "En Colombia, las compras por internet tienen derecho de retracto: el consumidor puede devolver el producto dentro de 5 días hábiles contados desde la entrega, según el Estatuto del Consumidor (Ley 1480 de 2011). Verifica la política del vendedor y conserva el producto sellado y sus empaques.",
   _h("Qué es el retracto", "Es el derecho a devolver un producto comprado a distancia (internet, teléfono) y recibir el dinero, sin dar explicaciones, dentro del plazo legal.")
   + _h("Plazo y condiciones", _ul(["5 días hábiles desde la entrega del producto, según la Ley 1480 de 2011.", "El producto debe devolverse en las condiciones en que se recibió, con sus empaques y accesorios.", "El vendedor debe informar la política en el sitio web."]))
   + _h("Cómo aplica en nuestra tienda", "Consulta la " + _L("garantia-cambio-y-devolucion-filtro-lg.html", "garantía, cambio y devolución") + " y los términos del sitio. Antes de comprar, confirma la referencia de tu modelo en " + _L("cual-es-mi-filtro.html", "¿cuál es mi filtro?") + " para evitar devoluciones.")
   + _h("Dónde reclamar", "La Superintendencia de Industria y Comercio (SIC) es la autoridad que protege los derechos del consumidor; su sitio tiene información sobre cómo presentar una queja (enlace al final de esta página).") + _CTA(PS[0]),
   [("¿Cuántos días tengo para el retracto?", "5 días hábiles desde la entrega, según la Ley 1480 de 2011."), ("¿Aplica en compras por internet?", "Sí, en ventas a distancia."), ("¿Dónde pongo una queja?", "Ante la Superintendencia de Industria y Comercio (SIC), además del reclamo directo al vendedor.")])

_g("nevecon-lg-nuevo-que-hacer-antes-de-usar-dispensador",
   "Nevecón LG nuevo: qué hacer antes de usar el dispensador de agua y hielo",
   "Primer uso de un nevecón LG con dispensador: conexión de agua, filtro, purga y primeras horas de hielo. Lista corta para no arruinar el agua.",
   "Con un nevecón LG nuevo, confirma que el filtro esté instalado (o el tapón de derivación), conecta el agua, purga unos 6 litros y desecha los primeros lotes de hielo. Así evitas sabores raros y burbujas en el agua.",
   _h("Antes de encender", _ul(["Revisa que la manguera de agua esté conectada y sin dobleces.", "Confirma que el filtro (o el tapón de derivación) esté instalado.", "Deja reposar el equipo el tiempo que indique el manual antes de conectarlo."]))
   + _h("Primer uso del agua", "Purga el sistema (" + _L("como-purgar-filtro-nuevo-nevera-lg.html", "guía para purgar el filtro nuevo") + ") y no consumas los primeros litros.")
   + _h("Primer hielo", "Desecha los primeros lotes de hielo; pueden traer residuos de la instalación.") + _h("Repuesto a tiempo", "Programa el cambio del filtro a los 6 meses y ten un repuesto: " + _L("cual-es-mi-filtro.html", "encuentra tu referencia") + ".") + _CTA(PS[0]),
   [("¿Debo purgar el agua de un nevecón nuevo?", "Sí, unos 6 litros como referencia."), ("¿Puedo usar el hielo desde el primer día?", "Mejor desecha los primeros lotes."), ("¿Cuándo cambio el primer filtro?", "A los 6 meses de uso normal.")])

_g("como-limpiar-boquilla-dispensador-nevera-lg",
   "Cómo limpiar la boquilla y la bandeja del dispensador de la nevera LG",
   "Limpieza segura de la boquilla, la bandeja y el área del dispensador de agua de la nevera LG para evitar mal olor, manchas y gérmenes.",
   "Limpia la boquilla y la bandeja del dispensador con un paño húmedo y jabón suave, sin químicos fuertes, y sécalas bien. Una limpieza periódica evita olor, manchas y residuos, y complementa el cambio del filtro cada 6 meses.",
   _h("Qué necesitas", _ul(["Paño suave o microfibra.", "Agua tibia con jabón suave.", "Un cepillo de dientes viejo para esquinas."]))
   + _h("Paso a paso", _ul(["Desconecta o bloquea el dispensador si tu modelo lo permite.", "Limpia la boquilla y la bandeja con el paño húmedo.", "Enjuaga con un paño limpio y seca completamente."]))
   + _h("Qué evitar", "No uses cloro puro ni productos abrasivos en la boquilla ni en las superficies plásticas.")
   + _h("Y el filtro", "Si el agua sigue con olor, revisa el filtro: " + _L("como-saber-si-el-filtro-de-la-nevera-lg-esta-vencido.html", "cómo saber si está vencido") + ".") + _CTA(PS[1]),
   [("¿Cada cuánto limpio el dispensador?", "Cada 1 o 2 semanas, o cuando veas residuos."), ("¿Puedo usar cloro?", "Mejor evítalo; usa jabón suave."), ("¿Eso reemplaza cambiar el filtro?", "No; son tareas complementarias.")])

_g("que-hacer-con-el-filtro-de-agua-viejo-reciclaje",
   "Qué hacer con el filtro de agua viejo de la nevera: desecho y cuidado",
   "Cómo desechar el filtro de agua usado de la nevera LG: precauciones, residuos y por qué no se reutiliza.",
   "El filtro usado no se reutiliza: retira el cartucho siguiendo el manual, deja que escurra y deséchalo con los residuos según las reglas de tu ciudad. Guarda la referencia impresa para comprar el repuesto correcto.",
   _h("Antes de retirarlo", "Cierra el dispensador y ten un paño y un recipiente para recoger el agua que escurra.")
   + _h("Cómo desecharlo", "Deja escurrir, y desecha el cartucho con los residuos según las normas de tu municipio. Pregunta en tu administración si hay un punto de recolección especial.")
   + _h("Guarda la referencia", "Antes de botarlo, fotografía el código impreso: sirve para pedir el repuesto exacto. También puedes usar " + _L("cual-es-mi-filtro.html", "la guía para identificar tu filtro") + ".") + _CTA(PS[0]),
   [("¿Se puede lavar y reutilizar el filtro?", "No; un filtro saturado debe reemplazarse."), ("¿Dónde lo desecho?", "Según las reglas de residuos de tu ciudad."), ("¿Debo guardar el código?", "Sí, para comprar la referencia correcta.")])
ARTS += _G3
