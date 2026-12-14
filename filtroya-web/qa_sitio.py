# -*- coding: utf-8 -*-
"""Revisión de un sitio ya construido (carpeta de salida). Uso: python3 qa_sitio.py <carpeta> [dominio]
Cuenta: enlaces internos rotos, imágenes sin alt o inexistentes, títulos y descripciones repetidos o fuera de rango, H1 distinto de 1,
JSON-LD inválido, fotos repetidas dentro de una misma página y palabras que no deben salir ("independiente")."""
import collections
import json
import pathlib
import re
import sys
import urllib.parse

OUT = pathlib.Path(sys.argv[1])
DOM = (sys.argv[2] if len(sys.argv) > 2 else "").rstrip("/")
HREF = re.compile(r'(?:href|src)="([^"#?][^"]*)')
files = sorted(OUT.rglob("*.html"))
existentes = set()
for f in OUT.rglob("*"):
    if f.is_file():
        existentes.add("/" + f.relative_to(OUT).as_posix())


def existe(u):
    u = urllib.parse.unquote(u.split("#")[0].split("?")[0])
    if u in existentes:
        return True
    if u.endswith("/") and (u + "index.html") in existentes:
        return True
    return (u + "/index.html") in existentes


rotos, sin_alt, titulos, descs, h1mal, ldmal, largos, d_corta, d_larga, reps, indep = [], 0, collections.defaultdict(list), collections.defaultdict(list), [], [], 0, 0, 0, [], 0
n_img_rotas = 0
for f in files:
    t = f.read_text(encoding="utf-8")
    rel = "/" + f.relative_to(OUT).as_posix()
    for u in HREF.findall(t):
        if u.startswith(("http", "tel:", "mailto:", "data:", "//", "javascript:", "https:")):
            if DOM and u.startswith(DOM):
                u = u[len(DOM):] or "/"
            else:
                continue
        if u.startswith("/") and not existe(u):
            rotos.append((rel, u))
    for m in re.finditer(r"<img\b[^>]*>", t):
        tag = m.group(0)
        if 'alt="' not in tag or 'alt=""' in tag and "flag" not in tag:
            sin_alt += 1
    ti = re.search(r"<title>(.*?)</title>", t, re.S)
    ds = re.search(r'<meta name="description" content="([^"]*)"', t)
    if ti:
        titulos[ti.group(1)].append(rel)
        largos += len(ti.group(1)) > 70
    if ds:
        descs[ds.group(1)].append(rel)
        d_corta += len(ds.group(1)) < 80
        d_larga += len(ds.group(1)) > 170
    if len(re.findall(r"<h1[ >]", t)) != 1:
        h1mal.append(rel)
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try:
            json.loads(m.group(1))
        except ValueError:
            ldmal.append(rel)
    imgs = collections.Counter(re.sub(r"-w640(?=\.webp)", "", u) for u in re.findall(r'(?:src|srcset)="(/img/[^" ]+\.webp)', t))
    imgs.update(re.sub(r"-w640(?=\.webp)", "", u) for u in re.findall(r"url\((/img/[^)\"']+\.webp)\)", t))
    # las miniaturas y su versión -w640 cuentan una sola vez por etiqueta <img>
    tags = collections.Counter()
    for m in re.finditer(r'<img\b[^>]*\bsrc="(/img/[^"]+\.webp)"', t):
        if "/img/logos/" in m.group(1) or "/img/flags/" in m.group(1):
            continue
        tags[re.sub(r"-w640(?=\.webp)", "", m.group(1))] += 1
    rep = [k.split("/")[-1] for k, v in tags.items() if v > 1]
    if rep:
        reps.append((rel, rep))
    if re.search(r"[Ii]ndependiente", t):
        indep += 1
dt = {k: v for k, v in titulos.items() if len(v) > 1}
dd = {k: v for k, v in descs.items() if len(v) > 1}
print(f"paginas {len(files)} · enlaces internos rotos {len(rotos)} {rotos[:4]}")
print(f"img sin alt {sin_alt} · titulos dup {len(dt)} · desc dup {len(dd)} · h1!=1 {len(h1mal)} {h1mal[:3]} · ld invalido {len(ldmal)} · titulos>70 {largos} · desc<80 {d_corta} · desc>170 {d_larga}")
print(f"fotos repetidas en una misma pagina: {len(reps)} {reps[:3]} · con 'independiente': {indep}")
for k, v in list(dt.items())[:3]:
    print("  titulo repetido:", k[:80], v[:3])
for k, v in list(dd.items())[:3]:
    print("  descripcion repetida:", k[:80], v[:3])
