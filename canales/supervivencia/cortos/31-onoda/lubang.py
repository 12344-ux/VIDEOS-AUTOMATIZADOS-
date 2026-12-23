"""
Lubang de verdad para la maqueta en 3D (video/maqueta/paisaje.c): su color es una imagen real del satélite Sentinel-2 (26 de febrero de
2024, sin una nube, 10 m por píxel) y su altura, la de Copernicus GLO-30. Las olas, las nubes y la aspereza de la selva son dibujo. Se
ejecuta con el Python de FastSD (numpy, scipy, PIL, cv2); la primera vez baja unos 500 MB:

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/31-onoda/lubang.py          los datos (malla y color)
  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/31-onoda/lubang.py foto     la isla desde el satélite, para el mapa
  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/31-onoda/lubang.py donde    la altura de los puntos de recursos/lubang.json

Hay que citarlo: «Contiene datos modificados de Copernicus Sentinel (2024)» y «Relieve: Copernicus DEM GLO-30 (© DLR e.V. y Airbus)».
x al este e y al norte desde el centro de la isla (E 842000, N 1525000 en la zona UTM 50), z sobre el mar.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '../28-honnold'))
from capitan import CACHE, REPO, baja, latlon  # noqa: E402

TRABAJO = os.path.join(REPO, 'salidas/supervivencia/cortos/31-onoda')
DAT = os.path.join(TRABAJO, 'lubang')
E0, N0 = 842000, 1525000
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/50/P/RA/2024/2/S2A_50PRA_20240226_0_L2A/{}.tif'
MAPA, MEDIA, P = 32000, 25000, 12.5   # medio lado del color y de la malla, y su paso


def suave(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def main():
    os.makedirs(DAT, exist_ok=True)
    bandas = []
    for b in ('B04', 'B03', 'B02'):
        im = baja(S2.format(b), os.path.join(CACHE, 's2', f'lubang_20240226_{b}.tif'))
        t = im.tag_v2[33922]
        x, y, n = int(round((E0 - MAPA - t[3]) / 10)), int(round((t[4] - N0 - MAPA) / 10)), MAPA // 5
        bandas.append(np.asarray(im.crop((x, y, x + n, y + n)), np.float32) / 10000)
    c = np.dstack(bandas)
    n = int(2 * MEDIA / P)
    X, Y = np.meshgrid(-MEDIA + np.arange(n) * P, MEDIA - np.arange(n) * P)
    X, Y = X.astype(np.float32), Y.astype(np.float32)
    hoja = 'Copernicus_DSM_COG_10_N13_00_E120_00_DEM'      # al oeste de los 120° solo hay mar: esa hoja no existe
    dem = np.asarray(baja(f'https://copernicus-dem-30m.s3.amazonaws.com/{hoja}/{hoja}.tif', os.path.join(CACHE, hoja + '.tif')), np.float32)
    dem, h = nd.gaussian_filter(dem, 0.6), np.zeros((n, n), np.float32)
    for i in range(0, n, 250):
        la, lo = latlon(X[i:i + 250].astype(np.float64) + E0, Y[i:i + 250].astype(np.float64) + N0, lon0=117.0)
        h[i:i + 250] = nd.map_coordinates(dem, [(14 - la) * 3600, (lo - 120) * dem.shape[1]], order=1, cval=0) * ((la < 14) & (lo >= 120))
    print('relieve: máxima', round(float(h.max())), 'm; tierra', round(float((h > 0.5).sum() * P * P * 1e-6)), 'km²')
    # La tierra, de la imagen (el agua es oscura en el rojo y no es verde) y del relieve.
    r, g, a = c[..., 0], c[..., 1], c[..., 2]
    print('mar', np.round(np.median(c[:300, :300], (0, 1)), 4), 'centro', np.round(np.median(c[3000:3400, 3000:3400], (0, 1)), 4))
    mar_h = cv2.remap((h > 0.8).astype(np.float32), (((np.arange(c.shape[1]) + 0.5) * 10 - MAPA + MEDIA) / P)[None, :].repeat(c.shape[0], 0).astype(np.float32),
                      ((MEDIA - (MAPA - (np.arange(c.shape[0]) + 0.5) * 10)) / P)[:, None].repeat(c.shape[1], 1).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    tierra = nd.binary_dilation(mar_h > 0.5, iterations=2)
    # El mar: su grano fuera, el arrecife dentro; hacia el borde del mapa, su azul medio, sin costuras hasta el horizonte.
    liso = np.dstack([nd.gaussian_filter(c[..., i], 3) for i in range(3)])
    lejos = nd.distance_transform_edt(~tierra) * 10
    k = suave(lejos, 20, 160)[..., None]
    c = c * (1 - k) + liso * k
    q = np.abs(np.linspace(-1, 1, c.shape[0]))
    k = suave(np.maximum(q[:, None], q[None, :]), 0.74, 0.98)[..., None]
    fondo = np.median(c[:200], (0, 1))
    c = c * (1 - k) + fondo * k
    verde = (g > 1.12 * a) & (g > 1.05 * r) & tierra
    print(f'selva y campo verde: {verde.sum() * 1e-4:.0f} km² de {tierra.sum() * 1e-4:.0f}')
    gris = c.mean(-1, keepdims=True)
    c = np.clip(gris + (c - gris) * 1.25, 0.002, 0.75)
    (c ** (1 / 2.2) * 255 + 0.5).astype(np.uint8).tofile(os.path.join(DAT, 'suelo.rgb'))
    # La aspereza de la selva: copas de 20 a 50 m, solo donde es verde y sin cambiar las montañas.
    V = cv2.remap(nd.gaussian_filter(verde.astype(np.float32), 1.0), (X + MAPA) / 10 - 0.5, (MAPA - Y) / 10 - 0.5, cv2.INTER_LINEAR)
    rng = np.random.default_rng(31)
    ru = sum(p * nd.gaussian_filter(rng.standard_normal((n, n)).astype(np.float32), s) / z for s, z, p in ((0.8, 0.35, 0.5), (2.0, 0.14, 0.5)))
    alto = np.where(h > 0.6, np.maximum(h, 1.2) + 4.2 * V * np.clip(ru, -1.6, 2.2), -4.0).astype(np.float32)
    alto.tofile(os.path.join(DAT, 'alto.f32'))
    with open(os.path.join(DAT, 'paisaje.txt'), 'w') as t:
        print(f'malla alto.f32 {n} {n} {-MEDIA} {MEDIA} {P}', f'suelo suelo.rgb {c.shape[1]} {c.shape[0]} {-MAPA} {MAPA} 10', 'mar 0', sep='\n', file=t)
    print(open(os.path.join(DAT, 'paisaje.txt')).read())
    Image.fromarray(np.clip(np.fromfile(os.path.join(DAT, 'suelo.rgb'), np.uint8).reshape(c.shape) * 1.3, 0, 255).astype(np.uint8)[::4, ::4]).save(os.path.join(DAT, 'ver.png'))


def malla():
    n = int(2 * MEDIA / P)
    return np.fromfile(os.path.join(DAT, 'alto.f32'), np.float32).reshape(n, n)


def donde():
    """Pone a cada punto de recursos/lubang.json la altura que tiene la isla en ese sitio (más lo que diga «sobre» para su letra)."""
    ruta = os.path.join(AQUI, 'recursos/lubang.json')
    d, z = json.load(open(ruta)), malla()
    for n, p in d['puntos'].items():
        h = float(z[int(round((MEDIA - p[1]) / P)), int(round((p[0] + MEDIA) / P))])
        p[2:] = [round(max(h, 0) + d.get('sobre', {}).get(n[0], 0), 1)]
        print(n, p)
    guarda(ruta, d)


def guarda(ruta, d):
    """Un plano por línea: se lee y se compara mejor."""
    pl = ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in d['planos'].items())
    resto = ',\n'.join(f' {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in d.items() if k != 'planos')
    open(ruta, 'w').write('{\n' + resto + ',\n "planos": {\n' + pl + '\n }\n}\n')


def foto():
    """La imagen de satélite, con el norte arriba, para el final del mapa (escenas/mapa.html): img/lubang_sat_frente.png. El mar abierto, transparente
    (debajo va el del mapa: con el suyo, gris violeta, la isla salía dentro de un foco); quedan la tierra y los arrecifes."""
    n = 2 * MAPA // 10
    c = np.fromfile(os.path.join(DAT, 'suelo.rgb'), np.uint8).reshape(n, n, 3).astype(np.float32)
    c = cv2.resize(c, (1600, 1600), interpolation=cv2.INTER_AREA)
    y, x = np.mgrid[-1:1:1600j, -1:1:1600j]
    mar = np.median(np.concatenate([c[:200, :200], c[-200:, :200], c[-200:, -200:]]).reshape(-1, 3), 0)
    lejos = cv2.GaussianBlur(np.sqrt(((c - mar) ** 2).sum(2)), (0, 0), 1.2)
    tierra = suave(lejos, 12, 34)
    n, et, st, _ = cv2.connectedComponentsWithStats((tierra > 0.25).astype(np.uint8), connectivity=8)
    grandes = np.isin(et, [i for i in range(1, n) if st[i, 4] > 700]).astype(np.uint8)          # las islas; fuera, las nubes sueltas y los barcos
    bordes, _ = cv2.findContours(grandes, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    llena = cv2.erode(cv2.drawContours(np.zeros_like(grandes), bordes, -1, 1, -1), np.ones((7, 7), np.uint8)).astype(np.float32)   # y opacas por dentro
    tierra = np.maximum(tierra * cv2.dilate(grandes, np.ones((9, 9), np.uint8)), cv2.GaussianBlur(llena, (0, 0), 1.5))
    a = (1 - suave(np.hypot(x, y), 0.8, 0.99)) * tierra
    os.makedirs(os.path.join(TRABAJO, 'img'), exist_ok=True)
    Image.fromarray(np.dstack([np.clip(c * 1.3, 0, 255), 255 * a]).astype(np.uint8), 'RGBA').save(os.path.join(TRABAJO, 'img/lubang_sat_frente.png'))


if __name__ == '__main__':
    {'foto': foto, 'donde': donde}.get(sys.argv[1] if len(sys.argv) > 1 else '', main)()
