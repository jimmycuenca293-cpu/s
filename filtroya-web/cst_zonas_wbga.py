# -*- coding: utf-8 -*-
"""Whirlpool Bucaramanga: bloque "Lo que buscan en <zona>" en cada página de zona y de equipo por zona (enlaces internos con la búsqueda local).
Uso: python3 cst_zonas_wbga.py <carpeta_salida>"""
import html, pathlib, re, sys
OUT = pathlib.Path(sys.argv[1]); W = OUT / "whirlpool"; esc = html.escape
EQ = {"neveras": ("nevera", "Neveras", ["nevera-whirlpool-no-enfria-bucaramanga", "nevera-whirlpool-hace-hielo-en-el-congelador-bucaramanga", "nevera-whirlpool-hace-ruido-bucaramanga"]),
      "lavadoras": ("lavadora", "Lavadoras", ["lavadora-whirlpool-no-centrifuga-bucaramanga", "lavadora-whirlpool-no-desagua-bucaramanga", "lavadora-whirlpool-no-llena-de-agua-bucaramanga"]),
      "secadoras": ("secadora", "Secadoras", ["secadora-whirlpool-no-calienta-bucaramanga", "secadora-whirlpool-tarda-en-secar-bucaramanga", "secadora-whirlpool-tambor-no-gira-bucaramanga"]),
      "cocinas-y-hornos": ("estufa u horno", "Cocinas y hornos", ["estufa-whirlpool-no-enciende-bucaramanga", "horno-whirlpool-no-calienta-bucaramanga", "reparacion-estufa-whirlpool-bucaramanga"]),
      "lavavajillas": ("lavavajillas", "Lavavajillas", ["lavavajillas-whirlpool-no-drena-bucaramanga", "lavavajillas-whirlpool-no-lava-bien-bucaramanga", "reparacion-lavavajillas-whirlpool-bucaramanga"])}
FAL = {"nevera-whirlpool-no-enfria-bucaramanga": "nevera Whirlpool no enfría", "nevera-whirlpool-hace-hielo-en-el-congelador-bucaramanga": "nevera Whirlpool con hielo en el congelador", "nevera-whirlpool-hace-ruido-bucaramanga": "nevera Whirlpool hace ruido",
       "lavadora-whirlpool-no-centrifuga-bucaramanga": "lavadora Whirlpool no centrifuga", "lavadora-whirlpool-no-desagua-bucaramanga": "lavadora Whirlpool no desagua", "lavadora-whirlpool-no-llena-de-agua-bucaramanga": "lavadora Whirlpool no llena de agua",
       "secadora-whirlpool-no-calienta-bucaramanga": "secadora Whirlpool no calienta", "secadora-whirlpool-tarda-en-secar-bucaramanga": "secadora Whirlpool tarda en secar", "secadora-whirlpool-tambor-no-gira-bucaramanga": "secadora Whirlpool tambor no gira",
       "estufa-whirlpool-no-enciende-bucaramanga": "estufa Whirlpool no enciende", "horno-whirlpool-no-calienta-bucaramanga": "horno Whirlpool no calienta", "reparacion-estufa-whirlpool-bucaramanga": "reparación de estufa Whirlpool",
       "lavavajillas-whirlpool-no-drena-bucaramanga": "lavavajillas Whirlpool no drena", "lavavajillas-whirlpool-no-lava-bien-bucaramanga": "lavavajillas Whirlpool no lava bien", "reparacion-lavavajillas-whirlpool-bucaramanga": "reparación de lavavajillas Whirlpool"}
def ex(s): return (W / s / "index.html").exists()
zonas = {}
for d in sorted(W.glob("servicio-tecnico-*")):
    z = d.name[len("servicio-tecnico-"):]
    if z.startswith("municipio-de") or z in ("autorizado-o-independiente",) or not ex(f"reparacion-neveras-{z}"): continue
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", (d / "index.html").read_text(encoding="utf-8"), re.S)
    nombre = re.sub(r"<[^>]+>", "", h1.group(1)).split(" en ")[-1].strip() if h1 else z.replace("-", " ").title()
    zonas[z] = nombre
from PIL import Image
IMGD = OUT / "img" / "whirlpool"
FZ = [("tecnico-whirlpool-con-camioneta", "Técnico Whirlpool con su tablet y su maleta de herramientas junto a la camioneta, listo para una visita a domicilio en Bucaramanga"), ("tecnico-whirlpool-reparando-secadora", "Técnico Whirlpool reparando una secadora en Bucaramanga"), ("familia-whirlpool-lavanderia", "Familia con su lavadora y secadora Whirlpool funcionando bien en Bucaramanga"), ("tecnico-whirlpool-perfil", "Técnico Whirlpool listo para una visita a domicilio en Bucaramanga"), ("tecnico-whirlpool-diagnostico-cliente", "Técnico Whirlpool explicando el diagnóstico a un cliente en Bucaramanga"),
      ("tecnico-whirlpool-diagnostico-nevera", "Técnico Whirlpool revisando una nevera en Bucaramanga"), ("tecnico-whirlpool-diagnostico-lavadora-1", "Técnico Whirlpool diagnosticando una lavadora en Bucaramanga"),
      ("tecnico-whirlpool-diagnostico-lavadora-2", "Técnico Whirlpool abriendo una lavadora de carga frontal en Bucaramanga"), ("recepcion-whirlpool-1", "Asesora del servicio técnico Whirlpool atendiendo a un cliente en Bucaramanga")]
def fz(k):
    n, alt = FZ[k % len(FZ)]; w, h = Image.open(IMGD / f"{n}.webp").size
    return f'<figure style="margin:0 0 14px"><img src="/img/whirlpool/{n}.webp" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async" style="aspect-ratio:auto;max-height:300px;width:auto;max-width:100%;border-radius:14px;display:block"></figure>'
def pills(items): return '<div class="pills">' + "".join(f'<a class="pill" href="{h}">{esc(t)}</a>' for h, t in items) + "</div>"
def inject(f, bloque):
    t = f.read_text(encoding="utf-8")
    k = '<section class="band"'
    if k not in t: k = '<section class="s alt" id="busquedas-populares"'
    assert k in t, f
    f.write_text(t.replace(k, bloque + k, 1), encoding="utf-8")
n = 0
for zi, (z, nom) in enumerate(zonas.items()):
    otros = [(f"/whirlpool/reparacion-{pg}-{z}/", f"reparación de {EQ[pg][0]} Whirlpool en {nom}") for pg in EQ if ex(f"reparacion-{pg}-{z}")]
    for pg, (eqn, etq, fallas) in EQ.items():
        f = W / f"reparacion-{pg}-{z}" / "index.html"
        if not f.exists(): continue
        items = [(h, t) for h, t in otros if f"reparacion-{pg}-{z}" not in h] + [(f"/whirlpool/servicio-tecnico-{z}/", f"técnico Whirlpool a domicilio en {nom}")] + [(f"/whirlpool/busquedas/{s}/", f"{FAL[s]} en Bucaramanga") for s in fallas]
        inject(f, f'<section class="s alt" id="buscan-en-zona"><div class="w"><h2>Lo que buscan en {esc(nom)}</h2>{fz(zi + len(items))}<p>Si estás en {esc(nom)} y tu {esc(eqn)} Whirlpool falla, estas son las páginas que más ayudan: otros equipos de tu zona, el técnico a domicilio y las fallas más consultadas.</p>{pills(items)}</div></section>')
        n += 1
    f = W / f"servicio-tecnico-{z}" / "index.html"
    items = otros + [(f"/whirlpool/busquedas/{s}/", f"{FAL[s]} en Bucaramanga") for pg in ("neveras", "lavadoras", "secadoras") for s in EQ[pg][2][:1]] + [("/whirlpool/busquedas/servicio-tecnico-whirlpool-cerca-de-mi/", "servicio técnico Whirlpool cerca de mí"), ("/whirlpool/area-metropolitana/", "área metropolitana de Bucaramanga")]
    inject(f, f'<section class="s alt" id="buscan-en-zona"><div class="w"><h2>Lo que buscan en {esc(nom)}</h2>{fz(zi + 2)}<p>En {esc(nom)} atendemos neveras, lavadoras, secadoras, cocinas y hornos y lavavajillas Whirlpool a domicilio. Elige tu equipo o la falla que tienes.</p>{pills(items)}</div></section>')
    n += 1
print("bloques de zona:", n, "zonas:", len(zonas))
