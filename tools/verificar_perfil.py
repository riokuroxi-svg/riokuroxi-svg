#!/usr/bin/env python3
"""Comprueba las imágenes locales del perfil y la sintaxis de sus SVG."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

raiz = Path(__file__).resolve().parent.parent
readme = (raiz / "README.md").read_text(encoding="utf-8")
errores = []
for ruta in re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', readme):
    destino = (raiz / ruta).resolve()
    if not destino.is_relative_to(raiz) or not destino.is_file():
        errores.append(f"Imagen inexistente o fuera del repositorio: {ruta}")
for ruta in (raiz / "assets").rglob("*.svg"):
    try:
        raiz_svg = ET.parse(ruta).getroot()
        for elemento in raiz_svg.iter():
            if elemento.tag.rsplit("}", 1)[-1] == "image":
                for clave, valor in elemento.attrib.items():
                    if clave.rsplit("}", 1)[-1] == "href" and not valor.startswith("data:"):
                        errores.append(f"Imagen SVG no incrustada: {ruta.relative_to(raiz)}")
    except ET.ParseError as error:
        errores.append(f"SVG inválido {ruta.relative_to(raiz)}: {error}")
if errores:
    print("\n".join(errores), file=sys.stderr)
    sys.exit(1)
print("Imágenes del README y SVG verificados.")
