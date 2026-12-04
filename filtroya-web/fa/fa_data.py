"""Datos de la tienda filtrosdeaguanevera.com: productos, marcas, precios y ciudades.
Los precios son los que pidió el dueño; se cambian aquí (y en un solo lugar) y se reconstruye."""
import json
import pathlib

AQUI = pathlib.Path(__file__).resolve().parent
DOM = "https://filtrosdeaguanevera.com"
TOKEN_GSC = ""            # etiqueta de Search Console (se pasa por la variable FA_GSC al construir)
TEL = "310 714 7299"
WA = "573107147299"
NOMBRE = "Filtros de Agua Nevera"
CORREO_PEDIDOS = "serviciotecnicoyrepuestoscali@gmail.com"   # a este correo llega todo pedido (contra entrega y pagados)

# ----- precios (COP) -----
P_SAMSUNG_INT = 139900
P_LG_LT1000P = 129900          # envío gratis en toda la tienda
P_LG_OTROS = 160900
P_WHIRLPOOL = 164900           # todas las referencias EveryDrop
P_EXTERNO = 94900              # externos Samsung, LG y Whirlpool
ENVIO_TARIFA = 0           # tarifa fija por pedido (se cambia también en config.php: 'envio_tarifa')

MARCAS = {
    "samsung": dict(nombre="Samsung", titulo="Filtros de agua Samsung", color="#1428a0",
                    corto="Filtros para nevecones y neveras Samsung con dispensador de agua: HAF-CIN, HAF-QIN, Aqua-Pure Plus y el filtro externo.",
                    equipos="nevecones Samsung side by side, French door y Family Hub", tile="HAF-CIN, HAF-QIN, Aqua-Pure Plus y filtro externo"),
    "lg": dict(nombre="LG", titulo="Filtros de agua LG", color="#a50034",
               corto="Filtros para nevecones y neveras LG con dispensador de agua: LT1000P, LT700P, LT800P, LT500P, LT600P y el filtro externo.",
               equipos="nevecones LG side by side, French door y InstaView", tile="LT1000P, LT700P, LT800P, LT500P, LT600P y filtro externo"),
    "whirlpool": dict(nombre="Whirlpool", titulo="Filtros de agua Whirlpool", color="#f2a900",
                      corto="Filtros EveryDrop 1, 2, 3, 4 y 5 para nevecones Whirlpool, Maytag, KitchenAid y Amana, y el filtro externo.",
                      equipos="nevecones Whirlpool, Maytag, KitchenAid, Jenn-Air y Amana", tile="EveryDrop 1 al 5 y filtro externo"),
}


def _slug(s):
    import re, unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


slug = _slug


def cargar_productos():
    """Toma referencias, alias, modelos y notas de los catálogos que ya existen; solo cambia los precios y el envío."""
    import subprocess
    out = {}
    for m, pre in (("samsung", "sam"), ("lg", "lg"), ("whirlpool", "wp")):
        txt = subprocess.run(["php", "-r", f'echo json_encode((require "{AQUI.parent}/sitios/{m}/api/catalogo.php")["productos"]);'], capture_output=True, text=True, check=True).stdout
        for k, p in json.loads(txt).items():
            ext = p["ubic"] == "externo"
            if ext: precio, envio = P_EXTERNO, False
            elif m == "samsung": precio, envio = P_SAMSUNG_INT, False
            elif m == "whirlpool": precio, envio = P_WHIRLPOOL, False
            elif p["ref"] == "LT1000P": precio, envio = P_LG_LT1000P, False
            else: precio, envio = P_LG_OTROS, False
            out[k] = dict(pid=k, marca=m, marca_n=MARCAS[m]["nombre"], nombre=p["nombre"], ref=p["ref"], precio=precio, pack=precio * 2, envio=envio,
                          ubic=p["ubic"], alias=[a for a in p["alias"] if a], modelos=p["modelos"], nota=p["nota"], slug=p["slug"],
                          img=f"img/{k}.webp", img_s=f"img/{k}-400.webp", fuente=f"{AQUI.parent}/sitios/{m}/img/{k}")
    return out


def cargar_ciudades():
    d = json.load(open(AQUI / "ciudades.json", encoding="utf-8"))
    return d["ciudades"], d["dias"]


# ----- todos los municipios de Colombia (1.104, lista por departamento) -----
COORD = {  # lat, lon aproximadas (para sugerir la ciudad más cercana con la ubicación del navegador)
    "Bogotá": (4.711, -74.072), "Medellín": (6.244, -75.581), "Cali": (3.452, -76.532), "Barranquilla": (10.964, -74.796), "Cartagena": (10.391, -75.479),
    "Bucaramanga": (7.119, -73.123), "Pereira": (4.814, -75.696), "Manizales": (5.070, -75.514), "Armenia": (4.534, -75.681), "Ibagué": (4.438, -75.232),
    "Cúcuta": (7.894, -72.507), "Santa Marta": (11.241, -74.199), "Villavicencio": (4.142, -73.627), "Neiva": (2.927, -75.282), "Pasto": (1.214, -77.281),
    "Popayán": (2.444, -76.614), "Montería": (8.748, -75.881), "Valledupar": (10.477, -73.250), "Sincelejo": (9.304, -75.398), "Tunja": (5.535, -73.367),
    "Riohacha": (11.544, -72.907), "Quibdó": (5.693, -76.658), "Florencia": (1.614, -75.606), "Yopal": (5.337, -72.395), "Arauca": (7.085, -70.759),
    "Mocoa": (1.149, -76.648), "Leticia": (-4.215, -69.941), "San Andrés": (12.585, -81.700), "Inírida": (3.865, -67.924), "San José del Guaviare": (2.571, -72.640),
    "Mitú": (1.253, -70.234), "Puerto Carreño": (6.189, -67.485), "Buenaventura": (3.882, -77.031), "Barrancabermeja": (7.065, -73.854), "Soacha": (4.579, -74.217),
    "Bello": (6.338, -75.558), "Palmira": (3.539, -76.303), "Tuluá": (4.084, -76.195), "Buga": (3.901, -76.298), "Cartago": (4.746, -75.912),
    "Girardot": (4.303, -74.804), "Duitama": (5.827, -73.034), "Sogamoso": (5.714, -72.934), "Ocaña": (8.237, -73.356), "Pamplona": (7.376, -72.648),
    "Ipiales": (0.830, -77.644), "Tumaco": (1.799, -78.815), "Maicao": (11.378, -72.239), "Magangué": (9.242, -74.754), "Sahagún": (8.947, -75.443),
    "Lorica": (9.240, -75.816), "Pitalito": (1.853, -76.050), "Garzón": (2.196, -75.627), "Fusagasugá": (4.337, -74.364), "Zipaquirá": (5.022, -74.004),
    "Facatativá": (4.814, -74.354), "Chía": (4.858, -74.058), "Rionegro": (6.155, -75.374), "Apartadó": (7.883, -76.626), "Turbo": (8.093, -76.729),
    "Caucasia": (7.985, -75.199), "San Gil": (6.556, -73.134), "Floridablanca": (7.063, -73.086), "Girón": (7.069, -73.169), "Piedecuesta": (6.987, -73.050),
    "Dosquebradas": (4.839, -75.668), "Santa Rosa de Cabal": (4.868, -75.622), "La Dorada": (5.451, -74.664), "Honda": (5.207, -74.742), "Espinal": (4.150, -74.884),
    "Aguachica": (8.310, -73.614), "Ciénaga": (11.007, -74.248), "Soledad": (10.918, -74.765), "Malambo": (10.860, -74.774), "Yumbo": (3.585, -76.495),
    "Jamundí": (3.262, -76.541), "Itagüí": (6.172, -75.612), "Envigado": (6.175, -75.591), "Chiquinquirá": (5.617, -73.818), "Acacías": (3.987, -73.759),
    "Puerto Asís": (0.505, -76.495), "Puerto Colombia": (10.989, -74.955), "Calarcá": (4.529, -75.641), "Montenegro": (4.567, -75.750), "Quimbaya": (4.623, -75.763),
    "Chinchiná": (4.983, -75.605), "Villa del Rosario": (7.836, -72.474), "Los Patios": (7.833, -72.506), "Madrid": (4.733, -74.264), "Mosquera": (4.706, -74.230),
    "Funza": (4.716, -74.211), "Cajicá": (4.918, -74.028), "Sopó": (4.906, -73.942), "La Calera": (4.720, -73.969), "Cota": (4.810, -74.098), "Tocancipá": (4.965, -73.912),
}
PREF_DEPTO = {"Armenia": "Quindío", "Caldas": "Antioquia", "Candelaria": "Valle del Cauca", "Florencia": "Caquetá", "Granada": "Meta", "Mosquera": "Cundinamarca",
              "Rionegro": "Antioquia", "Sabanalarga": "Atlántico", "San Andrés": "San Andrés y Providencia"}
ALIAS_MUNI = {"Cartagena": "Cartagena de Indias", "Espinal": "El Espinal"}


def cargar_municipios():
    """Devuelve (lista de municipios, dict dias por etiqueta). Los 126 principales conservan su URL y sus días; el resto usa el promedio de su departamento."""
    import collections, statistics
    top, dias_top = cargar_ciudades()
    raw = json.load(open(AQUI / "municipios_co.json", encoding="utf-8"))
    n = lambda s: slug(s)
    por_nombre = collections.defaultdict(list)
    for x in raw:
        x["ciudades"] = list(dict.fromkeys(x["ciudades"]))     # quita repetidos de la fuente
        for c in x["ciudades"]: por_nombre[n(c)].append(x["departamento"])
    topn = {}
    for t in top:
        nm = ALIAS_MUNI.get(t, t); dep = PREF_DEPTO.get(t)
        if not dep:
            ds = por_nombre.get(n(nm)); dep = ds[0] if ds else None
        topn[(n(nm), dep)] = t
    meds = {}
    for x in raw:
        v = [dias_top[t] for (nn, dd), t in topn.items() if dd == x["departamento"] and t in dias_top]
        meds[x["departamento"]] = round(statistics.median(v)) if v else 5
    out, usados = [], set()
    for x in raw:
        dep = x["departamento"]
        for c in x["ciudades"]:
            es_top = (n(c), dep) in topn
            nombre = topn[(n(c), dep)] if es_top else c
            amb = len(por_nombre[n(c)]) > 1
            top_dueno = any(k[0] == n(c) for k in topn)
            if es_top or (not amb): label, sl = nombre, slug(nombre)
            else: label, sl = f"{c} ({dep})", f"{slug(c)}-{slug(dep)}"
            if not es_top and not amb and slug(c) in {slug(t) for t in top}: label, sl = f"{c} ({dep})", f"{slug(c)}-{slug(dep)}"
            if sl in usados: raise SystemExit("slug repetido " + sl)
            usados.add(sl)
            d = dias_top.get(nombre, 2) if es_top else min(meds[dep] + 1, 8)
            co = COORD.get(nombre) if es_top else None
            out.append(dict(c=nombre, d=dep, label=label, slug=sl, dias=d or 4, main=es_top, coord=co))
    assert len(out) == sum(len(x["ciudades"]) for x in raw)
    faltan = [t for t in top if t not in {m["c"] for m in out if m["main"]}]
    assert not faltan, faltan
    return out
