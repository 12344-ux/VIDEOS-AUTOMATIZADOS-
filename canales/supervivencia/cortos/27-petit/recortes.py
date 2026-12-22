"""
Lo que hay que hacer a mano con las planchas del corto 27, tras la etapa «imagenes»:
  - naranja_frente.png: la naranja, recortada de su plancha (sobre negro), para los malabares.
  - notredame.jpg: FLUX puso dos hombres, y uno flotaba en el cielo. Se borran los dos con el cielo de al lado y vuelve uno solo, entre las
    azoteas, con su vara y sobre un cable naranja: el hilo del vídeo. (El original, sin tocar, en notredame_1920.png.)
  - sidney.jpg: lo mismo en el puente (una figura rara colgaba de unos cables imposibles), y todo baja 300 px para que quepa el rótulo.
  - pie.jpg: el cable cruzaba por encima de la zapatilla; ahora sale por debajo de la punta.
  - esposado.jpg: sube 200 px, para que las esposas queden por encima del subtítulo.
  - parque.jpg: estaba de pie en una barra, colgado de unos cables y de cara. Vuelve de espaldas, sobre su cable y con su vara, y todo sube 135 px.
  - catedral.jpg: flotaba, agarrado a una cuerda. La cuerda es ahora su vara, tiene el cable bajo los pies y todo sube 170 px.
      ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/27-petit/recortes.py [naranja|notredame|sidney|pie|esposado|parque|catedral …]
"""
import os
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get('IMG') or os.path.join(AQUI, '../../../../salidas/supervivencia/cortos/27-petit/img')


def naranja():
    im = cv2.imread(os.path.join(IMG, 'naranja_1920.png')).astype(np.float32)
    suave = cv2.GaussianBlur(im, (0, 0), 1.5)
    color = suave[..., 1:].max(-1) - suave[..., 0]           # por color: la naranja y su hoja se apartan del azul; el fondo, casi negro, no
    _, etiq, datos, _ = cv2.connectedComponentsWithStats((color > 16).astype(np.uint8), connectivity=8)
    m = (etiq == 1 + int(np.argmax(datos[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    lleno = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    # El lado en sombra se funde con el fondo: la fruta es el círculo que pasa por el borde que sí se ve (sin la hoja), y la hoja, lo que asoma fuera de él.
    cuerpo = cv2.morphologyEx(lleno, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (141, 141)))
    p = max(cv2.findContours(cuerpo, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0].astype(float)
    q = p[p[:, 0] < p[:, 0].mean()]
    for _ in range(12):
        a, b, c = np.linalg.lstsq(np.c_[2 * q, np.ones(len(q))], (q ** 2).sum(1), rcond=None)[0]
        x, y, r = a, b, np.sqrt(c + a * a + b * b)
        q = p[np.abs(np.hypot(p[:, 0] - x, p[:, 1] - y) - r) < 5]
    yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]
    fruta = np.clip(r - 1.5 - np.hypot(xx - x, yy - y), 0, 1).astype(np.float32)
    hoja = cv2.morphologyEx(lleno * (np.hypot(xx - x, yy - y) > r - 6).astype(np.uint8) * (yy < y - 0.55 * r).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    alfa = np.maximum(cv2.GaussianBlur(fruta, (0, 0), 1.2), cv2.GaussianBlur(cv2.erode(hoja, np.ones((3, 3))).astype(np.float32), (0, 0), 1.2))
    l = int(2.6 * r)
    x0, y0 = int(x - l / 2), int(y - l / 2)
    corte = lambda a: cv2.copyMakeBorder(a, 900, 900, 900, 900, cv2.BORDER_CONSTANT)[y0 + 900:y0 + 900 + l, x0 + 900:x0 + 900 + l]
    out = np.dstack([corte(np.clip(im * 1.12, 0, 255)), corte(alfa * 255)]).astype(np.uint8)
    cv2.imwrite(os.path.join(IMG, 'naranja_frente.png'), cv2.resize(out, (600, 600), interpolation=cv2.INTER_AREA))
    print('naranja: centro', round(x), round(y), 'radio', round(r))


def trazo(im, puntos, color, grosor):
    """Una línea suave (sobremuestreada 4 veces) por esos puntos, en píxeles de la plancha."""
    x0, y0 = np.floor(np.min(puntos, 0) - 8).astype(int)
    x1, y1 = np.ceil(np.max(puntos, 0) + 8).astype(int)
    m = np.zeros(((y1 - y0) * 4, (x1 - x0) * 4), np.uint8)
    p = np.round((np.array(puntos) - (x0, y0) + 0.5) * 4 * 16).astype(np.int32)
    cv2.polylines(m, [p.reshape(-1, 1, 2)], False, 255, max(1, round(grosor * 4)), cv2.LINE_AA, 4)
    a = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)[..., None] / 255
    i, j = max(0, -y0), max(0, -x0)            # lo que se sale de la plancha, fuera
    z = im[y0 + i:y1, x0 + j:x1]
    a = a[i:i + z.shape[0], j:j + z.shape[1]]
    z[:] = z * (1 - a) + np.array(color, np.float32) * a


def silueta(im, x, y, alto, tinta=(27, 23, 24)):
    """Un funámbulo visto de lejos, a contraluz: los pies en (x, y), un paso y la vara cruzada."""
    k, n = 6, int(alto * 3.6)
    m = np.zeros((n * k, n * k), np.uint8)
    p = lambda u, v: (int((n / 2 + u * alto) * k), int((n * 0.62 - v * alto) * k))
    linea = lambda g, *q: cv2.polylines(m, [np.array([p(*c) for c in q], np.int32).reshape(-1, 1, 2)], False, 255, max(1, int(g * alto * k)), cv2.LINE_AA)
    cv2.ellipse(m, p(0.012, 0.925), (int(0.056 * alto * k), int(0.073 * alto * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    linea(0.05, (0.005, 0.87), (0.0, 0.80))
    cv2.fillPoly(m, [np.array([p(*c) for c in ((-0.115, 0.815), (-0.05, 0.845), (0.055, 0.845), (0.115, 0.815), (0.09, 0.62), (0.082, 0.49), (-0.082, 0.49), (-0.088, 0.62))], np.int32)], 255, cv2.LINE_AA)
    linea(0.052, (-0.10, 0.80), (-0.185, 0.665), (-0.215, 0.53))
    linea(0.052, (0.10, 0.80), (0.19, 0.685), (0.215, 0.565))
    linea(0.085, (-0.036, 0.50), (-0.085, 0.275))
    linea(0.062, (-0.085, 0.275), (-0.105, 0.035), (-0.055, 0.012))
    linea(0.085, (0.036, 0.50), (0.085, 0.285))
    linea(0.062, (0.085, 0.285), (0.055, 0.035), (0.115, 0.012))
    linea(0.028, *[(u, 0.548 + 0.09 * u - 0.028 * u * u) for u in np.linspace(-1.62, 1.62, 25)])
    a = cv2.GaussianBlur(cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA), (0, 0), 0.8)[..., None] / 255   # tan nítido como la plancha
    X, Y = int(round(x - n / 2)), int(round(y - n * 0.62))
    im[Y:Y + n, X:X + n] = im[Y:Y + n, X:X + n] * (1 - a) + np.array(tinta, np.float32) * a


E = 1.5                                        # las coordenadas de lo que sigue, medidas en las planchas de 720 × 1280
P = lambda x, y: (int(round(x * E)), int(round(y * E)))


def degradado(im, caja, es_cielo):
    """La plancha con esa caja (x0, x1, y0, y1) cambiada por su cielo: un polinomio por canal, ajustado solo donde es cielo."""
    X0, X1, Y0, Y1 = (int(v * E) for v in caja)
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    u, v = (xx - X0) / (X1 - X0) * 2 - 1, (yy - Y0) / (Y1 - Y0) * 2 - 1
    base = np.stack([u ** i * v ** j for i in range(4) for j in range(5) if i + j < 5], -1)
    zona = im[Y0:Y1, X0:X1]
    suave = cv2.GaussianBlur(zona, (0, 0), 2)
    cielo = cv2.erode(es_cielo(suave).astype(np.uint8), np.ones((9, 9))) > 0
    for _ in range(3):                         # quitando en cada vuelta lo que se aparta (los hombres, las varas, los cables)
        q = np.flatnonzero(cielo.ravel())[::7]
        coef = np.linalg.lstsq(base.reshape(-1, base.shape[-1])[q], zona.reshape(-1, 3)[q], rcond=None)[0]
        liso = base @ coef
        cielo &= np.abs(suave - liso).max(-1) < 9
    fondo = im.copy()
    fondo[Y0:Y1, X0:X1] = liso
    return fondo


def borra(im, fondo, mascara, sube):
    """Cambia lo que tapa la máscara por el degradado, con el grano de un trozo de cielo limpio que está «sube» más arriba."""
    m = cv2.GaussianBlur(mascara.astype(np.float32), (0, 0), 1.0)[..., None]
    im[:] = im * (1 - m) + (fondo + np.roll(im - fondo, int(sube * E), 0)) * m


def pie():
    im = cv2.imread(os.path.join(IMG, 'pie_1920.png'))
    H, W = im.shape[:2]
    pelo = np.zeros((H, W), np.uint8)
    cv2.line(pelo, P(391.5, 186.5), P(405, 171.5), 1, int(4 * E))                # un pelo en la punta
    im = cv2.inpaint(im, pelo, 4, cv2.INPAINT_TELEA).astype(np.float32)
    xx, yy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    y = np.array((0, 165, 200, 250, 300, 350, 391, 440, 500, 550, 600, 650, 700, 750, 800, 900, 950, 1050, 1150, 1250, 1280)) * E
    a = np.interp(yy[:, 0], y, np.array((346, 346, 346, 346, 345, 344, 345, 346, 344, 342, 341, 342, 341, 340, 339, 339, 334, 331, 329, 330, 332)) * E - 3 * E)[:, None]
    b = np.interp(yy[:, 0], y, np.array((381, 381, 380, 378, 379, 378, 379, 381, 381, 380, 379, 378, 378, 382, 382, 383, 384, 383, 380, 376, 374)) * E + 3 * E)[:, None]
    # Lo que tapa el cable se rellena con el cuero de los dos lados, fundido de uno a otro (la luz, fila a fila; el grano, en espejo). En la punta, con
    # el de un poco más abajo, que al lado ya hay cielo; y del empeine al bajo del pantalón el fundido sigue fuera del cable: si no, se ve una raya.
    ancho = 26 * E * np.clip((yy - 230 * E) / (120 * E), 0, 1)
    s = np.clip((xx - a + ancho) / (b - a + 2 * ancho), 0, 1)
    s = (s * s * (3 - 2 * s))[..., None]
    fila = (yy + 17 * E * np.clip(1 - (yy - 162 * E) / (26 * E), 0, 1)).astype(int)
    izq = np.where(xx < a, xx, 2 * a - xx - 3).round().astype(int)
    der = np.where(xx > b, xx, 2 * b - xx + 3).round().astype(int).clip(0, W - 1)
    liso = cv2.GaussianBlur(im, (0, 0), 3)
    fino = im - liso
    luz = cv2.GaussianBlur(im, (0, 0), 3, sigmaY=7)
    la = np.where((xx < a)[..., None], liso, luz[fila[:, 0], (a[:, 0] - 7).astype(int)][:, None])
    lb = np.where((xx > b)[..., None], liso, luz[fila[:, 0], (b[:, 0] + 7).astype(int)][:, None])
    cuero = la * (1 - s) + lb * s + fino[fila, izq] * np.sqrt(1 - s) + fino[fila, der] * np.sqrt(s)
    dentro = (xx > a) & (xx < b)
    lado = np.where(ancho > 0, np.clip(1 - np.maximum(a - xx, xx - b) / np.maximum(ancho, 1), 0, 1), 0)
    punta = np.interp(xx[0], np.array((343, 354, 364, 374, 384)) * E, np.array((165.2, 163.4, 162.6, 162.7, 163.4)) * E)[None]   # el borde de la zapatilla
    tira = (yy > 368.5 * E) & (yy < 390 * E)                                                                                     # la goma ya pasa por encima
    m = cv2.GaussianBlur((dentro & (yy > punta) & ~tira).astype(np.float32), (0, 0), 0.9)
    m = np.maximum(m, np.where(dentro | tira, 0, lado * lado * (3 - 2 * lado)))[..., None]
    # El cable sale por debajo de la punta, con la sombra del pie.
    n = cv2.GaussianBlur(((xx > a + 3 * E) & (xx < b - 3 * E) & (yy <= punta)).astype(np.float32), (0, 0), 0.9)
    im *= 1 - (0.6 * n * np.clip(1 - (punta - yy) / (16 * E), 0, 1))[..., None]
    im = im * (1 - m) + cuero * m
    cv2.imwrite(os.path.join(IMG, 'pie.jpg'), im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('pie: el cable, por debajo')


def esposado():
    im = cv2.imread(os.path.join(IMG, 'esposado_1920.png')).astype(np.float32)
    n = 200
    abajo = cv2.GaussianBlur(im[-n:][::-1], (0, 0), 6) + (im - cv2.GaussianBlur(im, (0, 0), 3))[-n:]      # el primer plano, desenfocado y casi negro, sigue en espejo
    im = np.concatenate([im[n:], abajo])
    im[-2 * n:] *= np.linspace(1, 0.45, 2 * n)[:, None, None]
    cv2.imwrite(os.path.join(IMG, 'esposado.jpg'), im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('esposado: las esposas, por encima del subtítulo')


def parque():
    im = cv2.imread(os.path.join(IMG, 'parque_1920.png'))
    H, W = im.shape[:2]
    # Fuera los cables de los que colgaba, y la barra: líneas finas, así que basta con lo de al lado.
    m = np.zeros((H, W), np.uint8)
    for g, *q in ((6, (-5, 84.4), (345, 117), (387, 122), (430, 124.3), (527, 128), (562, 129.5)), (6, (345, 115), (450, 119.5), (562, 125)), (15, (349, 121), (357, 124)), (15, (384, 126), (392, 124)),
                  (5, (350.5, 122), (351, 200), (353.5, 288)), (5, (389.5, 125), (388, 200), (386.5, 290), (386, 372))):
        cv2.polylines(m, [np.array([P(*a) for a in q], np.int32)], False, 1, int(g * E))
    im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
    original = im.astype(np.float32)
    ciega = lambda im, caja, dx, dy: cv2.seamlessClone(np.roll(im, (int(dy * E), int(dx * E)), (0, 1)), im, cv2.rectangle(np.zeros((H, W), np.uint8), P(caja[0], caja[2]), P(caja[1], caja[3]), 255, -1),
                                                       P((caja[0] + caja[1]) / 2, (caja[2] + caja[3]) / 2), cv2.NORMAL_CLONE)
    im = ciega(im, (330, 396, 366, 506), 66, 0)              # los árboles de la izquierda tapan al hombre...
    im = ciega(im, (194, 362, 502, 530), 0, 27)               # ...y los de más arriba, la barra
    im = ciega(im, (358, 530, 502, 530), 0, 27).astype(np.float32)

    # Vuelve de espaldas: su cuerpo, con el brazo derecho también en el izquierdo (en espejo), el pelo en vez de la cara y las manos en la vara.
    k = 4                                      # la silueta, sobremuestreada
    eje = 363.5
    capa = lambda: np.zeros((H, W), np.uint8)
    grande = np.zeros((int(170 * E) * k, int(80 * E) * k), np.uint8)
    X0, Y0 = int(324 * E), int(366 * E)
    q = lambda *pts: np.array([((x * E - X0) * k, (y * E - Y0) * k) for x, y in pts], np.int32)
    lado = ((eje, 397), (368, 397), (376, 398.5), (380.5, 403), (383.5, 412), (386.5, 422), (389, 431), (388, 434), (381, 434), (379.5, 437), (378, 442), (eje, 443))
    for pts in (lado, [(2 * eje - x, y) for x, y in lado], ((349, 440), (378, 440), (377, 455), (375, 478), (372.5, 500), (373, 509), (377.5, 517), (378, 522), (362, 522.5), (362.5, 508), (363, 480), (362.5, 461)),
                ((349, 440), (363, 440), (362.5, 461), (361, 480), (359.5, 500), (360.5, 512), (361, 522), (352.5, 522), (352, 514), (353, 505), (351.5, 480))):
        cv2.fillPoly(grande, [q(*pts)], 255, cv2.LINE_AA)
    chica = lambda g: cv2.resize(g, (g.shape[1] // k, g.shape[0] // k), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    def pon(mascara, color):
        a = cv2.GaussianBlur(chica(mascara), (0, 0), 0.9)[..., None]
        z = im[Y0:Y0 + a.shape[0], X0:X0 + a.shape[1]]
        z[:] = z * (1 - a) + color * a
    h, w = grande.shape[0] // k, grande.shape[1] // k
    yy, xx = np.mgrid[Y0:Y0 + h, X0:X0 + w].astype(np.float32)
    cx = eje * E
    # la vara, larga y vencida en las puntas; el cable, de lado a lado y hundido bajo su peso
    vara = [(x * E, (437.5 + 0.00021 * (x - eje) ** 2) * E) for x in np.linspace(eje - 228, eje + 228, 60)]
    trazo(im, vara, (34, 40, 42), 2.9 * E)
    trazo(im, [(x, y - 0.75 * E) for x, y in vara], (128, 150, 160), 0.9 * E)
    trazo(im, [P(-6, 507), P(300, 520), P(352, 522.2), P(379, 522.2), P(430, 520.5), P(726, 510)], (30, 98, 255), 2.5 * E)
    ropa = original[yy.astype(int), np.where((yy < 441 * E) & (xx < cx), 2 * cx - xx, xx).round().astype(int)]
    pon(grande, np.array((31, 27, 25), np.float32) + (ropa.mean(-1, keepdims=True) - 30).clip(-14, 60) * 0.3)      # negra: sin botones, sin la piel del cuello ni los brillos de los zapatos
    manos = np.zeros_like(grande)
    for x in (384.7, 2 * eje - 384.7):
        cv2.ellipse(manos, tuple(int(v) for v in q((x, 438))[0]), (int(3.1 * E * k), int(4.1 * E * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    luz = np.clip(0.35 + (xx - np.where(xx < cx, 2 * eje - 384.7, 384.7) * E) / (9 * E), 0, 1)[..., None]
    pon(manos, np.array((52, 82, 140), np.float32) * (1 - luz) + np.array((116, 158, 218), np.float32) * luz)
    nuca = np.zeros_like(grande)
    cv2.fillPoly(nuca, [q((358.5, 390), (368, 390), (368.6, 399), (363.5, 400.5), (358, 399))], 255, cv2.LINE_AA)
    pon(nuca, np.array((40, 62, 104), np.float32) + np.clip((xx - cx) / (5 * E), -1, 1)[..., None] * np.array((22, 34, 50), np.float32))
    cabeza = np.zeros_like(grande)
    cv2.ellipse(cabeza, tuple(int(v) for v in q((eje - 0.5, 383.5))[0]), (int(8.2 * E * k), int(10.6 * E * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    cv2.ellipse(cabeza, tuple(int(v) for v in q((eje - 0.3, 390))[0]), (int(6.6 * E * k), int(6.4 * E * k)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    u = (xx - cx) / (8.2 * E)                  # el pelo, rubio rojizo: el sol le da por la derecha, y cae en mechones
    mechon = cv2.GaussianBlur(np.random.default_rng(7).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.8, sigmaY=5)
    luz = np.clip(0.42 + 0.5 * u - 0.35 * (yy - 383 * E) / (12 * E) + 0.9 * mechon / mechon.std() * 0.13, 0, 1)[..., None]
    pon(cabeza, np.array((26, 46, 84), np.float32) * (1 - luz) + np.array((74, 132, 204), np.float32) * luz)
    # Todo sube 135 px, para que los niños queden por encima del subtítulo; la hierba de abajo sigue en espejo.
    n = 135
    im = np.concatenate([im[n:], im[-n:][::-1]])
    cv2.imwrite(os.path.join(IMG, 'parque.jpg'), im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('parque: de espaldas, con su vara y sobre su cable')


def catedral():
    im = cv2.imread(os.path.join(IMG, 'catedral_1920.png'))
    m = np.zeros(im.shape[:2], np.uint8)
    for g, *q in ((6, (36, 621.5), (293, 620.5)), (6, (431, 620.5), (698, 621.5)), (5, (62, 624), (100, 632), (150, 636.5), (200, 634.5), (246, 628)), (5, (466, 628), (510, 634.5), (560, 638.5), (610, 636), (686, 623)),
                  (8, (352, 776), (383, 776)), (4, (372, 780), (378, 790), (386, 798))):      # la cuerda, sus hilos y el palo de los tobillos
        cv2.polylines(m, [np.array([P(*a) for a in q], np.int32)], False, 1, int(g * E))
    im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA).astype(np.float32)
    # El palo que colgaba de los pies se tapa con el vitral y el muro que tiene justo a la izquierda.
    m = cv2.GaussianBlur(cv2.rectangle(np.zeros(im.shape[:2], np.float32), P(357, 836.5), P(371, 945), 1, -1), (0, 0), 1.2)[..., None]
    im = im * (1 - m) + np.roll(im, int(15 * E), 1) * m
    # La vara, con sus dos puntas y algo vencida (por detrás de las manos), y el cable, de lado a lado bajo sus pies.
    for a, b in ((118, 297), (426, 606)):
        vara = [(x * E, (620.6 + 0.00012 * (x - 362) ** 2) * E) for x in np.linspace(a, b, 30)]
        trazo(im, vara, (62, 74, 84), 3.0 * E)
        trazo(im, [(x, y - 0.6 * E) for x, y in vara], (150, 172, 188), 1.3 * E)
    trazo(im, [P(-6, 813), P(300, 832), P(348, 834.8), P(388, 834.8), P(436, 832), P(726, 813)], (30, 98, 255), 2.6 * E)
    # Todo sube 170 px (los pies y el cable, por encima del subtítulo); abajo sigue el público, en espejo, desenfocado y a oscuras.
    n = 170
    abajo = cv2.GaussianBlur(np.concatenate([im[-n:], im[-n:][::-1]]), (0, 0), 9)
    mezcla = np.clip((np.arange(2 * n) - 0.55 * n) / (0.45 * n), 0, 1)[:, None, None]
    abajo = np.concatenate([im[-n:], im[-n:][::-1]]) * (1 - mezcla) + abajo * mezcla
    im = np.concatenate([im[n:-n], abajo * np.linspace(1, 0.35, 2 * n)[:, None, None]])
    cv2.imwrite(os.path.join(IMG, 'catedral.jpg'), im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('catedral: el cable, bajo los pies')


def sidney():
    im = cv2.imread(os.path.join(IMG, 'sidney_1920.png')).astype(np.float32)
    fondo = degradado(im, (206, 480, 12, 440), lambda z: z[..., 0] - z[..., 2] > 60)
    m = np.zeros(im.shape[:2], np.uint8)
    for g, *q in ((12, (246, 230), (290, 226), (340, 220), (380, 216), (420, 208), (450, 199), (466, 196)), (9, (293, 232), (285, 352)), (9, (309, 232), (307, 262)),
                  (8, (286, 356), (366, 358)), (10, (308, 383), (320, 400), (354, 449)), (11, (363, 226), (364, 446)), (9, (388, 380), (391, 440))):
        cv2.polylines(m, [np.array([P(*c) for c in q], np.int32)], False, 1, int(g * E))
    cv2.fillPoly(m, [np.array([P(*c) for c in ((261, 312), (296, 348), (334, 350), (334, 396), (300, 390), (261, 340))], np.int32)], 1)
    m[:, :P(247, 0)[0]] = 0
    m[P(0, 250)[1]:, :P(262, 0)[0]] = 0        # sin tocar los pilares ni el arco
    m[:, P(467, 0)[0]:] = 0
    m[P(0, 450)[1]:] = 0
    limpio = im.copy()
    for alto, sube in ((250, 60), (356, 130), (450, 240)):      # de arriba abajo: el grano sale siempre de un trozo ya limpio
        franja = m.copy(); franja[P(0, alto)[1]:] = 0
        borra(limpio, fondo, franja, sube)
        m[:P(0, alto)[1]] = 0
    # Todo baja 300 px, para que el cable quede debajo del rótulo y del degradado de arriba; el cielo sigue: el color de la primera fila y su grano.
    B = 300
    liso = cv2.GaussianBlur(limpio, (0, 0), 14)
    grano = (limpio - liso)[:B // 2]
    im = np.concatenate([np.repeat(liso[:1], B, 0) + np.concatenate([grano, grano[::-1]]), limpio[:-B]])
    cx, pies = 360 * E, 146 * E + B
    trazo(im, [(203 * E, 136 * E + B), (cx - 60 * E, pies - 3.4 * E), (cx - 4 * E, pies), (cx + 5 * E, pies), (cx + 55 * E, pies - 2 * E), (483 * E, 142.5 * E + B)], (30, 98, 255), 2.2 * E)
    silueta(im, cx, pies - 0.6 * E, 46 * E)
    cv2.imwrite(os.path.join(IMG, 'sidney.jpg'), im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('sidney: uno, sobre su cable')


def notredame():
    im = cv2.imread(os.path.join(IMG, 'notredame_1920.png')).astype(np.float32)
    H, W = im.shape[:2]
    fondo = degradado(im, (225, 520, 60, 702), lambda z: (z[..., 0] > 118) & (z[..., 2] - z[..., 0] < 12))
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (int(255 * E), int(246 * E)), (int(440 * E), int(343 * E)), 1, -1)
    borra(im, fondo, m, 112)
    m[:] = 0
    cv2.rectangle(m, P(345, 476), P(376, 522), 1, -1)
    for a, b, g in (((316, 469), (352, 498), 5), ((314, 496), (352, 503), 5), ((314, 507), (437, 507), 7), ((372, 510), (437, 496), 6), ((363, 515), (383.5, 698), 6)):
        cv2.line(m, P(*a), P(*b), 1, int(g * E))
    suave = cv2.GaussianBlur(im, (0, 0), 2)
    torre = ((suave[..., 2] - suave[..., 0] > 14) | (suave[..., 0] < 92)).astype(np.uint8)      # sin comerse el borde de las torres
    hueco = np.zeros((H, W), np.uint8)
    cv2.rectangle(hueco, P(326, 466), P(428, 699), 1, -1)
    borra(im, fondo, m & (hueco | (1 - torre)), 366)

    # El cable, tirante entre las dos azoteas y vencido bajo su peso; él, una silueta que camina con la vara cruzada.
    cx, pies = 374 * E, 382 * E
    trazo(im, [P(283, 375.5), (cx - 50 * E, pies - 2.6 * E), (cx - 4 * E, pies), (cx + 5 * E, pies), (cx + 50 * E, pies - 4 * E), P(467, 370.5)], (30, 98, 255), 2.2 * E)
    silueta(im, cx, pies - 0.6 * E, 46 * E)
    cv2.imwrite(os.path.join(IMG, 'notredame.jpg'), im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print('notredame: uno, sobre su cable')


for n in sys.argv[1:] or ('naranja', 'notredame', 'sidney', 'pie', 'esposado', 'parque', 'catedral'):
    globals()[n]()
