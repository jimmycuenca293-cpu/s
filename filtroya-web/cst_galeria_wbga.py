# -*- coding: utf-8 -*-
"""Whirlpool Bucaramanga: añade la galería con TODAS las fotos Whirlpool del banco (técnicos, recepción, equipos y filtros de repuesto).
Uso: python3 cst_galeria_wbga.py <carpeta_salida> <dominio>"""
import html, json, pathlib, re, shutil, sys, datetime
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); DOM = sys.argv[2].rstrip("/"); AQUI = pathlib.Path(__file__).resolve().parent
esc = html.escape; HOY = datetime.date.today().isoformat()
IMG = OUT / "img" / "whirlpool"
# fotos que el generador no usa: se copian desde el banco
for src in (pathlib.Path("/tmp/cst_src/whirlpool"), AQUI / "st_img" / "cst" / "whirlpool"):
    for f in src.glob("*.webp"):
        if "logo" in f.name: continue
        if not (IMG / f.name).exists(): shutil.copy2(f, IMG / f.name)
for n in ("1", "2", "3", "4", "5", "ex"):
    shutil.copy2(AQUI / "sitios" / "whirlpool" / "img" / f"wp-{n}-o-400.webp", IMG / f"filtro-agua-refrigerador-whirlpool-{n}.webp")
TEC = {"tecnico-whirlpool-con-camioneta": "Técnico Whirlpool con su tablet y su maleta de herramientas junto a la camioneta", "tecnico-whirlpool-reparando-secadora": "Técnico Whirlpool reparando una secadora en el cuarto de lavado", "familia-whirlpool-lavanderia": "Familia con su lavadora y secadora Whirlpool funcionando bien tras la visita", "tecnico-whirlpool-perfil": "Técnico Whirlpool listo para una visita a domicilio", "tecnico-whirlpool-diagnostico-cliente": "Técnico Whirlpool explicando el diagnóstico a un cliente",
       "tecnico-whirlpool-diagnostico-nevera": "Técnico Whirlpool revisando una nevera", "tecnico-whirlpool-diagnostico-lavadora-1": "Técnico Whirlpool diagnosticando una lavadora",
       "tecnico-whirlpool-diagnostico-lavadora-2": "Técnico Whirlpool abriendo una lavadora de carga frontal", "recepcion-whirlpool-1": "Asesora del servicio técnico Whirlpool atendiendo en recepción",
       "recepcion-whirlpool-2": "Recepción del servicio técnico Whirlpool"}
EQ = {"producto-nevera-whirlpool": "Nevera Whirlpool de dos puertas con dispensador", "producto-lavadora-whirlpool": "Lavadora Whirlpool", "producto-secadora-whirlpool": "Secadora Whirlpool", "producto-centro-lavado-whirlpool": "Centro de lavado Whirlpool",
      "producto-estufa-whirlpool": "Estufa Whirlpool", "producto-horno-empotrable-whirlpool": "Horno empotrable Whirlpool", "producto-lavavajillas-whirlpool": "Lavavajillas Whirlpool"}
FIL = {f"filtro-agua-refrigerador-whirlpool-{n}": f"Filtro de agua para refrigerador Whirlpool, referencia {n}" for n in ("1", "2", "3", "4", "5")}
FIL["filtro-agua-refrigerador-whirlpool-ex"] = "Filtro de agua externo para refrigerador Whirlpool"
def fig(n, d, ciudad=True):
    p = IMG / f"{n}.webp"; w, h = Image.open(p).size
    return f'<figure><img src="/img/whirlpool/{n}.webp" alt="{esc(d)}{" en Bucaramanga" if ciudad else ""}" width="{w}" height="{h}" loading="lazy" decoding="async" style="aspect-ratio:auto"><figcaption>{esc(d)}</figcaption></figure>'
grid = lambda lst, c=True: '<div class="gal2">' + "".join(fig(n, d, c) for n, d in lst.items()) + "</div>"
base = (OUT / "whirlpool" / "quienes-somos" / "index.html").read_text(encoding="utf-8")
TIT = "Galería de fotos | Técnicos y equipos Whirlpool en Bucaramanga"
DESC = "Fotos del servicio técnico Whirlpool a domicilio en Bucaramanga: técnicos en visita, neveras, lavadoras, secadoras, cocinas y filtros. WhatsApp +57 301 381 0242."
URL = f"{DOM}/whirlpool/galeria/"
wa = "https://wa.me/573013810242?text=Hola%2C%20necesito%20servicio%20t%C3%A9cnico%20Whirlpool%20en%20Bucaramanga"
faq = [("¿Cómo es la visita del técnico Whirlpool en Bucaramanga?", "El técnico llega a tu casa o apartamento, revisa el equipo, te explica la falla y te confirma el valor antes de reparar."),
       ("¿Qué equipos Whirlpool reparan en Bucaramanga?", "Neveras, lavadoras, secadoras, cocinas y hornos, lavavajillas y centros de lavado."),
       ("¿Las fotos de filtros son los repuestos que cambian?", "Son referencias de filtros de agua para refrigerador. Antes de cambiar uno, el técnico confirma la referencia que corresponde a tu modelo.")]
main = ('<main id="contenido"><section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">Whirlpool · Galería</span><h1>Galería: técnicos y equipos Whirlpool en Bucaramanga</h1><p>Así es la visita a domicilio y los equipos Whirlpool que reparamos en Bucaramanga.</p>'
        f'<p><a class="btn" href="{wa}" target="_blank" rel="noopener">Escribir por WhatsApp</a> <a class="btn o" href="tel:+573013810242">Llamar +57 301 381 0242</a></p></div>'
        f'<img src="/img/whirlpool/tecnico-whirlpool-diagnostico-nevera.webp" alt="Técnico Whirlpool reparando una nevera en Bucaramanga" fetchpriority="high" decoding="async"></div></section>'
        '<style>.gal2{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}.gal2 figure{margin:0;background:#fff;border:1px solid #e3e8f2;border-radius:14px;overflow:hidden}.gal2 img{width:100%;height:auto;display:block;background:#f4f6fa}.gal2 figcaption{padding:10px 12px;font-size:.9rem;color:#445}</style>'
        f'<section class="s"><div class="w"><h2>El técnico en tu casa</h2>{grid(TEC)}</div></section>'
        f'<section class="s alt"><div class="w"><h2>Equipos Whirlpool que reparamos</h2>{grid(EQ, False)}</div></section>'
        f'<section class="s"><div class="w"><h2>Filtros de agua para refrigerador Whirlpool</h2><p>Referencias de filtros que revisamos y cambiamos en neveras con dispensador de agua y hielo. El técnico confirma la referencia de tu modelo antes del cambio.</p>{grid(FIL, False)}</div></section>'
        '<section class="s alt"><div class="w"><h2>Preguntas sobre el servicio</h2>' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq) + '</div></section>'
        '<section class="s"><div class="w"><h2>Más información</h2><div class="pills"><a class="pill" href="/whirlpool/reparacion-neveras/">Reparación de neveras Whirlpool</a><a class="pill" href="/whirlpool/reparacion-lavadoras/">Reparación de lavadoras Whirlpool</a><a class="pill" href="/whirlpool/cobertura/">Zonas donde atendemos</a><a class="pill" href="/whirlpool/fallas/">Fallas frecuentes</a><a class="pill" href="/">Inicio</a></div></div></section></main>')
t = re.sub(r"<main id=\"contenido\">.*?</main>", lambda m: main, base, flags=re.S)
t = re.sub(r"<title>.*?</title>", f"<title>{esc(TIT)}</title>", t, count=1)
t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), t, count=1)
t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), t)
t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + esc(TIT), t)
t = t.replace(f"{DOM}/whirlpool/quienes-somos/", URL)
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "ImageGallery", "name": TIT, "url": URL, "inLanguage": "es-CO", "image": [{"@type": "ImageObject", "contentUrl": f"{DOM}/img/whirlpool/{n}.webp", "name": d} for n, d in {**TEC, **EQ, **FIL}.items()]},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Inicio", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Galería", "item": URL}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
t = t.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
(OUT / "whirlpool" / "galeria").mkdir(exist_ok=True); (OUT / "whirlpool" / "galeria" / "index.html").write_text(t, encoding="utf-8")
# sitemap + enlace desde la portada y desde el pie
sm = OUT / "sitemap-whirlpool.xml"; s = sm.read_text(encoding="utf-8")
s = s.replace("</urlset>", f"<url><loc>{URL}</loc><lastmod>{HOY}</lastmod><priority>0.6</priority></url></urlset>"); sm.write_text(s, encoding="utf-8")
ix = OUT / "index.html"; h = ix.read_text(encoding="utf-8")
_t0 = "Servicio Técnico Whirlpool en Bucaramanga | Neveras, lavadoras y secadoras"; _t1 = "Servicio Técnico Whirlpool en Bucaramanga | A domicilio"
h = h.replace(_t0, _t1)      # título de la portada ≤ 60 caracteres
a = '<li><a href="/whirlpool/diagnostico-por-sintoma/">Diagnóstico por síntoma</a></li>'
assert h.count(a) >= 1
h = h.replace(a, a + '<li><a href="/whirlpool/galeria/">Galería de fotos de técnicos y equipos Whirlpool</a></li>'); ix.write_text(h, encoding="utf-8")
print("galería lista:", len(TEC) + len(EQ) + len(FIL), "fotos")
