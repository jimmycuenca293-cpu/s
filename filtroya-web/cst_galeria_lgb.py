# -*- coding: utf-8 -*-
"""LG Bucaramanga: añade la galería con TODAS las fotos LG del banco (técnicos, recepción y equipos).
Uso: python3 cst_galeria_lgb.py <carpeta_salida> <dominio> [telefono_wa]"""
import html, json, pathlib, re, shutil, sys, datetime
from PIL import Image
OUT = pathlib.Path(sys.argv[1]); DOM = sys.argv[2].rstrip("/"); AQUI = pathlib.Path(__file__).resolve().parent
WA = sys.argv[3] if len(sys.argv) > 3 else "573206317302"; TEL = "+57 " + WA[2:5] + " " + WA[5:8] + " " + WA[8:]
esc = html.escape; HOY = datetime.date.today().isoformat()
IMG = OUT / "img" / "lg"
for src in (pathlib.Path("/tmp/cst_src/lg"), AQUI / "st_img" / "cst" / "lg"):  # fotos que el generador no usa
    for f in src.glob("*.webp"):
        if "logo" in f.name: continue
        if not (IMG / f.name).exists(): shutil.copy2(f, IMG / f.name)
TEC = {"tecnico-lg-domicilio": "Técnico LG saludando a una clienta en la puerta de su casa", "tecnico-lg-explicando-diagnostico-nevera-cliente": "Técnico LG explicando el diagnóstico de una nevera a la clienta",
       "tecnico-lg-reparando-lavadora-cliente-hogar": "Técnico LG reparando una lavadora en la cocina de un hogar", "tecnico-lg-reparando-lavadora-dos-tecnicos": "Dos técnicos LG reparando una lavadora con su caja de herramientas",
       "tecnico-lg-sonriendo-tableta-oficina": "Técnico LG con su tablet, listo para una visita a domicilio", "tecnico-lg-recepcion-1": "Técnico LG con su maleta frente al mostrador de atención",
       "recepcion-lg-tecnico-asesora-mostrador-oficina": "Técnico LG coordinando una visita con la asesora en el mostrador", "asesora-lg-atencion-cliente": "Asesora de atención al cliente LG tomando una llamada",
       "asesora-lg-escritorio-oficina-sonriendo": "Asesora LG en su escritorio de la oficina de atención", "asesora-lg-telefono": "Asesora LG atendiendo por teléfono una solicitud de servicio"}
EQ = {"producto-nevera-lg-french-door-negra": "Nevera LG French Door negra", "producto-nevera-lg": "Nevera LG con dispensador de agua", "producto-refrigerador-lg-top-freezer": "Refrigerador LG con congelador superior",
      "producto-lavadora-lg-carga-frontal-gris": "Lavadora LG de carga frontal", "producto-lavadora-lg-carga-superior-negra": "Lavadora LG de carga superior negra", "producto-lavadora-lg-carga-superior": "Lavadora LG de carga superior",
      "producto-secadora-lg-blanca-carga-frontal": "Secadora LG blanca de carga frontal", "producto-secadora-lg-carga-frontal": "Secadora LG de carga frontal", "producto-centro-lavado-lg-washtower": "Centro de lavado LG WashTower",
      "producto-centro-lavado-lg-torre-gris": "Centro de lavado LG en torre", "producto-lavavajillas-lg": "Lavavajillas LG", "producto-aire-lg-dual-inverter": "Aire acondicionado LG Dual Inverter"}
def fig(n, d, ciudad=True):
    w, h = Image.open(IMG / f"{n}.webp").size
    return f'<figure><img src="/img/lg/{n}.webp" alt="{esc(d)}{" en Bucaramanga" if ciudad else ""}" width="{w}" height="{h}" loading="lazy" decoding="async" style="aspect-ratio:auto"><figcaption>{esc(d)}</figcaption></figure>'
grid = lambda lst, c=True: '<div class="gal2">' + "".join(fig(n, d, c) for n, d in lst.items()) + "</div>"
base = (OUT / "lg" / "quienes-somos" / "index.html").read_text(encoding="utf-8")
TIT = "Galería de fotos | Técnicos y equipos LG en Bucaramanga"
DESC = f"Fotos del servicio técnico LG a domicilio en Bucaramanga: técnicos en visita, neveras, lavadoras, secadoras, aires y lavavajillas. WhatsApp {TEL}."
URL = f"{DOM}/lg/galeria/"
wa = f"https://wa.me/{WA}?text=Hola%2C%20necesito%20servicio%20t%C3%A9cnico%20LG%20en%20Bucaramanga"
faq = [("¿Cómo es la visita del técnico LG en Bucaramanga?", "El técnico llega a tu casa o apartamento, revisa el equipo, te explica la falla y te confirma el valor antes de reparar."),
       ("¿Qué equipos LG reparan en Bucaramanga?", "Neveras, lavadoras, secadoras, centros de lavado, aires acondicionados y lavavajillas.")]
main = ('<main id="contenido"><section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">LG · Galería</span><h1>Galería: técnicos y equipos LG en Bucaramanga</h1><p>Así es la visita a domicilio y los equipos LG que reparamos en Bucaramanga.</p>'
        f'<p><a class="btn" href="{wa}" target="_blank" rel="noopener">Escribir por WhatsApp</a> <a class="btn o" href="tel:+{WA}">Llamar {TEL}</a></p></div>'
        '<img src="/img/lg/tecnico-lg-explicando-diagnostico-nevera-cliente.webp" alt="Técnico LG reparando una nevera en Bucaramanga" fetchpriority="high" decoding="async" width="1024" height="765"></div></section>'
        '<style>.gal2{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:16px}.gal2 figure{margin:0;background:#fff;border:1px solid #e3e8f2;border-radius:14px;overflow:hidden}.gal2 img{width:100%;height:auto;display:block;background:#f4f6fa}.gal2 figcaption{padding:10px 12px;font-size:.9rem;color:#445}</style>'
        f'<section class="s"><div class="w"><h2>El técnico en tu casa</h2>{grid(TEC)}</div></section>'
        f'<section class="s alt"><div class="w"><h2>Equipos LG que reparamos</h2>{grid(EQ, False)}</div></section>'
        '<section class="s"><div class="w"><h2>Preguntas sobre el servicio</h2>' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq) + '</div></section>'
        '<section class="s alt"><div class="w"><h2>Más información</h2><div class="pills"><a class="pill" href="/lg/reparacion-neveras/">Reparación de neveras LG</a><a class="pill" href="/lg/reparacion-lavadoras/">Reparación de lavadoras LG</a><a class="pill" href="/lg/cobertura/">Zonas donde atendemos</a><a class="pill" href="/lg/fallas/">Fallas frecuentes</a><a class="pill" href="/lg/codigos-de-error/">Códigos de error LG</a></div></div></section></main>')
t = re.sub(r"<main id=\"contenido\">.*?</main>", lambda m: main, base, flags=re.S)
t = re.sub(r"<title>.*?</title>", f"<title>{esc(TIT)}</title>", t, count=1)
t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), t, count=1)
t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), t)
t = re.sub(r'(<meta (?:property|name)="(?:og|twitter):title" content=")[^"]*', lambda m: m.group(1) + esc(TIT), t)
t = t.replace(f"{DOM}/lg/quienes-somos/", URL)
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "ImageGallery", "name": TIT, "url": URL, "inLanguage": "es-CO", "image": [{"@type": "ImageObject", "contentUrl": f"{DOM}/img/lg/{n}.webp", "name": d} for n, d in {**TEC, **EQ}.items()]},
    {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Inicio", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Galería", "item": URL}]},
    {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
t = t.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
(OUT / "lg" / "galeria").mkdir(exist_ok=True); (OUT / "lg" / "galeria" / "index.html").write_text(t, encoding="utf-8")
sm = OUT / "sitemap-lg.xml"; s = sm.read_text(encoding="utf-8")
s = s.replace("</urlset>", f"<url><loc>{URL}</loc><lastmod>{HOY}</lastmod><priority>0.6</priority></url></urlset>"); sm.write_text(s, encoding="utf-8")
ix = OUT / "index.html"; h = ix.read_text(encoding="utf-8")
h = h.replace("Servicio Técnico LG en Bucaramanga | Neveras, lavadoras y secadoras", "Servicio Técnico LG en Bucaramanga | A domicilio")  # título de la portada ≤ 60 caracteres
a = '<li><a href="/lg/diagnostico-por-sintoma/">Diagnóstico por síntoma</a></li>'
assert h.count(a) >= 1
h = h.replace(a, a + '<li><a href="/lg/galeria/">Galería de fotos de técnicos y equipos LG</a></li>'); ix.write_text(h, encoding="utf-8")
print("galería lista:", len(TEC) + len(EQ), "fotos")
