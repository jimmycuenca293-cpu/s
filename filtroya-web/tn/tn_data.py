"""Datos de tufiltronevecon.com. Reutiliza el catálogo y los municipios de ../fa y cambia marca, dominio y precios (10.000 menos que la otra tienda, envío gratis)."""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "fa"))
import fa_data as _b  # noqa: E402

DOM = "https://tufiltronevecon.com"
NOMBRE = "Tu Filtro Nevecón"
TEL, WA, CORREO_PEDIDOS = "301 381 0242", "573013810242", "jimmycuenca293@gmail.com"
CORREO_COPIA = _b.CORREO_PEDIDOS  # segundo destinatario de cada pedido
# ----- precios (COP): 10.000 menos que filtrosdeaguanevera.com; envío gratis en todo -----
P_SAMSUNG_INT = 129900
P_LG_LT1000P = 119900
P_LG_OTROS = 150900
P_WHIRLPOOL = 154900
P_EXTERNO = 84900
ENVIO_TARIFA = 0
for k in ("P_SAMSUNG_INT", "P_LG_LT1000P", "P_LG_OTROS", "P_WHIRLPOOL", "P_EXTERNO", "ENVIO_TARIFA"):
    setattr(_b, k, globals()[k])
_b.AQUI = _b.AQUI  # los archivos de datos (ciudades, municipios) se leen de ../fa
MARCAS = _b.MARCAS
slug = _b.slug
cargar_productos = _b.cargar_productos
cargar_ciudades = _b.cargar_ciudades
cargar_municipios = _b.cargar_municipios
