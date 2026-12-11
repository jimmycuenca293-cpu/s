"""SEO local de la tienda B: datos reales de cada municipio (distancias calculadas con coordenadas, capital, región, cercanos) y barrios solo donde se conocen de verdad."""
import hashlib
import html
import math
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import ads22_local as _A  # noqa: E402

esc = lambda s: html.escape(str(s), quote=True)

CAPITAL = {"Amazonas": "Leticia", "Antioquia": "Medellín", "Arauca": "Arauca", "Atlántico": "Barranquilla", "Bolívar": "Cartagena", "Boyacá": "Tunja",
           "Caldas": "Manizales", "Caquetá": "Florencia", "Casanare": "Yopal", "Cauca": "Popayán", "Cesar": "Valledupar", "Chocó": "Quibdó",
           "Cundinamarca": "Bogotá", "Córdoba": "Montería", "Guainía": "Inírida", "Guaviare": "San José del Guaviare", "Huila": "Neiva",
           "La Guajira": "Riohacha", "Magdalena": "Santa Marta", "Meta": "Villavicencio", "Nariño": "Pasto", "Norte de Santander": "Cúcuta",
           "Putumayo": "Mocoa", "Quindío": "Armenia", "Risaralda": "Pereira", "San Andrés y Providencia": "San Andrés", "Santander": "Bucaramanga",
           "Sucre": "Sincelejo", "Tolima": "Ibagué", "Valle del Cauca": "Cali", "Vaupés": "Mitú", "Vichada": "Puerto Carreño"}

# Barrios y sectores reales de ciudades grandes (los de ads22_local, que son los que se conocen con certeza) + algunas más
EXTRA = {
    "san-andres": ["North End (Centro)", "San Luis", "Sarie Bay", "El Cove", "La Loma", "Punta Hansa"],
    "valledupar": ["Cañaguate", "Los Campanos", "Alfonso López", "Novalito", "Sicarare", "Dangond", "Los Mayales"],
    "dosquebradas": ["Frailes", "La Badea", "Santa Mónica", "Los Naranjos", "Patio Bonito"],
}
BARRIOS = {**_A.BARRIOS, **EXTRA}


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    x = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(x))


def preparar(MUN):
    cap = {}
    for d, c in CAPITAL.items():
        for m in MUN:
            if m["d"] == d and m["label"].split(" (")[0] == c:
                cap[d] = m
                break
    return cap


def cercanos(m, MUN, n=8, tope=90):
    if not m.get("coord"):
        return []
    out = sorted(((hav(m["coord"], x["coord"]), x) for x in MUN if x is not m and x.get("coord")), key=lambda z: z[0])
    return [(round(k), x) for k, x in out if k <= tope][:n]


def bloque(m, c, d, dias, region, MUN, CAP, CIU_URL, slug, dep_slug):
    h = int(hashlib.md5(("loc" + m["slug"]).encode()).hexdigest(), 16)
    cp = CAP.get(d)
    filas = [("Municipio", esc(m["label"])), ("Departamento", f'<a href="/{dep_slug}/">{esc(d)}</a>'), ("Región", esc(region)), ("Entrega estimada", f"{dias} días hábiles"), ("Costo del envío", "Gratis")]
    if cp is not None and cp is not m and m.get("coord") and cp.get("coord"):
        filas.insert(3, ("Capital del departamento", f'<a href="{CIU_URL[cp["slug"]]}">{esc(cp["label"])}</a>, a unos {round(hav(m["coord"], cp["coord"]))} km en línea recta'))
    elif cp is m:
        filas.insert(3, ("Capital del departamento", f"Sí, {esc(m['label'])} es la capital de {esc(d)}"))
    tabla = '<table class="sp">' + "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in filas) + "</table>"
    sal = [f'<h2>{esc(c)}: datos útiles para pedir tu filtro</h2>', tabla]
    bs = BARRIOS.get(m["slug"])
    ld = None
    if bs:
        lis = "".join(f"<li><b>{esc(b)}</b><span>Filtro de agua para nevera Samsung en {esc(b)}, {esc(m['label'])}</span></li>" for b in bs)
        ini = ["Entregamos el filtro en toda la ciudad. Estos son algunos de los barrios y sectores de {c} a donde llegan los pedidos:",
               "Si vives en {c}, el pedido llega a tu puerta sin importar el barrio. Algunos sectores desde donde nos escriben:",
               "En {c} atendemos barrios y sectores como estos; si el tuyo no está, escribe tu dirección en el carrito y se envía igual:"][h % 3]
        sal += [f'<h2>Barrios y sectores de {esc(c)} con envío</h2><p>{ini.format(c=esc(c))}</p><ul class="bar">{lis}</ul>']
        ld = [{"@type": "Place", "name": f"{b}, {m['label']}"} for b in bs]
    else:
        sal.append(f'<p>Entregamos en el casco urbano de {esc(c)} y en su zona rural. Escribe tu dirección completa, con barrio o vereda, al hacer el pedido: el transportador la confirma antes de despachar.</p>')
    cer = cercanos(m, MUN)
    if cer:
        ch = "".join(f'<a href="{CIU_URL[x["slug"]]}">{esc(x["label"])} · {k} km</a>' for k, x in cer)
        sal.append(f'<h2>Municipios cercanos a {esc(c)}</h2><p>Estas poblaciones quedan a pocos kilómetros de {esc(m["label"])} y también tienen envío gratis:</p><div class="chips">{ch}</div>')
    return "".join(sal), ld
