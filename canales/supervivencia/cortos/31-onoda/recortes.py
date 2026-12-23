"""
Retoques de las planchas del corto 31, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/31-onoda/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/31-onoda/recortes.py cuatro [otra…]

cuatro: de una sola plancha con los cuatro soldados salen cuatro_3, cuatro_2 y cuatro_1, con uno menos cada vez (para escenas/cuatro.html).
encuentro: el fusil salió de pie y solo, flotando junto a la fogata: fuera, y el cañón, asomando por su hombro.
lee: llevaba un fusil en cada mano: fuera el de la izquierda.
multitud: las banderas de delante, en sombra: blancas, se comían el subtítulo.
sombreros: salieron cientos, y la voz dice «unos treinta vecinos»: se quedan los treinta de delante y los demás pasan a ser arrozal.
"""
import os
import shutil
import sys

import cv2
import numpy as np

SAL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../salidas/supervivencia/cortos/31-onoda'))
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


def filo(gris, x, y0, y1):
    """A qué altura empieza el suelo macizo alrededor de la columna x: debajo de la última fila clara (la hierba suelta no cuenta)."""
    c = gris[y0:y1, max(0, x - 4):x + 5].mean(1)
    claras = np.nonzero(c > (c[:4].mean() + c[-4:].mean()) / 2)[0]
    return y0 + int(claras[-1]) + 1


def quita(im, xa, xb, ya, yb, muestra):
    """Borra lo que hay entre xa y xb desde ya: cielo de lado a lado, fila a fila, con el grano de más arriba, y el filo del monte
    copiado de otro tramo sin nadie (muestra: xa, xb), a la altura que tiene a cada lado. yb: donde ya todo es suelo."""
    f, g, W = im.astype(np.float32), cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32), xb - xa
    lado = [cv2.blur(f[ya:yb, a:b].mean(1, keepdims=True), (1, 25)) for a, b in ((xa - 9, xa - 1), (xb + 1, xb + 9))]
    fi, fd = filo(g, xa - 5, 730, yb), filo(g, xb + 5, 730, yb)
    for s, h in zip(lado, (fi, fd)):                      # cerca del suelo, el color del cielo de 14 px más arriba
        s[max(0, h - 14 - ya):] = s[max(0, h - 14 - ya)]
    u = np.linspace(0, 1, W, dtype=np.float32)[None, :, None]
    cielo = lado[0] * (1 - u) + lado[1] * u
    alto = f[ya - 330:yb - 330, xa:xb]
    cielo += alto - cv2.GaussianBlur(alto, (0, 0), 3)     # el grano, de un trozo de cielo de más arriba
    tira = cv2.resize(f[700:yb + 40, muestra[0]:muestra[1]][:, ::-1], (W, yb + 40 - 700), interpolation=cv2.INTER_CUBIC)
    gt = cv2.cvtColor(np.clip(tira, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    ti, td = 700 + filo(gt, 4, 30, yb - 700), 700 + filo(gt, W - 5, 30, yb - 700)
    dy = (fi - ti) * (1 - u[0, :, 0]) + (fd - td) * u[0, :, 0]
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(ya, yb, dtype=np.float32))
    tira = cv2.remap(tira, mx, my - 700 - dy[None].astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    gt = cv2.cvtColor(np.clip(tira, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
    claro, oscuro = np.median(gt[700 - ya:725 - ya]), np.median(gt[-6:])
    a = np.clip((claro * 0.86 - gt) / (claro * 0.86 - oscuro * 1.15), 0, 1)[..., None]
    a[:max(0, min(fi, fd) - 30 - ya)] = 0
    nuevo = cielo * (1 - a) + tira * a
    m = np.zeros(g.shape, np.float32)
    m[ya:yb, xa:xb] = 1
    m = cv2.GaussianBlur(m, (0, 0), 1.6)[ya:yb, xa:xb][..., None]
    m[8:-8, 6:-6] = 1
    f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - m) + nuevo * m
    return np.clip(f, 0, 255).round().astype(np.uint8)


def cuatro():
    im = original('cuatro')
    for n, caja, muestra in (('cuatro_3', (526, 652, 464, 800), (654, 719)),       # 1950: el de la derecha se entrega
                             ('cuatro_2', (72, 205, 462, 794), (1, 71)),           # 1954: el de la izquierda
                             ('cuatro_1', (239, 353, 462, 792), (1, 71))):         # 1972: el que estaba a su lado
        im = quita(im, *caja, muestra)
        guarda(n, im)


def funde(im, contorno, dx, dy):
    """Tapa un contorno con lo que hay a (dx, dy) de cada punto, fundido por gradientes (Poisson): la luz, la de su borde; el grano y el detalle, los copiados."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno)).astype(np.int32)], 255)
    otro = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    x, y, w, h = cv2.boundingRect(m)
    return cv2.seamlessClone(otro, im, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)


def copia(im, contorno, dx, dy, borde=1.2):
    """Lo mismo, sin tocar la luz: para un suelo con textura (hierba) pegado a algo más claro, que al fundir se colaría."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(np.array(contorno)).astype(np.int32)], 255, cv2.LINE_AA)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), borde)[..., None]
    otro = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
    return (im * (1 - a) + otro * a).round().astype(np.uint8)


def trazo(im, puntos, grueso, color, alfa=0.94):
    """Una línea oscura en la niebla, con el borde un poco blando y el grano de la imagen."""
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.polylines(m, [np.round(np.array(puntos, np.float32) * 16).astype(np.int32)], False, 255, grueso, cv2.LINE_AA, 4)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 0.8)[..., None] * alfa
    f = im.astype(np.float32)
    return np.clip(f * (1 - a) + (np.array(color, np.float32) + (f - cv2.GaussianBlur(f, (0, 0), 2)) * 0.7) * a, 0, 255).round().astype(np.uint8)


def encuentro():
    im = original('encuentro')
    im = funde(im, [[431, 300], [462, 300], [470, 600], [474, 700], [502, 800], [496, 842], [446, 842], [430, 720], [426, 640], [431, 540]], 74, 0)
    color = np.median(im[480:520, 380:405].reshape(-1, 3), 0)          # el de su guerrera, en la niebla
    im = trazo(im, [[409, 446], [427, 338]], 6, color)                 # el cañón, asomando por el hombro
    im = trazo(im, [[424, 352], [430, 353]], 3, color)                 # y su punto de mira
    guarda('encuentro', im)


def lee():
    im = original('lee')
    guarda('lee', copia(im, [[80, 878], [98, 872], [107, 884], [114, 914], [121, 932], [126, 985], [138, 1030], [141, 1080], [143, 1130], [148, 1196], [138, 1208],
                             [104, 1290], [68, 1290], [78, 1180], [92, 1100], [97, 960], [84, 908]], -68, 0))


def multitud():
    im = original('multitud')
    u = np.clip((np.arange(im.shape[0], dtype=np.float32) - 660) / 130, 0, 1)
    guarda('multitud', (im * (1 - 0.52 * u * u * (3 - 2 * u))[:, None, None]).round().astype(np.uint8))


def une(a, b, x0, x1):
    """Dos trozos de campo que se pisan entre x0 y x1 (a, a la izquierda), con la costura por donde menos se parecen a una costura."""
    d = ((a[:, x0:x1] - b[:, x0:x1]) ** 2).sum(2)
    for y in range(1, len(d)):
        v = np.pad(d[y - 1], 1, constant_values=np.inf)
        d[y] += np.minimum(np.minimum(v[:-2], v[1:-1]), v[2:])
    m, k = np.zeros(a.shape[:2], np.float32), int(d[-1].argmin())
    for y in range(len(d) - 1, -1, -1):
        m[y, x0 + k:] = 1
        if y:
            k = max(0, k - 1) + int(d[y - 1][max(0, k - 1):k + 2].argmin())
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
    return a * (1 - m) + b * m


def sombreros():
    im = original('sombreros')
    f, ya, yb = im.astype(np.float32), 330, 590
    x, y = np.meshgrid(np.arange(im.shape[1], dtype=np.float32), np.arange(ya, yb, dtype=np.float32))
    paso = lambda v, a, b: (lambda u: u * u * (3 - 2 * u))(np.clip((v - a) / (b - a), 0, 1))

    def campo(s, x0, espejo=False):      # el arrozal de la izquierda, ampliado s veces desde el horizonte: a cada altura, las espigas de su tamaño
        xs = (x - x0) / s
        return cv2.remap(f, 185 - xs if espejo else xs, 300 + (y - 300) / s, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    nuevo = une(une(campo(1.3, 125, True), campo(1.22, 320), 320, 364), campo(1.4, 500, True), 500, 545)
    lejos = cv2.remap(f, x - 240, y, cv2.INTER_LINEAR)
    u = paso(y, 360, 385)[..., None]
    nuevo = lejos * (1 - u) + nuevo * u
    # Dónde acaba el campo por abajo (suelo o sombrero), con las matas desiguales y la sombra de su pie.
    pie = np.interp(x[0], [128, 195, 290, 360, 402, 445, 522, 600, 612, 640, 665, 690], [575, 570, 572, 572, 566, 568, 568, 566, 556, 551, 548, 546])
    pie = pie + cv2.GaussianBlur(np.random.default_rng(31).normal(0, 1, (1, len(pie))), (0, 0), 3)[0] * 9
    nuevo *= (1 - 0.5 * paso(y, pie - 48, pie))[..., None]
    zona = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(zona, [np.array([[372, 336], [350, 362], [325, 385], [300, 405], [285, 425], [262, 440], [245, 460], [232, 478], [212, 490], [195, 500], [175, 512], [155, 522], [135, 534],
                                  [128, 545], [128, 589], [690, 589], [684, 548], [680, 536], [668, 522], [655, 508], [648, 496], [628, 482], [612, 470], [592, 450], [575, 430], [562, 410],
                                  [552, 392], [540, 372], [530, 355], [520, 336]])], 255)
    a = cv2.GaussianBlur(zona, (0, 0), 3)[ya:yb].astype(np.float32) / 255 * (1 - paso(y, pie - 4, pie + 4))
    # Los de la última fila que se queda, por delante del campo: su contorno de arriba.
    fila = np.zeros((im.shape[0] * 4, im.shape[1] * 4), np.uint8)
    for s in ([[80, 578], [82, 573], [90, 564], [97, 560], [107, 550], [117, 542], [124, 541], [140, 542], [143, 552], [147, 560], [155, 566], [168, 572], [175, 576], [176, 584]],
              [[192, 570], [193, 567], [207, 565], [215, 560], [225, 552], [235, 545], [243, 543], [250, 542], [256, 550], [262, 560], [270, 565], [280, 568], [291, 571], [288, 578], [215, 578]],
              [[270, 566], [280, 559], [290, 552], [297, 544], [302, 542], [318, 542], [325, 551], [333, 561], [345, 566], [359, 569], [345, 578], [290, 580]],
              [[325, 553], [340, 546], [350, 540], [360, 533], [367, 530], [374, 526], [380, 538], [388, 547], [400, 557], [401, 562], [340, 562]],
              [[520, 571], [530, 562], [537, 552], [545, 544], [553, 541], [561, 541], [570, 549], [580, 556], [590, 560], [599, 566], [599, 570], [575, 578]],
              [[620, 574], [635, 565], [650, 559], [660, 552], [665, 546], [683, 546], [692, 553], [699, 561], [710, 564], [719, 566], [719, 584], [625, 584]]):
        cv2.fillPoly(fila, [np.array(s) * 4 + 2], 255)
    fila = cv2.resize(fila, im.shape[1::-1], interpolation=cv2.INTER_AREA)[ya:yb].astype(np.float32) / 255
    a = (a * (1 - fila))[..., None]
    f[ya:yb] = f[ya:yb] * (1 - a) + nuevo * a
    guarda('sombreros', np.clip(f, 0, 255).round().astype(np.uint8))


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n, 'retocada')
