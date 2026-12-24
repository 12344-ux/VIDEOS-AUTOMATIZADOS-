"""Retoques de las planchas del corto 42 (Krikaliov). Unos segundos.

  P=~/herramientas-videos/fastsdcpu/env/bin/python
  $P canales/supervivencia/cortos/42-krikaliov/recortes.py radio periodicos nave afuera   # antes de ampliar: sobre la plancha cruda (la original se queda en crudas/)
  $P canales/supervivencia/cortos/42-krikaliov/recortes.py                                # después de ampliar: los recortes con transparencia

radio: una marca grabada en el auricular que parecía media esvástica y las letras inventadas de una etiqueta. periodicos y nave: más letras inventadas.
afuera: el hombre de la ventana, en silueta. gancho_frente.png: la pared de la ventana sin el cristal, para que detrás gire la Tierra en 3D. periodicos_frente.png: la cuerda, encima del titular.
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


def cruda(n):
    """La plancha cruda (720 × 1280), siempre desde la copia de crudas/."""
    os.makedirs(I + 'crudas', exist_ok=True)
    if not os.path.exists(I + f'crudas/{n}.png'):
        cv2.imwrite(I + f'crudas/{n}.png', cv2.imread(I + n + '.png'))
    return cv2.imread(I + f'crudas/{n}.png')


def rellena(im, masc, grano=2.6, radio=5):
    """Lo que tapa la máscara se rellena con lo de al lado, con el grano de la foto (el relleno a secas sale liso y se nota)."""
    masc = cv2.dilate(masc, np.ones((5, 5), np.uint8))
    limpio = cv2.inpaint(im, masc, radio, cv2.INPAINT_TELEA).astype(np.float32)
    ruido = cv2.GaussianBlur(np.random.default_rng(42).normal(0, 1, masc.shape).astype(np.float32), (0, 0), 0.8)
    limpio[masc > 0] += (ruido / ruido.std() * grano)[masc > 0][:, None]
    return np.clip(limpio, 0, 255).astype(np.uint8)


def oscuro_fino(im, zonas):
    """Lo oscuro y fino (letras, líneas grabadas) de cada zona: [x0, y0, x1, y1, umbral]."""
    gris = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (3, 3), 0)
    fino = cv2.morphologyEx(gris, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    masc = np.zeros(gris.shape, np.uint8)
    for x0, y0, x1, y1, umbral in zonas:
        masc[y0:y1, x0:x1] = (fino[y0:y1, x0:x1] > umbral).astype(np.uint8) * 255
    return masc


def radio():
    im = cruda('radio')
    cv2.imwrite(I + 'radio.png', rellena(im, oscuro_fino(im, [(508, 708, 566, 765, 7), (94, 210, 156, 240, 9), (176, 216, 246, 258, 9), (196, 262, 258, 308, 7)])))


def periodicos():
    im = cruda('periodicos')
    cv2.imwrite(I + 'periodicos.png', rellena(im, oscuro_fino(im, [(214, 350, 350, 384, 9), (372, 350, 520, 378, 9)]), 3.0))


def nave():
    """Las letras naranjas que se inventó en el fuselaje."""
    im = cruda('nave'); b, _, r = [c.astype(np.int16) for c in cv2.split(cv2.GaussianBlur(im, (3, 3), 0))]
    masc = np.zeros(b.shape, np.uint8)
    for x0, y0, x1, y1 in ((326, 408, 374, 440), (378, 408, 440, 478)):
        z = (r - b)[y0:y1, x0:x1]; masc[y0:y1, x0:x1] = (z - np.median(z) > 14).astype(np.uint8) * 255
    cv2.imwrite(I + 'nave.png', rellena(im, masc))


def afuera():
    """El hombre de la ventana es una persona real: silueta a contraluz, sin rasgos (el contorno, seguido a mano sobre la plancha)."""
    im = cruda('afuera').astype(np.float32); H, W = im.shape[:2]
    P = [(366, 562), (352, 565), (343, 573), (340, 585), (338, 600), (342, 615), (345, 628), (348, 638), (340, 646), (328, 651), (311, 659), (297, 667), (285, 680), (276, 700), (270, 726),
         (480, 726), (463, 700), (456, 684), (446, 670), (431, 660), (413, 652), (399, 645), (393, 638), (394, 628), (396, 616), (398, 604), (397, 592), (396, 580), (390, 570), (380, 564)]
    masc = np.zeros((H, W), np.uint8); cv2.fillPoly(masc, [np.array(P, np.int32)], 255, cv2.LINE_AA)
    vent = np.zeros((H, W), np.uint8); cv2.circle(vent, (376, 615), 106, 255, -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(np.minimum(masc, vent).astype(np.float32) / 255, (0, 0), 1.7)[..., None]
    liso = cv2.GaussianBlur(im, (0, 0), 30) * 0.24
    ruido = cv2.GaussianBlur(np.random.default_rng(42).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)
    liso += (ruido / ruido.std() * 2.2)[..., None]
    cv2.imwrite(I + 'afuera.png', np.clip(im * (1 - a) + liso * a, 0, 255).astype(np.uint8))


def cuerda():
    """La cuerda del montón de periódicos, recortada: el titular va impreso debajo de ella."""
    im = abre('periodicos'); m = np.zeros((1920, 1080), np.uint8)
    cv2.line(m, (549, 536), (535, 872), 255, 11, cv2.LINE_AA)
    cv2.imwrite(I + 'periodicos_frente.png', np.dstack([im, cv2.GaussianBlur(m, (0, 0), 1.0)]))


CRUDAS = dict(radio=radio, periodicos=periodicos, nave=nave, afuera=afuera)   # antes de ampliar
if __name__ == '__main__':
    import sys
    if sys.argv[1:]:
        for n in sys.argv[1:]:
            CRUDAS[n]()
    else:
        ventana()
        cuerda()
