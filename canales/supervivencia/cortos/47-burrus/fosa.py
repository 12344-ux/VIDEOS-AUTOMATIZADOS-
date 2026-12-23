"""
Los planos en 3D de la fosa (video/maqueta/fosa.c), a recursos/fosa.json. Los tiempos salen de la voz (recursos/voz.json ya generada): si se rehace, se
vuelven a mirar aquí. Los dibuja maqueta.sh.
"""
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))


def k(t, c, d, az=0, el=0, fov=34, **m):
    return dict(t=t, c=c, d=d, az=az, el=el, fov=fov, **m)


PLANOS = {
    # «Con más de seis toneladas encima. Y no volvió a salir»: del cemento a la caja, con él dentro; y se apaga su luz.
    'peso': dict(dur=3.6, camara=[k(0, [0, -0.3, -1.25], 4.5, 6, 7), k(2.0, [0, -0.3, -2.02], 4.8, -3, 3), k(3.6, [0, -0.3, -2.06], 4.5, -5, 3)], pistas=dict(corte=1, tierra=0.95, cemento=0.92, vela=[[0, 1], [2.55, 1], [3.15, 0]])),
    # «Y lo bajan a dos metros».
    'baja': dict(dur=1.7, camara=[k(0, [0, 0, -0.95], 6.2, -24, 22), k(1.7, [0, 0, -1.75], 5.6, -16, 23)], pistas=dict(cuerdas=1, corte=1, caja=[[0, 2.35], [1.45, 0, 'suave'], [1.7, 0]], gente=2, pose=1)),
    # «Empiezan a echar la tierra»: desde dentro.
    'dentro': dict(dur=2.1, camara=[k(0, [-0.34, 0, 0], 1.86, 0, -89.9, 74, giro=90), k(2.1, [-0.30, 0, 0], 1.86, 0, -89.9, 70, giro=92)], pistas=dict(hombre=0, gente=5, cae=[[0, 0.35], [0.5, 1]], tapa=[[0, 0.08], [0.9, 0.34, 'lineal'], [1.7, 0.50, 'lineal'], [2.1, 0.68, 'lineal']], luz=1.2)),
    # «Y pide que lo entierren otra vez»: desde dentro, y esta vez se tapa entera.
    'otra': dict(dur=2.2, camara=[k(0, [-0.30, 0, 0], 1.86, 0, -89.9, 72, giro=92), k(2.2, [-0.36, 0, 0], 1.80, 0, -89.9, 66, giro=89)], pistas=dict(hombre=0, gente=5, cae=1, tapa=[[0, 0.26], [0.7, 0.42, 'lineal'], [1.4, 0.60, 'lineal'], [2.0, 0.84, 'lineal']], luz=1.2)),
    # «Un metro de tierra. Y encima, un metro de cemento fresco».
    'capas': dict(dur=3.4, camara=[k(0, [0, -0.3, -2.02], 4.9, 5, 5), k(3.4, [0, -0.3, -1.98], 4.6, -5, 5)],
                  pistas=dict(corte=1, tierra=[[0, 0.30], [1.05, 0.95, 'lineal']], cae=[[0, 1], [1.0, 1], [1.15, 0]], vierte=[[0, 0], [1.1, 0, 'fijo'], [1.35, 1], [2.75, 1], [2.95, 0]], canal=[[0, 0], [0.70, 0], [1.10, 1], [2.95, 1], [3.35, 0]], cemento=[[0, 0], [1.3, 0, 'fijo'], [2.85, 0.92, 'lineal']])),
    # «Y de golpe… el suelo se hunde».
    'cae': dict(dur=3.2, camara=[k(0, [0, -0.45, -0.2], 6.4, 12, 41), k(1.0, [0, -0.45, -0.2], 6.0, 9, 41), k(3.2, [0, -0.40, -0.35], 4.8, 2, 43)],
                pistas=dict(hombre=0, tierra=0.95, cemento=0.92, gente=6, pose=[[0, 1], [0.98, 1, 'fijo'], [1.0, 2, 'fijo']], hunde=[[0, 0], [1.0, 0, 'fijo'], [1.16, 0.62, 'entra'], [1.26, 0.57], [1.40, 0.61]], polvo=[[0, -1], [0.999, -1, 'fijo'], [1.0, 0, 'fijo'], [3.2, 2.2, 'lineal']])),
    # «Se subió encima. Y saltó».
    'salta': dict(dur=2.4, camara=[k(0, [-0.70, 0, 0.42], 5.8, -14, 7), k(2.4, [-0.62, 0, 0.50], 5.3, -6, 5)],
                  pistas=dict(lugar=1, hombre=0, sube=[[0, 0.02], [0.75, 1]], dobla=[[0, 0], [0.95, 0], [1.18, 0.75], [1.32, 0, 'entra'], [1.72, 0.1], [1.84, 0.8, 'sale'], [2.2, 0.05]], salto=[[0, 0], [1.28, 0, 'fijo'], [1.53, 0.42, 'sale'], [1.78, 0, 'entra']], cede=[[0, 0], [1.76, 0, 'fijo'], [1.84, 1], [2.0, 0.15], [2.2, 0.3]])),
    # «Probó el peso de un hombre. Esa noche le echaron el de ochenta».
    'ochenta': dict(dur=3.7, camara=[k(0, [-0.62, 0, 0.35], 6.2, -22, 5), k(1.35, [-0.62, 0, 0.40], 6.0, -25, 5), k(3.0, [-1.6, 0, 3.3], 20.5, -32, 5), k(3.7, [-1.6, 0, 3.4], 19.8, -35, 5)],
                    pistas=dict(lugar=2, hombre=0, uno=1, filas=[[0, 0], [1.40, 0, 'fijo'], [2.95, 8, 'lineal']], cede=[[0, 0.2], [1.4, 0.2], [2.95, 1.6]])),
}
json.dump(dict(motor='fosa', puntos={}, planos=PLANOS), open(os.path.join(AQUI, 'recursos', 'fosa.json'), 'w'), ensure_ascii=False, indent=1)
