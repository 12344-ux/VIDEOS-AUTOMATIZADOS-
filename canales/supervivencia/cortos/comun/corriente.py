"""
Pone en marcha el agua de una plancha (una cascada, un río de barro, un sumidero) y la deja en un MP4 que la plantilla «foto» enseña con clip=….

    ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/comun/corriente.py 46-peigneur [clip…]

Lee recursos/corrientes.json del corto:
    {"barro": {"de": "barro", "dur": 2.9, "t0": 0, "vuelta": 0.7, "zonas": [
        {"tipo": "cae", "v": [0, 900], "poli": [[x, y]…], "borde": 30},          a la misma velocidad (píxeles por segundo; con «entre»: [y0, y1], de 0 a v)
        {"tipo": "viene", "de": [540, 800], "v": 1.4, "poli": …},                 sale de un punto de fuga y se acelera al acercarse (v, por segundo)
        {"tipo": "traga", "a": [540, 900], "v": 160, "gira": 90, "poli": …}],     cae a un agujero, girando (v y gira, en píxeles por segundo)
      "quietos": [{"poli": …, "borde": 14, "flota": 1, "con": [150, 0]}],            lo que va encima y no corre; «con», de dónde se copia el agua que tapa
      "primero": "gancho_0", "flota": 5, "funde": [1200, 1420]}}                                           cuánto cabecean los que flotan (píxeles); de qué alto a cuál se apaga
Las medidas, en la plancha a 1080 × 1920. El agua se arrastra corriente abajo en tres copias desfasadas que se turnan: cada una nace quieta, se estira y se
apaga antes de que se note. (Con el desfase cambiando a lo ancho, el agua hacía eses, como un mármol.) Con «t0» negativo, el clip acaba justo en el primer
fotograma del que empieza en 0: para el bucle. Con «vapor» en vez de «zonas», sube humo o vapor (vapor.py), y con «nieva», cae la nieve detrás de una ventana (nieva.py).
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from nieva import nieva  # noqa: E402
from vapor import humea  # noqa: E402

REPO = os.path.abspath(os.path.join(AQUI, '../../../..'))
W, H, FPS = 1080, 1920, 30


def mascara(z):
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.array(z['poli'], np.int32)], 1.0)
    b = z.get('borde', 30)
    return cv2.GaussianBlur(m, (0, 0), b / 2) if b else m


def anima(img, c):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    vx, vy, M = (np.zeros((H, W), np.float32) for _ in range(3))
    for z in c['zonas']:
        m = mascara(z)
        if z['tipo'] == 'cae':
            u, v = np.full_like(x, z['v'][0]), np.full_like(x, z['v'][1])
            if 'entre' in z:   # cae cada vez más deprisa: de 0 arriba a v abajo
                g = np.sqrt(np.clip((y - z['entre'][0]) / (z['entre'][1] - z['entre'][0]), 0, 1))
                u, v = u * g, v * g
        else:
            a = z['de'] if z['tipo'] == 'viene' else z['a']
            dx, dy = x - a[0], y - a[1]
            r = np.hypot(dx, dy) + 1
            if z['tipo'] == 'viene':
                u, v = dx * z['v'], dy * z['v']
            else:
                u, v = (-dx * z['v'] - dy * z.get('gira', 0)) / r, (-dy * z['v'] + dx * z.get('gira', 0)) / r
        vx, vy = vx * (1 - m) + u * m, vy * (1 - m) + v * m
        M = np.maximum(M, m)
    if 'funde' in c:   # se pierde en su propia niebla, sin un borde
        k = np.clip((y - c['funde'][0]) / (c['funde'][1] - c['funde'][0]), 0, 1)
        M *= 1 - k * k * (3 - 2 * k)
    limpia, flotan = img, []
    libre = M.copy()   # el agua que se ve: ni la orilla ni lo que lleva encima
    for z in c.get('quietos', []):
        libre *= 1 - np.minimum(1, 1.6 * mascara(dict(z, borde=24)))
    peso = cv2.GaussianBlur(libre, (0, 0), 45)[..., None] + 1e-3
    tono = (cv2.GaussianBlur(img * libre[..., None], (0, 0), 45) + 1e-3 * cv2.GaussianBlur(img, (0, 0), 45)) / peso
    for z in c.get('quietos', []):
        q = mascara(dict(z, borde=z.get('borde', 14)))
        M *= 1 - q
        if z.get('con'):   # lo que corre no arrastra lo que va encima: en su sitio se pone agua de al lado
            g = cv2.GaussianBlur(cv2.dilate((q > 0.05).astype(np.float32), np.ones((25, 25))), (0, 0), 6)[..., None]
            copia = cv2.remap(limpia, x + z['con'][0], y + z['con'][1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            copia = copia * np.clip(tono / (cv2.GaussianBlur(copia, (0, 0), 45) + 1), 0.55, 1.8)   # con el tono de la de alrededor: si no, corriente abajo viaja una mancha
            limpia = limpia * (1 - g) + copia * g
        if z.get('flota'):
            flotan.append(mascara(dict(z, borde=16)))
    T, NC = c.get('vuelta', 0.7), 3
    base = cv2.GaussianBlur(limpia, (0, 0), 18)
    azar = lambda k, m: np.random.default_rng(1000 * (m + 50) + k).uniform(-1, 1, 2)
    for n in range(int(round(c['dur'] * FPS))):
        t = c.get('t0', 0) + n / FPS
        suma, w2 = 0, 0
        for k in range(NC):
            q = t / T + k / NC
            m, p = int(np.floor(q)), q - np.floor(q)
            w = (1 - np.cos(2 * np.pi * p)) / NC
            o = azar(k, m) * c.get('suelta', 14)   # cada vuelta, corrida un poco: el dibujo no se repite
            suma = suma + w * cv2.remap(limpia, x - vx * p * T + float(o[0]), y - vy * p * T + float(o[1]), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            w2 += w * w
        s = base + (suma - base) / np.sqrt(w2) * c.get('fuerza', 0.92)   # sin esto, al mezclar las copias el agua pierde contraste
        r = img
        for j, m in enumerate(flotan):   # lo que flota cabecea entero
            d = c.get('flota', 5)
            r = cv2.remap(r, x - m * float(0.5 * d * np.sin(2.3 * t + 1.3 * j)), y - m * float(d * np.sin(3.1 * t + 2.1 * j)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        yield np.clip(r * (1 - M[..., None]) + s * M[..., None], 0, 255).astype(np.uint8)


def main():
    corto = sys.argv[1].strip('/').split('/')[-1]
    casa, sal = os.path.join(REPO, 'canales/supervivencia/cortos', corto), os.path.join(REPO, 'salidas/supervivencia/cortos', corto)
    clips = {k: v for k, v in json.load(open(os.path.join(casa, 'recursos/corrientes.json'))).items() if not k.startswith('_')}
    os.makedirs(os.path.join(sal, 'video'), exist_ok=True)
    cv2.setNumThreads(3)
    solo = float(os.environ.get('SOLO', 0))   # SOLO=0.4: los primeros segundos, para probar
    for n in sys.argv[2:] or list(clips):
        c = dict(clips[n])
        c['dur'] = solo or c['dur']
        for r in (f'{c["de"]}.jpg', f'{c["de"]}_1920.png', f'{c["de"]}.png'):
            if os.path.exists(os.path.join(sal, 'img', r)):
                break
        img = cv2.imread(os.path.join(sal, 'img', r)).astype(np.float32)
        if img.shape[:2] != (H, W):
            img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
        f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                              '-crf', '15', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                              '-vf', 'scale=out_color_matrix=bt709:out_range=tv', os.path.join(sal, 'video', n + '.mp4')], stdin=subprocess.PIPE)
        for k, q in enumerate((humea if c.get('vapor') else nieva if c.get('nieva') else anima)(img, c)):
            f.stdin.write(q.tobytes())
            if k == 0 and c.get('primero'):   # el primer fotograma, para cerrar el bucle con él
                cv2.imwrite(os.path.join(sal, 'img', c['primero'] + '.jpg'), q, [cv2.IMWRITE_JPEG_QUALITY, 95])
        f.stdin.close()
        f.wait()
        print(f'{n}: {k + 1} cuadros, de {r}')


if __name__ == '__main__':
    main()
