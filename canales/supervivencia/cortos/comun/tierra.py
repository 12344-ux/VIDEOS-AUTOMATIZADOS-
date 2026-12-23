"""
Tierra que cae sobre una plancha vista desde arriba (una fosa) y se queda en el fondo. Deja un MP4 que las plantillas «foto» y «gancho» enseñan con clip=….

    ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/comun/tierra.py 47-burrus [clip…]

Lee recursos/tierra.json del corto:
    {"gancho": {"de": "gancho", "dur": 3.0, "muestra": [x0, y0, x1, y1], "luz": [-0.6, -0.5], "primero": "gancho_0",
      "paladas": [{"en": 0.55, "x": 540, "y": 1240, "rx": 230, "ry": 150, "desde": [-200, 1500], "n": 120}…]}}
  muestra  una zona de tierra de la propia plancha: de ahí salen la textura, el color y la luz de la que cae
  en       cuándo toca el fondo, en segundos; x, y, rx, ry, dónde cae y cuánto ocupa; desde, por dónde entra (también fuera del lienzo)
Y, en vez de paladas, golpes desde debajo, en una plancha del suelo visto casi a ras:
    {"golpes": {"de": "golpes", "dur": 2.2, "muestra": […], "luz": [0, -1], "horizonte": 560, "centro": [540, 960], "ancho": 420, "golpes": [0.99, 1.37, 1.75]}}
  cada uno levanta el suelo en una onda que se aleja del centro, hace saltar unos terrones y un poco de polvo
Las medidas, en la plancha a 1080 × 1920. Cae como cae de verdad, 2,3 m desde el borde: 0,68 s, más grande cuanto más cerca de la cámara (a 4 m del fondo).
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../../../..'))
W, H, FPS = 1080, 1920, 30
ALTO, CAMARA = 2.3, 4.0                       # metros: desde dónde cae y a cuántos está la cámara del fondo
CAIDA = float(np.sqrt(2 * ALTO / 9.8))
R0 = 64


def suave(x, a, b):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def ruido(rng, s, forma=(H, W)):
    """Ruido suave de unos s píxeles, de media 0 y desviación 1."""
    k = max(1, int(s / 3))
    n = cv2.GaussianBlur(rng.normal(size=(forma[0] // k + 3, forma[1] // k + 3)).astype(np.float32), (0, 0), s / k / 2)
    n = cv2.resize(n, (forma[1] + 2 * k, forma[0] + 2 * k), interpolation=cv2.INTER_CUBIC)[:forma[0], :forma[1]]
    return (n - n.mean()) / (n.std() + 1e-6)


def terrones(rng, M, luz, cuantos=60):
    """Terrones irregulares de 2·R0 px (BGR y su máscara), con la textura de la muestra y la luz de un lado."""
    y, x = np.mgrid[-1:1:2j * R0, -1:1:2j * R0].astype(np.float32)
    rho, ang = np.hypot(x, y), np.arctan2(y, x)
    l = np.array([luz[0], luz[1], 0.75])
    l = l / np.linalg.norm(l)
    media, sale = M.reshape(-1, 3).mean(0), []
    for _ in range(cuantos):
        r = 0.74 + sum(rng.normal() * 0.13 / k ** 0.6 * np.cos(k * ang + rng.uniform(0, 6.3)) for k in range(2, 9))
        n = ruido(rng, 14, x.shape) * 0.05 + ruido(rng, 5, x.shape) * 0.02
        h = np.sqrt(np.clip(1 - (rho / r) ** 2, 0, 1)) * 0.7 + n
        gy, gx = np.gradient(h, 1 / R0)
        lam = (-gx * l[0] - gy * l[1] + l[2]) / np.sqrt(gx ** 2 + gy ** 2 + 1)
        a, b = rng.integers(0, M.shape[1] - 96), rng.integers(0, M.shape[0] - 96)
        t = cv2.resize(M[b:b + 96, a:a + 96], (2 * R0, 2 * R0), interpolation=cv2.INTER_CUBIC)
        t = 0.55 * t + 0.45 * media
        sale.append((np.clip(t * (0.20 + 1.15 * np.clip(lam, 0, 1))[..., None] * rng.uniform(0.75, 1.1), 0, 255), suave(r - rho, 0, 0.06)))
    return sale


def tela(rng, M, an, al):
    """La tierra de la muestra, en un trozo de an × al: parches al azar con la costura rota por un ruido (en espejo se veía el dibujo repetido)."""
    L = min(130, M.shape[0] - 1, M.shape[1] - 1)
    v = np.hanning(L + 2)[1:-1].astype(np.float32)
    v, suma, peso = np.outer(v, v), np.zeros((al + 2 * L, an + 2 * L, 3), np.float32), np.full((al + 2 * L, an + 2 * L, 1), 1e-6, np.float32)
    for j in range(0, al + L, L // 2):
        for i in range(0, an + L, L // 2):
            a, b = rng.integers(0, M.shape[1] - L), rng.integers(0, M.shape[0] - L)
            w = (np.clip(v * (1 + 0.35 * ruido(rng, 12, (L, L))), 0, None) ** 6)[..., None]
            suma[j:j + L, i:i + L] += M[b:b + L, a:a + L] * w
            peso[j:j + L, i:i + L] += w
    return (suma / peso)[L // 2:L // 2 + al, L // 2:L // 2 + an]


def pega(lienzo, alfa, sprite, x, y, r, k=1.0, brillo=1.0):
    """Suma un terrón de radio r centrado en (x, y) a un lienzo premultiplicado (o, con alfa=None, lo pinta encima)."""
    d = max(2, int(round(2 * r)))
    x0, y0 = int(round(x - d / 2)), int(round(y - d / 2))
    a, b, c, e = max(0, x0), max(0, y0), min(W, x0 + d), min(H, y0 + d)
    if a >= c or b >= e:
        return
    q = cv2.INTER_AREA if d < 2 * R0 else cv2.INTER_LINEAR
    col, m = (cv2.resize(s, (d, d), interpolation=q)[b - y0:e - y0, a - x0:c - x0] for s in sprite)
    m = m[..., None] * k
    lienzo[b:e, a:c] = lienzo[b:e, a:c] * (1 - m) + col * (m * brillo)
    if alfa is not None:
        alfa[b:e, a:c] = alfa[b:e, a:c] * (1 - m) + m


def anima(img, c):
    rng = np.random.default_rng(c.get('semilla', 5))
    x0, y0, x1, y1 = c['muestra']
    M, luz = img[y0:y1, x0:x1].copy(), c.get('luz', [-0.6, -0.5])
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    S, N = terrones(rng, M, luz), 0.24 * ruido(rng, 80) + 0.12 * ruido(rng, 24) + 0.10 * ruido(rng, 7) + 0.05 * ruido(rng, 3)
    bultos = 6.0 * ruido(rng, 40) + 2.6 * ruido(rng, 15) + 0.9 * ruido(rng, 6)
    vuelan, mantos = [], []
    for j, p in enumerate(c['paladas']):
        r = np.hypot((x - p['x']) / p['rx'], (y - p['y']) / p['ry']) - N
        # El manto: la misma tierra de la muestra, con el relieve de un montón echado de golpe: bultos, una cara a la luz y la otra en sombra.
        a, b = max(0, int(p['x'] - 2 * p['rx'])), max(0, int(p['y'] - 2 * p['ry']))
        e, g = min(W, int(p['x'] + 2 * p['rx'])), min(H, int(p['y'] + 2 * p['ry']))
        T = np.zeros_like(img)
        T[b:g, a:e] = tela(rng, M, e - a, g - b)
        h = np.sqrt(np.clip(1.12 - r, 0, 1)) * p.get('alto', 62) + bultos * np.clip((1.05 - r) * 2.5, 0, 1)
        gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.2))
        T = T * p.get('brillo', 0.80) * np.clip(1 - (gx * luz[0] + gy * luz[1]) * 0.90, 0.32, 1.45)[..., None] * (1 - 0.35 * np.exp(-np.clip(1.0 - r, 0, 1) * 7))[..., None]
        mantos.append((p['en'], r, T))
        k = p.get('n', 120)
        rad = np.clip(np.exp(rng.normal(2.1, 0.75, k)), 2.2, p.get('mayor', 42))
        ang, dis = rng.uniform(0, 6.283, k), np.abs(rng.normal(0, 0.58, k))
        for i in np.argsort(rad):
            q = min(dis[i], 1.5)
            vuelan.append(dict(t=p['en'] + rng.uniform(-0.05, 0.20) + 0.05 * q, x=p['x'] + np.cos(ang[i]) * q * p['rx'], y=p['y'] + np.sin(ang[i]) * q * p['ry'], r=float(rad[i]),
                               s=int(rng.integers(len(S))), dx=p['desde'][0] + rng.normal(0, 120), dy=p['desde'][1] + rng.normal(0, 120), hecho=False))
        # Y encima del montón, terrones sueltos ya posados: sin ellos parece barro.
        for _ in range(p.get('sueltos', 420)):
            u, v = rng.uniform(-1.25, 1.25, 2)
            X, Y = int(p['x'] + u * p['rx']), int(p['y'] + v * p['ry'])
            if 0 <= X < W and 0 <= Y < H and r[Y, X] < 0.97:
                vuelan.append(dict(t=p['en'] + 0.06 + 0.18 * max(0.0, r[Y, X]) + rng.uniform(0, 0.05), x=X, y=Y, r=float(np.clip(np.exp(rng.normal(1.75, 0.55)), 3, 19)), s=int(rng.integers(len(S))), quieto=True, hecho=False))
    suelo, cx, cy = img.copy(), W / 2, H / 2
    s0 = CAMARA / (CAMARA - ALTO)
    polvo = np.clip(M.reshape(-1, 3).mean(0) * 1.7 + 14, 0, 255)
    pn = [np.clip(0.62 + 0.30 * ruido(rng, 120), 0, 1) for _ in c['paladas']]
    hasta = [0.0] * len(mantos)
    for n in range(int(round(c['dur'] * FPS))):
        t = n / FPS
        for j, (en, r, T) in enumerate(mantos):       # crece en 0,25 s, del centro hacia fuera; lo ya puesto no se vuelve a pintar
            u = np.clip((t - en) / 0.25, 0, 1)
            if u <= hasta[j]:
                continue
            borde = 0.15 + 0.85 * u ** 0.6
            m = suave(borde - r, -0.01, 0.07)
            sombra = cv2.GaussianBlur(suave(borde + 0.04 - r, 0, 0.10), (0, 0), 9)
            sombra = cv2.warpAffine(sombra, np.float32([[1, 0, -luz[0] * 16], [0, 1, -luz[1] * 16]]), (W, H)) * (1 - m)
            suelo = suelo * (1 - 0.5 * sombra[..., None] * (u - hasta[j])) * (1 - m[..., None]) + T * m[..., None]
            hasta[j] = u
        for q in vuelan:
            if not q['hecho'] and t >= q['t']:
                q['hecho'] = True
                a, b, c1, d = (int(round(v)) for v in (q['x'] - luz[0] * q['r'] * 0.45, q['y'] - luz[1] * q['r'] * 0.45, q['r'] * 1.02, 0))
                if q['r'] > 4 and 0 <= a < W and 0 <= b < H:   # su sombra
                    z = int(c1 * 2.2)
                    e, f, g, h = max(0, a - z), max(0, b - z), min(W, a + z), min(H, b + z)
                    s = suave(1 - np.hypot(x[f:h, e:g] - a, y[f:h, e:g] - b) / (1.35 * c1), 0, 0.6)
                    suelo[f:h, e:g] *= (1 - 0.55 * s)[..., None]
                pega(suelo, None, S[q['s']], q['x'], q['y'], q['r'])
        r = suelo
        for j, p in enumerate(c['paladas']):          # el polvo que levanta
            v = t - p['en'] - 0.04
            if 0 < v < 1.1:
                e = 1 + 1.1 * v
                a = np.exp(-np.hypot((x - p['x']) / (p['rx'] * e), (y - p['y']) / (p['ry'] * e)) ** 2 * 1.6) * pn[j] * p.get('polvo', 0.42) * min(1, v / 0.06) * float(np.exp(-v / 0.32))
                r = r * (1 - a[..., None]) + polvo * a[..., None]
        aire = [q for q in vuelan if not q.get('quieto') and q['t'] - CAIDA < t + 0.02 and t < q['t']]
        if aire:
            suma, sa = np.zeros_like(img), np.zeros((H, W, 1), np.float32)
            for sub in (0.0, 0.33, 0.66):             # el rastro de cada terrón en medio fotograma
                L, A = np.zeros_like(img), np.zeros((H, W, 1), np.float32)
                for q in aire:
                    u = (t + sub * 0.55 / FPS - (q['t'] - CAIDA)) / CAIDA
                    if not 0 <= u < 1:
                        continue
                    s = CAMARA / (CAMARA - ALTO * (1 - u * u))
                    X0, Y0 = cx + (q['dx'] - cx) / s0, cy + (q['dy'] - cy) / s0
                    pega(L, A, S[q['s']], cx + (X0 + (q['x'] - X0) * u - cx) * s, cy + (Y0 + (q['y'] - Y0) * u - cy) * s, q['r'] * s, 1.0)
                suma, sa = suma + L / 3, sa + A / 3
            r = r * (1 - sa) + suma
        yield np.clip(r, 0, 255).astype(np.uint8)


def golpea(img, c):
    rng = np.random.default_rng(c.get('semilla', 5))
    x0, y0, x1, y1 = c['muestra']
    M, luz = img[y0:y1, x0:x1].copy(), c.get('luz', [0, -1])
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    S, (cx, cy), hz, an = terrones(rng, M, luz, 40), c['centro'], c['horizonte'], c['ancho']
    lejos = np.clip((y - hz) / (cy - hz), 0.02, None)                      # el tamaño de las cosas a esa altura: 1 en el centro del golpe
    d = np.hypot((x - cx) / lejos, (1 - 1 / lejos) * an * 1.4) / an         # la distancia al centro, medida en el suelo
    hay = suave(y, hz + 20, hz + 160)
    polvo, pn = np.clip(M.reshape(-1, 3).mean(0) * 1.9 + 22, 0, 255), np.clip(0.55 + 0.35 * ruido(rng, 90), 0, 1)
    saltan = []
    for g in c['golpes']:
        for _ in range(c.get('n', 170)):
            a, r = rng.uniform(0, 6.283), min(1.5, abs(rng.normal(0, 0.55)))
            l = 1 / max(0.4, 1 - np.sin(a) * r / 1.4)                       # más cerca de la cámara, más grande
            Y = hz + (cy - hz) * l
            saltan.append(dict(t=g + 0.10 * r, x=cx + np.cos(a) * r * an * l, y=Y, v=float(rng.uniform(320, 1250) * np.exp(-r * 0.7) * l), dx=float(np.cos(a) * rng.uniform(10, 130) * l),
                               g=2600.0 * l, r=float(np.clip(np.exp(rng.normal(2.0, 0.6)), 3, 30) * l), s=int(rng.integers(len(S))), hecho=False))
    luces, media = cv2.GaussianBlur(img.mean(2), (0, 0), 45), float(M.mean())   # cada terrón, con la luz del sitio donde cae: claros en lo oscuro parecían flores
    for q in saltan:
        X, Y = q['x'] + q['dx'] * 2 * q['v'] / q['g'], q['y']
        q['c'] = float(np.clip(0.9 * luces[int(np.clip(Y, 0, H - 1)), int(np.clip(X, 0, W - 1))] / media, 0.15, 1.1))
    suelo = img.copy()
    for n in range(int(round(c['dur'] * FPS))):
        t = (n + 0.5) / FPS
        sube = np.zeros((H, W), np.float32)
        for g in c['golpes']:
            v = t - g
            if 0 <= v < 0.5:
                onda = np.exp(-((d - 3.4 * v) / (0.30 + 0.8 * v)) ** 2) * np.exp(-v / 0.11)
                sube += onda * c.get('alto', 42) * np.clip(lejos, 0, 1.6) * hay
        for q in saltan:
            if not q['hecho'] and t >= q['t'] + 2 * q['v'] / q['g']:        # ya ha caído: se queda
                q['hecho'] = True
                pega(suelo, None, S[q['s']], q['x'] + q['dx'] * 2 * q['v'] / q['g'], q['y'], q['r'], brillo=q['c'])
        r = cv2.remap(suelo, x, y + sube, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) if sube.max() > 0.05 else suelo.copy()
        gy = np.gradient(cv2.GaussianBlur(sube, (0, 0), 6), axis=0)
        r = r * np.clip(1 + gy * 2.2, 0.75, 1.35)[..., None]                 # la cara de la onda que mira a la luz se aclara
        for g in c['golpes']:
            v = t - g - 0.02
            if 0 < v < 0.9:
                e = 0.55 + 1.5 * v
                a = np.exp(-((x - cx) / (an * e)) ** 2 - ((y - cy + 260 * v) / (an * 0.42 * e)) ** 2) * pn * min(1, v / 0.05) * float(np.exp(-v / 0.22)) * c.get('polvo', 0.8)
                r = r * (1 - a[..., None]) + polvo * a[..., None]
        suma, sa = np.zeros_like(img), np.zeros((H, W, 1), np.float32)
        for q in saltan:
            u = t - q['t']
            if 0 <= u < 2 * q['v'] / q['g']:
                alto = q['v'] * u - q['g'] * u * u / 2
                X, k = q['x'] + q['dx'] * u, max(0.0, 1 - alto / 160)
                a, b, z = int(X), int(q['y']), int(q['r'] * 1.6) + 2
                e, f, g, h = max(0, a - z), max(0, b - z // 2), min(W, a + z), min(H, b + z // 2 + 1)
                if e < g and f < h:                                          # su sombra, en el suelo
                    r[f:h, e:g] *= (1 - 0.5 * k * suave(1 - np.hypot(x[f:h, e:g] - a, (y[f:h, e:g] - b) * 2) / z, 0, 0.7))[..., None]
                pega(suma, sa, S[q['s']], X, q['y'] - alto, q['r'], brillo=q['c'])
        yield np.clip(r * (1 - sa) + suma, 0, 255).astype(np.uint8)


def main():
    corto = sys.argv[1].strip('/').split('/')[-1]
    casa, sal = os.path.join(REPO, 'canales/supervivencia/cortos', corto), os.path.join(REPO, 'salidas/supervivencia/cortos', corto)
    clips = {k: v for k, v in json.load(open(os.path.join(casa, 'recursos/tierra.json'))).items() if not k.startswith('_')}
    os.makedirs(os.path.join(sal, 'video'), exist_ok=True)
    cv2.setNumThreads(3)
    for n in sys.argv[2:] or list(clips):
        c = clips[n]
        for r in (f'{c["de"]}.jpg', f'{c["de"]}_1920.png', f'{c["de"]}.png'):
            if os.path.exists(os.path.join(sal, 'img', r)):
                break
        img = cv2.imread(os.path.join(sal, 'img', r)).astype(np.float32)
        if img.shape[:2] != (H, W):
            img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
        f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                              '-crf', '15', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                              '-vf', 'scale=out_color_matrix=bt709:out_range=tv', os.path.join(sal, 'video', n + '.mp4')], stdin=subprocess.PIPE)
        for k, q in enumerate((golpea if 'golpes' in c else anima)(img, c)):
            f.stdin.write(q.tobytes())
            if k == 0 and c.get('primero'):           # el primer fotograma, para cerrar el bucle con él
                cv2.imwrite(os.path.join(sal, 'img', c['primero'] + '.jpg'), q, [cv2.IMWRITE_JPEG_QUALITY, 95])
        f.stdin.close()
        f.wait()
        print(f'{n}: {k + 1} cuadros, de {r}')


if __name__ == '__main__':
    main()
