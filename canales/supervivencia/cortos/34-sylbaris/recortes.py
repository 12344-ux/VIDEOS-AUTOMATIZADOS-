"""
Retoques de las planchas del corto 34, antes de ampliarlas (salidas/supervivencia/cortos/34-sylbaris/img/; la original queda en img/crudas/).

  ruinas    fuera el cartelito que FLUX pegó en la puerta del calabozo
  vuelve    fuera la antena de encima del portón (es 1902), y cerrada por detrás la camisa, que salió abierta hasta media espalda

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/34-sylbaris/recortes.py [plancha…]
"""
import os
import shutil
import sys

import cv2
import numpy as np

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
IMG = os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '34-sylbaris', 'img')
# Lo que se tapa (x0, y0, x1, y1 en la plancha de 720 × 1280) y de dónde sale lo que lo tapa (x, y de su esquina)
PARCHES = {'ruinas': [((338, 906, 360, 944), (382, 906))], 'vuelve': []}


def grano(im, x0, y0, ancho, alto):
    """La textura fina de un trozo de la plancha (sin su color), para ponérsela a lo que se rellena."""
    t = im[y0:y0 + alto, x0:x0 + ancho]
    return t - cv2.GaussianBlur(t, (0, 0), 6)


def vuelve(im):
    # La antena: cada fila del cielo, del color de un lado al del otro
    x0, y0, x1, y1 = 324, 76, 426, 137
    a, b = im[y0:y1, x0 - 12:x0].mean(axis=1), im[y0:y1, x1:x1 + 12].mean(axis=1)
    k = np.linspace(0, 1, x1 - x0)[None, :, None]
    im[y0:y1, x0:x1] = a[:, None] * (1 - k) + b[:, None] * k + grano(im, x1 + 6, y0 - 30, x1 - x0, y1 - y0)
    # La camisa: cada fila de la abertura, del color de la tela de un lado al de la del otro, con la trama de más abajo y un cuello en arco
    antes = im.copy()
    arriba, abajo = 640, 752
    for y in range(arriba, abajo):
        u = np.clip((y - 652) / (748 - 652), 0, 1)
        izq, der = 337 + (357 - 337) * u, 393 + (364 - 393) * u ** 0.85
        xa, xb = int(izq) - 3, int(der) + 4
        ca, cb = antes[y - 2:y + 3, xa - 9:xa].mean(axis=(0, 1)), antes[y - 2:y + 3, xb:xb + 9].mean(axis=(0, 1))
        for x in range(xa, xb):
            cuello = 655 + 9 * (1 - ((x - 364) / 30) ** 2)      # el borde de la tela, más bajo en el centro de la nuca
            if y < cuello:
                continue
            t = (x - xa) / (xb - xa)
            sombra = 0.80 + 0.20 * min(1, (y - cuello) / 9)
            im[y, x] = (ca * (1 - t) + cb * t) * sombra
    zona = (slice(arriba, abajo), slice(330, 400))
    m = (np.abs(im - antes).sum(axis=2) > 0).astype(np.float32)
    suave = cv2.GaussianBlur(im, (0, 0), 1.6)
    g = np.zeros_like(im)
    g[zona] = grano(antes, 322, 752, 70, 60)[np.arange(abajo - arriba) % 60]
    borde = cv2.GaussianBlur(m, (0, 0), 1.2)[:, :, None]
    im[zona] = (antes * (1 - borde) + (suave + g) * borde)[zona]
    return im


ARREGLOS = {'vuelve': vuelve}


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for n in sys.argv[1:] or PARCHES:
        png, cruda = os.path.join(IMG, n + '.png'), os.path.join(IMG, 'crudas', n + '.png')
        if not os.path.exists(cruda):
            shutil.copy2(png, cruda)
        im = cv2.imread(cruda).astype(np.float32)
        for (x0, y0, x1, y1), (x, y) in PARCHES[n]:
            alto, ancho = y1 - y0, x1 - x0
            m = np.zeros((alto, ancho), np.float32)
            m[4:-4, 4:-4] = 1
            m = cv2.GaussianBlur(m, (0, 0), 2)[:, :, None]
            im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m) + im[y:y + alto, x:x + ancho] * m
        if n in ARREGLOS:
            im = ARREGLOS[n](im)
        cv2.imwrite(png, np.clip(im, 0, 255).astype(np.uint8))
        for sufijo in ('_1920.png', '.jpg'):   # la ampliación vieja, si la hay
            if os.path.exists(os.path.join(IMG, n + sufijo)):
                os.remove(os.path.join(IMG, n + sufijo))
        print('retocada', n)


if __name__ == '__main__':
    main()
