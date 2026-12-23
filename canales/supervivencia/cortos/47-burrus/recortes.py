"""
Retoques de las planchas del corto 47, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/47-burrus/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/47-burrus/recortes.py houdini nina_cerca cadenas_cerca cadena salir hijos

houdini: en 1912 había coches de ahora aparcados en las dos orillas: las motas claras, fuera (una apertura), y queda la gente.
nina_cerca: el plano cercano de la niña, sin la pareja del fondo, que quedaba justo debajo del rótulo.
cadenas_cerca: el cuello, con sitio arriba para el rótulo.
cadena: solo la mano con la cadena; la caja de la que salía era pequeña, como de guardar ropa.
salir: la mano, por encima del subtítulo.
hijos: la etiqueta que inventó en la chaqueta, borrada, y los dos por encima del subtítulo.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoque import Corto, grano, mezcla, poligono  # noqa: E402

C = Corto('47-burrus')


def houdini():
    f = C.original('houdini').astype(np.float32)
    h, w = f.shape[:2]
    oscuro = cv2.GaussianBlur(cv2.morphologyEx(f, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), 1.6)
    trama = grano((h, w), 1, 3, 2.2) * 9 + grano((h, w), 1, 4, 1.0) * 6      # el bulto de la gente, que con la apertura quedaba liso
    z = np.maximum(poligono((h, w), [(0, 350), (60, 348), (130, 334), (240, 316), (300, 304), (300, 315), (235, 339), (175, 361), (92, 395), (0, 419)], 3),
                   poligono((h, w), [(572, 330), (664, 338), (664, 372), (572, 364)], 4))
    C.guarda('houdini', mezcla(f, oscuro * 1.05 + trama, z))


def nina_cerca():
    """El plano cercano de la niña sale de aquí y no de «cercas»: la pareja del fondo caía justo debajo de «Se va a morir»."""
    f = cv2.imread(os.path.join(C.img, 'nina.png')).astype(np.float32)
    h, w = f.shape[:2]
    xx = np.arange(w, dtype=np.float32)
    s = cv2.GaussianBlur(f, (0, 0), 3)
    X0, X1 = 290, 408
    iz, de = s[:, X0 - 16:X0].mean(1, keepdims=True), s[:, X1:X1 + 14].mean(1, keepdims=True)
    k = np.clip((xx - X0) / (X1 - X0), 0, 1)[None, :, None]
    fondo = cv2.GaussianBlur(iz * (1 - k) + de * k, (0, 0), 4) + grano((h, w), 4.0, 5, 0.9)
    limpio = mezcla(f, fondo, poligono((h, w), [(X0 + 3, 470), (X1 - 3, 470), (X1 - 3, 650), (400, 690), (290, 690), (X0 + 3, 650)], 4))
    z, ox, oy = 1.5, 0.2, 1.0
    a, b = w / z, h / z
    x, y = (w - a) * ox, (h - b) * oy
    C.guarda('nina_cerca', cv2.warpAffine(limpio, np.array([[z, 0, -x * z], [0, z, -y * z]], np.float32), (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))


def cadenas_cerca():
    """El cuello, para «le aprieta el cuello»: la misma plancha en espejo, más cerca y más abajo (el «Aviso 3» cabe por encima de la cabeza), y sin el foco, que quedaba debajo."""
    f = cv2.imread(os.path.join(C.img, 'cadenas.png')).astype(np.float32)
    h, w = f.shape[:2]
    xx = np.arange(w, dtype=np.float32)
    s = cv2.GaussianBlur(f, (0, 0), 6)
    X0, X1 = 60, 660
    iz, de = s[:, X0 - 40:X0].mean(1, keepdims=True), s[:, X1:X1 + 40].mean(1, keepdims=True)
    k = np.clip((xx - X0) / (X1 - X0), 0, 1)[None, :, None]
    fondo = cv2.GaussianBlur(iz * (1 - k) + de * k, (0, 0), 10) + grano((h, w), 2.3, 7, 0.7)
    zona = poligono((h, w), [(X0 + 40, -90), (X1 - 40, -90), (X1 - 40, 330), (X0 + 40, 330)], 28)
    cabeza = poligono((h, w), [(238, 420), (247, 330), (253, 274), (276, 234), (308, 205), (340, 190), (372, 184), (420, 198), (458, 230), (478, 270), (487, 330), (494, 420)], 3)
    m = zona * (1 - cabeza)
    limpio = mezcla(f, fondo, m)[:, ::-1]
    z, y = 1.15, -52
    x = (w - w / z) / 2
    C.guarda('cadenas_cerca', cv2.warpAffine(limpio, np.array([[z, 0, -x * z], [0, z, -y * z]], np.float32), (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))


def cadena():
    """La mano salía de una caja como las de guardar ropa, con tierra dentro: solo la mano, la cadena y el foco."""
    x, y, z = 104, 0, 720 / 506
    C.guarda('cadena', cv2.warpAffine(C.original('cadena').astype(np.float32), np.array([[z, 0, -x * z], [0, z, -y * z]], np.float32), (720, 1280), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))


def salir(sube=150):
    """La mano que baja a la fosa, por encima del subtítulo: la plancha entera, más arriba, y la pared de abajo sigue en espejo."""
    f = C.original('salir').astype(np.float32)
    C.guarda('salir', np.concatenate([f[sube:], f[-sube:][::-1]]))


def hijos():
    f = C.original('hijos')
    m = np.zeros(f.shape[:2], np.uint8)
    m[734:768, 196:236] = 255
    limpio = cv2.inpaint(f, m, 5, cv2.INPAINT_TELEA).astype(np.float32) + grano(f.shape[:2], 4.5, 9, 0.8)
    r = mezcla(f.astype(np.float32), limpio, cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.5))
    z, x, y = 1.22, 45, 264                                                  # más cerca y más arriba: el subtítulo caía en la cabeza del pequeño
    C.guarda('hijos', cv2.warpAffine(r, np.array([[z, 0, -x * z], [0, z, -y * z]], np.float32), (720, 1280), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n, 'retocada')
