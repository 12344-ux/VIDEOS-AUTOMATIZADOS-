"""
La montaña de detrás del aterrizaje (el Haleakalā, en Maui), que lee video/maqueta/avion.c: la plancha «volcan» de FLUX sin las palmeras ni las rayas de
película (la maqueta la estira a lo ancho: el volcán de verdad es mucho más tendido, y una palmera saldría gorda), sin grano y cortada para que la línea
del suelo quede al 72 % del alto.

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/41-aloha/horizonte.py

La plancha (FLUX.3 Klein, 1280 × 720, semilla 3717; con el sufijo de recursos/imagenes.json):
Wide flat landscape in Hawaii seen from an airport runway: one huge broad volcano mountain with gentle slopes fills the horizon, a belt of white clouds in front of its
middle, green sugar cane fields and a few palm trees at its foot, clear blue afternoon sky, dry grass in the foreground, straight horizon line, nobody in the image
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoque import SAL, mezcla, rellena  # noqa: E402

SUELO = 504                                      # px: donde acaba la montaña y empieza el campo
D = os.path.join(SAL, '41-aloha')

f = cv2.imread(os.path.join(D, 'img', 'volcan.png')).astype(np.float32)
sobra = np.zeros(f.shape[:2], bool)
for x0, y0, x1, y1 in ((380, 436, 446, 530), (500, 456, 544, 530), (680, 432, 748, 530), (188, 484, 216, 530), (8, 490, 36, 530), (312, 474, 330, 530), (1044, 410, 1076, 486), (526, 0, 534, 168), (1060, 180, 1068, 330), (128, 154, 142, 168)):
    sobra[y0:y1, x0:x1] = True
f = mezcla(f, rellena(f, sobra, np.zeros_like(sobra)), cv2.GaussianBlur(sobra.astype(np.float32), (0, 0), 1.2))
f = cv2.bilateralFilter(cv2.GaussianBlur(f, (0, 0), 1.3), 9, 22, 5)
f *= np.array([1.12, 0.96, 0.97], np.float32)   # menos verdoso, como el cielo de la maqueta
os.makedirs(os.path.join(D, 'video', 'datos'), exist_ok=True)
cv2.imwrite(os.path.join(D, 'video', 'datos', 'horizonte.ppm'), np.clip(f[:round(SUELO / 0.72)], 0, 255).round().astype(np.uint8))
