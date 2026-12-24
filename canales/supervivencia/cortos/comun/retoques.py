"""
Retoques de planchas en segundos, sin volver a generarlas. Nacieron en los recortes.py de los cortos 27 a 44; desde el 44, los comunes están aquí:

  import os, sys
  sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
  from retoques import Planchas, borra, sube
  P = Planchas(__file__)                                   # salidas/<canal>/cortos/<corto>/img
  def ola(): P.guarda('ola', sube(P.cruda('ola'), 150, 990))
  if __name__ == '__main__': P.lanza(globals())            # …/python recortes.py ola

Con el python de FastSD (lleva OpenCV) y antes de ampliar. Las coordenadas son las de la plancha cruda (720 × 1280), donde el subtítulo ocupa las filas 781 a 883.
La plancha original se queda en img/crudas/, así que un retoque se puede repetir las veces que haga falta.
"""
import os
import shutil
import sys

import cv2
import numpy as np


class Planchas:
    def __init__(self, recortes):
        p = os.path.abspath(recortes).split(os.sep)
        i = len(p) - 1 - p[::-1].index('canales')
        self.dir = os.sep.join(p[:i] + ['salidas'] + p[i + 1:-1] + ['img', ''])

    def cruda(self, n):
        """La plancha tal como salió de FLUX (se guarda la primera vez)."""
        os.makedirs(self.dir + 'crudas', exist_ok=True)
        if not os.path.exists(self.dir + f'crudas/{n}.png'):
            shutil.copy2(self.dir + f'{n}.png', self.dir + f'crudas/{n}.png')
        return cv2.imread(self.dir + f'crudas/{n}.png')

    def guarda(self, n, im):
        cv2.imwrite(self.dir + f'{n}.png', np.clip(im, 0, 255).round().astype(np.uint8))
        for s in ('_1920.png', '.jpg'):                            # la ampliación vieja, si la hay: hay que ampliarla otra vez
            if os.path.exists(self.dir + n + s):
                os.remove(self.dir + n + s)

    def lanza(self, funciones):
        for x in sys.argv[1:]:
            funciones[x]()
            print(x)


def grano(forma, fuerza=3.0, semilla=44):
    """El grano de la foto, gris: un relleno sin él se nota (y con color, también)."""
    r = cv2.GaussianBlur(np.random.default_rng(semilla).normal(0, 1, forma[:2]).astype(np.float32), (0, 0), 0.8)[:, :, None]
    return r / r.std() * fuerza


def mascara(forma, contorno, borde=1.0):
    m = np.zeros(forma[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), borde)[:, :, None]


def borra(im, zonas, fuerza=3.0, radio=5):
    """Letras inventadas y cosas pequeñas: lo de dentro de cada rectángulo (x0, y0, x1, y1), por lo que lo rodea."""
    m = np.zeros(im.shape[:2], np.uint8)
    for x0, y0, x1, y1 in zonas:
        cv2.rectangle(m, (x0, y0), (x1, y1), 255, -1)
    base = cv2.GaussianBlur(im, (0, 0), 1.6)                       # sin el grano, para que el relleno no lo estire en rayas
    lim = cv2.inpaint(np.where(m[:, :, None] > 0, im, base), m, radio, cv2.INPAINT_TELEA).astype(np.float32)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 0.8)[:, :, None]
    return im * (1 - a) + (lim + grano(im.shape, fuerza)) * a


def funde(im, contorno, dx, dy):
    """Tapa un contorno con lo que hay a (dx, dy), fundido por gradientes (Poisson): para cielos, niebla o nieve en degradado."""
    im = np.clip(im, 0, 255).round().astype(np.uint8)   # seamlessClone solo entiende 8 bits, y quita() devuelve decimales
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno)).astype(np.int32)], 255)
    otro = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    x, y, w, h = cv2.boundingRect(m)
    return cv2.seamlessClone(otro, im, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)


def copia(im, contorno, dx, dy, borde=1.6):
    """Tapa un contorno con lo que hay a (dx, dy), tal cual y con el borde suave: donde lo de detrás se repite (un marco de ventana, un cristal, una valla) y un
    objeto oscuro toca el contorno, que en funde() mancharía."""
    im = im.astype(np.float32)
    m = mascara(im.shape, contorno, borde)
    otro = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    return im * (1 - m) + otro * m


def fondo(im, tapado, k=8):
    """La luz del fondo por detrás de lo tapado (máscara de 0 a 1): lo que lo rodea, hacia dentro (Laplace, en pequeño y con los lados de la plancha libres)."""
    H, W = im.shape[:2]
    chica = cv2.resize(cv2.GaussianBlur(im, (0, 0), k * 0.9), (W // k, H // k), interpolation=cv2.INTER_AREA)
    fuera = cv2.resize(cv2.dilate(tapado.astype(np.float32), np.ones((k + 1, k + 1))), (W // k, H // k), interpolation=cv2.INTER_AREA) < 0.02
    base = np.where(fuera[:, :, None], chica, chica[fuera].mean(0))
    for _ in range(6000):
        b = cv2.copyMakeBorder(base, 1, 1, 1, 1, cv2.BORDER_REPLICATE)
        base = np.where(fuera[:, :, None], chica, (b[:-2, 1:-1] + b[2:, 1:-1] + b[1:-1, :-2] + b[1:-1, 2:]) / 4)
    return cv2.resize(base, (W, H), interpolation=cv2.INTER_CUBIC)


def quita(im, contorno, dx, dy, ajeno=(), textura=14, borde=1.2):
    """Una pieza grande que sobra (una bota de más sobre la nieve): la luz sale de fondo() y la textura, de (dx, dy) más allá. Lo que toca y no es fondo (la pierna
    de al lado) va en ajeno, una lista de contornos: así no mancha el relleno, que es lo que hace funde()."""
    im = im.astype(np.float32)
    m = mascara(im.shape, contorno, borde)
    tapado = np.maximum.reduce([mascara(im.shape, c, 1.5)[:, :, 0] for c in (contorno, *ajeno)])
    fina = im - cv2.GaussianBlur(im, (0, 0), textura)
    fina = cv2.warpAffine(fina, np.float32([[1, 0, -dx], [0, 1, -dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT_101)
    return im * (1 - m) + (fondo(im, tapado) + fina) * m


def sube(im, cuanto, suelo):
    """El sujeto, por encima del subtítulo: la escena, cuanto px más arriba; por debajo de la fila suelo (de la plancha cruda), el primer plano se estira hasta
    el borde, sin escalón. Con 100–150 px no se nota en agua, madera o tela oscura."""
    H, W = im.shape[:2]
    y = np.arange(H, dtype=np.float32)
    y1 = suelo - cuanto
    v = np.where(y < y1, y + cuanto, suelo + (y - y1) * (H - 1 - suelo) / (H - 1 - y1))
    v = cv2.GaussianBlur(np.pad(v, 40, mode='reflect', reflect_type='odd')[:, None].astype(np.float32), (1, 0), sigmaX=0.1, sigmaY=14)[40:-40, 0]
    return cv2.remap(im, np.tile(np.arange(W, dtype=np.float32), (H, 1)), np.tile(v[:, None], (1, W)), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def a_contraluz(im, contorno, queda=0.3, borde=1.6):
    """Lo de dentro del contorno, casi en silueta: una cara que FLUX dibujó de perfil (en el canal no se ven)."""
    return im * (1 - mascara(im.shape, contorno, borde) * (1 - queda))
