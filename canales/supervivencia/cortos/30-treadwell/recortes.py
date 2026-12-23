"""
Retoques de las planchas del corto 30, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/30-treadwell/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/30-treadwell/recortes.py telefono [otra…]

telefono: fuera la antena que le salía por el hombro: parecía el cañón de un rifle, y él iba sin armas.
primer_oso: salió casi rapado y en todas las demás es rubio, con el pelo revuelto: el pelo, de la plancha «juntos» (sentado igual y con la misma luz).
"""
import os
import shutil
import sys

import cv2
import numpy as np

SAL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../salidas/supervivencia/cortos/30-treadwell'))
IMG, FLUX = os.path.join(SAL, 'img'), os.path.join(SAL, 'flux')


def original(n):
    a, b = os.path.join(IMG, n + '.png'), os.path.join(FLUX, n + '.png')
    if not os.path.exists(b):
        os.makedirs(FLUX, exist_ok=True)
        shutil.copy(a, b)
    return cv2.imread(b)


def guarda(n, im):
    cv2.imwrite(os.path.join(IMG, n + '.png'), im)
    for s in ('_1920.png', '.jpg'):   # que se amplíe otra vez
        if os.path.exists(os.path.join(IMG, n + s)):
            os.remove(os.path.join(IMG, n + s))


def vecino(im, contorno, dx, dy, borde=0.9):
    """Tapa un contorno con lo que hay a (dx, dy) de cada punto: el mismo fondo, con su grano y sus líneas."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), borde)[..., None]
    otro = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    return (im * (1 - a) + otro * a).round().astype(np.uint8)


def telefono():
    im = original('telefono')
    c = np.array([[190, 90], [262, 480], [262, 500], [305, 716], [366, 692], [345, 625], [312, 500], [302, 476], [222, 90]]) / 4 + [240, 370]
    guarda('telefono', vecino(im, c, -17, 7))          # hacia la izquierda y siguiendo la caída de la carpa


def primer_oso():
    im, otra = original('primer_oso'), cv2.imread(os.path.join(IMG, 'juntos.png'))
    pelo = np.array([[1182, 386], [1174, 330], [1162, 270], [1159, 222], [1167, 192], [1187, 167], [1216, 145], [1250, 131], [1290, 125], [1329, 128], [1363, 143], [1389, 172],
                     [1399, 201], [1407, 235], [1400, 265], [1392, 294], [1383, 312], [1382, 340], [1366, 368], [1352, 396], [1330, 400], [1290, 396], [1240, 389]], np.float32)
    pelo = np.stack([120 + (pelo[:, 0] - 840) / 3, 600 + pelo[:, 1] / 3], 1)
    dx, dy = 112, -2
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round((pelo + [dx, dy]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 0.8)[..., None]
    otra = cv2.warpAffine(otra, np.float32([[1, 0, dx], [0, 1, dy]]), (im.shape[1], im.shape[0]))
    guarda('primer_oso', (im * (1 - a) + otra * a).round().astype(np.uint8))


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n, 'retocada')
