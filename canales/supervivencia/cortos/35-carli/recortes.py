"""
Retoques de las planchas del corto 35, antes de ampliarlas (salidas/supervivencia/cortos/35-carli/img/; la original queda en img/crudas/).

  gps       fuera las letras que FLUX se inventó en el aparato: la marca, bajo la pantalla, y el «2008» de la tecla de abajo

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/35-carli/recortes.py [plancha…]
"""
import os
import shutil
import sys

import cv2
import numpy as np

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
IMG = os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '35-carli', 'img')
# (x0, y0, x1, y1) en la plancha de 720 × 1280 y cuánto tiene que destacar una letra sobre lo de alrededor para borrarla
LETRAS = {'gps': [(308, 654, 414, 686, 6), (334, 890, 402, 922, 7)]}


def borra_letras(im, zonas):
    masc = np.zeros(im.shape[:2], np.uint8)
    gris = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (3, 3), 0).astype(np.int16)
    for x0, y0, x1, y1, umbral in zonas:
        z = gris[y0:y1, x0:x1]
        masc[y0:y1, x0:x1] = ((z - np.percentile(z, 35)) > umbral).astype(np.uint8) * 255
    masc = cv2.dilate(masc, np.ones((5, 5), np.uint8))
    limpio = cv2.inpaint(im, masc, 4, cv2.INPAINT_TELEA)
    # El grano de la foto, también en lo borrado: el relleno sale liso y se nota.
    dentro, limpio = masc > 0, limpio.astype(np.float32)
    ruido = cv2.GaussianBlur(np.random.default_rng(35).normal(0, 1, im.shape[:2]).astype(np.float32), (0, 0), 0.8)
    limpio[dentro] += (ruido / ruido.std() * 3.2)[dentro][:, None]
    return np.clip(limpio, 0, 255).astype(np.uint8)


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for n in sys.argv[1:] or LETRAS:
        png, cruda = os.path.join(IMG, n + '.png'), os.path.join(IMG, 'crudas', n + '.png')
        if not os.path.exists(cruda):
            shutil.copy2(png, cruda)
        cv2.imwrite(png, borra_letras(cv2.imread(cruda), LETRAS[n]))
        for sufijo in ('_1920.png', '.jpg'):   # la ampliación vieja, si la hay
            if os.path.exists(os.path.join(IMG, n + sufijo)):
                os.remove(os.path.join(IMG, n + sufijo))
        print('retocada', n)


if __name__ == '__main__':
    main()
