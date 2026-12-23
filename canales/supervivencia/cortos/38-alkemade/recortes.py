"""
Retoque de dos planchas del corto 38, antes de ampliarlas (salidas/supervivencia/cortos/38-alkemade/img/; las originales quedan en img/crudas/).

  gancho    el avión en llamas quedaba justo detrás del título: la plancha baja 105 px y, arriba, el humo y el cielo siguen en espejo
  gestapo   el prisionero salió rubio, y en el bosque es moreno: el pelo, oscuro

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/38-alkemade/recortes.py [gancho gestapo]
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


def gestapo(im):
    m = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(m, [np.int32([(163, 612), (166, 598), (178, 582), (196, 571), (214, 564), (240, 561), (264, 569), (283, 583), (297, 598), (303, 616), (300, 634), (294, 652), (287, 654),
                               (276, 662), (268, 672), (262, 684), (248, 702), (225, 709), (196, 706), (184, 692), (175, 676), (168, 650), (164, 630)])], 1)
    m = cv2.GaussianBlur(m, (0, 0), 1.3)[:, :, None]
    luz = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None]
    return im * (1 - m) + (luz * np.array([0.24, 0.31, 0.40], np.float32) + np.array([3, 4, 5], np.float32)) * m


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for nombre in sys.argv[1:] or ['gancho', 'gestapo']:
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
