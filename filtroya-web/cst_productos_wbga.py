# -*- coding: utf-8 -*-
"""Whirlpool Bucaramanga: muestra TODAS las imágenes de productos en el sitio (portada, páginas de equipo y de filtro de agua).
Uso: python3 cst_productos_wbga.py <carpeta_salida> <dominio> [whatsapp]"""
import html, pathlib, re, sys, urllib.parse
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); WAN = sys.argv[3] if len(sys.argv) > 3 else "573013810242"
W = OUT / "whirlpool"; IMG = OUT / "img" / "whirlpool"; esc = html.escape
wa = lambda t: f"https://wa.me/{WAN}?text=" + urllib.parse.quote(t)
ALT_TEC = "Técnico Whirlpool con su tablet y su maleta de herramientas junto a la camioneta, listo para una visita a domicilio en Bucaramanga"
def dim(n): return Image.open(IMG / f"{n}.webp").size
def tile(n, alt, nombre, href, nota="", ext=False):
    w, h = dim(n)
    a = f'<a href="{href}"' + (' target="_blank" rel="noopener"' if ext else "") + ">"
    return (f'{a}<img src="/img/whirlpool/{n}.webp" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"><b>{esc(nombre)}</b>' + (f"<small>{esc(nota)}</small>" if nota else "") + "</a>")
CSS = ('<style>.tec2{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);gap:28px;align-items:stretch;margin-top:16px}.tec2 figure{margin:0}.tec2 figure img{width:100%;height:100%;max-height:460px;aspect-ratio:4/5;object-fit:cover;object-position:50% 18%;border-radius:16px;display:block}.tec2 ol{list-style:none;margin:0;padding:0;display:grid;gap:12px;align-content:center;counter-reset:p}.tec2 li{counter-increment:p;display:flex;gap:14px;align-items:center;background:#fff;border:1px solid #e3e8f2;border-radius:14px;padding:14px 16px;line-height:1.45;font-weight:600}.tec2 li:before{content:counter(p);flex:0 0 34px;height:34px;border-radius:50%;background:#ffc400;color:#10213f;display:grid;place-items:center;font-weight:800}@media(max-width:720px){.tec2{grid-template-columns:1fr;gap:16px}.tec2 figure{text-align:center}.tec2 figure img{width:auto;max-width:100%;height:auto;max-height:420px;aspect-ratio:auto;object-fit:contain;margin:0 auto}}.prd{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px;margin-top:14px}.prd a{display:block;background:#fff;border:1px solid #e3e8f2;border-radius:14px;padding:12px;text-align:center;text-decoration:none;color:inherit}'
       '.prd img{width:100%;height:170px;object-fit:contain;aspect-ratio:auto}.prd b{display:block;margin-top:8px;font-size:15px}.prd small{display:block;color:#5b6577;margin-top:2px}</style>')
EQT = {
 "nev": ("producto-nevera-whirlpool", "Nevera Whirlpool de dos puertas con dispensador de agua", "Neveras Whirlpool", "/whirlpool/reparacion-neveras/", "No enfría, hielo, ruido"),
 "lav": ("producto-lavadora-whirlpool", "Lavadora Whirlpool para reparación a domicilio", "Lavadoras Whirlpool", "/whirlpool/reparacion-lavadoras/", "No drena, no centrifuga"),
 "sec": ("producto-secadora-whirlpool", "Secadora Whirlpool para reparación a domicilio", "Secadoras Whirlpool", "/whirlpool/reparacion-secadoras/", "No calienta, tarda en secar"),
 "est": ("producto-estufa-whirlpool", "Estufa Whirlpool a gas", "Estufas Whirlpool", "/whirlpool/reparacion-cocinas-y-hornos/", "Quemador, chispero, perillas"),
 "hor": ("producto-horno-empotrable-whirlpool", "Horno empotrable Whirlpool", "Hornos empotrables Whirlpool", "/whirlpool/reparacion-cocinas-y-hornos/", "No calienta, resistencia"),
 "lvv": ("producto-lavavajillas-whirlpool", "Lavavajillas Whirlpool", "Lavavajillas Whirlpool", "/whirlpool/reparacion-lavavajillas/", "No drena, no lava bien"),
 "cen": ("producto-centro-lavado-whirlpool", "Centro de lavado Whirlpool, lavadora y secadora en columna", "Centros de lavado Whirlpool", "/whirlpool/reparacion-lavadoras/", "Lavadora y secadora en columna"),
}
FILT = [(f"filtro-agua-refrigerador-whirlpool-{n}", f"Filtro de agua para refrigerador Whirlpool, referencia {n}", f"Filtro Whirlpool {n}") for n in "12345"] + [("filtro-agua-refrigerador-whirlpool-ex", "Filtro de agua externo para refrigerador Whirlpool", "Filtro externo")]
FPG = "/whirlpool/busquedas/filtro-de-agua-nevera-whirlpool-bucaramanga/"
def grid(keys): return '<div class="prd">' + "".join(tile(EQT[k][0], EQT[k][1] + " en Bucaramanga", EQT[k][2], EQT[k][3], EQT[k][4]) for k in keys) + "</div>"
def filtros(): return '<div class="prd">' + "".join(tile(n, a + " en Bucaramanga", nm, FPG, "Confirmamos tu referencia") for n, a, nm in FILT) + "</div>"
def seccion(sid, h2, intro, cuerpo, alt=False):
    return f'<section class="s{" alt" if alt else ""}" id="{sid}"><div class="w"><h2>{esc(h2)}</h2><p>{esc(intro)}</p>{cuerpo}</div></section>'

# portada
home = OUT / "index.html"; t = home.read_text(encoding="utf-8")
otros = ('<div class="prd">' + tile("producto-aire-whirlpool-pared", "Aire acondicionado Whirlpool de pared", "Aire acondicionado de pared", wa("Hola, quiero consultar por un aire acondicionado Whirlpool en Bucaramanga"), "Consúltanos por WhatsApp", ext=True) + "</div>")
def figtec(mh):
    n = "tecnico-whirlpool-con-camioneta"; w, h = dim(n)
    return (f'<figure><img src="/img/whirlpool/{n}.webp" alt="{esc(ALT_TEC)}" width="{w}" height="{h}" loading="lazy" decoding="async"></figure>')
def lado(figura):
    return ('<div class="tec2">' + figura + '<ol><li>Revisa tu equipo contigo presente.</li><li>Te explica la falla con palabras simples.</li><li>Te da el valor por escrito antes de reparar.</li><li>Solo repara si tú lo apruebas.</li></ol></div>')
def tile_elegir(k):
    n, alt, nombre, href, nota = EQT[k]; w, h = dim(n)
    return (f'<a class="tile" href="{href}"><span class="ti-img"><img loading="lazy" src="/img/whirlpool/{n}.webp" alt="{esc(alt)} en Bucaramanga" width="{w}" height="{h}"></span>'
            f'<b>{esc(nombre)}</b><small>{esc(nota)}</small><span class="go">Elegir →</span></a>')
# una sola sección de equipos: se agregan al selector existente los dos productos que le faltaban
i = t.index('<div class="tiles">'); j = t.index("</div>", i)
t = t[:j] + tile_elegir("hor") + tile_elegir("cen") + t[j:]
bloque = (CSS +
          seccion("filtros-de-agua", "Filtros de agua para refrigeradores Whirlpool", "Referencias de filtros del dispensador de agua y hielo. El técnico confirma la que corresponde a tu modelo antes de cambiarla.", filtros()) +
          seccion("tecnico-a-domicilio", "Así llega tu técnico a casa", "Llega con su tablet y sus herramientas, revisa el equipo contigo presente, te explica la falla y te da el valor por escrito antes de reparar.", lado(figtec(480)), alt=True) +
          seccion("despues-de-la-visita", "Tu lavandería funcionando otra vez", "Después de la visita, tu lavadora y tu secadora Whirlpool vuelven a trabajar con normalidad y tu familia a lo suyo.", "<figure style='margin:14px 0 0'>" + f'<img src="/img/whirlpool/familia-whirlpool-lavanderia.webp" alt="Familia con su lavadora y secadora Whirlpool funcionando bien en Bucaramanga" width="{dim("familia-whirlpool-lavanderia")[0]}" height="{dim("familia-whirlpool-lavanderia")[1]}" loading="lazy" decoding="async" style="aspect-ratio:auto;max-height:460px;width:auto;max-width:100%;border-radius:14px;display:block">' + "</figure>") +
          seccion("otros-productos", "Otros productos de la línea Whirlpool", "Si tienes otro equipo de la marca, escríbenos y te decimos si podemos atenderlo.", otros, alt=True))
i = t.index('id="equipos"'); j = t.index("<section", i + 10)
t = t[:j] + bloque + t[j:]; t = t.replace("zonas y zonas con visita a domicilio", "zonas y municipios con visita a domicilio"); home.write_text(t, encoding="utf-8")

# quiénes somos: el técnico en tu casa
f = W / "quienes-somos" / "index.html"; t = f.read_text(encoding="utf-8"); k = '<section class="band"'
if k in t:
    blk = seccion("tecnico-en-tu-casa", "Nuestro técnico en tu casa", "Así trabajamos: el técnico llega, revisa tu equipo contigo presente y te explica el diagnóstico antes de reparar.", lado(figtec(480)))
    f.write_text(t.replace(k, blk + k, 1), encoding="utf-8")
# páginas de equipo y del filtro de agua
PAG = {"reparacion-neveras": (["nev"], True), "reparacion-lavadoras": (["lav", "cen"], False), "reparacion-secadoras": (["sec", "cen"], False),
       "reparacion-cocinas-y-hornos": (["est", "hor"], False), "reparacion-lavavajillas": (["lvv"], False)}
for slug, (keys, conf) in PAG.items():
    f = W / slug / "index.html"; t = f.read_text(encoding="utf-8")
    extra = {"reparacion-secadoras": ("tecnico-whirlpool-reparando-secadora", "Técnico Whirlpool reparando una secadora en Bucaramanga"), "reparacion-lavadoras": ("familia-whirlpool-lavanderia", "Familia con su lavadora y secadora Whirlpool funcionando bien en Bucaramanga")}.get(slug)
    fx = ("<figure style='margin:18px 0 0'>" + (lambda n, a: f'<img src="/img/whirlpool/{n}.webp" alt="{esc(a)}" width="{dim(n)[0]}" height="{dim(n)[1]}" loading="lazy" decoding="async" style="aspect-ratio:auto;max-height:420px;width:auto;max-width:100%;border-radius:14px;display:block">')(*extra) + "</figure>") if extra else ""
    cuerpo = grid(keys) + fx + (("<h3 style='margin-top:18px'>Filtros de agua del dispensador</h3>" + filtros()) if conf else "")
    nombre = {"reparacion-neveras": "neveras", "reparacion-lavadoras": "lavadoras", "reparacion-secadoras": "secadoras", "reparacion-cocinas-y-hornos": "estufas y hornos", "reparacion-lavavajillas": "lavavajillas"}[slug]
    blk = CSS + seccion("productos", f"Productos Whirlpool: {nombre} que reparamos", "Estos son los equipos Whirlpool que revisamos y reparamos a domicilio en Bucaramanga.", cuerpo)
    k = '<section class="band"'; assert k in t; f.write_text(t.replace(k, blk + k, 1), encoding="utf-8")
f = W / "busquedas" / "filtro-de-agua-nevera-whirlpool-bucaramanga" / "index.html"; t = f.read_text(encoding="utf-8")
k = '<section class="s alt"><div class="w"><h2>Qué puedes hacer antes de la visita'
k = '<section class="s"><div class="w"><h2>Qué puedes hacer antes de la visita'
assert k in t
blk = CSS + seccion("filtros", "Referencias de filtros de agua Whirlpool", "Estas son las referencias que revisamos. Escríbenos la foto de la etiqueta de tu nevera y confirmamos cuál lleva.", filtros(), alt=True)
f.write_text(t.replace(k, blk + k, 1), encoding="utf-8")
print("productos: portada + 5 páginas de equipo + filtro")
