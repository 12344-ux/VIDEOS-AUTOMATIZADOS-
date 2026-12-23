"""
Retoque de una plancha del corto 37, antes de ampliarla (salidas/supervivencia/cortos/37-moguel/img/; la original queda en img/crudas/).

  teatro    en el escenario, el protagonista salió con cara (inventada) y con un solo brazo: en silueta contra el foco

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/37-moguel/recortes.py [teatro]
"""
import os
import shutil
import sys

import cv2
import numpy as np

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
IMG = os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '37-moguel', 'img')


def teatro(im):
    x0, y0, x1, y1 = 330, 492, 404, 706                            # donde está él, en la plancha de 720 × 1280
    gris = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 0.8)
    luz = cv2.GaussianBlur(cv2.dilate(gris, np.ones((61, 61), np.uint8)), (0, 0), 14)      # la del foco, sin él
    m = np.zeros(gris.shape, np.uint8)
    m[y0:y1, x0:x1] = (gris[y0:y1, x0:x1] < 0.62 * luz[y0:y1, x0:x1]).astype(np.uint8)
    m[640:, :349] = m[640:, 383:] = 0                              # abajo, junto a las piernas, el telón también es oscuro
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, trozos, datos, _ = cv2.connectedComponentsWithStats(m)
    m = (trozos == 1 + int(np.argmax(datos[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    lleno = np.zeros_like(m)                                       # la mano y el cuello blanco, por dentro
    cv2.drawContours(lleno, cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], -1, 1, -1)
    f = cv2.GaussianBlur(lleno.astype(np.float32), (0, 0), 0.8)[:, :, None]
    return im * (1 - f) + (im.astype(np.float32) * 0.10 + np.array([7, 7, 8], np.float32)) * f


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for nombre in sys.argv[1:] or ['teatro']:
        cruda = os.path.join(IMG, 'crudas', nombre + '.png')
        if not os.path.exists(cruda):
            shutil.copy(os.path.join(IMG, nombre + '.png'), cruda)
        cv2.imwrite(os.path.join(IMG, nombre + '.png'), np.clip(globals()[nombre](cv2.imread(cruda)), 0, 255).astype(np.uint8))
        for viejo in (nombre + '_1920.png', nombre + '.jpg'):                             # para que se vuelva a ampliar
            if os.path.exists(os.path.join(IMG, viejo)):
                os.remove(os.path.join(IMG, viejo))
        print('retocada', nombre)


if __name__ == '__main__':
    main()
