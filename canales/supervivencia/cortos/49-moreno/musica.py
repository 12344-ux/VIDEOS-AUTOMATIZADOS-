"""
La música del corto 49, compuesta y sintetizada aquí (comun/sintesis.py), sin MusicGen. Va cronometrada con la voz: cuerdas en tensión que callan cuando salta cada
cable, un acorde que sube con cada segundo de la caída, silencio en el golpe y, al llegar la Navidad, «Navidad, Navidad» («Jingle Bells», James Pierpont, 1857, de
dominio público) en una caja de música, en el respiro que deja la voz.

  python3 canales/supervivencia/cortos/49-moreno/musica.py        (escribe salidas/supervivencia/cortos/49-moreno/musica/lecho.wav; menos de un minuto)

Los tiempos son los del montaje (la voz empieza en 0,1). Si se rehace la voz, se mueven aquí.
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from sintesis import Estudio  # noqa: E402

E = Estudio(98.3, semilla=4749)
pua, cuerdas, canta = E.pua, E.cuerdas, E.canta

AC = dict(C=('G3', 'C4', 'E4', 'G4'), G=('G3', 'B3', 'D4', 'F4'), F=('A3', 'C4', 'F4', 'A4'), Am=('A3', 'C4', 'E4', 'A4'), Mi=('G#3', 'B3', 'E4', 'G#4'), Dm=('A3', 'D4', 'F4', 'A4'),
          Fm=('Ab3', 'C4', 'F4', 'Ab4'), Si=('B3', 'D4', 'F4', 'Ab4'), Em=('G3', 'B3', 'E4', 'G4'))
CABLE1, CABLE2 = 28.09, 30.78     # cuándo salta cada cable (montaje.py)
CAE, SUELO = 36.72, 42.66         # la caída y el golpe
NAVIDAD = 75.52                   # la caja de música, en la pausa de «Llega la Navidad»
PREGUNTA = 85.84                  # se destapa «¿Y yo qué hice?», en la pausa; la voz lo dice medio segundo después


def acordes(*lista, **k):
    for a, b, ac, v in lista:
        cuerdas(a, b, AC[ac], v, **k)


def arpegio(t0, t1, notas, cada, vol, octava=1):
    k, t = 0, t0
    while t < t1:
        pua(t, notas[k % len(notas)], vol * (1 if k % 4 == 0 else 0.72), 0.45 * math.sin(k * 1.7), octava)
        k, t = k + 1, t + cada


# El gancho: en menor y sin aire; en «Navidad», tres notas que conoce todo el mundo.
acordes((0.0, 2.3, 'Am', 1.1), (2.3, 3.7, 'Dm', 1.1), sube=0.10, baja=0.6)
acordes((3.8, 5.0, 'Mi', 1.15), (5.05, 7.0, 'C', 1.0), sube=0.4)
for k, dt in enumerate((0, 0.27, 0.54)):
    pua(5.90 + dt, 'E4', 0.55, 0.1, 1)
acordes((7.0, 8.3, 'Dm', 1.0), (8.3, 9.6, 'Mi', 1.05))
# Nueva York, una mañana de trabajo.
acordes((9.6, 12.3, 'C', 0.95), (12.3, 14.2, 'Am', 0.9), (14.2, 15.8, 'F', 0.9), (15.8, 17.1, 'G', 0.95), (17.1, 19.2, 'Am', 0.95), (19.2, 21.2, 'F', 0.95))
arpegio(9.7, 12.2, ('C4', 'E4', 'G4', 'E4'), 0.31, 0.26)
arpegio(12.18, 14.1, ('A3', 'C4', 'E4', 'C4'), 0.31, 0.24)
arpegio(14.04, 15.8, ('F3', 'A3', 'C4', 'A3'), 0.31, 0.24)
arpegio(15.9, 17.0, ('G3', 'B3', 'D4', 'G4'), 0.31, 0.24)
arpegio(17.14, 21.0, ('A3', 'E4', 'C4', 'E4'), 0.62, 0.22)
# El andamio, que había dado problemas: se acaban las notas y las cuerdas aprietan, hasta que salta el primer cable.
acordes((21.2, 23.2, 'Dm', 1.0), (23.2, 25.4, 'Mi', 1.05), (25.4, 26.3, 'Am', 1.1))
cuerdas(26.3, CABLE1 - 0.1, AC['Si'], 1.35, sube=1.5, baja=0.06, brillo=2300)
for k in range(9):
    pua(23.3 + 0.52 * k, 'E3', 0.20 + 0.02 * k, -0.2, 1)
cuerdas(CABLE1 + 0.36, 29.7, AC['Fm'], 1.15, sube=0.25, baja=0.3)
cuerdas(29.7, CABLE2 - 0.1, AC['Dm'], 1.15, sube=0.2, baja=0.06)
cuerdas(CABLE2 + 0.36, 32.3, AC['Fm'], 1.2, sube=0.25, baja=0.4)
cuerdas(32.3, 34.5, AC['Si'], 1.35, sube=1.6, baja=0.10, brillo=2400)
# El tiempo, parado: una nota muy alta y un reloj.
cuerdas(34.5, CAE - 0.05, ('E5', 'B5'), 0.42, sube=0.3, baja=0.15, brillo=4200)
for k in range(4):
    pua(34.62 + 0.52 * k, 'E5', 0.26, 0.5 * (-1) ** k, 1)
# La caída: un acorde por segundo, cada vez más arriba y más fuerte.
SUBE = [('A3', 'C4', 'E4'), ('Bb3', 'D4', 'F4'), ('C4', 'Eb4', 'G4'), ('D4', 'F4', 'A4'), ('E4', 'G4', 'Bb4'), ('F#4', 'A4', 'C5', 'Eb5')]
for k, notas in enumerate(SUBE):
    a = CAE + k * 0.99
    cuerdas(a, min(a + 1.0, SUELO - 0.04), notas, 0.70 + 0.16 * k, sube=0.08, baja=0.05, brillo=1500 + 380 * k)
    pua(a + 0.02, notas[0], 0.55 + 0.05 * k, 0.0, 0)
    pua(a + 0.02, notas[-1], 0.30 + 0.04 * k, 0.2, 1)
# El callejón, y el agua que todavía echa humo.
cuerdas(43.0, 44.1, ('A3', 'E4'), 0.5, sube=0.5)
acordes((43.7, 46.8, 'Am', 0.80), (46.8, 50.0, 'F', 0.85), (50.0, 52.0, 'Dm', 0.95), (52.0, 53.8, 'Am', 0.9), sube=1.0)
for dt, nota in ((47.2, 'C5'), (48.0, 'A4'), (48.8, 'F4'), (50.4, 'A4'), (51.4, 'F4'), (52.4, 'E4')):
    pua(dt, nota, 0.26, 0.2 * math.sin(dt), 1)
# «Respira»: se abre.
acordes((53.9, 56.3, 'C', 1.15), sube=0.9)
for dt, nota in ((54.05, 'G4'), (54.55, 'C5'), (55.05, 'E5'), (55.55, 'G5')):
    pua(dt, nota, 0.36, 0.2, 0)
# Los pisos: un paso y otro.
acordes((56.3, 58.1, 'Am', 0.9), (58.1, 59.8, 'F', 0.95), (59.8, 61.8, 'Mi', 1.1))
arpegio(56.4, 61.6, ('A3', 'E4', 'A3', 'C4'), 0.46, 0.24)
# Urgencias.
acordes((61.8, 63.9, 'Dm', 1.0), (63.9, 66.0, 'Am', 1.0), (66.0, 68.5, 'F', 1.05))
arpegio(61.9, 65.9, ('D4', 'F4', 'A4', 'F4'), 0.29, 0.22)
for k, nota in enumerate(('F4', 'A4', 'C5', 'F5', 'A5', 'C6')):      # las bolsas, que se van llenando
    pua(66.35 + 0.17 * k, nota, 0.30, -0.5 + 0.2 * k, 0)
# Dormido: una nana.
acordes((68.5, 70.3, 'C', 0.95), (70.3, 71.7, 'Am', 0.95), (71.7, 72.9, 'F', 0.95), (72.9, 74.5, 'C', 1.0), (74.5, 75.5, 'G', 1.05))
arpegio(68.7, 74.4, ('G4', 'E4', 'C4', 'E4', 'G4', 'C5'), 0.47, 0.25)
# «Llega la Navidad»: la caja de música. Dos compases en el respiro; los dos siguientes, más bajos, con la voz.
negra = 0.27
CORO = [[('E4', 1), ('E4', 1), ('E4', 2)], [('E4', 1), ('E4', 1), ('E4', 2)], [('E4', 1), ('G4', 1), ('C4', 1.5), ('D4', 0.5)], [('E4', 4)]]
b = NAVIDAD
for i, compas in enumerate(CORO):
    fuerza = 1.0 if i < 2 else 0.66
    for j, nota in enumerate(('C4', 'G4', 'E4', 'G4')):
        pua(b + j * negra, nota, 0.26 * fuerza, -0.35 + 0.2 * j, 1)
    for nota, d in compas:
        pua(b, nota, 0.72 * fuerza, 0.12, 1)
        pua(b, nota, 0.24 * fuerza, -0.2, 2)
        b += d * negra
cuerdas(75.4, 77.8, AC['C'], 0.95, sube=0.3)
cuerdas(77.8, 79.9, AC['C'], 0.95)
# «Eso no»: la caja se para en una nota que no toca.
pua(79.92, 'F4', 0.42, 0.1, 1)
pua(80.38, 'F#4', 0.40, 0.1, 1)
acordes((79.8, 82.2, 'F', 0.75), (82.2, 83.6, 'G', 0.85), (83.6, 84.7, 'Am', 0.9), sube=0.5)
cuerdas(84.7, PREGUNTA - 0.16, AC['Mi'], 1.15, sube=0.7, baja=0.06, brillo=1900)
# Y después de la pregunta, en mayor.
acordes((86.72, 88.85, 'C', 1.0), (88.85, 90.05, 'F', 1.05), (90.05, 91.25, 'G', 1.05), (91.25, 92.25, 'C', 1.05), sube=0.4)
arpegio(87.55, 89.95, ('C4', 'E4', 'G4', 'C5'), 0.31, 0.28)
canta(90, [('G3', 1.2), ('E3', 1.4)], 6, 0.3, 0.8)
canta(90, [('D4', 1.2), ('C4', 1.4)], 6, -0.3, 0.8)
# La pregunta final se queda abierta, y el bucle la contesta en menor.
acordes((92.25, 93.85, 'Dm', 0.95), (93.85, 96.45, 'Mi', 1.05), sube=0.35, baja=0.6)
for dt, nota in ((93.1, 'A4'), (93.47, 'F4'), (93.93, 'E4'), (94.3, 'G#4'), (94.67, 'B4'), (95.2, 'E5')):
    pua(dt, nota, 0.27, 0.15, 1)

E.escribe(os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '49-moreno', 'musica'),
          puerta=[(CABLE1 - 0.12, 1), (CABLE1 - 0.03, 0.05), (CABLE1 + 0.32, 0.05), (CABLE1 + 0.45, 1), (CABLE2 - 0.12, 1), (CABLE2 - 0.03, 0.05), (CABLE2 + 0.32, 0.05), (CABLE2 + 0.45, 1),
                  (SUELO - 0.05, 1), (SUELO, 0.05), (43.05, 0.05), (43.35, 0.6), (43.8, 1), (PREGUNTA - 0.20, 1), (PREGUNTA - 0.08, 0.12), (86.6, 0.12), (86.9, 1)])
