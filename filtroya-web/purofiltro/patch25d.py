# -*- coding: utf-8 -*-
"""Tienda principal PuroFiltro: pago por pasos + subpáginas más profesionales.
Solo agrega estructura y estilos. No cambia URLs, etiquetas (GTM, Search Console, Píxel),
eventos (whatsapp, pago_wompi, purchase, cobertura_ciudad) ni la lógica de pedido/Wompi.
Uso: python3 -I patch25d.py <carpeta public_html>  (se aplica sobre una copia limpia: NO es idempotente)"""
import re, sys
from pathlib import Path

R = Path(sys.argv[1])


def uno(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:90])
    return t.replace(a, b)


# ───────────────────────── carrito.php ─────────────────────────
p = R / "carrito.php"
t = p.read_text(encoding="utf-8")
assert "ck-pasos" not in t

i = t.index('<div class="checkout" id="checkout" hidden>')
j = t.index("</aside>\n</div>\n", i) + len("</aside>\n</div>\n")
orig = t[i:j]

labels = {}
for m in re.finditer(r'<label class="f2.*?</label>', orig, re.S):
    mid = re.search(r'id="(c-[a-z]+)"', m.group(0))
    labels[mid.group(1)] = m.group(0)
for k in ("c-nombre", "c-tel", "c-email", "c-ciudad", "c-barrio", "c-dir", "c-ind", "c-modelo"):
    assert k in labels, k
rec = re.search(r'<label class="check2">.*?</label>', orig, re.S).group(0)
a0 = orig.index('<p class="err" id="err" aria-live="polite"></p>')
a1 = orig.index("</section>\n  </aside>")
cola = orig[a0:a1]          # #err + sellos + medios_pago_html + texto de términos (tal cual)
assert "medios_pago_html()" in cola and "Términos" in cola

nuevo = f'''<div class="checkout" id="checkout" hidden>
  <ol class="ck-pasos" id="ck-pasos" aria-label="Pasos de la compra">
    <li><button type="button" data-ir="1"><span class="n">1</span><span class="t">Carrito</span></button></li>
    <li><button type="button" data-ir="2"><span class="n">2</span><span class="t">Tus datos</span></button></li>
    <li><button type="button" data-ir="3"><span class="n">3</span><span class="t">Entrega</span></button></li>
    <li><button type="button" data-ir="4"><span class="n">4</span><span class="t">Pago</span></button></li>
  </ol>
  <div class="col">
    <section class="caja ck-paso" data-paso="1">
      <h2>Tu carrito</h2><div id="lineas"></div>
      <div class="ck-nav"><a class="btn ghost" href="/purofiltro-tienda/">Seguir comprando</a><button type="button" class="btn" data-sig>Continuar</button></div>
    </section>
    <section class="caja ck-paso" data-paso="2" hidden>
      <h2>Tus datos</h2><p class="m">Con estos datos te enviamos el recibo y los avisos de tu pedido.</p>
      <div class="campos">
        {labels["c-nombre"]}
        {labels["c-tel"]}
        {labels["c-email"]}
      </div>
      {rec}
      <p class="err ck-err" aria-live="polite"></p>
      <div class="ck-nav"><button type="button" class="btn ghost" data-atras>Atrás</button><button type="button" class="btn" data-sig>Continuar</button></div>
    </section>
    <section class="caja ck-paso" data-paso="3" hidden>
      <h2>¿A dónde lo enviamos?</h2>
      <div class="campos">
        {labels["c-ciudad"]}
        {labels["c-barrio"]}
        {labels["c-dir"]}
        {labels["c-ind"]}
        {labels["c-modelo"]}
      </div>
      <div id="entrega" class="entrega"></div>
      <p class="err ck-err" aria-live="polite"></p>
      <div class="ck-nav"><button type="button" class="btn ghost" data-atras>Atrás</button><button type="button" class="btn" data-sig>Continuar</button></div>
    </section>
    <section class="caja ck-paso" data-paso="4" hidden>
      <h2>Revisa y paga</h2><p class="m">Confirma que todo esté bien. Al pagar te llevamos a la página segura de Wompi.</p>
      <div id="ck-rev"></div>
      <p class="err ck-err" aria-live="polite"></p>
      <div class="ck-nav"><button type="button" class="btn ghost" data-atras>Atrás</button></div>
    </section>
  </div>
  <aside class="col resumen">
    <section class="caja">
      <h2>Tu pedido</h2>
      <div id="ck-mini"></div>
      <div id="totales"></div>
      <button class="btn block" type="button" id="pagar" hidden>Pagar</button>
      {cola}</section>
  </aside>
</div>
<div class="ck-barra" id="ck-barra" hidden><div class="ck-bt"><small>Total</small><b id="ck-bt-total"></b></div><button type="button" class="btn" id="ck-bsig">Continuar</button></div>
'''
t = t[:i] + nuevo + t[j:]
t = uno(t, "<h1>Tu carrito</h1>", '<h1>Tu carrito</h1>\n<p class="m ck-sub">Completa tu pedido en cuatro pasos. El pago se hace en la página segura de Wompi.</p>')

JS = r'''
<script>
// Pago por pasos: solo organiza lo que ya existe (campos, #pagar, eventos y pedido.php no cambian)
document.addEventListener("DOMContentLoaded", () => {
  "use strict";
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const co = $("#checkout"); if (!co) return;
  const C = window.FY_CAT, P = C.productos;
  const cop = n => "$ " + Math.round(n).toLocaleString("es-CO");
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
  const secs = $$(".ck-paso"), items = $$("#ck-pasos li"), barra = $("#ck-barra"), bsig = $("#ck-bsig"), pagar = $("#pagar");
  const val = id => $("#" + id).value.trim();
  const lineas = () => FYCart.leer().filter(l => P[l.pid]);
  const reducir = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let paso = 1, maxp = 1;
  secs.forEach(s => s.querySelector("h2").setAttribute("tabindex", "-1"));

  function mal(id, si) { const e = $("#" + id); if (e) { if (si) e.setAttribute("aria-invalid", "true"); else e.removeAttribute("aria-invalid"); } }
  function validar(n) {
    const f = []; const tel = val("c-tel").replace(/\D/g, "").replace(/^57(?=3\d{9}$)/, "");
    if (n === 2) {
      const r = [["c-nombre", val("c-nombre").length < 3, "tu nombre"], ["c-tel", !/^3\d{9}$/.test(tel), "un celular válido (10 dígitos que empiezan por 3)"], ["c-email", !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(val("c-email")), "un correo válido"]];
      r.forEach(([id, m, txt]) => { mal(id, m); if (m) f.push(txt); });
    }
    if (n === 3) {
      const r = [["c-ciudad", !$("#c-ciudad").value, "la ciudad"], ["c-barrio", !val("c-barrio"), "el barrio"], ["c-dir", val("c-dir").length < 5, "la dirección"]];
      r.forEach(([id, m, txt]) => { mal(id, m); if (m) f.push(txt); });
      if ($("#c-ciudad").value && !$("#entrega input[name=ent]:checked")) f.push("elegir la forma de entrega");
    }
    const box = secs[n - 1].querySelector(".ck-err");
    if (box) box.textContent = f.length ? "Falta " + f.join(", ") + "." : "";
    if (f.length) { const x = secs[n - 1].querySelector('[aria-invalid="true"]'); if (x) x.focus({ preventScroll: false }); }
    return !f.length;
  }
  function totalTxt() { const e = $("#totales .total span:last-child"); return e ? e.textContent : ""; }
  function mini() {
    $("#ck-mini").innerHTML = lineas().map(l => {
      const p = P[l.pid], u = l.pack ? p.pack : p.precio;
      return `<div class="ck-it"><span class="ck-im"><picture><source srcset="/purofiltro-img/${l.pid}-400.webp" type="image/webp"><img src="/purofiltro-img/${l.pid}.jpg" alt="${esc(p.nombre)}"></picture><b class="ck-q">${l.cant}</b></span><span class="ck-nm"><b>${esc(p.nombre)}</b><small>${esc(p.ref)}${l.pack ? " · Pack de 2" : ""}</small></span><span class="ck-pr">${cop(u * l.cant)}</span></div>`;
    }).join("");
  }
  function revisar() {
    const o = $("#entrega input[name=ent]:checked"), lab = o ? o.closest("label") : null;
    const fila = (k, v) => v ? `<dt>${k}</dt><dd>${esc(v)}</dd>` : "";
    $("#ck-rev").innerHTML =
      `<div class="ck-rv"><div class="ck-rh"><b>Productos</b><button type="button" class="link" data-ir="1">Editar</button></div>` + lineas().map(l => {
        const p = P[l.pid], u = l.pack ? p.pack : p.precio;
        return `<div class="ck-it"><span class="ck-im"><picture><source srcset="/purofiltro-img/${l.pid}-400.webp" type="image/webp"><img src="/purofiltro-img/${l.pid}.jpg" alt="${esc(p.nombre)}"></picture><b class="ck-q">${l.cant}</b></span><span class="ck-nm"><b>${esc(p.nombre)}</b><small>${esc(p.ref)}${l.pack ? " · Pack anual de 2" : ""}</small></span><span class="ck-pr">${cop(u * l.cant)}</span></div>`;
      }).join("") + `</div>`
      + `<div class="ck-rv"><div class="ck-rh"><b>Contacto</b><button type="button" class="link" data-ir="2">Editar</button></div><dl class="dq">${fila("Nombre", val("c-nombre"))}${fila("Celular", val("c-tel"))}${fila("Correo", val("c-email"))}</dl></div>`
      + `<div class="ck-rv"><div class="ck-rh"><b>Entrega</b><button type="button" class="link" data-ir="3">Editar</button></div><dl class="dq">${fila("Ciudad", $("#c-ciudad").value)}${fila("Barrio", val("c-barrio"))}${fila("Dirección", val("c-dir"))}${fila("Indicaciones", val("c-ind"))}${fila("Modelo del nevecón", val("c-modelo"))}${lab ? fila("Forma de entrega", lab.querySelector("b").textContent) : ""}</dl></div>`;
  }
  function sync() {
    mini();
    const t = totalTxt(); $("#ck-bt-total").textContent = t;
    bsig.textContent = paso < 4 ? "Continuar" : pagar.textContent; bsig.disabled = paso === 4 && pagar.disabled;
    if (paso === 4) revisar();
  }
  function render(nav) {
    secs.forEach((s, i) => { s.hidden = (i + 1) !== paso; });
    items.forEach((li, i) => {
      li.classList.toggle("activo", i + 1 === paso); li.classList.toggle("hecho", i + 1 < paso);
      const b = li.querySelector("button"); b.disabled = (i + 1) > maxp;
      if (i + 1 === paso) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
    });
    pagar.hidden = paso !== 4; sync();
    if (nav) { $("#ck-pasos").scrollIntoView({ block: "start", behavior: reducir ? "auto" : "smooth" }); secs[paso - 1].querySelector("h2").focus({ preventScroll: true }); }
  }
  function ir(n) { if (n >= 1 && n <= maxp) { paso = n; render(true); } }
  function sig() { if (paso < 4 && validar(paso)) { paso++; maxp = Math.max(maxp, paso); render(true); } }
  co.addEventListener("click", e => {
    const a = e.target.closest("[data-ir]"), s = e.target.closest("[data-sig]"), b = e.target.closest("[data-atras]");
    if (a) ir(+a.dataset.ir); else if (s) sig(); else if (b) ir(paso - 1);
  });
  bsig.addEventListener("click", () => { if (paso < 4) sig(); else pagar.click(); });
  co.addEventListener("keydown", e => {
    if (e.key === "Enter" && e.target.matches(".ck-paso input:not([type=checkbox]):not([type=radio])")) { e.preventDefault(); if (paso < 4) sig(); }
  });
  const limpia = e => { const t = e.target; if (t.getAttribute && t.getAttribute("aria-invalid")) t.removeAttribute("aria-invalid"); const s = t.closest && t.closest(".ck-paso"); const b = s && s.querySelector(".ck-err"); if (b && s.dataset.paso !== "4") b.textContent = ""; };
  co.addEventListener("input", limpia); co.addEventListener("change", limpia);
  new MutationObserver(sync).observe($("#totales"), { childList: true, subtree: true });
  new MutationObserver(() => { bsig.textContent = paso < 4 ? "Continuar" : pagar.textContent; bsig.disabled = paso === 4 && pagar.disabled; })
    .observe(pagar, { childList: true, characterData: true, subtree: true, attributes: true, attributeFilter: ["disabled"] });
  new MutationObserver(() => { const e = $("#err").textContent; if (paso === 4) { const b = secs[3].querySelector(".ck-err"); if (b) b.textContent = e; } })
    .observe($("#err"), { childList: true, characterData: true, subtree: true });
  new MutationObserver(() => { barra.hidden = co.hidden; document.body.classList.toggle("ck-activo", !co.hidden); })
    .observe(co, { attributes: true, attributeFilter: ["hidden"] });
  barra.hidden = co.hidden; document.body.classList.toggle("ck-activo", !co.hidden);
  render(false);
});
</script>
'''
t = uno(t, "<?php pie(); ?>", JS + "<?php pie(); ?>")
p.write_text(t, encoding="utf-8")

# ───────────────────────── gracias.php: qué sigue (solo se ve si el pago fue aprobado) ─────────────────────────
p = R / "gracias.php"
t = p.read_text(encoding="utf-8")
SIG = '''<section class="caja ck-sigue"><h2>Qué sigue con tu pedido</h2>
<ol class="ck-sig"><li><b>Confirmación</b><span>Te llega el recibo de tu pedido al correo que escribiste.</span></li><li><b>Despacho</b><span>Preparamos tu filtro y te enviamos el número de guía al correo.</span></li><li><b>Instalación</b><span>Cuando llegue, cámbialo en pocos minutos con nuestro <a href="/purofiltro-instalacion/">paso a paso</a>.</span></li></ol>
<p class="m">¿Dudas con tu pedido? Escríbenos por WhatsApp desde el botón verde.</p></section>
'''
t = uno(t, '<a class="btn ghost" href="/">Volver a la tienda</a>', SIG + '<a class="btn ghost" href="/">Volver a la tienda</a>')
p.write_text(t, encoding="utf-8")

# ───────────────────────── estilos (tienda principal) ─────────────────────────
CSS = r'''
/* ===== v5: pago por pasos y subpáginas ===== */
.ck-sub{margin:-12px 0 0}
.checkout{gap:22px 26px}
.ck-pasos{grid-column:1/-1;list-style:none;margin:0;padding:6px;display:flex;gap:6px;background:var(--panel);border-radius:18px;box-shadow:var(--sombra,0 6px 24px rgba(10,42,46,.08));scroll-margin-top:96px}
.ck-pasos li{flex:1;min-width:0}
.ck-pasos button{width:100%;display:flex;align-items:center;justify-content:center;gap:10px;border:0;background:transparent;color:var(--muted);font:700 14px/1.2 var(--f);padding:12px 8px;border-radius:13px;cursor:pointer;transition:background .15s,color .15s}
.ck-pasos button:disabled{cursor:default;opacity:.55}
.ck-pasos button:not(:disabled):hover{background:var(--accent-soft)}
.ck-pasos .n{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent);font-weight:800;font-size:14px;flex:none}
.ck-pasos .activo button{background:var(--accent-soft);color:var(--ink)}
.ck-pasos .activo .n{background:var(--accent);color:var(--accent-ink)}
.ck-pasos .hecho button{color:var(--ink)}
.ck-pasos .hecho .n{background:var(--ok);color:#fff;font-size:0}
.ck-pasos .hecho .n::before{content:"✓";font-size:15px}
@media (max-width:640px){.ck-pasos .t{display:none}.ck-pasos .activo .t{display:inline}.ck-pasos button{padding:10px 4px}.ck-pasos .activo{flex:2.4}}
.ck-paso{gap:16px}
.ck-paso>h2{font:800 22px/1.2 var(--f-display,var(--f));margin:0}
.ck-paso>h2:focus{outline:none}
.ck-nav{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-top:4px}
.ck-nav .btn{min-width:150px}
.checkout .f2 input,.checkout .f2 select{border:1.5px solid var(--line);border-radius:12px;padding:13px 14px;background:var(--panel);color:var(--ink);font-family:inherit;transition:border-color .15s,box-shadow .15s}
.checkout .f2 input:focus,.checkout .f2 select:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 4px color-mix(in srgb,var(--accent) 18%,transparent)}
.checkout .f2 [aria-invalid="true"]{border-color:var(--bad);background:var(--bad-soft)}
.ck-err{min-height:0}
.ck-paso>h2+p.m{margin:-8px 0 0}
#ck-rev{display:flex;flex-direction:column;gap:12px}
.ck-paso[data-paso="2"] .campos>label:nth-child(3){grid-column:1/-1}
.ck-pasos .t{white-space:nowrap}
.ck-err:empty{display:none}
.checkout .linea{grid-template-columns:96px minmax(0,1fr) auto;gap:16px;align-items:center}
.checkout .lim{height:96px}
.checkout .lim img{max-height:86px;max-width:100%}
.checkout .lprecio{font-size:17px}
.checkout .opc{border-radius:14px;padding:14px;transition:border-color .15s,background .15s}
.checkout .opc small{font-size:13.5px}
.resumen{top:96px}
.resumen h2{font:800 20px/1.2 var(--f-display,var(--f));margin:0}
.ck-it{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line)}
.ck-it:last-child{border-bottom:0}
.ck-im{position:relative;width:64px;height:64px;background:#fff;border:1px solid var(--line);border-radius:12px;display:flex;align-items:center;justify-content:center;padding:5px}
.ck-im picture{display:flex;width:100%;height:100%;align-items:center;justify-content:center}
.ck-im img{max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain}
.ck-q{position:absolute;top:-7px;right:-7px;min-width:22px;height:22px;border-radius:11px;background:var(--deep,#0a2a2e);color:#fff;font-size:12px;display:grid;place-items:center;padding:0 5px}
.ck-nm{display:flex;flex-direction:column;min-width:0;line-height:1.3}
.ck-nm b{font-size:14.5px}
.ck-nm small{color:var(--muted);font-size:12.5px}
.ck-pr{font-weight:800;white-space:nowrap;font-size:15px}
#ck-mini{display:flex;flex-direction:column}
.resumen .btn.block{padding:15px 18px;font-size:17px;box-shadow:0 8px 20px color-mix(in srgb,var(--accent) 35%,transparent)}
.resumen .sellos{gap:7px;padding:4px 0}
.ck-rv{border:1px solid var(--line);border-radius:14px;padding:14px 16px;display:flex;flex-direction:column;gap:8px}
.ck-rh{display:flex;justify-content:space-between;align-items:center;gap:10px}
.ck-rv .ck-it{padding:8px 0}
.ck-rv .dq{font-size:14.5px}
.ck-barra{display:none}
@media (max-width:760px){
  .ck-barra:not([hidden]){display:flex;position:fixed;left:0;right:0;bottom:0;z-index:55;align-items:center;gap:14px;padding:12px max(16px,env(safe-area-inset-right,0px)) calc(12px + env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px));background:var(--panel);border-top:1px solid var(--line);box-shadow:0 -8px 28px rgba(10,42,46,.16)}
  .ck-bt{display:flex;flex-direction:column;line-height:1.15;min-width:0}
  .ck-bt small{color:var(--muted);font-size:12px}
  .ck-bt b{font-size:20px;white-space:nowrap}
  .ck-barra .btn{flex:1;min-width:0}
  body.ck-activo main.wrap{padding-bottom:112px}
  body.ck-activo .wa-flot{display:none}
  .ck-nav [data-sig]{display:none}
  .ck-nav [data-atras]{width:100%}
  .checkout .linea{grid-template-columns:76px minmax(0,1fr);}
  .checkout .lim{height:76px}.checkout .lim img{max-height:68px}
  .checkout .lprecio{grid-column:2}
}
/* gracias */
.estado{position:relative;padding:20px 20px 20px 72px;min-height:76px;justify-content:center;box-shadow:var(--sombra,none)}
.estado::before{content:"…";position:absolute;left:20px;top:20px;width:36px;height:36px;border-radius:50%;background:var(--warn);color:#fff;display:grid;place-items:center;font-weight:800;font-size:20px}
.estado.ok::before{content:"✓";background:var(--ok)}
.estado.bad::before{content:"!";background:var(--bad)}
.ck-sigue{display:none}
#out.ok~.ck-sigue{display:flex}
.ck-sig{list-style:none;margin:0;padding:0;display:grid;gap:12px;counter-reset:s}
.ck-sig li{display:grid;grid-template-columns:34px minmax(0,1fr);gap:2px 12px;counter-increment:s}
.ck-sig li::before{content:counter(s);grid-row:span 2;width:30px;height:30px;border-radius:50%;background:var(--accent-soft);color:var(--accent);display:grid;place-items:center;font-weight:800}
.ck-sig span{color:var(--muted);font-size:14.5px}
/* subpáginas */
main.wrap>.miga{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}
main.wrap>h1{position:relative;padding-bottom:16px;font-family:var(--f-display,var(--f));letter-spacing:-.01em}
main.wrap>h1::after{content:"";position:absolute;left:0;bottom:0;width:64px;height:4px;border-radius:4px;background:linear-gradient(90deg,var(--accent),var(--glow))}
main.wrap>h1+p{font-size:17px;max-width:72ch;color:var(--muted);margin:0}
main.wrap>h1+p.m{font-size:14.5px}
main.wrap a.caja{border-left:4px solid var(--accent);transition:transform .15s,box-shadow .15s}
main.wrap a.caja:hover{transform:translateY(-2px);box-shadow:0 12px 30px rgba(10,42,46,.14)}
main.wrap a.caja>b{font-size:17px;color:var(--ink)}
.chips a{border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:999px;padding:7px 13px;font-size:14px;font-weight:600;text-decoration:none;transition:background .15s,border-color .15s,color .15s}
.chips a:hover{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
main.wrap:has(>section.caja>h2>a):has(>section.caja>div.chips){display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;align-items:start}
main.wrap:has(>section.caja>h2>a):has(>section.caja>div.chips)>*:not(section.caja){grid-column:1/-1}
main.wrap>section.caja>h2>a{color:var(--ink);text-decoration:none}
main.wrap>section.caja>h2>a:hover{color:var(--accent)}
table.t{width:100%;border-collapse:separate;border-spacing:0;font-size:14.5px}
table.t th{background:var(--accent-soft);color:var(--ink);font-size:12.5px;letter-spacing:.04em;text-transform:uppercase;position:sticky;top:0}
table.t th:first-child{border-top-left-radius:10px}table.t th:last-child{border-top-right-radius:10px}
table.t tr:nth-child(even) td{background:color-mix(in srgb,var(--accent-soft) 35%,transparent)}
table.t tr:hover td{background:var(--accent-soft)}
table.t td:first-child a{font-family:var(--mono);font-weight:800;text-decoration:none}
article.legal{display:flex;flex-direction:column;gap:12px;max-width:78ch;margin-inline:auto}
article.legal h1{font-family:var(--f-display,var(--f))}
article.legal h2{margin:18px 0 0;font-family:var(--f-display,var(--f))}
article.legal p,article.legal li{line-height:1.7}
.dq{background:var(--bg);border-radius:12px;padding:14px 16px;gap:8px 18px}
'''
c = R / "purofiltro-estilo.css"
c.write_text(c.read_text(encoding="utf-8").rstrip("\n") + "\n" + CSS, encoding="utf-8")
print("patch25d OK")
