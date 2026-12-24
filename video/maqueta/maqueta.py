"""
Maquetas en 3D dibujadas en la CPU con un trazador de rayos propio (cueva.c, torres.c, paisaje.c, globos.c, avion.c, nucleo.c, lago.c, mina.c, fosa.c, orbita.c, mar.c, grieta.c, trinchera.c y torre.c): un MP4 por plano y, para cada cuadro, dónde
cae en pantalla cada punto con nombre (así los rótulos de la composición siguen a la maqueta).

  python3 video/maqueta/maqueta.py planos.json --foto baja 0 1.4 --escala 0.35 -o pruebas/       (PNG sueltos)
  python3 video/maqueta/maqueta.py planos.json --video busca baja --escala 0.75 -o salidas/…     (un MP4 y un JSON por plano)
  python3 video/maqueta/maqueta.py planos.json --mueve busca -o salidas/…                        (solo dónde caen los puntos: al cambiar uno de sitio, sin volver a dibujar)

planos.json: {"motor": "cueva", "datos": "carpeta con lo que lee el motor (paisaje, nucleo, avion y lago)", "puntos": {"boca": [x, y, z], …},
              "planos": {"baja": {"dur": 3, "camara": [{"t": 0, "c": [x, y, z], "d": 20, "az": -12, "el": 8, "fov": 30}, …],
                                  "pistas": {"u": [[0, 1.2], [2.5, 6, "entra"]], "lampara": 1}}}}
La cámara mira a c desde d metros, girada az grados (positivo, desde la derecha) y levantada el grados; pasa por sus claves sin
rebasarlas y sin frenar más que donde dos claves se parecen (la distancia, en escala logarítmica). "zoom": true en una clave: hasta la
siguiente, lo que se deja o lo que se busca se mueve en línea recta por la pantalla. Cada pista anima un campo del motor (los lista «motor --campos»): [segundo, valor, curva], y la curva es la del tramo
que llega a esa clave: suave (de serie), lineal, entra (acelera), sale (frena) o fijo (salta al llegar).
"revelado": {"gamma": 0.62, "negros": 0.06, "color": 1.28}, junto a «planos» (o dentro de uno), aclara los MP4 solo en la luminancia (los colores no cambian de
tono): lo oscuro sube, el negro se queda. Un plano lejano de noche no se lee en un móvil sin él.
"filtro": uno de ffmpeg antes de ampliar; el de los caminos de luz (nucleo.c), atadenoise, que promedia cada punto en el tiempo si cambia poco: el grano deja de hervir.
Con un destello mezcla los cuadros de antes con los de después (manchas de color): "corta": [segundo…], en el plano, y el filtro empieza otra vez ahí. Un tramo de menos de 9 cuadros va sin filtro: así,
con dos cortes seguidos, lo que cruza deprisa no deja rastro.
"espejo": true, junto a «planos»: cambia la izquierda por la derecha en la imagen y en los puntos (si la voz dice «el izquierdo» y en pantalla cae el otro). Ojo: también en lo escrito.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import time

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.expanduser('~/.cache/maqueta')
CURVA = {'suave': lambda s: s * s * (3 - 2 * s), 'lineal': lambda s: s, 'entra': lambda s: s * s, 'sale': lambda s: 1 - (1 - s) ** 2, 'fijo': lambda s: float(s >= 1)}


def compila(motor):
    exe, fuentes = os.path.join(CACHE, motor), [os.path.join(AQUI, f) for f in (motor + '.c', 'base.h', 'cielo.h')]
    if not os.path.exists(exe) or os.path.getmtime(exe) < max(map(os.path.getmtime, fuentes)):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', fuentes[0], '-o', exe, '-lm'], check=True)
    return exe


def pasa(T, Y, t):
    """Curva monótona a trozos (PCHIP): pasa por las claves con velocidad continua y sin rebasarlas; parada en los extremos."""
    if len(T) == 1:
        return np.repeat(Y[:1], len(t), 0)
    h, D = np.diff(T)[:, None], np.diff(Y, axis=0) / np.diff(T)[:, None]
    M = np.zeros_like(Y)
    if len(T) > 2:
        a, b, w1, w2 = D[:-1], D[1:], 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
        with np.errstate(divide='ignore', invalid='ignore'):
            M[1:-1] = np.where(a * b > 0, (w1 + w2) / (w1 / a + w2 / b), 0)
    t = np.clip(t, T[0], T[-1])
    j = np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2)
    s = ((t - T[j]) / (T[j + 1] - T[j]))[:, None]
    d = (T[j + 1] - T[j])[:, None]
    return (2 * s ** 3 - 3 * s ** 2 + 1) * Y[j] + (s ** 3 - 2 * s ** 2 + s) * d * M[j] + (3 * s ** 2 - 2 * s ** 3) * Y[j + 1] + (s ** 3 - s ** 2) * d * M[j + 1]


def camara(claves, n, fps):
    """La cámara de cada cuadro: posición, punto al que mira, campo y giro."""
    est, filas = dict(az=0, el=0, fov=30, giro=0), []
    for k in claves:
        est.update({a: b for a, b in k.items() if a in est})
        filas.append([*k['c'], math.log(k['d']), est['az'], est['el'], est['fov'], est['giro']])
    T, t = np.array([k['t'] for k in claves], float), np.arange(n) / fps
    P = pasa(T, np.array(filas, float), t)
    c, d = P[:, :3], np.exp(P[:, 3])
    for i, k in enumerate(claves[:-1]):
        if k.get('zoom'):
            m, d0, d1 = (t >= T[i]) & (t <= T[i + 1]), k['d'], claves[i + 1]['d']
            c[m] = np.array(k['c']) + (np.array(claves[i + 1]['c'], float) - k['c']) * ((d[m] - d0) / (d1 - d0))[:, None]
    az, el = np.radians(P[:, 4]), np.radians(P[:, 5])
    o = c + d[:, None] * np.stack([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)], 1)
    return np.hstack([o, c, P[:, 6:]])


def pista(p, t):
    if isinstance(p, (int, float)):
        return float(p)
    if t <= p[0][0]:
        return float(p[0][1])
    for a, b in zip(p, p[1:]):
        if t < b[0]:
            return a[1] + (b[1] - a[1]) * CURVA[b[2] if len(b) > 2 else 'suave']((t - a[0]) / (b[0] - a[0]))
    return float(p[-1][1])


def proyecta(k, p, W, H):
    o, c, th = k[:3], k[3:6], math.tan(math.radians(k[6]) / 2)
    F = (c - o) / np.linalg.norm(c - o)
    D = np.cross(F, [0, 1.0, 0] if abs(F[2]) > 0.999 else [0, 0, 1.0])
    D /= np.linalg.norm(D)
    U, r, g = np.cross(D, F), np.array(p, float) - o, math.radians(k[7])
    if g:
        D, U = D * math.cos(g) + U * math.sin(g), U * math.cos(g) - D * math.sin(g)
    z = r @ F
    return [round(float((r @ D / z / th + 1) / 2 * W), 1), round(float((1 - r @ U / z / (th * H / W)) / 2 * H), 1)] if z > 0 else [-9999, -9999]


def por_tramos(filtro, cortes, n):
    """El filtro de ffmpeg, que empieza otra vez en cada corte (el número de un cuadro), con la coma para el que sigue."""
    c = [0, *cortes, n] if filtro else [0, n]
    if len(c) == 2:
        return filtro + ',' if filtro else ''
    k = range(len(c) - 1)
    return (f'split={len(k)}' + ''.join(f'[e{i}]' for i in k) + ';' + ''.join(f'[e{i}]trim=start_frame={c[i]}:end_frame={c[i + 1]},setpts=PTS-STARTPTS,{filtro if c[i + 1] - c[i] > 8 else "format=yuv444p"}[s{i}];' for i in k)
            + ''.join(f'[s{i}]' for i in k) + f'concat=n={len(k)},')


def revelado(r):
    """El filtro de ffmpeg de la curva de luz (nada, si el JSON no la pide)."""
    if not r:
        return ''
    g, n, c = r['gamma'], r['negros'], r['color']
    return (f",format=yuv444p,lutyuv=y='st(0,clip((val-16)/219,0,1));16+219*pow(ld(0),{g})*ld(0)*ld(0)/(ld(0)*ld(0)+{n * n:.5f})'"
            f":u='(val-128)*{c}+128':v='(val-128)*{c}+128'")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('planos')
    p.add_argument('--foto', nargs='+', metavar=('PLANO', 'T'))
    p.add_argument('--video', nargs='+', metavar='PLANO')
    p.add_argument('--mueve', nargs='+', metavar='PLANO')
    p.add_argument('--escala', type=float, default=1.0, help='a qué parte del tamaño se dibuja (el MP4 sale siempre entero)')
    p.add_argument('--muestras', type=int, default=2, choices=(1, 2, 4))
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--tamano', default='1080x1920')
    p.add_argument('-o', '--salida', required=True)
    a = p.parse_args()
    J = json.load(open(a.planos))
    exe = compila(J['motor'])
    if 'datos' in J:   # la carpeta del lugar (motor paisaje), desde la raíz del repositorio
        os.environ['MAQUETA_DATOS'] = os.path.join(AQUI, '../..', J['datos'])
    campos = [ln.split() for ln in subprocess.run([exe, '--campos'], capture_output=True, text=True, check=True).stdout.splitlines()]
    os.makedirs(a.salida, exist_ok=True)
    W1, H1 = map(int, a.tamano.split('x'))
    W, H = (int(round(k * a.escala / 2) * 2) for k in (W1, H1))

    def lineas(v, tiempos):
        n = round(v['dur'] * a.fps)
        K, pistas = camara(v['camara'], n, a.fps), v.get('pistas', {})
        falta = set(pistas) - {c for c, _ in campos}
        if falta:
            sys.exit(f'el motor {J["motor"]} no tiene: {", ".join(sorted(falta))}')
        idx = range(n) if tiempos is None else [min(n - 1, round(t * a.fps)) for t in tiempos]
        cam = dict(zip(('ox', 'oy', 'oz', 'cx', 'cy', 'cz', 'fov', 'giro'), range(8)))
        t0 = v.get('t0', 0)
        return idx, K, ''.join(' '.join(f'{x:.5f}' for x in [t0 + i / a.fps] + [K[i][cam[c]] if c in cam else pista(pistas.get(c, float(d)), i / a.fps) for c, d in campos]) + '\n' for i in idx)

    def puntos(K, idx, ruta):
        fijo = {n: [proyecta(K[i], xyz, W1, H1) for i in idx] for n, xyz in J.get('puntos', {}).items()}
        mov = {}
        for ln in open(ruta):
            c, n, x, y, z = ln.split()
            mov.setdefault(n, [[-9999, -9999]] * len(idx))[int(c)] = proyecta(K[idx[int(c)]], [float(x), float(y), float(z)], W1, H1)
        t = {**fijo, **mov}
        return {n: [[round(W1 - p[0], 1), p[1]] for p in v] for n, v in t.items()} if J.get('espejo') else t

    if a.foto:
        from PIL import Image
        t0 = time.time()
        idx, K, txt = lineas(J['planos'][a.foto[0]], [float(t) for t in a.foto[1:]] or [0.0])
        with tempfile.NamedTemporaryFile('r', suffix='.txt') as f:
            r = subprocess.run([exe, str(W), str(H), str(a.muestras), f.name], input=txt.encode(), capture_output=True, check=True).stdout
            pts = puntos(K, idx, f.name)
        for k, i in enumerate(idx):
            n = os.path.join(a.salida, f'{a.foto[0]}_{i:04d}.png')
            im = Image.frombytes('RGB', (W, H), r[k * W * H * 3:(k + 1) * W * H * 3])
            (im.transpose(Image.FLIP_LEFT_RIGHT) if J.get('espejo') else im).save(n)
            print(n, {q: v[k] for q, v in pts.items()})
        print(f'{(time.time() - t0) / len(idx):.2f} s por cuadro')
    for n in a.mueve or []:   # los puntos que mueve el motor (los que no están en «puntos») se quedan como estaban
        ruta = os.path.join(a.salida, n + '.json')
        d, (idx, K, _) = json.load(open(ruta)), lineas(J['planos'][n], None)
        assert len(idx) == d['cuadros'], f'{n} cambió de largo: hay que volver a dibujarlo'
        with open(os.devnull) as nada:
            d['puntos'].update(puntos(K, idx, nada.name))
        json.dump(d, open(ruta, 'w'), separators=(',', ':'))
        print(f'{ruta}: {len(J.get("puntos", {}))} puntos al día')
    for n in a.video or []:
        t0, mp4 = time.time(), os.path.join(a.salida, n + '.mp4')
        medio = mp4[:-4] + '.a-medias'   # con su nombre solo cuando está entero: si se corta, queda el anterior
        idx, K, txt = lineas(J['planos'][n], None)
        with tempfile.NamedTemporaryFile('r', suffix='.txt') as f:
            dib = subprocess.Popen([exe, str(W), str(H), str(a.muestras), f.name], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            cod = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(a.fps), '-i', '-', '-c:v', 'libx264',
                                    '-preset', 'fast', '-crf', '12', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                    '-vf', por_tramos(J.get('filtro'), [round(t * a.fps) for t in J['planos'][n].get('corta', [])], len(idx)) + ('hflip,' if J.get('espejo') else '') + f'scale={W1}:{H1}:flags=lanczos:out_color_matrix=bt709:out_range=tv' + revelado(J['planos'][n].get('revelado', J.get('revelado'))), '-movflags', '+faststart', '-f', 'mp4', medio], stdin=dib.stdout)
            dib.stdout.close()
            dib.stdin.write(txt.encode())
            dib.stdin.close()
            if cod.wait() or dib.wait():
                raise SystemExit(f'{n}: falló el dibujo o la codificación')
            os.replace(medio, mp4)
            json.dump(dict(fps=a.fps, cuadros=len(idx), puntos=puntos(K, idx, f.name)), open(os.path.join(a.salida, n + '.json'), 'w'), separators=(',', ':'))
        print(f'{mp4}: {len(idx)} cuadros en {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
