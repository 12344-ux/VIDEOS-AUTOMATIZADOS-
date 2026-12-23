"""Retoques de las planchas del corto 43 (Lemons). Unos segundos.

  P=~/herramientas-videos/fastsdcpu/env/bin/python
  $P canales/supervivencia/cortos/43-lemons/recortes.py manos      # antes de ampliar: sobre la plancha cruda (la original se queda en crudas/)

manos: los dos guantes salieron con dedos de más (siete y seis) y uno, con un colgante. Lo que sobra se cambia por el agua de al lado.
"""
import os
import sys

import cv2
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
I = os.path.join(RAIZ, 'salidas/supervivencia/cortos/43-lemons/img/')


def cruda(n):
    """La plancha cruda (720 × 1280), siempre desde la copia de crudas/."""
    os.makedirs(I + 'crudas', exist_ok=True)
    if not os.path.exists(I + f'crudas/{n}.png'):
        cv2.imwrite(I + f'crudas/{n}.png', cv2.imread(I + n + '.png'))
    return cv2.imread(I + f'crudas/{n}.png')


def agua(im, contorno, limpio, borde=0.9, cerca=70):
    """Cambia lo de dentro del contorno por agua: el degradado de alrededor (un polinomio ajustado solo a lo que es agua) con el grano de un trozo limpio
    de la misma plancha, [x, y] de su esquina."""
    f = im.astype(np.float32)
    H, W = f.shape[:2]
    p = np.array(contorno, np.float32)
    x0, y0 = np.maximum(p.min(0) - cerca, 0).astype(int)
    x1, y1 = np.minimum(p.max(0) + cerca, [W, H]).astype(int)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(p * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    dentro = cv2.dilate(m, np.ones((5, 5), np.uint8))[y0:y1, x0:x1] > 0
    v = f[y0:y1, x0:x1]
    s = cv2.GaussianBlur(v, (0, 0), 2)
    es = cv2.erode((((s[..., 1] - s[..., 2]) > 14) & ~dentro).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0   # el agua es verdosa; los guantes, no
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u, w = (xx - (x0 + x1) / 2) / (x1 - x0) * 2, (yy - (y0 + y1) / 2) / (y1 - y0) * 2
    B = np.stack([u ** i * w ** j for i in range(4) for j in range(4 - i)], -1)
    fondo = np.zeros_like(v)
    for c in range(3):
        ok = es.copy()
        for _ in range(6):   # las motas y los brillos, fuera del ajuste
            k = np.linalg.lstsq(B[ok], s[..., c][ok], rcond=None)[0]
            r = s[..., c] - B @ k
            ok = es & (np.abs(r) < 2.2 * max(r[ok].std(), 0.6))
        fondo[..., c] = B @ k
    a, b = limpio
    t = f[b:b + y1 - y0, a:a + x1 - x0]
    grano = np.zeros_like(v)
    grano[:t.shape[0], :t.shape[1]] = t - cv2.GaussianBlur(t, (0, 0), 14)
    al = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), borde)[y0:y1, x0:x1, None]
    f[y0:y1, x0:x1] = v * (1 - al) + (fondo + grano) * al
    return np.clip(f, 0, 255).round().astype(np.uint8)


def manos():
    im = cruda('manos')
    # la izquierda: el dedo que salía por detrás del pulgar y el quinto de abajo
    im = agua(im, [(85, 430), (106, 446), (120, 478), (122, 505), (119, 523), (108, 532), (97, 540), (87, 550), (78, 561), (71, 571), (65, 581), (61, 591), (52, 603), (40, 617),
                   (27, 630), (14, 645), (4, 658), (0, 664), (-6, 664), (-6, 625), (12, 606), (27, 572), (41, 512), (54, 462), (67, 440)], (240, 980))
    im = agua(im, [(187, 722), (200, 723.5), (215, 726), (230, 728.5), (245, 730.5), (260, 732), (275, 732.5), (290, 732), (303, 730), (318, 734), (332, 752), (334, 774), (326, 792),
                   (305, 802), (281, 808), (240, 806), (200, 800), (186, 793), (163, 788), (170, 771), (177, 753), (182, 737)], (200, 980))
    # la derecha: el quinto de abajo y el colgante
    im = agua(im, [(524, 738), (529, 750), (534, 765), (538, 778), (543, 793), (532, 802), (508, 814), (483, 828), (461, 833), (444, 827), (433, 810), (433, 792), (441, 773),
                   (464, 753), (490, 744), (508, 740)], (300, 1000))
    im = agua(im, [(623, 848), (635, 849), (634, 880), (629, 896), (626, 926), (608, 953), (589, 951), (578, 933), (588, 915), (604, 907), (612, 892), (619, 874)], (260, 990), cerca=50)
    cv2.imwrite(I + 'manos.png', im)


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n)
