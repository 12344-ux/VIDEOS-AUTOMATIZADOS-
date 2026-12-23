"""
Retoque de una plancha del corto 38, antes de ampliarla (salidas/supervivencia/cortos/38-alkemade/img/; la original queda en img/crudas/).

  gancho    el avión en llamas quedaba justo detrás del título: la plancha baja 105 px y, arriba, el humo y el cielo siguen en espejo

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/38-alkemade/recortes.py [gancho]
"""
import os
import shutil
import sys

import cv2
import numpy as np

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
IMG = os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '38-alkemade', 'img')
BAJA = 105


def gancho(im):
    s = np.concatenate([im[:BAJA][::-1], im[:-BAJA]]).astype(np.float32)
    # La costura del espejo, desdibujada: el humo no tiene detalle fino que echar de menos
    k = np.exp(-((np.arange(s.shape[0]) - BAJA) / 26.0) ** 2)[:, None, None]
    borrosa = cv2.GaussianBlur(s, (0, 0), 9)
    return s * (1 - 0.8 * k) + borrosa * 0.8 * k


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for nombre in sys.argv[1:] or ['gancho']:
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
