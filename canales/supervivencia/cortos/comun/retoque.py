"""
Lo que comparten los retoques de las planchas de FLUX (recortes.py de los cortos 40 y 41): abrir la original, guardar la retocada y rellenar un hueco con los colores
de alrededor. Se usa con el Python de FastSD (tiene OpenCV y SciPy): ~/herramientas-videos/fastsdcpu/env/bin/python.
"""
import os
import shutil

import cv2
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

SAL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../salidas/supervivencia/cortos'))


class Corto:
    def __init__(self, nombre):
        self.img, self.flux = os.path.join(SAL, nombre, 'img'), os.path.join(SAL, nombre, 'flux')

    def original(self, n):
        """La plancha de FLUX, que se aparta en flux/ la primera vez."""
        a, b = os.path.join(self.img, n + '.png'), os.path.join(self.flux, n + '.png')
        if not os.path.exists(b):
            os.makedirs(self.flux, exist_ok=True)
            shutil.copy(a, b)
        return cv2.imread(b)

    def guarda(self, n, im):
        cv2.imwrite(os.path.join(self.img, n + '.png'), np.clip(im, 0, 255).round().astype(np.uint8))
        for s in ('_1920.png', '.jpg'):   # que se amplíe otra vez
            if os.path.exists(os.path.join(self.img, n + s)):
                os.remove(os.path.join(self.img, n + s))


def poligono(forma, p, suave=0.0):
    """Máscara (0 a 1) de un polígono con decimales; suave: el desenfoque de su borde."""
    m = np.zeros(forma, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(p) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    m = m.astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), suave) if suave else m


def grano(forma, fuerza, semilla=1, tam=0.8):
    g = cv2.GaussianBlur(np.random.default_rng(semilla).normal(0, 1, forma).astype(np.float32), (0, 0), tam)
    return (g / g.std() * fuerza)[..., None]


def rellena(f, dentro, prohibido):
    """Un color liso que une los bordes de «dentro» (ecuación de Laplace). Donde el borde está «prohibido» no se copia nada: ahí el color llega plano."""
    ys, xs = np.nonzero(dentro)
    n, k = len(ys), -np.ones(dentro.shape, np.int64)
    k[ys, xs] = np.arange(n)
    I, J, V, B, D = [], [], [], np.zeros((n, 3)), np.zeros(n)
    base = cv2.GaussianBlur(f, (0, 0), 2.0)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        y, x = np.clip(ys + dy, 0, f.shape[0] - 1), np.clip(xs + dx, 0, f.shape[1] - 1)
        q = k[y, x]
        vale = ~(prohibido[y, x] & (q < 0))
        D += vale
        d, b = vale & (q >= 0), vale & (q < 0)
        I.append(np.nonzero(d)[0]), J.append(q[d]), V.append(-np.ones(d.sum()))
        B[b] += base[y[b], x[b]]
    I.append(np.arange(n)), J.append(np.arange(n)), V.append(D)
    A = coo_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n, n)).tocsc()
    s = f.copy()
    s[ys, xs] = np.stack([spsolve(A, B[:, c]) for c in range(3)], 1)
    return s


def mezcla(f, encima, m):
    m = m if m.ndim == 3 else m[..., None]
    return f * (1 - m) + encima * m
