# Reorganiza SOLO la sección «Llegamos a tu ciudad» de las páginas de marca (mismos enlaces, mismas URL).
import re, sys, pathlib, html
R = pathlib.Path(sys.argv[1])
PRINC = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena", "Bucaramanga", "Cúcuta", "Pereira", "Manizales", "Armenia", "Ibagué", "Santa Marta"]
CSS = """
/* ciudades: buscador, principales y departamentos plegables */
.cbusca{max-width:560px;margin:0 auto 22px}.cbusca input{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:14px 18px;border:2px solid var(--line);border-radius:14px;background:#fff;color:var(--ink)}.cbusca input:focus{outline:none;border-color:var(--pri)}
.cprinc{margin:0 0 26px}.cprinc h3,.deps>h3{font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin:0 0 12px;text-align:center}
.cgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;max-width:980px;margin:0 auto}
.cgrid a{display:flex;flex-direction:column;gap:2px;text-decoration:none;background:#fff;border:1px solid var(--line);border-radius:14px;padding:13px 15px;color:var(--ink);box-shadow:0 1px 2px rgba(15,23,42,.04);transition:border-color .15s,box-shadow .15s}
.cgrid a b{font-size:16px}.cgrid a small{font-size:12.5px;color:var(--muted)}.cgrid a:hover,.cgrid a[aria-current]{border-color:var(--pri);box-shadow:0 4px 14px rgba(15,23,42,.08)}
.dgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;align-items:start;max-width:1100px;margin:0 auto}
.dep{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;margin:0!important;box-shadow:none!important}.dep>summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:13px 16px;font-weight:700;color:var(--ink)}
.dep>summary::-webkit-details-marker{display:none}.dep>summary em{font-style:normal;font-size:12px;font-weight:700;color:var(--pri);background:rgba(15,23,42,.06);border-radius:999px;padding:2px 9px;margin-left:auto}
.dep>summary::after{content:"+";font-size:20px;line-height:1;color:var(--muted);font-weight:400;width:14px;text-align:center}.dep[open]>summary::after{content:"−"}.dep[open]>summary{border-bottom:1px solid var(--line)}
.dep .chips{padding:12px 14px 14px}.dep .chips a[aria-current]{border-color:var(--pri);color:var(--pri)}
@media (max-width:560px){.cgrid{grid-template-columns:repeat(2,1fr)}.dgrid{grid-template-columns:1fr 1fr;gap:8px}.dep>summary{padding:12px 12px;font-size:14px}.dep>summary::after{display:none}.dep[open]{grid-column:1/-1}.dep .chips{padding:10px 12px 12px}}
"""
SCRIPT = """<script>(function(){var q=document.getElementById('q-ciudad');if(!q)return;var P=document.querySelector('.cprinc'),deps=document.querySelectorAll('#lista-ciudades [data-d]'),init=[];deps.forEach(function(g){init.push(g.open)});q.addEventListener('input',function(){var v=q.value.trim().toLowerCase(),n=0;if(P)P.style.display=v?'none':'';deps.forEach(function(g,i){var s=0;g.querySelectorAll('a').forEach(function(a){var ok=!v||a.dataset.c.indexOf(v)>-1;a.style.display=ok?'':'none';if(ok)s++});g.style.display=s?'':'none';g.open=v?s>0:init[i];n+=s});document.getElementById('sin-ciudad').hidden=n>0})})();</script>"""

BLQ = re.compile(r'<div class="buscaciudad">.*?</script>', re.S)
DEP = re.compile(r'<div class="depto" data-d><h3>(.*?)</h3><div class="chips">(.*?)</div></div>', re.S)
ANC = re.compile(r'<a href="([^"]+)"( aria-current=page)? data-c="([^"]*)">(.*?)</a>', re.S)

def nuevo(blk):
    if 'id="lista-ciudades"' not in blk:
        return None
    deps = DEP.findall(blk)
    assert deps, "sin departamentos"
    todas = {}
    out_deps = []
    for d, chips in deps:
        anchors = ANC.findall(chips)
        assert anchors and len(anchors) == chips.count("<a "), d
        abierto = any(a[1] for a in anchors)
        for href, cur, dc, txt in anchors:
            todas[html.unescape(txt)] = (href, bool(cur))
        ch = "".join(f'<a href="{h}"{" aria-current=page" if c else ""} data-c="{dc}">{t}</a>' for h, c, dc, t in anchors)
        out_deps.append(f'<details class="dep" data-d{" open" if abierto else ""}><summary><span>{d}</span><em>{len(anchors)}</em></summary><div class="chips">{ch}</div></details>')
    princ = "".join(f'<a href="{todas[c][0]}"{" aria-current=page" if todas[c][1] else ""}><b>{html.escape(c)}</b><small>Pagas al recibir</small></a>' for c in PRINC if c in todas)
    total = sum(1 for _ in todas)
    return (f'<div class="cbusca"><input type="search" id="q-ciudad" placeholder="Busca tu ciudad: Cali, Medellín, Tunja…" aria-label="Buscar ciudad" autocomplete="off"></div>'
            f'<div class="cprinc"><h3>Ciudades principales</h3><div class="cgrid">{princ}</div></div>'
            f'<div class="deps"><h3>Todos los departamentos · {total} ciudades</h3><div class="dgrid" id="lista-ciudades">{"".join(out_deps)}</div></div>'
            f'<p class="vacio" id="sin-ciudad" hidden>No encontramos esa ciudad. Escríbenos por WhatsApp: llegamos a más municipios de Colombia.</p>' + SCRIPT)

n = ya = 0
for f in sorted(R.rglob("index.*")):
    if f.suffix not in (".html", ".php") or "purofiltro-marca" not in f.parts and "purofiltro-filtro" not in f.parts:
        continue
    t = f.read_text(encoding="utf-8")
    if 'id="lista-ciudades"' not in t:
        continue
    if "cgrid" in t:
        ya += 1; continue
    m = BLQ.search(t)
    assert m and t.count('id="lista-ciudades"') == 1, f
    r = nuevo(m.group(0))
    t = t[:m.start()] + r + t[m.end():]
    assert t.count("</style>") >= 1
    i = t.index("</style>")
    t = t[:i] + CSS + t[i:]
    f.write_text(t, encoding="utf-8"); n += 1
print("páginas con la sección nueva:", n, "· ya estaban:", ya)
