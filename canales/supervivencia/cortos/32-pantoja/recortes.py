"""
Retoques de tres planchas del corto 32, antes de ampliarlas (salidas/supervivencia/cortos/32-pantoja/img/; las originales quedan en img/crudas/).

  aulla     de cerca, el hombre llevaba camiseta, vaqueros y zapatillas («anda descalzo»): él y los lobos, en silueta negra contra la luna,
            que es lo que pedía el prompt («black silhouettes»)
  chaqueta  colgaba de una percha de tienda en mitad del monte: fuera el gancho, y la madera pasa a ser el forro en sombra del cuello
  viejo     tenía tres dedos y un segundo bastón que se sostenía solo: la mano, entera junto a la boca; el bastón, fuera

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/32-pantoja/recortes.py
"""
import os
import shutil

import cv2
import numpy as np

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
IMG = os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '32-pantoja', 'img')
FIGURAS = (130, 480, 640, 905)                                    # donde están, en la plancha de 720 × 1280 (x0, y0, x1, y1)
DENTRO = ((200, 620, 270, 760), (170, 760, 230, 830), (410, 740, 470, 850), (505, 740, 560, 850), (260, 760, 380, 800))


def silueta(im):
    """La máscara de las figuras: GrabCut entre lo oscuro y la luna, menos el cielo azul que asoma entre las patas."""
    gris = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
    m = np.full(gris.shape, cv2.GC_BGD, np.uint8)
    x0, y0, x1, y1 = FIGURAS
    m[y0:y1, x0:x1] = np.where(gris[y0:y1, x0:x1] < 95, cv2.GC_PR_FGD, cv2.GC_PR_BGD)
    m[gris > 140] = cv2.GC_BGD
    for a, b, c, d in DENTRO:
        m[b:d, a:c] = cv2.GC_FGD
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    f = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    suave = cv2.GaussianBlur(im, (0, 0), 2.5).astype(np.float32)
    cielo = ((suave[:, :, 2] / (suave[:, :, 0] + 1) < 0.42) & (suave[:, :, 0] > 34)).astype(np.uint8)
    cielo[:780] = 0                                                # más arriba solo hay ropa azulada
    f &= 1 - cv2.morphologyEx(cielo, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, trozos, datos, _ = cv2.connectedComponentsWithStats(f)
    return np.isin(trozos, [i for i in range(1, n) if datos[i, cv2.CC_STAT_AREA] > 400]).astype(np.float32)


def aulla(im):
    f = cv2.GaussianBlur(silueta(im), (0, 0), 1.1)[:, :, None]
    negro = im.astype(np.float32) * 0.13 + np.array([9, 7, 6], np.float32)
    return im * (1 - f) + negro * f


def chaqueta(im):
    """El gancho se borra con la rama de alrededor; la madera, con pana oscura (los cordones siguen, a 3,4 px) que se hunde en sombra hacia abajo."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.polylines(m, [np.int32([(357, 244), (354, 253), (356, 263), (362, 273), (367, 283), (368, 298)])], False, 255, 8)
    im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA).astype(np.float32)
    m = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(m, [np.int32([(349, 297), (370, 297), (387, 299), (393, 312), (399, 316), (399, 337), (392, 344), (377, 350), (363, 350), (353, 342),
                               (340, 340), (331, 341), (325, 334), (326, 327), (338, 316), (346, 304)])], 1)
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[:, :, None]
    y, x = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
    luz = np.clip(1 - (y - 297) / 46, 0, 1) ** 1.2
    cordon = 1 + 0.2 * np.sin(2 * np.pi * (x + 0.12 * (y - 300)) / 3.4)
    grano = np.random.default_rng(32).normal(0, 2.2, im.shape[:2]).astype(np.float32)
    pana = np.stack([(14 + 14 * luz) * cordon + grano, (20 + 32 * luz) * cordon + grano, (28 + 58 * luz) * cordon + grano], -1)
    return im * (1 - m) + pana * m


def viejo(im):
    """El bastón de sobra se tapa con el monte de al lado; la mano, en silueta como estaba, con los dedos juntos (ahuecada junto a la boca: está llamando)."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.polylines(m, [np.int32([(441, 688), (446, 700), (448, 735), (453, 760), (455, 800), (456, 850), (457, 900), (459, 967)])], False, 255, 9)
    cv2.line(m, (447, 688), (446, 700), 255, 6)
    b = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.6)[:, :, None]
    im = im * (1 - b) + np.roll(im, -13, axis=1) * b               # con lo que hay 13 px a su derecha (rellenado a secas, se quedaba sin grano)
    grande = np.zeros((im.shape[0] * 4, im.shape[1] * 4), np.uint8)
    mano = [(398, 566), (400, 556), (398.5, 548), (400.5, 543), (404.5, 546), (407, 537), (410, 530), (413, 526.5), (416, 527), (419, 528), (421.5, 532),
            (423, 541), (424, 551), (425, 561), (424, 567)]
    cv2.fillPoly(grande, [np.int32(np.array(mano) * 4)], 255)
    f = cv2.GaussianBlur(cv2.resize(grande, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 0.7)
    dedos = np.zeros(im.shape[:2], np.float32)
    for (a, b), (x, y) in (((411.5, 531), (409, 549)), ((415.5, 529.5), (414, 549)), ((419.5, 532), (418.5, 550))):   # las rendijas entre los dedos
        cv2.line(dedos, (round(a * 16), round(b * 16)), (round(x * 16), round(y * 16)), 1.0, 1, cv2.LINE_AA, 4)
    ruido = np.random.default_rng(32).normal(0, 4.5, im.shape[:2]).astype(np.float32)[:, :, None]
    piel = np.array([26, 22, 38], np.float32) + np.array([20, 34, 62], np.float32) * (cv2.GaussianBlur(dedos, (0, 0), 0.6)[:, :, None] * 0.8) + ruido
    return im * (1 - f[:, :, None]) + piel * f[:, :, None]


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for nombre, retoca in (('aulla', aulla), ('chaqueta', chaqueta), ('viejo', viejo)):
        png, cruda = os.path.join(IMG, nombre + '.png'), os.path.join(IMG, 'crudas', nombre + '.png')
        if not os.path.exists(cruda):
            shutil.copy2(png, cruda)
        cv2.imwrite(png, np.clip(retoca(cv2.imread(cruda)), 0, 255).astype(np.uint8))
        for sufijo in ('_1920.png', '.jpg'):   # la ampliación vieja, si la hay
            if os.path.exists(os.path.join(IMG, nombre + sufijo)):
                os.remove(os.path.join(IMG, nombre + sufijo))
        print('retocada', nombre)


if __name__ == '__main__':
    main()
