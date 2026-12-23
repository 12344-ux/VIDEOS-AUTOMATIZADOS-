"""
Los planos en 3D del corto 40 (video/maqueta/nucleo.c): escribe recursos/nucleo.json. Los tiempos salen de la voz: cada plano dura lo que su escena y sus golpes
(la tapa que cae, la cuña que sale, la naranja que llega) van en la palabra que los dice.

  python3 canales/supervivencia/cortos/40-slotin/nucleo.py
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
MESA = -13.4
SUELTO = dict(tapas=0, destor=0)          # la bola sola, sobre la mesa
DOS = dict(tapas=2, rumbo=8)              # las dos tapas y el destornillador


def cam(*claves):
    """Cada clave: segundo, a dónde mira, distancia, giro, altura y campo."""
    return [dict(t=t, c=c, d=d, az=az, el=el, fov=fov) for t, c, d, az, el, fov in claves]


PLANOS = dict(
    # «se le resbaló un destornillador»: sigue a la plancha de las manos. La punta se sale, la tapa cae y salta el destello.
    cierra=dict(dur=1.85, corta=[0.4], camara=cam((0, [3.0, 0, 2.2], 76, 28, 8.5, 26), (1.85, [2.2, 0, 1.7], 71, 24, 7.5, 26)), pistas=dict(
        DOS, ang=[[0, 10], [0.14, 10], [0.25, 5, 'entra'], [0.38, 0.25, 'entra']], dentro=[[0, 4.5], [0.12, 4.5], [0.24, 2.2, 'entra'], [0.34, -1.6, 'lineal'], [0.85, -3.5, 'lineal']],
        incl=[[0, 36.6], [0.12, 36.6], [0.24, 32.6], [0.40, 10], [0.60, -4], [0.85, 2.9]],
        baja=[[0, 0], [0.24, 0], [0.40, 1.0], [0.85, 13.1, 'entra'], [0.93, 12.4, 'sale'], [1.01, 13.1, 'entra']],   # acaba apoyado en la mesa, con un rebote
        flash=[[0, 0], [0.37, 0], [0.40, 1.0, 'lineal'], [0.65, 0.8], [1.85, 0.22, 'sale']])),
    bola=dict(dur=1.95, camara=cam((0, [0, 0, -12.2], 50, -18, 11, 26), (1.95, [0, 0, -11.8], 43, -8, 12, 26)), pistas=dict(SUELTO)),
    # La naranja entra rodando y se para al lado, en «naranja».
    naranja=dict(dur=3.0, camara=cam((0, [0.6, 0, -11.9], 46, -8, 12, 26), (1.3, [1.6, 0, -11.9], 48, -4, 12, 26), (3.0, [4.9, 0, -12.4], 58, 8, 13, 26)), pistas=dict(
        SUELTO, naranja=1, rueda=[[0, 34], [1.0, 34], [2.15, 0, 'sale']])),
    tibia=dict(dur=1.25, camara=cam((0, [0, 0, -10.2], 27, 12, 10, 26), (1.25, [0, 0, -10.0], 23, 18, 9, 26)), pistas=dict(SUELTO, frente=0.35)),
    tapa=dict(dur=3.5, camara=cam((0, [0, 0, -6.4], 84, -26, 13, 26), (3.5, [0, 0, -7.6], 76, -8, 9, 26)), pistas=dict(
        tapas=2, destor=0, cunas=3, ang=0, sube=[[0, 21], [2.15, 2.9, 'suave'], [2.3, 2.54, 'entra']])),
    cunas=dict(dur=3.05, camara=cam((0, [2.0, 0, -4.4], 60, 4, 8, 26), (1.8, [2.8, 0, -4.2], 53, 14, 7, 26), (3.05, [4.2, 0, -4.0], 52, 18, 7, 26)), pistas=dict(
        tapas=2, destor=0, cunas=3, ang=0, sube=2.54, cunax=[[0, 0], [2.02, 0], [2.55, 17, 'entra']])),
    destor=dict(dur=1.7, camara=cam((0, [6.4, 0, -4.2], 62, 20, 8, 26), (1.7, [5.4, 0, -4.0], 56, 26, 8, 26)), pistas=dict(DOS, incl=36.6, dentro=[[0, -20], [0.42, 4.5, 'sale']])),
    # Al girar la hoja, la rendija se cierra.
    gira=dict(dur=2.25, camara=cam((0, [8.6, 0, 0.6], 34, 26, 9, 26), (2.25, [9.4, 0, 0.5], 27, 33, 7, 26)), pistas=dict(
        DOS, gira=[[0, 0], [0.35, 0], [1.75, 78]], ang=[[0, 10], [0.35, 10], [1.75, 6.5]], abre=0.35)),
    # La hoja tiembla y se sale; la tapa se cierra 0,4 s después de «resbala», cuando la voz calla.
    resbala=dict(dur=2.3, corta=[1.267], camara=cam((0, [5.6, 0, -2.6], 50, 27, 6, 26), (2.3, [3.6, 0, -2.6], 58, 22, 6, 26)), pistas=dict(
        DOS, ang=[[0, 6.5], [0.98, 6.5], [1.11, 4, 'entra'], [1.24, 0.25, 'entra']], dentro=[[0, 4.5], [0.97, 4.5], [1.10, 2.0, 'entra'], [1.20, -1.6, 'lineal'], [1.71, -3.5, 'lineal']],
        incl=[[0, 24.3], [0.97, 24.3], [1.10, 28], [1.26, 8], [1.46, -4], [1.71, 2.9]],
        baja=[[0, 0], [1.10, 0], [1.26, 1.0], [1.71, 13.1, 'entra'], [1.79, 12.4, 'sale'], [1.87, 13.1, 'entra']],
        gira=[[0, 78], [0.30, 71], [0.52, 80], [0.74, 70], [0.96, 84]], flash=[[0, 0], [1.235, 0], [1.26, 1.0, 'lineal'], [1.52, 0.95], [2.3, 0.5, 'sale']])),
    tira=dict(dur=2.45, corta=[0.3, 0.5, 0.667], camara=cam((0, [0, 0, -5.4], 72, 10, 8, 26), (2.45, [-0.6, 0, -6.6], 78, 2, 9, 26)), pistas=dict(
        tapas=2, destor=0, ang=0.25, vuelca=[[0, 0], [0.24, 0], [0.55, 52, 'entra'], [1.05, 185, 'lineal']], lado=[[0, 0], [0.30, 0], [1.05, -62, 'entra']],
        sube=[[0, 0], [0.26, 0], [0.62, 9, 'sale'], [1.15, -8, 'entra']], flash=[[0, 0.62], [0.30, 0.6], [0.5, 0, 'sale'], [2.45, 0]])),
    # Abierta, con el destornillador ya sobre la mesa.
    quieta=dict(dur=1.85, camara=cam((0, [2.0, 0, -4.0], 84, 6, 17, 26), (1.85, [1.6, 0, -4.4], 78, 9, 16, 26)), pistas=dict(tapas=1, dentro=-3.5, rumbo=58, baja=13.1, incl=2.9, gira=20)),
    misma=dict(dur=2.85, camara=cam((0, [0, 0, -12.4], 52, 22, 9, 26), (2.85, [0, 0, -11.9], 41, 10, 11, 26)), pistas=dict(SUELTO, frente=0, luz=0.8)),
)


def main():
    for p in PLANOS.values():
        p['pistas'].setdefault('spp', 16)
    d = dict(_nota='Los planos en 3D del corto 40 (nucleo.py; video/maqueta/nucleo.c).', motor='nucleo',
             filtro='format=yuv444p,atadenoise=0a=0.08:0b=0.24:1a=0.08:1b=0.24:2a=0.08:2b=0.24:s=9:a=s',   # el grano de los metales, que hierve de un cuadro a otro
             datos='salidas/supervivencia/cortos/40-slotin/video/datos', puntos=dict(bi=[-4.45, 0, MESA + 4.45], bd=[4.45, 0, MESA + 4.45], cuna=[7.12, -5.98, 1.27]), planos=PLANOS)
    json.dump(d, open(os.path.join(AQUI, 'recursos', 'nucleo.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(PLANOS), 'planos,', round(sum(p['dur'] for p in PLANOS.values()), 1), 's')


if __name__ == '__main__':
    main()
