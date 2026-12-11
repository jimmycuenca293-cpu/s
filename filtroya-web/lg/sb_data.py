"""Datos de la tienda de filtros de agua LG (Colombia). TODO lo que cambia (dominio, teléfonos, precios) está aquí o en variables de entorno.
Variables: SB_DOM, SB_NOMBRE, SB_TEL, SB_WA (con 57), SB_GSC."""
import json
import os
import pathlib
import re
import subprocess
import sys
import unicodedata

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ / "fa"))
import fa_data as FD  # noqa: E402  (municipios de Colombia con días de entrega)

DOM = os.environ.get("SB_DOM", "https://filtrodeagualg.co").rstrip("/")
NOMBRE = os.environ.get("SB_NOMBRE", "Filtro de Agua LG Colombia")
TEL = os.environ.get("SB_TEL", "")
WA = os.environ.get("SB_WA", "")
TEL_REAL = bool(WA)
GSC = os.environ.get("SB_GSC", "")
CORREO = os.environ.get("SB_CORREO", "").strip()  # correo del dueño: recibe los pedidos y sale en los legales

# ---- precios (COP). Se cambian SOLO aquí ----
P_LT1000P = 129900          # LT1000P
P_RESTO = 139900            # LT700P, LT800P, LT500P, LT600P y el externo
PACK_DESC = 0.95            # pack de 2 filtros (cambio de todo el año): 5 % menos que comprarlos sueltos
ENVIO = 0                   # envío gratis

REGION = {}
_REG = {"Caribe": ["Atlántico", "Bolívar", "Cesar", "Córdoba", "La Guajira", "Magdalena", "Sucre", "San Andrés y Providencia"],
        "Andina": ["Antioquia", "Boyacá", "Caldas", "Cundinamarca", "Huila", "Norte de Santander", "Quindío", "Risaralda", "Santander", "Tolima"],
        "Pacífica": ["Cauca", "Chocó", "Nariño", "Valle del Cauca"], "Orinoquía": ["Arauca", "Casanare", "Meta", "Vichada"],
        "Amazonía": ["Amazonas", "Caquetá", "Guainía", "Guaviare", "Putumayo", "Vaupés"]}
for _r, _l in _REG.items():
    for _d in _l:
        REGION[_d] = _r


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def cop(n):
    return "$" + f"{int(n):,}".replace(",", ".")


REF_PRINCIPAL = {"lg-1000-o": "ADQ74793501", "lg-700-o": "ADQ36006101", "lg-800-o": "ADQ73613401", "lg-500-o": "5231JA2002A"}


def productos():
    txt = subprocess.run(["php", "-r", f'echo json_encode((require "{RAIZ}/sitios/lg/api/catalogo.php")["productos"]);'], capture_output=True, text=True, check=True).stdout
    orden = ["lg-1000-o", "lg-700-o", "lg-800-o", "lg-500-o", "lg-600-o", "lg-ex-o"]
    corto = {"lg-1000-o": ("LT1000P", "lt1000p"), "lg-700-o": ("LT700P", "lt700p"), "lg-800-o": ("LT800P", "lt800p"), "lg-500-o": ("LT500P", "lt500p"),
             "lg-600-o": ("LT600P", "lt600p"), "lg-ex-o": ("Externo", "ext")}
    cat = json.loads(txt)
    out = {}
    for k in orden:
        p = cat[k]
        precio = P_LT1000P if k == "lg-1000-o" else P_RESTO
        c, s = corto[k]
        sl = f"filtro-lg-{s}-{slug(p['ref'])}" if s in ("ext",) else f"filtro-lg-{s}"
        nom = f"Filtro de agua externo para nevera LG {p['ref']}" if s == "ext" else f"Filtro de agua para nevera LG {c}" + (f" {p['ref']}" if s == "lt600p" else "")
        ref = REF_PRINCIPAL.get(k, p["ref"])
        alias = [x for x in ([p["ref"]] + p["alias"]) if x and x != ref]
        nom = f"Filtro de agua externo para nevera LG {ref}" if s == "ext" else f"Filtro de agua para nevera LG {c} {ref}"
        out[k] = dict(pid=k, corto=c, s=s, nombre=nom, ref=ref, precio=precio, pack=int(round(precio * 2 * PACK_DESC, -2)), slug=sl, ubic=p["ubic"],
                      alias=list(dict.fromkeys(alias)), modelos=p["modelos"], nota=p["nota"],
                      fuente=str(RAIZ / "sitios" / "lg" / "img" / f"{k}.webp"), img=f"img/{k}.webp", img_s=f"img/{k}-400.webp")
    return out
