"""
Los planos en 3D del corto 41 (video/maqueta/avion.c, un Boeing 737-200 a escala): escribe recursos/avion.json. Los tiempos salen de la voz: cada plano dura lo que
su escena, y el techo se arranca y las ruedas tocan en los silencios que hay antes de «se va» y de «toca tierra» (recursos/voz.json, «respiro»).

  python3 canales/supervivencia/cortos/41-aloha/avion.py
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))


def cam(*claves):
    """Cada clave: segundo, a dónde mira, distancia, giro, altura, campo y, si se quiere, la inclinación de la cámara."""
    return [dict(t=k[0], c=k[1], d=k[2], az=k[3], el=k[4], fov=k[5], giro=k[6] if len(k) > 6 else 0) for k in claves]


def pasa(v, t):
    """El suelo o las nubes, que pasan a v metros por segundo."""
    return [[0, 0], [t, v * t, 'lineal']]


PLANOS = dict(
    # «…del avión. A siete mil metros de altura»: de la gente, al avión entero sin techo sobre las nubes.
    saca=dict(dur=2.9, camara=cam((0, [5.6, 0.2, 0.7], 9.5, 214, 30, 40, -4), (0.9, [5.2, 0.2, 0.5], 14, 206, 28, 40, -3), (2.9, [0.4, 0, 0.6], 52, 158, 21, 36, 3)), pistas=dict(
        abierto=1, dx=[[0, 900], [2.9, 1420, 'lineal']], dy=300, balanceo=[[0, -2], [2.9, 3]], asusta=0.75)),
    viejo=dict(dur=4.45, camara=cam((0, [2.0, 0, 0.4], 46, 118, 3, 34, 2), (4.45, [1.4, 0, 0.6], 40, 152, 8, 34, -2)), pistas=dict(
        abierto=0, dx=[[0, 5200], [4.45, 5900, 'lineal']], dy=2400, nubes=0.36, solaz=20, solel=34, balanceo=[[0, 2], [4.45, -1]])),
    # El golpe, en el silencio que hay entre «Y el techo…» y «se va»: hasta entonces, el avión entero y de cerca.
    arranca=dict(dur=2.6, camara=cam((0, [3.6, 0.6, 0.7], 19, 134, 10, 40), (0.95, [3.4, 0.6, 0.7], 16.5, 138, 11, 40), (1.4, [1.8, 0.2, 1.5], 23, 143, 15, 42), (2.6, [1.6, 0.2, 1.6], 26, 149, 18, 42)), pistas=dict(
        abierto=[[0, 0], [1.00, 0], [1.02, 1, 'fijo']], vuela=[[0, 0], [1.02, 0.001, 'fijo'], [2.6, 1.12, 'lineal']], dx=[[0, 8100], [2.6, 8640, 'lineal']], dy=-900, nubes=0.45, cabeceo=[[0, 0], [1.02, 0], [1.3, -2.2, 'sale'], [2.6, -0.6]], balanceo=[[0, 0], [1.02, 0], [1.4, 5, 'sale'], [2.6, 1]], asusta=[[0, 0], [1.1, 0], [1.5, 1]])),
    hueco=dict(dur=2.8, camara=cam((0, [4.3, 0, 0.35], 23, 170, 7, 40), (2.8, [4.5, 0, 0.35], 17.5, 176, 10, 40)), pistas=dict(abierto=1, dx=[[0, 11000], [2.8, 11500, 'lineal']], dy=1500, nubes=0.5, asusta=1)),
    dobla=dict(dur=2.85, camara=cam((0, [4.4, 0, 0.2], 27, 176, 4, 38), (2.85, [5.2, 0, 0.0], 21, 182, 5, 38)), pistas=dict(
        abierto=1, dobla=[[0, 0.3], [1.5, 0.6], [2.05, 6.5, 'suave'], [2.4, 4.6], [2.85, 6.0]], dx=[[0, 14000], [2.85, 14450, 'lineal']], dy=-2500, nubes=0.55, solaz=15, solel=30, asusta=1, cabeceo=-2)),
    gente=dict(dur=2.05, camara=cam((0, [5.6, 0.3, 0.45], 10.5, 222, 24, 38), (2.05, [5.2, 0.3, 0.4], 9.0, 208, 29, 38)), pistas=dict(abierto=1, dx=[[0, 17000], [2.05, 17400, 'lineal']], dy=700, nubes=0.4, asusta=0.9)),
    # Las ruedas tocan (0,42 s de la escena) en el silencio de «Trece minutos después…», antes de que la voz lo diga.
    aterriza=dict(dur=2.2, camara=cam((0, [3.4, 0, 1.0], 31, 132, 2.6, 40), (2.2, [3.2, 0, 0.9], 25, 141, 2.2, 40)), pistas=dict(
        abierto=1, pista=1, tren=1, alto=6, nubes=0, cabeceo=[[0, 3.4], [0.45, 3.0], [2.2, 1.5]], alza=[[0, 0.75], [0.42, 0, 'lineal'], [2.2, 0]], humo=[[0, 0], [0.42, 0.001, 'fijo'], [2.2, 1.78, 'lineal']], avanza=[[0, 300], [2.2, 441, 'lineal']], solaz=20, solel=38, asusta=1)),
)


def main():
    d = dict(_nota='Los planos en 3D del corto 41 (avion.py; video/maqueta/avion.c): el Boeing 737-200 del vuelo 243, a escala.', motor='avion',
             datos='salidas/supervivencia/cortos/41-aloha/video/datos', puntos={}, planos=PLANOS)
    json.dump(d, open(os.path.join(AQUI, 'recursos', 'avion.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(PLANOS), 'planos,', round(sum(p['dur'] for p in PLANOS.values()), 1), 's')


if __name__ == '__main__':
    main()
