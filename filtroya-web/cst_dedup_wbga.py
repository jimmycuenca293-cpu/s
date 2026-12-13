# Quita fotos repetidas dentro de una misma página (whirlpool Bucaramanga). Corre al final del build.
import re, sys, glob, zlib
from pathlib import Path
from PIL import Image
OUT = Path(sys.argv[1]); IMG = OUT / "img" / "whirlpool"
ALT = {"tecnico-whirlpool-con-camioneta": "Técnico Whirlpool con su tablet y su maleta de herramientas junto a la camioneta, listo para una visita a domicilio en Bucaramanga",
 "tecnico-whirlpool-reparando-secadora": "Técnico Whirlpool reparando una secadora en Bucaramanga",
 "familia-whirlpool-lavanderia": "Familia con su lavadora y secadora Whirlpool funcionando bien en Bucaramanga",
 "tecnico-whirlpool-perfil": "Técnico Whirlpool listo para una visita a domicilio en Bucaramanga",
 "tecnico-whirlpool-diagnostico-cliente": "Técnico Whirlpool explicando el diagnóstico a un cliente en Bucaramanga",
 "tecnico-whirlpool-diagnostico-nevera": "Técnico Whirlpool revisando una nevera en Bucaramanga",
 "tecnico-whirlpool-diagnostico-lavadora-1": "Técnico Whirlpool diagnosticando una lavadora en Bucaramanga",
 "tecnico-whirlpool-diagnostico-lavadora-2": "Técnico Whirlpool abriendo una lavadora de carga frontal en Bucaramanga",
 "recepcion-whirlpool-1": "Asesora del servicio técnico Whirlpool atendiendo a un cliente en Bucaramanga",
 "recepcion-whirlpool-2": "Asesora del servicio técnico Whirlpool atendiendo a un cliente en Bucaramanga"}
GEN = ["tecnico-whirlpool-perfil", "tecnico-whirlpool-diagnostico-cliente", "tecnico-whirlpool-con-camioneta", "recepcion-whirlpool-1", "recepcion-whirlpool-2"]
TOP = {"nevera": ["tecnico-whirlpool-diagnostico-nevera"], "lavadora": ["tecnico-whirlpool-diagnostico-lavadora-1", "tecnico-whirlpool-diagnostico-lavadora-2", "familia-whirlpool-lavanderia"],
       "secadora": ["tecnico-whirlpool-reparando-secadora"], "centro": ["tecnico-whirlpool-diagnostico-lavadora-1"]}
IMGRE = re.compile(r'<img\b[^>]*?src="/img/whirlpool/([a-z0-9-]+)\.webp"[^>]*>')
def es_tile(t, pos):
    pre = t[max(0, pos - 220):pos]
    return 'class="prd"' in pre or "ti-img" in pre or 'class="tile"' in pre
def nuevo_tag(tag, n):
    w, h = Image.open(IMG / f"{n}.webp").size
    tag = re.sub(r'src="[^"]*"', f'src="/img/whirlpool/{n}.webp"', tag, 1)
    tag = re.sub(r'alt="[^"]*"', 'alt="' + ALT[n].replace('"', "&quot;") + '"', tag, 1)
    tag = re.sub(r'width="\d+"', f'width="{w}"', tag, count=1); tag = re.sub(r'height="\d+"', f'height="{h}"', tag, count=1)
    tag = re.sub(r'\s(srcset|sizes)="[^"]*"', "", tag)
    if (IMG / f"{n}-w640.webp").exists():
        tag = tag[:-1] + f' srcset="/img/whirlpool/{n}-w640.webp 640w, /img/whirlpool/{n}.webp {w}w" sizes="(max-width:640px) 100vw, 640px">'
    return tag
cambios = 0; sin_resolver = []
for f in sorted(OUT.rglob("index.html")):
    rel = str(f.relative_to(OUT))
    if rel.startswith("whirlpool/galeria"):
        t = f.read_text(encoding="utf-8"); head, body = t.split("</head>", 1)
        # la foto de cabecera repite una de la galería: se quita la de la cabecera
        m = re.search(r'<img src="/img/whirlpool/tecnico-whirlpool-diagnostico-nevera\.webp"[^>]*>', body)
        if m and body.count("tecnico-whirlpool-diagnostico-nevera.webp") > 1:
            body = body[:m.start()] + body[m.end():]; f.write_text(head + "</head>" + body, encoding="utf-8"); cambios += 1
        continue
    t = f.read_text(encoding="utf-8")
    if "</head>" not in t: continue
    head, body = t.split("</head>", 1)
    for _ in range(6):
        ms = list(IMGRE.finditer(body)); cnt = {}
        for m in ms: cnt.setdefault(m.group(1), []).append(m)
        dup = [(k, v) for k, v in cnt.items() if len(v) > 1]
        if not dup: break
        k, v = dup[0]
        cand = [m for m in v if not es_tile(body, m.start())]
        if not cand: sin_resolver.append(rel); break
        m = cand[-1]
        usados = set(cnt)
        tema = [n for key, ns in TOP.items() if key in rel for n in ns]
        r = zlib.crc32(rel.encode()) % len(GEN); gen = GEN[r:] + GEN[:r]
        pool = [n for n in tema + gen + list(ALT) if n not in usados and (IMG / f"{n}.webp").exists()]
        if not pool: sin_resolver.append(rel); break
        body = body[:m.start()] + nuevo_tag(m.group(0), pool[0]) + body[m.end():]; cambios += 1
    f.write_text(head + "</head>" + body, encoding="utf-8")
print("dedup: cambios", cambios, "sin resolver", len(sin_resolver), sin_resolver[:5])
