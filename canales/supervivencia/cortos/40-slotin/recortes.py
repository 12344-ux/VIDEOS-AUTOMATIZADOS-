"""
Retoques de las planchas del corto 40, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/40-slotin/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/40-slotin/recortes.py gancho manos remoto

gancho: la tapa salió con un boquete y, dentro, un trozo de chapa. Se cierra el boquete con el metal de alrededor (hasta el borde de la tapa), el interior queda en
sombra y dentro se pinta la bola. La hoja del destornillador pasa por delante de todo: es la de la plancha.
manos: las dos mitades salieron macizas y con el corte roto. Lo mismo: el corte liso, el hueco en sombra y la bola dentro.
remoto: la imagen entera, más abajo: el rótulo va encima del televisor, no encima de su pantalla.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoque import Corto, mezcla, poligono, rellena  # noqa: E402

C = Corto('40-slotin')


def bola(forma, cx, cy, r, azar):
    """La bola de metal, con el brillo blanco de la lámpara y uno cálido, como la tapa. Devuelve color (BGR) y máscara."""
    yy, xx = np.mgrid[0:forma[0], 0:forma[1]].astype(np.float32)
    nx, ny = (xx - cx) / r, (yy - cy) / r
    d2 = nx * nx + ny * ny
    nz = np.sqrt(np.clip(1 - d2, 0, 1))

    def brillo(h, ancho):
        h = np.array(h, np.float32) / np.linalg.norm(h)
        return np.exp(-(np.arccos(np.clip(nx * h[0] + ny * h[1] + nz * h[2], -1, 1)) ** 2) / (2 * ancho ** 2))
    c = np.array([50, 56, 56], np.float32) * (0.40 + 0.80 * nz)[..., None]
    c += brillo((-0.42, -0.72, 0.55), 0.30)[..., None] * np.array([196, 204, 202], np.float32)
    c += brillo((0.34, -0.42, 0.85), 0.13)[..., None] * np.array([70, 150, 190], np.float32)
    c *= np.clip((cy - 2 - yy) / (r * 0.62), 0.16, 1)[..., None]                       # se hunde en la sombra
    return c + azar, np.clip((1 - np.sqrt(d2)) * r / 1.6 + 0.5, 0, 1)


def gancho():
    im = C.original('gancho')
    f, forma = im.astype(np.float32), im.shape[:2]
    grano = np.random.default_rng(36).normal(0, 1, forma + (1,)).astype(np.float32)
    grano = cv2.GaussianBlur(grano, (0, 0), 0.8)[..., None] * 9
    borde = lambda x: np.interp(x, [150, 200, 280, 345, 405, 470, 534, 571], [866, 849, 822, 801, 782, 762, 739, 719])   # el filo de la tapa
    # La hoja, tal cual: por y, dónde empieza y dónde acaba.
    ys = [618, 650, 700, 750, 800, 836, 846]
    hoja = poligono(forma, [(x, y) for x, y in zip([541, 517, 485, 448, 411, 392, 391], ys)] + [(x, y) for x, y in zip([400, 402, 430, 468, 504, 540, 562], ys[::-1])], 0.7)
    # 1. El boquete: metal hasta el filo.
    roto = [(360, 598), (400, 604), (432, 622), (462, 646), (478, 652), (500, 676), (516, 690), (530, 704), (542, 733)] + [(x, borde(x) + 1) for x in range(540, 398, -6)] + [(392, 772), (379, 742), (370, 700), (357, 655), (350, 620)]
    dentro, yy, xx = poligono(forma, roto) > 0.5, *np.mgrid[0:forma[0], 0:forma[1]]
    metal = rellena(f, dentro, yy > borde(xx) - 1)
    liso = np.where(dentro[..., None], metal, f)
    detalle = (liso - cv2.GaussianBlur(liso, (0, 0), 5))[yy, np.clip(2 * 358 - xx, 0, forma[1] - 1)]   # los arañazos, del otro lado de la tapa, en espejo
    a = cv2.GaussianBlur(dentro.astype(np.float32), (0, 0), 1.2)[..., None]
    f = f * (1 - a) + (metal + 0.75 * detalle + 0.4 * grano) * a
    x = np.arange(398, 546, dtype=np.float32)
    filo = np.zeros(forma, np.float32)
    cv2.polylines(filo, [np.round(np.stack([x, borde(x) - 0.6], 1) * 16).astype(np.int32)], False, 1.0, 2, cv2.LINE_AA, 4)
    filo = cv2.GaussianBlur(filo, (0, 0), 0.8)[..., None]
    f = f * (1 - 0.65 * filo) + np.array([126, 138, 140], np.float32) * 0.65 * filo
    # 2. Dentro: sombra, y la bola.
    frente = lambda x: np.interp(x, [118, 160, 220, 300, 395, 470, 540, 566], [872, 886, 897, 904, 906, 905, 899, 890])   # el filo de dentro de la tapa de abajo
    X = np.arange(128, 548, 6)
    detras = lambda x: np.interp(x, [330, 400, 430, 480, 548], [810, 811, 813, 822, 846])                                                # …y el del fondo
    cuna = poligono(forma, [(x, borde(x) + 2) for x in range(332, 412, 4)] + [(x, 816) for x in range(408, 328, -4)], 0.8)[..., None]
    f = f * (1 - cuna) + (f[786:804, 416:438].mean((0, 1)) + grano * 0.5) * cuna
    hueco = poligono(forma, [(x, max(borde(x) + 3, detras(x))) for x in X] + [(558, 856), (563, 871), (558, 885), (546, 896)] + [(x, frente(x)) for x in X[::-1] if x < 536], 1.2)[..., None]
    sombra = np.array([17, 20, 20], np.float32) * (0.75 + 0.5 * np.clip((yy - 800) / 110, 0, 1))[..., None] + grano * 0.45
    f = f * (1 - hueco) + sombra * hueco
    c, m = bola(forma, 366, 914, 104, grano * 0.55)
    m = (m * hueco[..., 0])[..., None]
    f = f * (1 - m) + c * m
    # 3. La hoja del destornillador, por delante.
    h = hoja[..., None]
    f = f * (1 - h) + im.astype(np.float32) * h
    f = np.concatenate([f[23:0:-1], f[:-23]])        # 23 px más abajo: que el título no tape el mango del destornillador
    C.guarda('gancho', f)


def manos():
    im = C.original('manos').astype(np.float32)
    f, forma = im.copy(), im.shape[:2]
    yy, xx = np.mgrid[0:forma[0], 0:forma[1]].astype(np.float32)
    grano = cv2.GaussianBlur(np.random.default_rng(37).normal(0, 1, forma).astype(np.float32), (0, 0), 0.8)[..., None] * 9
    X0, Y0, RX, RY = 353, 744, 252, 28                                                 # el corte de la mitad de abajo, un círculo visto casi de canto
    arco = lambda x, rx, ry, s: Y0 + s * ry * np.sqrt(np.clip(1 - ((x - X0) / rx) ** 2, 0, 1))
    tapa = [(103, 742), (130, 721), (170, 697), (220, 676), (260, 661), (300, 650), (340, 641), (390, 636), (440, 630), (480, 628), (520, 632), (555, 642), (578, 655), (590, 672), (590, 684), (580, 698), (560, 709), (538, 719)]
    zona = poligono(forma, tapa + [(x, arco(x, RX, RY, -1)) for x in range(542, 606, 4)] + [(x, arco(x, RX, RY + 1, 1)) for x in range(605, 100, -4)], 1.0)
    # 1. El hueco, en sombra; el borde de la mitad de abajo, liso.
    f = mezcla(f, np.array([15, 19, 18], np.float32) * (0.8 + 0.5 * np.clip((yy - 640) / 120, 0, 1))[..., None] + grano * 0.45, zona)
    fuera, dentro = (np.clip((1 - np.hypot((xx - X0) / rx, (yy - Y0) / ry)) * ry / 1.2 + 0.5, 0, 1) for rx, ry in ((RX, RY), (206, 20)))
    luz = 0.42 + 0.75 * np.exp(-((xx - 246) / 62) ** 2) + 0.45 * np.exp(-((xx - 512) / 46) ** 2)
    luz *= 0.42 + 0.58 * np.maximum(np.clip((xx - 470) / 90, 0, 1), np.clip((yy - Y0 + 4) / 14, 0, 1))   # por detrás le da sombra la tapa
    f = mezcla(f, np.array([114, 138, 128], np.float32) * luz[..., None] + grano * 0.5, fuera * (1 - dentro) * zona)
    filo = np.exp(-((yy - arco(xx, RX, RY, 1) + 1) / 1.3) ** 2) * (np.abs(xx - X0) < RX - 4)
    f = mezcla(f, np.array([164, 192, 200], np.float32), 0.65 * filo * np.clip(luz, 0, 1))
    # 2. La bola, dentro.
    c, m = bola(forma, 353, 776, 82, grano * 0.55)
    f = mezcla(f, c, m * zona * np.clip((arco(xx, 206, 20, 1) - yy) / 1.2 + 0.5, 0, 1))
    # 3. La hoja del destornillador, por delante.
    f = mezcla(f, im, poligono(forma, [(402, 600), (419, 600), (384, 676), (353, 744), (338, 763), (331, 763), (339, 738), (368, 676)], 0.7))
    C.guarda('manos', f)


def remoto():
    f = C.original('remoto')
    C.guarda('remoto', np.concatenate([f[74:0:-1], f[:-74]]))                          # lo de arriba es fondo liso y oscuro: en espejo no se nota


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n)
