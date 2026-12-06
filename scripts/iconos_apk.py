#!/usr/bin/env python3
"""Genera los iconos del launcher (bandera de Costa Rica estilizada)."""
from PIL import Image, ImageDraw

AZUL = (0, 43, 127, 255)
BLANCO = (255, 255, 255, 255)
ROJO = (206, 17, 38, 255)

def icono(tam):
    img = Image.new('RGBA', (tam, tam), (0, 0, 0, 0))
    r = tam * 0.22  # esquinas redondeadas
    # fondo con bandas horizontales (azul-blanco-rojo-blanco-azul)
    base = Image.new('RGBA', (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    bandas = [AZUL, BLANCO, ROJO, BLANCO, AZUL]
    altura = tam / 5
    for i, c in enumerate(bandas):
        y0 = round(i * altura)
        y1 = round((i + 1) * altura)
        d.rectangle([0, y0, tam, y1], fill=c)
    # máscara redondeada
    m = Image.new('L', (tam, tam), 0)
    dm = ImageDraw.Draw(m)
    dm.rounded_rectangle([0, 0, tam, tam], radius=r, fill=255)
    img.paste(base, (0, 0), m)
    img.save('/home/z/my-project/android-build/app/res/mipmap-%s/ic_launcher.png' % carpeta(tam))

def carpeta(tam):
    return {48: 'mdpi', 72: 'hdpi', 96: 'xhdpi', 144: 'xxhdpi', 192: 'xxxhdpi'}[tam]

import os
os.makedirs('/home/z/my-project/android-build/app/res', exist_ok=True)
for t in (48, 72, 96, 144, 192):
    d = '/home/z/my-project/android-build/app/res/mipmap-' + carpeta(t)
    os.makedirs(d, exist_ok=True)
for t in (48, 72, 96, 144, 192):
    icono(t)
print('iconos OK:', [carpeta(t) for t in (48, 72, 96, 144, 192)])
