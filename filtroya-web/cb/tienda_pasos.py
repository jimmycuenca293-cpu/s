# -*- coding: utf-8 -*-
"""Carrito de la tienda con pasarela: pago paso a paso (4 pasos) con un diseño más cuidado.

Solo cambia carrito.php. No toca la lógica de pago: los mismos campos, la misma validación y el mismo
llamado a /filtrosnevecones-api/pedido.php (Wompi y contra entrega) que ya tenía la tienda.
Uso:  python3 -I tienda_pasos.py <carpeta_tienda>
"""
import os, re, sys


def leer(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def una(rx, t, nombre):
    m = re.findall(rx, t, re.S)
    assert len(m) == 1, (nombre, len(m))
    return m[0]


def cambiar(t, a, b, nombre):
    assert t.count(a) == 1, (nombre, t.count(a))
    return t.replace(a, b, 1)


SVG = {
    "lock": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
    "truck": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 6h11v10H2z"/><path d="M13 9h4l4 4v3h-8z"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    "box": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.4A8 8 0 1 1 21 12z"/></svg>',
}

CSS = """<style>
/* Pago paso a paso */
main.wrap{max-width:1080px}
.co{grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:22px 28px}
@media (max-width:760px){.co{grid-template-columns:minmax(0,1fr)}}
.seguro-tira{display:none}
.co-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;flex-wrap:wrap}
.stepper{grid-column:1/-1;list-style:none;margin:0 0 2px;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr))}
.stepper li{position:relative;text-align:center}
.stepper li::before{content:"";position:absolute;top:19px;left:-50%;width:100%;height:3px;border-radius:3px;background:var(--line)}
.stepper li:first-child::before{display:none}
.stepper li.hecho::before,.stepper li.act::before{background:var(--accent)}
.stepper button{all:unset;box-sizing:border-box;width:100%;position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;gap:7px;cursor:pointer;font-size:13px;font-weight:700;color:var(--muted)}
.stepper button:disabled{cursor:default}
.stepper button:focus-visible{outline:3px solid var(--accent-soft);outline-offset:4px;border-radius:10px}
.sn{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;background:var(--panel);border:2px solid var(--line);font-weight:800;font-size:15px;color:var(--muted);transition:background .2s,border-color .2s,box-shadow .2s}
.stepper li.act .sn{background:var(--accent);border-color:var(--accent);color:#fff;box-shadow:0 0 0 6px var(--accent-soft)}
.stepper li.hecho .sn{background:var(--ok);border-color:var(--ok);color:#fff;font-size:0}
.stepper li.hecho .sn::after{content:"\\2713";font-size:17px}
.stepper li.act button{color:var(--ink)}
@media (max-width:560px){.stepper .sl{display:none;font-size:12px}.stepper li.act .sl{display:block}.sn{width:34px;height:34px}.stepper li::before{top:17px}}
.co .step{padding:26px;gap:16px;border:1px solid var(--line);border-radius:22px;box-shadow:0 18px 40px -24px rgba(11,31,107,.35);animation:coIn .35s ease both}
@media (max-width:560px){.co .step{padding:18px}}
.co .step h2{font-size:22px}
.co .step .sub{margin:-8px 0 2px;color:var(--muted)}
@keyframes coIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.co .step{animation:none}.sn{transition:none}}
.navb{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:8px;flex-wrap:wrap}
.navb .btn{min-width:170px}
.navb .link{font-weight:700}
.co .opc{padding:14px 16px;border-radius:14px;transition:border-color .15s,background .15s,box-shadow .15s}
.co .opc:has(input:checked){box-shadow:0 0 0 3px var(--accent-soft)}
.co .opc input{accent-color:var(--accent);width:20px;height:20px;margin-top:2px;min-height:0}
.co #pagar{min-height:58px;font-size:18px;letter-spacing:.01em}
.revision{display:grid;border:1px solid var(--line);border-radius:16px;overflow:hidden;background:var(--bg)}
.rv{display:flex;justify-content:space-between;gap:12px;padding:13px 16px;border-top:1px solid var(--line);align-items:flex-start}
.rv:first-child{border-top:0}
.rv>div{display:flex;flex-direction:column;min-width:0;gap:1px}
.rv small{text-transform:uppercase;letter-spacing:.08em;font-size:11px;color:var(--muted);font-weight:800}
.rv b{overflow-wrap:anywhere}
.rv span{color:var(--muted);font-size:14px;overflow-wrap:anywhere}
.co-side .rs{padding:0;gap:0;overflow:hidden;border:1px solid var(--line);border-radius:22px;box-shadow:0 18px 40px -24px rgba(11,31,107,.35)}
.rs-h{background:linear-gradient(135deg,var(--deep),#1a3fd0);color:#fff;padding:16px 22px;font-weight:800;font-size:17px}
.rs-b{padding:18px 22px 20px;display:flex;flex-direction:column;gap:14px}
.rs-items{display:grid;gap:12px}
.rs-it{display:grid;grid-template-columns:64px minmax(0,1fr) auto;gap:12px;align-items:center}
.rs-im{position:relative;display:grid;place-items:center;width:64px;height:64px;background:#fff;border:1px solid var(--line);border-radius:14px;padding:5px}
.rs-im{overflow:visible;box-sizing:border-box}
.rs-im picture{position:absolute;inset:5px;display:block}
.rs-im img{width:100%;height:100%;object-fit:contain;display:block;border-radius:8px}
.rs-q{position:absolute;top:-7px;right:-7px;min-width:22px;height:22px;border-radius:11px;background:var(--deep);color:#fff;font-size:12px;display:grid;place-items:center;padding:0 5px}
.rs-it>div{display:flex;flex-direction:column;min-width:0;line-height:1.3}
.rs-it small{color:var(--muted);font-family:var(--mono);font-size:12px}
.rs-it>span:last-child{font-weight:800;white-space:nowrap}
.rv-fotos{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}
.rv-fotos .rs-im{width:52px;height:52px;border-radius:12px}
.garantias{list-style:none;margin:0;padding:14px 0 0;border-top:1px dashed var(--line);display:grid;gap:10px;font-size:13.5px;color:var(--muted)}
.garantias li{display:flex;gap:10px;align-items:center}
.garantias svg{flex:0 0 18px;color:var(--ok)}
.wompi-n{margin:0;font-size:12.5px;color:var(--muted)}
.co .lista-req{border-radius:14px}
</style>"""


def mejorar_carrito(raiz):
    p = os.path.join(raiz, "carrito.php")
    t = leer(p)
    if "stepper" in t:
        return False
    a = t.index('<div class="checkout" id="checkout" hidden>')
    b = t.index("</aside>\n</div>", a) + len("</aside>\n</div>")
    blq = t[a:b]
    secs = re.findall(r'<section class="caja paso">.*?</section>', blq, re.S)
    assert len(secs) == 4, len(secs)
    prod, datos, envio, res = secs
    lineas = una(r'(<div id="lineas"></div>\s*<button[^>]*id="vaciar">Vaciar carrito</button>)', prod, "lineas")
    nota_req = una(r'(<p class="m nota-req">.*?</p>)', datos, "nota-req")
    campos_d = una(r'(<div class="campos">.*?</div>)', datos, "campos datos")
    campos_e = una(r'(<div class="campos">.*?</div>)', envio, "campos envio")
    ent = una(r'(<div id="entrega" class="entrega"></div>)', envio, "entrega")
    pagomet = una(r'(<div id="pagomet" class="entrega"></div>)', envio, "pagomet")
    totales = una(r'(<div id="totales"></div>)', res, "totales")
    lista_req = una(r'(<div class="lista-req" id="lista-req"[^>]*></div>)', res, "lista-req")
    acepto = una(r'(<label class="check2" data-f="acepto">.*?</label>\s*<small class="msg" id="m-acepto" hidden></small>)', res, "acepto")
    rec = una(r'(<label class="check2"><input type="checkbox" id="c-rec">.*?</label>)', res, "rec")
    pagar = una(r'(<button class="btn block" type="button" id="pagar">Pagar</button>)', res, "pagar")
    nota = una(r'(<p class="m nota-envio">.*?</p>)', res, "nota-envio")
    err = una(r'(<div class="err" id="err"[^>]*></div>)', res, "err")
    medios = una(r'(<\?= medios_pago_html\(\) \?>)', res, "medios")
    pasos = ["Carrito", "Tus datos", "Entrega", "Pago"]
    stepper = '<ol class="stepper" aria-label="Pasos del pedido">' + "".join(
        f'<li data-n="{i}"><button type="button" data-go="{i}"><span class="sn">{i}</span><span class="sl">{n}</span></button></li>' for i, n in enumerate(pasos, 1)) + "</ol>"
    nuevo = f'''<div class="checkout co" id="checkout" hidden>
  {stepper}
  <div class="col">
    <section class="caja paso step" data-step="1">
      <h2><span class="np">1</span>Tu carrito</h2><p class="m sub">Revisa tus filtros y las cantidades.</p>
      {lineas}
      <div class="navb"><a class="link" href="/filtrosnevecones-tienda/">&larr; Seguir comprando</a><button type="button" class="btn" data-sig>Continuar</button></div>
    </section>
    <section class="caja paso step" data-step="2" hidden>
      <h2><span class="np">2</span>Tus datos</h2><p class="m sub">Para enviarte el recibo y la guía de tu pedido.</p>
      {nota_req}
      {campos_d}
      <div class="navb"><button type="button" class="btn ghost" data-atras>Atrás</button><button type="button" class="btn" data-sig>Continuar</button></div>
    </section>
    <section class="caja paso step" data-step="3" hidden>
      <h2><span class="np">3</span>¿A dónde lo enviamos?</h2><p class="m sub">Escoge tu ciudad y te decimos cuándo llega.</p>
      {campos_e}
      {ent}
      <div class="navb"><button type="button" class="btn ghost" data-atras>Atrás</button><button type="button" class="btn" data-sig>Continuar</button></div>
    </section>
    <section class="caja paso step" data-step="4" hidden>
      <h2><span class="np">4</span>Revisa y paga</h2><p class="m sub">Un último vistazo antes de confirmar.</p>
      <div id="revision" class="revision"></div>
      {pagomet}
      {lista_req}
      {acepto}
      {rec}
      {pagar}
      {nota}
      {err}
      <div class="navb"><button type="button" class="btn ghost" data-atras>Atrás</button></div>
    </section>
  </div>
  <aside class="col resumen co-side">
    <section class="caja rs">
      <div class="rs-h">Tu pedido</div>
      <div class="rs-b">
        <div id="rs-items" class="rs-items"></div>
        {totales}
        <ul class="garantias">
          <li>{SVG["lock"]}<span>Pago seguro con Wompi</span></li>
          <li>{SVG["truck"]}<span>Envío gratis a toda Colombia</span></li>
          <li>{SVG["box"]}<span>Llega en 2 a 3 días hábiles a las principales ciudades</span></li>
          <li>{SVG["chat"]}<span>Asesoría por WhatsApp si tienes dudas</span></li>
        </ul>
        {medios}
        <p class="wompi-n">Pagas con tarjeta, PSE, Nequi o botón Bancolombia. Tus datos de pago los recibe Wompi, no esta tienda.</p>
      </div>
    </section>
  </aside>
</div>'''
    t = t[:a] + nuevo + t[b:]
    t = cambiar(t, "<h1>Tu carrito</h1>", '<div class="co-head"><h1>Finalizar tu pedido</h1><span class="m" id="paso-txt">Paso 1 de 4</span></div>', "h1")
    t = cambiar(t, '<link rel="dns-prefetch" href="https://checkout.wompi.co">', '<link rel="dns-prefetch" href="https://checkout.wompi.co">\n' + CSS, "css")
    # --- lógica: solo se agrega el manejo de pasos; la validación y el pago son los de siempre
    t = cambiar(t, "    pintarPago();\n  }\n  function pintarPago() {", "    pintarPago(); itemsResumen();\n  }\n  function pintarPago() {", "items")
    t = cambiar(t, "  let entrega = null;\n", "  let entrega = null;\n  let paso = 1;   // paso visible del pago\n", "paso")
    t = cambiar(t, 'if (pb) pb.textContent = "Hacer pedido";', 'if (pb) pb.textContent = paso < 4 ? "Continuar" : "Hacer pedido";', "pb1")
    t = cambiar(t, 'if (pb) pb.textContent = "Pagar"; if (nota)', 'if (pb) pb.textContent = paso < 4 ? "Continuar" : "Pagar"; if (nota)', "pb2")
    t = cambiar(t, 'const b = e.target.closest("[data-ir]"); if (!b) return; const el', 'const b = e.target.closest("[data-ir]"); if (!b) return; irCampo(b.dataset.ir); const el', "lista-click")
    t = cambiar(t, '      const el = $("#" + val[falta[0]].id); el.scrollIntoView({ behavior: "smooth", block: "center" }); el.focus({ preventScroll: true });',
                '      irCampo(falta[0]);\n      const el = $("#" + val[falta[0]].id); el.scrollIntoView({ behavior: "smooth", block: "center" }); el.focus({ preventScroll: true });', "falta")
    JS = r'''  // ---- Pago paso a paso: 1 Carrito · 2 Tus datos · 3 Entrega · 4 Pago ----
  const NP = 4, pasoDe = { nombre: 2, tel: 2, email: 2, ciudad: 3, barrio: 3, dir: 3, acepto: 4 }, claves = { 2: ["nombre", "tel", "email"], 3: ["ciudad", "barrio", "dir"], 4: ["acepto"] };
  const foto = pid => `<picture><source srcset="/filtrosnevecones-img/${pid}-400.webp" type="image/webp"><img src="/filtrosnevecones-img/${pid}.jpg" alt="" loading="lazy" width="64" height="64"></picture>`;
  function itemsResumen() {
    const L = lineas(), el = $("#rs-items"); if (!el) return;
    el.innerHTML = L.map(l => { const p = P[l.pid], u = l.pack ? p.pack : p.precio;
      return `<div class="rs-it"><span class="rs-im">${foto(l.pid)}<b class="rs-q">${l.cant}</b></span><div><b>${esc(p.nombre)}</b>${p.nombre.includes(p.ref) ? "" : `<small>${esc(p.ref)}</small>`}</div><span>${cop(u * l.cant)}</span></div>`; }).join("");
  }
  function revision() {
    const v = id => $("#" + id).value.trim(), L = lineas(), n = L.reduce((a, l) => a + l.cant, 0);
    $("#revision").innerHTML =
      `<div class="rv"><div><small>Contacto</small><b>${esc(v("c-nombre"))}</b><span>${esc(v("c-tel"))} · ${esc(v("c-email"))}</span></div><button type="button" class="link" data-go="2">Editar</button></div>`
      + `<div class="rv"><div><small>Entrega</small><b>${esc(v("c-dir"))}</b><span>${esc(v("c-barrio"))}, ${esc($("#c-ciudad").value)}${v("c-ind") ? " · " + esc(v("c-ind")) : ""}</span></div><button type="button" class="link" data-go="3">Editar</button></div>`
      + `<div class="rv"><div><small>Productos</small><b>${n} ${n === 1 ? "filtro" : "filtros"}</b><span>${L.map(l => esc(P[l.pid].nombre) + (l.cant > 1 ? " ×" + l.cant : "")).join(", ")}</span><div class="rv-fotos">${L.map(l => `<span class="rs-im">${foto(l.pid)}</span>`).join("")}</div></div><button type="button" class="link" data-go="1">Editar</button></div>`;
  }
  function pintarPasos() {
    document.querySelectorAll("[data-step]").forEach(s => { s.hidden = +s.dataset.step !== paso; });
    document.querySelectorAll(".stepper li").forEach(li => {
      const n = +li.dataset.n; li.classList.toggle("act", n === paso); li.classList.toggle("hecho", n < paso);
      li.querySelector("button").disabled = n > paso; li.querySelector("button").setAttribute("aria-current", n === paso ? "step" : "false");
    });
    $("#paso-txt").textContent = `Paso ${paso} de ${NP}`;
    const pb = document.getElementById("pb-btn"); if (pb) pb.textContent = paso < NP ? "Continuar" : (pago === "contra" ? "Hacer pedido" : "Pagar");
    if (paso === NP) revision();
  }
  function ir(n, desplazar = true) {
    if (n < 1 || n > NP) return;
    paso = n; pintarPasos();
    try { window.dataLayer = window.dataLayer || []; dataLayer.push({ event: "checkout_paso", paso: n }); } catch {}
    if (desplazar) $("#checkout").scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function pasoOk(n) {
    if (n === 1) return lineas().length > 0;
    const ks = claves[n] || []; ks.forEach(k => tocado.add(k));
    const mal = ks.filter(marcar); lista();
    if (mal.length) { const el = $("#" + val[mal[0]].id); el.scrollIntoView({ behavior: "smooth", block: "center" }); el.focus({ preventScroll: true }); return false; }
    return true;
  }
  function sig() { if (paso < NP && pasoOk(paso)) ir(paso + 1); }
  function irCampo(k) { if (pasoDe[k] && pasoDe[k] !== paso) ir(pasoDe[k], false); }
  window.FYPasoSig = () => { if (paso < NP) sig(); else $("#pagar").click(); };
  document.addEventListener("click", e => {
    if (e.target.closest("[data-sig]")) { sig(); return; }
    if (e.target.closest("[data-atras]")) { ir(paso - 1); return; }
    const g = e.target.closest("[data-go]"); if (g && +g.dataset.go <= paso) ir(+g.dataset.go);
  });
  document.addEventListener("keydown", e => {
    if (e.key !== "Enter" || paso >= NP || !e.target.closest("[data-step]") || e.target.closest("button,a,textarea")) return;
    e.preventDefault(); sig();
  });
  pintarPasos();
'''
    t = cambiar(t, "  pintar(); lista();\n});\n</script>", JS + "  pintar(); lista();\n});\n</script>", "final")
    t = cambiar(t, 'document.getElementById("pb-btn").addEventListener("click",function(){real.click();});',
                'document.getElementById("pb-btn").addEventListener("click",function(){window.FYPasoSig?window.FYPasoSig():real.click();});', "paybar")
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)
    return True


if __name__ == "__main__":
    print("carrito.php mejorado" if mejorar_carrito(sys.argv[1]) else "ya estaba mejorado")
