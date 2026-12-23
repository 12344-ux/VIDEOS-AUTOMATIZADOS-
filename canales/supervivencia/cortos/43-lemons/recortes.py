"""Retoques de las planchas del corto 43 (Lemons). Unos segundos.

  P=~/herramientas-videos/fastsdcpu/env/bin/python
  $P canales/supervivencia/cortos/43-lemons/recortes.py manos trepa nada ovillo pantalla robot rescate casco baja campana      # antes de ampliar: sobre la plancha cruda (la original se queda en crudas/)

manos: los dos guantes salieron con dedos de más (siete y seis) y uno, con un colgante. Lo que sobra se cambia por el agua de al lado.
trepa y ovillo: los guantes, claros, pasan a negros como en las demás; y dos letras inventadas del casco, fuera.
nada: arriba se veía la superficie, con luz de día, y los hierros, al sol. A cien metros: sin superficie, a oscuras y en frío.
robot, rescate y manos: arriba asomaban las olas de la superficie, que está a cien metros: a oscuras. En baja y campana, sin desenfocar: por arriba baja el cable.
casco: un guante con seis dedos (se le quita el de fuera) y una ranura suelta en el suelo.
pantalla: el buzo de la pantalla salió con tres brazos y, en el cristal, media cara. De ahí salen dos planchas: pantalla (sin brazos a la izquierda: el que se levanta va aparte, en
  pantalla_mano_frente.png, para que se mueva, escenas/pantalla.html) y pantalla_quieta (el brazo, ya caído: el minuto 25).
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
    cv2.imwrite(I + 'manos.png', sin_superficie(im, 260))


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


def mascara(forma, contorno, borde=1.0):
    m = np.zeros(forma[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), borde)


def funde(im, contorno, dx, dy):
    """Tapa un contorno con lo que hay a (dx, dy), fundido por gradientes (Poisson), como en el corto 31."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno)).astype(np.int32)], 255)
    otro = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    x, y, w, h = cv2.boundingRect(m)
    return cv2.seamlessClone(otro, im, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)


BRAZO = [(257, 500), (261, 492), (265, 483), (271, 480), (276, 477), (282, 476), (286, 482), (287, 495), (288, 512), (293, 524), (299, 535), (303, 550), (304, 565), (307, 576), (308, 585),
         (302, 594), (293, 600), (284, 598), (279, 590), (278, 578), (276, 562), (274, 548), (269, 540), (264, 528), (258, 515)]


def pantalla():
    im = cruda('pantalla')
    f = im.astype(np.float32)
    H, W = im.shape[:2]
    y, x = np.mgrid[:H, :W].astype(np.float32)
    # el cristal, oscuro y con un reflejo: ni ojos ni cara
    r = np.hypot((x - 376.5) / 33.5, (y - 531) / 33.5)
    a = np.clip((1.0 - r) / 0.10, 0, 1)[..., None]
    vidrio = np.array([40, 44, 22], np.float32) * (0.55 + 0.45 * np.clip((y - 500) / 64, 0, 1))[..., None]
    brillo = np.exp(-(((x - 360) / 9) ** 2 + ((y - 513) / 5) ** 2))[..., None] * np.array([70, 80, 60], np.float32)
    g = cv2.GaussianBlur(np.random.default_rng(43).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)[..., None]
    f = f * (1 - a) + (vidrio + brillo + g / g.std() * 5) * a
    im = np.clip(f, 0, 255).round().astype(np.uint8)
    # el brazo levantado, aparte y a 1080 x 1920, con su borde suave
    al = mascara(im.shape, BRAZO, 0.9)
    grande = lambda v: cv2.resize(v, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(I + 'pantalla_mano_frente.png', np.dstack([grande(im), np.clip(grande(al) * 255, 0, 255).astype(np.uint8)]))
    # sin él: el agua y la viga de detrás
    ancho = cv2.dilate((al > 0.02).astype(np.uint8), np.ones((9, 9), np.uint8))
    c = max(cv2.findContours(ancho, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0]
    quieta = funde(im, c, -55, -37)
    cv2.imwrite(I + 'pantalla_quieta.png', quieta)
    # y para el minuto 22, sin el que descansa a la izquierda (si no, serían tres): cada columna pasa del agua de encima al fondo de debajo
    xs = np.arange(222, 309)
    arriba = np.interp(xs, [222, 232, 252, 260, 277, 294, 308], [615, 616, 614, 611, 599, 588, 585]) - 2
    abajo = np.interp(xs, [222, 240, 252, 263, 280, 293, 308], [652, 652, 650, 646, 638, 633, 632]) + 2
    s = cv2.GaussianBlur(quieta.astype(np.float32), (0, 0), 2.0)
    viva = quieta.astype(np.float32)
    ct = np.array([s[int(t) - 7:int(t) - 1, i].mean(0) for i, t in zip(xs, arriba)])
    cb = np.array([s[int(b) + 1:int(b) + 6, i].mean(0) for i, b in zip(xs, abajo)])
    ct, cb = [cv2.GaussianBlur(v[None], (0, 0), 6)[0] for v in (ct, cb)]
    for k, i in enumerate(xs):
        t, b = arriba[k], abajo[k]
        j = np.arange(int(t), int(b) + 1)
        u = np.clip((j - t) / (b - t), 0, 1)
        u = (u * u * (3 - 2 * u))[:, None]
        viva[j, i] = ct[k] * (1 - u) + cb[k] * u + (g / g.std() * 6.5)[j, i]
    al = mascara(im.shape, [(226, 612), (252, 611), (261, 608), (278, 596), (293, 588), (297, 598), (302, 616), (306, 634), (293, 636), (264, 649), (252, 653), (240, 655), (226, 655)], 1.6)[..., None]
    cv2.imwrite(I + 'pantalla.png', np.clip(quieta * (1 - al) + viva * al, 0, 255).round().astype(np.uint8))


def sin_superficie(im, hasta):
    im = im.astype(np.float32)
    H, W = im.shape[:2]
    u = np.clip(np.arange(H, dtype=np.float32) / hasta, 0, 1)[:, None, None]
    u = u * u * (3 - 2 * u)
    liso = cv2.GaussianBlur(im, (0, 0), 28)                     # sin el dibujo de las olas, y a oscuras
    r = np.random.default_rng(43).normal(0, 2.2, (H, W, 1)).astype(np.float32)
    return np.clip((liso * 0.45 + r) * (1 - u) + im * u, 0, 255).round().astype(np.uint8)


def a_oscuras(im, hasta, queda=0.16):
    im = im.astype(np.float32)
    u = np.clip(np.arange(im.shape[0], dtype=np.float32) / hasta, 0, 1)[:, None, None]
    u = u * u * (3 - 2 * u)
    luz = np.clip((im[..., 2:3] - 150) / 60, 0, 1)              # las bombillas no se apagan
    return np.clip(im * np.maximum(queda + (1 - queda) * u, luz), 0, 255).round().astype(np.uint8)


def robot():
    cv2.imwrite(I + 'robot.png', sin_superficie(cruda('robot'), 300))


def rescate():
    cv2.imwrite(I + 'rescate.png', sin_superficie(cruda('rescate'), 330))


def casco():
    im = cruda('casco')
    im = funde(im, [(329, 994), (430, 994), (430, 1021), (329, 1021)], 0, 34)
    # el dedo: por gradientes se quedaba su sombra con forma de dedo, y el suelo copiado no casaba. Cada fila sigue el color que trae por la izquierda y se apaga al llegar al guante
    f = im.astype(np.float32)
    H, W = im.shape[:2]
    s = cv2.GaussianBlur(f, (0, 0), 5)
    izq = cv2.GaussianBlur(s[:, 96:116].mean(1, keepdims=True), (1, 0), sigmaX=0.1, sigmaY=9)
    x = np.arange(W, dtype=np.float32)[None, :, None]
    u = np.clip((x - 112) / 62, 0, 1)
    grano = f - cv2.GaussianBlur(f, (0, 0), 3)                   # la textura del suelo de más abajo
    grano = cv2.warpAffine(grano, np.float32([[1, 0, 40], [0, 1, -60]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    suelo = izq * (1 - np.float32([0.60, 0.70, 0.78]) * u * u * (3 - 2 * u)) + np.clip(grano, -14, 14) * (0.8 - 0.4 * u)
    m = mascara(im.shape, [(118, 950), (135, 951), (150, 954), (166, 955), (172, 962), (174, 985), (173, 1010), (176, 1030), (182, 1042), (160, 1050), (132, 1036), (116, 995)], 3.0)[..., None]
    im = np.clip(f * (1 - m) + suelo * m, 0, 255).round().astype(np.uint8)
    cv2.imwrite(I + 'casco.png', im)


def baja():
    cv2.imwrite(I + 'baja.png', a_oscuras(cruda('baja'), 460))


def campana():
    cv2.imwrite(I + 'campana.png', a_oscuras(cruda('campana'), 300, 0.22))


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n)
