# -*- coding: utf-8 -*-
"""Pago de la tienda principal: más ordenado y confiable. Se aplica DESPUÉS de patch25d.py.
Solo reorganiza HTML/estilos. No cambia ids, lógica de pedido, Wompi, eventos, URLs ni etiquetas.
Uso: python3 -I patch25e.py <carpeta public_html>   (sobre copia limpia; NO es idempotente)"""
import re, sys
from pathlib import Path

R = Path(sys.argv[1])


def uno(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:90])
    return t.replace(a, b)


# ── partes.php: versión en la hoja de estilos para que el navegador no use la vieja guardada ──
p = R / "partes.php"
t = p.read_text(encoding="utf-8")
t = uno(t, '<link rel="stylesheet" href="/purofiltro-estilo.css">', '<link rel="stylesheet" href="/purofiltro-estilo.css?v=5">')
p.write_text(t, encoding="utf-8")

# ── carrito.php ──
p = R / "carrito.php"
t = p.read_text(encoding="utf-8")
assert "ck-seguro" not in t

LOCK = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>'
SHIELD = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7 3v5c0 4.4-2.9 8.2-7 9.5-4.1-1.3-7-5.1-7-9.5V6z"/><path d="M9 12l2 2 4-4"/></svg>'
CHAT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/></svg>'

franja = f'''<?php $nn = sitio()['negocio']; ?>
<div class="ck-seguro">
  <div>{LOCK}<span><b>Pago seguro con Wompi</b><small>La plataforma de pagos de Bancolombia</small></span></div>
  <div>{SHIELD}<span><b>Tus datos, protegidos</b><small>Conexión cifrada. No guardamos los datos de tu tarjeta.</small></span></div>
  <div>{CHAT}<span><b>Te acompañamos</b><small>WhatsApp <?= h($nn['telefono']) ?> · <?= h($nn['horario']) ?></small></span></div>
</div>'''
t = uno(t, '<p class="m ck-sub">Completa tu pedido en cuatro pasos. El pago se hace en la página segura de Wompi.</p>', franja)

# Paso N de 4 encima de cada título
t = uno(t, "<h2>Tu carrito</h2><div id=\"lineas\">", '<span class="ck-pn">Paso 1 de 4</span><h2>Tu carrito</h2><div id="lineas">')

# piezas existentes
def etiqueta(idc):
    m = re.search(r'<label class="f2[^"]*">(?:(?!</label>).)*?id="%s".*?</label>' % idc, t, re.S)
    assert m, idc
    return m.group(0)

tel = etiqueta("c-tel")
tel2 = tel.replace("</label>", '<small class="ck-h">10 dígitos, sin +57. Para coordinar la entrega.</small></label>')
t = uno(t, tel, tel2)
t = uno(t, '<h2>Tus datos</h2>', '<span class="ck-pn">Paso 2 de 4</span><h2>Tus datos</h2>')

# paso 3: dirección, extras opcionales plegados y forma de entrega
s3 = re.search(r'<section class="caja ck-paso" data-paso="3" hidden>.*?</section>', t, re.S).group(0)
L = {k: etiqueta(k) for k in ("c-ciudad", "c-barrio", "c-dir", "c-ind", "c-modelo")}
nuevo3 = f'''<section class="caja ck-paso" data-paso="3" hidden>
      <span class="ck-pn">Paso 3 de 4</span><h2>¿A dónde lo enviamos?</h2>
      <div class="campos">
        {L["c-ciudad"]}
        {L["c-barrio"]}
        {L["c-dir"]}
      </div>
      <details class="ck-op"><summary>Agregar indicaciones o el modelo de tu nevecón <em>(opcional)</em></summary>
        <div class="campos">
          {L["c-ind"]}
          {L["c-modelo"]}
        </div>
      </details>
      <h3 class="ck-h3">Cómo lo recibes</h3>
      <div id="entrega" class="entrega"></div>
      <p class="err ck-err" aria-live="polite"></p>
      <div class="ck-nav"><button type="button" class="btn ghost" data-atras>Atrás</button><button type="button" class="btn" data-sig>Continuar</button></div>
    </section>'''
t = uno(t, s3, nuevo3)

# aside actual → se reorganiza; el botón de pagar y los términos pasan al paso 4
aside = re.search(r'<aside class="col resumen">.*?</aside>', t, re.S).group(0)
terms = re.search(r'<p class="m" style="font-size:12\.5px;margin:0">.*?</p>', aside, re.S).group(0)
assert "Términos" in terms and "medios_pago_html()" in aside
terms = uno(terms, "Pagas con tarjeta, PSE, Nequi o botón Bancolombia. Al pagar", "Al pagar")

nuevo_aside = '''<aside class="col resumen">
    <section class="caja">
      <h2>Resumen del pedido</h2>
      <div id="ck-mini"></div>
      <div id="totales"></div>
      <ul class="ck-inc">
        <li>Envío gratis a toda Colombia</li>
        <li>Asesoría por WhatsApp</li>
        <li><a href="/garantia-y-retracto.php" target="_blank">Derecho de retracto y garantía legal</a></li>
      </ul>
      <?php $okd = fn($k, $ej) => trim((string) ($nn[$k] ?? '')) !== '' && !str_contains((string) $nn[$k], $ej);
      if ($okd('titular', 'Nombre del titular') && $okd('documento', '000.000.000')): ?><p class="ck-vend">Vende: <?= h($nn['titular']) ?> · <?= h($nn['documento']) ?></p><?php endif; ?>
    </section>
  </aside>'''
t = uno(t, aside, nuevo_aside)

s4 = re.search(r'<section class="caja ck-paso" data-paso="4" hidden>.*?</section>', t, re.S).group(0)
nuevo4 = f'''<section class="caja ck-paso" data-paso="4" hidden>
      <span class="ck-pn">Paso 4 de 4</span><h2>Revisa y paga</h2><p class="m">Confirma que todo esté bien antes de pagar.</p>
      <div id="ck-rev"></div>
      <div class="ck-pagobox">
        <div class="ck-tot"><span>Total a pagar</span><b id="ck-tot4"></b></div>
        <button class="btn block" type="button" id="pagar" hidden>Pagar</button>
        <p class="err" id="err" aria-live="polite"></p>
        <p class="ck-seg"><b>Así pagas:</b> te llevamos a Wompi, la plataforma de pagos de Bancolombia. Allí pones los datos de tu tarjeta o eliges PSE, Nequi o botón Bancolombia. Nosotros no guardamos los datos de tu tarjeta.</p>
        <?= medios_pago_html() ?>
        {terms}
      </div>
      <div class="ck-nav"><button type="button" class="btn ghost" data-atras>Atrás</button></div>
    </section>'''
t = uno(t, s4, nuevo4)

# el total grande del paso 4 sigue al del resumen
t = uno(t, '$("#ck-bt-total").textContent = t;', '$("#ck-bt-total").textContent = t; const t4 = $("#ck-tot4"); if (t4) t4.textContent = t;')
p.write_text(t, encoding="utf-8")

# ── estilos ──
CSS = r'''
/* ===== v5b: pago ordenado y confiable ===== */
body:has(#checkout) .nv-buscar{display:none}
body:has(#checkout) .nv-wa{margin-left:auto}
.ck-seguro{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0;background:var(--panel);border-radius:16px;box-shadow:var(--sombra,0 6px 24px rgba(10,42,46,.08));overflow:hidden}
.ck-seguro>div{display:flex;align-items:flex-start;gap:12px;padding:16px 18px}
.ck-seguro>div+div{border-left:1px solid var(--line)}
.ck-seguro svg{width:26px;height:26px;flex:none;fill:none;stroke:var(--accent);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;margin-top:2px}
.ck-seguro span{display:flex;flex-direction:column;gap:2px;min-width:0;line-height:1.3}
.ck-seguro b{font-size:15px}
.ck-seguro small{color:var(--muted);font-size:13px}
@media (max-width:760px){.ck-seguro{grid-template-columns:1fr}.ck-seguro>div+div{border-left:0;border-top:1px solid var(--line)}.ck-seguro>div{padding:11px 16px;align-items:center}.ck-seguro small{display:none}.ck-seguro>div:nth-child(3){display:none}.ck-seguro svg{margin-top:0;width:22px;height:22px}}
.ck-pn{font-size:12px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--accent)}
.ck-pn+h2{margin-top:-10px}
.ck-h{color:var(--muted);font-size:12.5px;font-weight:500}
.ck-h3{font:800 16px/1.2 var(--f);margin:6px 0 0;padding-top:16px;border-top:1px solid var(--line)}
.ck-op{border:1.5px dashed var(--line);border-radius:12px;padding:0 14px}
.ck-op{box-shadow:none}
.ck-op summary{display:block;cursor:pointer;padding:13px 0;font-weight:700;font-size:14.5px;color:var(--accent);list-style:none}
.ck-op summary::after{content:none}
.ck-op summary::-webkit-details-marker{display:none}
.ck-op summary::before{content:"+";display:inline-grid;place-items:center;width:22px;height:22px;margin-right:8px;border-radius:50%;background:var(--accent-soft);font-weight:800}
.ck-op[open] summary::before{content:"−"}
.ck-op summary em{color:var(--muted);font-style:normal;font-weight:500}
.ck-op .campos{padding-bottom:14px}
.ck-pagobox{border:1.5px solid var(--accent);background:color-mix(in srgb,var(--accent-soft) 45%,var(--panel));border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:12px}
.ck-tot{display:flex;justify-content:space-between;align-items:baseline;gap:10px}
.ck-tot span{font-weight:700}
.ck-tot b{font-size:28px;font-family:var(--f-display,var(--f))}
#pagar::before{content:"";width:18px;height:18px;margin-right:2px;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='5' y='10' width='14' height='10' rx='2'/%3E%3Cpath d='M8 10V7a4 4 0 0 1 8 0v3'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Crect x='5' y='10' width='14' height='10' rx='2'/%3E%3Cpath d='M8 10V7a4 4 0 0 1 8 0v3'/%3E%3C/svg%3E") center/contain no-repeat}
.ck-pagobox #pagar{padding:16px 18px;font-size:18px}
.ck-seg{margin:0;font-size:13.5px;color:var(--muted);line-height:1.5}
.ck-seg b{color:var(--ink)}
.ck-pagobox .m{font-size:12.5px!important;margin:0}
.ck-inc{list-style:none;margin:6px 0 0;padding:14px 0 0;border-top:1px solid var(--line);display:flex;flex-direction:column;gap:8px;font-size:13.5px;color:var(--muted)}
.ck-inc li{display:flex;gap:9px;align-items:flex-start}
.ck-inc li::before{content:"✓";color:var(--ok);font-weight:800;flex:none}
.ck-inc a{color:var(--muted)}
.ck-vend{margin:4px 0 0;font-size:12.5px;color:var(--muted)}
'''
c = R / "purofiltro-estilo.css"
c.write_text(c.read_text(encoding="utf-8").rstrip("\n") + "\n" + CSS, encoding="utf-8")
print("patch25e OK")
