"""Datos de la tienda B de filtros de agua Samsung. TODO lo que cambia (dominio, teléfonos, precios) está aquí o en variables de entorno.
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

DOM = os.environ.get("SB_DOM", "https://filtrodeaguasamsung.co").rstrip("/")
NOMBRE = os.environ.get("SB_NOMBRE", "Filtro Nevera Samsung")
TEL = os.environ.get("SB_TEL", "323 391 0828")
WA = os.environ.get("SB_WA", "573233910828")
TEL_REAL = True
GSC = os.environ.get("SB_GSC", "bs6cqHk3-FGZMvui5snn8z_ab7E5urjtD4yh1bURhT0")
CORREO = os.environ.get("SB_CORREO", "").strip()  # correo del dueño: recibe los pedidos y sale en los legales

# ---- precios (COP): tienda B más cara que las otras dos, como pidió el dueño. Se cambian SOLO aquí ----
P_INTERNO = 139900          # HAF-CIN y HAF-QIN
P_EXTERNO = 79900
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


def productos():
    txt = subprocess.run(["php", "-r", f'echo json_encode((require "{RAIZ}/sitios/samsung/api/catalogo.php")["productos"]);'], capture_output=True, text=True, check=True).stdout
    out = {}
    corto = {"sam-cin-o": ("HAF-CIN", "cin"), "sam-qin-o": ("HAF-QIN", "qin"), "sam-cu1-o": ("Aqua-Pure Plus", "cu1"), "sam-ex-o": ("Externo", "ext")}
    for k, p in json.loads(txt).items():
        if k == "sam-cu1-o":      # Aqua-Pure Plus DA29-00003G: el dueño pidió quitarlo de la tienda
            continue
        precio = P_EXTERNO if p["ubic"] == "externo" else P_INTERNO
        c, s = corto[k]
        sl = f"filtro-{s}-{slug(p['ref'])}" if s != "ext" else f"filtro-externo-{slug(p['ref'])}"
        out[k] = dict(pid=k, corto=c, nombre=f"Filtro de agua para nevera Samsung {c} {p['ref']}" if s != "ext" else f"Filtro de agua externo para nevera Samsung {p['ref']}",
                      ref=p["ref"], precio=precio, pack=int(round(precio * 2 * PACK_DESC, -2)), slug=sl, ubic=p["ubic"],
                      alias=[a for a in p["alias"] if a], modelos=p["modelos"], nota=p["nota"],
                      fuente=str(RAIZ / "sitios" / "samsung" / "img" / f"{k}.webp"), img=f"img/{k}.webp", img_s=f"img/{k}-400.webp")
    return out
