"""Retoques de las planchas del corto 43 (Lemons). Unos segundos.

  P=~/herramientas-videos/fastsdcpu/env/bin/python
  $P canales/supervivencia/cortos/43-lemons/recortes.py manos trepa nada ovillo      # antes de ampliar: sobre la plancha cruda (la original se queda en crudas/)

manos: los dos guantes salieron con dedos de más (siete y seis) y uno, con un colgante. Lo que sobra se cambia por el agua de al lado.
trepa y ovillo: los guantes, claros, pasan a negros como en las demás; y dos letras inventadas del casco, fuera.
nada: arriba se veía la superficie, con luz de día, y los hierros, al sol. A cien metros: sin superficie, a oscuras y en frío.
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


def tapa(im, x0, y0, x1, y1, grano=2.4):
    """Una marca pequeña: se rellena con lo de su borde y el grano de la plancha."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.rectangle(m, (x0, y0), (x1, y1), 255, -1)
    f = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA).astype(np.float32)
    r = cv2.GaussianBlur(np.random.default_rng(43).normal(0, 1, m.shape).astype(np.float32), (0, 0), 0.8)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.5)[..., None]
    return np.clip(im * (1 - a) + (cv2.GaussianBlur(f, (0, 0), 2) + (r / r.std() * grano)[..., None]) * a, 0, 255).round().astype(np.uint8)


def negro(im, contorno, fuerza=0.30):
    """Un guante, de cuero negro: su misma luz, sin color y mucho más oscura."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    l = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    return np.clip(im * (1 - a) + l * fuerza * np.array([1.10, 1.08, 0.94], np.float32) * a + 3 * a, 0, 255).round().astype(np.uint8)


def trepa():
    im = tapa(cruda('trepa'), 364, 521, 400, 545)
    im = negro(im, [(184, 813), (196, 804), (210, 801), (225, 802), (236, 807), (243, 818), (252, 834), (254, 852), (246, 864), (235, 862), (232, 878), (229, 887), (214, 888), (208, 895), (202, 890),
                    (190, 890), (178, 884), (170, 873), (166, 861), (162, 850), (164, 839), (173, 830), (181, 824)])
    im = negro(im, [(494, 832), (501, 822), (514, 819), (527, 820), (539, 824), (550, 833), (558, 845), (564, 858), (566, 873), (558, 882), (547, 888), (541, 900), (524, 908), (513, 904), (502, 893),
                    (496, 882), (493, 866), (476, 864), (474, 854), (487, 842)])
    cv2.imwrite(I + 'trepa.png', im)


def nada():
    im = cruda('nada').astype(np.float32)
    H, W = im.shape[:2]
    y, x = np.mgrid[:H, :W].astype(np.float32)
    l = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None]
    frio = (im * 0.45 + l * 0.55) * np.array([1.02, 0.92, 0.62], np.float32)
    hondo = np.clip((y - 150) / 330, 0, 1) ** 1.5   # arriba, negro: ni superficie ni cielo
    luz = 0.50 + 0.55 * np.exp(-(((x - 370) / 330) ** 2 + ((y - 900) / 260) ** 2))   # solo la del casco, delante
    out = frio * (hondo * luz)[..., None] + np.array([15, 13, 5], np.float32) * (1 - 0.6 * hondo[..., None])
    r = cv2.GaussianBlur(np.random.default_rng(43).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)
    out += (r / r.std() * 1.6 * (1 - hondo))[..., None]
    cv2.imwrite(I + 'nada.png', np.clip(out, 0, 255).round().astype(np.uint8))


def ovillo():
    im = negro(cruda('ovillo'), [(494, 868), (506, 856), (518, 846), (514, 830), (521, 817), (536, 816), (549, 826), (558, 840), (552, 854), (541, 862), (522, 868), (506, 872)], 0.5)
    im = negro(im, [(158, 806), (180, 798), (194, 803), (197, 820), (194, 840), (184, 841), (175, 832), (160, 828)], 0.55)
    cv2.imwrite(I + 'ovillo.png', im)


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n)
