"""
La caída del corto 39, en tiempo real y a escala: los 51 metros de la catarata de la Herradura en 3,22 segundos (caída libre, sin aire), con el
barril de 2,4 m. Una tira con las planchas caida1 (el borde), caida2 (la cortina, repetida) y caida3 (el pie), por la que baja la cámara con el
barril; el desenfoque es el de verdad: la media de los instantes que dura cada cuadro. Escribe salidas/…/video/caida.mp4 y recursos/caida.json
(dónde está el borde en cada cuadro, para la regla de la plantilla).

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/39-leach/caida.py [--foto 0.5 2 3.3]
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(AQUI, '..', '..', '..', '..')
TRABAJO = os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '39-leach')
W, H, FPS = 1080, 1920, 30
G, ALTO, ANTES = 9.81, 51.0, 0.14            # antes: lo que se ve el barril en el borde
CAE = (2 * ALTO / G) ** 0.5                  # 3,22 s
DUR = ANTES + CAE
BORDE, PIE = 640, 1000                       # la fila del borde en caida1 y la del pie en caida3 (en la plancha de 1.920 px)
FUNDE = 260                                  # lo que se solapan dos planchas seguidas
PANTALLA = 640                               # a qué altura de la pantalla va el barril


def plancha(n, espejo=False):
    im = cv2.imread(os.path.join(TRABAJO, 'img', n + '.jpg')).astype(np.float32)
    return im[:, ::-1] if espejo else im


def tira():
    trozos = [plancha('caida1'), plancha('caida2'), plancha('caida2', True), plancha('caida3')]
    # La cortina, con la luz de la de al lado: si no, se nota dónde empieza cada plancha
    base = trozos[1][300:1600].mean(axis=(0, 1))
    trozos = [t * (1 + (base / np.maximum(1, t[a:b].mean(axis=(0, 1))) - 1) * 0.6) for t, (a, b) in zip(trozos, ((900, 1800), (300, 1600), (300, 1600), (100, 700)))]
    k = np.linspace(0, 1, FUNDE)[:, None, None]
    k = k * k * (3 - 2 * k)
    s = trozos[0]
    for t in trozos[1:]:
        s = np.concatenate([s[:-FUNDE], s[-FUNDE:] * (1 - k) + t[:FUNDE] * k, t[FUNDE:]])
    pie = s.shape[0] - H + PIE
    return s, pie, (pie - BORDE) / ALTO       # la tira, la fila del pie y los píxeles por metro


def barril(pm):
    """El barril de acero con sus dos aros de madera, tumbado, con su alfa (premultiplicada), a pm píxeles por metro."""
    q = 3
    L, A = int(2.4 * pm * q), int(1.05 * pm * q)
    M = int(0.9 * pm * q)
    an, al = L + 2 * M, L + 2 * M
    im, m = np.zeros((al, an, 3), np.float32), np.zeros((al, an), np.float32)
    x0, y0 = M, (al - A) // 2
    v = (np.arange(A) + 0.5) / A
    luz = 0.30 + 0.75 * np.exp(-((v - 0.30) / 0.17) ** 2) + 0.16 * np.exp(-((v - 0.88) / 0.08) ** 2) - 0.12 * v
    im[y0:y0 + A, x0:x0 + L] = luz[:, None, None] * np.array([146, 140, 128], np.float32)
    m[y0:y0 + A, x0:x0 + L] = 1
    for x in np.linspace(x0 + 0.34 * pm * q, x0 + L - 0.34 * pm * q, 4):      # las juntas y sus remaches
        im[y0:y0 + A, int(x) - 3:int(x) + 3] *= 0.55
        for j in np.linspace(0.08, 0.92, 9):
            cv2.circle(im, (int(x) + 12, int(y0 + A * j)), 5, tuple(float(c) for c in luz[int(A * j)] * np.array([190, 184, 172])), -1, cv2.LINE_AA)
    g = int(0.11 * pm * q)
    for x in (x0 + int(0.05 * pm * q), x0 + L - int(0.24 * pm * q)):          # los aros
        y = slice(y0 - g, y0 + A + g)
        vv = (np.arange(A + 2 * g) + 0.5) / (A + 2 * g)
        lz = 0.35 + 0.8 * np.exp(-((vv - 0.3) / 0.2) ** 2)
        im[y, x:x + int(0.19 * pm * q)] = lz[:, None, None] * np.array([58, 96, 140], np.float32)
        m[y, x:x + int(0.19 * pm * q)] = 1
    s = np.dstack([im * m[:, :, None], m])
    return cv2.resize(s, (an // q, al // q), interpolation=cv2.INTER_AREA)


def metros(t):
    return 0.5 * G * np.clip(t - ANTES, 0, CAE) ** 2


def main():
    s, pie, pm = tira()
    b = barril(pm)
    rng = np.random.default_rng(39)
    gotas = [(rng.uniform(-1.6, 1.6), rng.uniform(-3.2, 1.4), rng.uniform(1.5, 5), rng.uniform(0.6, 1.3)) for _ in range(90)]   # el agua que cae con él: x, y (m), grosor, cuánto se rezaga

    def camara(t):                          # la fila de la tira que cae en lo alto de la pantalla
        y = BORDE + pm * metros(t) - PANTALLA
        tope = s.shape[0] - H
        return min(y, tope) if y < tope - 200 else tope - 200 * np.exp(-(y - tope + 200) / 200)

    def instante(t):
        c = camara(t)
        i, r = int(np.floor(max(0, c))), max(0, c) - np.floor(max(0, c))
        im = s[i:i + H] * (1 - r) + s[min(i + 1, s.shape[0] - H):min(i + 1, s.shape[0] - H) + H] * r
        y = BORDE + pm * metros(t) - c - 0.42 * pm
        x = 520 + 16 * np.sin(t * 2.2) + 34 * min(1, t / 0.6)
        n = b.shape[0]
        R = cv2.getRotationMatrix2D((n / 2, n / 2), -(8 + 46 * (max(0, t - ANTES) / CAE) ** 1.3 + 3 * np.sin(t * 7)), 1.0)
        R[0, 2] += x - n / 2
        R[1, 2] += y - n / 2
        cap = cv2.warpAffine(b, R, (W, H), flags=cv2.INTER_LINEAR)
        im = im * (1 - cap[:, :, 3:]) + cap[:, :, :3]
        v = G * np.clip(t - ANTES, 0, CAE)
        for gx, gy, gr, k in gotas:
            yy = y + pm * (gy - 0.03 * v * k * (1 + gy * 0.2)) + 30 * np.sin(t * 9 + gx * 7)
            xx = x + pm * gx * (0.55 + 0.03 * v)
            cv2.line(im, (int(xx), int(yy)), (int(xx), int(yy - 4 - 2.2 * v)), (246, 250, 246), int(gr), cv2.LINE_AA)
        return im

    def cuadro(i):
        t = i / FPS
        N = 1 if t < ANTES else 9
        im = sum(instante(t + (j + 0.5) / N * 0.55 / FPS) for j in range(N)) / N
        return np.clip(im * 0.96, 0, 255).astype(np.uint8)

    n = int(np.ceil(DUR * FPS))
    json.dump(dict(antes=ANTES, cae=round(CAE, 4), pm=round(pm, 3), borde=[round(BORDE - camara(i / FPS), 1) for i in range(n + 1)]), open(os.path.join(AQUI, 'recursos', 'caida.json'), 'w'), separators=(',', ':'))
    if '--foto' in sys.argv:
        fotos = [cuadro(round(float(t) * FPS)) for t in sys.argv[sys.argv.index('--foto') + 1:]]
        cv2.imwrite(os.path.join(TRABAJO, 'video', 'caida_prueba.jpg'), np.concatenate([cv2.resize(f, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) for f in fotos], 1))
        return
    os.makedirs(os.path.join(TRABAJO, 'video'), exist_ok=True)
    salida = os.path.join(TRABAJO, 'video', 'caida.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '13', '-g', '15',
                           '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', salida], stdin=subprocess.PIPE)
    for i in range(n + 1):
        ff.stdin.write(cuadro(i).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit('falló la codificación')
    print(f'{salida}: {n + 1} cuadros, {pm:.0f} px por metro, {s.shape[0]} px de tira')


if __name__ == '__main__':
    main()
