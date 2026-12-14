"""Catálogo por marca SIN pasarela de pago: solo asesoría por WhatsApp y pago contra entrega.
Dos sitios independientes (Samsung y LG), cada uno habla únicamente de su marca. Todo lo que cambia (dominio, teléfono, token) va por variables de entorno:
CB_MARCA (samsung|lg), CB_DOM, CB_WA (con 57), CB_TEL (con espacios), CB_GSC, CB_CORREO, CB_RAZON, CB_NIT, CB_DIR."""
import os
import pathlib
import re
import sys
import unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "fa"))
import fa_data as FD  # noqa: E402  (municipios de Colombia, días de entrega, coordenadas)

MARCA = os.environ.get("CB_MARCA", "samsung").lower()
assert MARCA in ("samsung", "lg"), "CB_MARCA debe ser samsung o lg"


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def cop(n):
    return "$" + f"{int(n):,}".replace(",", ".")


_CFG = {
    "samsung": dict(
        nombre="Samsung", sitio="Filtros Samsung", dom="https://filtro-samsung.com", wa="573233910828", tel="323 391 0828",
        c="#1428a0", c2="#0a1a6b", tint="#eef2ff", acc="#00a0e9", ink="#0e1330", pre="filtro-samsung",
        escenas=True, fotos={"cin": ("repuestos/sr/sam-cin-o.png", False), "qin": ("repuestos/fotos/sam-qin-o.jpg", True), "ext": ("repuestos/sr/sam-ex-o.png", False)},
    ),
    "lg": dict(
        nombre="LG", sitio="Filtros LG", dom="https://filtro-lg.com", wa="573206317302", tel="320 631 7302",
        c="#a50034", c2="#5c0019", tint="#fcf0f4", acc="#e0245e", ink="#1d1517", pre="filtro-lg",
        escenas=False, fotos={k: (f"imagenes-lg-ia/lg-{k}-o.jpg", False) for k in ("1000", "700", "800", "500", "600", "ex")},
    ),
}
CFG = _CFG[MARCA]
DOM = os.environ.get("CB_DOM", CFG["dom"]).rstrip("/")
WA = os.environ.get("CB_WA", CFG["wa"])
TEL = os.environ.get("CB_TEL", CFG["tel"])
GSC = os.environ.get("CB_GSC", "").strip()
CORREO = os.environ.get("CB_CORREO", "").strip()
RAZON = os.environ.get("CB_RAZON", "").strip()
NIT = os.environ.get("CB_NIT", "").strip()
DIR = os.environ.get("CB_DIR", "").strip()
NOM = CFG["nombre"]
SITIO = CFG["sitio"]
PRE = CFG["pre"]

P_INT = 139900
P_LT1000 = 129900
P_EXT_SAM = 79900


def _p(k, corto, ref, precio, tipo, alias, modelos, foto, forma):
    return dict(k=k, corto=corto, ref=ref, precio=precio, tipo=tipo, alias=alias, modelos=modelos, foto=foto, forma=forma,
                slug=f"{PRE}-{slug(corto)}-{slug(ref)}" if slug(corto) != slug(ref) else f"{PRE}-{slug(ref)}")


if MARCA == "samsung":
    PRODS = [
        _p("cin", "HAF-CIN", "DA29-00020B", P_INT, "interno", ["DA29-00020A", "HAF-CIN/EXP", "46-9101"],
           ["RF28HMEDBSR", "RF263BEAESR", "RF28HFEDBSR", "RF4287HARS", "RF26J7500SR", "RF23J9011SR"], "cin", "Redondo: se saca y se coloca girándolo."),
        _p("qin", "HAF-QIN", "DA97-17376B", P_INT, "interno", ["HAF-QIN/EXP", "DA97-08006C"],
           ["RF28R7351SR", "RF22R7351SG", "RF28R7201SR", "RF23M8070SR"], "qin", "Cuadrado: se saca y se coloca con un empuje recto, sin girar."),
        _p("ext", "HAFEX", "DA29-10105J", P_EXT_SAM, "externo", ["HAFEX/EXP", "WSF-100"], [], "ext", "Externo: se conecta en la manguera de agua, por fuera del nevecón."),
    ]
else:
    PRODS = [
        _p("lt1000p", "LT1000P", "ADQ74793501", P_LT1000, "interno", ["LT1000PC", "LT1000PCS", "ADQ74793502", "ADQ747935", "MDJ64844601"],
           ["LRMVS3006S", "LRFVS3006S", "LRMVC2306S"], "1000", "Interno: se gira para sacarlo y se gira el nuevo hasta que quede firme."),
        _p("lt700p", "LT700P", "ADQ36006101", P_INT, "interno", ["LT700PC", "ADQ36006102", "ADQ360061", "46-9690"],
           ["LFX28968ST", "LFX25973ST", "LMX25964ST", "LFX31925ST"], "700", "Interno: se cambia en el compartimento del filtro de el nevecón."),
        _p("lt800p", "LT800P", "ADQ73613401", P_INT, "interno", ["LT800PC", "LT800PCS", "ADQ73613402", "ADQ75795104"],
           ["LFXS26973S", "LFXS28968S", "LMXS28626S"], "800", "Interno: se cambia en el compartimento del filtro de el nevecón."),
        _p("lt500p", "LT500P", "5231JA2002A", P_INT, "interno", ["5231JA2002B", "GEN11042F-08", "GEN11042FR-08", "ADQ72910901", "46-9890"],
           ["LRSC26925TT", "LSC27925ST", "LSC27910ST"], "500", "Interno: va dentro de el nevecón, en su compartimento."),
        _p("lt600p", "LT600P", "5231JA2006", P_INT, "interno", ["5231JA2006A", "5231JA2006B", "5231JA2006F", "LT600", "46-9990"],
           [], "600", "Interno: alargado, se cambia en su compartimento."),
        _p("ext", "Externo", "ADQ73693903", P_INT, "externo", ["FSS-002", "FSS002", "5231JA2012A", "5231JA2012B"],
           [], "ex", "Externo: se conecta en la línea de agua, por fuera de el nevecón."),
    ]
PROD = {p["k"]: p for p in PRODS}

REGION = {}
for _r, _l in {"Caribe": ["Atlántico", "Bolívar", "Cesar", "Córdoba", "La Guajira", "Magdalena", "Sucre", "San Andrés y Providencia"],
               "Andina": ["Antioquia", "Boyacá", "Caldas", "Cundinamarca", "Huila", "Norte de Santander", "Quindío", "Risaralda", "Santander", "Tolima", "Bogotá D.C."],
               "Pacífica": ["Cauca", "Chocó", "Nariño", "Valle del Cauca"], "Orinoquía": ["Arauca", "Casanare", "Meta", "Vichada"],
               "Amazonía": ["Amazonas", "Caquetá", "Guainía", "Guaviare", "Putumayo", "Vaupés"]}.items():
    for _d in _l:
        REGION[_d] = _r

MUN = FD.cargar_municipios()
_vistos = {}
for m in MUN:  # slug único por municipio
    s = slug(m["slug"])
    if s in _vistos:
        s = f"{s}-{slug(m['d'])}"
    _vistos[s] = 1
    m["s"] = s

# nombres repetidos en varios departamentos (Albania, Armenia…): se distinguen con el departamento para que título, H1 y buscador no se repitan
import collections as _co
_cnt = _co.Counter(m["c"] for m in MUN)
for m in MUN:
    if _cnt[m["c"]] > 1:
        m["c"] = f'{m["c"]} ({m["d"]})'
