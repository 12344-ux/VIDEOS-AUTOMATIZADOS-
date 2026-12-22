"""
Vuelos sobre un terreno real (terreno.py) dibujados con relieve.c: escribe un MP4 por vuelo y, para cada cuadro, dónde cae en
pantalla cada punto con nombre (así los rótulos de la composición siguen al relieve). Con el Python de FastSD (numpy, scipy):

  PY=~/herramientas-videos/fastsdcpu/env/bin/python
  $PY video/relieve/volar.py vuelos.json carpeta/ --foto acercarse 0 2.2 4.4 --escala 0.4      (pruebas: PNG sueltos)
  $PY video/relieve/volar.py vuelos.json carpeta/ --video acercarse dos_puntos                 (un MP4 y un JSON por vuelo)

vuelos.json: {"ruta": [[x, y], …], "puntos": {"cima": [x, y, metros sobre el suelo], …},
              "vuelos": {"acercarse": {"dur": 4.4, "claves": [{"t": 0, "o": [x, y, z], "c": [x, y, z], "fov": 30, "az": 70, "el": 14,
              "fuerza": 3, "calor": 0.6, "expo": 1, "mar": 6000, "penacho": 1, "ruta": 0, "noche": 0, "bruma": 0, "cierre": 0}, …]}}}
o: dónde está la cámara; c: a dónde mira; az y el: de dónde viene el sol. Lo que una clave no dice, se queda como en la anterior.
La cámara pasa por las claves con una curva suave y arranca y para sin tirones ("lineal": true para que no frene en los extremos).
"""
import argparse
import json
import math
import os
import subprocess
import time

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.expanduser('~/.cache/relieve/relieve')
CAMPOS = ['fov', 'az', 'el', 'fuerza', 'calor', 'expo', 'mar', 'penacho', 'ruta', 'noche', 'bruma', 'cierre']
BASE = dict(fov=30, az=70, el=14, fuerza=3.0, calor=0.6, expo=1.0, mar=0, penacho=0, ruta=0, noche=0, bruma=0, cierre=0)


def compila():
    c = os.path.join(AQUI, 'relieve.c')
    if not os.path.exists(EXE) or os.path.getmtime(EXE) < os.path.getmtime(c):
        os.makedirs(os.path.dirname(EXE), exist_ok=True)
        subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', c, '-o', EXE, '-lm'], check=True)


def cuadros(v, fps):
    """Los valores de cada cuadro: curva de Hermite por las claves (Catmull-Rom), con pendiente 0 en los extremos."""
    est, filas = dict(BASE), []
    for k in v['claves']:
        est.update({a: b for a, b in k.items() if a not in ('t', 'o', 'c')})
        filas.append([*k['o'], *k['c'], *[est[c] for c in CAMPOS]])
    T, P = np.array([k['t'] for k in v['claves']], float), np.array(filas, float)
    n = round(v['dur'] * fps)
    if len(T) == 1:
        return np.repeat(P, n, 0)
    M = np.zeros_like(P)
    M[1:-1] = (P[2:] - P[:-2]) / (T[2:] - T[:-2])[:, None]
    if v.get('lineal'):
        M[0], M[-1] = (P[1] - P[0]) / (T[1] - T[0]), (P[-1] - P[-2]) / (T[-1] - T[-2])
    out = []
    for i in range(n):
        t = min(max(i / fps, T[0]), T[-1])
        j = min(int(np.searchsorted(T, t, 'right')) - 1, len(T) - 2)
        d = T[j + 1] - T[j]
        s = (t - T[j]) / d
        a, b = 2 * s ** 3 - 3 * s ** 2 + 1, -2 * s ** 3 + 3 * s ** 2
        out.append(a * P[j] + (s ** 3 - 2 * s ** 2 + s) * d * M[j] + b * P[j + 1] + (s ** 3 - s ** 2) * d * M[j + 1])
    return np.array(out)


def proyecta(q, p, W, H):
    o, c, th = q[:3], q[3:6], math.tan(math.radians(q[6]) / 2)
    F = (c - o) / np.linalg.norm(c - o)
    D = np.cross(F, [0, 0, 1.0])
    D /= np.linalg.norm(D)
    U, r = np.cross(D, F), np.array(p) - o
    z = r @ F
    return [round(float((r @ D / z / th + 1) / 2 * W), 1), round(float((1 - r @ U / z / (th * H / W)) / 2 * H), 1)] if z > 0 else [-9999, -9999]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('vuelos')
    p.add_argument('carpeta', help='la de terreno.py')
    p.add_argument('--foto', nargs='+', metavar=('VUELO', 'T'))
    p.add_argument('--video', nargs='+', metavar='VUELO')
    p.add_argument('--escala', type=float, help='a qué parte del tamaño se dibuja (el MP4 sale siempre entero): a 0.75 no se nota y tarda casi la mitad', default=1.0)
    p.add_argument('--muestras', type=int, default=2, choices=(1, 2, 4))
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--tamano', default='1080x1920')
    p.add_argument('-o', '--salida')
    a = p.parse_args()
    compila()
    C, V = a.carpeta, json.load(open(a.vuelos))
    salida = a.salida or C
    os.makedirs(salida, exist_ok=True)
    M = json.load(open(os.path.join(C, 'terreno.json')))['mallas']
    open(os.path.join(C, 'mallas.txt'), 'w').write('\n'.join(f"{m['ancho']} {m['alto']} {m['x0']} {m['y0']} {m['paso']}" for m in (M['lejos'], M['cerca'])))
    m = M['cerca']
    g = np.memmap(os.path.join(C, 'cerca.f32'), np.float32, 'r', shape=(m['alto'], m['ancho']))

    def suelo(x, y):
        return float(g[int(round((m['y0'] - y) / m['paso'])), int(round((x - m['x0']) / m['paso']))])

    if V.get('ruta'):
        marca = os.path.join(C, 'ruta.json')
        if not os.path.exists(marca) or json.load(open(marca)) != V['ruta']:
            from scipy import ndimage as nd
            R = np.array(V['ruta'], float)
            tr = np.hypot(*np.diff(R, axis=0).T)
            ac = np.concatenate([[0], np.cumsum(tr)]) / tr.sum()
            u = np.linspace(0, 1, int(tr.sum() / (0.4 * m['paso'])))
            xs, ys = np.interp(u, ac, R[:, 0]), np.interp(u, ac, R[:, 1])
            f, c = np.round((m['y0'] - ys) / m['paso']).astype(int), np.round((xs - m['x0']) / m['paso']).astype(int)
            vacio, val = np.ones(g.shape, bool), np.zeros(g.shape, np.float32)
            vacio[f, c], val[f, c] = False, u
            d, idx = nd.distance_transform_edt(vacio, return_indices=True)
            (d * m['paso']).astype(np.float32).tofile(os.path.join(C, 'ruta_dist.f32'))
            val[idx[0], idx[1]].tofile(os.path.join(C, 'ruta_u.f32'))
            json.dump(V['ruta'], open(marca, 'w'))
    W1, H1 = map(int, a.tamano.split('x'))   # los puntos van siempre al tamaño final, aunque la prueba sea pequeña
    W, H = (int(round(k * a.escala / 2) * 2) for k in (W1, H1))

    def lineas(Q, fps, idx):
        return ''.join(' '.join(f'{k:.5f}' for k in [i / fps, *Q[i]]) + '\n' for i in idx)

    if a.foto:
        v, tiempos = V['vuelos'][a.foto[0]], [float(t) for t in a.foto[1:]] or [0.0]
        Q = cuadros(v, a.fps)
        idx = [min(len(Q) - 1, round(t * a.fps)) for t in tiempos]
        t0 = time.time()
        r = subprocess.run([EXE, C, str(W), str(H), str(a.muestras)], input=lineas(Q, a.fps, idx).encode(), capture_output=True, check=True).stdout
        from PIL import Image
        for k, i in enumerate(idx):
            im = Image.frombytes('RGB', (W, H), r[k * W * H * 3:(k + 1) * W * H * 3])
            n = os.path.join(salida, f'{a.foto[0]}_{i:04d}.png')
            im.save(n)
            print(n, {q: proyecta(Q[i], [x, y, suelo(x, y) + dz], W1, H1) for q, (x, y, dz) in V.get('puntos', {}).items()})
        print(f'{(time.time() - t0) / len(idx):.2f} s por cuadro')
    for n in a.video or []:
        v = V['vuelos'][n]
        Q, t0 = cuadros(v, a.fps), time.time()
        mp4 = os.path.join(salida, n + '.mp4')
        dib = subprocess.Popen([EXE, C, str(W), str(H), str(a.muestras)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        cod = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(a.fps), '-i', '-', '-c:v', 'libx264',
                                '-preset', 'fast', '-crf', '12', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                '-vf', f'scale={W1}:{H1}:flags=lanczos:out_color_matrix=bt709:out_range=tv', '-movflags', '+faststart', mp4], stdin=dib.stdout)
        dib.stdout.close()
        dib.stdin.write(lineas(Q, a.fps, range(len(Q))).encode())
        dib.stdin.close()
        if cod.wait() or dib.wait():
            raise SystemExit(f'{n}: falló el dibujo o la codificación')
        pts = {q: [proyecta(k, [x, y, suelo(x, y) + dz], W1, H1) for k in Q] for q, (x, y, dz) in V.get('puntos', {}).items()}
        json.dump(dict(fps=a.fps, cuadros=len(Q), puntos=pts), open(os.path.join(salida, n + '.json'), 'w'), separators=(',', ':'))
        print(f'{mp4}: {len(Q)} cuadros en {time.time() - t0:.0f} s')


if __name__ == '__main__':
    main()
