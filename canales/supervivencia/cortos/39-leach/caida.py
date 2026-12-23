"""
La caída del corto 39, en tiempo real y a escala: los 51 metros de la catarata de la Herradura en 3,22 segundos (caída libre, sin aire), con el
barril de 2,4 m. Una tira con las planchas caida1 (el borde), caida2 (la cortina, tres veces, una en espejo) y caida3 (el pie), por la que baja la
cámara con el barril, que es el de la plancha «espuma», recortado (antes, recortes.py). El desenfoque es el de verdad: la media de los instantes que
dura cada cuadro. Escribe salidas/…/video/caida.mp4 y recursos/caida.json (dónde está el borde en cada cuadro, para la regla de la plantilla).
Con --borde, el plano del gancho (borde.mp4): el barril, de cerca, llega flotando al borde y se va.

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/39-leach/caida.py [--borde] [--foto 0.5 2 3.3]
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
RIO = 330                                    # filas de río que se añaden por arriba, en espejo: el borde baja y deja sitio al rótulo
BORDE, PIE = 330 + RIO, 1230                 # la fila del borde (en caida1, la 330) y la del pie en caida3 (en la plancha de 1.920 px)
# Los trozos de la tira: plancha, desde qué fila, hasta cuál y si va en espejo (sin el borde que FLUX puso también en la 2 y la 3)
TROZOS = [('caida1', 0, 1860, False), ('caida2', 150, 1450, False), ('caida2', 150, 1450, True), ('caida2', 150, 1450, False), ('caida3', 100, 1920, False)]
FUNDE = 260                                  # lo que se solapan dos planchas seguidas
PANTALLA = 880                               # a qué altura de la pantalla va el barril


def plancha(n, de, a, espejo=False):
    im = cv2.imread(os.path.join(TRABAJO, 'img', n + '.jpg'))
    if im is None:                               # aún sin ampliar: para una prueba
        im = cv2.resize(cv2.imread(os.path.join(TRABAJO, 'img', n + '.png')), (W, H), interpolation=cv2.INTER_CUBIC)
    im = im[de:a].astype(np.float32)
    return im[:, ::-1] if espejo else im


def tira():
    trozos = [plancha(*t) for t in TROZOS]
    # La cortina, con la luz de la de al lado: si no, se nota dónde empieza cada plancha
    base = trozos[1].mean(axis=(0, 1))
    trozos = [t * (1 + (base / np.maximum(1, t[a:b].mean(axis=(0, 1))) - 1) * 0.75) for t, (a, b) in zip(trozos, ((900, 1800), (0, 1300), (0, 1300), (0, 1300), (60, 700)))]
    # Abajo, la primera plancha se deshace en bruma: la cortina sale de ella poco a poco, o parece una segunda catarata
    p, pinta = trozos[1], lambda y: y * y * (3 - 2 * y)
    u = pinta(np.clip(np.arange(p.shape[0]) / 1150.0, 0, 1))[:, None, None]
    trozos[1] = trozos[0][-FUNDE:].mean(axis=(0, 1)) * (1 - u) + base * u + (p - p.mean(axis=(0, 1))) * (0.22 + 0.78 * u)
    rio = trozos[0][1:RIO + 1][::-1]             # y girado también de lado, menos junto a la costura: que no parezca un espejo
    e = np.clip((RIO - np.arange(RIO)) / 130.0, 0, 1)[:, None, None]
    trozos[0] = np.concatenate([rio * (1 - e) + rio[:, ::-1] * e, trozos[0]])
    k = np.linspace(0, 1, FUNDE)[:, None, None]
    k = k * k * (3 - 2 * k)
    s = trozos[0]
    for t in trozos[1:]:
        s = np.concatenate([s[:-FUNDE], s[-FUNDE:] * (1 - k) + t[:FUNDE] * k, t[FUNDE:]])
    pie = s.shape[0] - H + PIE
    return s, pie, (pie - BORDE) / ALTO       # la tira, la fila del pie y los píxeles por metro


def barril(pm):
    """El barril de la plancha «espuma» (barril_frente.png, de recortes.py), tumbado, con la tapa a la derecha: color premultiplicado y alfa, a pm píxeles por metro."""
    s = cv2.imread(os.path.join(TRABAJO, 'img', 'barril_frente.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)
    s = np.dstack([s[:, :, :3] * s[:, :, 3:] / 255, s[:, :, 3] / 255])
    k = 2.4 * pm / 1011                          # 1.011 px de largo tiene en el recorte
    s = cv2.resize(np.ascontiguousarray(np.rot90(s)), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    n = int(s.shape[0] * 1.2) // 2 * 2
    q, o = np.zeros((n, n, 4), np.float32), (n - s.shape[0]) // 2
    q[o:o + s.shape[0], o:o + s.shape[1]] = s
    return q


def metros(t):
    return 0.5 * G * np.clip(t - ANTES, 0, CAE) ** 2


def main():
    s, pie, pm = tira()
    b = barril(pm)
    mancha = cv2.GaussianBlur(b[:, :, 3], (0, 0), 14)      # su sombra en la cortina
    rng = np.random.default_rng(39)
    gotas = [(rng.uniform(-1.6, 1.6), rng.uniform(-3.2, 1.4), rng.uniform(1.5, 7), rng.uniform(0.6, 1.3)) for _ in range(110)]   # el agua que cae con él: x, y (m), grosor, cuánto se rezaga

    def camara(t):                          # la fila de la tira que cae en lo alto de la pantalla
        y = BORDE + pm * metros(t) - PANTALLA
        y = y if y > 200 else 200 * np.exp((y - 200) / 200)      # al principio el borde está arriba: la cámara arranca cuando el barril ya cae
        tope = s.shape[0] - H
        return min(y, tope) if y < tope - 200 else tope - 200 * np.exp(-(y - tope + 200) / 200)

    def dibuja(im, y, x, giro, v, t, hundido=0.0):
        """El barril en (x, y) de la imagen im, girado, con su sombra y el agua que lleva encima a v m/s. hundido: cuánto lo tapa el río, de 0 a 1."""
        n = b.shape[0]
        R = cv2.getRotationMatrix2D((n / 2, n / 2), -giro, 1.0)
        R[0, 2] += x - n / 2
        R[1, 2] += y - n / 2
        cap = cv2.warpAffine(b, R, (W, H), flags=cv2.INTER_LINEAR)
        R[0, 2] -= 34
        R[1, 2] += 46
        sombra = cv2.warpAffine(mancha, R, (W, H), flags=cv2.INTER_LINEAR)[:, :, None]
        if hundido:
            cap = cap * (1 - 0.88 * hundido * np.clip((np.arange(H)[:, None, None] - y - 6) / 30, 0, 1))
            sombra = sombra * (1 - hundido)
        im = im * (1 - 0.42 * sombra)
        im = im * (1 - cap[:, :, 3:]) + cap[:, :, :3]
        agua = np.zeros((H, W), np.float32)
        for gx, gy, gr, k in gotas:
            yy = y + pm * (gy - 0.03 * v * k * (1 + gy * 0.2)) + 30 * np.sin(t * 9 + gx * 7)
            xx = x + pm * gx * (0.55 + 0.03 * v)
            cv2.line(agua, (int(xx), int(yy)), (int(xx), int(yy - 4 - 2.2 * v)), 0.35 + 0.5 * (k - 0.6), int(gr), cv2.LINE_AA)
        agua = cv2.GaussianBlur(agua, (0, 0), 1.6)[:, :, None] * (1 - 0.8 * hundido)
        return im + (np.array([236, 244, 240], np.float32) - im) * agua

    def instante(t):
        c = max(0, camara(t))
        i, r = int(c), c - int(c)
        k = min(i + 1, s.shape[0] - H)
        return dibuja(s[i:i + H] * (1 - r) + s[k:k + H] * r, BORDE + pm * metros(t) - c - 0.42 * pm, 690 + 16 * np.sin(t * 2.2) + 34 * min(1, t / 0.6),
                      8 + 46 * (max(0, t - ANTES) / CAE) ** 1.3 + 3 * np.sin(t * 7), G * np.clip(t - ANTES, 0, CAE), t)

    def corriente(t, c):
        """La tira desde la fila c, con el agua corriendo: cada fila viene de más arriba, en dos turnos que se funden. En el borde, quieta: ahí manda la forma de la plancha."""
        f, P = np.arange(H, dtype=np.float32) + c, 0.42
        k = np.clip((f - BORDE - 30) / 560, 0, 1)
        vel = 560 * k * k * (3 - 2 * k) + 90 * np.clip((BORDE - 60 - f) / 200, 0, 1)
        x, im = np.repeat(np.arange(W, dtype=np.float32)[None], H, 0), 0
        for turno in (0, 0.5):
            u = (t / P + turno) % 1
            im = im + cv2.remap(s, x, np.repeat(np.maximum(0, f - vel * P * u).astype(np.float32)[:, None], W, 1), cv2.INTER_LINEAR) * (1 - abs(2 * u - 1))
        return im

    def asoma(t):
        """El gancho: de cerca, el barril llega flotando a 3,2 m/s y a los 0,45 s pasa el borde."""
        q, Z = t - 0.45, 1.45
        m = 3.2 * q + (0.5 * G * q * q if q > 0 else 0)
        mira = BORDE + pm * (1.2 * (np.log1p(np.exp(m / 1.2)) - np.log(2)) - 0.42) - 0.40 * H / Z                 # la cámara lo sigue con retraso
        c = max(0, mira - 280)
        im = dibuja(corriente(t, c), BORDE + pm * (m - 0.42) - c, 640 + 22 * t, 3 + 26 * max(0, q) ** 1.2 + 2 * np.sin(t * 6), 3.2 + G * max(0, q), t, float(np.clip((0.12 - q) / 0.3, 0, 1)))
        return cv2.warpAffine(im, np.float32([[Z, 0, -(640 - W / Z / 2) * Z], [0, Z, -(mira - c) * Z]]), (W, H), flags=cv2.INTER_CUBIC)

    pinta, dura, nombre = (asoma, 1.7, 'borde') if '--borde' in sys.argv else (instante, DUR, 'caida')

    def cuadro(i):
        t = i / FPS
        N = 1 if nombre == 'caida' and t < ANTES else 9
        im = sum(pinta(t + (j + 0.5) / N * 0.55 / FPS) for j in range(N)) / N
        return np.clip(im * 0.96, 0, 255).astype(np.uint8)

    n = int(np.ceil(dura * FPS))
    if nombre == 'caida':
        json.dump(dict(antes=ANTES, cae=round(CAE, 4), pm=round(pm, 3), borde=[round(BORDE - camara(i / FPS), 1) for i in range(n + 1)]), open(os.path.join(AQUI, 'recursos', 'caida.json'), 'w'), separators=(',', ':'))
    if '--foto' in sys.argv:
        fotos = [cuadro(round(float(t) * FPS)) for t in sys.argv[sys.argv.index('--foto') + 1:] if t[0].isdigit()]
        cv2.imwrite(os.path.join(TRABAJO, 'video', 'caida_prueba.jpg'), np.concatenate([cv2.resize(f, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) for f in fotos], 1))
        return
    os.makedirs(os.path.join(TRABAJO, 'video'), exist_ok=True)
    salida = os.path.join(TRABAJO, 'video', nombre + '.mp4')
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
