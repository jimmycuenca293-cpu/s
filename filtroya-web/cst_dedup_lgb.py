# Quita fotos repetidas dentro de una misma página (lg Bucaramanga). Corre al final del build.
import re, sys, glob, zlib
from pathlib import Path
from PIL import Image
OUT = Path(sys.argv[1]); IMG = OUT / "img" / "lg"
ALT = {"tecnico-lg-domicilio": "Técnico LG saludando a una clienta en la puerta de su casa en Bucaramanga",
 "tecnico-lg-explicando-diagnostico-nevera-cliente": "Técnico LG explicando el diagnóstico de una nevera a la clienta en Bucaramanga",
 "tecnico-lg-reparando-lavadora-cliente-hogar": "Técnico LG reparando una lavadora en la cocina de un hogar de Bucaramanga",
 "tecnico-lg-reparando-lavadora-dos-tecnicos": "Dos técnicos LG reparando una lavadora en Bucaramanga",
 "tecnico-lg-sonriendo-tableta-oficina": "Técnico LG con su tablet, listo para una visita a domicilio en Bucaramanga",
 "tecnico-lg-recepcion-1": "Técnico LG con su maleta de herramientas frente al mostrador de atención en Bucaramanga",
 "recepcion-lg-tecnico-asesora-mostrador-oficina": "Técnico LG coordinando una visita con la asesora de atención en Bucaramanga",
 "asesora-lg-atencion-cliente": "Asesora de atención al cliente LG tomando una solicitud de servicio en Bucaramanga",
 "asesora-lg-escritorio-oficina-sonriendo": "Asesora LG en la oficina de atención del servicio técnico en Bucaramanga",
 "asesora-lg-telefono": "Asesora LG atendiendo por teléfono una solicitud de servicio en Bucaramanga"}
GEN = ["tecnico-lg-domicilio", "tecnico-lg-sonriendo-tableta-oficina", "tecnico-lg-recepcion-1", "asesora-lg-atencion-cliente", "recepcion-lg-tecnico-asesora-mostrador-oficina", "asesora-lg-telefono", "asesora-lg-escritorio-oficina-sonriendo"]
TOP = {"nevera": ["tecnico-lg-explicando-diagnostico-nevera-cliente"], "lavadora": ["tecnico-lg-reparando-lavadora-cliente-hogar", "tecnico-lg-reparando-lavadora-dos-tecnicos"],
       "centro": ["tecnico-lg-reparando-lavadora-dos-tecnicos"]}
IMGRE = re.compile(r'<img\b[^>]*?src="/img/lg/([a-z0-9-]+)\.webp"[^>]*>')
base = lambda n: re.sub(r"-w\d+$", "", n)  # la versión reducida (-w640) es la misma foto
def es_tile(t, pos):
    pre = t[max(0, pos - 220):pos]
    return 'class="prd"' in pre or "ti-img" in pre or 'class="tile"' in pre
def nuevo_tag(tag, n):
    w, h = Image.open(IMG / f"{n}.webp").size
    tag = re.sub(r'src="[^"]*"', f'src="/img/lg/{n}.webp"', tag, 1)
    tag = re.sub(r'alt="[^"]*"', 'alt="' + ALT[n].replace('"', "&quot;") + '"', tag, 1)
    tag = re.sub(r'width="\d+"', f'width="{w}"', tag, count=1); tag = re.sub(r'height="\d+"', f'height="{h}"', tag, count=1)
    tag = re.sub(r'\s(srcset|sizes)="[^"]*"', "", tag)
    if (IMG / f"{n}-w640.webp").exists():
        tag = tag[:-1] + f' srcset="/img/lg/{n}-w640.webp 640w, /img/lg/{n}.webp {w}w" sizes="(max-width:640px) 100vw, 640px">'
    return tag
cambios = 0; sin_resolver = []
for f in sorted(OUT.rglob("index.html")):
    rel = str(f.relative_to(OUT))
    if rel.startswith("lg/galeria"):
        t = f.read_text(encoding="utf-8"); head, body = t.split("</head>", 1)
        # la foto de cabecera repite una de la galería: se quita la de la cabecera
        m = re.search(r'<img src="/img/lg/tecnico-lg-explicando-diagnostico-nevera-cliente(?:-w640)?\.webp"[^>]*>', body)
        if m and len(IMGRE.findall(body)) and sum(base(x) == "tecnico-lg-explicando-diagnostico-nevera-cliente" for x in IMGRE.findall(body)) > 1:
            body = body[:m.start()] + body[m.end():]; f.write_text(head + "</head>" + body, encoding="utf-8"); cambios += 1
        continue
    t = f.read_text(encoding="utf-8")
    if "</head>" not in t: continue
    head, body = t.split("</head>", 1)
    BG = re.compile(r'--bgi:url\(/img/lg/([a-z0-9-]+)\.webp\)')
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
            nuevo = f"--bgi:url(/img/lg/{pool[0]}.webp)" if pool else "--bgi:none"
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
    tp = next((k for k in ("nevera", "lavavajillas", "secadora", "lavadora", "aire", "centro") if k in rel), None)
    if tp:
        for _ in range(10):
            ok_para = {"nevera": ("nevera",), "lavadora": ("lavadora", "centro"), "secadora": ("secadora",)}
            esp = {"tecnico-lg-explicando-diagnostico-nevera-cliente": ("nevera",), "tecnico-lg-reparando-lavadora-cliente-hogar": ("lavadora", "centro"),
                   "tecnico-lg-reparando-lavadora-dos-tecnicos": ("lavadora", "centro")}
            malas = [m for m in IMGRE.finditer(body) if base(m.group(1)) in esp and tp not in esp[base(m.group(1))] and not es_tile(body, m.start())]
            if not malas: break
            m = malas[0]; usados = {base(x.group(1)) for x in IMGRE.finditer(body)} | {base(x.group(1)) for x in re.finditer(r'--bgi:url\(/img/lg/([a-z0-9-]+)\.webp\)', body)}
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

# títulos de más de 70 caracteres: se quita el sufijo " | Bucaramanga" / " | Servicio técnico" (el H1 ya dice Bucaramanga)
import re as _re, pathlib as _pl
_n = 0
for _f in list(_pl.Path(sys.argv[1]).rglob("index.html")):
    _t = _f.read_text(encoding="utf-8")
    _m = _re.search(r"<title>(.*?)</title>", _t)
    if _m and len(_m.group(1)) > 70 and " | " in _m.group(1):
        _new = _m.group(1).rsplit(" | ", 1)[0]
        _t = _t.replace(_m.group(1), _new); _f.write_text(_t, encoding="utf-8"); _n += 1
print("títulos acortados:", _n)
