# -*- coding: utf-8 -*-
"""Nitidez de las fotos de un sitio ya generado: contraste y color suaves, enfoque en dos escalas y, en las fotos pequeñas, un agrandado suave (sin IA: la IA deforma el texto impreso)."""
import pathlib
from PIL import Image, ImageEnhance, ImageFilter


def realce(im):
    im = ImageEnhance.Contrast(im).enhance(1.04); im = ImageEnhance.Color(im).enhance(1.04)
    a = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=2))
    return a.filter(ImageFilter.UnsharpMask(radius=0.6, percent=35, threshold=1))


def afilar_dir(D):
    D = pathlib.Path(D); n = 0
    for f in sorted(D.rglob("*.webp")):
        if f.name.endswith("-w640.webp"): continue
        im = Image.open(f); alpha = im.getchannel("A") if im.mode == "RGBA" else None
        w, h = im.size; rgb = im.convert("RGB")
        if max(w, h) < 900:
            k = min(1200 / max(w, h), 1.6); w2, h2 = round(w * k), round(h * k); rgb = rgb.resize((w2, h2), Image.LANCZOS)
            if alpha is not None: alpha = alpha.resize((w2, h2), Image.LANCZOS)
        out = realce(rgb)
        if alpha is not None: out = out.convert("RGBA"); out.putalpha(alpha)
        out.save(f, "WEBP", quality=88, method=6)
        sp = f.with_name(f.stem + "-w640.webp")
        if sp.exists():
            k = 640 / max(out.size)
            sz = (max(1, round(out.width * k)), max(1, round(out.height * k)))
            sm = out.convert("RGB").resize(sz, Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.8, percent=40, threshold=2))
            if out.mode == "RGBA": sm = sm.convert("RGBA"); sm.putalpha(out.getchannel("A").resize(sz, Image.LANCZOS))
            sm.save(sp, "WEBP", quality=86, method=6)
        n += 1
    return n
