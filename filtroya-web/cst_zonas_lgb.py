# -*- coding: utf-8 -*-
"""LG Bucaramanga: bloque "Lo que buscan en <zona>" en cada página de zona y de equipo por zona (enlaces internos con la búsqueda local).
Uso: python3 cst_zonas_lgb.py <carpeta_salida>"""
import html, pathlib, re, sys
OUT = pathlib.Path(sys.argv[1]); W = OUT / "lg"; esc = html.escape
EQ = {"neveras": ("nevera", "Neveras", ["nevera-lg-no-enfria-bucaramanga", "nevera-lg-hace-ruido-bucaramanga", "nevera-lg-gotea-agua-bucaramanga"]),
      "lavadoras": ("lavadora", "Lavadoras", ["lavadora-lg-error-oe-bucaramanga", "lavadora-lg-no-centrifuga-bucaramanga", "lavadora-lg-no-desagua-bucaramanga"]),
      "secadoras": ("secadora", "Secadoras", ["secadora-lg-no-seca-bien-bucaramanga", "secadora-lg-no-enciende-bucaramanga", "secadora-lg-tarda-en-secar-bucaramanga"]),
      "aires-acondicionados": ("aire acondicionado", "Aires acondicionados", ["aire-acondicionado-lg-no-enfria-bucaramanga", "aire-acondicionado-lg-gotea-agua-bucaramanga", "aire-acondicionado-lg-muestra-codigo-bucaramanga"]),
      "lavavajillas": ("lavavajillas", "Lavavajillas", ["lavavajillas-lg-no-drena-bucaramanga", "lavavajillas-lg-no-lava-bien-bucaramanga", "lavavajillas-lg-gotea-bucaramanga"]),
      "centros-de-lavado": ("centro de lavado", "Centros de lavado", ["centro-de-lavado-lg-una-unidad-no-funciona-bucaramanga", "reparacion-centro-de-lavado-lg-bucaramanga", "mantenimiento-lavadora-lg-bucaramanga"])}
FAL = {"nevera-lg-no-enfria-bucaramanga": "nevera LG no enfría", "nevera-lg-hace-ruido-bucaramanga": "nevera LG hace ruido", "nevera-lg-gotea-agua-bucaramanga": "nevera LG gotea agua",
       "lavadora-lg-error-oe-bucaramanga": "lavadora LG muestra OE", "lavadora-lg-no-centrifuga-bucaramanga": "lavadora LG no centrifuga", "lavadora-lg-no-desagua-bucaramanga": "lavadora LG no desagua",
       "secadora-lg-no-seca-bien-bucaramanga": "secadora LG no seca bien", "secadora-lg-no-enciende-bucaramanga": "secadora LG no enciende", "secadora-lg-tarda-en-secar-bucaramanga": "secadora LG tarda en secar",
       "aire-acondicionado-lg-no-enfria-bucaramanga": "aire acondicionado LG no enfría", "aire-acondicionado-lg-gotea-agua-bucaramanga": "aire acondicionado LG gotea agua", "aire-acondicionado-lg-muestra-codigo-bucaramanga": "aire acondicionado LG muestra un código",
       "lavavajillas-lg-no-drena-bucaramanga": "lavavajillas LG no drena", "lavavajillas-lg-no-lava-bien-bucaramanga": "lavavajillas LG no lava bien", "lavavajillas-lg-gotea-bucaramanga": "lavavajillas LG gotea",
       "centro-de-lavado-lg-una-unidad-no-funciona-bucaramanga": "centro de lavado LG: una unidad no funciona", "reparacion-centro-de-lavado-lg-bucaramanga": "reparación de centro de lavado LG", "mantenimiento-lavadora-lg-bucaramanga": "mantenimiento de lavadora LG"}
def ex(s): return (W / s / "index.html").exists()
zonas = {}
for d in sorted(W.glob("servicio-tecnico-*")):
    z = d.name[len("servicio-tecnico-"):]
    if z.startswith("municipio-de") or z in ("autorizado-o-independiente",) or not ex(f"reparacion-neveras-{z}"): continue
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", (d / "index.html").read_text(encoding="utf-8"), re.S)
    nombre = re.sub(r"<[^>]+>", "", h1.group(1)).split(" en ")[-1].strip() if h1 else z.replace("-", " ").title()
    zonas[z] = nombre
from PIL import Image
IMGD = OUT / "img" / "lg"
FZ = [("tecnico-lg-domicilio", "Técnico LG saludando a una clienta en la puerta de su casa en Bucaramanga"), ("tecnico-lg-sonriendo-tableta-oficina", "Técnico LG con su tablet, listo para una visita a domicilio en Bucaramanga"),
      ("tecnico-lg-recepcion-1", "Técnico LG con su maleta de herramientas frente al mostrador de atención en Bucaramanga"), ("asesora-lg-atencion-cliente", "Asesora de atención al cliente LG tomando una solicitud de servicio en Bucaramanga"),
      ("recepcion-lg-tecnico-asesora-mostrador-oficina", "Técnico LG coordinando una visita con la asesora de atención en Bucaramanga"), ("asesora-lg-telefono", "Asesora LG atendiendo por teléfono una solicitud de servicio en Bucaramanga"),
      ("asesora-lg-escritorio-oficina-sonriendo", "Asesora LG en la oficina de atención del servicio técnico en Bucaramanga")]
def fz(k):
    n, alt = FZ[k % len(FZ)]; w, h = Image.open(IMGD / f"{n}.webp").size
    return f'<figure style="margin:0 0 14px"><img src="/img/lg/{n}.webp" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async" style="aspect-ratio:auto;max-height:300px;width:auto;max-width:100%;border-radius:14px;display:block"></figure>'
def pills(items): return '<div class="pills">' + "".join(f'<a class="pill" href="{h}">{esc(t)}</a>' for h, t in items) + "</div>"
def inject(f, bloque):
    t = f.read_text(encoding="utf-8")
    k = '<section class="band"'
    if k not in t: k = '<section class="s alt" id="busquedas-populares"'
    assert k in t, f
    f.write_text(t.replace(k, bloque + k, 1), encoding="utf-8")
n = 0
for zi, (z, nom) in enumerate(zonas.items()):
    otros = [(f"/lg/reparacion-{pg}-{z}/", f"reparación de {EQ[pg][0]} LG en {nom}") for pg in EQ if ex(f"reparacion-{pg}-{z}")]
    for pg, (eqn, etq, fallas) in EQ.items():
        f = W / f"reparacion-{pg}-{z}" / "index.html"
        if not f.exists(): continue
        items = [(h, t) for h, t in otros if f"reparacion-{pg}-{z}" not in h] + [(f"/lg/servicio-tecnico-{z}/", f"técnico LG a domicilio en {nom}")] + [(f"/lg/busquedas/{s}/", f"{FAL[s]} en Bucaramanga") for s in fallas]
        inject(f, f'<section class="s alt" id="buscan-en-zona"><div class="w"><h2>Lo que buscan en {esc(nom)}</h2>{fz(zi + len(items))}<p>Si estás en {esc(nom)} y tu {esc(eqn)} LG falla, estas son las páginas que más ayudan: otros equipos de tu zona, el técnico a domicilio y las fallas más consultadas.</p>{pills(items)}</div></section>')
        n += 1
    f = W / f"servicio-tecnico-{z}" / "index.html"
    items = otros + [(f"/lg/busquedas/{s}/", f"{FAL[s]} en Bucaramanga") for pg in ("neveras", "lavadoras", "secadoras") for s in EQ[pg][2][:1]] + [("/lg/busquedas/servicio-tecnico-lg-cerca-de-mi/", "servicio técnico LG cerca de mí"), ("/lg/area-metropolitana/", "área metropolitana de Bucaramanga")]
    inject(f, f'<section class="s alt" id="buscan-en-zona"><div class="w"><h2>Lo que buscan en {esc(nom)}</h2>{fz(zi + 2)}<p>En {esc(nom)} atendemos neveras, lavadoras, secadoras, aires acondicionados, lavavajillas y centros de lavado LG a domicilio. Elige tu equipo o la falla que tienes.</p>{pills(items)}</div></section>')
    n += 1
print("bloques de zona:", n, "zonas:", len(zonas))
