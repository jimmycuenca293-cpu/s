"""Ilustraciones de ambiente de la tienda LG (hasta que el dueño mande sus fotos reales con los mismos nombres:
portada, asesoria, aviso, entrega, cambio en lg/fotos/*.jpg). Se dibujan con Pillow a partir de las fotos de producto."""
import pathlib
from PIL import Image, ImageChops, ImageDraw, ImageFilter

AQUI = pathlib.Path(__file__).resolve().parent
PROD = AQUI.parent / "sitios" / "lg" / "img"
W, H = 1100, 733
ROJO, ROJO_D, ROSA, ROSA_L, TINTA, GRIS = (165, 0, 52), (122, 0, 38), (251, 232, 238), (253, 244, 247), (29, 26, 28), (118, 108, 113)


def prod(nombre, alto):
    im = Image.open(PROD / f"{nombre}.webp").convert("RGB")
    k = alto / im.height
    return im.resize((round(im.width * k), alto), Image.LANCZOS)


def degradado(c1, c2, w=W, h=H):
    g = Image.new("RGB", (w, h), c1)
    px = g.load()
    for y in range(h):
        for x in range(w):
            t = (x / w * .55 + y / h * .45)
            px[x, y] = tuple(round(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return g


def pegar_mult(base, im, xy):
    """Pega un producto de fondo blanco sobre un fondo claro sin que se note la caja blanca."""
    reg = base.crop((xy[0], xy[1], xy[0] + im.width, xy[1] + im.height))
    base.paste(ImageChops.multiply(reg, im), xy)


def sombra(base, caja, radio=28, opac=70):
    s = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle(caja, radio, fill=(60, 0, 20, opac))
    s = s.filter(ImageFilter.GaussianBlur(18))
    base.paste(s, (0, 0), s)


def gotas(d, pts, col=(255, 255, 255, 120)):
    for x, y, r in pts:
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def portada():
    im = degradado(ROSA_L, (246, 214, 224)).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((120, 80, 1000, 960), fill=(255, 255, 255, 200))
    d.ellipse((260, 190, 860, 790), fill=(251, 232, 238, 255))
    gotas(d, [(150, 160, 18), (980, 140, 26), (900, 560, 14), (210, 520, 22), (1010, 360, 12)], (165, 0, 52, 70))
    im = im.convert("RGB")
    a = prod("lg-1000-o", 560)
    pegar_mult(im, a, (210, 120))
    b = prod("lg-700-o", 470)
    pegar_mult(im, b, (560, 200))
    return im


def telefono(base, x, y, w, h):
    sombra(base, (x, y, x + w, y + h), 46, 90)
    d = ImageDraw.Draw(base, "RGBA")
    d.rounded_rectangle((x, y, x + w, y + h), 46, fill=TINTA)
    d.rounded_rectangle((x + 14, y + 14, x + w - 14, y + h - 14), 34, fill=(250, 246, 247))
    d.rounded_rectangle((x + w // 2 - 40, y + 22, x + w // 2 + 40, y + 34), 6, fill=TINTA)
    return d


def asesoria():
    im = degradado((252, 246, 248), (244, 222, 230))
    d = ImageDraw.Draw(im, "RGBA")
    gotas(d, [(120, 120, 20), (990, 600, 28), (880, 120, 14)], (165, 0, 52, 55))
    x, y, w, h = 360, 40, 380, 650
    d = telefono(im, x, y, w, h)
    d.rounded_rectangle((x + 14, y + 14, x + w - 14, y + 120), 34, fill=(18, 140, 74))
    d.ellipse((x + 40, y + 42, x + 96, y + 98), fill=(255, 255, 255, 230))
    d.rounded_rectangle((x + 114, y + 52, x + 270, y + 66), 7, fill=(255, 255, 255, 235))
    d.rounded_rectangle((x + 114, y + 76, x + 214, y + 88), 6, fill=(255, 255, 255, 170))
    d.rounded_rectangle((x + 40, y + 150, x + 250, y + 222), 26, fill=(255, 255, 255), outline=(234, 221, 225), width=2)
    d.rounded_rectangle((x + 62, y + 172, x + 200, y + 184), 6, fill=(205, 192, 198))
    d.rounded_rectangle((x + 62, y + 194, x + 160, y + 204), 5, fill=(220, 208, 214))
    d.rounded_rectangle((x + 130, y + 250, x + 340, y + 332), 26, fill=(220, 248, 198))
    d.rounded_rectangle((x + 152, y + 274, x + 316, y + 286), 6, fill=(120, 170, 100))
    d.rounded_rectangle((x + 152, y + 298, x + 262, y + 308), 5, fill=(150, 195, 130))
    d.rounded_rectangle((x + 40, y + 360, x + 300, y + 560), 26, fill=(255, 255, 255), outline=(234, 221, 225), width=2)
    pr = prod("lg-1000-o", 168)
    pegar_mult(im, pr, (x + 60, y + 376))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((x + 200, y + 400, x + 284, y + 412), 6, fill=ROJO)
    d.rounded_rectangle((x + 200, y + 428, x + 270, y + 438), 5, fill=(205, 192, 198))
    d.rounded_rectangle((x + 200, y + 452, x + 250, y + 462), 5, fill=(220, 208, 214))
    d.rounded_rectangle((x + 40, y + 586, x + w - 40, y + 628), 21, fill=(238, 230, 233))
    return im


def aviso():
    im = degradado((250, 244, 246), (240, 214, 223))
    d = ImageDraw.Draw(im, "RGBA")
    sombra(im, (250, 90, 850, 650), 40, 80)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((250, 90, 850, 650), 40, fill=(52, 46, 49))
    d.rounded_rectangle((290, 130, 810, 330), 24, fill=(22, 19, 21))
    d.rounded_rectangle((330, 170, 470, 186), 8, fill=(150, 140, 145))
    d.rounded_rectangle((330, 206, 430, 220), 7, fill=(110, 102, 106))
    for i, cx in enumerate((640, 700, 760)):
        d.ellipse((cx - 14, 200 - 0, cx + 14, 228), fill=(80, 74, 77))
    luz = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(luz).ellipse((560, 150, 640, 230), fill=(255, 40, 80, 255))
    halo = luz.filter(ImageFilter.GaussianBlur(26))
    im.paste(halo, (0, 0), halo)
    im.paste(luz, (0, 0), luz)
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((579, 169, 621, 211), fill=(255, 120, 150, 255))
    d.rounded_rectangle((420, 400, 680, 440), 14, fill=(30, 26, 28))
    d.rounded_rectangle((470, 470, 630, 590), 18, fill=(30, 26, 28))
    d.rounded_rectangle((480, 480, 620, 580), 14, fill=(70, 64, 67))
    gotas(d, [(130, 140, 22), (960, 560, 30), (900, 150, 14)], (165, 0, 52, 55))
    return im


def entrega():
    im = degradado((251, 246, 248), (244, 221, 229))
    d = ImageDraw.Draw(im, "RGBA")
    gotas(d, [(110, 130, 22), (990, 140, 18), (930, 610, 28)], (165, 0, 52, 55))
    sombra(im, (230, 300, 830, 660), 18, 80)
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(230, 300), (830, 300), (770, 220), (290, 220)], fill=(214, 168, 112))
    d.rectangle((230, 300, 830, 660), fill=(196, 148, 92))
    d.rectangle((500, 300, 560, 660), fill=(236, 214, 170))
    d.rectangle((500, 220, 560, 300), fill=(236, 214, 170))
    d.polygon([(230, 300), (290, 220), (230, 300)], fill=(196, 148, 92))
    d.rounded_rectangle((600, 420, 790, 520), 10, fill=(255, 255, 255))
    d.rounded_rectangle((620, 440, 740, 452), 6, fill=ROJO)
    d.rounded_rectangle((620, 466, 700, 476), 5, fill=(205, 192, 198))
    d.rounded_rectangle((620, 490, 760, 500), 5, fill=(220, 208, 214))
    pr = prod("lg-1000-o", 300)
    pegar_mult(im, pr, (270, 330))
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((840, 90, 960, 210), fill=ROJO)
    d.polygon([(870, 190), (930, 190), (900, 250)], fill=ROJO)
    d.ellipse((880, 130, 920, 170), fill=(255, 255, 255))
    return im


def cambio():
    im = degradado((251, 246, 248), (242, 218, 226))
    d = ImageDraw.Draw(im, "RGBA")
    sombra(im, (150, 70, 950, 660), 36, 60)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((150, 70, 950, 660), 36, fill=(246, 244, 245))
    d.rounded_rectangle((200, 120, 900, 620), 24, fill=(232, 228, 230))
    d.rounded_rectangle((330, 150, 770, 590), 70, fill=(214, 208, 211))
    pr = prod("lg-1000-o", 440)
    pegar_mult(im, pr, (470, 175))
    d = ImageDraw.Draw(im, "RGBA")
    box = (370, 230, 730, 590)
    d.arc(box, 200, 330, fill=ROJO, width=14)
    d.polygon([(700, 318), (748, 330), (708, 366)], fill=ROJO)
    gotas(d, [(120, 120, 22), (990, 640, 26), (960, 130, 14)], (165, 0, 52, 55))
    return im


def hacer(destino=None):
    destino = pathlib.Path(destino or AQUI / "fotos")
    destino.mkdir(exist_ok=True)
    for nombre, fn in (("portada", portada), ("asesoria", asesoria), ("aviso", aviso), ("entrega", entrega), ("cambio", cambio)):
        f = destino / f"{nombre}.jpg"
        if not f.exists():
            fn().save(f, "JPEG", quality=90)
    return destino


if __name__ == "__main__":
    print(hacer())
