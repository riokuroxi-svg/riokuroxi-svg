#!/usr/bin/env python3
"""Dibuja adornos sakura con fondo transparente para el README."""
from pathlib import Path
import math
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def flor(draw, x, y, r, angulo, color, centro):
    for i in range(5):
        a = angulo + i * math.tau / 5
        px, py = x + math.cos(a)*r*.6, y + math.sin(a)*r*.6
        draw.ellipse((px-r*.45, py-r*.45, px+r*.45, py+r*.45), fill=color)
    draw.ellipse((x-r*.25, y-r*.25, x+r*.25, y+r*.25), fill=centro)


def guardar(frames, destino):
    # Una paleta común conserva el fondo transparente y reduce el tamaño.
    paleta = Image.new('P', (1, 1))
    colores = [(0,0,0), (244,164,191), (231,105,151), (251,220,231),
               (198,159,224), (255,211,130), (255,245,250), (179,101,155)]
    paleta.putpalette([v for rgb in colores for v in rgb] + [0] * (768-len(colores)*3))
    salida = []
    for rgba in frames:
        alpha = rgba.getchannel('A')
        cuantizado = rgba.convert('RGB').quantize(palette=paleta, dither=Image.Dither.NONE)
        # El índice 0 está reservado al fondo, no a los píxeles visibles.
        pix = cuantizado.load()
        máscara = alpha.load()
        for y in range(rgba.height):
            for x in range(rgba.width):
                if máscara[x,y] < 48:
                    pix[x,y] = 0
                elif pix[x,y] == 0:
                    pix[x,y] = 2
        salida.append(cuantizado)
    salida[0].save(destino, save_all=True, append_images=salida[1:],
                   duration=100, loop=0, transparency=0, disposal=2, optimize=False)


def divisor():
    cuadros = []
    for i in range(32):
        im = Image.new('RGBA', (1200, 64), (0,0,0,0))
        d = ImageDraw.Draw(im)
        d.line((80,32,553,32), fill=(244,164,191,255), width=2)
        d.line((647,32,1120,32), fill=(198,159,224,255), width=2)
        flor(d, 600, 32, 19, i*math.tau/160, (231,105,151,255), (255,211,130,255))
        # Dos destellos recorren las líneas en sentidos opuestos.
        for x in (80 + (i * 15) % 470, 1120 - (i * 15) % 470):
            d.line((x-15,32,x+15,32), fill=(255,245,250,255), width=3)
            d.line((x,26,x,38), fill=(255,245,250,255), width=2)
        for j in range(6):
            x = 170+j*170 + 9*math.sin(i*math.tau/32+j)
            y = 17 if j % 2 else 47
            d.ellipse((x-2,y-2,x+2,y+2), fill=(231,105,151,255))
        cuadros.append(im)
    guardar(cuadros, ROOT / 'assets/divisor-sakura.gif')


def icono():
    cuadros = []
    for i in range(32):
        im = Image.new('RGBA', (48,48), (0,0,0,0))
        d = ImageDraw.Draw(im)
        flor(d, 24, 24, 17, i*math.tau/32, (231,105,151,255), (255,211,130,255))
        x = 24 + math.cos(i*math.tau/32)*22
        y = 24 + math.sin(i*math.tau/32)*22
        d.ellipse((x-2,y-2,x+2,y+2), fill=(198,159,224,255))
        cuadros.append(im)
    guardar(cuadros, ROOT / 'assets/flor-animada.gif')


if __name__ == '__main__':
    divisor()
    icono()
