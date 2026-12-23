"""
La costa de Katmai y el lago de Kaflia de verdad para la maqueta en 3D (video/maqueta/paisaje.c): el color es una imagen real del satélite
Sentinel-2 (16 de octubre de 2024, 10 m por píxel) con las sombras del sol bajo levantadas, y la altura, la de Copernicus GLO-30. Los
matorrales, uno a uno, el tamaño de la carpa y por dónde van los senderos son dibujo: el informe del parque dice que la carpa estaba donde
se cruzaban varios caminos de osos, junto al lago, no por dónde iba cada uno. Con el Python de FastSD (numpy, scipy, PIL, cv2); la primera
vez baja unos 500 MB:

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/30-treadwell/kaflia.py          los datos (mallas, color, matorral)
  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/30-treadwell/kaflia.py donde    los puntos de los senderos, a recursos/kaflia.json

Hay que citarlo: «Contiene datos modificados de Copernicus Sentinel (2024)» y «Relieve: Copernicus DEM GLO-30 (© DLR e.V. y Airbus)».
x al este e y al norte desde el campamento (58,2474° N 154,2569° O; E 426224, N 6456943 en la zona UTM 5), z sobre el mar.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '../28-honnold'))
from capitan import CACHE, REPO, baja, latlon  # noqa: E402

DAT = os.path.join(REPO, 'salidas/supervivencia/cortos/30-treadwell/kaflia')
E0, N0 = 426224, 6456943
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/5/V/ME/2024/10/S2B_5VME_20241016_0_L2A/{}.tif'
SOL = (174.0, 22.5)                    # de dónde venía el sol en la imagen, y a qué altura
MAPA, LEJOS, PL = 24000, 24000, 15.0   # medio lado del color y de la malla gruesa, y su paso
MEDIA, P = 1800, 1.25                  # los de la fina, alrededor del campamento
# Los senderos (esquema): los dos de la orilla, los dos que bajan de la ladera y el del arroyo. Metros desde la carpa.
SENDAS = [[(560, 210), (430, 130), (300, 28), (170, -22), (70, -18), (0, 0)], [(-640, 60), (-500, -8), (-350, 4), (-210, 12), (-90, 6), (0, 0)],
          [(420, -430), (330, -300), (210, -190), (110, -92), (0, 0)], [(-300, -470), (-230, -330), (-120, -215), (-60, -95), (0, 0)], [(110, -560), (60, -420), (48, -260), (22, -120), (0, 0)]]


def suave(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def alturas(X, Y):
    """El relieve de Copernicus en una rejilla de metros desde el campamento."""
    h = np.zeros(X.shape, np.float32)
    dems = {}
    for lon in (-156, -155, -154):
        hoja = f'Copernicus_DSM_COG_10_N58_00_W{-lon}_00_DEM'
        dems[lon] = nd.gaussian_filter(np.asarray(baja(f'https://copernicus-dem-30m.s3.amazonaws.com/{hoja}/{hoja}.tif', os.path.join(CACHE, hoja + '.tif')), np.float32), 0.7)
    for i in range(0, X.shape[0], 250):
        la, lo = latlon(X[i:i + 250].astype(np.float64) + E0, Y[i:i + 250].astype(np.float64) + N0, lon0=-153.0)
        for lon, d in dems.items():
            m = (lo >= lon) & (lo < lon + 1) & (la >= 58) & (la < 59)
            if m.any():
                h[i:i + 250][m] = nd.map_coordinates(d, [(59 - la[m]) * 3600, (lo[m] - lon) * d.shape[1]], order=1, mode='nearest')
    return h


def rejilla(media, p):
    n = int(2 * media / p)
    X, Y = np.meshgrid(-media + np.arange(n) * p, media - np.arange(n) * p)
    return X.astype(np.float32), Y.astype(np.float32)


def color():
    """La imagen de satélite sin sus sombras: (color, agua, relieve de 10 en 10 m)."""
    b = []
    for q in ('B04', 'B03', 'B02', 'B08'):
        im = baja(S2.format(q), os.path.join(CACHE, 's2', f'kaflia_20241016_{q}.tif'))
        t = im.tag_v2[33922]
        x, y, n = int(round((E0 - MAPA - t[3]) / 10)), int(round((t[4] - N0 - MAPA) / 10)), MAPA // 5
        b.append(np.asarray(im.crop((x, y, x + n, y + n)), np.float32) / 10000)
    c, nir = np.dstack(b[:3]), b[3]
    X, Y = rejilla(MAPA, 10)
    h = alturas(X + 5, Y - 5)
    # Lo que tapaba el relieve con el sol de aquel momento, de 20 en 20 m.
    z, a, e = h[::2, ::2], math.radians(SOL[0]), math.tan(math.radians(SOL[1]))
    tapa = np.zeros(z.shape, np.float32)
    for r in np.r_[np.arange(1, 12), np.geomspace(12, 170, 34)]:
        lej = nd.shift(z, (r * math.cos(a), -r * math.sin(a)), order=1, mode='nearest')   # la altura que hay r celdas hacia el sol
        tapa = np.maximum(tapa, lej - z - r * 20 * e)
    s = cv2.resize(tapa, (n, n), interpolation=cv2.INTER_LINEAR) > 2
    r, g, a = c[..., 0], c[..., 1], c[..., 2]
    plano = nd.generic_gradient_magnitude(h, nd.sobel) < 0.6
    agua = nd.binary_opening((((g - nir) / (g + nir + 1e-4) > 0.12) & (nir < 0.06) & ~s) | (plano & (nir < 0.05) & (h > 0.5)) | (h < 0.4), iterations=1)
    s = nd.binary_dilation(s, iterations=3) & (r < 1.12 * a) & (r < 0.35) & ~agua
    s = nd.binary_closing(nd.binary_opening(s, iterations=1), iterations=3)
    k = nd.gaussian_filter(s.astype(np.float32), 1.0)[..., None]
    junto = nd.binary_dilation(s, iterations=25) & ~nd.binary_dilation(s, iterations=3) & ~agua & (r < 0.2)
    gan = np.median(c[junto], 0) / np.median(c[s], 0)
    print(f'en sombra {s.sum() * 1e-4:.0f} km²; al sol, {np.round(gan, 2)} veces; agua {agua.sum() * 1e-4:.0f} km²')
    c = np.dstack([nd.gaussian_filter(c[..., i], 0.9) for i in range(3)]) * k * gan + c * (1 - k)
    return c, agua, h


def senda(d):
    """Los puntos de un sendero, cada 4 m, con su serpenteo."""
    q = np.array(d, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    t = np.arange(0, s[-1], 4.0)
    x, y = (nd.gaussian_filter1d(np.interp(t, s, q[:, i]), 6, mode='nearest') for i in (0, 1))
    v = np.minimum(1, (s[-1] - t) / 60) * 7 * np.sin(t / 37 + d[0][0])
    dx, dy = np.gradient(x), np.gradient(y)
    m = np.hypot(dx, dy)
    x, y = x - v * dy / m, y + v * dx / m
    return np.r_[x, 0], np.r_[y, 0]


def main():
    os.makedirs(DAT, exist_ok=True)
    c, agua, h10 = color()
    n0 = c.shape[0]
    gris = c.mean(-1, keepdims=True)
    q = np.abs(np.linspace(-1, 1, n0))
    k = suave(np.maximum(q[:, None], q[None, :]), 0.80, 0.99)[..., None]
    mar = agua & (h10 < 0.4)
    fondo = np.median(c[mar], 0)
    lej = nd.distance_transform_edt(mar) * 10
    k2 = suave(lej, 60, 500)[..., None]   # el grano y las crestas del mar abierto, fuera: las olas las pone la maqueta
    c = c * (1 - k2) + np.dstack([nd.gaussian_filter(c[..., i], 6) for i in range(3)]) * k2
    c = np.where(mar[..., None], c * (1 - k) + fondo * k, c)
    k = suave(np.maximum(q[:, None], q[None, :]), 0.9965, 0.9993)[..., None]   # el filo del mapa, del color del mar: más allá se repite hasta el horizonte (muy fino: en una cresta se ve)
    c = c * (1 - k) + fondo * k
    gris = c.mean(-1, keepdims=True)
    c = np.clip(gris + (c - gris) * 1.22, 0.002, 0.80)
    (c ** (1 / 2.2) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(DAT, 'suelo.rgb'))
    Image.fromarray(np.clip(c ** (1 / 2.2) * 255 * 1.35, 0, 255).astype(np.uint8)[n0 // 2 - 300:n0 // 2 + 300, n0 // 2 - 300:n0 // 2 + 300]).save(os.path.join(DAT, 'ver.png'))

    X, Y = rejilla(MEDIA, P)
    n = X.shape[0]

    def fino(m, s=0.8):
        return cv2.remap(nd.gaussian_filter(m.astype(np.float32), s), (X + MAPA) / 10 - 0.5, (MAPA - Y) / 10 - 0.5, cv2.INTER_CUBIC)
    rng = np.random.default_rng(30)
    ru = nd.gaussian_filter(rng.standard_normal((n, n)).astype(np.float32), 5)
    ru /= ru.std()
    h = nd.gaussian_filter(alturas(X, Y), 6)
    # Los lagos: a su nivel, con la orilla de la imagen.
    A = fino(agua) + 0.07 * ru > 0.5
    et, k = nd.label(A)
    for i, o in enumerate(nd.find_objects(et), 1):
        m = et[o] == i
        if m.sum() * P * P < 4000:
            A[o] &= ~m
            continue
        niv = float(np.percentile(h[o][m], 20))
        h[o] = np.where(m, niv, h[o])
        print(f'agua de {m.sum() * P * P * 1e-4:.0f} ha a {niv:.1f} m')
    orilla = nd.distance_transform_edt(~A) * P
    lago = h[int(MEDIA / P) - int(250 / P), int(MEDIA / P)]
    nivel = nd.gaussian_filter(np.where(A, h, 0), 30) / np.maximum(nd.gaussian_filter(A.astype(np.float32), 30), 1e-3)
    tierra = ~A
    k = suave(orilla, 0, 45)
    h = np.where(tierra, np.where(orilla < 45, np.maximum(h * k + (nivel + 0.4 + orilla * 0.05) * (1 - k), nivel + 0.3), h), h).astype(np.float32)
    print('el lago, a', round(float(lago), 1), 'm; la carpa, a', round(float(h[int(MEDIA / P), int(MEDIA / P)]), 1), 'm y a', round(float(orilla[int(MEDIA / P), int(MEDIA / P)])), 'm de la orilla')
    # El matorral: cerrado abajo, a manchas en la ladera, nada en la nieve, la roca ni la arena; con los senderos y el claro de la carpa abiertos.
    man = sum(p * nd.gaussian_filter(rng.standard_normal((n // 4, n // 4)).astype(np.float32), s) * s for s, p in ((4, 0.5), (12, 0.7), (30, 0.6)))
    man = cv2.resize(man / man.std(), (n, n), interpolation=cv2.INTER_CUBIC)
    clara = fino(c.mean(-1), 1.0)
    V = tierra & (orilla > 4) & (clara < 0.115) & (man + 1.35 - suave(h, 120, 420) * 1.9 > 0)
    im = Image.new('L', (n, n), 0)
    dib = ImageDraw.Draw(im)
    for d in SENDAS:
        x, y = senda(d)
        dib.line([(float((a + MEDIA) / P), float((MEDIA - b) / P)) for a, b in zip(x, y)], fill=255, width=3)
    dib.ellipse([(MEDIA - 9) / P, (MEDIA - 8) / P, (MEDIA + 9) / P, (MEDIA + 8) / P], fill=255)
    paso_ = np.asarray(im) > 0
    libre = nd.distance_transform_edt(~paso_) * P
    G = 4.2
    m = int(2 * MEDIA / G) + 2
    ax, ay = (np.arange(m)[None, :] + rng.uniform(0.05, 0.95, (m, m))) * G, (np.arange(m)[:, None] + rng.uniform(0.05, 0.95, (m, m))) * G
    i, j = np.clip((ax / P).astype(int), 0, n - 1), np.clip((ay / P).astype(int), 0, n - 1)
    R = rng.uniform(2.0, 4.6, (m, m)).astype(np.float32)
    T = np.where(V[j, i] & (libre[j, i] > R * 0.75 + 0.8), rng.uniform(1.8, 4.2, (m, m)) * (0.75 + 0.25 * np.clip(man[j, i], -1, 1)), -1e6).astype(np.float32)
    tono = rng.random((m, m)).astype(np.float32)
    gx, gy = X + MEDIA, MEDIA - Y
    cx, cy = (gx / G).astype(int), (gy / G).astype(int)
    copa, hr, tn = np.full((n, n), -1e6, np.float32), np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            b, d = np.clip(cy + dy, 0, m - 1), np.clip(cx + dx, 0, m - 1)
            s = ((gx - ax[b, d]) ** 2 + (gy - ay[b, d]) ** 2) / R[b, d] ** 2
            z = np.where(s < 1, T[b, d] * np.sqrt(np.maximum(1 - s, 0)), -1e6)
            k = z > copa
            copa[k], hr[k], tn[k] = z[k], np.sqrt(np.maximum(1 - s[k], 0)), tono[b, d][k]
    mata = tierra & (copa > 0.3)
    alto = (h + np.where(mata, copa, 0) + np.where(tierra & ~mata, 0.10 * ru, 0)).astype(np.float32)
    alto.tofile(os.path.join(DAT, 'alto.f32'))
    np.where(A, 2, mata).astype(np.uint8).tofile(os.path.join(DAT, 'clase.u8'))
    np.clip((np.floor(tn * 3.999) + np.clip(np.where(mata, 0.30 + 0.70 * hr, 0.05), 0, 0.99)) / 4 * 255, 0, 255).astype(np.uint8).tofile(os.path.join(DAT, 'tinte.u8'))
    # La gruesa, unos metros por debajo donde está la fina (si asoma, se ve una segunda ladera).
    X2, Y2 = rejilla(LEJOS, PL)
    g = alturas(X2, Y2)
    g = np.where(g < 0.4, -4, g) - 26 * (1 - suave(np.maximum(np.abs(X2), np.abs(Y2)), MEDIA - 70, MEDIA + 10))
    g.astype(np.float32).tofile(os.path.join(DAT, 'lejos.f32'))
    carpa().tofile(os.path.join(DAT, 'carpa.rgba'))
    z0 = float(h[int(MEDIA / P), int(MEDIA / P)])
    with open(os.path.join(DAT, 'paisaje.txt'), 'w') as t:
        print(f'malla alto.f32 {n} {n} {-MEDIA} {MEDIA} {P}', f'malla lejos.f32 {g.shape[1]} {g.shape[0]} {-LEJOS} {LEJOS} {PL}', 'clase clase.u8', 'tinte tinte.u8',
              f'suelo suelo.rgb {n0} {n0} {-MAPA} {MAPA} 10', 'mar 0', 'verdes 0.040 0.044 0.016 0.115 0.082 0.030', f'pegada carpa carpa.rgba 320 200 0 0 0 {z0 + 2.6:.1f} 8.5', sep='\n', file=t)
    print(open(os.path.join(DAT, 'paisaje.txt')).read())


def carpa():
    """La carpa, dibujada (320 × 200, con transparencia): un iglú naranja. Va unas tres veces más grande de lo que era, para que se vea."""
    S = 4
    im = Image.new('RGBA', (320 * S, 200 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    t = np.linspace(0, math.pi, 60)
    borde = [(160 * S - 150 * S * math.cos(a), 190 * S - 172 * S * math.sin(a) ** 0.8) for a in t]
    d.polygon(borde, fill=(214, 92, 26, 255))
    d.polygon([p for p in borde if p[0] < 118 * S] + [(100 * S, 190 * S)], fill=(240, 128, 44, 255))
    d.polygon([(160 * S, 60 * S), (112 * S, 190 * S), (208 * S, 190 * S)], fill=(92, 34, 12, 255))
    d.line([(160 * S, 18 * S), (112 * S, 190 * S)], fill=(255, 190, 120, 255), width=4 * S)
    d.line([(160 * S, 18 * S), (208 * S, 190 * S)], fill=(150, 58, 16, 255), width=4 * S)
    return np.asarray(im.resize((320, 200), Image.LANCZOS))


def donde():
    """Los senderos, a «puntos» de recursos/kaflia.json con la altura del terreno: s0_0 … (de fuera hacia la carpa), 17 por sendero y más juntos al final."""
    ruta = os.path.join(AQUI, 'recursos/kaflia.json')
    n = int(2 * MEDIA / P)
    z, d = np.fromfile(os.path.join(DAT, 'alto.f32'), np.float32).reshape(n, n), json.load(open(ruta))

    def alt(x, y):
        return float(z[int(round((MEDIA - y) / P)), int(round((x + MEDIA) / P))])
    for i, s in enumerate(SENDAS):
        x, y = senda(s)
        for j, k in enumerate(((1 - (1 - np.linspace(0, 1, 17)) ** 1.6) * (len(x) - 1)).round().astype(int)):
            d['puntos'][f's{i}_{j}'] = [round(float(x[k]), 1), round(float(y[k]), 1), round(alt(x[k], y[k]) + 0.6, 1)]
    d['puntos']['carpa'] = [0, 0, round(alt(0, 0) + 2.6, 1)]
    guarda(ruta, d)


def guarda(ruta, d):
    """Un plano por línea: se lee y se compara mejor."""
    pl = ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in d['planos'].items())
    resto = ',\n'.join(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in d.items() if k != 'planos')
    open(ruta, 'w').write('{\n' + resto + ',\n "planos": {\n' + pl + '\n }\n}\n')


if __name__ == '__main__':
    donde() if sys.argv[1:] == ['donde'] else main()
