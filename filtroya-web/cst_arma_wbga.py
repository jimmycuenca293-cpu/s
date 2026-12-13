# -*- coding: utf-8 -*-
"""Whirlpool Bucaramanga: herramienta "Arma tu visita" (equipo + falla + barrio -> mensaje de WhatsApp y enlaces a las páginas de ese caso).
Uso: python3 cst_arma_wbga.py <carpeta_salida> <dominio> <telefono sin +>"""
import html, json, pathlib, re, sys
OUT = pathlib.Path(sys.argv[1]); DOM = sys.argv[2].rstrip("/"); TEL = sys.argv[3]
W = OUT / "whirlpool"; esc = html.escape
H1 = lambda p: re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", (p / "index.html").read_text(encoding="utf-8"), re.S).group(1)).strip()
EQ = [("neveras", "Nevera", ("nevera-whirlpool-",), ("nevera-whirlpool-hace-ruido-x",)),
      ("lavadoras", "Lavadora", ("lavadora-whirlpool-",), ()), ("secadoras", "Secadora", ("secadora-whirlpool-",), ()),
      ("cocinas-y-hornos", "Estufa u horno", ("estufa-whirlpool-", "horno-whirlpool-"), ()), ("lavavajillas", "Lavavajillas", ("lavavajillas-whirlpool-",), ())]
NO = ("mantenimiento", "reparacion", "carga-frontal", "carga-superior", "filtro-de-agua")
datos = {}
for slug, nombre, pref, _ in EQ:
    fallas = []
    for d in sorted((W / "busquedas").iterdir()):
        n = d.name
        if d.is_dir() and n.startswith(pref) and not any(x in n for x in NO):
            fallas.append([H1(d), f"/whirlpool/busquedas/{n}/", "gas" if "huele-a-gas" in n else ""])
    datos[slug] = {"n": nombre, "u": f"/whirlpool/reparacion-{slug}/", "f": fallas}
zonas = []
for d in sorted(W.iterdir()):
    if d.is_dir() and d.name.startswith("reparacion-neveras-"):
        zonas.append([H1(d).split(" en ")[-1].strip(), d.name[len("reparacion-neveras-"):]])
zonas.sort(key=lambda z: z[0])
assert len(zonas) >= 20 and all(datos[s]["f"] for s in datos), (len(zonas), {k: len(v["f"]) for k, v in datos.items()})
TITULO = "Arma tu visita | Técnico Whirlpool en tu barrio de Bucaramanga"
DESC = "Elige tu equipo Whirlpool, la falla y tu barrio de Bucaramanga: armamos el mensaje para WhatsApp y te llevamos a la página de tu caso."
URL = f"{DOM}/whirlpool/arma-tu-visita/"
FAQ = [("¿Qué es \"Arma tu visita\"?", "Es una herramienta gratuita: eliges tu equipo Whirlpool, la falla y tu barrio de Bucaramanga, y te armamos el mensaje listo para WhatsApp y los enlaces a la información de tu caso. No agenda nada por sí sola: el día y la franja se confirman por WhatsApp."),
       ("¿Cuánto cuesta la reparación?", "El técnico revisa el equipo contigo presente y te da el valor por escrito antes de reparar. Solo repara si tú lo apruebas."),
       ("¿En qué barrios y municipios atienden?", "Atendemos " + ", ".join(z[0] for z in zonas[:-1]) + " y " + zonas[-1][0] + ". Si tu barrio no está en la lista, escríbenos por WhatsApp con tu sector."),
       ("¿Qué datos debo tener a la mano?", "La referencia del equipo (suele estar en una etiqueta dentro de la puerta o en la parte de atrás), lo que hace o deja de hacer y tu barrio. Con una foto de la etiqueta es más rápido."),
       ("¿Qué hago si mi estufa huele a gas?", "Cierra la llave del gas, ventila el lugar, no enciendas luces ni aparatos y llama a tu proveedor de gas. No uses la estufa hasta que alguien la revise."),
       ("¿Sirve para otras marcas?", "No. Esta herramienta es solo para equipos Whirlpool.")]
js_data = json.dumps({"t": TEL, "d": datos, "z": zonas}, ensure_ascii=False, separators=(",", ":"))
CSS = ("<style>.av{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px}.av label{display:block;font-weight:700;margin-bottom:6px}.av select{width:100%;padding:12px;border:1px solid #cdd6e6;border-radius:12px;font:inherit;background:#fff;color:var(--t)}"
       ".avr{margin-top:18px;background:#fff;border:1px solid #e3e8f2;border-radius:16px;padding:18px 20px;box-shadow:var(--sh)}.avr h3{margin:0 0 8px}.avr .alerta{background:#fff4e5;border:1px solid #f5c26b;border-radius:12px;padding:12px 14px;margin:0 0 12px;font-weight:600}"
       ".avr .ls{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}@media(max-width:720px){.av{grid-template-columns:1fr}}</style>")
def pill_group(slug):
    n = datos[slug]["n"]
    return (f'<h3>{esc(n)} Whirlpool por barrio</h3><div class="pills"><a class="pill" href="{datos[slug]["u"]}">Todas las {esc(n.lower())}s</a>' +
            "".join(f'<a class="pill" href="/whirlpool/reparacion-{slug}-{zs}/">{esc(zn)}</a>' for zn, zs in zonas) + "</div>")
SCRIPT = ("<script>(function(){var D=" + js_data + ";var q=function(i){return document.getElementById(i)};var e=q('av-eq'),f=q('av-f'),b=q('av-b'),r=q('av-r');"
 "function opt(s,t,v){var o=document.createElement('option');o.value=v;o.textContent=t;s.appendChild(o)}"
 "Object.keys(D.d).forEach(function(k){opt(e,D.d[k].n,k)});D.z.forEach(function(z,i){opt(b,z[0],i)});"
 "function fill(){f.innerHTML='';var d=D.d[e.value];opt(f,'No sé qué tiene (revisión general)','x');d.f.forEach(function(x,i){opt(f,x[0],i)});draw()}"
 "function draw(){var d=D.d[e.value],z=D.z[b.value],fl=f.value==='x'?null:d.f[f.value];"
 "var msg='Hola, necesito servicio técnico Whirlpool en '+z[0]+', Bucaramanga. Equipo: '+d.n.toLowerCase()+'. Falla: '+(fl?fl[0].toLowerCase():'no sé qué tiene, necesito una revisión')+'. Modelo: ____';"
 "var h='<h3>Tu visita</h3>';if(fl&&fl[2]==='gas'){h+='<p class=\"alerta\">Si hueles gas: cierra la llave, ventila, no enciendas luces ni aparatos y llama a tu proveedor de gas. No uses la estufa hasta que la revisen.</p>'}"
 "h+='<p><b>'+d.n+' Whirlpool</b> · '+(fl?fl[0]:'revisión general')+' · <b>'+z[0]+'</b>, Bucaramanga.</p><p>Escribe el modelo en el mensaje (está en la etiqueta del equipo) y el técnico te confirma día y franja.</p>';"
 "h+='<div class=\"ls\"><a class=\"btn\" href=\"https://wa.me/'+D.t+'?text='+encodeURIComponent(msg)+'\" target=\"_blank\" rel=\"noopener\">Enviar por WhatsApp</a>'"
 "+'<a class=\"btn o\" href=\"/whirlpool/reparacion-'+e.value+'-'+z[1]+'/\">'+d.n+'s en '+z[0]+'</a>'+(fl?'<a class=\"btn o\" href=\"'+fl[1]+'\">Sobre esta falla</a>':'')+'</div>';r.innerHTML=h}"
 "e.addEventListener('change',fill);f.addEventListener('change',draw);b.addEventListener('change',draw);fill()})()</script>")
cuerpo = (f'<main id="contenido"><section class="hero" style="--bgi:none"><div class="w"><div><span class="bd">Whirlpool · Bucaramanga</span><h1>Arma tu visita: técnico Whirlpool en tu barrio de Bucaramanga</h1>'
  f'<p>Elige tu equipo, la falla y tu barrio. Te armamos el mensaje para WhatsApp y te llevamos a la página de tu caso.</p></div>'
  '<img src="/img/whirlpool/recepcion-whirlpool-1.webp" alt="Asesora del servicio técnico Whirlpool coordinando una visita en Bucaramanga" fetchpriority="high" decoding="async" width="1024" height="819" srcset="/img/whirlpool/recepcion-whirlpool-1-w640.webp 640w, /img/whirlpool/recepcion-whirlpool-1.webp 1024w" sizes="(max-width: 700px) 92vw, 520px"></div></section>'
  f'<div class="w bc"><a href="/">Servicio Técnico Whirlpool en Bucaramanga</a> › Arma tu visita</div>'
  f'<section class="s"><div class="w"><h2>Tu visita en tres pasos</h2><p>Sin llamadas largas: tres datos y el mensaje sale listo.</p>{CSS}'
  '<div class="av"><div><label for="av-eq">1. Tu equipo</label><select id="av-eq"></select></div><div><label for="av-f">2. Qué le pasa</label><select id="av-f"></select></div><div><label for="av-b">3. Tu barrio</label><select id="av-b"></select></div></div>'
  '<div class="avr" id="av-r" aria-live="polite"></div></div></section>'
  '<section class="s alt"><div class="w"><h2>Todos los barrios y equipos que atendemos en Bucaramanga</h2><p>Si prefieres ir directo, entra a la página de tu equipo en tu barrio.</p>' + "".join(pill_group(s) for s, *_ in EQ) + '</div></section>'
  '<section class="s"><div class="w"><h2>Preguntas frecuentes</h2>' + "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in FAQ) + '</div></section></main>')
t = (W / "quienes-somos" / "index.html").read_text(encoding="utf-8"); head, rest = t.split("</head>", 1)
head = re.sub(r"<title>.*?</title>", f"<title>{esc(TITULO)}</title>", head, 1)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(DESC), head, 1)
head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + URL, head, 1)
head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + URL, head, 1)
head = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*', lambda m: m.group(1) + esc(TITULO), head)
head = re.sub(r'(<meta (?:property="og:description"|name="twitter:description") content=")[^"]*', lambda m: m.group(1) + esc(DESC), head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
ld = {"@context": "https://schema.org", "@graph": [
  {"@type": "WebPage", "@id": URL + "#web", "url": URL, "name": TITULO, "description": DESC, "inLanguage": "es-CO"},
  {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Servicio técnico Whirlpool en Bucaramanga", "item": DOM + "/"}, {"@type": "ListItem", "position": 2, "name": "Arma tu visita", "item": URL}]},
  {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]}
head += '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"
i = rest.index("<main"); j = rest.index("</main>") + 7
pag = W / "arma-tu-visita"; pag.mkdir(exist_ok=True)
(pag / "index.html").write_text(head + "</head>" + rest[:i] + cuerpo + SCRIPT + rest[j:], encoding="utf-8")
# enlaces: pie de todas las páginas, portada, sitemap y llms.txt
enlace = '<li><a href="/whirlpool/arma-tu-visita/">Arma tu visita</a></li>'; n = 0
for f in OUT.rglob("*.html"):
    s = f.read_text(encoding="utf-8")
    if "<h3>Equipos Whirlpool</h3><ul>" in s and enlace not in s:
        f.write_text(s.replace("<h3>Equipos Whirlpool</h3><ul>", "<h3>Equipos Whirlpool</h3><ul>" + enlace, 1), encoding="utf-8"); n += 1
home = OUT / "index.html"; s = home.read_text(encoding="utf-8")
promo = ('<section class="s" id="arma-tu-visita"><div class="w"><h2>Arma tu visita en 30 segundos</h2><p>Elige tu equipo, la falla y tu barrio de Bucaramanga: te armamos el mensaje listo para WhatsApp y te llevamos a la página de tu caso.</p>'
         '<p><a class="btn" href="/whirlpool/arma-tu-visita/">Armar mi visita</a></p></div></section>')
k = re.search(r'<section class="s" id="filtros-de-agua"', s); assert k
home.write_text(s[:k.start()] + promo + s[k.start():], encoding="utf-8")
sm = OUT / "sitemap-whirlpool.xml"; x = sm.read_text(encoding="utf-8")
sm.write_text(x.replace("</urlset>", f"<url><loc>{URL}</loc><lastmod>2026-12-13</lastmod><priority>0.7</priority></url></urlset>"), encoding="utf-8")
ll = OUT / "llms.txt"; ll.write_text(ll.read_text(encoding="utf-8").rstrip("\n") + f"\n- [Arma tu visita: equipo, falla y barrio]({URL})\n", encoding="utf-8")
print("arma-tu-visita:", len(zonas), "barrios;", {k: len(v["f"]) for k, v in datos.items()}, "pies:", n)
