"""
Retoque de las planchas del corto 39, antes de ampliarlas (salidas/supervivencia/cortos/39-leach/img/; las originales quedan en img/crudas/).

  publico   en 1911, una mujer salió mirando un teléfono: fuera, con el traje oscuro que tiene detrás
  roca      el barril parecía un tubo abierto: la tapa de acero, con sus remaches, detrás del agua
  remolino  el agua de «espuma» sin el barril, para que gire en anillos y el barril, entero, encima (barril_frente.png y sombra_frente.png)

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/39-leach/recortes.py [publico roca remolino]
"""
import os
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '39-leach', 'img')
CENTRO, LADO = (361.5, 661.5), 1120          # el centro del remolino en la plancha de 720 × 1280 y el lado del recorte del barril, a 1080 × 1920
# El barril de «espuma» (sin la espuma que lo rodea), en la plancha de 720 × 1280: lo usa también caida.py
SILUETA = [(272, 372), (275, 361), (290, 344), (312, 331), (340, 326), (370, 326), (400, 330), (428, 341), (450, 357), (462, 374), (478, 383), (489, 396), (491, 415), (485, 438), (477, 451), (466, 450), (464, 470), (465, 640), (465, 880),
           (481, 898), (494, 915), (500, 935), (500, 950), (496, 962), (479, 978), (454, 991), (424, 999), (380, 1000), (340, 998), (301, 989), (271, 977), (242, 958), (227, 950), (220, 941), (220, 930), (225, 912), (239, 896), (259, 878),
           (259, 830), (261, 760), (262, 700), (265, 640), (266, 560), (269, 500), (273, 452), (263, 451), (251, 439), (247, 420), (248, 396), (251, 381), (262, 375)]


def mascara(im, puntos, borde):
    m = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(m, [np.int32(puntos)], 1)
    return cv2.GaussianBlur(m, (0, 0), borde)[:, :, None]


def publico(im):
    m = mascara(im, [(445, 921), (476, 921), (480, 934), (482, 947), (474, 953), (462, 958), (455, 966), (444, 962), (443, 940)], 1.6)
    ruido = np.random.default_rng(39).normal(0, 2.2, im.shape[:2])[:, :, None]
    return im * (1 - m) + (np.array([20, 15, 13], np.float32) + ruido) * m


def roca(im):
    m = mascara(im, [(168, 742), (184, 712), (211, 689), (250, 673), (293, 667), (338, 673), (374, 688), (402, 712), (419, 738), (428, 772), (424, 800), (168, 800), (160, 772)], 1.5)
    alto, ancho = im.shape[:2]
    y, x = np.mgrid[0:alto, 0:ancho].astype(np.float32)
    azar = np.random.default_rng(39)
    manchas = sum(a * cv2.resize(azar.normal(0, 1, (alto // p, ancho // p)).astype(np.float32), (ancho, alto), interpolation=cv2.INTER_CUBIC) for a, p in ((5.0, 40), (4.0, 14), (2.5, 4)))
    luz = 44 + 0.20 * (y - 667) + 16 * np.exp(-((x - 350) / 70) ** 2) + manchas                      # en sombra, bajo el aro; más clara hacia el agua
    tapa = luz[:, :, None] * np.array([0.86, 1.08, 1.0], np.float32) + azar.normal(0, 3, (alto, ancho))[:, :, None]
    remaches = np.zeros((alto, ancho), np.float32)
    for a in np.linspace(3.55, 5.9, 8):                                          # los remaches, por dentro del borde
        c = (int(round((294 + 108 * np.cos(a)) * 8)), int(round((786 + 98 * np.sin(a)) * 8)))
        cv2.circle(remaches, (c[0] + 8, c[1] + 14), 32, -0.55, -1, cv2.LINE_AA, 3)
        cv2.circle(remaches, c, 26, 0.45, -1, cv2.LINE_AA, 3)
    tapa = tapa * (1 + cv2.GaussianBlur(remaches, (0, 0), 0.9)[:, :, None])
    agua = np.clip((cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 0.8).astype(np.float32) - 46) / 40, 0, 1)[:, :, None]     # lo claro (agua y astillas) queda delante
    k = m * (1 - agua) * np.clip((800 - y) / 50, 0, 1)[:, :, None]
    return im * (1 - k) + tapa * k


def remolino():
    """El remolino es redondo: debajo del barril va la misma agua, girada un cuarto de vuelta, y en el centro, que casi siempre tapa el barril, un trozo de la de la derecha."""
    im = cv2.imread(os.path.join(IMG, 'espuma.png'))
    cx, cy = CENTRO
    m = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(m, [np.int32(SILUETA)], 1)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))                # con la espuma pegada al barril
    y, x = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
    dx, dy = x - cx, y - cy
    k = np.clip((np.hypot(dx, dy) - 172) / 36, 0, 1)[:, :, None]
    girada = cv2.remap(im, cx - dy, cy + dx, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    centro = cv2.remap(im, 606 + dx * 0.54, 640 + dy * 0.54, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    agua = centro * (1 - k) + girada * k
    a = cv2.GaussianBlur(m, (0, 0), 9)[:, :, None]
    cv2.imwrite(os.path.join(IMG, 'remolino.png'), np.clip(im * (1 - a) + agua * a, 0, 255).astype(np.uint8))
    # El barril, recortado de la plancha ya ampliada, en un lienzo cuadrado centrado en su eje
    grande = cv2.imread(os.path.join(IMG, 'espuma_1920.png'))
    if grande is None:
        grande = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    m = np.zeros(grande.shape[:2], np.float32)
    cv2.fillPoly(m, [np.int32(np.float32(SILUETA) * 1.5 * 8)], 1, cv2.LINE_AA, 3)
    m = np.clip(cv2.GaussianBlur(m, (0, 0), 1.8) * 1.5 - 0.5, 0, 1)
    M = np.float32([[1, 0, LADO / 2 - cx * 1.5], [0, 1, LADO / 2 - cy * 1.5]])
    barril = cv2.warpAffine(np.dstack([grande, (m * 255).astype(np.uint8)]), M, (LADO, LADO))
    cv2.imwrite(os.path.join(IMG, 'barril_frente.png'), barril)
    sombra = cv2.resize(cv2.GaussianBlur(barril[:, :, 3], (0, 0), 16), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(IMG, 'sombra_frente.png'), np.dstack([np.full(sombra.shape + (3,), 8, np.uint8), (sombra * 0.62).astype(np.uint8)]))
    for viejo in ('remolino.jpg', 'remolino_1920.png'):
        if os.path.exists(os.path.join(IMG, viejo)):
            os.remove(os.path.join(IMG, viejo))
    print('remolino, barril_frente y sombra_frente')


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for n in sys.argv[1:] or ['publico', 'roca', 'remolino']:
        if n == 'remolino':
            remolino()
            continue
        cruda, buena = os.path.join(IMG, 'crudas', n + '.png'), os.path.join(IMG, n + '.png')
        if not os.path.exists(cruda):
            os.rename(buena, cruda)
        cv2.imwrite(buena, np.clip(globals()[n](cv2.imread(cruda)), 0, 255).astype(np.uint8))
        for viejo in (n + '.jpg', n + '_1920.png'):
            if os.path.exists(os.path.join(IMG, viejo)):
                os.remove(os.path.join(IMG, viejo))
        print('retocada', n)


if __name__ == '__main__':
    main()
