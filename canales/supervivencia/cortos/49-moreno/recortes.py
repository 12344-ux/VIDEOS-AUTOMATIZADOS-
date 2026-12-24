"""
Retoques de las planchas del corto 49, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/49-moreno/img/crudas/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/49-moreno/recortes.py gancho navidad hermanos guante dormido mano enfermera mejilla camina

gancho: 130 píxeles más abajo, para que el título no tape la gorra ni las manos (por arriba solo hay cielo y el cable, que siguen en espejo).
navidad: sin la etiqueta de letras inventadas del árbol, con las ramas de al lado encima.
hermanos: los limpiacristales salieron curvos, como hoces; se borran y se dibujan rectos, con su goma y su mango.
guante: tenía cinco dedos además del pulgar; el de abajo se tapa con el tubo que sigue por debajo, y se le pone la sombra de la mano.
dormido: 120 píxeles más abajo, con la pared de arriba estirada, para que «18 días» no tape la bolsa del suero.
mano: 130 píxeles más arriba, para que el subtítulo no tape los dedos.
enfermera: sin las letras inventadas de la pulsera.
mejilla: lo mismo, en las dos pulseras, y lo poco que asomaba de la cara de Rosario, a oscuras.
camina: 170 píxeles más arriba, por el subtítulo; y camina_solo, la misma sin el niño, para el primer plano: aparece justo cuando la voz dice «Y tuvo otro hijo».
"""
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoques import Planchas, a_contraluz, borra, copia, grano, mascara, quita, sube  # noqa: E402

P = Planchas(__file__)


def gancho():
    im = P.cruda('gancho')
    P.guarda('gancho', cv2.copyMakeBorder(im, 130, 0, 0, 0, cv2.BORDER_REFLECT_101)[:im.shape[0]])


def navidad():
    P.guarda('navidad', copia(P.cruda('navidad'), [(287, 716), (340, 716), (341, 745), (287, 745)], 58, -34, borde=3.0))


def limpiacristales(im, c, giro, mano, largo=36):
    """Una regleta recta de limpiar cristales: la barra de metal con su goma arriba, centrada en c y girada, y el cuello hasta la mano."""
    K, h, w = 8, *im.shape[:2]
    x0, y0 = int(min(c[0] - largo, mano[0]) - 14), int(c[1] - 22)
    x1, y1 = int(c[0] + largo + 14), int(mano[1] + 10)
    capa, tapa = np.zeros(((y1 - y0) * K, (x1 - x0) * K, 3), np.uint8), np.zeros(((y1 - y0) * K, (x1 - x0) * K), np.uint8)
    u = np.array([math.cos(math.radians(giro)), math.sin(math.radians(giro))])
    v = np.array([-u[1], u[0]])                                     # hacia abajo

    def pinta(puntos, color):
        q = np.array([[(x - x0) * K, (y - y0) * K] for x, y in puntos], np.int32)
        cv2.fillPoly(capa, [q], color, cv2.LINE_AA)
        cv2.fillPoly(tapa, [q], 255, cv2.LINE_AA)

    def banda(a, b, la, lb, color):
        pinta([c + u * -la + v * a, c + u * la + v * a, c + u * lb + v * b, c + u * -lb + v * b], color)
    c, m = np.array(c, float), np.array(mano, float)
    pinta([c - u * 5 + v * 2, c + u * 5 + v * 2, m + u * 3.4, m - u * 3.4], (62, 64, 62))
    banda(-4.6, -2.4, largo, largo, (34, 32, 30))                    # la goma, contra el cristal
    banda(-2.6, 3.4, largo - 1, largo - 1, (120, 128, 126))          # la barra
    banda(-2.0, -0.4, largo - 1.5, largo - 1.5, (206, 214, 214))     # su brillo
    banda(2.2, 3.4, largo - 1, largo - 1, (66, 70, 70))
    capa = cv2.resize(capa, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32)
    a = cv2.GaussianBlur(cv2.resize(tapa, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 0.55)[:, :, None]
    im = im.astype(np.float32)
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a) + (cv2.GaussianBlur(capa, (0, 0), 0.55) + grano(capa.shape, 4.0)) * a
    return im


def hermanos():
    im = P.cruda('hermanos')
    im = quita(im, [(163, 526), (176, 523), (198, 521), (207, 511), (225, 517), (225, 529), (213, 541), (205, 542), (197, 548), (184, 548), (172, 541)], 0, -36)
    im = quita(np.clip(im, 0, 255).astype(np.uint8), [(504, 516), (512, 513), (521, 526), (532, 532), (547, 533), (548, 542), (537, 550), (521, 548), (511, 537)], 0, -36)
    P.guarda('hermanos', limpiacristales(limpiacristales(im, (203, 529), -9, (210, 549)), (531, 532), 4, (529, 550)))


def guante():
    im = P.cruda('guante')
    dedo = [(364, 652), (376, 641), (400, 652), (440, 661), (490, 664), (540, 657), (582, 640), (586, 700), (580, 752), (530, 750), (470, 744), (410, 722), (368, 694)]
    r = copia(im, dedo, 5, 116, borde=2.2)
    s = mascara(im.shape, [(372, 640), (440, 656), (540, 652), (584, 634), (584, 668), (540, 684), (440, 688), (372, 668)], 9) * mascara(im.shape, dedo, 2)
    P.guarda('guante', r * (1 - 0.55 * s))


def dormido():
    im = P.cruda('dormido')
    h, w, baja, pared = *im.shape[:2], 120, 26
    arriba = cv2.resize(im[:pared], (w, pared + baja), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    liso = cv2.GaussianBlur(arriba, (0, 0), 7)                       # sin el grano estirado: el suyo, nuevo
    k = np.linspace(1, 0, pared + baja)[:, None, None] ** 0.5
    arriba = arriba * (1 - k) + (liso + grano(liso.shape, 5.0)) * k
    P.guarda('dormido', np.vstack([arriba, im[pared:h - baja].astype(np.float32)]))


def mano():
    P.guarda('mano', sube(P.cruda('mano'), 130, 1000))


def enfermera():
    P.guarda('enfermera', borra(P.cruda('enfermera'), [(382, 855, 411, 867)]))


def mejilla():
    im = borra(P.cruda('mejilla'), [(371, 888, 402, 913), (413, 882, 424, 907)])
    im = copia(im, [(346, 850), (380, 851), (402, 846), (416, 840), (424, 846), (424, 868), (404, 869), (380, 876), (346, 881)], -3, -31, 2.2)   # la segunda pulsera, gris y con letras: piel
    cara = [(421, 594), (440, 574), (470, 557), (494, 536), (502, 546), (494, 590), (482, 622), (462, 634), (458, 612), (444, 608), (432, 614), (421, 618)]
    P.guarda('mejilla', a_contraluz(im, cara, 0.45, 5))


def camina():
    im = P.cruda('camina')
    nino = [(377, 822), (379, 836), (378, 848), (383, 860), (392, 866), (394, 902), (401, 910), (403, 932), (408, 950), (408, 966), (420, 972), (426, 976), (440, 975), (442, 950), (441, 930), (444, 918),
            (442, 900), (440, 878), (446, 882), (450, 894), (460, 896), (464, 886), (450, 868), (448, 858), (440, 846), (431, 840), (435, 828), (432, 815), (423, 806), (408, 806), (398, 815), (396, 832), (393, 832), (391, 823)]
    P.guarda('camina', sube(im, 170, 1040))
    P.guarda('camina_solo', sube(quita(im, nino, 66, 2), 170, 1040))


if __name__ == '__main__':
    P.lanza(globals())
