#!/usr/bin/env python3
"""
Los retoques de las planchas de Mawson. Con el python de FastSD (lleva OpenCV) y antes de ampliar:

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/45-mawson/recortes.py ninnis ninnis_vacia hueco

ninnis:       la cara, dentro de la capucha, en sombra (en el canal no se ven), y la lona verde del trineo, que parecía de ahora, en caqui.
ninnis_vacia: el mismo sitio sin él, sin los perros, sin el trineo y sin la sombra de todos: «Y Ninnis ya no está».
hueco:        la luz naranja, más cerca de la de Ninnis: es el mismo sitio, dos segundos después.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoques import Planchas, grano, mascara   # noqa: E402

P = Planchas(__file__)


def ninnis():
    im = P.cruda('ninnis').astype(np.float32)
    cara = mascara(im.shape, [(291, 541), (297, 531), (311, 527), (325, 531), (332, 542), (332, 553), (325, 561), (313, 566), (300, 561), (292, 551)], 2.6)
    im = im * (1 - cara) + (cv2.GaussianBlur(im, (0, 0), 11) * 0.30 + grano(im.shape, 1.6)) * cara          # la sombra de la capucha, sin facciones
    zona = mascara(im.shape, [(392, 514), (548, 514), (578, 545), (576, 602), (545, 598), (535, 560), (392, 552)], 2.0)[:, :, 0]
    b, g, r = cv2.split(im)
    luz = 0.2 * b + 0.55 * g + 0.25 * r
    verde = np.clip(((np.maximum(b, g) - r) / (luz + 12) - 0.27) / 0.10, 0, 1) * zona                          # la lona; el cielo, menos verde, no entra
    P.guarda('ninnis', im * (1 - verde[:, :, None]) + np.stack([luz * 0.70, luz * 0.88, luz * 1.02], 2) * verde[:, :, None])


def ninnis_vacia():
    im = cv2.imread(P.dir + 'ninnis.png').astype(np.float32)
    H, W = im.shape[:2]
    todo = [(-40, 742), (140, 722), (222, 706), (218, 640), (236, 575), (262, 480), (350, 476), (372, 520), (392, 500), (556, 498), (592, 540), (612, 680), (660, 676), (660, 800), (650, 860), (590, 884), (572, 950), (450, 1000),
            (120, 1004), (-40, 985)]
    m = mascara(im.shape, todo, 0.6)[:, :, 0]
    # La luz de fondo: el borde del hueco, hacia dentro (Laplace, en pequeño y con los lados de la plancha libres)
    k = 8
    chica = cv2.resize(cv2.GaussianBlur(im, (0, 0), 7), (W // k, H // k), interpolation=cv2.INTER_AREA)
    fuera = cv2.resize(cv2.dilate(m, np.ones((9, 9))), (W // k, H // k), interpolation=cv2.INTER_AREA) < 0.02
    base = np.where(fuera[:, :, None], chica, chica[fuera].mean(0))
    for _ in range(6000):
        b = cv2.copyMakeBorder(base, 1, 1, 1, 1, cv2.BORDER_REPLICATE)
        base = np.where(fuera[:, :, None], chica, (b[:-2, 1:-1] + b[2:, 1:-1] + b[1:-1, :-2] + b[1:-1, 2:]) / 4)
    base = cv2.resize(base, (W, H), interpolation=cv2.INTER_CUBIC)
    # Y encima, la textura de la nieve de al lado: lejos, la de la izquierda; en medio y cerca, la del primer plano (sin las patas: por debajo de la fila 1000)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    toma = lambda t, sx, sy: cv2.remap(t, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)   # noqa: E731
    paso = lambda a, b: np.clip((y - a) / (b - a), 0, 1)[:, :, None]                                    # noqa: E731
    fina, gruesa = im - cv2.GaussianBlur(im, (0, 0), 14), im - cv2.GaussianBlur(im, (0, 0), 34)
    u = np.clip((x - 390) / 60, 0, 1)[:, :, None]
    lejos = toma(fina, np.maximum(np.where(x > 214, 428 - x, x), 0), y) * (1 - u) + toma(fina, np.minimum(x - 390, 212), y) * u
    medio = toma(fina, 719 - x * 1.1, 1000 + (y - 600) * 1.35)
    cerca = toma(gruesa, 40 + x / 0.9, 1278 - (1005 - y) / 0.95)
    nieve = base + (lejos * (1 - paso(600, 670)) + medio * paso(600, 670) * 0.75) * (1 - paso(742, 800)) + cerca * paso(742, 800)
    a = cv2.GaussianBlur(m, (0, 0), 5)[:, :, None]
    P.guarda('ninnis_vacia', im * (1 - a) + (nieve + grano(im.shape, 1.5, 45)) * a)


def tono(im, modelo, cuanto):
    """Los colores (no la luz) de im, acercados a los de modelo: media y dispersión en Lab."""
    a, b = (cv2.cvtColor((x / 255).astype(np.float32), cv2.COLOR_BGR2Lab) for x in (im, modelo))
    for c in (1, 2):
        otro = (a[:, :, c] - a[:, :, c].mean()) * (b[:, :, c].std() / a[:, :, c].std()) + b[:, :, c].mean()
        a[:, :, c] += (otro - a[:, :, c]) * cuanto
    return cv2.cvtColor(a, cv2.COLOR_Lab2BGR) * 255


def hueco():
    P.guarda('hueco', tono(P.cruda('hueco'), cv2.imread(P.dir + 'ninnis_vacia.png'), 0.6))


if __name__ == '__main__':
    P.lanza(globals())
