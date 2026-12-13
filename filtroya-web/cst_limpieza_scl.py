# -*- coding: utf-8 -*-
"""Samsung Santiago: la identidad es "Servicio técnico Samsung". Se quita la palabra "independiente" y la página autorizado/independiente.
Uso: python3 cst_limpieza_scl.py <carpeta_salida>"""
import pathlib, re, shutil, sys
OUT = pathlib.Path(sys.argv[1]); W = OUT / "samsung"
pag = W / "servicio-tecnico-autorizado-o-independiente"
if pag.exists(): shutil.rmtree(pag)
REP = [("¿Son el servicio técnico oficial de Samsung Chile?", "¿Quién atiende mi equipo Samsung en Santiago?"),
       ("No. Somos un servicio técnico independiente: no somos Samsung ni un servicio oficial. Reparamos equipos Samsung de forma particular; si tu equipo está en garantía de fábrica, consulta primero con Samsung o con la tienda donde lo compraste.",
        "Te atiende nuestro servicio técnico Samsung a domicilio en Santiago. Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos; si tu equipo está en garantía de fábrica, consulta primero con Samsung o con la tienda donde lo compraste."),
       ("Servicio técnico independiente. ", ""), ("Servicio técnico independiente de electrodomésticos a domicilio en Santiago.", "Servicio técnico Samsung a domicilio en Santiago."),
       ("Somos un servicio técnico independiente en Santiago, especializado", "Somos un servicio técnico Samsung en Santiago, especializado"),
       ("Somos un servicio técnico independiente: no somos Samsung ni un servicio oficial.", "Somos un servicio técnico Samsung en Santiago."),
       ("Somos un servicio técnico independiente: no pertenecemos a Samsung ni estamos designados por la marca.", "Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos."),
       ("Somos un servicio técnico independiente: no somos el fabricante de Samsung, y el nombre de la marca se usa solo para indicar qué equipos reparamos.", "Los nombres de marca pertenecen a sus propietarios y se usan solo para indicar qué equipos reparamos."),
       ("Somos un servicio técnico independiente y no representamos a Samsung; la garantía de fábrica es del fabricante o vendedor.", "La garantía de fábrica es responsabilidad del fabricante o del vendedor del equipo."),
       ("Somos un servicio técnico independiente.", "Somos un servicio técnico Samsung en Santiago."),
       ("Un servicio técnico independiente para equipos Samsung", "Servicio técnico Samsung en Santiago"),
       ("servicio técnico independiente de equipos Samsung", "servicio técnico de equipos Samsung"),
       ("Un diagnóstico independiente te ayuda a comparar", "Un diagnóstico por escrito te ayuda a comparar"),
       ("Quiénes somos: servicio técnico de equipos Samsung a domicilio en Santiago.", "Quiénes somos: servicio técnico Samsung a domicilio en las 52 comunas de Santiago. Diagnóstico en tu casa y valor por escrito antes de reparar."),
       ("Servicio independiente o servicio oficial", "Garantía de fábrica y visita a domicilio"),
       ("servicio técnico independiente", "servicio técnico Samsung")]
n = 0
for f in list(OUT.rglob("*.html")) + [OUT / "llms.txt", OUT / "sitemap-samsung.xml"]:
    if not f.exists(): continue
    t = o = f.read_text(encoding="utf-8")
    t = re.sub(r"<li>\s*<a[^>]*autorizado-o-independiente[^>]*>.*?</a>\s*</li>", "", t, flags=re.S)
    t = re.sub(r"\s*Más detalle en <a[^>]*autorizado-o-independiente[^>]*>.*?</a>\.?", "", t, flags=re.S)
    t = re.sub(r"<a[^>]*autorizado-o-independiente[^>]*>.*?</a>", "", t, flags=re.S)
    t = re.sub(r"<url><loc>[^<]*autorizado-o-independiente[^<]*</loc>.*?</url>", "", t, flags=re.S)
    t = re.sub(r"[^\n]*autorizado-o-independiente[^\n]*\n", "", t) if f.suffix == ".txt" else t
    for a, b in REP: t = t.replace(a, b)
    if t != o: f.write_text(t, encoding="utf-8"); n += 1
left = [str(f) for f in list(OUT.rglob("*.html")) + [OUT / "llms.txt"] if f.exists() and re.search(r"independien|autorizado-o|[Aa]utorizado o ", f.read_text(encoding="utf-8"))]
print("limpieza:", n, "archivos; restantes con 'independiente':", len(left), left[:3])
