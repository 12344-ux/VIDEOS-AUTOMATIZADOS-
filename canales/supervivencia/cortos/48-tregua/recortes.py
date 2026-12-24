"""
Retoques de las planchas del corto 48, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/48-tregua/img/crudas/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/48-tregua/recortes.py gancho sale

gancho: sin la luna llena, que quedaba justo detrás del título (y esa noche había media).
sale: una figurita lejana le salía de la gorra, como un adorno.
cruces: dos llevaban un gorro en la mano y otro puesto, y la madera de la cruz se transparentaba en un abrigo.
barberia: un brazo sin dueño, a la izquierda del cliente.
balon: el balón salió del tamaño de un coche; se pinta el cielo de detrás y se recorta, para que vuele a su tamaño (escenas/balon.html).
canones_antes: el mismo sitio un segundo antes de la descarga: sin fogonazos y a la luz de la luna.
orden: sin el bolígrafo; el teléfono de teclas se queda fuera en el plano cercano (orden_cerca), que es el que se usa.
fusil: ochenta píxeles más abajo, para que las velas queden por debajo del rótulo de la pregunta.
capitan: sin el humo del cañón, que salía antes de disparar (el de los tiros lo dibuja escenas/tiros.html).
"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoques import Planchas, copia, funde, grano, mascara, quita  # noqa: E402

P = Planchas(__file__)


def ovalo(x, y, a, b, n=48):
    return [(x + a * math.cos(2 * math.pi * i / n), y + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


def gancho():
    P.guarda('gancho', quita(P.cruda('gancho'), ovalo(391, 130, 165, 90), 0, 192, borde=12))


def sale():
    gorra = [(316, 600), (318, 572), (340, 552), (366, 543), (392, 543), (412, 556), (424, 578), (420, 606)]
    P.guarda('sale', quita(P.cruda('sale'), [(332, 474), (398, 474), (400, 541), (386, 541), (366, 541), (345, 546), (332, 552)], 72, 0, ajeno=[gorra]))


def cruces():
    cielo = [[(0, 400), (108, 400), (108, 560), (86, 566), (70, 578), (64, 600), (58, 640), (56, 700), (0, 700)]]
    im = quita(P.cruda('cruces'), [(72, 574), (86, 567), (103, 562), (105, 660), (103, 768), (70, 768), (68, 660), (70, 610)], 34, 6, ajeno=cielo)   # la madera, por detrás del abrigo
    im = funde(im, [(334, 877), (352, 879), (361, 870), (370, 868), (372, 853), (380, 856), (396, 876), (420, 902), (418, 918), (386, 938), (340, 950), (333, 910)], 0, 86)   # el gorro de la mano
    im = funde(im, [(436, 866), (462, 869), (488, 871), (496, 850), (512, 866), (524, 914), (510, 936), (484, 942), (456, 938), (438, 918)], 62, 34)   # el casco de la mano
    P.guarda('cruces', im)


def barberia():
    P.guarda('barberia', copia(P.cruda('barberia'), [(210, 562), (232, 554), (278, 550), (290, 538), (318, 529), (350, 526), (366, 543), (358, 553), (364, 566), (361, 579), (346, 586), (333, 600),
                                                     (324, 618), (300, 626), (285, 640), (240, 646), (210, 640)], 0, -112))


def balon():
    im = P.cruda('balon').astype(np.float32)
    cx, cy, r = 364, 353, 194
    bola = im[cy - r:cy + r, cx - r:cx + r].copy()
    liso, cielo = cv2.GaussianBlur(im, (0, 0), 1.6), im.copy()
    for y in range(cy - r - 8, cy + r + 9):                       # cada fila, de un lado al otro: las nubes van en horizontal
        m = math.sqrt(max(0, (r + 8) ** 2 - (y - cy) ** 2))
        a, b = int(cx - m), int(cx + m) + 1
        if b - a > 2:
            u = (np.arange(a, b) - a)[:, None] / (b - a)
            u = u * u * (3 - 2 * u)
            cielo[y, a:b] = liso[y, a - 14:a].mean(0) * (1 - u) + liso[y, b:b + 14].mean(0) * u
    k = mascara(im.shape, ovalo(cx, cy, r + 5, r + 5), 2.0)
    cielo = im * (1 - k) + (cv2.GaussianBlur(cielo, (0, 0), 2.2) + grano(im.shape, 1.9)) * k
    P.guarda('balon', cielo)
    alfa = mascara((2 * r, 2 * r), ovalo(r, r, r * 0.955, r * 0.955), 1.2) * 255
    cv2.imwrite(P.dir + 'balon_frente.png', np.dstack([bola, alfa]).round().astype(np.uint8))   # suelto: vuela en escenas/balon.html


def canones():
    im = P.cruda('canones').astype(np.float32)
    gris = (im * (0.11, 0.59, 0.30)).sum(2, keepdims=True) * np.array([1.02, 0.78, 0.60])     # a la luz de la luna: el naranja del fuego se va de todo
    lado = cv2.GaussianBlur(gris, (0, 0), 6)[:, 4:60].mean(1)                 # el cielo de la izquierda, fila a fila, donde no llega el fuego
    cielo = np.repeat(cv2.GaussianBlur(lado[:, None], (0, 0), 14), im.shape[1], 1) + grano(im.shape, 2.6)
    k = mascara(im.shape, [(90, 200), (720, 200), (720, 776), (606, 776), (520, 738), (498, 792), (420, 756), (402, 794), (330, 780), (90, 800)], 22)
    P.guarda('canones_antes', (gris * (1 - k) + cielo * k) * 1.2)


def orden():
    P.guarda('orden', copia(P.cruda('orden'), [(186, 838), (226, 838), (262, 950), (300, 1090), (302, 1146), (262, 1146), (232, 1070), (200, 960), (186, 890)], 104, 1, 3))


def fusil():
    im = P.cruda('fusil')
    P.guarda('fusil', cv2.copyMakeBorder(im, 80, 0, 0, 0, cv2.BORDER_REFLECT_101)[:im.shape[0]])


def capitan():
    P.guarda('capitan', funde(P.cruda('capitan'), [(371, 201), (364, 199), (330, 190), (322, 110), (350, 62), (430, 50), (456, 80), (446, 170), (412, 198), (379, 199)], 150, 10))


if __name__ == '__main__':
    P.lanza(globals())
