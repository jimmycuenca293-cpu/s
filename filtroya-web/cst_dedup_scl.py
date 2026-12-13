# Quita fotos repetidas dentro de una misma página (Samsung Santiago). Corre al final del build.
import re, sys, glob, zlib
from pathlib import Path
from PIL import Image
OUT = Path(sys.argv[1]); IMG = OUT / "img" / "samsung"
ALT = {"tecnico-samsung-saluda-en-la-puerta": "Técnico Samsung saludando a un cliente en la puerta de su casa en Santiago",
 "tecnico-explicando-diagnostico-con-tablet": "Técnico explicando el diagnóstico con una tablet a un cliente en su living en Santiago",
 "tecnico-saluda-al-cliente-en-su-casa": "Técnico dando la mano a un cliente en la entrada de su casa en Santiago",
 "tecnico-samsung-visita-a-domicilio-1": "Técnico Samsung revisando un refrigerador en una cocina de Santiago",
 "asesora-servicio-tecnico-samsung-por-telefono": "Asesora tomando por teléfono una solicitud de servicio técnico Samsung en Santiago",
 "asesora-atendiendo-cliente-en-mostrador": "Asesora atendiendo a un cliente en el mostrador del servicio técnico en Santiago",
 "tecnico-reparando-refrigeradora-samsung-en-cocina": "Técnico reparando un refrigerador Samsung en la cocina de un hogar de Santiago",
 "tecnico-samsung-reparando-lavadora-a-domicilio": "Técnico Samsung reparando una lavadora a domicilio en Santiago",
 "tecnico-samsung-revision-en-casa": "Técnico Samsung revisando un equipo en la cocina de un cliente en Santiago",
 "tecnico-samsung-visita-a-domicilio-3": "Técnico Samsung saludando desde la puerta de una casa en Santiago",
 "tecnico-samsung-visita-a-domicilio-2": "Técnico Samsung revisando un refrigerador con el cliente presente en Santiago",
 "tecnico-samsung-visita-a-domicilio-5": "Técnico Samsung diagnosticando un equipo en una cocina de Santiago",
 "tecnico-samsung-visita-a-domicilio-7": "Técnico Samsung saludando a un cliente en la entrada de su casa en Santiago"}
GEN = ["tecnico-samsung-saluda-en-la-puerta", "tecnico-explicando-diagnostico-con-tablet", "tecnico-saluda-al-cliente-en-su-casa",
       "asesora-servicio-tecnico-samsung-por-telefono", "asesora-atendiendo-cliente-en-mostrador", "tecnico-samsung-visita-a-domicilio-3", "tecnico-samsung-visita-a-domicilio-7", "tecnico-samsung-revision-en-casa"]
TOP = {"refrigeradores": ["tecnico-reparando-refrigeradora-samsung-en-cocina", "tecnico-samsung-visita-a-domicilio-1", "tecnico-samsung-visita-a-domicilio-2"],
       "lavadoras": ["tecnico-samsung-reparando-lavadora-a-domicilio"], "secadoras": []}
IMGRE = re.compile(r'<img\b[^>]*?src="/img/samsung/([a-z0-9-]+)\.webp"[^>]*>')
base = lambda n: re.sub(r"-w\d+$", "", n)  # la versión reducida (-w640) es la misma foto
def es_tile(t, pos):
    pre = t[max(0, pos - 220):pos]
    return 'class="prd"' in pre or "ti-img" in pre or 'class="tile"' in pre
def nuevo_tag(tag, n):
    w, h = Image.open(IMG / f"{n}.webp").size
    tag = re.sub(r'src="[^"]*"', f'src="/img/samsung/{n}.webp"', tag, 1)
    tag = re.sub(r'alt="[^"]*"', 'alt="' + ALT[n].replace('"', "&quot;") + '"', tag, 1)
    tag = re.sub(r'width="\d+"', f'width="{w}"', tag, count=1); tag = re.sub(r'height="\d+"', f'height="{h}"', tag, count=1)
    tag = re.sub(r'\s(srcset|sizes)="[^"]*"', "", tag)
    if (IMG / f"{n}-w640.webp").exists():
        tag = tag[:-1] + f' srcset="/img/samsung/{n}-w640.webp 640w, /img/samsung/{n}.webp {w}w" sizes="(max-width:640px) 100vw, 640px">'
    return tag
cambios = 0; sin_resolver = []
for f in sorted(OUT.rglob("index.html")):
    rel = str(f.relative_to(OUT))
    if rel.startswith("samsung/galeria"):
        t = f.read_text(encoding="utf-8"); head, body = t.split("</head>", 1)
        # la foto de cabecera repite una de la galería: se quita la de la cabecera
        m = re.search(r'<img src="/img/samsung/tecnico-samsung-saluda-en-la-puerta(?:-w640)?\.webp"[^>]*>', body)
        if m and len(IMGRE.findall(body)) and sum(base(x) == "tecnico-samsung-saluda-en-la-puerta" for x in IMGRE.findall(body)) > 1:
            body = body[:m.start()] + body[m.end():]; f.write_text(head + "</head>" + body, encoding="utf-8"); cambios += 1
        continue
    t = f.read_text(encoding="utf-8")
    if "</head>" not in t: continue
    head, body = t.split("</head>", 1)
    BG = re.compile(r'--bgi:url\(/img/samsung/([a-z0-9-]+)\.webp\)')
    for _ in range(14):
        ims = list(IMGRE.finditer(body)); bgs = list(BG.finditer(body)); cnt = {}
        for m in ims: cnt.setdefault(base(m.group(1)), []).append(("i", m))
        for m in bgs: cnt.setdefault(base(m.group(1)), []).append(("b", m))
        dup = [(k, v) for k, v in cnt.items() if len(v) > 1]
        if not dup: break
        k, v = dup[0]
        fondos = [x for x in v if x[0] == "b"]; fotos = [x for x in v if x[0] == "i" and not es_tile(body, x[1].start())]
        elegido = fondos[-1] if fondos else (fotos[-1] if fotos else None)
        if not elegido: sin_resolver.append(rel); break
        tipo, m = elegido
        usados = set(cnt)
        tema = [n for key, ns in TOP.items() if key in rel for n in ns]
        r = zlib.crc32(rel.encode()) % len(GEN); gen = GEN[r:] + GEN[:r]
        # fotos con sentido en la página: las del tema y las generales de técnico; los fondos (decorativos) pueden usar cualquiera
        pool = [n for n in tema + gen if n not in usados and (IMG / f"{n}.webp").exists()]
        if tipo == "b":
            pool += [n for n in ALT if n not in usados and n not in pool and (IMG / f"{n}.webp").exists()]
            nuevo = f"--bgi:url(/img/samsung/{pool[0]}.webp)" if pool else "--bgi:none"
            body = body[:m.start()] + nuevo + body[m.end():]; cambios += 1; continue
        if not pool:  # no quedan fotos distintas: se quita la repetida (con su <figure> si es lo único que lleva)
            ini = body.rfind("<figure", 0, m.start()); fin = body.find("</figure>", m.end())
            if ini != -1 and fin != -1 and "</figure>" not in body[ini:m.start()] and len(IMGRE.findall(body[ini:fin])) == 1:
                body = body[:ini] + body[fin + 9:]
            else:
                body = body[:m.start()] + body[m.end():]
            cambios += 1; continue
        body = body[:m.start()] + nuevo_tag(m.group(0), pool[0]) + body[m.end():]; cambios += 1
    # fotos de un equipo en la página de otro equipo (ej. "revisando una nevera" en una página de secadoras)
    tp = next((k for k in ("refrigeradores", "lavavajillas", "microondas", "secadoras", "lavadoras", "aires", "cocinas") if k in rel), None)
    if tp:
        for _ in range(10):
            esp = {"tecnico-reparando-refrigeradora-samsung-en-cocina": ("refrigeradores",), "tecnico-samsung-visita-a-domicilio-1": ("refrigeradores",),
                   "tecnico-samsung-visita-a-domicilio-2": ("refrigeradores",), "tecnico-samsung-reparando-lavadora-a-domicilio": ("lavadoras",)}
            malas = [m for m in IMGRE.finditer(body) if base(m.group(1)) in esp and tp not in esp[base(m.group(1))] and not es_tile(body, m.start())]
            if not malas: break
            m = malas[0]; usados = {base(x.group(1)) for x in IMGRE.finditer(body)} | {base(x.group(1)) for x in re.finditer(r'--bgi:url\(/img/samsung/([a-z0-9-]+)\.webp\)', body)}
            tema = [n for key, ns in TOP.items() if key in rel for n in ns]
            r = zlib.crc32(rel.encode()) % len(GEN); gen = GEN[r:] + GEN[:r]
            pool = [n for n in tema + gen if n not in usados and (IMG / f"{n}.webp").exists()]
            if pool: body = body[:m.start()] + nuevo_tag(m.group(0), pool[0]) + body[m.end():]
            else:
                ini = body.rfind("<figure", 0, m.start()); fin = body.find("</figure>", m.end())
                if ini != -1 and fin != -1 and "</figure>" not in body[ini:m.start()] and len(IMGRE.findall(body[ini:fin])) == 1: body = body[:ini] + body[fin + 9:]
                else: body = body[:m.start()] + body[m.end():]
            cambios += 1
    f.write_text(head + "</head>" + body, encoding="utf-8")
print("dedup: cambios", cambios, "sin resolver", len(sin_resolver), sin_resolver[:5])

# títulos de más de 70 caracteres: se quita el sufijo " | Santiago" (el H1 ya dice Santiago)
import re as _re, pathlib as _pl
_n = 0
for _f in list(_pl.Path(sys.argv[1]).rglob("index.html")):
    _t = _f.read_text(encoding="utf-8")
    _m = _re.search(r"<title>(.*?)</title>", _t)
    if _m and len(_m.group(1)) > 70 and " | " in _m.group(1):
        _new = _m.group(1).rsplit(" | ", 1)[0]
        _t = _t.replace(_m.group(1), _new); _f.write_text(_t, encoding="utf-8"); _n += 1
print("títulos acortados:", _n)
