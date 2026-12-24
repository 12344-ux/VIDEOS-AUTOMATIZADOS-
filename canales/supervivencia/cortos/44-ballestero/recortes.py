#!/usr/bin/env python3
"""
Los retoques de las planchas de Ballestero que FLUX no dejó bien a la primera. Con el python de FastSD (lleva OpenCV):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/44-ballestero/recortes.py nino espera ola abrazo      # antes de ampliar
  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/44-ballestero/recortes.py abismo                       # da el .jpg ya ampliado

abismo: el fondo del mar sin el barco, para la ficha del secreto. Con el pecio detrás se leía «su barco» en el segundo 7, antes de la pregunta. Sale de la misma plancha
  (el agua de arriba, estirada, y la arena de abajo), así que en la revelación es el mismo sitio, ya con el barco.
nino:   las letras inventadas del casco y algo que parecía un dron, en 1977.
espera: otras letras en el casco, y la cara de él, de perfil, en sombra.
ola y abrazo: el velero y las manos quedaban detrás del subtítulo: la escena entera, 150 y 105 px más arriba, y el primer plano, estirado.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoques import Planchas, a_contraluz, borra, sube   # noqa: E402

P = Planchas(__file__)


def nino():
    P.guarda('nino', borra(P.cruda('nino'), [(157, 528, 209, 551), (283, 544, 296, 557), (436, 263, 486, 281)]))


def ola():
    P.guarda('ola', sube(P.cruda('ola'), 150, 990))


def abrazo():
    P.guarda('abrazo', sube(P.cruda('abrazo'), 105, 1000))


def espera():
    im = borra(P.cruda('espera'), [(315, 996, 357, 1014)])
    P.guarda('espera', a_contraluz(im, [(349, 777), (366, 774), (369, 790), (367, 812), (352, 808), (346, 797)]))


def abismo():
    im = cv2.imread(P.dir + 'pecio.png').astype(np.float32)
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
    cv2.imwrite(P.dir + 'abismo.jpg', np.clip(out + r, 0, 255).round().astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


if __name__ == '__main__':
    P.lanza(globals())
