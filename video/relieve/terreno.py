"""
Terreno real para relieve.c: baja el modelo de elevación Copernicus GLO-30 (30 m, todo el mundo, uso libre citándolo) y lo
deja en metros alrededor de un punto, en dos mallas: una lejana (30 m) y otra fina (3 m por defecto) con el detalle de roca que
los datos no tienen (ruido y estratos, más fuertes en lo empinado). Se ejecuta con el Python de FastSD (numpy, scipy, PIL):

  ~/herramientas-videos/fastsdcpu/env/bin/python video/relieve/terreno.py lugar.json -o carpeta/

lugar.json: {"centro": [lat, lon], "lejos_km": [oeste, este, sur, norte], "cerca_km": [oeste, este, sur, norte], "paso": 3,
             "cumbres": [[lat, lon, altura real, radio en m], …], "estratos": metros entre repisas (0: sin ellos), "semilla": n}
cumbres: los 30 m redondean los picos (el Everest salía 110 m bajo); cada una se sube a su altura real, y el arreglo se apaga con la distancia.

Hay que citar los datos: «Relieve: Copernicus DEM GLO-30, © DLR e.V. 2010–2014 y © Airbus Defence and Space GmbH 2014–2018,
cedido en COPERNICUS por la Unión Europea y la ESA».
"""
import argparse
import json
import math
import os
import urllib.request

import numpy as np
from PIL import Image
from scipy import ndimage as nd

Image.MAX_IMAGE_PIXELS = None
CACHE = os.path.expanduser('~/.cache/relieve')
N = 3600   # filas por grado; columnas, las mismas hasta los 50° de latitud y menos cerca de los polos (a 63° N, 1.800)


def hoja(lat, lon):
    """La hoja de 1° cuya esquina suroeste es (lat, lon), con el norte en la fila 0."""
    n = f"Copernicus_DSM_COG_10_{'N' if lat >= 0 else 'S'}{abs(lat):02d}_00_{'E' if lon >= 0 else 'W'}{abs(lon):03d}_00_DEM"
    ruta = os.path.join(CACHE, n + '.tif')
    if not os.path.exists(ruta):
        os.makedirs(CACHE, exist_ok=True)
        urllib.request.urlretrieve(f'https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif', ruta + '.parte')
        os.replace(ruta + '.parte', ruta)
    z = np.asarray(Image.open(ruta), dtype=np.float32)
    if z.shape[0] != N:
        raise SystemExit(f'{n}: {z.shape}; este script espera 3600 filas por grado')
    return z


def ruido(forma, paso, larga, corta, beta, rng, ex=1, ey=1):
    """Ruido fractal con ondas entre `larga` y `corta` metros, de media 0 y desviación 1 (por FFT); ex y ey lo estiran en x o en y."""
    fy, fx = np.fft.fftfreq(forma[0], paso)[:, None] * ey, np.fft.rfftfreq(forma[1], paso)[None, :] * ex
    k = np.sqrt(fx * fx + fy * fy)
    k[0, 0] = 1
    amp = np.where((k > 1 / larga) & (k < 1 / corta), k ** (-beta / 2), 0)
    z = np.fft.irfft2(np.fft.rfft2(rng.standard_normal(forma, dtype=np.float32)) * amp, s=forma).astype(np.float32)
    return (z - z.mean()) / z.std()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('lugar')
    p.add_argument('-o', '--salida', required=True)
    a = p.parse_args()
    L = json.load(open(a.lugar))
    os.makedirs(a.salida, exist_ok=True)
    lat0, lon0 = L['centro']
    my, mx = 110_574 + 1_110 * math.sin(math.radians(lat0)) ** 2, 111_320 * math.cos(math.radians(lat0))
    rng = np.random.default_rng(L.get('semilla', 1))

    ox, ex, sy, ny = (k * 1000 for k in L['lejos_km'])
    las = range(math.floor(lat0 + sy / my - 0.002), math.floor(lat0 + ny / my + 0.002) + 1)
    los = range(math.floor(lon0 + ox / mx - 0.002), math.floor(lon0 + ex / mx + 0.002) + 1)
    z = np.vstack([np.hstack([hoja(la, lo) for lo in los]) for la in reversed(las)])
    norte, oeste, NC = las[-1] + 1, los[0], z.shape[1] // len(los)

    def malla(o, e, s, n, paso):
        """Alturas en una malla métrica: filas de norte a sur, columnas de oeste a este (centro en 0, 0)."""
        x, y = np.arange(o, e, paso), np.arange(n, s, -paso)
        filas, cols = (norte - (lat0 + y / my)) * N, (lon0 + x / mx - oeste) * NC
        f0, c0 = int(filas.min()) - 4, int(cols.min()) - 4
        t = z[max(f0, 0):int(filas.max()) + 5, max(c0, 0):int(cols.max()) + 5]
        ff, cc = np.meshgrid(filas - max(f0, 0), cols - max(c0, 0), indexing='ij')
        g = nd.map_coordinates(t, [ff, cc], order=3, mode='nearest').astype(np.float32)
        return corona(g, x, y), x, y

    def corona(g, x, y):
        """Cada cumbre, a su altura real, en punta y no en cúpula."""
        X, Y = np.meshgrid(x, y)
        for la, lo, real, radio in L.get('cumbres', []):
            d2 = (X - (lo - lon0) * mx) ** 2 + (Y - (la - lat0) * my) ** 2
            cerca = d2 < (radio * 0.4) ** 2
            if cerca.any():
                g += ((real - g[cerca].max()) * np.exp(-np.sqrt(d2) / radio)).astype(np.float32)
        return g

    def pendiente(g, paso, ancho):
        dy, dx = np.gradient(nd.gaussian_filter(g, ancho), paso)
        return np.hypot(dx, dy), dy * dy / (dx * dx + dy * dy + 1e-9)   # y cuánto mira la ladera al norte o al sur (0–1)

    info = dict(centro=[lat0, lon0], metros_por_grado=[my, mx], mallas={})
    paso = 30.0
    g, x, y = malla(ox, ex, sy, ny, paso)
    lejos = g
    g.tofile(os.path.join(a.salida, 'lejos.f32'))
    # Nieve (0–1): en lo tendido y en los canales; roca, en lo empinado y en las aristas.
    hueco = nd.gaussian_filter(g, 1.5) - nd.gaussian_filter(g, 0.25)
    m = (47 - np.degrees(np.arctan(pendiente(g, paso, 0.6)[0]))) / 9 + np.clip(hueco / 9, -1.1, 1.6)
    np.clip(m * 0.5 + 0.5, 0, 1).astype(np.float32).tofile(os.path.join(a.salida, 'lejos_nieve.f32'))
    info['mallas']['lejos'] = dict(ancho=len(x), alto=len(y), x0=float(x[0]), y0=float(y[0]), paso=paso)

    paso = float(L.get('paso', 3))
    o, e, s, n = (k * 1000 for k in L['cerca_km'])
    g, x, y = malla(o, e, s, n, paso)
    # Las aristas, que 30 m redondean, se afilan: lo convexo sube un poco.
    conv = nd.gaussian_filter(g, 8) - nd.gaussian_filter(g, 26)
    g += np.clip(conv, 0, 30) * 0.8
    pend, cara = pendiente(g, paso, 6)
    roca = np.clip((pend - 0.35) / 0.9, 0, 1)
    # El detalle sigue la forma de la montaña: canales ladera abajo, resaltes a lo ancho (los estratos) y grano.
    canal = np.sqrt(cara) * ruido(g.shape, paso, 130, 20, 2.6, rng, ey=8) + np.sqrt(1 - cara) * ruido(g.shape, paso, 130, 20, 2.6, rng, ex=8)
    ancho = ruido(g.shape, paso, 110, 14, 2.8, rng, ex=3)
    g += roca * (4.2 * canal + 2.6 * ancho + 1.9 * ruido(g.shape, paso, 40, 2.2 * paso, 2.6, rng))
    repisa = 0
    if L.get('estratos'):
        # Repisas: los estratos, casi horizontales, que atrapan la nieve en franjas. Solo en lo empinado: en un glaciar salían
        # como las curvas de nivel de un mapa.
        lam, pared = L['estratos'], np.clip((pend - 0.75) / 0.55, 0, 1)
        fase = (g + 0.10 * np.meshgrid(x, y)[1] + 16 * ruido(g.shape, paso, 900, 120, 3.0, rng)) / lam
        diente = np.abs((fase % 1) - 0.5) * 2
        g += pared * lam * 0.17 * (nd.gaussian_filter(diente, 1.0) - 0.5) * (1 + 0.6 * np.clip(ancho, -1, 1))
        repisa = pared * nd.gaussian_filter(np.where(fase % 1 < 0.5, 1.0, -1.0), 1.2)   # la mitad tendida de cada estrato
    hueco = nd.gaussian_filter(g, 13) - nd.gaussian_filter(g, 3)   # > 0: canal; < 0: arista
    m = (46 - np.degrees(np.arctan(pend))) / 12 + np.clip(hueco / 3.2, -1.2, 1.5) + 0.38 * repisa
    nieve = np.clip(m * 0.5 + 0.5, 0, 1)
    # Hacia el borde, lo fino se funde con lo lejano (sin costura).
    borde = np.minimum.reduce([np.broadcast_to(np.minimum(x - x[0], x[-1] - x)[None, :], g.shape),
                               np.broadcast_to(np.minimum(y[0] - y, y - y[-1])[:, None], g.shape)])
    k = np.clip(borde / 400, 0, 1)
    base, _, _ = malla(o, e, s, n, paso)
    g = corona((base + (g - base) * k * k * (3 - 2 * k)).astype(np.float32), x, y)
    g.tofile(os.path.join(a.salida, 'cerca.f32'))
    nieve.astype(np.float32).tofile(os.path.join(a.salida, 'cerca_nieve.f32'))
    info['mallas']['cerca'] = dict(ancho=len(x), alto=len(y), x0=float(x[0]), y0=float(y[0]), paso=paso)
    json.dump(info, open(os.path.join(a.salida, 'terreno.json'), 'w'), indent=1)
    print(f'lejos {lejos.shape}, cerca {g.shape}, altura máxima {g.max():.1f} m')


if __name__ == '__main__':
    main()
