import re, sys, pathlib
R = pathlib.Path(sys.argv[1])
def leer(p): return (R/p).read_text(encoding="utf-8")
def esc(p, t): (R/p).write_text(t, encoding="utf-8")

# 1) pedido.php: solo con llaves de Wompi; sin links de pago
t = leer("purofiltro-api/pedido.php")
a = t.index("// Sin llaves de Wompi en config.php")
b = t.index("$c = is_array($b['cliente']")
t = t[:a] + """// El pago es solo por la pasarela, con las llaves de Wompi de config.php. Sin llaves no se crea el pedido.
if (!con_llaves()) fail('El pago en línea no está disponible en este momento. Escríbenos por WhatsApp al ' . cfg()['negocio']['telefono'] . ' y te ayudamos con tu pedido.', 503);

""" + t[b:]
a = t.index("if ($link !== '') {")
b = t.index("$centavos = $total * 100;")
t = t[:a] + t[b:]
assert "$link" not in t and "link_pago" not in t, "quedó referencia a link"
esc("purofiltro-api/pedido.php", t)

# 2) carrito.php: ya no hay modo «link»
t = leer("carrito.php")
n = t.count(", 'pago_link' => !con_llaves()")
assert n == 1, n
t = t.replace(", 'pago_link' => !con_llaves()", "")
esc("carrito.php", t)

# 3) catalogo.php: quitar los links de pago de cada producto
t = leer("purofiltro-api/catalogo.php")
t2, k = re.subn(r"'link_(?:pago|pack|monto)' => (?:'[^']*'|\d+), ?", "", t)
print("catalogo: links quitados", k)
assert "link_" not in t2
esc("purofiltro-api/catalogo.php", t2)

# 4) index.php (catálogo embebido en la portada): quitar linkPago / linkMonto
t = leer("index.php")
t2, k = re.subn(r'linkPago: "[^"]*", linkMonto: \d+, ', "", t)
print("index: links quitados", k)
old = 'const conLink = () => typeof FY_WEB === "undefined" && !!cart && !!cart.p.linkPago && cart.p.linkMonto === cart.p.precio && !cart.pack && cart.qty === 1 && !(cart.entrega === "instalacion" && costoInst(cart.p));'
assert t2.count(old) == 1
t2 = t2.replace(old, "const conLink = () => false;  // el pago es solo por la pasarela con llaves: ya no hay links de pago")
assert "checkout.wompi.co/l/" not in t2
esc("index.php", t2)
