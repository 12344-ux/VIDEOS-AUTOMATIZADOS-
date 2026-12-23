"""
Los planos en 3D del lago (video/maqueta/lago.c), a recursos/lago.json. Los tiempos salen de la voz (recursos/voz.json ya generada): si se rehace, se
vuelven a mirar aquí. Los dibuja maqueta.sh.
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
N, NE = -1, 0


def k(t, c, d, az, el, fov=38, **m):
    return dict(t=t, c=c, d=d, az=az, el=el, fov=fov, **m)


LUZ = dict(gris=0.05, solaz=-52, solel=13, expo=1.18)   # las siete y veinticinco de la mañana, a 20 de noviembre: el sol, bajo y dorado
DIA = dict(gris=0.12, solaz=-52, solel=33, expo=1.42)   # a media mañana

PLANOS = {
    # «Y en medio del agua, siete hombres buscan petróleo»: del lago entero a los siete, en su plataforma.
    'siete': dict(dur=3.1, camara=[k(0, [4, 0, 12], 160, -34, 8), k(1.5, [10, -3, 7.5], 50, -20, 14), k(3.1, [11, -4, 6.6], 37, -13, 16)],
                  pistas=dict(hombres=1, viento=0.45)),
    # «Y la torre… empieza a inclinarse».
    'ladea': dict(dur=2.6, camara=[k(0, [9, 0, 11], 94, -16, 1.2), k(2.6, [12, 0, 10], 86, -12, 1.2)],
                  pistas=dict(ladea=[[0, 0], [0.95, 0.6], [2.6, 15, 'entra']], hunde=[[0.9, 0], [2.6, 1.6, 'entra']], hierve=[[0.9, 0], [2.6, 0.25]], viento=0.6)),
    # «Una torre de cuarenta y cinco metros… desaparece en tres metros de agua»: desde la orilla, sin cortar.
    'hunde': dict(dur=4.9, camara=[k(0, [6, 0, 9], 108, 0, 0.5), k(4.9, [6, 0, 7.5], 88, 0, 0.7)],
                  pistas=dict(ladea=[[0, 15], [2.3, 23, 'lineal'], [4.0, 54]], hunde=[[0, 2], [1.3, 4, 'lineal'], [2.35, 9, 'lineal'], [4.05, 62, 'entra']], hierve=[[0, 0.3], [1.6, 0.6], [2.6, 0.9], [3.7, 1.15], [4.9, 0.6]], viento=0.75)),
    # «Arriba, el lago ya es un remolino. Se traga once barcazas».
    'remolino': dict(dur=3.7, camara=[k(0, [0, -30, -4], 500, 18, 34), k(3.7, [0, -34, -8], 290, 4, 42)],
                     pistas=dict(DIA, torre=0, remo=1, turbia=1, viento=1, traga=[[0, 0], [3.7, 3.7, 'lineal']])),
    # «Dos días después el lago está lleno. Y las barcazas hundidas vuelven a salir, como corchos».
    'corchos': dict(dur=5.6, camara=[k(0, [0, -6, 0], 330, -14, 20), k(2.2, [0, -8, 0], 270, -8, 26), k(5.6, [0, -6, 0], 236, 4, 31)],
                    pistas=dict(DIA, torre=0, turbia=0.30, viento=0.8, corchos=[[0, -1], [2.0, -1, 'fijo'], [2.01, -0.3, 'fijo'], [5.6, 3.3, 'lineal']])),
}
for _p in PLANOS.values():
    _p['pistas'] = {**LUZ, **_p['pistas']}
json.dump(dict(motor='lago', datos='salidas/supervivencia/cortos/46-peigneur/lago', puntos={}, planos=PLANOS), open(os.path.join(AQUI, 'recursos', 'lago.json'), 'w'), ensure_ascii=False, indent=1)
