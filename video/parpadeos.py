"""
Busca parpadeos en un MP4: de 1 a 6 fotogramas que no se parecen ni al de antes ni al de después, cuando esos dos sí se parecen entre sí.
Es lo que no enseñan la hoja de contactos ni el check (en el corto 48, los soldados que cruzaban el primer plano en tres fotogramas).

  python3 video/parpadeos.py entrega.mp4 [ancho]      (unos 20 s para un corto; sale el segundo, cuántos fotogramas dura, cuánto salta y dónde)

La franja del subtítulo (y 1.170 a 1.350) no cuenta: ahí todo salta. Y no todo lo que saca está mal: un destello, un disparo o un rótulo que golpea también lo
hacen. Se mira cada uno, fotograma a fotograma:
  ffmpeg -ss 41.2 -i entrega.mp4 -vf "scale=216:-2,tile=10x1" -frames:v 1 tira.png
"""
import subprocess
import sys

import numpy as np

ANCHO = int(sys.argv[2]) if len(sys.argv) > 2 else 108
ALTO, BLOQUE = ANCHO * 16 // 9, 9

r = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', f'scale={ANCHO}:{ALTO}:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
F = np.frombuffer(r.stdout, np.uint8).reshape(-1, ALTO, ANCHO).astype(np.float32)
# Por bloques: un parpadeo en un rincón no se nota en la media de todo el cuadro.
h, w = ALTO // BLOQUE, ANCHO // BLOQUE
B = F[:, :h * BLOQUE, :w * BLOQUE].reshape(len(F), h, BLOQUE, w, BLOQUE).mean(axis=(2, 4))
peor = {}
for k in range(1, 7):
    antes, luego = B[:-k - 1], B[k + 1:]
    medio = B[1 + k // 2:][:len(antes)]
    vuelve, salta = np.abs(antes - luego), np.minimum(np.abs(medio - antes), np.abs(medio - luego))
    q = np.where(vuelve < 4, salta - vuelve * 1.5, 0)
    q[:, 13:15] = 0                                                  # el subtítulo
    q = q.reshape(len(antes), -1)
    nota = np.sort(q, axis=1)[:, -3:].mean(axis=1)
    for n in np.where(nota > 14)[0]:
        g = (n + 1) // 8
        if g not in peor or peor[g][2] < nota[n]:
            peor[g] = (n + 1, k, float(nota[n]), int(q[n].argmax()))
print(f'{len(F)} fotogramas, {len(peor)} posibles parpadeos')
for n, k, x, i in sorted(peor.values()):
    print(f'{n / 30:7.2f} s  {k} fotogramas  salta {x:5.1f}  en x {i % w * BLOQUE * 1080 // ANCHO}, y {i // w * BLOQUE * 1080 // ANCHO}')
