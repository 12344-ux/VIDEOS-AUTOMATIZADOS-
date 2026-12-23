"""
Los planos en 3D de la mina en corte (video/maqueta/mina.c), a recursos/mina.json. Los tiempos salen de la voz (recursos/voz.json ya generada): si se
rehace, se vuelven a mirar aquí. Los dibuja maqueta.sh.
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))


def k(t, c, d, az=0, el=0, fov=30, **m):
    return dict(t=t, c=c, d=d, az=az, el=el, fov=fov, **m)


APAGA = (0.86, 1.30, 1.74)   # cuándo se apagan las luces en el plano «luces»: en la pausa que hace la voz detrás de «Tres veces»

PLANOS = {
    # «Unas cincuenta personas. A cuatrocientos metros bajo tierra»: la gente y, sin cortar, 400 metros hacia arriba, hasta el lago.
    'sube': dict(dur=4.2, camara=[k(0, [0, 6, -397], 30, 3, 8), k(1.7, [0, 6, -396], 36, 0, 7), k(2.2, [0, 2, -376], 58, 0, 2), k(3.55, [0, 0, -22], 74, 0, 0), k(4.2, [0, 0, 5], 100, 0, 1.5)],
                 pistas=dict(gente1=50, luces2=0.1, roca=[[0, 0.42], [2.6, 0.5], [3.5, 1]])),
    # «Debajo hay una mina de sal»: todo a escala, y se baja a la galería. «Túneles tan altos como un edificio de ocho pisos».
    'escala': dict(dur=5.2, camara=[k(0, [8, 0, -335], 1080), k(1.25, [8, 0, -336], 1040), k(2.3, [0, 6, -393], 66, 0, 3), k(5.2, [0, 6, -393], 59, 2, 3)],
                   pistas=dict(gente1=7, luces2=0.6, roca=[[0, 0.75], [1.3, 0.7], [2.3, 0.42]], pisos=[[0, 0], [2.35, 0, 'fijo'], [4.5, 8, 'lineal']])),
    # «La broca se atasca».
    'broca': dict(dur=1.5, camara=[k(0, [0.15, 0, -374.6], 8.0, 0, 0), k(1.5, [0.12, 0, -374.45], 6.4, 0, 0)],
                  pistas=dict(vueltas=[[0, 0], [0.62, 1.9, 'lineal'], [0.66, 1.93], [1.5, 1.94]], tiembla=[[0, 0], [0.62, 0, 'fijo'], [0.63, 0.03, 'fijo'], [1.3, 0.004]], ancho=0.36, luces=0.9, roca=0.55)),
    # Las luces, tres veces.
    'luces': dict(dur=4.0, camara=[k(0, [0, 6, -395], 38, -3, 7), k(4.0, [0, 6, -395.5], 33, 2, 7)], pistas=dict(gente1=50, luces2=0.1, roca=0.42,
                              luces=[[0, 1], *[v for q in APAGA for v in ([q, 0, 'fijo'], [q + 0.21, 0, 'fijo'], [q + 0.27, 1, 'lineal'])]])),
    # «Pero en lo más hondo hay gente que no ve la señal. Un capataz… se mete más adentro, a buscarlos».
    'hondo': dict(dur=2.7, camara=[k(0, [-50, 6, -390], 74, 0, 4), k(1.1, [-80, 6, -440], 66, 0, 4), k(2.7, [-91, 6, -453], 30, 0, 5)], pistas=dict(gente1=0, gente2=6, luces=0.9, luces2=0.10, roca=0.34)),
    'busca': dict(dur=3.0, camara=[k(0, [-66, 6, -452], 42, 0, 6), k(3.0, [-83, 6, -453], 34, 0, 6)], pistas=dict(gente2=6, luces2=0.10, luces=0.4, roca=0.30, coche=[[0, -49], [2.1, -76, 'lineal'], [3.0, -80.5, 'sale']], miran=[[0, 0], [1.5, 0], [2.1, 1]])),
    # «En tres horas…»: el lago se vacía por el agujero y la mina se llena («no queda lago» es la plancha «vacio»).
    'vacia': dict(dur=1.5, camara=[k(0, [8, 0, -236], 1040), k(1.5, [8, 0, -240], 985)],
                  pistas=dict(torre=0, chorro=1, ancho=[[0, 8], [1.4, 27]], crater=[[0, 0.3], [1.3, 1]], nivel=[[0, 0], [0.75, -3.4], [1.35, -62]], llena=[[0, -452], [1.35, -374, 'lineal']], roca=0.75, luces=[[0, 0.8], [0.6, 0.4], [0.9, 0]], luces2=0)),
}
json.dump(dict(motor='mina', puntos={}, planos=PLANOS), open(os.path.join(AQUI, 'recursos', 'mina.json'), 'w'), ensure_ascii=False, indent=1)
