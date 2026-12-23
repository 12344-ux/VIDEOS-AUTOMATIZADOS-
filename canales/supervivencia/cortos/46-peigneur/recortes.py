"""
Retoques de las planchas del corto 46, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/46-peigneur/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/46-peigneur/recortes.py orilla arboles capataz

orilla: pedidos siete hombres, salieron nueve, y la torre derecha: se recorta por los dos lados (quedan siete) y la torre, con su reflejo, se inclina.
arboles: por arriba asomaban las aspas de un helicóptero: fuera.
capataz: las letras que inventó en la matrícula, borradas.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoque import Corto, grano, mezcla, poligono  # noqa: E402

C = Corto('46-peigneur')


def recorta(im, x0, y0, ancho):
    """Un trozo 9:16 que empieza en x0, y0, otra vez a 720 × 1280."""
    alto = ancho * 16 / 9
    M = np.array([[720 / ancho, 0, -x0 * 720 / ancho], [0, 1280 / alto, -y0 * 1280 / alto]], np.float32)
    return cv2.warpAffine(im, M, (720, 1280), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)


def orilla(grados=14):
    f = C.original('orilla').astype(np.float32)
    h, w = f.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X0, X1, BX, BY = 262, 520, 378.0, 733.0
    # El fondo sin la torre: cada renglón, de un lado al otro.
    s = cv2.GaussianBlur(f, (0, 0), 3)
    iz, de = s[:, X0 - 26:X0].mean(1, keepdims=True), s[:, X1:X1 + 26].mean(1, keepdims=True)
    k = np.clip((xx - X0) / (X1 - X0), 0, 1)[..., None]
    fondo = iz * (1 - k) + de * k
    zona = poligono((h, w), [(X0 + 14, 170), (X1 - 14, 170), (X1 - 14, 786), (X0 + 14, 786)], 5)[..., None]
    paso = f / np.maximum(fondo, 4)                                         # lo que la torre deja pasar: 1 donde no hay nada
    paso = 1 + np.sign(paso - 1) * np.maximum(np.abs(paso - 1) - 0.07, 0) * 1.08 * zona     # sin el grano del cielo, que se sumaría al nuevo
    limpio = mezcla(f, fondo + grano((h, w), 4.2, 42), zona)
    a = np.radians(grados)

    def gira(q, ang):
        c, d = np.cos(ang), np.sin(ang)                                     # de cada píxel nuevo, de dónde viene
        dx, dy = xx - BX, yy - BY
        return cv2.remap(q, BX + dx * c + dy * d, BY - dx * d + dy * c, cv2.INTER_CUBIC, borderValue=(1, 1, 1))
    arriba, abajo = gira(paso, a), gira(paso, -a)                            # el reflejo, al revés
    n = np.clip((yy - BY - 3) / 3, 0, 1)[..., None]
    p = arriba * (1 - n) + (1 + (abajo - 1) * 0.8) * n
    suelo = poligono((h, w), [(0, 792), (w, 792), (w, h), (0, h)], 3)[..., None]      # los hombres y la hierba, como estaban
    r = mezcla(limpio * np.clip(p, 0, 1.6), f, suelo)
    C.guarda('orilla', recorta(r, 121, 194, 485))


def arboles():
    C.guarda('arboles', recorta(C.original('arboles').astype(np.float32), 22, 78, 676))


def capataz():
    f = C.original('capataz').astype(np.float32)
    h, w = f.shape[:2]
    m = poligono((h, w), [(334, 841), (390, 841), (390, 864), (334, 864)], 1.4)[..., None]
    liso = cv2.GaussianBlur(cv2.dilate(f, np.ones((9, 9))), (0, 0), 7)
    liso = liso.mean(2, keepdims=True) * np.array([0.74, 0.82, 0.86], np.float32)
    C.guarda('capataz', mezcla(f, liso + grano((h, w), 6, 9), m))


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n, 'retocada')
