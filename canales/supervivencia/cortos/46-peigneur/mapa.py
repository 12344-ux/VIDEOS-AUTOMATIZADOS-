"""
Los mapas del corto 46: de Norteamérica (Natural Earth 1:10 millones y los estados del censo de Estados Unidos, us-atlas; dominio público) al lago Peigneur,
visto por el satélite Sentinel-2 otro 20 de noviembre, el de 2024, sin nubes (10 m por píxel); y el canal de Delcambre, calcado de esa misma imagen, del lago a
la bahía de Vermilion, en el golfo de México. Escribe recursos/mapa.json y salidas/…/img/canal.jpg. La primera vez baja unos 560 MB (a ~/.cache/s2pei).
Hay que citarlo: «Contiene datos modificados de Copernicus Sentinel (2024)».

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/46-peigneur/mapa.py
"""
import json
import os
import sys
import urllib.request

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../../../..'))
sys.path.insert(0, os.path.join(REPO, 'canales/geografia/kit'))
import geo  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
CACHE = os.path.expanduser('~/.cache/s2pei')
S2 = 'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/15/R/WP/2024/11/S2C_15RWP_20241120_0_L2A/{}.tif'
LAGO = (-91.983, 29.980)
E0, N0 = 598300, 3317100            # el centro del lago, en la zona UTM 15
X0, Y0, ANCHO, ALTO = -10100, -10400, 21600, 38400   # la ventana, en metros desde el lago (y hacia abajo): 1080 x 1920 a 20 m por píxel
# El canal, calcado: píxeles de un recorte de 10 m que empieza en E 596800, N 3316400.
CANAL = [(98, 52), (100, 95), (112, 145), (128, 190), (143, 228), (137, 262), (138, 305), (148, 345), (160, 395), (168, 440), (178, 495), (186, 545), (200, 580), (228, 608), (258, 640), (290, 678),
         (325, 712), (352, 738), (385, 752), (408, 785), (432, 808), (448, 838), (490, 862), (515, 880), (545, 920), (573, 958), (577, 1000), (577, 1040), (558, 1080), (546, 1125), (547, 1165), (558, 1205),
         (570, 1250), (568, 1290), (590, 1335), (615, 1380), (640, 1430), (655, 1470), (700, 1500), (760, 1530), (815, 1560), (862, 1588)]


def satelite():
    os.makedirs(CACHE, exist_ok=True)
    b = []
    for n in ('B04', 'B03', 'B02'):
        r = os.path.join(CACHE, n + '.tif')
        if not os.path.exists(r):
            urllib.request.urlretrieve(S2.format(n), r + '.parte')
            os.replace(r + '.parte', r)
        im = Image.open(r)
        t = im.tag_v2[33922]
        x, y = int(round((E0 + X0 - t[3]) / 10)), int(round((t[4] - (N0 - Y0)) / 10))
        b.append(np.asarray(im.crop((x, y, x + ANCHO // 10, y + ALTO // 10)), np.float32) / 10000)
    c = np.dstack(b)
    ult = int(np.nonzero(c.sum(2).any(1))[0][-1])       # la hoja acaba antes que la ventana: el mar sigue con sus últimas filas, en espejo
    for y in range(ult + 1, c.shape[0]):
        c[y] = c[max(0, 2 * ult - y)]
    v = np.clip((c - 0.012) / 0.175, 0, 1) ** (1 / 2.0)
    g = v.mean(2, keepdims=True)
    v = np.clip(g + (v - g) * 1.12, 0, 1)
    im = Image.fromarray((v * 255 + 0.5).astype(np.uint8)).resize((1620, 2880), Image.LANCZOS)
    im.save(os.path.join(REPO, 'salidas/supervivencia/cortos/46-peigneur/img/canal.jpg'), quality=92)
    return im.size


def main():
    p = geo.Azimutal(LAGO[0], LAGO[1], 1.0, 0, 0)       # en kilómetros desde el lago, y hacia abajo
    P = geo.paises()
    foco, caja = (0, 0, 700), (-6000, -5200, 5200, 6500)
    tierra = [r[0] for n in ('United States of America', 'Mexico', 'Canada', 'Cuba', 'Guatemala', 'Belize', 'Honduras', 'Nicaragua', 'El Salvador', 'Costa Rica', 'Panama', 'Colombia', 'Venezuela', 'Haiti',
                             'Dominican Rep.', 'Jamaica', 'Bahamas') for r in P[n] if geo.area_km2(r[0]) > 150 and -135 < r[0][0][0] < -50]
    E = geo.paises('states-10m', 'states')
    luis = [r[0] for r in E['Louisiana'] if geo.area_km2(r[0]) > 30]
    resto = [r[0] for n, q in E.items() for r in q if n not in ('Louisiana', 'Alaska', 'Hawaii') and geo.area_km2(r[0]) > 3000]
    datos = dict(tierra=geo.camino(tierra, p, 6.0, caja, foco), estados=geo.camino(resto, p, 7.0, caja, foco), luisiana=geo.camino(luis, p, 2.0, caja, foco),
                 canal=[[round((596800 + 10 * x - E0) / 1000, 3), round((N0 - 3316400 + 10 * y) / 1000, 3)] for x, y in CANAL], ventana=[X0 / 1000, Y0 / 1000, ANCHO / 1000, ALTO / 1000])
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: len(str(v)) for k, v in datos.items()}, 'imagen', satelite())


if __name__ == '__main__':
    main()
