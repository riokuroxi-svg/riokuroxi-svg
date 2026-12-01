#!/usr/bin/env python3
"""Genera una franja animada con actividad pública atribuida a Roxi."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import math
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
USER = 'riokuroxi-svg'
API = 'https://api.github.com'


def pedir(url):
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': USER + '-perfil'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    for intento in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as respuesta:
                return json.load(respuesta)
        except (urllib.error.URLError, TimeoutError) as error:
            if intento == 2:
                raise RuntimeError(f'No se pudo consultar GitHub: {error}') from error
            time.sleep(2 ** intento)


def paginar(url):
    for pagina in range(1, 101):
        separador = '&' if '?' in url else '?'
        datos = pedir(f'{url}{separador}per_page=100&page={pagina}')
        if not isinstance(datos, list):
            raise ValueError('Respuesta inesperada de GitHub')
        yield from datos
        if len(datos) < 100:
            return
    raise RuntimeError('La paginación excedió el límite de seguridad')


def consultar(hoy=None):
    ahora = hoy or datetime.now(timezone.utc)
    if ahora.tzinfo is None:
        raise ValueError('Se necesita una fecha con zona horaria')
    hoy_fecha = ahora.astimezone(timezone.utc).date()
    lunes = hoy_fecha - timedelta(days=hoy_fecha.weekday())
    inicio = lunes - timedelta(weeks=11)
    repos = [r for r in paginar(f'{API}/users/{USER}/repos?type=owner')
             if not r.get('fork') and not r.get('archived') and not r.get('private')]
    semanas = [0] * 12
    for repo in repos:
        nombre = urllib.parse.quote(repo['name'], safe='')
        fecha = inicio.isoformat() + 'T00:00:00Z'
        url = f'{API}/repos/{USER}/{nombre}/commits?since={fecha}'
        for commit in paginar(url):
            if (commit.get('author') or {}).get('login', '').lower() != USER.lower():
                continue
            fecha_iso = commit['commit']['author']['date']
            dia = datetime.fromisoformat(fecha_iso.replace('Z', '+00:00')).date()
            semana = (dia - inicio).days // 7
            if 0 <= semana < 12 and dia <= hoy_fecha:
                semanas[semana] += 1
    return {'semanas': semanas, 'repositorios': len(repos), 'fecha': hoy_fecha.isoformat()}


def fuente(nombre, tam):
    return ImageFont.truetype(str(ROOT / 'tools/fuentes' / nombre), tam)


def dibujar(datos, destino=None):
    destino = destino or ROOT / 'assets/actividad.gif'
    valores = datos['semanas']
    if len(valores) != 12 or any(not isinstance(x, int) or x < 0 for x in valores):
        raise ValueError('Se necesitan doce semanas válidas')
    grande, titulo, regular = fuente('Baloo2.ttf', 46), fuente('Quicksand.ttf', 19), fuente('Nunito.ttf', 18)
    frames = []
    w, h = 1100, 270
    for frame in range(24):
        im = Image.new('RGB', (w, h), '#fff8fb')
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((1, 1, w-2, h-2), 25, fill='#fff9fb', outline='#efd5e2', width=3)
        d.text((42, 25), 'ACTIVIDAD · 12 SEMANAS', font=titulo, fill='#a64e80', stroke_width=0)
        d.text((42, 57), str(sum(valores[-4:])), font=grande, fill='#dc638f')
        d.text((42, 120), 'commits en las últimas 4 semanas', font=regular, fill='#5f5478')
        d.text((42, 151), 'incluye la semana en curso', font=regular, fill='#81738f')
        d.text((42, 216), 'Actualizado UTC · ' + datos['fecha'], font=regular, fill='#81738f')
        d.line((428, 25, 428, 243), fill='#ead9e5', width=2)
        maximo = max(valores) or 1
        for n, valor in enumerate(valores):
            x = 460 + n * 49
            base = 214
            altura = max(5, int(115 * valor / maximo))
            d.rounded_rectangle((x, base-altura, x+28, base), radius=8, fill='#efdce9')
            # La luz recorre las barras; su altura siempre representa el dato real.
            distancia = min((n - frame / 2) % 12, (frame / 2 - n) % 12)
            color = '#ef94b6' if distancia < 1.2 else ('#df6d99' if n == 11 else '#bd97d7')
            d.rounded_rectangle((x, base-altura, x+28, base), radius=8, fill=color)
        d.text((460, 31), f"{datos['repositorios']} repos públicos · ramas principales", font=regular, fill='#5f5478')
        d.text((460, 225), 'más antiguo', font=regular, fill='#81738f')
        d.text((953, 225), 'actual', font=regular, fill='#81738f')
        x = 460 + ((frame * 20) % 570)
        y = 68 + 3 * math.sin(frame * math.pi / 12)
        d.ellipse((x-5, y-5, x+5, y+5), fill='#e36d9b')
        d.ellipse((x-2, y-2, x+2, y+2), fill='#fff8fb')
        frames.append(im.quantize(colors=128, method=Image.Quantize.FASTOCTREE))
    frames[0].save(destino, save_all=True, append_images=frames[1:], duration=120, loop=0, optimize=True, disposal=2)


if __name__ == '__main__':
    datos = consultar()
    dibujar(datos)
    print(json.dumps(datos, ensure_ascii=False))
