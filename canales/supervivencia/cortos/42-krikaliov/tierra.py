"""
Los datos del globo del corto 42 (motor video/maqueta/orbita.c): las quince repúblicas de la Unión Soviética, como eran en mayo de 1991, sobre la Tierra de
la NASA (Blue Marble y las luces de noche, dominio público; las trae el paquete three-globe de npm). El relieve, de los Terrain Tiles de AWS (datos abiertos:
SRTM, GMTED2010 y ETOPO1, entre otros) y las fronteras y las costas, de Natural Earth 1:10 millones (world-atlas). Las fronteras de hoy valen salvo una: en
1991 Crimea era de la Ucrania soviética, y va con ella. Escribe en salidas/…/tierra/:
  todo.rgb, dia.rgb, mar.rgb y noche.rgb (4096 × 2048: todo, la tierra sin su mar, el mar sin su tierra y las luces), relieve.g (16384 × 8192, la sombra del
  relieve; 128, llano); id.g (0 mar, 1 a 15 las repúblicas, 16 el resto de la tierra), borde.g (a cuánto está la frontera más cercana, en centésimas de
  grado) y vecino.g (qué república hay al otro lado; 0, ninguna), a 64 puntos por grado en la zona de globo.txt
Y, en recursos/mapa.json, las quince siluetas para el mapa pequeño del borde y dónde va cada nombre; en letras.json, los dos nombres de su ciudad en
cirílico, en trazos (con --letras, solo esto).

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/42-krikaliov/tierra.py
"""
import json
import math
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(AQUI, '..', '..', '..', '..')
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

SAL = os.path.join(REPO, 'salidas/supervivencia/cortos/42-krikaliov/tierra')
URL = 'https://cdn.jsdelivr.net/npm/three-globe/example/img/'
TESELA = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'
# En el orden de los campos r1 a r15 del motor. (nombre en Natural Earth, nombre, cuándo proclamó la independencia: en.wikipedia, «Dissolution of the Soviet Union»)
REP = [('Russia', 'Rusia', '1991-12-25'), ('Ukraine', 'Ucrania', '1991-08-24'), ('Belarus', 'Bielorrusia', '1991-08-25'), ('Kazakhstan', 'Kazajistán', '1991-12-16'),
       ('Uzbekistan', 'Uzbekistán', '1991-09-01'), ('Turkmenistan', 'Turkmenistán', '1991-10-27'), ('Kyrgyzstan', 'Kirguistán', '1991-08-31'), ('Tajikistan', 'Tayikistán', '1991-09-09'),
       ('Georgia', 'Georgia', '1991-04-09'), ('Armenia', 'Armenia', '1991-09-21'), ('Azerbaijan', 'Azerbaiyán', '1991-10-18'), ('Moldova', 'Moldavia', '1991-08-27'),
       ('Estonia', 'Estonia', '1991-08-20'), ('Latvia', 'Letonia', '1991-08-21'), ('Lithuania', 'Lituania', '1990-03-11')]
L0, L1, B0, B1, K = -30, 195, 0, 84, 64   # la zona de los mapas finos (longitudes y latitudes) y sus puntos por grado
W, H = (L1 - L0) * K, (B1 - B0) * K


def crimea(pol):
    """¿Es Crimea este polígono? Su centro cae en la península."""
    x, y = zip(*pol[0])
    return 32.3 < sum(x) / len(x) < 36.8 and 44.2 < sum(y) / len(y) < 46.3 and max(x) - min(x) < 6


def seguido(an):
    """El anillo sin el salto del antimeridiano (Chukotka pasa de 180 a −180): las longitudes siguen, aunque pasen de 180."""
    out, giro = [an[0]], 0
    for (x0, _), (x, y) in zip(an, an[1:]):
        giro += -360 if x - x0 > 180 else 360 if x - x0 < -180 else 0
        out.append((x + giro, y))
    return out


def alturas(z, xs, ys):
    """Las teselas de un nivel, pegadas: metros sobre el mar, en Mercator (256 puntos por tesela)."""
    d = os.path.join(SAL, 'teselas', str(z))
    os.makedirs(d, exist_ok=True)

    def una(q):
        x, y = q
        f = os.path.join(d, f'{x}_{y}.png')
        if not os.path.exists(f):
            for _ in range(4):
                try:
                    datos = urllib.request.urlopen(TESELA % (z, x % 2 ** z, y), timeout=30).read()
                    open(f, 'wb').write(datos)
                    break
                except OSError:
                    pass
        a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
        return q, a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    A = np.zeros((len(ys) * 256, len(xs) * 256), np.float32)
    with ThreadPoolExecutor(16) as ex:
        for (x, y), a in ex.map(una, [(x, y) for x in xs for y in ys]):
            i, j = (y - ys[0]) * 256, (x - xs[0]) * 256
            A[i:i + 256, j:j + 256] = a
    return A


def sombra(A, z, y0):
    """La sombra del relieve con la luz del noroeste, en Mercator: 1 en lo llano. La pendiente, en metros por metro y exagerada."""
    n = A.shape[0]
    yy = (np.arange(n) + 0.5 + y0 * 256) / (2 ** z * 256)
    lat = np.arctan(np.sinh(math.pi * (1 - 2 * yy)))
    paso = (40075016.7 * np.cos(lat) / (2 ** z * 256))[:, None]
    T = np.where(A > 0, A, A * 0.35)   # el fondo del mar, más suave
    gx = cv2.Sobel(T, cv2.CV_32F, 1, 0, ksize=3) / 8 / paso
    gy = cv2.Sobel(T, cv2.CV_32F, 0, 1, ksize=3) / 8 / paso
    e = 14.0 if z == 6 else 20.0
    nx, ny, nz = -gx * e, -gy * e, 1.0
    s = (nx * -0.55 + ny * -0.45 + nz * 0.70) / np.sqrt(nx * nx + ny * ny + 1)
    return np.clip(s / 0.70, 0.12, 1.75)


def a_grados(S, z, x0, y0, g, lon0, lat1, ancho, alto):
    """De Mercator a una imagen de g puntos por grado que empieza en (lon0, lat1)."""
    lon = lon0 + (np.arange(ancho) + 0.5) / g
    lat = np.radians(lat1 - (np.arange(alto) + 0.5) / g)
    mx = ((lon + 180) / 360 * 2 ** z - x0) * 256 - 0.5
    my = ((1 - np.arcsinh(np.tan(np.clip(lat, -1.4844, 1.4844))) / math.pi) / 2 * 2 ** z - y0) * 256 - 0.5
    return cv2.remap(S, *np.meshgrid(mx.astype(np.float32), my.astype(np.float32)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def rellena(img, m):
    """El color de donde m vale 1, extendido por donde no (de lejos a cerca, en una pirámide): así la costa fina corta entre dos colores limpios."""
    c, n = [img.astype(np.float32) * m[..., None]], [m.astype(np.float32)]
    for _ in range(8):
        c.append(cv2.pyrDown(c[-1]))
        n.append(cv2.pyrDown(n[-1]))
    r = c[-1] / np.maximum(n[-1], 1e-3)[..., None]
    for a, w in zip(c[-2::-1], n[-2::-1]):
        p = np.clip(w * 4, 0, 1)[..., None]
        r = a / np.maximum(w, 1e-3)[..., None] * p + cv2.resize(r, w.shape[::-1]) * (1 - p)
    return np.clip(r, 0, 255).astype(np.uint8)


def letras(txt, fuente='/usr/share/fonts/opentype/inter/Inter-Bold.otf'):
    """Un nombre en cirílico, en trazos (Barlow no tiene esas letras): {d, ancho, alto}, con la mayúscula apoyada abajo. Inter, licencia OFL."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    t = TTFont(fuente)
    cmap, gs, x, d = t.getBestCmap(), t.getGlyphSet(), 0, ''
    alto = t['OS/2'].sCapHeight
    for ch in txt:
        g = cmap[ord(ch)]
        p = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        gs[g].draw(TransformPen(p, (1, 0, 0, -1, x, alto)))
        d += p.getCommands()
        x += gs[g].width
    return dict(d=d, ancho=x, alto=alto)


def main():
    os.makedirs(SAL, exist_ok=True)
    json.dump(dict(vieja=letras('ЛЕНИНГРАД'), nueva=letras('САНКТ-ПЕТЕРБУРГ')), open(os.path.join(AQUI, 'recursos', 'letras.json'), 'w'), separators=(',', ':'))
    if '--letras' in sys.argv:
        return
    for f in ('earth-blue-marble.jpg', 'earth-night.jpg'):
        if not os.path.exists(os.path.join(SAL, f)):
            urllib.request.urlretrieve(URL + f, os.path.join(SAL, f))
    dia = np.asarray(Image.open(os.path.join(SAL, 'earth-blue-marble.jpg')).convert('RGB').resize((4096, 2048)))
    P = geo.paises()
    # la tierra y el mar, cada uno con su color y sin el del otro
    im = Image.new('L', (4096, 2048), 0)
    d = ImageDraw.Draw(im)
    for r in geo.paises(objeto='land')['tierra']:
        for g in (-360, 0, 360):
            d.polygon([((q[0] + g + 180) / 360 * 4096, (90 - q[1]) / 180 * 2048) for q in seguido(r[0])], fill=1)
    m = np.asarray(im)
    k = np.ones((3, 3), np.uint8)
    dia.tofile(os.path.join(SAL, 'todo.rgb'))
    rellena(dia, cv2.erode(m, k, iterations=1)).tofile(os.path.join(SAL, 'dia.rgb'))
    rellena(dia, 1 - cv2.dilate(m, k, iterations=2)).tofile(os.path.join(SAL, 'mar.rgb'))
    np.asarray(Image.open(os.path.join(SAL, 'earth-night.jpg')).convert('RGB').resize((4096, 2048))).tofile(os.path.join(SAL, 'noche.rgb'))
    # el relieve: el mundo al nivel 5 y, encima, la zona de las repúblicas de Europa y Asia Central al 6
    G = 16384 / 360
    R = a_grados(sombra(alturas(5, range(32), range(32)), 5, 0), 5, 0, 0, G, -180, 90, 16384, 8192)
    xs, ys = range(32, 52), range(9, 28)
    F = a_grados(sombra(alturas(6, xs, ys), 6, ys[0]), 6, xs[0], ys[0], G, -180, 90, 16384, 8192)
    lon, lat = np.meshgrid(-180 + (np.arange(16384) + 0.5) / G, 90 - (np.arange(8192) + 0.5) / G)
    a = np.clip(np.minimum(np.minimum(lon - 1, 110 - lon), np.minimum(lat - 24, 77 - lat)) / 4, 0, 1)   # se funden en 4 grados
    R = R * (1 - a) + F * a
    a = np.clip((np.abs(lat) - 80) / 4, 0, 1)   # en los polos, Mercator no llega: llano
    np.clip((R * (1 - a) + a) * 128, 0, 255).astype(np.uint8).tofile(os.path.join(SAL, 'relieve.g'))
    # qué es cada punto
    pol = {n: list(P[n]) for n, *_ in REP}
    mueve = [p for p in pol['Russia'] if crimea(p)]   # Natural Earth da Crimea a Rusia; en 1991, con Ucrania
    pol['Russia'] = [p for p in pol['Russia'] if not crimea(p)]
    pol['Ukraine'] += mueve
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    pinta = lambda anillo, k: [d.polygon([((q[0] + g - L0) * K, (B1 - q[1]) * K) for q in seguido(anillo)], fill=k) for g in (-360, 0, 360)]
    for n, ps in P.items():
        if n not in pol:
            for p in ps:
                pinta(p[0], 16)
    for k, (n, *_) in enumerate(REP, 1):
        for p in pol[n]:
            pinta(p[0], k)
    ident = np.asarray(im).copy()
    ident.tofile(os.path.join(SAL, 'id.g'))
    print('Crimea:', len(mueve), 'polígono que pasa a Ucrania; Simferópol es de', REP[ident[int((B1 - 44.95) * K), int((34.1 - L0) * K)] - 1][1])

    # a cuánto está la frontera más cercana (en centésimas de grado de latitud; a lo ancho, algo de más: vale para un filo de luz) y qué hay al otro lado
    q = np.where(ident == 16, 0, ident)
    borde, vecino = np.full((H, W), 255, np.uint8), np.zeros((H, W), np.uint8)
    for k in range(1, 16):
        yy, xx = np.where((q == k).any(1))[0], np.where((q == k).any(0))[0]
        z = np.s_[max(0, yy[0] - 2):yy[-1] + 3, max(0, xx[0] - 2):xx[-1] + 3]
        dentro = (q[z] == k).astype(np.uint8)
        dist, et = cv2.distanceTransformWithLabels(dentro, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        quien = np.zeros(et.max() + 1, np.uint8)
        quien[et[dentro == 0]] = q[z][dentro == 0]
        m = dentro > 0
        borde[z][m] = np.clip(dist / K * 100, 0, 255).astype(np.uint8)[m]
        vecino[z][m] = quien[et][m]
    borde.tofile(os.path.join(SAL, 'borde.g'))
    vecino.tofile(os.path.join(SAL, 'vecino.g'))
    open(os.path.join(SAL, 'globo.txt'), 'w').write(f'{L0} {B1} {K} {W} {H}\n')
    w = np.cos(np.radians(B1 - (np.arange(H) + 0.5) / K)) * (111.32 / K) * (110.57 / K)
    area = [float(((ident == k).sum(1) * w).sum()) for k in range(1, 16)]
    print(f'la Unión Soviética, {sum(area) / 1e6:.2f} millones de km²;', {r[1]: round(a / 1e3) for r, a in zip(REP, area)}, 'miles')
    # el mapa pequeño (azimutal, centrado en Siberia) y dónde va cada nombre
    p = geo.Azimutal(78.0, 58.0, 0.0365, 0, 0)
    out = []
    for n, es, f in REP:
        an = [q[0] for q in pol[n] if geo.area_km2(q[0]) > 9000 or n in ('Moldova', 'Armenia')]
        g = seguido(geo.principal(pol[n])[0])
        out.append(dict(n=es, f=f, d=geo.camino(an, p, 1.0), c=[round(sum(q[0] for q in g) / len(g), 2), round(sum(q[1] for q in g) / len(g), 2)]))
    json.dump(dict(rep=out), open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
