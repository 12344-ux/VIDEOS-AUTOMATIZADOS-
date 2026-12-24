#!/usr/bin/env python3
"""
Los retoques de las planchas de Ballestero que FLUX no dejó bien a la primera. Con el python de FastSD (lleva OpenCV):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/44-ballestero/recortes.py abismo

abismo: el fondo del mar sin el barco, para la ficha del secreto. Con el pecio detrás se leía «su barco» en el segundo 7, antes de la pregunta. Sale de la misma plancha
  (el agua de arriba, estirada, y la arena de abajo), así que en la revelación es el mismo sitio, ya con el barco.
nino:   las letras inventadas del casco y algo que parecía un dron, en 1977.
espera: otras letras en el casco, y la cara de él, de perfil, en sombra.
ola y abrazo: el velero y las manos quedaban detrás del subtítulo: la escena entera, 150 y 105 px más arriba, y el primer plano, estirado.
"""
import os
import shutil
import sys

import cv2
import numpy as np

I = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../salidas/supervivencia/cortos/44-ballestero/img/')


def cruda(n):
    """La plancha tal como salió de FLUX (se guarda la primera vez, para poder repetir el retoque)."""
    os.makedirs(I + 'crudas', exist_ok=True)
    if not os.path.exists(I + f'crudas/{n}.png'):
        shutil.copy2(I + f'{n}.png', I + f'crudas/{n}.png')
    return cv2.imread(I + f'crudas/{n}.png')


def guarda(n, im):
    cv2.imwrite(I + f'{n}.png', np.clip(im, 0, 255).round().astype(np.uint8))
    for s in ('_1920.png', '.jpg'):   # la ampliación vieja, si la hay
        if os.path.exists(I + n + s):
            os.remove(I + n + s)


def borra(im, zonas, grano=3.0, radio=5):
    """Lo que hay dentro de cada rectángulo, por lo que lo rodea, con el grano de la foto."""
    m = np.zeros(im.shape[:2], np.uint8)
    for x0, y0, x1, y1 in zonas:
        cv2.rectangle(m, (x0, y0), (x1, y1), 255, -1)
    base = cv2.GaussianBlur(im, (0, 0), 1.6)                       # sin el grano, para que el relleno no lo estire en rayas
    lim = cv2.inpaint(np.where(m[:, :, None] > 0, im, base), m, radio, cv2.INPAINT_TELEA).astype(np.float32)
    r = cv2.GaussianBlur(np.random.default_rng(44).normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 0.8)[:, :, None]   # gris, como el de la foto
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 0.8)[:, :, None]
    return im * (1 - a) + (lim + r / r.std() * grano) * a


def nino():
    guarda('nino', borra(cruda('nino'), [(157, 528, 209, 551), (283, 544, 296, 557), (436, 263, 486, 281)]))


def sube(im, cuanto, suelo):
    """La escena, cuanto px más arriba; por debajo de la fila suelo (de la plancha), el primer plano se estira hasta el borde."""
    H, W = im.shape[:2]
    y = np.arange(H, dtype=np.float32)
    y1 = suelo - cuanto
    v = np.where(y < y1, y + cuanto, suelo + (y - y1) * (H - 1 - suelo) / (H - 1 - y1))
    v = cv2.GaussianBlur(np.pad(v, 40, mode='reflect', reflect_type='odd')[:, None].astype(np.float32), (1, 0), sigmaX=0.1, sigmaY=14)[40:-40, 0]   # sin escalón donde empieza a estirarse
    return cv2.remap(im, np.tile(np.arange(W, dtype=np.float32), (H, 1)), np.tile(v[:, None], (1, W)), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def ola():
    guarda('ola', sube(cruda('ola'), 150, 990))


def abrazo():
    guarda('abrazo', sube(cruda('abrazo'), 105, 1000))


def a_contraluz(im, contorno, queda=0.3, borde=1.6):
    """Lo de dentro del contorno, casi en silueta (una cara que FLUX dibujó de perfil: en el canal no se ven)."""
    m = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(m, [np.array(contorno, np.int32)], 1.0)
    m = cv2.GaussianBlur(m, (0, 0), borde)[:, :, None]
    return im * (1 - m * (1 - queda))


def espera():
    im = borra(cruda('espera'), [(315, 996, 357, 1014)])
    guarda('espera', a_contraluz(im, [(349, 777), (366, 774), (369, 790), (367, 812), (352, 808), (346, 797)]))


def abismo():
    im = cv2.imread(I + 'pecio.png').astype(np.float32)
    agua = cv2.resize(cv2.GaussianBlur(im[0:360], (0, 0), 1.2), (1080, 1500), interpolation=cv2.INTER_CUBIC)
    arena = cv2.resize(im[1130:1280], (1080, 620), interpolation=cv2.INTER_CUBIC)
    arena = np.maximum(arena, cv2.flip(arena, 1))               # el lado oscuro de la sombra del casco, fuera
    out = np.zeros((1920, 1080, 3), np.float32)
    out[:1500] = agua
    y = np.arange(1920, dtype=np.float32)[:, None, None]
    u = np.clip((y - 1330) / 150, 0, 1)
    u = u * u * (3 - 2 * u)
    suelo = np.zeros_like(out)
    suelo[1300:] = arena
    luz = np.clip(1.15 - np.abs(np.arange(1080, dtype=np.float32) - 540) / 900, 0.4, 1)[None, :, None]
    out = np.where(y < 1500, out, 0) * (1 - u) + suelo * u * luz * np.clip((y - 1300) / 240, 0, 1)
    r = np.random.default_rng(44).normal(0, 2.0, (1920, 1080, 1)).astype(np.float32)
    cv2.imwrite(I + 'abismo.jpg', np.clip(out + r, 0, 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


if __name__ == '__main__':
    for x in sys.argv[1:]:
        globals()[x]()
        print(x)
