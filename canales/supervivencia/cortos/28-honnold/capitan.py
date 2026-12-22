"""
El Capitán de verdad para la maqueta en 3D (video/maqueta/paisaje.c): el relieve de 1 m del USGS (lidar de 2019, dominio público), el de
30 m de Copernicus para lo lejano, y dónde hay bosque y de qué color es el suelo según el satélite Sentinel-2. La piel de la pared no es
la real: sale de recursos/texturas.json. Se ejecuta con el Python de FastSD (numpy, scipy, PIL, cv2):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/28-honnold/capitan.py relieve    (1 min; baja 1,3 GB la primera vez)
  … capitan.py piel        las texturas y las planchas pegadas (al tener las imágenes)
  … capitan.py donde       los puntos con nombre de la pared (la ruta, la altura de un piso 60…), a recursos/capitan.json

x al este e y al norte desde el pie de la Nariz (E 267650, N 4179000 en la zona UTM 11), z sobre el nivel del mar.
"""
import json
import math
import os
import sys
import urllib.request

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

Image.MAX_IMAGE_PIXELS = None
AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../../../..'))
CACHE = os.path.expanduser('~/.cache/relieve')
SAL = os.path.join(REPO, 'salidas/supervivencia/cortos/28-honnold')
DAT = os.path.join(SAL, 'capitan')
E0, N0 = 267650, 4179000                      # el origen: el pie de la Nariz
OE, ES, SU, NO = 265500, 269700, 4177600, 4182000   # la malla de 1 m
USGS = 'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/CA_YosemiteNP_2019_D19/TIFF/USGS_1M_11_{}_CA_YosemiteNP_2019_D19.tif'
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/11/S/KB/2023/7/S2A_11SKB_20230705_0_L2A/{}.tif'


def baja(url, ruta):
    if not os.path.exists(ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        urllib.request.urlretrieve(url, ruta + '.parte')
        os.replace(ruta + '.parte', ruta)
    return Image.open(ruta)


def recorte(im, paso, borde=0):
    """El trozo de una hoja UTM que cubre la malla fina, con «borde» píxeles de más."""
    t = im.tag_v2[33922]
    x, y = int(round((OE - t[3]) / paso)) - borde, int(round((t[4] - NO) / paso)) - borde
    return np.asarray(im.crop((x, y, x + (ES - OE) // paso + 2 * borde, y + (NO - SU) // paso + 2 * borde)))


def latlon(E, N, lon0=-117.0):
    """De UTM (WGS84, hemisferio norte) a grados: las series de Snyder."""
    a, e2, k0 = 6378137.0, 0.00669437999, 0.9996
    x, m = (E - 500000) / k0, N / k0
    e1, ep = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2)), e2 / (1 - e2)
    mu = m / (a * (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256))
    f = mu + (1.5 * e1 - 27 * e1 ** 3 / 32) * np.sin(2 * mu) + (21 * e1 ** 2 / 16) * np.sin(4 * mu) + 151 * e1 ** 3 / 96 * np.sin(6 * mu)
    s, c, t = np.sin(f), np.cos(f), np.tan(f)
    C, T, n = ep * c * c, t * t, a / np.sqrt(1 - e2 * s * s)
    r, D = a * (1 - e2) / (1 - e2 * s * s) ** 1.5, x / n
    la = f - n * t / r * (D ** 2 / 2 - (5 + 3 * T + 10 * C - 4 * C * C - 9 * ep) * D ** 4 / 24)
    lo = (D - (1 + 2 * T + C) * D ** 3 / 6) / c
    return np.degrees(la), lon0 + np.degrees(lo)


def relieve():
    os.makedirs(DAT, exist_ok=True)
    hojas = [baja(USGS.format(h), os.path.join(CACHE, 'usgs', h + '.tif')) for h in ('x26y419', 'x26y418')]
    z = np.full((NO - SU, ES - OE), np.nan, np.float32)
    for im in hojas:
        t = im.tag_v2[33922]
        x, y = int(round(OE - t[3])), int(round(t[4] - NO))
        f = np.asarray(im.crop((x, max(y, 0), x + z.shape[1], min(y + z.shape[0], im.size[1]))), np.float32)
        d = z[max(y, 0) - y:][:f.shape[0]]
        d[:] = np.where(np.isnan(d) & (f > -1000), f, d)
    print('malla fina', z.shape, 'huecos', int(np.isnan(z).sum()), 'de', np.nanmin(z), 'a', np.nanmax(z))
    dy, dx = np.gradient(nd.gaussian_filter(z, 1.5))
    pend = np.hypot(dx, dy)
    # El satélite: el color y dónde hay plantas (el índice de vegetación), a 10 m.
    s2 = {b: recorte(baja(S2.format(b), os.path.join(CACHE, 's2', f'yose_S2A_11SKB_20230705_0_L2A_{b}.tif')), 10, 4) for b in ('TCI', 'B04', 'B08')}
    r, n = s2['B04'].astype(np.float32), s2['B08'].astype(np.float32)
    ver, luz = (n - r) / (n + r + 1), s2['TCI'].astype(np.float32).mean(-1)

    def fino(a, k=3):
        return cv2.resize(a.astype(np.float32), None, fx=10, fy=10, interpolation=cv2.INTER_CUBIC if k == 3 else cv2.INTER_LINEAR)[40:-40, 40:-40]
    V, Lz = fino(ver), fino(luz)
    rng = np.random.default_rng(28)
    ru = nd.gaussian_filter(rng.standard_normal(z.shape).astype(np.float32), 9)
    ru /= ru.std()
    rio = (V < 0.16) & (Lz < 62) & (pend < 0.35) & (z < 1240)
    rio = nd.binary_opening(rio, iterations=3)
    pasto = (V > 0.40) & (Lz > 58) & (pend < 0.16) & (z < 1235)
    monte = (V + 0.05 * ru > 0.36) & ~pasto & (pend < 1.45) & ~nd.binary_dilation(rio, iterations=6)
    # Un árbol en cada casilla de 6,5 m, corrido al azar: un cono de 18 a 52 m de alto.
    P = 6.5
    fj, ci = int(z.shape[0] / P) + 2, int(z.shape[1] / P) + 2
    ax, ay = (np.arange(ci)[None, :] + rng.uniform(0.1, 0.9, (fj, ci))) * P, (np.arange(fj)[:, None] + rng.uniform(0.1, 0.9, (fj, ci))) * P
    ii, jj = np.clip(ax.astype(int), 0, z.shape[1] - 1), np.clip(ay.astype(int), 0, z.shape[0] - 1)
    valle = np.clip((1700 - z[jj, ii]) / 350, 0, 1)
    alto = (17 + 20 * valle) * rng.uniform(0.62, 1.32, ax.shape) * (monte[jj, ii] & (rng.random(ax.shape) < np.clip((V[jj, ii] - 0.2) * 2.6, 0.25, 0.95)))
    radio = np.clip(alto * 0.115, 2.0, 5.2) * rng.uniform(0.85, 1.15, ax.shape)
    pie, tono = z[jj, ii], rng.random(ax.shape)
    Y, X = np.mgrid[0:z.shape[0], 0:z.shape[1]].astype(np.float32)
    cj, cc = (Y / P).astype(int), (X / P).astype(int)
    copa, hr, tn = np.full(z.shape, -1e9, np.float32), np.zeros(z.shape, np.float32), np.zeros(z.shape, np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            j, i = np.clip(cj + a, 0, fj - 1), np.clip(cc + b, 0, ci - 1)
            d = np.hypot(X - ax[j, i], Y - ay[j, i]) / radio[j, i]
            h = np.where((d < 1) & (alto[j, i] > 0), 1 - d ** 0.85, 0)
            k = pie[j, i] + alto[j, i] * h
            m = (h > 0) & (k > copa)
            copa[m], hr[m], tn[m] = k[m], h[m], tono[j, i][m]
    arbol = copa > z + 1.2
    # Una capa de roca lisa: el lidar mira desde arriba y en la pared deja escalones de un punto a otro.
    lisa = nd.gaussian_filter(z, 1.3)
    k = np.clip((pend - 1.2) / 1.2, 0, 1)
    base = z * (1 - k) + lisa * k
    alt = np.where(arbol, copa, base).astype(np.float32)
    alt.tofile(os.path.join(DAT, 'alto.f32'))
    base.astype(np.float32).tofile(os.path.join(DAT, 'roca.f32'))
    np.where(arbol, 1, np.where(rio, 2, 0)).astype(np.uint8).tofile(os.path.join(DAT, 'clase.u8'))
    np.clip((np.floor(tn * 3.999) + np.clip(hr, 0, 0.99)) / 4 * 255, 0, 255).astype(np.uint8).tofile(os.path.join(DAT, 'tinte.u8'))
    print(f'árboles: {int((alto > 0).sum())}, {arbol.mean():.0%} de la malla')
    # El suelo: el color del satélite sin lo quemado; donde hay bosque, tierra y maleza.
    t = s2['TCI'][4:-4, 4:-4].astype(np.float32) / 255
    li = np.minimum(t ** 2.2 * 0.62, 0.40)
    g = li.mean(-1, keepdims=True)
    li = g + (li - g) * 0.75
    mv = nd.zoom(monte.astype(np.float32), 0.1, order=1)[:li.shape[0], :li.shape[1], None]
    li = li * (1 - 0.75 * mv) + np.array([0.050, 0.046, 0.026]) * 0.75 * mv
    (np.clip(li, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(DAT, 'suelo.rgb'))
    # Lo lejano: Copernicus a 30 m, hundido donde ya está la malla fina.
    x, y = np.arange(-15000, 15000, 30.0), np.arange(20000, -9000, -30.0)
    EE, NN = np.meshgrid(x + E0, y + N0)
    la, lo = latlon(EE, NN)
    las, los = sorted({math.floor(la.min()), math.floor(la.max())}), sorted({math.floor(lo.min()), math.floor(lo.max())})

    def hoja(a, b):
        n = f"Copernicus_DSM_COG_10_N{a:02d}_00_W{-b:03d}_00_DEM"
        return np.asarray(baja(f'https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif', os.path.join(CACHE, n + '.tif')), np.float32)
    c = np.vstack([np.hstack([hoja(a, b) for b in range(los[0], los[-1] + 1)]) for a in reversed(range(las[0], las[-1] + 1))])
    f = nd.map_coordinates(c, [(las[-1] + 1 - la) * 3600, (lo - los[0]) * (c.shape[1] / len(range(los[0], los[-1] + 1)))], order=1).astype(np.float32)
    dentro = np.minimum.reduce([EE - OE, ES - EE, NN - SU, NO - NN])
    f -= np.clip((dentro - 20) / 60, 0, 1) * 1500   # del todo: a 30 m, la pared le salía por delante a la de verdad, y se veía a trozos
    f.tofile(os.path.join(DAT, 'lejos.f32'))
    with open(os.path.join(DAT, 'relieve.txt'), 'w') as t:
        print(f'malla alto.f32 {z.shape[1]} {z.shape[0]} {OE - E0} {NO - N0} 1', 'clase clase.u8', 'tinte tinte.u8', f'malla lejos.f32 {len(x)} {len(y)} -15000 20000 30',
              f'suelo suelo.rgb {li.shape[1]} {li.shape[0]} {OE - E0} {NO - N0} 10', sep='\n', file=t)
    print('lejos', f.shape, float(f.max()))


def tono(a, media, color=0.55, plano=0.55, contraste=1.0):
    """Una textura de roca sin su luz de estudio: se le quita parte de lo que cambia despacio y se lleva a la media del granito."""
    li = (a.astype(np.float32) / 255) ** 2.2
    g = li @ np.array([0.25, 0.60, 0.15], np.float32)
    lento = cv2.GaussianBlur(g, (0, 0), a.shape[1] * 0.16, borderType=cv2.BORDER_REFLECT)
    f = (lento.mean() / lento) ** plano
    li = g[..., None] + (li - g[..., None]) * color
    li *= f[..., None]
    m = li.mean((0, 1))
    li = (li / m) ** contraste
    return np.clip(li / li.mean((0, 1)) * np.array(media, np.float32), 0, 1)


RUMBO = math.radians(222)                     # hacia dónde mira la cara suroeste
DIFICIL = (-106.3, 224.5, 1902.0)             # el paso difícil (lo calcula donde())
MURO = np.array([0.338, 0.263, 0.180], np.float32)   # la pared junto al paso difícil con el sol del gancho, tal como sale en pantalla (lineal)
ALTO_PLANCHA = 5.04                           # metros de pared en la plancha «pared»: él mide 1,75


def sigue(im, n, monta, azar):
    """Alarga la roca n píxeles por la izquierda y por la derecha con la del lado contrario, montada «monta» píxeles con un borde irregular.
    En espejo se notaba: medio segundo de caleidoscopio alrededor de él, en pleno gancho."""
    w = im.shape[1]
    r = cv2.GaussianBlur(azar.normal(0, 1, (im.shape[0], monta)).astype(np.float32), (0, 0), 7)
    k = np.clip((np.linspace(0, 1, monta) - 0.5) * 3 + 0.5 + r / r.std() * 0.3, 0, 1)[..., None].astype(np.float32)
    der, izq = im[:, :n + monta], im[:, w - n - monta:]
    return np.concatenate([izq[:, :n], izq[:, n:] * (1 - k) + im[:, :monta] * k, im[:, monta:w - monta],
                           im[:, w - monta:] * (1 - k) + der[:, :monta] * k, der[:, monta:]], 1)


def pegada(im):
    """La plancha del gancho para pegarla a la pared: él solo y, debajo, su trozo de roca, llevada al color de la del plano, alargada por los
    cuatro lados y desvanecida (esta, solo de cerca: de lejos se vería el parche)."""
    h, w = im.shape[:2]
    lin = (im.astype(np.float32) / 255) ** 2.2
    # Él, aparte de la roca: la piel, la camiseta y el pelo se separan por el color (la roca es verdosa); el pantalón, por oscuro. Lo dudoso, con GrabCut.
    f = cv2.GaussianBlur(cv2.resize(im, (1080, 1920)).astype(np.float32), (0, 0), 2.5)
    c, lu = (f[..., 0] - f[..., 2]) / (f.sum(2) + 1), f @ np.array([0.3, 0.59, 0.11], np.float32)
    trozo = lambda *ps: cv2.fillPoly(np.zeros((1920, 1080), np.uint8), [np.array(p, np.int32) + (300, 600) for p in ps], 1) > 0
    donde = trozo([[104, 62], [182, 62], [182, 172], [250, 172], [256, 62], [326, 62], [326, 230], [302, 330], [294, 480], [312, 700], [312, 868], [238, 868], [238, 780],
                   [216, 596], [190, 700], [190, 856], [94, 856], [94, 640], [124, 480], [130, 330], [96, 230]])
    seguro = trozo([[190, 482], [226, 482], [224, 552], [192, 552]], [[118, 836], [150, 806], [172, 800], [174, 824], [148, 842]], [[256, 796], [274, 800], [298, 836], [292, 848], [270, 832]])
    m = np.where(donde, cv2.GC_PR_BGD, cv2.GC_BGD).astype(np.uint8)
    m[donde & ((c > 0.05) | (lu < 48))] = cv2.GC_PR_FGD
    m[donde & cv2.erode(((c > 0.14) | (lu < 34)).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) | seguro] = cv2.GC_FGD
    cv2.grabCut(np.clip(cv2.cvtColor(f, cv2.COLOR_RGB2BGR), 0, 255).astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    el, fila = (m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD), np.arange(1920)[:, None] - 600
    el &= ~((fila > 250) & (fila < 466) & (c < 0.10)) & ~((fila <= 250) & (c < 0.0) & (lu > 50))   # la sombra que él hace en la roca es de la roca
    el = el.astype(np.uint8)
    e = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    el = cv2.morphologyEx(cv2.morphologyEx(el, cv2.MORPH_OPEN, e(3)), cv2.MORPH_CLOSE, e(4))
    n, et, st, _ = cv2.connectedComponentsWithStats(el)
    el = np.isin(et, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 900]).astype(np.float32)
    el = cv2.GaussianBlur(cv2.resize(cv2.erode(el, e(1)), (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), w / 700)[..., None]
    s, fuera = w * 0.13, 1 - el
    baja = lambda a, s=s: cv2.GaussianBlur(a * fuera, (0, 0), s).reshape(h, w, -1) / (cv2.GaussianBlur(fuera, (0, 0), s)[..., None] + 1e-3)
    P = np.array([0.25, 0.60, 0.15], np.float32)
    luz = (lin @ P)[..., None] + 1e-4
    lenta, tinte = baja(luz), lin / luz
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.maximum(np.abs(x / w - 0.5), np.abs(y / h - 0.5)) * 2
    k = np.clip((r - 0.5) / 0.5, 0, 1)[..., None]                       # 0 alrededor de él; 1 en los bordes
    # La roca: la luz y el color de la pared, con su propio dibujo. En el centro, algo más oscura, para que él destaque.
    claro = np.exp(np.log(lenta) * 0.34 * (1 - k) + np.log(MURO @ P) * (1 - 0.34 * (1 - k)))
    color = MURO / (MURO @ P) * (1 + (0.30 - 0.22 * k) * (tinte / tinte[el[..., 0] < 0.05].mean(0) - 1))
    q = np.clip((r - 0.72) / 0.24, 0, 1)[..., None]; q = q * q * (3 - 2 * q)   # en los bordes, además, sin manchas grandes: hacían una franja oscura al montarlos
    plana = np.exp(np.log(lenta) * (1 - q) + np.log(baja(luz, w * 0.03)) * q)
    roca = claro * (luz / plana) ** (1 - 0.35 * k) * color
    sal = roca * fuera + lin * el * np.array([1.30, 1.16, 1.0], np.float32)
    a, b = int(0.42 * w), int(0.30 * h)
    azar = np.random.default_rng(28)                                    # lo que se monta queda fuera del primer encuadre (el 92 % de la plancha)
    sal = sigue(sal.astype(np.float32), a, int(0.038 * w), azar)
    sal = sigue(sal.transpose(1, 0, 2), b, int(0.038 * h), azar).transpose(1, 0, 2)
    solo = cv2.copyMakeBorder(cv2.GaussianBlur(el, (0, 0), w / 900), b, b, a, a, cv2.BORDER_CONSTANT)
    H, W = sal.shape[:2]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = np.clip(np.minimum(x, W - 1 - x) / a, 0, 1), np.clip(np.minimum(y, H - 1 - y) / b, 0, 1)
    al = dx * dx * (3 - 2 * dx) * dy * dy * (3 - 2 * dy)
    r = cv2.GaussianBlur(azar.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), w / 200)
    al = np.clip(al + cv2.resize(r / r.std(), (W, H), interpolation=cv2.INTER_CUBIC) * 0.22 * np.sqrt(4 * al * (1 - al)), 0, 1) * (al > 0)   # sin forma de rectángulo
    # La curva final del motor (curva(), en base.h), al revés: que la plancha se vea como es.
    sal = np.clip(sal, 0, 0.93)
    A, B, C = 2.51 - 2.43 * sal, 0.03 - 0.59 * sal, -0.14 * sal
    sal = np.clip((-B + np.sqrt(B * B - 4 * A * C)) / (2 * A), 0, 1)
    rgb = (sal ** (1 / 2.2) * 255 + 0.5).astype(np.uint8)
    return [np.dstack([rgb, (q * 255 + 0.5).astype(np.uint8)]) for q in (solo, al)], ALTO_PLANCHA * W / h


def piel():
    """Las texturas de la pared y las planchas pegadas a ella, y el paisaje.txt que lee el motor."""
    T, L = os.path.join(SAL, 'texturas'), [open(os.path.join(DAT, 'relieve.txt')).read().strip()]

    def abre(n):
        return np.asarray(Image.open(n).convert('RGB'))

    def guarda(n, li):
        (np.clip(li, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(DAT, n))
        return f'{n} {li.shape[1]} {li.shape[0]}'
    GRANITO = (0.335, 0.315, 0.282)
    so = tono(abre(os.path.join(T, 'tex_so.png'))[62:], GRANITO)
    se = os.path.join(T, 'tex_se.png')
    se = tono(abre(se)[62:], GRANITO, plano=0.85) if os.path.exists(se) else so[:, ::-1]
    # La cara suroeste, el doble de ancha y con otra textura a la izquierda: repetida en espejo, sus manchas claras parecían dos caras.
    an, me = so.shape[1], 90
    otra = se[:, ::-1] * (so.mean((0, 1)) / se.mean((0, 1)))
    k = np.clip((np.arange(an) - (an - me)) / me, 0, 1)[None, :, None]
    ancha = np.concatenate([otra[:, :an - me], otra[:, an - me:] * (1 - k[:, an - me:]) + so[:, :me] * k[:, an - me:], so[:, me:]], 1)
    u = np.array([math.cos(math.radians(222)), -math.sin(math.radians(222))])   # hacia la izquierda, mirando la pared
    m = 540 * ancha.shape[1] / an
    c = np.array([-95, 130]) + u * (m - 540) / 2
    L.append(f'cara {guarda("so.rgb", ancha)} 222 {c[0]:.1f} {c[1]:.1f} 1790 {m:.0f}')
    L.append(f'cara {guarda("se.rgb", se)} 155 260 170 1770 560')
    L.append(f'cara {guarda("o.rgb", se[:, ::-1])} 276 -190 430 1740 620')
    ce = os.path.join(T, 'tex_cerca.png')
    if os.path.exists(ce):
        L.append(f'grano {guarda("cerca.rgb", tono(abre(ce), GRANITO, color=0.35, plano=0.9))} 60')
    for f in (os.path.join(SAL, 'img', 'pared.jpg'), os.path.join(SAL, 'img', 'pared.png')):   # la ampliada, si ya está
        if os.path.exists(f):
            qs, m = pegada(abre(f))
            n = np.array([math.sin(RUMBO), math.cos(RUMBO)])
            c = np.array(DIFICIL[:2]) + n * 2.5
            for q, nom in zip(qs, ('hombre', '_roca')):
                q.tofile(os.path.join(DAT, nom + '.rgba'))
                L.append(f'pegada {nom} {nom}.rgba {q.shape[1]} {q.shape[0]} 222 {c[0]:.2f} {c[1]:.2f} {DIFICIL[2]:.2f} {m:.3f}')
            break
    open(os.path.join(DAT, 'paisaje.txt'), 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L))


# La ruta Freerider, a ojo sobre la cara suroeste (los croquis la dibujan sobre fotos): metros a la izquierda de la Nariz, mirando la
# pared de frente, y altitud. Fijas, las alturas publicadas: el paso difícil, a 518 m del pie; el piso 60 de 2016, a unos 180.
RUTA = [(-112, 1384), (-116, 1440), (-110, 1500), (-116, 1564), (-124, 1622), (-150, 1664), (-192, 1690), (-226, 1722), (-222, 1790), (-206, 1850),
        (-198, 1902), (-203, 1962), (-214, 2030), (-222, 2090), (-242, 2124), (-248, 2180), (-250, 2232)]
SITIOS = {'pie': (-112, 1384), 'piso60': (-116, 1564), 'dificil': (-198, 1902)}
NARIZ = (-6.0, 40.0)


def pared(roca, s, z, fuera=1.0):
    """El punto de la cara suroeste a s metros de la Nariz y a z de altitud, un poco por fuera de la roca."""
    n = np.array([math.sin(RUMBO), math.cos(RUMBO)])
    d = np.arange(500, -500, -0.5)
    x, y = NARIZ[0] - n[1] * s + n[0] * d, NARIZ[1] + n[0] * s + n[1] * d
    h = nd.map_coordinates(roca, [NO - N0 - y, x - (OE - E0)], order=1)
    k = np.argmax(h >= z)
    k = k if h[k] >= z else int(h.argmax())
    return [round(float(v), 1) for v in (x[k] + n[0] * fuera, y[k] + n[1] * fuera, min(z, h.max()))]


def donde():
    roca = np.fromfile(os.path.join(DAT, 'roca.f32'), np.float32).reshape(NO - SU, ES - OE)
    pts = {f'r{i:02d}': pared(roca, s, z) for i, (s, z) in enumerate(RUTA)}
    pts.update({k: pared(roca, *v) for k, v in SITIOS.items()})
    pts.update({f't{i}': [2, -36, 1276 + 330 * i] for i in range(4)})   # tres torres Eiffel, una sobre otra, al pie de la Nariz
    pts.update({f'h{i}': [round(a + (b - a) * i * 100 / 518, 1) for a, b in zip(pts['dificil'], pts['pie'])] for i in range(1, 6)})   # cada 100 m, del paso difícil al suelo
    n = np.array([math.sin(RUMBO), math.cos(RUMBO)])
    pts['cuerpo'] = [round(float(v), 2) for v in (*(np.array(DIFICIL[:2]) + n * 2.5), DIFICIL[2] - 0.4)]   # el centro del hombre pegado a la roca
    ruta = os.path.join(AQUI, 'recursos/capitan.json')
    j = json.load(open(ruta))
    j['puntos'] = pts
    lin = ['{', ' "_nota": ' + json.dumps(j['_nota'], ensure_ascii=False) + ',', ' "motor": "paisaje",', ' "datos": ' + json.dumps(j['datos']) + ',', ' "revelado": ' + json.dumps(j.get('revelado')) + ',', ' "puntos": ' + json.dumps(pts) + ',', ' "planos": {']
    lin.append(',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in j['planos'].items()))
    open(ruta, 'w').write('\n'.join(lin) + '\n }\n}\n')
    for k, v in pts.items():
        print(k, v)


if __name__ == '__main__':
    {'relieve': relieve, 'piel': piel, 'donde': donde}[sys.argv[1]]()
