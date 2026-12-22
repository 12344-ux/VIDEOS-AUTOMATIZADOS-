"""
El mapa del corto: el relieve real de la senda Stampede, en Alaska (Copernicus DEM GLO-30), con los ríos, los lagos y la senda de
OpenStreetMap (recursos/osm.json). Dos hojas del mismo sitio, con el oeste arriba para que el camino suba por la pantalla:

- mapa_noche.jpg: la zona entera, a oscuras, con la luz de la marca. Es la que acompaña el viaje.
- mapa_papel.jpg: la zona del río, como un mapa topográfico impreso (curvas de nivel cada 100 pies, como los del USGS de Alaska).
  Es el secreto del corto: lo que él no llevaba. La estación de aforo y su cable están donde estaban.

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/25-mccandless/mapa.py

Escribe las dos hojas en salidas/…/img/ y recursos/mapa.json (los trazos y los puntos, en metros desde el vado: x hacia la derecha,
que es el norte; y hacia abajo, que es el este). Hay que citar los datos: Copernicus DEM y © OpenStreetMap contributors.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../../../..'))
sys.path.insert(0, os.path.join(REPO, 'video/relieve'))
from terreno import N, hoja  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
IMG = os.path.join(REPO, 'salidas', os.path.relpath(AQUI, os.path.join(REPO, 'canales')), 'img')
M = json.load(open(os.path.join(AQUI, 'recursos/osm.json')))
LON0, LAT0 = M['vado']
MY, MX = 111_132 - 560 * math.cos(math.radians(2 * LAT0)), 111_413 * math.cos(math.radians(LAT0)) - 94 * math.cos(math.radians(3 * LAT0))
PIE = 0.3048


def m(p):
    """[lon, lat] → metros en la hoja: (norte, este)."""
    return ((p[1] - LAT0) * MY, (p[0] - LON0) * MX)


def alturas(hj):
    """Alturas en cada píxel de la hoja (con el norte a la derecha y el este hacia abajo)."""
    z = hoja(63, -150)
    n, e = hj.caja[0] + np.arange(hj.W) * hj.res, hj.caja[2] + np.arange(hj.H) * hj.res
    filas, cols = (64 - (LAT0 + n / MY)) * N, (LON0 + e / MX + 150) * z.shape[1]
    z = nd.gaussian_filter(z[int(filas.min()) - 40:int(filas.max()) + 40, :], (2.0, 1.0))
    ff, cc = np.meshgrid(filas - (int(filas.min()) - 40), cols, indexing='xy')
    return nd.map_coordinates(z, [ff, cc], order=3, mode='nearest').astype(np.float32)   # filas: el este hacia abajo


def curvas(h, cada, ancho):
    """Curvas de nivel de grosor constante (en píxeles), suaves: distancia a la cota más cercana partida por la pendiente."""
    gy, gx = np.gradient(h)
    g = np.hypot(gx, gy)
    d = np.abs((h / cada + 0.5) % 1 - 0.5) * cada / np.maximum(g, 1e-4)
    return np.clip(ancho / 2 + 0.5 - d, 0, 1) * np.clip(g / 0.05, 0, 1)


def sombra(h, res, k=1.0):
    gy, gx = np.gradient(h, res)
    az, el = math.radians(135), math.radians(42)   # la luz, desde arriba a la izquierda de la hoja
    nx, ny, nz = -gx * k, -gy * k, 1
    luz = (nx * -math.cos(az - math.pi / 2) * math.cos(el) + ny * -math.sin(az - math.pi / 2) * math.cos(el) + nz * math.sin(el)) / np.sqrt(nx * nx + ny * ny + 1)
    return luz


def trenzas(l, ancho, n, semilla):
    """El río, en brazos que se cruzan dentro de su cauce, como los de Alaska."""
    p = np.array(l)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.arange(0, s[-1], 12.0)
    x, y = np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])
    x, y = nd.gaussian_filter1d(x, 3), nd.gaussian_filter1d(y, 3)
    dx, dy = np.gradient(x), np.gradient(y)
    k = np.hypot(dx, dy) + 1e-6
    r = np.random.default_rng(semilla)
    for q in range(n):
        o = sum(r.uniform(0.4, 1) * np.sin(t / r.uniform(90, 330) + r.uniform(0, 7)) for _ in range(3)) / 2.2 * ancho / 2
        o = o if q else o * 0.45
        yield list(zip(x - dy / k * o, y + dx / k * o)), (1.0 if q == 0 else r.uniform(0.35, 0.7))


class Hoja:
    def __init__(self, caja, res, ss=2):
        self.caja, self.res, self.ss = caja, res, ss
        self.W, self.H = round((caja[1] - caja[0]) / res), round((caja[3] - caja[2]) / res)

    def px(self, p, k=1):
        return ((p[0] - self.caja[0]) / self.res * k, (p[1] - self.caja[2]) / self.res * k)

    def mascara(self, dibuja):
        im = Image.new('L', (self.W * self.ss, self.H * self.ss), 0)
        dibuja(ImageDraw.Draw(im), lambda l: [self.px(p, self.ss) for p in l], self.ss / self.res)   # px por metro
        return np.asarray(im.resize((self.W, self.H), Image.BOX), np.float32) / 255


def capas(hj):
    rios = {n: [[m(p) for p in t] for t in l] for n, l in M['rios'].items()}

    def lineas(g, l, ancho, k, v=255):
        g.line(l, fill=v, width=max(1, round(ancho * k)), joint='curve')

    def cauce(g, f, k):
        for n, l in rios.items():
            for t in l:
                lineas(g, f(t), {'Teklanika River': 230, 'Savage River': 120}.get(n, 60), k)

    def agua(g, f, k):
        for i, (n, l) in enumerate(rios.items()):
            for j, t in enumerate(l):
                a = {'Teklanika River': (150, 5, 26), 'Savage River': (70, 3, 18)}.get(n, (20, 1, 13))
                for b, w in trenzas(t, a[0], a[1], 10 * i + j):
                    lineas(g, f(b), a[2] * w, k)

    def arroyos(g, f, k):
        for l in M['arroyos']:
            lineas(g, f([m(p) for p in l]), 7, k)

    def lagos(g, f, k):
        for l in M['agua']:
            if len(l) > 2:
                g.polygon(f([m(p) for p in l]), fill=255)
    return [hj.mascara(d) for d in (cauce, agua, arroyos, lagos)]


def mezcla(im, color, a):
    return im + (np.array(color, np.float32) - im) * a[..., None]


def ruido(forma, sigma, semilla):
    z = nd.gaussian_filter(np.random.default_rng(semilla).standard_normal((forma[0] // 4 + 1, forma[1] // 4 + 1)).astype(np.float32), sigma / 4)
    z = nd.zoom(z, 4, order=1)[:forma[0], :forma[1]]
    return z / z.std()


def noche():
    hj = Hoja((-9000, 8000, -20000, 19000), 6)
    h = alturas(hj)
    cauce, agua, arroyos, lagos = capas(hj)
    s = sombra(h, hj.res, 3.2)
    luz = np.clip((s - 0.45) * 1.5 + 0.5, 0, 1.3)
    alto = np.clip((h - 480) / 900, 0, 1)
    im = np.stack([13 + 38 * luz + 26 * alto * luz, 16 + 41 * luz + 25 * alto * luz, 21 + 45 * luz + 24 * alto * luz], -1).astype(np.float32)
    im = mezcla(im, (128, 140, 152), 0.13 * curvas(h, 100 * PIE, 1.0) + 0.20 * curvas(h, 500 * PIE, 1.5))
    im = mezcla(im, (70, 88, 104), 0.35 * nd.gaussian_filter(cauce, 6))
    im = mezcla(im, (98, 148, 178), np.maximum(0.95 * agua, np.maximum(0.40 * arroyos, 0.62 * lagos)))
    im += np.random.default_rng(3).normal(0, 1.6, im.shape[:2])[..., None]
    Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(os.path.join(IMG, 'mapa_noche.jpg'), quality=91)
    return hj


def letras(im, texto, p, s0, tam, color, fuente='LiberationSerif-Italic', aire=0.0, alza=0.0):
    """Un rótulo de mapa: cada letra, girada, sobre la línea p (en píxeles de la hoja) desde la distancia s0."""
    f = ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/{fuente}.ttf', tam)
    p = np.array(p, np.float64)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    for c in texto:
        w = f.getlength(c)
        q = [np.array([np.interp(s0 + d, s, p[:, i]) for i in (0, 1)]) for d in (0, w)]
        d = (q[1] - q[0]) / (np.linalg.norm(q[1] - q[0]) + 1e-6)
        x, y = (q[0] + q[1]) / 2 + np.array([-d[1], d[0]]) * alza
        k = 3 * tam
        t = Image.new('L', (k, k), 0)
        ImageDraw.Draw(t).text((k / 2, k / 2 + tam * 0.33), c, font=f, fill=255, anchor='ms')
        t = t.rotate(-math.degrees(math.atan2(d[1], d[0])), resample=Image.BICUBIC)
        im.paste(Image.new('RGB', t.size, color), (round(x - k / 2), round(y - k / 2)), t)
        s0 += w + aire


def suave(l, k):
    """La línea, sin sus curvas pequeñas: para que un rótulo la siga sin temblar."""
    p = np.array(l, np.float64)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], 800)
    q = np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)
    return nd.gaussian_filter1d(q, k * 800 / s[-1], axis=0, mode='nearest')


def papel():
    hj = Hoja((-4200, 4800, -9000, 7400), 2.5)
    h = alturas(hj)
    cauce, agua, arroyos, lagos = capas(hj)
    im = np.ones((hj.H, hj.W, 3), np.float32) * np.array((240, 232, 214), np.float32)
    bosque = np.clip((790 - h + 60 * ruido(h.shape, 60, 5)) / 40, 0, 1) * (1 - np.clip(nd.gaussian_filter(cauce, 8) * 1.6, 0, 1))
    im = mezcla(im, (208, 222, 186), 0.85 * bosque)
    im *= (0.86 + 0.20 * np.clip((sombra(h, hj.res, 2.0) - 0.4) * 1.6, 0, 1))[..., None]
    # El cauce, con el punteado de la grava.
    puntos = nd.gaussian_filter((np.random.default_rng(8).random(h.shape) > 0.985).astype(np.float32), 0.9)
    im = mezcla(im, (246, 240, 226), 0.9 * cauce)
    im = mezcla(im, (150, 128, 100), np.clip(puntos * 5, 0, 1) * cauce * 0.75)
    libre = 1 - np.clip(cauce + lagos, 0, 1)
    im = mezcla(im, (178, 124, 80), libre * np.maximum(0.62 * curvas(h, 100 * PIE, 1.7), 0.92 * curvas(h, 500 * PIE, 3.4)))
    im = mezcla(im, (62, 128, 176), np.maximum(0.95 * agua, 0.75 * arroyos))
    borde = np.clip(nd.gaussian_filter(lagos, 1.5) * 4 * (1 - nd.gaussian_filter(lagos, 1.5)), 0, 1)
    im = mezcla(im, (186, 216, 232), lagos)
    im = mezcla(im, (62, 128, 176), 0.8 * borde)
    # La cuadrícula de una milla.
    x = np.arange(hj.W) * hj.res + hj.caja[0]
    y = np.arange(hj.H) * hj.res + hj.caja[2]
    raya = np.maximum(np.clip(1.6 - np.abs((x / 1609.34 + 0.5) % 1 - 0.5) * 1609.34 / hj.res, 0, 1)[None, :],
                      np.clip(1.6 - np.abs((y / 1609.34 + 0.35) % 1 - 0.5) * 1609.34 / hj.res, 0, 1)[:, None])
    im = mezcla(im, (196, 92, 74), 0.30 * raya)

    # Lo impreso: la senda a trazos, el cable con sus dos torres y los nombres (en inglés, como los de un mapa de allí).
    im = Image.fromarray(np.clip(im, 0, 255).astype('uint8'))
    g, negro, azul = ImageDraw.Draw(im), (48, 42, 38), (34, 92, 142)
    senda = [hj.px(m(q)) for q in M['senda']]
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(senda), axis=0).T))])
    en = lambda d: (float(np.interp(d, s, [q[0] for q in senda])), float(np.interp(d, s, [q[1] for q in senda])))
    for d in np.arange(0, s[-1], 34):
        g.line([en(d + i * 4) for i in range(6)], fill=negro, width=5, joint='curve')
    a, b = [np.array(hj.px(m(q))) for q in M['cable']]
    v = (b - a) / np.linalg.norm(b - a)
    a, b = a - v * 26, b + v * 26   # de orilla a orilla del cauce
    g.line([tuple(a), tuple(b)], fill=negro, width=5)
    for q in (a, b):
        g.rectangle([q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8], fill=(240, 232, 214), outline=negro, width=4)
    ImageDraw.Draw(im).text((b[0] - 58, b[1] - 84), 'Cable', font=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', 46), fill=negro)
    rio = next(t for t in ([m(q) for q in t] for t in M['rios']['Teklanika River']) if min(math.dist(q, (0, 0)) for q in t) < 100)
    r = suave([hj.px(q) for q in rio], 260)
    r = r if r[0][0] < r[-1][0] else r[::-1]   # de izquierda a derecha
    ds = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r, axis=0).T))])
    donde = lambda n: float(ds[int(np.argmin(np.abs(r[:, 0] - (n - hj.caja[0]) / hj.res)))])
    letras(im, 'TEKLANIKA', r, donde(-3300), 62, azul, aire=34, alza=-92)
    letras(im, 'RIVER', r, donde(2700), 62, azul, aire=34, alza=-92)
    for desde in (0.60, 0.24):   # la senda, a los dos lados del río
        t = suave(senda, 120)
        t = t if t[0][1] > t[-1][1] else t[::-1]
        dentro = [i for i, q in enumerate(t) if 200 < q[0] < hj.W - 200 and 200 < q[1] < hj.H - 200]
        t = t[dentro[0]:dentro[-1] + 1]
        largo = float(np.hypot(*np.diff(t, axis=0).T).sum())
        letras(im, 'STAMPEDE  TRAIL', t, largo * desde, 48, negro, 'LiberationSans-Regular', aire=14, alza=-62)
    im = np.asarray(im, np.float32)

    # El margen, el marco con sus coordenadas, los dobleces (3 × 4 paneles iguales) y el papel usado.
    k = 92
    marco = np.ones(h.shape, np.float32)
    marco[k:-k, k:-k] = 0
    im = mezcla(im, (243, 236, 220), marco)
    im = Image.fromarray(np.clip(im, 0, 255).astype('uint8'))
    g = ImageDraw.Draw(im)
    g.rectangle([k, k, hj.W - k, hj.H - k], outline=negro, width=5)
    letra = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', 34)
    for minuto in range(52, 58):   # el norte, a la derecha: las latitudes van por arriba y por abajo
        n = (63 + minuto / 60 - LAT0) * MY
        xx = (n - hj.caja[0]) / hj.res
        if k + 60 < xx < hj.W - k - 60:
            for y0, y1, yt in ((k - 26, k, k - 62), (hj.H - k, hj.H - k + 26, hj.H - k + 30)):
                g.line([(xx, y0), (xx, y1)], fill=negro, width=4)
                g.text((xx, yt), f"63°{minuto}'", font=letra, fill=negro, anchor='ma')
    im = np.asarray(im, np.float32)
    for eje, paneles, largo in ((np.arange(hj.W)[None, :], 3, hj.W), (np.arange(hj.H)[:, None], 4, hj.H)):
        d = ((eje / largo * paneles + 0.5) % 1 - 0.5) * largo / paneles   # px hasta el doblez
        dentro = (eje > largo * 0.1) & (eje < largo * 0.9)
        im = im * (1 - dentro * (0.13 * np.exp(-(d / 9) ** 2) - 0.06 * np.exp(-((d - 20) / 16) ** 2)))[..., None]
    im = im * (1 + 0.018 * ruido(h.shape, 90, 1) + 0.010 * ruido(h.shape, 5, 2))[..., None]
    Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(os.path.join(IMG, 'mapa_papel.jpg'), quality=91)
    return hj


def recorta(l, caja, margen=400):
    k = [i for i, p in enumerate(l) if caja[0] - margen < p[0] < caja[1] + margen and caja[2] - margen < p[1] < caja[3] + margen]
    return [[round(v) for v in p] for p in l[k[0]:k[-1] + 1]] if k else []


if __name__ == '__main__':
    os.makedirs(IMG, exist_ok=True)
    a, b = noche(), papel()
    senda = [m(p) for p in M['senda']]   # de Eightmile Lake (el este) al autobús y más allá
    vado, bus = m(M['vado']), m(M['autobus'])
    cerca = lambda l, q: min(range(len(l)), key=lambda i: math.dist(l[i], q))
    i, j = cerca(senda, vado), cerca(senda, bus)
    rio = [[m(p) for p in t] for t in M['rios']['Teklanika River']]
    rio = next(t for t in rio if min(math.dist(p, vado) for p in t) < 100)
    cable = [m(p) for p in M['cable']]
    k0, k1 = cerca(rio, vado), cerca(rio, cable[0])
    datos = dict(noche=dict(caja=a.caja, res=a.res, ancho=a.W, alto=a.H), papel=dict(caja=b.caja, res=b.res, ancho=b.W, alto=b.H),
                 ida=recorta(senda[:i + 1], a.caja), vuelta=recorta(senda[i:j + 1], a.caja), rio=recorta(rio, a.caja),
                 tramo=[[round(v) for v in p] for p in rio[min(k0, k1):max(k0, k1) + 1]],
                 vado=[round(v) for v in vado], autobus=[round(v) for v in bus], cable=[[round(v) for v in p] for p in cable])
    json.dump(datos, open(os.path.join(AQUI, 'recursos/mapa.json'), 'w'), separators=(',', ':'))
    print({k: (len(v) if len(v) > 4 else v) for k, v in datos.items()})
