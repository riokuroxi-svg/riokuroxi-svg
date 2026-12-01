#!/usr/bin/env python3
"""Anima la portada existente con pétalos, sin cambiar su ilustración."""
from pathlib import Path
import io
import math
import random
import cairosvg
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
png = cairosvg.svg2png(url=str(ROOT / 'assets/portada.svg'), output_width=1000)
base = Image.open(io.BytesIO(png)).convert('RGBA')
rng = random.Random(19)
petalos = [(rng.randrange(base.width), rng.randrange(base.height), rng.randrange(3, 8), rng.randrange(3)) for _ in range(22)]
cuadros = []
for i in range(36):
    frame = base.copy()
    layer = Image.new('RGBA', base.size)
    draw = ImageDraw.Draw(layer)
    for x, y, r, fase in petalos:
        # Recorrido periódico: el primer y el último cuadro encajan en el bucle.
        angulo = 2 * math.pi * (i / 36 + fase / 3)
        px = x + 9 * math.sin(angulo)
        py = y + 9 * math.cos(angulo)
        draw.ellipse((px-r, py-r*.6, px+r, py+r*.6), fill=(255, 183, 210, 115))
    frame = Image.alpha_composite(frame, layer).convert('RGB')
    cuadros.append(frame.quantize(colors=128, method=Image.Quantize.FASTOCTREE))
cuadros[0].save(ROOT / 'assets/portada-animada.gif', save_all=True, append_images=cuadros[1:], duration=100, loop=0, optimize=True, disposal=2)
