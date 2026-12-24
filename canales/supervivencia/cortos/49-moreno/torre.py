"""
Los planos en 3D de la torre y el andamio (video/maqueta/torre.c), a recursos/torre.json. Los tiempos salen de la voz (recursos/voz.json ya generada): si se
rehace, se vuelven a mirar aquí. Los dibuja maqueta.sh.

La caída va en tiempo real: 144 m con el aire que la frena (velocidad límite de 50 m/s, una cuenta propia; sin aire serían 5,4 s) son 5,9 s. La misma fórmula
da el piso por el que va en la plantilla caida.html.

Todo va en espejo ("espejo" de maqueta.py): el cable que se suelta primero es el izquierdo, y en la maqueta quedaba a la derecha de la pantalla.
"""
import json
import math
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
G, VT, H = 9.81, 50.0, 144.0
CAE = VT / G * math.acosh(math.exp(G * H / VT ** 2))          # 5,93 s


def baja(t):
    return VT ** 2 / G * math.log(math.cosh(G * t / VT))


def k(t, c, d, az=0, el=0, fov=34, **m):
    return dict(t=t, c=c, d=d, az=az, el=el, fov=fov, **m)


def caida():
    """La cámara baja con el andamio: encima de él, un poco por detrás, mirando hacia el suelo."""
    N, cam, pz, vel = 40, [], [], []
    for i in range(N + 1):
        t = CAE * i / N
        z = 143.0 - baja(t) * (142.0 / 144.0)
        pz.append([round(t, 3), round(z, 3), 'lineal'])
        vel.append([round(t, 3), round(VT * math.tanh(G * t / VT), 2), 'lineal'])
        cam.append(k(round(t, 3), [1.2, 1.55, round(z - 0.9, 3)], 3.5, 238 - 6 * i / N, 64, 68))
    return cam, pz, vel


CAM, PZ, VEL = caida()
PLANOS = {
    # «Siete de diciembre»: la torre sobre la ciudad.
    'torre': dict(dur=1.4, camara=[k(0, [0, 0, 96], 235, 141, 3, 40), k(1.4, [0, 0, 98], 220, 144, 2.5, 40)], pistas=dict(alcides=0, edgar=0, bruma=0.6)),
    # «Se montan»: los dos, arriba del todo.
    'montan': dict(dur=0.95, camara=[k(0, [0, 0.8, 144.9], 17, 152, 17, 38), k(0.95, [0, 0.8, 144.9], 15.6, 155, 18, 38)], pistas=dict()),
    # «Y los cables están mal sujetos»: las grapas de la azotea.
    'cables': dict(dur=2.15, camara=[k(0, [0, 0.6, 146.3], 8.4, 196, 26, 40), k(2.15, [0, 0.6, 146.3], 7.6, 200, 25, 40)], pistas=dict(resbala=[[0, 0.02], [0.9, 0.05], [2.1, 0.75, 'entra']])),
    # «Se suelta el izquierdo»: el cable salta en la pausa, y luego lo dice la voz. La punta izquierda se descuelga; el corte llega antes de que caiga nadie.
    'suelta1': dict(dur=1.72, camara=[k(0, [0.2, 0.8, 144.7], 8.6, 170, 7, 42), k(1.72, [0.95, 0.8, 144.1], 7.4, 163, 12, 44)],
                    pistas=dict(sue1=[[0, -1], [0.059, -1, 'fijo'], [0.06, 0.0, 'fijo'], [1.72, 1.66, 'lineal']], alcides=[[0, 1], [0.10, 1], [0.36, 2]], edgar=[[0, 1], [0.13, 1], [0.50, 1.7]],   # se agachan los dos, y se agarran
                                ang=[[0, 0], [0.06, 0], [0.56, 24, 'entra'], [0.86, 18], [1.72, 44, 'entra']], px=[[0, 0], [0.06, 0], [1.72, 0.60, 'entra']], pz=[[0, 144], [0.06, 144], [0.56, 143.2, 'entra'], [1.72, 142.65]])),
    # «Y su hermano cae»: desde arriba, el andamio colgado de un solo cable; queda uno.
    'cuelga': dict(dur=1.10, camara=[k(0, [2.0, 0.9, 143.0], 7.4, 206, 58, 52), k(1.10, [2.0, 0.9, 142.6], 6.8, 200, 61, 52)],
                   pistas=dict(sue1=[[0, 1.7], [1.10, 2.8, 'lineal']], edgar=0, alcides=3, ang=[[0, 96], [0.40, 84], [0.80, 93], [1.10, 89]], px=2.14, pz=142.55)),
    # «Se suelta el otro»: igual, en la pausa.
    'suelta2': dict(dur=1.56, camara=[k(0, [2.14, 0.8, 146.0], 5.2, 152, 20, 48), k(1.56, [2.14, 0.8, 145.0], 5.0, 148, 28, 50)],
                    pistas=dict(sue1=2.7, sue2=[[0, -1], [0.059, -1, 'fijo'], [0.06, 0.0, 'fijo'], [1.56, 1.50, 'lineal']], edgar=0, alcides=3, ang=[[0, 90], [0.06, 90], [1.56, 70, 'entra']], px=2.14, pz=[[0, 142.55], [0.06, 142.55], [0.40, 141.98, 'entra'], [0.80, 139.86, 'lineal'], [1.20, 136.18, 'lineal'], [1.56, 131.6, 'lineal']])),
    # «Y baja con él. Cuenta conmigo»: el tiempo, parado; la cámara da la vuelta.
    'parado': dict(dur=2.3, camara=[k(0, [0.7, 1.1, 139.4], 8.0, 158, 14, 48), k(2.3, [1.0, 1.2, 139.2], 5.6, 214, 40, 56)], pistas=dict(sue1=2.9, sue2=0.55, edgar=0, alcides=2, ang=-30, px=0.35, py=1.20, pz=139.6)),
    # «Uno. Dos. Tres. Cuatro. Cinco»: en tiempo real.
    'caida': dict(dur=round(CAE, 3), camara=CAM, pistas=dict(sue1=[[0, 3.0], [CAE, 3.0 + CAE, 'lineal']], sue2=[[0, 0.6], [CAE, 0.6 + CAE, 'lineal']], edgar=0, alcides=2, ang=[[0, -30], [1.4, -41], [2.8, -34], [4.4, -42], [CAE, -38]], vuelta=[[0, 0], [2, 5], [4, -4], [CAE, 2]],
                                                             px=0.35, py=1.30, pz=PZ, vel=VEL)),
    # «Ciento cuarenta y cuatro metros. Contra un callejón»: desde el suelo, hacia arriba.
    'arriba': dict(dur=4.35, camara=[k(0, [2, 1.5, 6], 15, 97, -14, 62), k(0.9, [2, 1.5, 8], 15.5, 97, -17, 62), k(2.2, [2, 1.0, 26], 30, 97, -52, 62), k(4.35, [2, 0.9, 27], 31, 98, -54, 60)], pistas=dict(andamio=0, polvo=[[0, 1], [0.8, 1], [4.0, 0.45]])),
    # «Del tercer piso, muere la mitad. Del décimo, casi todos. Él cayó del cuarenta y siete».
    'pisos': dict(dur=5.6, camara=[k(0, [0, 0, 7.5], 62, 158, 5, 44), k(1.8, [0, 0, 8.3], 66, 157, 5, 44), k(2.5, [0, 0, 9.6], 76, 156, 6, 44), k(3.4, [0, 0, 11.0], 84, 155, 6, 44), k(4.35, [0, 0, 62], 262, 152, 7, 42), k(5.6, [0, 0, 62.5], 268, 151, 7, 42)], pistas=dict(andamio=0, vecinos=0)),
}
PUNTOS = dict(base=[0, 0, 0], **{f'v{i}': [-5, 0, 12 * i] for i in range(13)}, **{f'p{n}{l}': [x, 0, z] for n, z in ((3, 9.2), (10, 30.6), (47, 144.0)) for l, x in (('i', -21), ('d', 21))})   # i y d: a la izquierda y a la derecha de quien mira, ya en el espejo
json.dump(dict(motor='torre', espejo=True, puntos=PUNTOS, planos=PLANOS), open(os.path.join(AQUI, 'recursos', 'torre.json'), 'w'), ensure_ascii=False, indent=1)
print(f'la caída, {CAE:.2f} s; a {VT * math.tanh(G * CAE / VT):.0f} m/s al llegar')
