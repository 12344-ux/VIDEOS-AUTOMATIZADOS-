"""Retoques de las planchas del corto 42 (Krikaliov): el cristal de la ventana del gancho, recortado, para que detrás gire la Tierra en 3D (gancho_frente.png).

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/42-krikaliov/recortes.py

Lee las planchas de salidas/supervivencia/cortos/42-krikaliov/img/ (la ampliada si ya está; si no, la cruda) y escribe ahí. Unos segundos.
"""
import os

import cv2
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
I = os.path.join(RAIZ, 'salidas/supervivencia/cortos/42-krikaliov/img/')


def abre(n):
    """La plancha ampliada (la copia sin retocar, si la hay) o la cruda, a 1080 × 1920."""
    p = next(I + n + x for x in ('_1920.png', '.jpg', '.png') if os.path.exists(I + n + x))
    im = cv2.imread(p)
    return im if im.shape[:2] == (1920, 1080) else cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_CUBIC)


def ventana():
    im = abre('gancho').astype(np.float32)
    H, W = im.shape[:2]
    y, x = np.mgrid[:H, :W].astype(np.float32)
    lum = cv2.GaussianBlur(im.min(2), (0, 0), 1.0)
    dentro = (np.hypot(x - 546, y - 787) < 402).astype(np.uint8)
    claro = ((lum > 120) & (dentro > 0)).astype(np.uint8)
    n, et = cv2.connectedComponents(claro)   # solo el cristal: lo claro unido a su centro
    cristal = (et == et[600, 546]).astype(np.uint8)
    cerca = cv2.dilate(cristal, np.ones((13, 13), np.uint8))
    a = np.clip((lum - 70) / (185 - 70), 0, 1) * cerca * dentro   # cuánto cristal hay en cada píxel, con su borde suave
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    fondo = np.where(a[..., None] > 0.02, np.clip((im - a[..., None] * 236) / np.maximum(1 - a[..., None], 0.08), 0, 90), im)   # el borde, sin el blanco del cristal
    op = 1 - a
    r = np.hypot(x - 546, y - 787) / 391   # y un reflejo muy leve del cristal, arriba a la izquierda y en el borde
    ref = 0.10 * np.clip(1 - np.hypot(x - 330, y - 560) / 330, 0, 1) ** 1.5 + 0.10 * np.clip((r - 0.86) / 0.14, 0, 1) ** 2
    ref = ref * a
    alfa = op + ref
    color = (fondo * op[..., None] + 225 * ref[..., None]) / np.maximum(alfa[..., None], 1e-3)
    cv2.imwrite(I + 'gancho_frente.png', np.dstack([np.clip(color, 0, 255), np.clip(alfa * 255, 0, 255)]).astype(np.uint8))
    print('gancho_frente.png', f'cristal: {a.mean() * 100:.1f} % de la plancha')


if __name__ == '__main__':
    ventana()
