"""
Retoques de las planchas del corto 33, antes de ampliarlas. gancho: FLUX puso a Rógozov la piel morena de la luz cálida; en sus fotos es
muy blanca. Se aclara solo la piel de los brazos y los hombros. ensena: las caras de los dos ayudantes, que existieron, quedan en sombra. techo: a la lámpara le salieron puntos de LED; en 1961, un disco liso.
La plancha tal como salió queda en img/crudas/.

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/33-rogozov/recortes.py
"""
import os
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, '../../../../salidas/supervivencia/cortos/33-rogozov/img')


def abre(nombre):
    """La plancha sin tocar (de img/crudas/, que se llena la primera vez)."""
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    cruda = os.path.join(IMG, 'crudas', nombre + '.png')
    if not os.path.exists(cruda):
        shutil.copy(os.path.join(IMG, nombre + '.png'), cruda)
    return Image.open(cruda).convert('RGB')


def piel(im, zonas, sat=0.60, luz=1.38):
    """Aclara y apaga el color de la piel (tonos entre rojo y amarillo, saturados) dentro de unas zonas."""
    m = Image.new('L', im.size, 0)
    for z in zonas:
        ImageDraw.Draw(m).polygon(z, fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    a = np.asarray(im, np.float32) / 255
    mx, mn = a.max(2), a.min(2)
    s = (mx - mn) / (mx + 1e-6)
    m = m * np.clip((s - 0.30) / 0.22, 0, 1) * (a[..., 0] >= a[..., 2])
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)), np.float32)[..., None] / 255
    gris = a.mean(2, keepdims=True)
    b = np.clip((gris + (a - gris) * sat) * luz * np.array([1.06, 0.99, 0.93]), 0, 1)
    return Image.fromarray((np.clip(a * (1 - m) + b * m, 0, 1) * 255 + 0.5).astype(np.uint8))


def sombra(im, caras, fuerza=0.80):
    """Deja en penumbra unas caras (x, y, medio ancho, medio alto): el mismo encuadre, sin que se reconozca a nadie."""
    a = np.asarray(im, np.float32)
    yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    k = np.zeros(a.shape[:2], np.float32)
    for x, y, rx, ry in caras:
        d = np.sqrt(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)
        k = np.maximum(k, np.clip((1.35 - d) / 0.75, 0, 1))
    k = (k * k * (3 - 2 * k) * fuerza)[..., None]
    borrosa = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), np.float32)
    return Image.fromarray(np.clip((a * (1 - k) + borrosa * k) * (1 - k * 0.92) + 0.5, 0, 255).astype(np.uint8))


def disco(im, x, y, r, radio=30, luz=1.10):
    """Alisa lo que hay dentro de un círculo (la lámpara): una luz pareja, sin puntos ni brazos."""
    a, b = np.asarray(im, np.float32), np.asarray(im.filter(ImageFilter.GaussianBlur(radio)), np.float32)
    yy, xx = np.mgrid[0:im.height, 0:im.width].astype(np.float32)
    k = np.clip((r - np.hypot(xx - x, yy - y)) / 16 + 0.5, 0, 1)[..., None]
    return Image.fromarray(np.clip(a * (1 - k) + (b * luz + 10) * k + 0.5, 0, 255).astype(np.uint8))


def main():
    disco(abre('techo'), 376, 334, 142).save(os.path.join(IMG, 'techo.png'))
    sombra(abre('ensena'), [(234, 512, 56, 84), (562, 512, 60, 86)]).save(os.path.join(IMG, 'ensena.png'))
    im = abre('gancho')
    izq = [(180, 700), (250, 700), (246, 800), (222, 970), (232, 1110), (225, 1280), (40, 1280), (45, 1130), (120, 960), (140, 800)]
    der = [(494, 700), (566, 700), (604, 900), (625, 1080), (672, 1180), (668, 1280), (455, 1280), (478, 1160), (520, 1085), (512, 960), (496, 830)]
    piel(im, [izq, der]).save(os.path.join(IMG, 'gancho.png'))


if __name__ == '__main__':
    main()
