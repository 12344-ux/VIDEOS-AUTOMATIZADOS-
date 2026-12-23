"""Retoques de las planchas del corto 42 (Krikaliov): el cristal de la ventana del gancho, recortado, para que detrás gire la Tierra en 3D (gancho_frente.png); y, en la
radio, una marca grabada en el auricular que parecía media esvástica, las letras inventadas de una etiqueta y su pegatina (radio.png; la original, en crudas/).

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/42-krikaliov/recortes.py [radio]   # radio, antes de ampliar; sin nada, la ventana, después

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


def radio():
    """Sobre la plancha cruda (720 × 1280): lo oscuro y fino (letras, líneas grabadas) se rellena con lo de al lado, con su grano."""
    os.makedirs(I + 'crudas', exist_ok=True)
    if not os.path.exists(I + 'crudas/radio.png'):
        cv2.imwrite(I + 'crudas/radio.png', cv2.imread(I + 'radio.png'))
    im = cv2.imread(I + 'crudas/radio.png')
    gris = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (3, 3), 0)
    fino = cv2.morphologyEx(gris, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    masc = np.zeros(gris.shape, np.uint8)
    for x0, y0, x1, y1, umbral in ((508, 708, 566, 765, 7), (94, 210, 156, 240, 9), (176, 216, 246, 258, 9), (196, 262, 258, 308, 7)):
        masc[y0:y1, x0:x1] = (fino[y0:y1, x0:x1] > umbral).astype(np.uint8) * 255
    masc = cv2.dilate(masc, np.ones((5, 5), np.uint8))
    limpio = cv2.inpaint(im, masc, 5, cv2.INPAINT_TELEA).astype(np.float32)
    ruido = cv2.GaussianBlur(np.random.default_rng(42).normal(0, 1, gris.shape).astype(np.float32), (0, 0), 0.8)
    limpio[masc > 0] += (ruido / ruido.std() * 2.6)[masc > 0][:, None]
    cv2.imwrite(I + 'radio.png', np.clip(limpio, 0, 255).astype(np.uint8))
    print('radio.png', f'borrado: {(masc > 0).sum()} píxeles')


if __name__ == '__main__':
    import sys
    if 'radio' in sys.argv[1:]:   # antes de ampliar las planchas
        radio()
    else:
        ventana()
