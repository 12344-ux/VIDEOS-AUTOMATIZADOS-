"""
La montaña Pelée y Saint-Pierre de verdad para la maqueta en 3D (video/maqueta/paisaje.c): el relieve es el de Copernicus GLO-30 y el color,
una imagen del satélite Sentinel-2 casi sin nubes (28 de marzo de 2024, 10 m por píxel). Los árboles, el mar, la ceniza y la nube ardiente son
dibujo. La cumbre es la de hoy: el domo que la corona es de 1929. Con el Python de FastSD; la primera vez baja unos 550 MB:

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/34-sylbaris/pelee.py          (los datos: malla, color y bosque)

Hay que citarlo: «Contiene datos modificados de Copernicus Sentinel (2024)» y «Relieve: Copernicus DEM GLO-30 (© DLR e.V. y Airbus)».
x al este e y al norte desde el centro de Saint-Pierre (E 696330, N 1630620 en la zona UTM 20), z sobre el mar. Los puntos con nombre van en recursos/pelee.json.
"""
import json
import os
import sys

import cv2
import numpy as np
from scipy import ndimage as nd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '../28-honnold'))
from capitan import CACHE, REPO, baja, latlon  # noqa: E402

DAT = os.path.join(REPO, 'salidas/supervivencia/cortos/34-sylbaris/pelee')
E0, N0 = 696330, 1630620
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/20/P/PB/2024/3/S2B_20PPB_20240328_0_L2A/{}.tif'
MAPA, P = 13000, 5.0        # medio lado del color; paso de la malla
CX, CY, MX, MY = 1500, 3500, 7500, 8000   # el centro de la malla (entre la ciudad y la cumbre) y su medio ancho y medio alto


def main():
    os.makedirs(DAT, exist_ok=True)
    bandas = []
    for b in ('B04', 'B03', 'B02', 'B08'):
        im = baja(S2.format(b), os.path.join(CACHE, 's2', f'pelee_20240328_{b}.tif'))
        t = im.tag_v2[33922]
        x, y, n = int(round((E0 - MAPA - t[3]) / 10)), int(round((t[4] - N0 - MAPA) / 10)), MAPA // 5
        bandas.append(np.asarray(im.crop((x, y, x + n, y + n)), np.float32) / 10000)
    c, ir = np.dstack(bandas[:3]), bandas[3]
    nada = c.sum(-1) <= 0
    print('color', c.shape, f'sin dato {nada.mean():.0%}')
    # La malla fina, a 5 m: Copernicus (30 m) suavizado y con barrancos pequeños de ruido, que a 30 m no se ven.
    w, h = int(2 * MX / P), int(2 * MY / P)
    X, Y = np.meshgrid(CX - MX + np.arange(w) * P, CY + MY - np.arange(h) * P)
    X, Y = X.astype(np.float32), Y.astype(np.float32)
    dem = dem30()

    def alto_en(x, y):
        la, lo = latlon(x + E0, y + N0, lon0=-63.0)
        return nd.map_coordinates(dem, [(15 - la) * 3600, (lo + 62) * dem.shape[1]], order=1, mode='nearest').astype(np.float32)
    z = cv2.resize(alto_en(X[::6, ::6], Y[::6, ::6]), (w, h), interpolation=cv2.INTER_CUBIC)
    rng = np.random.default_rng(34)
    ru = sum(a * cv2.resize(rng.standard_normal((h // k + 1, w // k + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for k, a in ((40, 1.0), (16, 0.5), (7, 0.25)))
    ru /= ru.std()

    def fino(m):
        return cv2.remap(m.astype(np.float32), (X + MAPA) / 10 - 0.5, (MAPA - Y) / 10 - 0.5, cv2.INTER_CUBIC)
    r, g, a = c[..., 0], c[..., 1], c[..., 2]
    agua = fino(nd.gaussian_filter(((ir < 0.06) & ~nada).astype(np.float32), 0.8)) > 0.5
    et, k = nd.label(agua)
    agua = et == (np.argmax(nd.sum(agua, et, range(1, k + 1))) + 1)      # solo el mar: ni sombras ni balsas
    ndvi = (ir - r) / (ir + r + 1e-3)
    casas = fino(nd.gaussian_filter(((r > 0.105) & (ndvi < 0.55)).astype(np.float32), 0.7)) > 0.42
    casas = nd.binary_opening(casas, iterations=1) & ~agua & (z < 260)
    orilla = nd.distance_transform_edt(~agua) * P
    z = np.where(agua, -4, np.maximum(z, 1.5) + np.clip(orilla / 300, 0, 1) * ru * 2.4)
    # Casas: bloques de 6 a 12 m donde el satélite ve tejados (los de hoy), para que la ciudad tenga cuerpo.
    G = 3
    bl = cv2.resize(rng.random((h // G + 1, w // G + 1)).astype(np.float32), (w + G, h + G), interpolation=cv2.INTER_NEAREST)[:h, :w]
    alto = np.where(casas & (bl > 0.30), z + 4 + 8 * bl, z)
    # Árboles: una copa por casilla de 14 m donde hay selva.
    selva = (fino(nd.gaussian_filter(ndvi, 0.8)) > 0.62) & ~agua & ~casas & (z < 1080)
    Q = 14.0
    m, n = int(2 * MY / Q) + 2, int(2 * MX / Q) + 2
    ax, ay = (np.arange(n)[None, :] + rng.uniform(0.05, 0.95, (m, n))) * Q, (np.arange(m)[:, None] + rng.uniform(0.05, 0.95, (m, n))) * Q
    R, H, tono = rng.uniform(7, 13, (m, n)).astype(np.float32), rng.uniform(7, 17, (m, n)).astype(np.float32), rng.random((m, n)).astype(np.float32)
    gx, gy = X - (CX - MX), (CY + MY) - Y
    cx, cy = (gx / Q).astype(int), (gy / Q).astype(int)
    copa, tn = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            b, d = np.clip(cy + dy, 0, m - 1), np.clip(cx + dx, 0, n - 1)
            s = ((gx - ax[b, d]) ** 2 + (gy - ay[b, d]) ** 2) / R[b, d] ** 2
            q = np.where(s < 1, H[b, d] * np.sqrt(np.maximum(1 - s, 0)), 0)
            k = q > copa
            copa[k], tn[k] = q[k], tono[b, d][k]
    bajo = np.clip((1080 - z) / 300, 0.25, 1)
    alto = np.where(selva, z + copa * bajo, alto).astype(np.float32)
    alto.tofile(os.path.join(DAT, 'alto.f32'))
    np.where(selva, 1, 0).astype(np.uint8).tofile(os.path.join(DAT, 'clase.u8'))
    np.clip((np.floor(tn * 3.999) + np.clip(0.2 + copa / 17 * 0.8, 0, 0.99)) / 4 * 255, 0, 255).astype(np.uint8).tofile(os.path.join(DAT, 'tinte.u8'))
    print(f'malla {w} × {h}; mar {agua.mean():.0%}, selva {selva.mean():.0%}, casas {casas.sum() * P * P / 1e4:.0f} ha; cumbre {z.max():.0f} m')
    # Lo lejano, a 40 m, unos metros por debajo de la fina.
    p2, l2 = 40.0, 13000
    n2 = int(2 * l2 / p2)
    X2, Y2 = np.meshgrid(-l2 + np.arange(n2) * p2, l2 - np.arange(n2) * p2)
    z2 = alto_en(X2, Y2)
    dentro = (abs(X2 - CX) < MX - 60) & (abs(Y2 - CY) < MY - 60)
    np.where(dentro, z2 - 60, np.where(z2 < 1.0, -20, z2 + 6)).astype(np.float32).tofile(os.path.join(DAT, 'lejos.f32'))
    # El color: el del satélite; donde no hay dato, el mar.
    mar = np.median(c[(ir < 0.04) & ~nada], 0)
    c = np.where(nada[..., None], mar, c)
    q = np.abs(np.linspace(-1, 1, c.shape[0]))
    k = np.clip((np.maximum(q[:, None], q[None, :]) - 0.80) / 0.18, 0, 1)[..., None] * (ir < 0.06)[..., None]
    col = c * (1 - k) + mar * k
    gris = col.mean(-1, keepdims=True)
    col = np.clip(gris + (col - gris) * 1.10, 0.002, 0.60)
    (col ** (1 / 2.2) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(DAT, 'suelo.rgb'))
    with open(os.path.join(DAT, 'paisaje.txt'), 'w') as t:
        print(f'malla alto.f32 {w} {h} {CX - MX} {CY + MY} {P}', f'malla lejos.f32 {n2} {n2} {-l2} {l2} {p2}', 'clase clase.u8', 'tinte tinte.u8',
              f'suelo suelo.rgb {c.shape[1]} {c.shape[0]} {-MAPA} {MAPA} 10', 'mar 0', 'verdes 0.018 0.044 0.014 0.050 0.088 0.024', sep='\n', file=t)
    print(open(os.path.join(DAT, 'paisaje.txt')).read())


def dem30():
    h = 'Copernicus_DSM_COG_10_N14_00_W062_00_DEM'
    d = np.asarray(baja(f'https://copernicus-dem-30m.s3.amazonaws.com/{h}/{h}.tif', os.path.join(CACHE, h + '.tif')), np.float32)
    return nd.gaussian_filter(d, 0.8)


if __name__ == '__main__':
    main()
