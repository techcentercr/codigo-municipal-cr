#!/usr/bin/env python3
"""Iconos PNG para la PWA (bandera de Costa Rica). Salida en scripts/pwa/."""
import os
from PIL import Image, ImageDraw

AZUL = (0, 43, 127, 255)
BLANCO = (255, 255, 255, 255)
ROJO = (206, 17, 38, 255)
OUT = '/home/z/my-project/scripts/pwa'
os.makedirs(OUT, exist_ok=True)

def bandera(size):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # franjas según el favicon SVG: azul, blanco, rojo (doble), blanco, azul
    limite = size / 6
    d.rectangle([0, 0, size, limite], fill=AZUL)
    d.rectangle([0, limite, size, 2 * limite], fill=BLANCO)
    d.rectangle([0, 2 * limite, size, 4 * limite], fill=ROJO)
    d.rectangle([0, 4 * limite, size, 5 * limite], fill=BLANCO)
    d.rectangle([0, 5 * limite, size, size], fill=AZUL)
    return im

def con_esquinas_redondeadas(im, radio):
    mascara = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(mascara)
    d.rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=radio, fill=255)
    salida = Image.new('RGBA', im.size, (0, 0, 0, 0))
    salida.paste(im, (0, 0), mascara)
    return salida

i512 = bandera(512)
i512_red = con_esquinas_redondeadas(i512, 88)
i192 = con_esquinas_redondeadas(bandera(192), 34)
i512_red.save(os.path.join(OUT, 'icon-512.png'))
i192.save(os.path.join(OUT, 'icon-192.png'))
i512.save(os.path.join(OUT, 'icon-maskable-512.png'))  # full bleed, sin transparencia
i512.resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, 'apple-touch-icon.png'))
for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    print(f, os.path.getsize(p), 'bytes')
