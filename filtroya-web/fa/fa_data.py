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
P_LG_LT1000P = 129900          # envío gratis
P_LG_OTROS = 160900
P_WHIRLPOOL = 164900           # todas las referencias EveryDrop
P_EXTERNO = 94900              # externos Samsung, LG y Whirlpool
ENVIO_TARIFA = 18000           # tarifa fija por pedido (se cambia también en config.php: 'envio_tarifa')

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
            if ext: precio, envio = P_EXTERNO, True
            elif m == "samsung": precio, envio = P_SAMSUNG_INT, True
            elif m == "whirlpool": precio, envio = P_WHIRLPOOL, True
            elif p["ref"] == "LT1000P": precio, envio = P_LG_LT1000P, False
            else: precio, envio = P_LG_OTROS, True
            out[k] = dict(pid=k, marca=m, marca_n=MARCAS[m]["nombre"], nombre=p["nombre"], ref=p["ref"], precio=precio, pack=precio * 2, envio=envio,
                          ubic=p["ubic"], alias=[a for a in p["alias"] if a], modelos=p["modelos"], nota=p["nota"], slug=p["slug"],
                          img=f"img/{k}.webp", img_s=f"img/{k}-400.webp", fuente=f"{AQUI.parent}/sitios/{m}/img/{k}")
    return out


def cargar_ciudades():
    d = json.load(open(AQUI / "ciudades.json", encoding="utf-8"))
    return d["ciudades"], d["dias"]
