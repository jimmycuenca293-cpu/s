# Mejora visual de la portada de la tienda (index.php). No toca URL, etiquetas, ids ni JS.
import sys, re
d = sys.argv[1]
p = d + '/index.php'
t = open(p, encoding='utf-8').read()
def una(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80])
    t = t.replace(a, b)

SLIDES = [("samsung-agua","Familia tomando agua de su nevecón Samsung"),("lg-entrega","Entrega de un filtro LG en la puerta de casa"),
          ("whirlpool-cambio","Cambio del filtro en un nevecón Whirlpool"),("ge-agua","Mujer tomando agua de su nevecón GE")]
slides = "".join(f'<i style="--i:{k};--s:url(/purofiltro-img/esc-{n}-800.webp);--l:url(/purofiltro-img/esc-{n}.webp)" role="img" aria-label="{a}"></i>' for k,(n,a) in enumerate(SLIDES))
una('<header class="hero">', f'<header class="hero"><div class="hero-bg" aria-hidden="true">{slides}</div>')

pago = ('<section class="paga-seguro" aria-label="Pago seguro"><div class="ps-in"><div class="ps-t"><b>Pago seguro en línea con Wompi</b>'
        '<span>Pagas en la página de pago de Wompi. Tu pedido queda con número de referencia y te escribimos por WhatsApp para coordinar la entrega.</span></div>'
        '<div class="medios"><span>Tarjeta débito</span><span>Tarjeta crédito</span><span>PSE</span><span>Nequi</span><span>Botón Bancolombia</span></div></div></section> ')
# fotos de las marcas: tarjetas "Compra por marca" con foto y bloque "Así llega y así se instala"
FOTO_MARCA = {"Samsung": "samsung-cambio", "LG": "lg-agua", "Whirlpool": "whirlpool-entrega", "GE": "ge-entrega"}
for mk, ph in FOTO_MARCA.items():
    pat = re.compile(r'(<a class="nv-mt" style="--c:#[0-9a-fA-F]{6})(" href="/\?marca=' + mk + r'#catalogo">)')
    assert len(pat.findall(t)) == 1, mk
    t = pat.sub(lambda m: m.group(1) + ';--ph:url(/purofiltro-img/esc-' + ph + '-800.webp)' + m.group(2), t)
def foto(n, alt):
    return (f'<img src="/purofiltro-img/esc-{n}-800.webp" srcset="/purofiltro-img/esc-{n}-800.webp 800w, /purofiltro-img/esc-{n}.webp 2000w" '
            f'sizes="(max-width:700px) 92vw, 420px" alt="{alt}" width="800" height="600" loading="lazy">')
pasos_foto = ('<section class="foto-pasos" aria-label="Así llega y así se instala tu filtro"><h2>Así llega y así se instala tu filtro</h2><div class="fp-grid">'
  '<figure>' + foto("samsung-entrega", "Entrega de un filtro de agua para nevecón en la puerta de la casa") + '<figcaption><b>1. Te lo llevamos a la puerta</b><span>Envío gratis a toda Colombia. Llega en 2 a 3 días hábiles a las principales ciudades.</span></figcaption></figure>'
  '<figure>' + foto("lg-cambio", "Mujer cambiando el filtro de agua de su nevecón") + '<figcaption><b>2. Lo cambias en minutos</b><span>Sin herramientas. El paso a paso está en <a href="/purofiltro-instalacion/">instalación</a>.</span></figcaption></figure>'
  '<figure>' + foto("whirlpool-agua", "Hombre tomando agua del dispensador de su nevecón") + '<figcaption><b>3. Agua limpia otra vez</b><span>Cambia el filtro cada 6 meses y el agua y el hielo vuelven a saber bien.</span></figcaption></figure>'
  '</div></section> ')
una('<section class="pasos3"', pasos_foto + pago + '<section class="pasos3"')

css = """
/* ===== mejora v3: portada más ancha, ordenada y con fondo de fotos ===== */
.wrap{max-width:1320px!important}
main.wrap{gap:14px}
#v-buscar{gap:14px!important}
.cat-title{margin:4px 0 0!important}.cat-meta{margin-top:0!important}.trust{margin-top:0!important}
/* fondo de fotos que cambia */
.hero{background:var(--deep)}
.hero::before{display:none}
.hero-bg{position:absolute;inset:0;z-index:0;overflow:hidden;background:var(--deep)}
.hero-bg i{position:absolute;inset:0;background:var(--s) center 22%/cover no-repeat;opacity:0;animation:heroFade 24s infinite;animation-delay:calc(var(--i)*6s - 1s)}
.hero-bg i:first-child{opacity:1}
.hero-bg::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,30,34,.88) 0%,rgba(7,30,34,.78) 100%)}
@keyframes heroFade{0%{opacity:0}4%{opacity:1}25%{opacity:1}29%{opacity:0}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){.hero-bg i{animation:none}.hero-bg i:not(:first-child){display:none}}
.hero-bg i{background-image:var(--s)}
@media (min-width:900px){
 .hero-bg i{background-image:var(--l)}
 .hero-bg::after{background:linear-gradient(90deg,rgba(7,30,34,.95) 0%,rgba(7,30,34,.86) 38%,rgba(7,30,34,.28) 70%,rgba(7,30,34,.12) 100%)}
 .hero{padding-block:22px 44px}
 .hero .wrap>*:not(.top){max-width:620px}
 .hero h1{font-size:clamp(34px,3.6vw,50px)}
 .hero-nav{display:flex;gap:6px}
}
/* productos: filas completas y centradas */
.grid{display:flex!important;flex-wrap:wrap;justify-content:center;gap:12px}
.grid>*{flex:0 0 calc((100% - 12px)/2);min-width:0}
@media (min-width:600px){.grid>*{flex-basis:calc((100% - 24px)/3)}}
@media (min-width:900px){.grid>*{flex-basis:calc((100% - 48px)/5)}}
@media (min-width:1240px){.grid>*{flex-basis:calc((100% - 60px)/6)}}
/* secciones más compactas */
.nv-circ{margin:0}
.nv-wrap ul{justify-content:center!important;gap:10px 30px!important}
.nv-marcas,.explora,.pasos3{margin-top:6px}
.nv-marcas h2,.explora h2,.pasos3 h2{margin-bottom:8px}
.ex-grid{grid-template-columns:repeat(auto-fit,minmax(230px,1fr))!important;gap:8px!important}
.ex-grid a{padding:11px 13px!important}
.explora[aria-label="Información"] .ex-grid a span{display:none}
.explora[aria-label="Información"] .ex-grid{display:flex!important;flex-wrap:wrap;gap:8px!important}
.explora[aria-label="Información"] .ex-grid a{flex:0 1 auto;padding:8px 14px!important;border-radius:999px}
.marcas-tira{margin-top:4px}
/* fotos de marca */
.nv-mgrid .nv-mt{min-height:210px;background:var(--c)}
@supports (background:color-mix(in srgb,red 50%,transparent)){.nv-mgrid .nv-mt{background:linear-gradient(180deg,color-mix(in srgb,var(--c) 70%,transparent) 0%,color-mix(in srgb,var(--c) 90%,transparent) 62%,var(--c) 100%),var(--ph) center 24%/cover,var(--c);justify-content:flex-end}}
.foto-pasos{margin-top:6px}.foto-pasos h2{margin-bottom:10px}
.fp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.fp-grid figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:var(--shadow)}
.fp-grid img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}
.fp-grid figcaption{display:flex;flex-direction:column;gap:3px;padding:12px 16px 14px}
.fp-grid figcaption b{font-family:var(--f-display);font-size:17px;color:var(--ink)}
.fp-grid figcaption span{font-size:14px;color:var(--muted);line-height:1.5}.fp-grid figcaption a{color:var(--accent);font-weight:600}
/* pago seguro */
.paga-seguro{margin-top:6px}
.ps-in{display:flex;align-items:center;justify-content:space-between;gap:14px 28px;flex-wrap:wrap;background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:16px;padding:16px 20px;box-shadow:var(--shadow)}
.ps-t{display:flex;flex-direction:column;gap:3px;max-width:640px}
.ps-t b{font-family:var(--f-display);font-size:18px;color:var(--ink)}
.ps-t span{font-size:14px;color:var(--muted);line-height:1.5}
.paga-seguro .medios span{font-size:13px;padding:6px 12px;border-radius:999px}
"""
una('</head>', f'<style id="mejora-v3">{css}</style></head>')
open(p, 'w', encoding='utf-8').write(t)
print('index.php mejorado')
