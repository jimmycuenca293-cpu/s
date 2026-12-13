# -*- coding: utf-8 -*-
"""LG Bucaramanga: la identidad es "Servicio técnico LG". Se quita la palabra "independiente" y la página autorizado/independiente.
Uso: python3 cst_limpieza_lgb.py <carpeta_salida>"""
import pathlib, re, shutil, sys
OUT = pathlib.Path(sys.argv[1]); W = OUT / "lg"
pag = W / "servicio-tecnico-autorizado-o-independiente"
if pag.exists(): shutil.rmtree(pag)
REP = [("¿Son el servicio técnico oficial de LG?", "¿Quién atiende mi equipo LG en Bucaramanga?"),
       ("No. Somos un servicio técnico independiente. El nombre LG se usa solo para indicar qué equipos reparamos.", "Te atiende nuestro servicio técnico LG a domicilio en Bucaramanga. Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos."),
       ("Servicio técnico independiente. ", ""), ("Servicio técnico independiente de electrodomésticos a domicilio en Bucaramanga.", "Servicio técnico LG a domicilio en Bucaramanga."),
       ("Somos un servicio técnico independiente en Bucaramanga, especializado", "Somos un servicio técnico LG en Bucaramanga, especializado"),
       ("Somos un servicio técnico independiente.", "Somos un servicio técnico LG en Bucaramanga."),
       ("Un servicio técnico independiente para equipos LG", "Servicio técnico LG en Bucaramanga"),
       ("servicio técnico independiente de equipos LG", "servicio técnico de equipos LG"),
       ("Somos un servicio técnico independiente: no somos el fabricante de LG, y el nombre de la marca se usa solo para indicar qué equipos reparamos.", "Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos."),
       ("Somos un servicio técnico independiente y no representamos a LG; la garantía de fábrica es del fabricante o vendedor.", "La garantía de fábrica es responsabilidad del fabricante o del vendedor del equipo.")]
REP += [("zonas y zonas con visita a domicilio", "zonas y municipios con visita a domicilio"),
        ("¿Reparar fuera del servicio oficial de LG afecta la garantía?", "¿Una reparación a domicilio afecta la garantía de fábrica?"),
        ("Puede afectarla. Si tu equipo está en garantía, consulta primero las condiciones del fabricante o de la tienda antes de pedir una reparación particular.", "Puede afectarla. Si tu equipo está en garantía, consulta primero las condiciones del fabricante o de la tienda antes de pedir una reparación a domicilio.")]
n = 0
for f in list(OUT.rglob("*.html")) + [OUT / "llms.txt", OUT / "sitemap-lg.xml"]:
    if not f.exists(): continue
    t = o = f.read_text(encoding="utf-8")
    t = re.sub(r"<li>\s*<a[^>]*autorizado-o-independiente[^>]*>.*?</a>\s*</li>", "", t, flags=re.S)
    t = re.sub(r"<a[^>]*autorizado-o-independiente[^>]*>.*?</a>", "", t, flags=re.S)
    t = re.sub(r"<url><loc>[^<]*autorizado-o-independiente[^<]*</loc>.*?</url>", "", t, flags=re.S)
    t = re.sub(r"[^\n]*autorizado-o-independiente[^\n]*\n", "", t) if f.suffix == ".txt" else t
    for a, b in REP: t = t.replace(a, b)
    if t != o: f.write_text(t, encoding="utf-8"); n += 1
left = [str(f) for f in list(OUT.rglob("*.html")) + [OUT / "llms.txt"] if f.exists() and re.search(r"independient|autorizado-o", f.read_text(encoding="utf-8"))]
print("limpieza:", n, "archivos; restantes con 'independiente':", len(left), left[:3])
