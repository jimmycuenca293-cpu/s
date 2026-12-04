# -*- coding: utf-8 -*-
"""Genera el sitio de instalación de nevecones en Cali (Google Ads + SEO). Uso: python3 inst_build.py <salida>"""
import sys, os, json, html, shutil, pathlib, datetime, hashlib
from inst_data import *
OUT = pathlib.Path(sys.argv[1]); AQUI = pathlib.Path(__file__).parent
esc = lambda s: html.escape(str(s), quote=True)
HOY = datetime.date.today().isoformat()
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
PAGS = []   # (url, prioridad)
def wa(t): return f"https://wa.me/{WA}?text=" + __import__("urllib.parse").parse.quote(t)
def waa(t, lbl="", cls="btn btn-wa", txt="Escribir por WhatsApp"): return f'<a class="{cls}" href="{esc(wa(t))}" target="_blank" rel="noopener" data-l="{esc(lbl)}">{ICO["wa"]}{txt}</a>'
def tel(cls="btn btn-ghost", txt=None, lbl="llamar"): return f'<a class="{cls}" href="tel:+{WA}" data-l="{lbl}">{ICO["phone"]}{txt or "Llamar " + TEL}</a>'
def st(p): return f'<svg viewBox="0 0 24 24" aria-hidden="true">{p}</svg>'
ICO = {"wa": '<svg viewBox="0 0 32 32" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M16 3C9 3 3.4 8.6 3.4 15.5c0 2.3.6 4.4 1.7 6.3L3 29l7.4-2c1.8 1 3.8 1.5 5.9 1.5 6.9 0 12.5-5.6 12.5-12.5S22.9 3 16 3zm0 22.9c-1.9 0-3.700-.5-5.200-1.500l-.4-.2-4.400 1.200 1.200-4.300-.3-.4a10.300 10.300 0 1 1 9.100 5.200zm5.600-7.700c-.3-.2-1.800-.9-2.100-1-.3-.1-.5-.2-.7.200-.2.300-.8 1-.9 1.200-.2.200-.3.200-.6.100-.3-.2-1.300-.5-2.400-1.500-.9-.8-1.500-1.800-1.700-2.100-.2-.3 0-.5.100-.6l.5-.5c.1-.2.200-.3.300-.5.100-.2 0-.4 0-.5-.100-.2-.7-1.700-1-2.300-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.100-.8.400-.3.300-1.100 1.100-1.100 2.600s1.100 3 1.300 3.200c.2.200 2.200 3.400 5.300 4.700.7.300 1.300.5 1.700.6.700.2 1.400.2 1.900.1.600-.1 1.800-.7 2-1.400.3-.7.300-1.300.2-1.400-.1-.1-.3-.2-.6-.3z"/></svg>',
       "phone": '<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.800 19.800 0 0 1-8.600-3.100 19.500 19.500 0 0 1-6-6A19.800 19.800 0 0 1 2.100 4.200 2 2 0 0 1 4.100 2h3a2 2 0 0 1 2 1.700c.1.900.4 1.800.7 2.700a2 2 0 0 1-.5 2.100L8.100 9.800a16 16 0 0 0 6 6l1.300-1.300a2 2 0 0 1 2.100-.4c.9.300 1.800.6 2.700.7a2 2 0 0 1 1.700 2z"/></svg>'}
SV = {  # iconos de tarjeta
 "box": st('<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3.300 7.500L12 12.500l8.700-5M12 22V12.500"/>'),
 "door": st('<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M15 12h.01M9 3v18"/>'),
 "drop": st('<path d="M12 3s6 6.400 6 11a6 6 0 0 1-12 0c0-4.600 6-11 6-11z"/><path d="M9.500 15a2.500 2.500 0 0 0 2.500 2.500"/>'),
 "truck": st('<path d="M1 6h13v10H1zM14 10h4l3 3v3h-7"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>'),
 "wrench": st('<path d="M14.700 6.300a4 4 0 0 0-5.400 5.100L3 17.700V21h3.300l6.300-6.300a4 4 0 0 0 5.100-5.400l-2.600 2.600-2.400-.6-.6-2.400z"/>'),
 "shield": st('<path d="M12 3l8 3v6c0 5-3.500 8-8 9-4.500-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'),
 "pin": st('<path d="M12 22s7-6.200 7-12a7 7 0 0 0-14 0c0 5.800 7 12 7 12z"/><circle cx="12" cy="10" r="2.500"/>'),
 "ruler": st('<path d="M3 17L17 3l4 4L7 21z"/><path d="M7 13l2 2M10 10l2 2M13 7l2 2"/>')}
# --- ilustración principal: nevecón de puertas con su línea de agua y filtro
FRIDGE = '''<svg viewBox="0 0 520 560" role="img" aria-label="Nevecón con línea de agua y filtro instalado">
<defs><linearGradient id="gi" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#eaf2f9"/><stop offset="1" stop-color="#b9cde0"/></linearGradient><linearGradient id="gw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#37e0b5"/><stop offset="1" stop-color="#0a84d6"/></linearGradient></defs>
<ellipse cx="250" cy="534" rx="190" ry="14" fill="#000" opacity=".28"/>
<rect x="70" y="30" width="360" height="490" rx="26" fill="url(#gi)"/>
<rect x="86" y="46" width="160" height="458" rx="16" fill="#dce8f2"/><rect x="254" y="46" width="160" height="458" rx="16" fill="#dce8f2"/>
<rect x="228" y="190" width="9" height="120" rx="4.500" fill="#7d93a9"/><rect x="263" y="190" width="9" height="120" rx="4.500" fill="#7d93a9"/>
<rect x="104" y="92" width="108" height="150" rx="10" fill="#0a2a44"/><rect x="114" y="104" width="88" height="40" rx="6" fill="#0f4570"/><circle cx="158" cy="190" r="14" fill="url(#gw)" opacity=".9"/>
<path d="M158 118c-6 8-10 13-10 18a10 10 0 0 0 20 0c0-5-4-10-10-18z" fill="url(#gw)"/>
<path d="M430 400h40a24 24 0 0 1 24 24v60" fill="none" stroke="url(#gw)" stroke-width="9" stroke-linecap="round"/>
<rect x="468" y="408" width="44" height="86" rx="12" fill="#0a2a44" stroke="#37e0b5" stroke-width="3"/><rect x="476" y="420" width="28" height="12" rx="3" fill="#37e0b5"/><rect x="476" y="440" width="28" height="44" rx="4" fill="url(#gw)" opacity=".85"/>
<g class="drop"><path d="M490 512c-9 11-14 18-14 25a14 14 0 0 0 28 0c0-7-5-14-14-25z" fill="url(#gw)"/></g>
<ellipse class="rip" cx="490" cy="548" rx="26" ry="7" fill="none" stroke="#37e0b5" stroke-width="2"/>
<text x="490" y="398" text-anchor="middle" font-family="Sora,Inter,sans-serif" font-size="12" font-weight="700" fill="#37e0b5">FILTRO</text></svg>'''
DOORS = '''<svg viewBox="0 0 560 400" role="img" aria-label="Nevecón con las puertas retiradas para pasar por un espacio angosto">
<defs><linearGradient id="g2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#eaf2f9"/><stop offset="1" stop-color="#b9cde0"/></linearGradient></defs>
<rect x="150" y="30" width="190" height="320" rx="16" fill="url(#g2)" stroke="#9fb6cc" stroke-width="2"/><rect x="168" y="50" width="154" height="130" rx="8" fill="#d5e4f0"/><rect x="168" y="196" width="154" height="136" rx="8" fill="#d5e4f0"/>
<g transform="translate(-92 8) rotate(-8 90 190)"><rect x="40" y="40" width="82" height="300" rx="12" fill="#cfe0ee" stroke="#9fb6cc" stroke-width="2"/><rect x="104" y="170" width="6" height="64" rx="3" fill="#7d93a9"/></g>
<g transform="translate(390 4) rotate(7 90 190)"><rect x="40" y="40" width="82" height="300" rx="12" fill="#cfe0ee" stroke="#9fb6cc" stroke-width="2"/><rect x="52" y="170" width="6" height="64" rx="3" fill="#7d93a9"/></g>
<path d="M120 200h-70M50 200l14-10M50 200l14 10" stroke="#ff6a2b" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M370 200h70M440 200l-14-10M440 200l14 10" stroke="#ff6a2b" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="215" y="364" width="60" height="22" rx="6" fill="#0a84d6"/><text x="245" y="380" text-anchor="middle" font-family="Inter,sans-serif" font-size="12" font-weight="700" fill="#fff">PASO</text></svg>'''
LOGO = '<svg width="38" height="38" viewBox="0 0 40 40" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a84d6"/><stop offset="1" stop-color="#19c6d6"/></linearGradient></defs><rect width="40" height="40" rx="11" fill="url(#lg)"/><path d="M20 8c-5 6-8 9.500-8 13.500a8 8 0 0 0 16 0C28 17.500 25 14 20 8z" fill="#fff"/><rect x="17" y="19" width="6" height="9" rx="2" fill="#0a84d6" opacity=".55"/></svg>'
BR = {m["s"]: m for m in MARCAS}
def jl(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"
ORG = {"@type": "Organization", "@id": DOM + "/#org", "name": NOMBRE, "url": DOM + "/", "telephone": "+" + WA, "areaServed": [{"@type": "City", "name": "Cali"}] + [{"@type": "City", "name": m} for m in MUNICIPIOS], "description": "Servicio independiente de instalación de nevecones, montaje y desmontaje, retiro de puertas e instalación de filtro de punto de agua en Cali."}
def faq_ld(fs): return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in fs]}
def bc_ld(items): return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(items)]}
def svc_ld(nombre, desc, url): return {"@context": "https://schema.org", "@type": "Service", "name": nombre, "description": desc, "url": DOM + url, "provider": {"@id": DOM + "/#org"}, "areaServed": ORG["areaServed"], "serviceType": nombre}
def faq_html(fs): return '<div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary><div>{esc(a)}</div></details>" for q, a in fs) + "</div>"
FAQ_COM = [("¿Cuánto cuesta la instalación?", "Depende del equipo, del acceso y de si hay que retirar puertas o conectar agua. Escríbenos con el modelo y unas fotos del lugar y te confirmamos por WhatsApp antes de agendar."),
 ("¿Instalan nevecones nuevos?", "Sí. Instalamos nevecones nuevos: los entramos, ubicamos, nivelamos, conectamos el agua si tiene dispensador y los dejamos funcionando."),
 ("¿Pueden quitar las puertas del nevecón?", "Sí. Cuando el equipo no pasa por una puerta, un pasillo o un ascensor, retiramos las puertas, pasamos el cuerpo del nevecón y las volvemos a montar, revisando que sellen bien."),
 ("¿Hacen montaje y desmontaje?", "Sí. Desmontamos tu nevecón para un trasteo o una remodelación y lo montamos de nuevo en el sitio nuevo, con la conexión de agua si la tiene."),
 ("¿Instalan el filtro del punto de agua?", "Sí. Instalamos el filtro en la línea de agua que alimenta el nevecón, conectamos mangueras y válvula, purgamos la línea y revisamos que no haya fugas."),
 ("¿En qué zonas trabajan?", "En Cali y en Jamundí, Yumbo y Palmira. Escríbenos tu barrio para confirmar la visita."),
 ("¿Son servicio técnico oficial de las marcas?", "No. Somos un servicio independiente de instalación. Las marcas y sus logos pertenecen a sus propietarios y se mencionan solo para indicar los equipos que atendemos.")]
def lay(path, title, desc, h1, body, ld=(), crumbs=None, idx=True, hero=None, extra_head=""):
    url = "/" if path == "" else f"/{path}/"
    PAGS.append((url, "1.0" if path == "" else "0.8")) if idx else None
    cr = "" if not crumbs else '<div class="w crumb">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' if u else esc(n) for n, u in crumbs) + "</div>"
    nav = '<nav class="m"><a href="/instalacion-nevecon-nuevo-cali/" class="hide">Instalación</a><a href="/montaje-y-desmontaje-de-nevecones-cali/" class="hide">Montaje</a><a href="/desmontaje-de-puertas-de-nevecon-cali/" class="hide">Puertas</a><a href="/#marcas">Marcas</a>' + waa("Hola, quiero cotizar una instalación en Cali.", "header", "btn btn-cta btn-s", "Cotizar") + "</nav>"
    head = (f'<!doctype html><html lang="es-CO" data-wa="{WA}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{DOM + url}">' + ("" if idx else '<meta name="robots" content="noindex,follow">') +
            f'<link rel="alternate" hreflang="es-CO" href="{DOM + url}"><link rel="alternate" hreflang="x-default" href="{DOM + url}">'
            f'<meta property="og:type" content="website"><meta property="og:locale" content="es_CO"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{DOM + url}"><meta property="og:image" content="{DOM}/img/og.svg"><meta name="twitter:card" content="summary_large_image">'
            + (f'<meta name="google-site-verification" content="{GSC}">' if GSC else "") + '<meta name="theme-color" content="#071a2b"><link rel="icon" href="/img/favicon.svg" type="image/svg+xml">'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Sora:wght@600;700;800&display=swap">'
            '<link rel="stylesheet" href="/inst.css?v=1">' + extra_head + "".join(jl(x) for x in ld) + "</head><body>"
            + (f'<!-- Google Tag Manager --><script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{"gtm.start":new Date().getTime(),event:"gtm.js"}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!="dataLayer"?"&l="+l:"";j.async=true;j.src="https://www.googletagmanager.com/gtm.js?id="+i+dl;f.parentNode.insertBefore(j,f)}})(window,document,"script","dataLayer","{GTM}");</script>' if GTM and "XXXX" not in GTM else ""))
    top = f'<div class="top"><div class="w"><span>📍 Instalación de nevecones en Cali, Jamundí, Yumbo y Palmira</span><a href="tel:+{WA}" data-l="top">Llama {TEL}</a></div></div>'
    header = f'<header class="h"><div class="w"><a class="logo" href="/">{LOGO}<span>{esc(NOMBRE)}<small>Servicio independiente · Cali</small></span></a>{nav}</div></header>'
    foot = (f'<footer><div class="w"><div class="fg"><div><a class="logo" href="/" style="color:#fff">{LOGO}<span>{esc(NOMBRE)}</span></a><p style="margin-top:14px">Instalamos nevecones de todas las marcas, montamos y desmontamos, retiramos puertas y dejamos listo el filtro del punto de agua. Cotizas por WhatsApp.</p><p>{waa("Hola, quiero cotizar una instalación en Cali.", "footer", "btn btn-wa btn-s", TEL)}</p></div>'
            '<div><h4>Servicios</h4><ul><li><a href="/instalacion-nevecon-nuevo-cali/">Instalación de nevecón nuevo</a></li><li><a href="/montaje-y-desmontaje-de-nevecones-cali/">Montaje y desmontaje</a></li><li><a href="/desmontaje-de-puertas-de-nevecon-cali/">Retiro de puertas</a></li><li><a href="/">Filtro de punto de agua</a></li></ul></div>'
            '<div><h4>Marcas</h4><ul>' + "".join(f'<li><a href="/instalacion-nevecon-{m["s"]}-cali/">{esc(m["n"])}</a></li>' for m in MARCAS[:6]) + "</ul></div>"
            '<div><h4>Zonas e info</h4><ul><li><a href="/cobertura-cali-jamundi-yumbo-palmira/">Cobertura</a></li><li><a href="/instalacion-nevecon-jamundi/">Jamundí</a></li><li><a href="/instalacion-nevecon-yumbo/">Yumbo</a></li><li><a href="/instalacion-nevecon-palmira/">Palmira</a></li><li><a href="/preguntas-frecuentes/">Preguntas frecuentes</a></li><li><a href="/nosotros/">Nosotros</a></li><li><a href="/privacidad/">Privacidad</a></li></ul></div></div>'
            f'<div class="legal">Servicio independiente de instalación. No somos Samsung, LG, Whirlpool, Mabe, Haceb, Electrolux, General Electric, Frigidaire, Bosch, Hisense, Midea ni Challenger, ni servicio técnico oficial de ninguna de ellas; las marcas y logos pertenecen a sus propietarios y se mencionan solo para indicar los equipos que instalamos. © {datetime.date.today().year} {esc(NOMBRE)}.</div></div></footer>'
            f'<div class="bar">{waa("Hola, quiero cotizar una instalación en Cali.", "barra", "btn btn-wa", "WhatsApp")}{tel("btn btn-cta", "Llamar", "barra")}</div>'
            f'<a class="fab" href="{esc(wa("Hola, quiero cotizar una instalación en Cali."))}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp" data-l="fab">{ICO["wa"].replace("width=\"20\" height=\"20\"", "")}</a><script src="/inst.js?v=1" defer></script></body></html>')
    (OUT / path).mkdir(parents=True, exist_ok=True)
    (OUT / path / "index.html").write_text(head + top + header + (hero or "") + cr + f'<main id="contenido">{body}</main>' + foot, encoding="utf-8")
def quote(marca="", srv="Instalación de nevecón nuevo"):
    ms = "".join(f'<option{" selected" if m["n"] == marca else ""}>{esc(m["n"])}</option>' for m in MARCAS) + "<option>Otra marca</option>"
    ss = "".join(f'<option{" selected" if s == srv else ""}>{s}</option>' for s in ["Instalación de nevecón nuevo", "Montaje y desmontaje (trasteo o remodelación)", "Retiro de puertas del nevecón", "Filtro de punto de agua", "Instalación completa (nevecón + agua)"])
    return (f'<form class="quote" id="qf"><h2>Cotiza en 30 segundos</h2><p>Te respondemos por WhatsApp con la información de tu caso.</p><label for="q1">¿Qué necesitas?</label><select id="q1" name="srv">{ss}</select>'
            f'<label for="q2">Marca del nevecón</label><select id="q2" name="marca"><option value="">Elige la marca</option>{ms}</select><label for="q3">Modelo (opcional)</label><input id="q3" name="modelo" placeholder="Ej.: RS27T5200SR" autocomplete="off">'
            f'<label for="q4">Barrio o municipio</label><input id="q4" name="zona" placeholder="Ej.: Ciudad Jardín, Jamundí…" autocomplete="off"><button class="btn btn-cta" type="submit">{ICO["wa"]}Cotizar por WhatsApp</button><small>Sin compromiso · Respondemos por WhatsApp</small></form>')
def hero(kick, h1, lead, art, qf=True, brand=None):
    return (f'<section class="hero"><div class="w"><div><span class="kick">● {esc(kick)}</span><h1>{h1}</h1><p class="lead">{lead}</p><div class="cta-row">{waa("Hola, quiero cotizar una instalación en Cali.", "hero")}{tel()}</div>'
            f'<ul class="chips"><li>Cali · Jamundí · Yumbo · Palmira</li><li>Montaje y desmontaje</li><li>Retiro de puertas</li><li>Servicio independiente</li></ul></div><div class="art">{quote(brand["n"] if brand else "") if qf else art}</div></div></section>')
def calc():
    return ('<form class="calc" id="calc"><h3>¿Pasa tu nevecón por la puerta?</h3><p style="color:var(--mut);margin:0 0 6px">Mide en centímetros el ancho del nevecón y el paso más angosto (puerta, pasillo o ascensor).</p><div class="row"><div><label for="c1">Ancho del nevecón (cm)</label><input id="c1" name="ancho" type="number" min="30" max="200" inputmode="decimal" placeholder="Ej.: 91"></div>'
            '<div><label for="c2">Paso más angosto (cm)</label><input id="c2" name="paso" type="number" min="30" max="300" inputmode="decimal" placeholder="Ej.: 85"></div></div><button class="btn btn-cta" style="margin-top:16px;width:100%" type="submit">Revisar</button><div id="res" class="res" role="status" aria-live="polite"></div></form>')
def sec(t, sub, body, alt=False, eyebrow=""): return f'<section class="s{" alt" if alt else ""}"><div class="w"><div class="sh reveal">{f"<span class=eyebrow>{esc(eyebrow)}</span>" if eyebrow else ""}<h2>{t}</h2>{f"<p>{sub}</p>" if sub else ""}</div>{body}</div></section>'
def card(ic, t, p, href=None, more="Ver más"): return (f'<a class="card reveal" href="{href}"><div class="ic">{SV[ic]}</div><h3>{t}</h3><p>{p}</p><span class="more">{more} →</span></a>' if href else f'<div class="card reveal"><div class="ic">{SV[ic]}</div><h3>{t}</h3><p>{p}</p></div>')
def pasos(ps): return '<ol class="steps">' + "".join(f'<li class="reveal"><b>{esc(a)}</b><span>{esc(b)}</span></li>' for a, b in ps) + "</ol>"
def ticks(xs): return '<ul class="ticks">' + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
def band(t, p, msg): return f'<section class="s"><div class="w"><div class="band reveal"><h2>{t}</h2><p>{p}</p><div class="cta-row">{waa(msg, "banda")}{tel()}</div></div></div></section>'
def marcas_grid(): return '<div class="brands" id="marcas">' + "".join(f'<a class="bc reveal" style="--bcol:{m["color"]}" href="/instalacion-nevecon-{m["s"]}-cali/"><i></i><span>{esc(m["n"])}<small>Instalación en Cali</small></span></a>' for m in MARCAS) + "</div>"
def zonas(): return '<ul class="zonas">' + "".join(f"<li>{esc(z)}</li>" for z in ZONAS + MUNICIPIOS) + "</ul>"
PASOS_I = [("Cuéntanos tu caso", "Marca, modelo, barrio y si el nevecón es nuevo o de traslado. Con fotos del acceso es más rápido."), ("Confirmamos por WhatsApp", "Te decimos qué incluye el trabajo y agendamos el día y la franja."), ("Llegamos y trabajamos", "Medimos el recorrido, entramos el equipo (retirando puertas si hace falta), ubicamos, nivelamos y conectamos el agua."), ("Probamos y te lo dejamos listo", "Comprobamos puertas, enfriamiento, dispensador y fugas antes de irnos.")]
exec(open(AQUI / "inst_paginas.py", encoding="utf-8").read())
# --- recursos
shutil.copy(AQUI / "inst.css", OUT / "inst.css"); shutil.copy(AQUI / "inst.js", OUT / "inst.js"); (OUT / "img").mkdir()
(OUT / "img" / "favicon.svg").write_text(LOGO.replace('width="38" height="38" ', 'width="64" height="64" ').replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1), encoding="utf-8")
(OUT / "img" / "og.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><defs><linearGradient id="a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#061726"/><stop offset="1" stop-color="#0a3a5c"/></linearGradient></defs><rect width="1200" height="630" fill="url(#a)"/><text x="70" y="270" font-family="Arial,sans-serif" font-size="70" font-weight="800" fill="#fff">Instalación de nevecones</text><text x="70" y="350" font-family="Arial,sans-serif" font-size="70" font-weight="800" fill="#37e0b5">en Cali</text><text x="70" y="430" font-family="Arial,sans-serif" font-size="34" fill="#c9dcec">Montaje y desmontaje · Retiro de puertas · Filtro de punto de agua</text></svg>', encoding="utf-8")
u = lambda p: DOM + p
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u(p)}</loc><lastmod>{HOY}</lastmod><priority>{pr}</priority></url>\n" for p, pr in PAGS) + "</urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /gracias/\n\nSitemap: {DOM}/sitemap.xml\n", encoding="utf-8")
(OUT / "llms.txt").write_text(f"# {NOMBRE}\n\n> Servicio independiente de instalación de nevecones en Cali, Jamundí, Yumbo y Palmira: instalación de nevecón nuevo, montaje y desmontaje, retiro de puertas e instalación de filtro de punto de agua. Todas las marcas. Cotización por WhatsApp (+{WA}). No somos servicio técnico oficial de ninguna marca.\n\n## Páginas\n" + "".join(f"- {u(p)}\n" for p, _ in PAGS), encoding="utf-8")
(OUT / "404.html").write_text("<!doctype html><html lang='es'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><meta name='robots' content='noindex'><title>Página no encontrada</title><link rel='stylesheet' href='/inst.css'></head><body><main class='w' style='padding:90px 20px;text-align:center'><h1>No encontramos esa página</h1><p>Vuelve al <a href='/'>inicio</a> o escríbenos por WhatsApp.</p></main></body></html>", encoding="utf-8")
(OUT / ".htaccess").write_text(f"RewriteEngine On\nRewriteCond %{{HTTPS}} !=on\nRewriteCond %{{HTTP:X-Forwarded-Proto}} !https\nRewriteRule ^ {DOM}%{{REQUEST_URI}} [L,R=301]\nRewriteCond %{{HTTP_HOST}} ^www\\. [NC]\nRewriteRule ^ {DOM}%{{REQUEST_URI}} [L,R=301]\nErrorDocument 404 /404.html\nOptions -Indexes\nDirectoryIndex index.html\n<IfModule mod_headers.c>\nHeader always set X-Content-Type-Options \"nosniff\"\nHeader always set Referrer-Policy \"strict-origin-when-cross-origin\"\n</IfModule>\n<IfModule mod_deflate.c>\nAddOutputFilterByType DEFLATE text/html text/css application/javascript image/svg+xml application/json\n</IfModule>\n<IfModule mod_expires.c>\nExpiresActive On\nExpiresByType image/svg+xml \"access plus 1 year\"\nExpiresByType text/css \"access plus 1 week\"\nExpiresByType application/javascript \"access plus 1 week\"\n</IfModule>\n", encoding="utf-8")
print(len(PAGS), "páginas indexables")
