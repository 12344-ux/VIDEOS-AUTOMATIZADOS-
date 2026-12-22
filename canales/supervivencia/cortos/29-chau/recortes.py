"""
Retoques de las planchas del corto 29, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/29-chau/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/29-chau/recortes.py orilla [otra…]

orilla: el libro de la mano, con una cruz en vez del título inventado: es una Biblia.
siluetas, arcos: solo siluetas, sin los pantalones cortos que les puso la plancha.
barco: fuera la barca que flotaba delante de la proa: iban solos.
kayak: fuera la punta de remo que le salía por el hombro izquierdo.
nado: fuera el hombre que esperaba en la orilla: iba solo.
vapor: fuera la lancha a motor y las bolas de radar: es 1880.
bote: fuera las letras inventadas del casco.
regalos: los cuatro niños, en silueta: les puso ropa de ahora, y es 1880.
flecha: la flecha y el roto de la tapa, dibujados con su madera, su cordel y su grano (para escenas/flecha.html).
nino: el brazo que tensa el arco, doblado (salió estirado, con los brazos en cruz).
"""
import os
import shutil
import sys

import cv2
import numpy as np

SAL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../salidas/supervivencia/cortos/29-chau'))
IMG, FLUX = os.path.join(SAL, 'img'), os.path.join(SAL, 'flux')


def original(n):
    a, b = os.path.join(IMG, n + '.png'), os.path.join(FLUX, n + '.png')
    if not os.path.exists(b):
        os.makedirs(FLUX, exist_ok=True)
        shutil.copy(a, b)
    return cv2.imread(b)


def guarda(n, im):
    cv2.imwrite(os.path.join(IMG, n + '.png'), im)
    for s in ('_1920.png', '.jpg'):   # que se amplíe otra vez
        if os.path.exists(os.path.join(IMG, n + s)):
            os.remove(os.path.join(IMG, n + s))


def orilla():
    im = original('orilla')
    x0, y0, w, h, k = 210, 500, 100, 110, 10          # se dibuja diez veces más grande
    g = cv2.resize(im[y0:y0 + h, x0:x0 + w], (w * k, h * k), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    tapa = np.zeros(g.shape[:2], np.uint8)
    cv2.fillPoly(tapa, [np.array([[160, 450], [377, 236], [660, 590], [516, 726], [462, 664], [424, 604], [388, 590], [352, 628], [300, 582], [262, 572]])], 255)
    a = cv2.GaussianBlur(tapa.astype(np.float32) / 255, (0, 0), 7)[..., None]
    y, x = np.mgrid[0:h * k, 0:w * k].astype(np.float32)
    luz = (1.05 - 0.00045 * (x + y - 600))[..., None]
    g = g * (1 - a) + np.array([124, 68, 24], np.float32) * luz * a
    cruz = np.zeros(g.shape[:2], np.uint8)
    c, u, v = np.array([398, 470]), np.array([0.627, 0.779]), np.array([0.779, -0.627])   # el centro, y los ejes del libro
    for p, q in ((c - 88 * u, c + 132 * u), (c - 30 * u - 72 * v, c - 30 * u + 72 * v)):
        cv2.line(cruz, tuple(int(t) for t in p), tuple(int(t) for t in q), 255, 24, cv2.LINE_AA)
    b = cv2.GaussianBlur(cruz.astype(np.float32) / 255, (0, 0), 4)[..., None] * 0.92
    g = g * (1 - b) + np.array([118, 190, 222], np.float32) * b
    p = cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA)
    m = cv2.resize(np.maximum(a, b)[..., 0], (w, h), interpolation=cv2.INTER_AREA)[..., None]
    p += np.random.default_rng(1).normal(0, 3.0, (h, w))[..., None] * m
    im[y0:y0 + h, x0:x0 + w] = np.clip(p, 0, 255).astype(np.uint8)
    guarda('orilla', im)


def a_negro(im, x0, y0, x1, y1, claro, oscuro, tinta=(16, 13, 11)):
    """Lo que en ese recuadro es más oscuro que «claro» se vuelve una silueta (del todo, bajo «oscuro»); la arena no se toca."""
    z = im[y0:y1, x0:x1].astype(np.float32)
    li = cv2.GaussianBlur(z @ np.array([0.114, 0.587, 0.299], np.float32), (0, 0), 0.8)
    k = np.clip((claro - li) / (claro - oscuro), 0, 1)
    n, et, st, _ = cv2.connectedComponentsWithStats((li < (claro + oscuro) / 2).astype(np.uint8))   # solo las personas: ni las sombras de la arena ni la orilla del bosque
    alta = [i for i in range(1, n) if st[i, cv2.CC_STAT_HEIGHT] > 0.35 * (y1 - y0) and st[i, cv2.CC_STAT_WIDTH] < 0.45 * (x1 - x0)]
    k *= cv2.GaussianBlur(cv2.dilate(np.isin(et, alta).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 0.8)
    borde = np.minimum.outer(np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]), np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1])) / 6
    k = (k * np.clip(borde, 0, 1))[..., None]
    im[y0:y1, x0:x1] = np.clip(z * (1 - k) + np.array(tinta, np.float32) * k, 0, 255).astype(np.uint8)


def siluetas():
    im = original('siluetas')
    a_negro(im, 228, 617, 572, 722, 128, 96)
    guarda('siluetas', im)


def tapa(im, zona, dx, dy=0, borde=1.5):
    """Tapa un polígono con lo que hay a (dx, dy) de él, fundido por el borde (el mar de al lado, a la misma altura: el mismo tamaño de ola)."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(zona).astype(np.int32)], 255)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), borde)[..., None]
    return im * (1 - a) + np.roll(im, (-dy, -dx), axis=(0, 1)) * a


def arcos():
    im = original('arcos')
    a_negro(im, 150, 556, 610, 775, 104, 74, tinta=(38, 40, 36))
    # Entre las piernas del de la izquierda, arena: el bajo del pantalón hacía escalón.
    hueco = np.array([[205, 436], [238, 470], [276, 512], [304, 556], [308, 580], [146, 580], [148, 556], [166, 500], [186, 458]]) / 4 + (190, 560)
    im = tapa(im, hueco, 0, 31, borde=0.7)
    guarda('arcos', np.clip(im, 0, 255).astype(np.uint8))


def barco():
    im = original('barco')
    izq = np.array([[474, 207], [492, 207], [492, 376], [470, 380], [450, 392], [416, 404], [384, 344], [368, 286], [440, 246]]) / 2 + (120, 380)
    der = np.array([[490, 207], [510, 207], [532, 252], [622, 294], [622, 340], [598, 418], [566, 416], [528, 396], [508, 380], [490, 376]]) / 2 + (120, 380)
    im = tapa(tapa(im, izq, -61), der, 68)
    im = tapa(im, [[346, 486], [388, 486], [382, 502], [366, 516], [352, 502]], -28, borde=3)   # el reflejo del foco, seguido
    guarda('barco', np.clip(im, 0, 255).astype(np.uint8))


def kayak():
    im = original('kayak')
    zona = np.array([[528, 288], [592, 292], [650, 334], [622, 370], [570, 356], [524, 336]]) / 4 + (160, 610)
    guarda('kayak', np.clip(tapa(im, zona, -34), 0, 255).astype(np.uint8))


def nino():
    im = original('nino').astype(np.float32)
    o, k = np.array([260, 560]), 6                         # las medidas, sobre un recorte seis veces más grande
    for zona, dx in (([[684, 496], [884, 486], [884, 548], [824, 566], [684, 570]], 34), ([[466, 170], [500, 146], [796, 498], [760, 522]], 13),
                     ([[716, 556], [748, 574], [602, 742], [578, 730]], 13)):
        im = tapa(im, np.array(zona) / k + o, dx, borde=0.8)
    h, w = 190, 180
    g = cv2.resize(im[o[1]:o[1] + h, o[0]:o[0] + w], (w * k, h * k), interpolation=cv2.INTER_CUBIC)
    m = np.zeros(g.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array([[538, 478], [560, 484], [612, 494], [682, 514], [700, 526], [698, 540], [680, 550], [560, 558]])], 255)   # el codo doblado, la mano en la mejilla
    b = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)[..., None]
    g = g * (1 - b) + np.array([26, 20, 30], np.float32) * b
    m[:] = 0
    cv2.line(m, (474, 150), (566, 494), 255, 5, cv2.LINE_AA)     # la cuerda, tensada hasta ella
    b = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.5)[..., None] * 0.7
    g = g * (1 - b) + np.array([40, 62, 84], np.float32) * b
    im[o[1]:o[1] + h, o[0]:o[0] + w] = cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA)
    guarda('nino', np.clip(im, 0, 255).astype(np.uint8))


def cose(im, x0, x1, y0, y1, borde=14):
    """Tapa un rectángulo con el reflejo de lo que hay a cada lado, que se va cambiando de uno a otro: así no se ve la costura."""
    n = x1 - x0
    izq, der = im[y0:y1, x0 - n:x0][:, ::-1], im[y0:y1, x1:x1 + n][:, ::-1]
    s = np.linspace(-0.35, 1.35, n)
    s = np.clip(s, 0, 1)
    s = (s * s * (3 - 2 * s))[None, :, None]
    f = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1]) / borde
    f = np.clip(f, 0, 1)[:, None, None]
    im = im.astype(np.float32)
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - f) + (izq * (1 - s) + der * s) * f
    return im


def nado():
    guarda('nado', np.clip(cose(original('nado'), 320, 414, 206, 466), 0, 255).astype(np.uint8))


def vapor():
    im, o = original('vapor'), np.array([80, 480])                        # las medidas, sobre un recorte tres veces más grande
    for zona, dx, dy in (([[402, 278], [527, 284], [527, 326], [402, 326]], 0, 17), ([[748, 346], [806, 346], [806, 384], [748, 384]], -21, 0),   # la lancha y…
                         ([[794, 286], [834, 286], [834, 386], [794, 386]], -16, 0), ([[754, 224], [832, 224], [832, 302], [754, 302]], -30, 0),    # …las bolas de radar
                         ([[827, 232], [846, 232], [846, 296], [827, 296]], 0, -22), ([[547, 292], [836, 292], [836, 326], [547, 326]], 0, 12)):   # y la estela
        im = tapa(im, np.array(zona) / 3 + o, dx, dy, borde=0.9)
    im = tapa(im, [[188, 898], [222, 898], [222, 926], [188, 926]], -44)       # una mota blanca en el mar
    guarda('vapor', np.clip(im, 0, 255).astype(np.uint8))


def bote():
    guarda('bote', np.clip(tapa(original('bote'), [[287, 356], [339, 354], [339, 386], [287, 388]], 0, 31), 0, 255).astype(np.uint8))


NINOS = [   # el contorno de cada uno, sobre un recorte tres veces más grande (el de FLUX los vistió con ropa de ahora)
    [[150, 118], [164, 84], [197, 70], [232, 84], [247, 118], [246, 160], [236, 188], [250, 212], [276, 226], [292, 262], [300, 340], [305, 430], [316, 496], [304, 536],
     [290, 544], [302, 596], [268, 602], [268, 680], [262, 752], [300, 772], [262, 784], [224, 782], [230, 740], [220, 602], [190, 602], [184, 690], [192, 750], [196, 776],
     [152, 784], [156, 740], [142, 660], [140, 602], [124, 598], [126, 524], [100, 512], [94, 430], [92, 320], [96, 268], [116, 228], [150, 210], [166, 188], [152, 160]],
    [[519, 140], [530, 98], [572, 76], [612, 98], [624, 140], [618, 180], [604, 206], [644, 232], [670, 260], [680, 300], [680, 372], [678, 400], [678, 480], [674, 548],
     [634, 572], [634, 670], [628, 744], [654, 766], [640, 776], [588, 774], [590, 700], [582, 610], [560, 620], [548, 622], [544, 700], [548, 770], [508, 774], [512, 720],
     [506, 622], [490, 616], [494, 552], [476, 532], [458, 520], [460, 394], [457, 340], [458, 300], [468, 262], [504, 234], [540, 206], [526, 180]],
    [[892, 150], [902, 118], [940, 100], [978, 116], [992, 150], [992, 190], [976, 206], [976, 226], [1010, 246], [1024, 290], [1030, 400], [1042, 490], [1034, 520], [1010, 512],
     [1000, 480], [1000, 604], [998, 700], [996, 752], [1012, 766], [962, 772], [966, 700], [954, 612], [908, 614], [904, 690], [896, 752], [900, 772], [860, 774], [866, 720],
     [862, 614], [838, 606], [844, 516], [840, 440], [840, 320], [848, 264], [880, 238], [914, 224], [914, 206], [892, 196]],
    [[1190, 128], [1202, 92], [1238, 78], [1276, 92], [1286, 134], [1280, 180], [1262, 206], [1290, 230], [1308, 268], [1314, 336], [1314, 380], [1312, 420], [1310, 470], [1322, 560],
     [1320, 622], [1296, 632], [1298, 744], [1298, 756], [1266, 756], [1264, 690], [1260, 632], [1258, 744], [1262, 764], [1220, 766], [1174, 756], [1212, 740], [1222, 700], [1216, 634],
     [1184, 622], [1182, 516], [1158, 508], [1160, 420], [1172, 356], [1156, 330], [1170, 262], [1196, 232], [1212, 220], [1206, 200], [1190, 170]]]


CABEZAS = [((198, 130), (49, 59)), ((571, 142), (52, 65)), ((941, 158), (50, 57)), ((1237, 138), (48, 59))]
MANGAS = [([[420, 226], [506, 222], [468, 262], [457, 300], [457, 404], [420, 400]], -62), ([[640, 222], [706, 236], [706, 392], [680, 392], [680, 300], [670, 260]], 62),
          ([[1290, 222], [1350, 290], [1350, 356], [1330, 480], [1311, 480], [1313, 356], [1312, 290]], 58), ([[876, 196], [892, 192], [908, 206], [908, 226], [880, 226]], -34)]
BRAZOS = [[[127, 300], [135, 300], [131, 500], [123, 508]], [[258, 330], [267, 330], [285, 496], [277, 506]], [[487, 392], [497, 392], [492, 520], [481, 528]],
          [[646, 372], [656, 372], [662, 500], [652, 508]], [[869, 320], [878, 320], [866, 470], [857, 480]], [[985, 320], [994, 320], [1010, 470], [1001, 480]],
          [[1194, 372], [1204, 372], [1192, 500], [1183, 508]]]


def regalos():
    im, k, x0, y0, w, h = original('regalos'), 3, 120, 580, 540, 280
    g = cv2.resize(im[y0:y0 + h, x0:x0 + w], (w * k, h * k), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    for zona, dx in MANGAS:                                            # las mangas anchas, tapadas con el bosque y la arena de al lado
        g = tapa(g, zona, dx, borde=2.5)
    g = np.clip(g, 0, 255).astype(np.uint8)
    m = np.zeros(g.shape[:2], np.uint8)
    for n in NINOS:
        cv2.fillPoly(m, [np.array(n, np.int32)], 255)
    e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    dentro, fuera = cv2.erode(m, e(8)), cv2.dilate(m, e(5))
    for c, r in CABEZAS:
        cv2.ellipse(dentro, c, r, 0, 0, 360, 255, -1)
    gc = np.where(dentro > 0, cv2.GC_FGD, np.where(m > 0, cv2.GC_PR_FGD, np.where(fuera > 0, cv2.GC_PR_BGD, cv2.GC_BGD))).astype(np.uint8)
    cv2.grabCut(g, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    s = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8)
    s = cv2.morphologyEx(cv2.morphologyEx(s, cv2.MORPH_CLOSE, e(4)), cv2.MORPH_OPEN, e(3)).astype(np.float32)
    for b in BRAZOS:                                                   # la luz entre el brazo y el cuerpo
        cv2.fillPoly(s, [np.array(b, np.int32)], 0)
        g = np.clip(tapa(g.astype(np.float32), b, -46 if b[0][0] in (127, 487, 869, 1194) else 52, borde=1.2), 0, 255).astype(np.uint8)
    a = cv2.GaussianBlur(s, (0, 0), 2.0)[..., None]
    lu = g.astype(np.float32) @ np.array([0.114, 0.587, 0.299], np.float32)
    lu = cv2.GaussianBlur(lu * s, (0, 0), 16) / np.maximum(cv2.GaussianBlur(s, (0, 0), 16), 0.05)      # el volumen se queda; el estampado, no
    negro = np.array([15, 14, 15], np.float32) + lu[..., None] * np.array([0.085, 0.10, 0.12], np.float32)
    p = cv2.resize(g * (1 - a) + negro * a, (w, h), interpolation=cv2.INTER_AREA)
    p += np.random.default_rng(3).normal(0, 2.4, (h, w))[..., None] * cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)[..., None]
    im[y0:y0 + h, x0:x0 + w] = np.clip(p, 0, 255).astype(np.uint8)
    guarda('regalos', im)


def ruido(h, w, ex, ey, semilla):
    """Ruido suave: manchas de ex × ey píxeles, de -1 a 1."""
    g = np.random.default_rng(semilla).normal(0, 1, (int(h / ey) + 3, int(w / ex) + 3)).astype(np.float32)
    return np.clip(cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) / 1.6, -1, 1)


def flecha():
    """La flecha y el roto de la tapa, con transparencia (escenas/flecha.html): la vara a la izquierda y la punta en el borde derecho."""
    k, L, H = 2, 1400, 96
    w, h = L * k, H * k
    x, y = np.meshgrid((w - 0.5 - np.arange(w, dtype=np.float32)) / k, (np.arange(h, dtype=np.float32) + 0.5) / k - H / 2)     # x: desde la punta
    med = 5.6 + x * 0.0125 + 1.1 * np.exp(-((x % 330 - 250) / 7) ** 2)                     # media anchura: la perspectiva y los nudos de la caña
    cuerda, metal = (x > 44) & (x < 122), x <= 46
    med = np.where(cuerda, med + 2.4 + 0.5 * np.sin(x * 2 * np.pi / 6.5 + y * 0.35), np.where(metal, 3.2 + x * 0.055, med))
    v = np.clip(y / med, -1, 1)
    luz = 0.2 + 0.95 * np.clip(-0.6 * v + 0.72 * np.sqrt(1 - v * v), 0, 1)
    veta = 0.6 * ruido(h, w, 260 * k, 2.2 * k, 3) + 0.4 * ruido(h, w, 70 * k, 1.1 * k, 4)
    col = np.stack([66 + 0 * x, 104 + 0 * x, 142 + 0 * x], -1) * (1 + 0.3 * veta + 0.12 * ruido(h, w, 60 * k, 60 * k, 5))[..., None]
    col *= (1 - 0.45 * np.exp(-((x % 330 - 246) / 2.6) ** 2))[..., None]
    hilo = 0.5 + 0.5 * np.abs(np.sin((x + y * 0.36) * np.pi / 6.5))
    col = np.where(cuerda[..., None], np.array([88, 112, 128], np.float32) * (hilo * (1 + 0.25 * ruido(h, w, 5 * k, 3 * k, 6)))[..., None], col)
    oxido = np.clip(ruido(h, w, 12 * k, 5 * k, 7) * 1.5, 0, 1)[..., None]
    col = np.where(metal[..., None], np.array([112, 110, 104], np.float32) * (1 - oxido) + np.array([48, 66, 96], np.float32) * oxido, col)
    a = np.clip((med - np.abs(y)) * k + 0.5, 0, 1)
    rgba = np.dstack([col * luz[..., None] * a[..., None], a * 255]).astype(np.float32)             # el color, ya multiplicado por la transparencia
    lejos = np.clip((x - 90) / 700, 0, 1)[..., None]                                       # hacia la cámara, desenfocada
    rgba = rgba * (1 - lejos) + cv2.GaussianBlur(rgba, (0, 0), 4.5 * k / 2) * lejos
    rgba = cv2.resize(cv2.GaussianBlur(rgba, (0, 0), 0.8 * k), (L, H), interpolation=cv2.INTER_AREA)
    a = rgba[..., 3:] / 255
    rgb = rgba[..., :3] / np.maximum(a, 1e-3) + np.random.default_rng(8).normal(0, 7, (H, L, 1))
    cv2.imwrite(os.path.join(IMG, 'flecha_frente.png'), np.clip(np.dstack([rgb, a * 255]), 0, 255).astype(np.uint8))

    n = 200
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    r, an = np.hypot(x, y), np.arctan2(y, x)
    vuelta = lambda s, m: sum(np.cos(an * i + p) / i for i, p in zip(range(2, m), np.random.default_rng(s).uniform(0, 6.3, m)))    # un borde irregular
    dentro, fuera = 11 + 3.4 * vuelta(1, 12), 17 + 5.5 * vuelta(2, 16)
    hueco, papel = np.clip(dentro - r + 0.5, 0, 1), np.clip(fuera - r + 0.5, 0, 1)
    claro = 0.62 - 0.3 * np.sin(an + 0.6) + 0.16 * ruido(n, n, 4, 4, 9)                     # el papel levantado: a la luz por arriba, en sombra por abajo
    hundido = np.exp(-(np.hypot(x - 5, y - 7) / 30) ** 2) * 0.62
    grieta = np.zeros((n, n), np.uint8)
    for pts in ([(16, -8), (31, -17), (40, -16), (52, -25)], [(-13, 11), (-20, 25), (-17, 37), (-24, 52)], [(12, 14), (24, 27), (27, 40)], [(-16, -7), (-31, -12)]):
        cv2.polylines(grieta, [np.array(pts) + n // 2], False, 255, 2, cv2.LINE_AA)
    a = np.maximum(hundido, cv2.GaussianBlur(grieta, (0, 0), 0.7) / 255 * 0.75)
    a = np.maximum(a, papel)[..., None]
    rgb = np.where((papel > 0.5)[..., None], np.array([150, 178, 190], np.float32) * claro[..., None], np.array([10, 7, 5], np.float32))
    rgb = rgb * (1 - hueco[..., None]) + np.array([7, 5, 4], np.float32) * hueco[..., None]
    cv2.imwrite(os.path.join(IMG, 'roto_frente.png'), np.clip(cv2.GaussianBlur(np.dstack([rgb, a * 255]).astype(np.float32), (0, 0), 0.7), 0, 255).astype(np.uint8))


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n, 'retocada')
