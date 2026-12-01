#!/usr/bin/env python3
"""Anima las ilustraciones del perfil con pétalos y luces dibujados localmente."""
from pathlib import Path
import io
import math
import random
import cairosvg
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def petalo(draw, x, y, r, color, angulo):
    """Un pétalo ovalado e inclinado, con un punto de luz."""
    dx, dy = math.cos(angulo) * r, math.sin(angulo) * r
    nx, ny = -dy * .42, dx * .42
    draw.polygon([(x-dx, y-dy), (x+nx, y+ny), (x+dx, y+dy), (x-nx, y-ny)], fill=color)
    draw.ellipse((x-r*.22, y-r*.22, x+r*.22, y+r*.22), fill=(255, 232, 243, 220))


def animar(base, destino, semilla, cuantos, velocidad, brillo=False):
    rng = random.Random(semilla)
    ancho, alto = base.size
    # Una o dos vueltas exactas por ciclo aseguran un bucle continuo.
    piezas = [(rng.randrange(ancho), rng.randrange(alto), rng.randrange(5, 13),
               rng.choice((1, 1, 2)), rng.random() * 2 * math.pi) for _ in range(cuantos)]
    frames = []
    paleta = base.convert("RGB").quantize(colors=192, method=Image.Quantize.MEDIANCUT)
    total = 40
    for i in range(total):
        imagen = base.copy()
        capa = Image.new('RGBA', base.size)
        d = ImageDraw.Draw(capa)
        for x, y, radio, vueltas, fase in piezas:
            progreso = i / total
            px = (x + 30 * math.sin(2 * math.pi * progreso + fase)) % ancho
            py = (y + vueltas * alto * progreso) % alto
            intensidad = 180 if x < ancho * .58 else 220
            petalo(d, px, py, radio, (247, 124, 175, intensidad), fase + 2 * math.pi * progreso)
        if brillo:
            for j in range(8):
                x = 60 + ((j * 137 + i * 7) % (ancho - 120))
                y = 35 + ((j * 73) % (alto - 70))
                luz = int(130 + 90 * (1 + math.sin(i * math.pi / 10 + j)) / 2)
                d.line((x-4, y, x+4, y), fill=(255, 226, 246, luz), width=2)
                d.line((x, y-4, x, y+4), fill=(255, 226, 246, luz), width=2)
        cuadro = Image.alpha_composite(imagen, capa).convert('RGB')
        frames.append(cuadro.quantize(palette=paleta, dither=Image.Dither.NONE))
    frames[0].save(destino, save_all=True, append_images=frames[1:], duration=velocidad,
                   loop=0, optimize=True, disposal=1)


def main():
    png = cairosvg.svg2png(url=str(ROOT / 'assets/portada.svg'), output_width=900)
    hero = Image.open(io.BytesIO(png)).convert('RGBA')
    animar(hero, ROOT / 'assets/portada-animada.gif', 19, 28, 100, brillo=True)
    escena = Image.open(ROOT / 'assets/anime/banda-escritorio.jpg').convert('RGBA')
    escena.thumbnail((850, 400), Image.Resampling.LANCZOS)
    animar(escena, ROOT / 'assets/anime/noche-animada.gif', 27, 30, 100, brillo=True)


if __name__ == '__main__':
    main()
