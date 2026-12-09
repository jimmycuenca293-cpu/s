# -*- coding: utf-8 -*-
"""SEO local de serviciodereparacionpanama.com: cada subpágina (de cada marca) recibe un bloque propio de
búsquedas locales (términos que se usan en Ciudad de Panamá), con enlaces internos de la MISMA marca,
una meta descripción limpia con términos locales y datos estructurados de servicio con la zona.
Se llama desde cst_panama.py, antes de aplicar las plantillas."""
import html, json, os, pathlib, re, zlib

esc = html.escape
EQN = {   # clave -> (slug, singular, plural, sinónimo panameño o None)
    "neveras": ("refrigeradoras", "refrigeradora", "refrigeradoras", "nevera"), "lavadoras": ("lavadoras", "lavadora", "lavadoras", None),
    "secadoras": ("secadoras", "secadora", "secadoras", None), "aires": ("aires-acondicionados", "aire acondicionado", "aires acondicionados", "split"),
    "cocinas": ("cocinas-y-hornos", "cocina", "cocinas y hornos", "estufa"), "lavavajillas": ("lavavajillas", "lavavajillas", "lavavajillas", None),
    "centro-lavado": ("centros-de-lavado", "centro de lavado", "centros de lavado", "torre de lavado"), "batidoras": ("batidoras", "batidora de pedestal", "batidoras de pedestal", "batidora"),
    "microondas": ("microondas", "microondas", "microondas", None)}
FALLAS = {
    "neveras": ["no enfría", "hace ruido", "gotea agua", "hace escarcha", "no hace hielo", "congela de más"],
    "lavadoras": ["no centrifuga", "no desagua", "no enciende", "hace ruido", "bota agua", "no llena"],
    "secadoras": ["no seca", "no calienta", "se apaga sola", "hace ruido", "tarda en secar"],
    "aires": ["no enfría", "gotea agua", "hace ruido", "no enciende", "se congela"],
    "cocinas": ["no enciende", "el horno no calienta", "la hornilla no prende", "la perilla no gira"],
    "lavavajillas": ["no drena", "no lava bien", "no enciende", "gotea agua"],
    "centro-lavado": ["no centrifuga", "no seca", "muestra error", "gotea agua"],
    "batidoras": ["no gira", "hace ruido", "se calienta", "se traba"],
    "microondas": ["no calienta", "hace chispas", "no gira el plato"]}
INFO = {   # slug -> (tema para la frase, términos extra)
    "garantia": ("la garantía", ["garantía de la reparación {B} en Panamá", "{B} fuera de garantía Panamá", "garantía {B} Ciudad de Panamá"]),
    "cuanto-cuesta-la-reparacion": ("el precio de la reparación", ["cuánto cuesta reparar un equipo {B} en Panamá", "precio de reparación {B} Ciudad de Panamá", "presupuesto técnico {B} a domicilio"]),
    "telefono-servicio-tecnico": ("el teléfono", ["teléfono servicio técnico {B} Panamá", "WhatsApp servicio técnico {B} Panamá", "número técnico {B} a domicilio"]),
    "codigos-de-error": ("los códigos de error", ["códigos de error {B} Panamá", "qué significa el código de error {B}", "error en pantalla {B} técnico en Panamá"]),
    "repuestos": ("los repuestos", ["repuestos {B} Panamá", "dónde conseguir repuestos {B} en Ciudad de Panamá", "piezas {B} para reparar en casa"]),
    "centro-de-servicio-cerca-de-mi": ("el centro de servicio cercano", ["centro de servicio {B} cerca de mí", "servicio técnico {B} cerca de mí Panamá", "taller {B} en Ciudad de Panamá"]),
    "tecnico-a-domicilio-urgente": ("el técnico urgente", ["técnico {B} urgente en Panamá", "técnico {B} hoy Ciudad de Panamá", "reparación {B} el mismo día"]),
    "reparacion-a-domicilio": ("la reparación a domicilio", ["reparación {B} a domicilio Panamá", "técnico {B} a domicilio Ciudad de Panamá", "visita técnica {B} en casa"]),
    "reparacion-fuera-de-garantia": ("la reparación fuera de garantía", ["reparar {B} sin garantía Panamá", "arreglo de equipo {B} vencido de garantía", "{B} fuera de garantía Ciudad de Panamá"]),
    "diagnostico-por-sintoma": ("el diagnóstico por síntoma", ["mi equipo {B} falla qué hago Panamá", "diagnóstico de equipo {B} en casa", "síntomas de falla {B} Panamá"]),
    "mantenimiento-preventivo": ("el mantenimiento", ["mantenimiento preventivo {B} Panamá", "limpieza y mantenimiento de equipos {B} Ciudad de Panamá"]),
    "cobertura": ("las zonas de cobertura", ["servicio técnico {B} en todas las zonas de Panamá", "{B} Panamá Oeste y Ciudad de Panamá", "cobertura técnico {B} Panamá"]),
}
TOP = ["san-francisco", "costa-del-este", "bella-vista", "obarrio", "el-cangrejo", "albrook", "punta-pacifica", "betania", "clayton"]

def _h(s): return zlib.crc32(s.encode("utf-8"))
def _cut(s, n):
    if len(s) <= n: return s
    s = s[:n].rsplit(" ", 1)[0].rstrip(",;:- ")
    return s + "."

def aplicar(OUT, BL, M, CFGZ, ROOTB):
    """OUT: carpeta; BL: marcas presentes; M: datos de marcas; CFGZ: dict zona-slug -> (nombre, lugares, tipo); ROOTB: marca de la portada."""
    zs = list(CFGZ.keys())
    zn = {k: v[0] for k, v in CFGZ.items()}
    zl = {k: v[1] for k, v in CFGZ.items()}
    BNm = {b: M[b]["nombre"] for b in BL}
    eqslugs = {v[0]: k for k, v in EQN.items()}
    n_pag = n_term = 0
    def existe(rel): return (OUT / rel / "index.html").exists()
    def prox(z, k=3):
        i = zs.index(z); c = [zs[(i + d) % len(zs)] for d in (1, -1, 2, -2, 3)]
        return c[:k]
    for b in BL:
        B = BNm[b]; pref = "" if False else f"{b}/"
        def url(s): return f"/{b}/{s}/" if s else ("/" if b == ROOTB else f"/{b}/")
        def ex(s): return existe(f"{b}/{s}") if s else (True if b == ROOTB else existe(b))
        eqs = [k for k in M[b]["equipos"] if k in EQN]
        # --- páginas de la marca
        paginas = []
        d = OUT / b
        if b == ROOTB: paginas.append(("", OUT / "index.html"))
        elif (d / "index.html").exists(): paginas.append(("", d / "index.html"))
        if d.exists():
            for q in sorted(d.glob("*/index.html")): paginas.append((q.parent.name, q))
        for slug, f in paginas:
            kind = None; eq = None; z = None; falla = None
            if slug == "": kind = "marca"
            elif slug.startswith("servicio-tecnico-") and slug[len("servicio-tecnico-"):] in zn: kind, z = "zona", slug[len("servicio-tecnico-"):]
            elif slug.startswith("reparacion-"):
                rest = slug[len("reparacion-"):]
                for es, ek in sorted(eqslugs.items(), key=lambda x: -len(x[0])):
                    if rest == es: kind, eq = "equipo", ek; break
                    if rest.startswith(es + "-") and rest[len(es) + 1:] in zn: kind, eq, z = "equipozona", ek, rest[len(es) + 1:]; break
            if kind is None and slug.startswith("falla-"): kind = "falla"
            if kind is None and slug in INFO: kind = "info"
            if kind is None and slug in ("politica-de-privacidad", "terminos-y-condiciones", "glosario", "quienes-somos"): continue
            if kind is None: kind = "gen"
            t = f.read_text(encoding="utf-8")
            if 'id="busquedas-locales"' in t: continue
            h1 = re.search(r"<h1>(.*?)</h1>", t, re.S); h1 = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else ""
            if kind == "falla":
                for k in EQN:
                    if f"-{EQN[k][1].split()[0]}-" in "-" + slug[len("falla-"):] + "-" or slug.startswith("falla-" + EQN[k][1].split()[0]): eq = k; break
                falla = h1
            terms = []      # (texto, ruta o None)
            def add(txt, rel=None):
                txt = re.sub(r"\s+", " ", txt).strip()
                if txt and txt.lower() not in [x[0].lower() for x in terms]: terms.append((txt, rel))
            ZN = zn.get(z, ""); ZP = f"{ZN}, Ciudad de Panamá" if ZN else "Ciudad de Panamá"
            lug = [x.strip() for x in zl.get(z, "").split(",") if x.strip() and zn.get(z, "").lower() not in x.lower() and x.lower() not in zn.get(z, "").lower()] if z else []
            if kind == "marca":
                add(f"servicio técnico {B} Panamá"); add(f"técnico {B} a domicilio Ciudad de Panamá"); add(f"reparación {B} cerca de mí", url("centro-de-servicio-cerca-de-mi") if ex("centro-de-servicio-cerca-de-mi") else None)
                for k in eqs:
                    s, sg, pl, sy = EQN[k]; add(f"reparación de {pl} {B} en Panamá", url("reparacion-" + s) if ex("reparacion-" + s) else None)
                    if sy: add(f"técnico de {sy}s {B} Ciudad de Panamá" if not sy.endswith("s") else f"técnico de {sy} {B} Ciudad de Panamá", url("reparacion-" + s) if ex("reparacion-" + s) else None)
                for zz in TOP[:6]:
                    if zz in zn and ex("servicio-tecnico-" + zz): add(f"servicio técnico {B} en {zn[zz]}", url("servicio-tecnico-" + zz))
                for s_, (tema, ts) in INFO.items():
                    if ex(s_) and s_ in ("telefono-servicio-tecnico", "cuanto-cuesta-la-reparacion", "garantia", "codigos-de-error"): add(ts[0].format(B=B), url(s_))
                titulo = f"Búsquedas locales: servicio técnico {B} en Ciudad de Panamá"
                intro = f"Así nos buscan en Ciudad de Panamá y Panamá Oeste cuando necesitan un técnico {B}: por equipo, por barrio y por urgencia. Elige el que se parece a tu caso y te llevamos a la página con las fallas, los códigos y cómo coordinar la visita."
            elif kind == "zona":
                add(f"servicio técnico {B} en {ZN}"); add(f"técnico {B} a domicilio en {ZN}, Panamá"); add(f"reparación {B} cerca de mí en {ZN}")
                for k in eqs:
                    s, sg, pl, sy = EQN[k]; add(f"reparación de {pl} {B} en {ZN}", url(f"reparacion-{s}-{z}") if ex(f"reparacion-{s}-{z}") else (url("reparacion-" + s) if ex("reparacion-" + s) else None))
                for l in lug[:3]: add(f"técnico {B} en {l}")
                for zz in prox(z): add(f"servicio técnico {B} en {zn[zz]}", url("servicio-tecnico-" + zz) if ex("servicio-tecnico-" + zz) else None)
                if ex("tecnico-a-domicilio-urgente"): add(f"técnico {B} urgente en {ZN} hoy", url("tecnico-a-domicilio-urgente"))
                if ex("telefono-servicio-tecnico"): add(f"teléfono del servicio técnico {B} en {ZN}", url("telefono-servicio-tecnico"))
                if ex("cuanto-cuesta-la-reparacion"): add(f"cuánto cuesta un técnico {B} en {ZN}", url("cuanto-cuesta-la-reparacion"))
                titulo = f"Búsquedas locales: técnico {B} en {ZN}"
                intro = f"Los vecinos de {ZN}" + (f" ({', '.join(lug[:3])})" if lug else "") + f" suelen buscar al técnico {B} por el equipo que falla, por la zona o por si atienden hoy. Estas son las búsquedas más comunes, con el atajo a cada página."
            elif kind in ("equipo", "equipozona"):
                s, sg, pl, sy = EQN[eq]; ZZ = ZN or "Ciudad de Panamá"
                add(f"reparación de {pl} {B} en {ZZ}"); add(f"técnico de {pl} {B} en {ZZ}"); add(f"arreglo de {sg} {B} en {ZZ}, Panamá")
                if sy: add(f"técnico de {sy} {B} en {ZZ}")
                add(f"{pl} {B} a domicilio en {ZZ}"); add(f"técnico de {pl} cerca de mí en {ZZ}")
                for fl in FALLAS.get(eq, [])[:4]: add(f"{sg} {B} {fl} en {ZZ}", url("reparacion-" + s) if kind == "equipozona" and ex("reparacion-" + s) else None)
                if ex("codigos-de-error") and eq in ("lavadoras", "neveras", "aires", "secadoras", "centro-lavado", "lavavajillas"): add(f"códigos de error {sg} {B}", url("codigos-de-error"))
                if ex("cuanto-cuesta-la-reparacion"): add(f"cuánto cuesta reparar {sg} {B} en Panamá", url("cuanto-cuesta-la-reparacion"))
                if ex("garantia"): add(f"garantía al reparar {sg} {B}", url("garantia"))
                if ex("mantenimiento-preventivo"): add(f"mantenimiento de {sg} {B} en {ZZ}", url("mantenimiento-preventivo"))
                if kind == "equipozona":
                    for l in lug[:2]: add(f"técnico de {pl} {B} en {l}")
                    for zz in prox(z): add(f"reparación de {pl} {B} en {zn[zz]}", url(f"reparacion-{s}-{zz}") if ex(f"reparacion-{s}-{zz}") else None)
                    add(f"servicio técnico {B} en {ZN}", url("servicio-tecnico-" + z) if ex("servicio-tecnico-" + z) else None)
                    titulo = f"Búsquedas locales: {pl} {B} en {ZN}"
                    intro = f"Cuando falla tu {sg} {B} en {ZN}"
                    intro += (f" ({', '.join(lug[:2])})" if lug else "") + ", estas son las búsquedas que más se repiten. Cada una te lleva a la página correcta para pedir la visita."
                else:
                    for zz in TOP[:6]:
                        if zz in zn and ex(f"reparacion-{s}-{zz}"): add(f"reparación de {pl} {B} en {zn[zz]}", url(f"reparacion-{s}-{zz}"))
                    titulo = f"Búsquedas locales: reparación de {pl} {B} en Panamá"
                    intro = f"Estas son las búsquedas más comunes de quienes necesitan reparar {pl} {B} en Ciudad de Panamá y Panamá Oeste, por falla y por zona."
            elif kind == "falla":
                ek = eq; sgl = EQN[ek][1] if ek else "equipo"; pl = EQN[ek][2] if ek else "equipos"; s = EQN[ek][0] if ek else None
                ft = re.sub(rf"\s*{re.escape(B)}\s*", " ", h1); ft = re.sub(r"\s+en Panamá$", "", ft).strip(" :")
                add(f"{ft} Panamá"); add(f"{ft} técnico a domicilio Ciudad de Panamá"); add(f"qué hacer con {ft[0].lower() + ft[1:]}"); add(f"cuánto cuesta arreglar {ft[0].lower() + ft[1:]}")
                if s and ex("reparacion-" + s): add(f"reparación de {pl} {B} en Panamá", url("reparacion-" + s))
                for zz in TOP[:5]:
                    if s and zz in zn and ex(f"reparacion-{s}-{zz}"): add(f"técnico de {pl} {B} en {zn[zz]}", url(f"reparacion-{s}-{zz}"))
                if ex("telefono-servicio-tecnico"): add(f"teléfono técnico {B} Panamá", url("telefono-servicio-tecnico"))
                titulo = f"Búsquedas locales: {ft[0].lower() + ft[1:]}"
                intro = f"Quien tiene esta falla en Ciudad de Panamá suele buscar de varias formas. Estas son las búsquedas relacionadas con {B} y sus atajos."
            elif kind == "gen":
                ft = re.sub(rf"\s*{re.escape(B)}\s*", " ", h1); ft = re.sub(r"\s+en (Ciudad de )?Panamá$", "", ft).strip(" :"); ft = re.sub(r"\s+", " ", ft) or "servicio técnico"
                fl_ = ft[0].lower() + ft[1:]
                add(f"{fl_} {B} Panamá"); add(f"{fl_} {B} Ciudad de Panamá"); add(f"servicio técnico {B} en Ciudad de Panamá", url("") if ex("") else None)
                for k in eqs[:4]:
                    s_, sg, pl, sy = EQN[k]
                    if ex("reparacion-" + s_): add(f"reparación de {pl} {B} en Panamá", url("reparacion-" + s_))
                for zz in TOP[:6]:
                    if zz in zn and ex("servicio-tecnico-" + zz): add(f"técnico {B} en {zn[zz]}", url("servicio-tecnico-" + zz))
                for s_ in ("telefono-servicio-tecnico", "cuanto-cuesta-la-reparacion", "garantia"):
                    if ex(s_): add({"telefono-servicio-tecnico": f"teléfono técnico {B} Panamá", "cuanto-cuesta-la-reparacion": f"precio técnico {B} Panamá", "garantia": f"garantía de reparación {B} Panamá"}[s_], url(s_))
                titulo = f"Búsquedas locales: {fl_} en Panamá"
                intro = f"Así se busca en Ciudad de Panamá este tema de {B}: por equipo, por zona y por urgencia, con atajos a las páginas del servicio."
            else:
                tema, ts = INFO[slug]
                for tt in ts: add(tt.format(B=B))
                for zz in TOP[:5]:
                    if zz in zn and ex("servicio-tecnico-" + zz): add(f"servicio técnico {B} en {zn[zz]}", url("servicio-tecnico-" + zz))
                for k in eqs[:3]:
                    s, sg, pl, sy = EQN[k]
                    if ex("reparacion-" + s): add(f"reparación de {pl} {B} en Panamá", url("reparacion-" + s))
                titulo = f"Búsquedas locales sobre {tema} de {B} en Panamá"
                intro = f"Lo que más se busca en Ciudad de Panamá sobre {tema} de {B}, con atajos a las páginas del servicio."
            if len(terms) < 4: continue
            terms = terms[:16]
            cur = url(slug if slug else "") if slug else url("")
            pills = "".join((f'<a class="pill" href="{r}">{esc(x)}</a>' if r and r != cur else f'<span class="pill">{esc(x)}</span>') for x, r in terms)
            sec = f'<section class="s" id="busquedas-locales"><div class="w"><h2>{esc(titulo)}</h2><p>{esc(intro)}</p><p>{pills}</p></div></section>'
            ancla = '<div class="w"><p class="upd">'
            if ancla in t: t = t.replace(ancla, sec + ancla, 1)
            elif "</main>" in t: t = t.replace("</main>", sec + "</main>", 1)
            # meta descripción local y limpia
            eqtxt = ", ".join(EQN[k][2] for k in eqs[:4])
            de = None
            cand = []
            if kind == "zona":
                cand = [f"Servicio técnico {B} a domicilio en {ZN}, Ciudad de Panamá: reparación de {eqtxt}. Diagnóstico en tu casa y valor antes de reparar. WhatsApp.",
                        f"Servicio técnico {B} a domicilio en {ZN}, Ciudad de Panamá: {eqtxt}. Diagnóstico en tu casa y valor antes de reparar.",
                        f"Servicio técnico {B} a domicilio en {ZN}, Ciudad de Panamá. Diagnóstico en tu casa y valor antes de reparar. WhatsApp."]
            elif kind == "equipozona":
                fl3 = ", ".join(FALLAS[eq][:3])
                cand = [f"Reparación de {EQN[eq][2]} {B} a domicilio en {ZN}, Ciudad de Panamá: {fl3}. Técnico en tu casa y valor antes de reparar.",
                        f"Reparación de {EQN[eq][2]} {B} a domicilio en {ZN}, Ciudad de Panamá: {', '.join(FALLAS[eq][:2])}. Valor antes de reparar.",
                        f"Reparación de {EQN[eq][2]} {B} a domicilio en {ZN}, Ciudad de Panamá. Técnico en tu casa y valor antes de reparar."]
            elif kind == "equipo":
                fl3 = ", ".join(FALLAS[eq][:3])
                cand = [f"Reparación de {EQN[eq][2]} {B} a domicilio en Ciudad de Panamá y Panamá Oeste: {fl3}. Diagnóstico en tu casa y valor antes de reparar.",
                        f"Reparación de {EQN[eq][2]} {B} a domicilio en Ciudad de Panamá: {fl3}. Valor antes de reparar.",
                        f"Reparación de {EQN[eq][2]} {B} a domicilio en Ciudad de Panamá. Diagnóstico en tu casa y valor antes de reparar."]
            de = next((c for c in cand if len(c) <= 158), cand[-1] if cand else None)
            if de:
                t = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + esc(de) + '"', t, count=1)
                t = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + esc(de) + '"', t, count=1)
            # datos estructurados: tipo de servicio y zona
            def _ld(mm):
                try: j_ = json.loads(mm.group(1))
                except Exception: return mm.group(0)
                for x in (j_.get("@graph") or [j_]):
                    if isinstance(x, dict) and x.get("@type") == "Service":
                        if eq: x["serviceType"] = f"Reparación de {EQN[eq][2]} {B}"
                        elif kind == "marca": x["serviceType"] = f"Servicio técnico {B} a domicilio"
                        if ZN: x["areaServed"] = {"@type": "Place", "name": f"{ZN}, Ciudad de Panamá, Panamá"}
                return '<script type="application/ld+json">' + json.dumps(j_, ensure_ascii=False) + "</script>"
            t = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _ld, t, flags=re.S)
            f.write_text(t, encoding="utf-8"); n_pag += 1; n_term += len(terms)
    return n_pag, n_term
