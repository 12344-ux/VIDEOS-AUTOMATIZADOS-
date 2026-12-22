"""
Lecho de música para un tramo largo: repite una pieza corta (MusicGen da 30 s) con fundidos cruzados
de potencia constante hasta la duración pedida, con entrada y salida suaves, y la deja a un volumen
estándar (loudnorm de ffmpeg). Se le quita el último segundo y medio a la pieza, que MusicGen suele
cortar en seco.

  python3 audio/lecho.py pieza.wav 62.4 -o lecho.wav [--cruce 3] [--lufs -16] [--comprimir 3 [--umbral -38]] [--inicio 4.5]

--inicio S: segundos que se quitan del principio de la pieza, si arranca muy baja (si no, ese hueco se repite en cada
vuelta del lecho: la pieza 2 del Apolo 13 empezaba a −31 dB y seguía a −20).

--comprimir R: una compresión suave (umbral −26 dBFS, R:1) antes de normalizar, para una pieza de piano con valles muy
hondos: bajo la voz, sus valles dejaban huecos casi en silencio en las pausas (corto 8 de supervivencia).
--umbral DB: desde dónde comprime (−26 dBFS), más bajo si la pieza entera suena baja: el piano del corto 25 de supervivencia tenía
17 dB entre sus frases y sus colas; con 3:1 desde −26 se quedaban en 11, y con 4:1 desde −38, en 5.
"""
import argparse
import os
import subprocess
import tempfile
import wave

import numpy as np


def leer(ruta):
    with wave.open(ruta) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
    return x.reshape(-1, ch), sr


def main():
    p = argparse.ArgumentParser(description='Lecho de música a una duración dada.')
    p.add_argument('pieza')
    p.add_argument('duracion', type=float)
    p.add_argument('-o', '--salida', required=True)
    p.add_argument('--cruce', type=float, default=3.0, help='segundos de fundido cruzado entre repeticiones')
    p.add_argument('--recorte', type=float, default=1.5, help='segundos que se quitan del final de la pieza')
    p.add_argument('--inicio', type=float, default=0.0, help='segundos que se quitan del principio de la pieza')
    p.add_argument('--entrada', type=float, default=1.0)
    p.add_argument('--salida-fundido', type=float, default=2.0, dest='fin')
    p.add_argument('--lufs', type=float, default=-16.0)
    p.add_argument('--comprimir', type=float, default=0, help='relación de una compresión suave (0: ninguna)')
    p.add_argument('--umbral', type=float, default=-26.0, help='umbral de esa compresión, en dBFS')
    a = p.parse_args()

    x, sr = leer(a.pieza)
    x = x[int(a.inicio * sr):len(x) - int(a.recorte * sr)]
    n, c = int(a.duracion * sr), int(a.cruce * sr)
    t = np.linspace(0, np.pi / 2, c)[:, None]
    sube, baja = np.sin(t), np.cos(t)
    y = x.copy()
    while len(y) < n:
        y = np.concatenate([y[:-c], y[-c:] * baja + x[:c] * sube, x[c:]])
    y = y[:n]
    e, f = int(a.entrada * sr), int(a.fin * sr)
    y[:e] *= np.linspace(0, 1, e)[:, None]
    y[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    with tempfile.TemporaryDirectory() as d:
        crudo = os.path.join(d, 'crudo.wav')
        with wave.open(crudo, 'wb') as w:
            w.setnchannels(y.shape[1])
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
        filtro = f'loudnorm=I={a.lufs}:TP=-2:LRA=11'
        if a.comprimir > 1:
            filtro = f'acompressor=threshold={10 ** (a.umbral / 20):.4f}:ratio={a.comprimir:g}:attack=20:release=400:knee=4,' + filtro
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', crudo, '-af', filtro,
                        '-ar', str(sr), a.salida], check=True)
    print(f'{a.salida}  {a.duracion:.1f} s desde {len(x) / sr:.1f} s de pieza')


if __name__ == '__main__':
    main()
