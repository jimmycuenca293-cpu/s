# SEO de la portada (index.php): contenido útil + FAQ ampliada + FAQPage. Sin tocar URL, etiquetas ni scripts.
import sys, re, json, html, subprocess
d = sys.argv[1]
p = d + '/index.php'
t = open(p, encoding='utf-8').read()
cat = json.loads(subprocess.run(['php', '-r', '$c=include "%s/purofiltro-api/catalogo.php"; echo json_encode($c, JSON_UNESCAPED_UNICODE);' % d], capture_output=True, text=True, check=True).stdout)
pd = cat['productos']
ps = [dict(v, _id=k) for k, v in pd.items()]
e = lambda s: html.escape(str(s), quote=True)
cop = lambda n: '$ ' + f'{n:,}'.replace(',', '.')
mn, mx = min(x['precio'] for x in ps), max(x['precio'] for x in ps)
def una(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:70])
    t = t.replace(a, b)

# ---- ids de producto (tal cual los enlaza la propia portada: /?p=<id>)
ids = dict(re.findall(r'href="/\?p=([a-z0-9-]+)">([^<]+)</a>', t))  # id -> nombre
por_nombre = {v: k for k, v in ids.items()}

# ---- tabla de referencias
filas = ''
for x in ps:
    pid = x['_id']
    tipo = 'Externo (va en la manguera)' if 'externo' in x['nombre'].lower() else 'Interno'
    mod = ', '.join(x['modelos'][:4]) if x['modelos'] else 'Pregúntanos por tu modelo'
    filas += f'<tr><td>{e(x["marca"])}</td><th scope="row"><a href="/?p={pid}">{e(x["ref"])}</a></th><td>{tipo}</td><td>{e(mod)}</td></tr>'
tabla = ('<div class="gs-tabla"><table><caption>Referencias de filtro de agua para nevecón y los modelos con los que se usan</caption>'
         '<thead><tr><th>Marca</th><th>Referencia</th><th>Tipo</th><th>Modelos de nevecón</th></tr></thead><tbody>' + filas + '</tbody></table></div>')

# ---- ciudades principales (enlaces que ya existen)
rc = cat['rutas_ciudad']
ciud = ''.join(f'<li><a href="{e(rc[c])}">Filtros de agua para nevecón en {e(c)}</a></li>' for c in cat['ciudades'][:12] if c in rc)

guia = f'''<section class="guia-seo" aria-label="Guía para escoger el filtro de agua de tu nevecón">
<h2>Filtros de agua para nevecón en Colombia: cómo escoger el tuyo</h2>
<p>En PuroFiltro vendemos filtros de agua para nevecón Samsung, LG, Whirlpool y GE, desde {cop(mn)} hasta {cop(mx)} según la referencia. Escribe la referencia del filtro viejo o el modelo de tu nevecón en el buscador y te mostramos el que le sirve. El envío es gratis a toda Colombia y llega en 2 a 3 días hábiles a las principales ciudades.</p>
<h3>Referencias de filtro por marca y modelo de nevecón</h3>
<p>La referencia va impresa en el filtro. Si no la ves, el modelo del nevecón está en la etiqueta de adentro. Estas son las referencias que tenemos:</p>
{tabla}
<p>¿No encuentras tu modelo? Mira <a href="/purofiltro-neveras/">qué filtro usa cada nevecón</a>, la lista de <a href="/purofiltro-referencias/">referencias y equivalencias</a> o <a href="/purofiltro-guia/como-saber-que-filtro-usa-mi-nevecon/">cómo saber qué filtro usa tu nevecón</a>.</p>
<h3>Cada cuánto se cambia el filtro de agua del nevecón</h3>
<p>Lo normal es cada 6 meses. Si en tu casa se toma mucha agua o el agua llega con sedimentos, puede tocar antes. Te explicamos los tiempos en <a href="/purofiltro-guia/cada-cuanto-cambiar-el-filtro-del-nevecon/">cada cuánto cambiar el filtro</a>.</p>
<h3>Señales de que ya toca cambiar el filtro</h3>
<ul>
<li><a href="/purofiltro-guia/por-que-el-agua-del-nevecon-sabe-mal/">El agua sabe o huele raro</a>.</li>
<li><a href="/purofiltro-guia/el-dispensador-de-agua-del-nevecon-no-echa-agua/">El dispensador sale con poca presión o no echa agua</a>.</li>
<li><a href="/purofiltro-guia/el-hielo-del-nevecon-sale-turbio-o-con-mal-sabor/">El hielo sale turbio o con mal sabor</a>.</li>
<li><a href="/purofiltro-guia/como-reiniciar-la-luz-del-filtro-del-nevecon/">La luz del filtro está encendida</a> y no se apaga después de cambiarlo.</li>
</ul>
<h3>Filtro interno o externo</h3>
<p>El interno va dentro del nevecón y el externo va en la manguera de agua. Cuál usa el tuyo lo ves en <a href="/purofiltro-guia/filtro-interno-o-externo/">filtro interno o externo</a>. Después, el paso a paso está en <a href="/purofiltro-guia/como-cambiar-el-filtro-de-agua-del-nevecon/">cómo cambiar el filtro de agua del nevecón</a> y en <a href="/purofiltro-instalacion/">instalación</a>.</p>
<h3>Envío de filtros de agua para nevecón a las principales ciudades</h3>
<ul class="gs-ciud">{ciud}</ul>
<p>Mira el tiempo de entrega a tu ciudad en <a href="/purofiltro-envios/">envíos a toda Colombia</a>.</p>
</section>'''

# ---- FAQ ampliada (visible) + FAQPage (mismas respuestas)
extra = [
 ("¿Cuánto cuesta un filtro de agua para nevecón?", f"Los filtros van desde {cop(mn)} hasta {cop(mx)}, según la marca y la referencia. El precio de cada uno está en su tarjeta, y el envío a toda Colombia no tiene costo."),
 ("¿Qué filtro usa mi nevecón Samsung?", "Depende del modelo. Los Samsung más comunes usan el HAF-CIN (DA29-00020B), el HAF-QIN (DA97-17376B) o el Aqua-Pure Plus (DA29-00003G). Escribe el modelo de tu nevecón en el buscador para ver cuál le sirve."),
 ("¿Qué filtro usa mi nevecón LG?", "Los LG usan referencias como LT1000P, LT700P, LT800P, LT500P o LT600P. La referencia va impresa en el filtro viejo; escríbela en el buscador y te mostramos el que corresponde."),
 ("¿Qué filtro usa un nevecón Whirlpool o GE?", "Los Whirlpool usan los filtros EveryDrop 1 al 5 (EDR1RXD1 a EDR5RXD1) y los GE usan el MWF o el XWF. Si no estás seguro, escribe el modelo de tu nevecón y te decimos cuál es."),
 ("¿Cuál es la diferencia entre un filtro interno y uno externo?", "El interno va dentro del nevecón y se cambia en un par de minutos. El externo va en la manguera de agua que llega al nevecón. Cada nevecón usa uno u otro según su modelo."),
 ("¿Qué pasa si no cambio el filtro del nevecón?", "El agua y el hielo pueden saber o oler raro, el dispensador puede salir con menos presión y la luz del filtro se queda encendida. Cambiarlo cada 6 meses evita estos problemas."),
 ("¿Cuánto demora el envío del filtro a mi ciudad?", "Entre 2 y 3 días hábiles en las principales ciudades de Colombia. En la página de envíos puedes ver el tiempo de entrega a tu ciudad."),
 ("¿Puedo pedir ayuda para escoger mi filtro?", "Sí. Escríbenos por WhatsApp con la referencia del filtro viejo o con el modelo de tu nevecón y te asesoramos."),
]
faq_html = ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in extra)
# preguntas originales (para el JSON-LD con el mismo texto visible)
orig = re.findall(r'<details class="faq"><summary>(.*?)</summary><p>(.*?)</p></details>', t, re.S)
orig = [(html.unescape(q), html.unescape(re.sub(r'<[^>]+>', '', a))) for q, a in orig]
todas = orig + extra
ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in todas]}
ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>'

# último </details> de la lista de preguntas: ahí se agregan las nuevas
fin = '<details class="faq"><summary>¿Cómo pago?</summary>'
assert t.count(fin) == 1
i = t.index(fin); j = t.index('</details>', i) + len('</details>')
t = t[:j] + faq_html + t[j:]
una('<nav class="seo-links"', guia + ld_tag + '<nav class="seo-links"')

# ---- meta (descripción más completa; robots y hreflang)
dm = re.search(r'<meta name="description" content="[^"]*">', t)
assert dm
nueva = (f'Filtros de agua para nevecón Samsung HAF-CIN, LG LT1000P, Whirlpool EveryDrop y GE MWF desde {cop(mn)}. '
         'Envío gratis a toda Colombia. Paga en línea.')
t = t.replace(dm.group(0), f'<meta name="description" content="{e(nueva)}">', 1)
if '<meta name="robots"' not in t:
    t = t.replace(dm.group(0) if dm.group(0) in t else f'<meta name="description" content="{e(nueva)}">', f'<meta name="description" content="{e(nueva)}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">', 1)
cm = re.search(r'<link rel="canonical" href="([^"]*)"\s*/?>', t)
if cm and 'hreflang' not in t:
    t = t.replace(cm.group(0), cm.group(0) + f'<link rel="alternate" hreflang="es-CO" href="{cm.group(1)}">', 1)

css = """
.guia-seo{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:22px 24px;margin-top:6px;line-height:1.65}
.guia-seo h2{font-family:var(--f-display);font-size:24px;margin:0 0 8px;color:var(--ink)}
.guia-seo h3{font-family:var(--f-display);font-size:18px;margin:20px 0 6px;color:var(--ink)}
.guia-seo p,.guia-seo li{color:var(--muted);font-size:15px}.guia-seo p{margin:0 0 8px}
.guia-seo a{color:var(--accent);font-weight:600}
.guia-seo ul{margin:6px 0 8px;padding-left:20px;display:grid;gap:4px}
.gs-ciud{grid-template-columns:repeat(auto-fill,minmax(260px,1fr));list-style:none;padding-left:0!important}
.gs-tabla{overflow-x:auto;margin:8px 0 12px;border:1px solid var(--line);border-radius:12px}
.gs-tabla table{width:100%;border-collapse:collapse;font-size:14px;min-width:560px}
.gs-tabla caption{text-align:left;padding:10px 14px;font-weight:700;color:var(--ink)}
.gs-tabla th,.gs-tabla td{padding:9px 14px;text-align:left;border-top:1px solid var(--line);color:var(--ink);vertical-align:top}
.gs-tabla thead th{background:var(--bg);font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}
.gs-tabla tbody th{font-family:var(--f-mono);font-weight:700}
@media (max-width:640px){.guia-seo{padding:16px}.guia-seo h2{font-size:21px}}
"""
una('</style></head>', css + '</style></head>')
open(p, 'w', encoding='utf-8').write(t)
print('SEO portada: FAQ', len(todas), '| filas tabla', filas.count('<tr>'), '| ciudades', ciud.count('<li>'))
