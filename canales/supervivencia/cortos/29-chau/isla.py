"""
Sentinel del Norte de verdad para la maqueta en 3D (video/maqueta/paisaje.c): su color es una imagen real del satélite Sentinel-2 (30 de
marzo de 2024, sin nubes, 10 m por píxel) y su altura, la de Copernicus GLO-30. Las copas de los árboles, las olas y las nubes son
dibujo. Se ejecuta con el Python de FastSD (numpy, scipy, PIL, cv2); la primera vez baja unos 800 MB:

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/29-chau/isla.py          los datos (malla, color y bosque)
  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/29-chau/isla.py zona     la zona de 5 millas, a recursos/isla.json
  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/29-chau/isla.py foto     la isla vista desde el satélite, para el mapa

Hay que citarlo: «Contiene datos modificados de Copernicus Sentinel (2024)» y «Relieve: Copernicus DEM GLO-30 (© DLR e.V. y Airbus)».
x al este e y al norte desde el centro de la isla (E 417130, N 1276904 en la zona UTM 46), z sobre el mar.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '../28-honnold'))
from capitan import CACHE, REPO, baja, latlon  # noqa: E402

DAT = os.path.join(REPO, 'salidas/supervivencia/cortos/29-chau/isla')
E0, N0 = 417130, 1276904
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/46/P/DT/2024/3/S2A_46PDT_20240330_0_L2A/{}.tif'
MAPA, MEDIA, P = 12000, 5600, 2.5   # medio lado del color y de la malla, y su paso


def main():
    os.makedirs(DAT, exist_ok=True)
    bandas = []
    for b in ('B04', 'B03', 'B02'):
        im = baja(S2.format(b), os.path.join(CACHE, 's2', f'20240330_{b}.tif'))
        t = im.tag_v2[33922]
        x, y, n = int(round((E0 - MAPA - t[3]) / 10)), int(round((t[4] - N0 - MAPA) / 10)), MAPA // 5
        bandas.append(np.asarray(im.crop((x, y, x + n, y + n)), np.float32) / 10000)
    c = np.dstack(bandas)
    print('color', c.shape, 'mar', np.round(np.median(c[:200, :200], (0, 1)), 3), 'bosque', np.round(np.median(c[1150:1250, 1150:1250], (0, 1)), 3))
    r, g, a = c[..., 0], c[..., 1], c[..., 2]
    verde = (g > 1.18 * a) & (g > 1.1 * r) & (g < 0.095)
    verde = nd.binary_opening(nd.binary_closing(verde, iterations=3), iterations=2)
    et, k = nd.label(verde)
    verde = et == (np.argmax(nd.sum(verde, et, range(1, k + 1))) + 1)
    verde = nd.binary_fill_holes(verde)
    seco = ~verde & (r > 0.93 * a) & (r > 0.10)
    print(f'bosque {verde.sum() * 1e-4:.1f} km², playa y arrecife al aire {seco.sum() * 1e-4:.1f} km²')
    # El mar, sin costuras hasta el horizonte: hacia el borde del mapa, su azul medio.
    q = np.abs(np.linspace(-1, 1, c.shape[0]))
    k = np.clip((np.maximum(q[:, None], q[None, :]) - 0.72) / 0.26, 0, 1)[..., None]
    fondo = np.median(c[:150], (0, 1))
    col = c * (1 - k * k * (3 - 2 * k)) + fondo * k * k * (3 - 2 * k)
    gris = col.mean(-1, keepdims=True)
    col = np.clip(gris + (col - gris) * 1.18, 0.002, 0.75)
    (col ** (1 / 2.2) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(DAT, 'suelo.rgb'))
    # La malla: playa casi a ras, y el bosque a la altura de sus copas.
    n = int(2 * MEDIA / P)
    X, Y = np.meshgrid(-MEDIA + np.arange(n) * P, MEDIA - np.arange(n) * P)
    X, Y = X.astype(np.float32), Y.astype(np.float32)

    def fino(m):
        return cv2.remap(m.astype(np.float32), (X + MAPA) / 10 - 0.5, (MAPA - Y) / 10 - 0.5, cv2.INTER_CUBIC)
    rng = np.random.default_rng(29)
    ru = nd.gaussian_filter(rng.standard_normal((n, n)).astype(np.float32), 4)
    ru /= ru.std()
    V, So = fino(nd.gaussian_filter(verde.astype(np.float32), 0.8)) + 0.10 * ru > 0.5, fino(nd.gaussian_filter(seco.astype(np.float32), 0.7)) > 0.5
    la, lo = latlon(X[::8, ::8] + E0, Y[::8, ::8] + N0, lon0=93.0)
    hoja = 'Copernicus_DSM_COG_10_N11_00_E092_00_DEM'
    dem = np.asarray(baja(f'https://copernicus-dem-30m.s3.amazonaws.com/{hoja}/{hoja}.tif', os.path.join(CACHE, hoja + '.tif')), np.float32)
    h = nd.map_coordinates(nd.gaussian_filter(dem, 2.2), [(12 - la) * 3600, (lo - 92) * dem.shape[1]], order=1).astype(np.float32)
    h = cv2.resize(h, (n, n), interpolation=cv2.INTER_CUBIC)
    print('altura de las copas: máxima', round(float(h[V].max())), 'm, media', round(float(h[V].mean())))
    borde = nd.distance_transform_edt(V) * P
    techo = np.maximum(h, 17) * np.clip(borde / 30, 0, 1) ** 0.5 * 0.45 + np.maximum(h, 17) * 0.55
    # Una copa en cada casilla de 9 m, corrida al azar: un casquete de 9 a 19 m de ancho; alguna, muy por encima.
    G = 9.0
    m = int(2 * MEDIA / G) + 2
    ax, ay = (np.arange(m)[None, :] + rng.uniform(0.05, 0.95, (m, m))) * G, (np.arange(m)[:, None] + rng.uniform(0.05, 0.95, (m, m))) * G
    i, j = np.clip((ax / P).astype(int), 0, n - 1), np.clip((ay / P).astype(int), 0, n - 1)
    alta = rng.random((m, m)) < 0.035
    R = np.where(alta, rng.uniform(9, 12, (m, m)), rng.uniform(4.6, 9.4, (m, m))).astype(np.float32)
    T = np.where(V[j, i], techo[j, i] + rng.uniform(-5, 4, (m, m)) + alta * rng.uniform(5, 11, (m, m)), -1e6).astype(np.float32)
    tono = rng.random((m, m)).astype(np.float32)
    gx, gy = (X + MEDIA), (MEDIA - Y)
    cx, cy = (gx / G).astype(int), (gy / G).astype(int)
    copa, hr, tn = np.full((n, n), -1e6, np.float32), np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            b, d = np.clip(cy + dy, 0, m - 1), np.clip(cx + dx, 0, m - 1)
            s = ((gx - ax[b, d]) ** 2 + (gy - ay[b, d]) ** 2) / R[b, d] ** 2
            z = np.where(s < 1, T[b, d] - R[b, d] * 0.95 * (1 - np.sqrt(np.maximum(1 - s, 0))), -1e6)
            k = z > copa
            copa[k], hr[k], tn[k] = z[k], np.sqrt(np.maximum(1 - s[k], 0)), tono[b, d][k]
    arbol = V & (copa > 0)
    suelo = np.where(V, techo - 11, np.where(So, 0.55 + 0.25 * nd.gaussian_filter(ru, 3), -3.0))
    suelo = np.where(V, suelo, nd.gaussian_filter(np.where(V, 2.5, suelo), 1.5)).astype(np.float32)
    alto = np.where(arbol, np.maximum(copa, techo - 11), suelo).astype(np.float32)
    alto.tofile(os.path.join(DAT, 'alto.f32'))
    (V | arbol).astype(np.uint8).tofile(os.path.join(DAT, 'clase.u8'))
    np.clip((np.floor(tn * 3.999) + np.clip(np.where(arbol, 0.25 + 0.75 * hr, 0.05), 0, 0.99)) / 4 * 255, 0, 255).astype(np.uint8).tofile(os.path.join(DAT, 'tinte.u8'))
    with open(os.path.join(DAT, 'paisaje.txt'), 'w') as t:
        print(f'malla alto.f32 {n} {n} {-MEDIA} {MEDIA} {P}', 'clase clase.u8', 'tinte tinte.u8', f'suelo suelo.rgb {c.shape[1]} {c.shape[0]} {-MAPA} {MAPA} 10', 'mar 0',
              'verdes 0.020 0.052 0.014 0.060 0.105 0.026', sep='\n', file=t)
    print(open(os.path.join(DAT, 'paisaje.txt')).read())


def zona():
    """La zona prohibida (5 millas náuticas, 9.260 m, desde la costa): 48 puntos alrededor de la isla, a «puntos» de recursos/isla.json."""
    ruta = os.path.join(AQUI, 'recursos/isla.json')
    n = int(2 * MEDIA / P)
    j, i = np.where(np.fromfile(os.path.join(DAT, 'alto.f32'), np.float32).reshape(n, n)[::4, ::4] > 0.5)
    x, y = -MEDIA + i * 4 * P, MEDIA - j * 4 * P
    d = json.load(open(ruta))
    for k in range(48):
        a = 2 * math.pi * k / 48
        m = int(np.argmax(x * math.cos(a) + y * math.sin(a)))
        for n, r in (('z', 9260), ('k', 380)):   # k: el mismo cerco pegado al arrecife, para rodear la isla en pantalla
            d['puntos'][f'{n}{k:02d}'] = [round(float(x[m]) + r * math.cos(a), 1), round(float(y[m]) + r * math.sin(a), 1), 0]
    guarda(ruta, d)



def foto():
    """La imagen de satélite, 14 × 14 km con el norte arriba y los bordes fundidos, para el final del mapa (escenas/mapa.html): img/isla_sat_frente.png."""
    n = 2 * MAPA // 10
    c = np.fromfile(os.path.join(DAT, 'suelo.rgb'), np.uint8).reshape(n, n, 3)[n // 2 - 700:n // 2 + 700, n // 2 - 700:n // 2 + 700].astype(np.float32)
    y, x = np.mgrid[-1:1:1400j, -1:1:1400j]
    a = np.clip((1 - np.hypot(x, y)) / 0.32, 0, 1)
    Image.fromarray(np.dstack([np.clip(c * 1.18, 0, 255), 255 * a * a * (3 - 2 * a)]).astype(np.uint8), 'RGBA').save(os.path.join(DAT, '../img/isla_sat_frente.png'))


def guarda(ruta, d):
    """Un plano por línea: se lee y se compara mejor."""
    pl = ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in d['planos'].items())
    resto = ',\n'.join(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in d.items() if k != 'planos')
    open(ruta, 'w').write('{\n' + resto + ',\n "planos": {\n' + pl + '\n }\n}\n')


if __name__ == '__main__':
    {'zona': zona, 'foto': foto}.get(sys.argv[1] if len(sys.argv) > 1 else '', main)()
