"""
Retoques de las planchas del corto 28, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/28-honnold/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/28-honnold/recortes.py pared [otra…]

pared: subió sin arnés; fuera los cordinos y las anillas que la plancha le colgó de la cintura (queda la bolsa de magnesio), y una mancha blanca.
escaner: la cara, a oscuras.
crux: el escalador, más abajo (la roca de arriba sigue en espejo), para que el rótulo no le tape la cabeza ni las manos; y la luz, más cálida.
juntos: el pelo de su madre, gris.
zapatos: el cristal de la puerta, sin letras inventadas.
"""
import os
import shutil
import sys

import cv2
import numpy as np

SAL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../salidas/supervivencia/cortos/28-honnold'))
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


def pared():
    im = original('pared')
    pantalon = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(pantalon, [np.array([[299, 717], [380, 720], [381, 750], [388, 792], [277, 792], [281, 765], [284, 742]])], 255)
    pantalon[712:772, 322:354] = 0   # la bolsa
    claro = ((im.max(2) > 50) * 255).astype(np.uint8)
    k = cv2.dilate(cv2.bitwise_and(claro, pantalon), np.ones((3, 3), np.uint8))
    k = cv2.bitwise_and(k, pantalon)
    k[:, 325:352] = 0
    # Se rellena solo con tela: la roca, la camiseta y la bolsa cuentan como desconocidas.
    y0, y1, x0, x1 = 700, 800, 262, 404
    tela = cv2.bitwise_and(pantalon, cv2.bitwise_not(cv2.dilate(claro, np.ones((3, 3), np.uint8))))[y0:y1, x0:x1]
    r = cv2.inpaint(im[y0:y1, x0:x1], cv2.bitwise_not(tela), 5, cv2.INPAINT_TELEA)
    a = cv2.GaussianBlur(k[y0:y1, x0:x1].astype(np.float32) / 255, (0, 0), 0.8)[..., None]
    ruido = np.random.default_rng(1).normal(0, 2.2, r.shape[:2])[..., None]
    im[y0:y1, x0:x1] = np.clip(im[y0:y1, x0:x1] * (1 - a) + (r + ruido) * a, 0, 255).astype(np.uint8)
    m = np.zeros(im.shape[:2], np.float32)
    m[506:550, 630:656] = 1                                   # una mancha blanca en la roca, junto a él: en la portada se iba el ojo a ella
    m = cv2.GaussianBlur(m, (0, 0), 2.5)[..., None]
    guarda('pared', np.clip(im * (1 - m) + np.roll(im, 34, axis=1) * m, 0, 255).astype(np.uint8))


def escaner():
    # La cara, en sombra: es una persona real.
    im = original('escaner').astype(np.float32)
    y, x = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
    d = np.hypot((x - 361) / 62, (y - 452) / 58)
    k = np.clip(1.25 - d, 0, 1)
    k = (k * k * (3 - 2 * k))[..., None]
    guarda('escaner', np.clip(im * (1 - 0.93 * k) + np.array([18, 14, 8], np.float32) * 0.6 * k, 0, 255).astype(np.uint8))


def crux():
    im = original('crux').astype(np.float32)
    baja = 112
    im = np.concatenate([im[baja:0:-1], im])[:im.shape[0]]
    im *= np.array([0.88, 1.0, 1.06], np.float32)
    guarda('crux', np.clip((im - 118) * 1.08 + 114, 0, 255).astype(np.uint8))


def juntos():
    # Su madre tenía 66 años y el pelo gris, como en las demás planchas; aquí salió rubia. Solo lo cálido (el pelo), dentro de su silueta.
    im = original('juntos').astype(np.float32)
    zona = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(zona, [np.array([[338, 602], [412, 606], [410, 636], [396, 660], [396, 716], [386, 754], [354, 764], [342, 716], [342, 650]])], 255)
    k = np.clip((im[..., 2] - im[..., 0] - 4) / 22, 0, 1) * cv2.GaussianBlur(zona.astype(np.float32) / 255, (0, 0), 2)
    gris = im @ np.array([0.114, 0.587, 0.299], np.float32)
    gris = np.clip(gris * 1.22 + 14, 0, 236)[..., None] * np.array([1.0, 0.985, 0.955], np.float32)
    k = k[..., None] * 0.94
    guarda('juntos', np.clip(im * (1 - k) + gris * k, 0, 255).astype(np.uint8))


def zapatos():
    # Las letras inventadas del cristal de la puerta: fuera, con la luz del propio cristal.
    im = original('zapatos').astype(np.float32)
    azar = np.random.default_rng(2)
    for x0, x1, y1 in ((334, 561, 104), (586, 720, 112)):
        v = im[:y1, x0:x1]
        luz = np.percentile(v, 78, axis=(0, 1))
        y, x = np.mgrid[0:1:v.shape[0] * 1j, 0:1:v.shape[1] * 1j].astype(np.float32)
        liso = luz * (0.80 + 0.16 * (1 - y) + 0.06 * np.sin(2.2 * x + 1.1 * y))[..., None] + azar.normal(0, 3.5, v.shape[:2])[..., None]
        a = np.zeros((v.shape[0] + 24, v.shape[1] + 24), np.float32)
        a[:-24, 12:-12] = 1
        a = cv2.GaussianBlur(a, (0, 0), 2.2)[:v.shape[0], 12:-12, None]
        a = np.clip(a * 2 - 1, 0, 1)
        im[:y1, x0:x1] = v * (1 - a) + liso * a
    guarda('zapatos', np.clip(im, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n, 'retocada')
