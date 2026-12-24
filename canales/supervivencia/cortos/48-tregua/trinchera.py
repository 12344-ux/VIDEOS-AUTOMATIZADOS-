"""
Los planos en 3D de la tierra de nadie (video/maqueta/trinchera.c), a recursos/trinchera.json. Los tiempos salen de la voz (recursos/voz.json ya generada):
si se rehace, se vuelven a mirar aquí. Los dibuja maqueta.sh.
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))


def k(t, c, d, az=0, el=0, fov=34, **m):
    return dict(t=t, c=c, d=d, az=az, el=el, fov=fov, **m)


PLANOS = {
    # «Ingleses y alemanes, a menos de cien metros unos de otros».
    'metros': dict(dur=3.7, camara=[k(0, [0, -38, 0], 132, -16, 40), k(3.7, [0, -38, 0], 118, -8, 44)], pistas=dict(hora=2, guardia=1)),
    # «Y en el lado alemán se encienden unas luces»: desde la trinchera inglesa.
    'luces': dict(dur=2.6, camara=[k(0, [4.7, 41, 1.5], 100, 0.6, 1.25, 20.5), k(2.6, [4.7, 41, 1.4], 98, 0, 1.15, 18.5)], pistas=dict(hora=0, guardia=2, luces=[[0, 0], [0.88, 0.02], [2.2, 0.36, 'lineal']])),
    # «…para que nadie saliera» (1915): el mismo encuadre, sin una sola luz, y los cañones en el horizonte.
    'oscuro': dict(dur=1.7, camara=[k(0, [4.7, 41, 1.5], 100, 0.6, 1.25, 20.5), k(1.7, [4.7, 41, 1.45], 99, 0.2, 1.2, 19.5)], pistas=dict(hora=0, guardia=2, luces=0, canones=1)),
    # «Los ingleses contestan. Y acaban cantando los dos… la misma canción».
    'lados': dict(dur=4.7, camara=[k(0, [0, -40, 0], 62, 20, 30), k(4.7, [0, -34, 0], 112, 6, 43)], pistas=dict(hora=0, guardia=1, luces=1, faroles=[[0, 0.1], [1.3, 1, 'lineal']])),
    # «Tú, la mitad del camino. Yo, la otra mitad».
    'mitad': dict(dur=4.9, camara=[k(0, [0, -36, 0], 112, 5, 44), k(4.9, [0, -34, 0], 104, -4, 47)], pistas=dict(hora=0, guardia=1, luces=1, faroles=1)),
    # «Sale otro. Y otro. Fueron unos cien mil».
    'salen': dict(dur=3.1, camara=[k(0, [0, 0, 0.9], 12, -12, 8, 30), k(1.30, [0.4, 0, 0.7], 15.5, -22, 10, 31), k(3.1, [6, 0, 0], 62, -78, 17, 36)], pistas=dict(hora=1, salen=[[0, 1.15], [1.50, 3.5, 'lineal'], [2.0, 40, 'entra'], [3.0, 420, 'lineal']])),
    # «Se saludan. Cada uno baja a su trinchera. Y el alemán dispara dos veces».
    'capitanes': dict(dur=5.7, camara=[k(0, [-0.75, -41, 1.75], 62, -2.7, 4.3, 5.0), k(2.6, [-0.5, -41, 1.8], 61, -2.2, 4.2, 5.0), k(5.7, [0.0, -41, 1.9], 57, -1.4, 4.0, 5.1)],
                      pistas=dict(hora=2, niebla=0.5, capitanes=1, saluda=[[0, 0], [0.12, 0], [0.42, 1], [1.15, 1], [1.4, 0]], inclina=[[0, 0], [0.55, 0], [0.85, 1], [1.05, 1], [1.3, 0]], baja=[[0, 0], [1.35, 0], [2.7, 1, 'lineal']], tiro=[[0, -1], [4.499, -1, 'fijo'], [4.50, 0, 'fijo'], [4.999, 0.499, 'lineal'], [5.0, 0, 'fijo'], [5.7, 0.7, 'lineal']])),
}
# Cuando el campo empieza a llenarse (1,5 s), qué se ve: a quien cae ahí se le ve llegar andando; los demás ya están, y los descubre la cámara al retroceder.
sys.path.insert(0, os.path.join(AQUI, '../../../../video/maqueta'))
from maqueta import camara  # noqa: E402
PLANOS['salen']['pistas'].update(zip(('kx', 'ky', 'kz', 'mx', 'my', 'mz', 'mf'), (round(float(v), 3) for v in camara(PLANOS['salen']['camara'], 46, 30)[45])))
json.dump(dict(motor='trinchera', puntos={}, planos=PLANOS), open(os.path.join(AQUI, 'recursos', 'trinchera.json'), 'w'), ensure_ascii=False, indent=1)
