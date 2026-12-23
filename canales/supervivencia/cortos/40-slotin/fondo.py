"""
El laboratorio de detrás de la maqueta: la plancha «fondo» de FLUX, desenfocada como con un objetivo muy abierto (un disco, en luz lineal: las lámparas
se quedan en círculos). La lee video/maqueta/nucleo.c.

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/40-slotin/fondo.py

La plancha (FLUX.3 Klein, 1280 × 720, semilla 3613; con el sufijo de recursos/imagenes.json):
Wide interior of a physics laboratory in the year 1946 at dusk: wooden walls, long shelves with old measuring instruments with round glowing dials, glass bottles, a tall
window with blue evening light on the left, warm hanging lamps on the right, dark and moody, nobody in the image
"""
import os

import cv2
import numpy as np

SAL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../salidas/supervivencia/cortos/40-slotin'))
RX, RY = 27, 20                                  # px de una plancha de 1.280 × 720 (la maqueta la estira 1,3 veces a lo alto: así salen círculos)
LUZ, COLOR = 0.36, 0.68                          # más oscuro y menos vivo que la plancha: delante van los rótulos, y manda el metal

im = cv2.imread(os.path.join(SAL, 'img', 'fondo.png')).astype(np.float32) / 255
luz = np.where(im > 0.04045, ((im + 0.055) / 1.055) ** 2.4, im / 12.92)
luz *= 1 + 5 * np.clip(luz.max(2, keepdims=True) - 0.55, 0, 1)   # las lámparas, quemadas en la foto, eran mucho más brillantes
yy, xx = np.mgrid[-RY:RY + 1, -RX:RX + 1]
disco = np.clip((1 - np.hypot(xx / RX, yy / RY)) * RY + 0.5, 0, 1).astype(np.float32)
luz = cv2.filter2D(luz, -1, disco / disco.sum(), borderType=cv2.BORDER_REFLECT)
gris = (luz @ np.array([0.0722, 0.7152, 0.2126], np.float32))[..., None]
luz = np.clip((gris + (luz - gris) * COLOR) * LUZ, 0, 1)
im = np.where(luz > 0.0031308, 1.055 * luz ** (1 / 2.4) - 0.055, 12.92 * luz)
os.makedirs(os.path.join(SAL, 'video', 'datos'), exist_ok=True)
cv2.imwrite(os.path.join(SAL, 'video', 'datos', 'fondo.ppm'), (im * 255).round().astype(np.uint8))
