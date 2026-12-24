"""
La música del corto 48, compuesta y sintetizada aquí (numpy), sin MusicGen: «Noche de paz» (Stille Nacht, Franz Xaver Gruber, 1818, de dominio público) en una
caja de música, con cuerdas y un coro de hombres que tararea. Va cronometrada con la voz: la melodía entra en la pausa de «Noche de paz»; los ingleses contestan con
«Adeste fideles» (siglo XVIII) y los alemanes se les unen, como pasó: es la que cantaron los dos a la vez; vuelve «Noche de paz», se queda sin cuerda antes de los
tres disparos, termina en el saludo de los capitanes y suena en menor cuando vuelve la guerra.

  python3 canales/supervivencia/cortos/48-tregua/musica.py        (escribe salidas/supervivencia/cortos/48-tregua/musica/lecho.wav; unos 40 s)

Los tiempos son los del montaje (la voz empieza en 0,1). Si se rehace la voz, se mueven aquí: CANTAN, ADESTE, SIGUE, SALUDO, VUELVE y FINAL.
"""
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from sintesis import Estudio  # noqa: E402

E = Estudio(96.1, semilla=1914)
pua, cuerdas, canta = E.pua, E.cuerdas, E.canta


# ---- «Noche de paz»: 24 compases de 3 tiempos. (nota, tiempos) ----
def T(x):
    return [tuple(p.split(':')) for p in x.split()]


MELODIA = [T('G4:1.5 A4:.5 G4:1'), T('E4:3'), T('G4:1.5 A4:.5 G4:1'), T('E4:3'), T('D5:2 D5:1'), T('B4:3'), T('C5:2 C5:1'), T('G4:3'),
           T('A4:2 A4:1'), T('C5:1.5 B4:.5 A4:1'), T('G4:1.5 A4:.5 G4:1'), T('E4:3'), T('A4:2 A4:1'), T('C5:1.5 B4:.5 A4:1'), T('G4:1.5 A4:.5 G4:1'), T('E4:3'),
           T('D5:2 D5:1'), T('F5:1.5 D5:.5 B4:1'), T('C5:3'), T('E5:3'), T('C5:1.5 G4:.5 E4:1'), T('G4:1.5 F4:.5 D4:1'), T('C4:3'), T('C4:3')]
ACORDES = ['C', 'C', 'C', 'C', 'G', 'G', 'C', 'C', 'F', 'F', 'C', 'C', 'F', 'F', 'C', 'C', 'G', 'G', 'C', 'C', 'C', 'G', 'C', 'C']
ARP = dict(C=('C4', 'E4', 'G4'), G=('B3', 'F4', 'G4'), F=('C4', 'F4', 'A4'))
PAD = dict(C=('G3', 'C4', 'E4', 'G4'), G=('G3', 'B3', 'D4', 'F4'), F=('A3', 'C4', 'F4', 'A4'), Am=('A3', 'C4', 'E4', 'A4'), E=('G#3', 'B3', 'E4'), Dm=('A3', 'D4', 'F4'), Cm=('G3', 'C4', 'Eb4'), Fm=('Ab3', 'C4', 'F4'), Gm=('G3', 'Bb3', 'D4'))
NEGRA = 0.6
CANTAN = 24.96     # la melodía, en la pausa de «Noche de paz»
ADESTE = 28.37     # «Los ingleses contestan»: la primera nota, al alzar; dura 8 s
SIGUE = 36.50      # «Y un hombre sale»: vuelve «Noche de paz», por el compás 7
SALUDO = 67.72     # «Se saludan»: la última nota
VUELVE = 73.40     # «La guerra había vuelto»
FINAL = 90.80      # la pregunta


def compas(i, t, negra=NEGRA, caja=1.0, arpegio=0.32, octava=1):
    """El compás i de la canción, en la caja de música. Devuelve cuándo acaba."""
    b = t
    for nota, d in MELODIA[i]:
        pua(b, nota, 0.62 * caja, 0.12, octava)
        pua(b, nota, 0.20 * caja, -0.2, octava + 1)
        b += float(d) * negra
    if arpegio:
        for k, nota in enumerate(ARP[ACORDES[i]]):
            pua(t + k * negra, nota, arpegio * caja * (0.9 if k == 0 else 0.6), -0.35 + 0.25 * k, octava)
    return b


# El gancho: un acorde menor y, en «Nochebuena», las cuatro notas que conoce todo el mundo.
cuerdas(0.0, 2.1, PAD['Am'], 0.9, sube=0.12, baja=0.8)
cuerdas(2.1, 4.9, PAD['C'], 1.0, sube=0.5)
compas(0, 2.28, 0.52, 1.0, 0.25)
compas(1, 2.28 + 3 * 0.52, 0.52, 1.0, 0.25)
# El que sintió vergüenza, y Flandes: acordes largos, en menor.
for a, b, ac, v in ((4.9, 7.2, 'Dm', 1.0), (7.2, 9.05, 'E', 1.0), (9.05, 11.0, 'Am', 0.95), (11.0, 12.7, 'F', 0.95), (12.7, 14.6, 'Dm', 0.95), (14.6, 16.4, 'E', 0.95), (16.4, 18.3, 'Am', 0.8), (18.3, 20.6, 'F', 0.9), (20.6, 22.8, 'C', 1.0), (22.8, 24.96, 'G', 1.0)):
    cuerdas(a, b, PAD[ac], v)
for k, nota in enumerate(('A4', 'E4', 'C4', 'A4', 'F4', 'C4', 'A4', 'F4', 'D4', 'G#4', 'E4', 'B3', 'A4', 'E4', 'C4')):
    pua(9.1 + k * 0.62, nota, 0.20, -0.3 + 0.2 * (k % 3), 1)
# Las velas: una nota por cada arbolito que se enciende.
for k, nota in enumerate(('C5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6')):
    pua(19.05 + 0.145 * k, nota, 0.42 - 0.018 * k, -0.7 + 0.175 * k)
for k, nota in enumerate(('G5', 'E5', 'C5', 'G5', 'E5', 'C5', 'F5', 'D5', 'B4', 'G5', 'F5', 'D5')):
    pua(21.2 + k * 0.30, nota, 0.20, 0.3 * math.sin(k))

# La canción. Primero los alemanes, «Noche de paz»; los ingleses contestan con «Adeste fideles» y, desde el segundo compás, los dos.
frase = lambda a, b, baja=1: [(n[0] + str(int(n[1]) - baja), float(d) * NEGRA) for i in range(a, b) for n, d in MELODIA[i]]
canta(CANTAN, frase(0, 2), 7, 0.45, 1.30)
cuerdas(CANTAN - 0.1, ADESTE + 0.3, PAD['C'], 0.70)
compas(1, compas(0, CANTAN), NEGRA)
PULSO = 0.5
VENID = [('C4', 1), ('C4', 2), ('G3', 1), ('C4', 1), ('D4', 2), ('G3', 2), ('E4', 1), ('D4', 1), ('E4', 1), ('F4', 1), ('E4', 2), ('D4', 1)]
canta(ADESTE, [(n, d * PULSO) for n, d in VENID], 8, -0.45, 1.25)
canta(ADESTE + 5 * PULSO, [(n, d * PULSO) for n, d in VENID[4:]], 8, 0.45, 1.25)
b = ADESTE
for n, d in VENID:
    pua(b, n, 0.52, 0.1, 1)
    pua(b, n, 0.16, -0.2, 2)
    b += d * PULSO
for a, z, ac in ((0.8, 5, 'C'), (5, 9, 'G'), (9, 13, 'C'), (13, 15, 'C'), (15, 16.2, 'G')):
    cuerdas(ADESTE + a * PULSO, ADESTE + z * PULSO, PAD[ac], 1.05)
t = SIGUE
canta(SIGUE + 2 * 3 * NEGRA, frase(8, 12), 6, 0.4, 0.95)
canta(SIGUE + 2 * 3 * NEGRA, frase(8, 12), 6, -0.4, 0.95)
canta(SIGUE + 6 * 3 * NEGRA, frase(12, 16), 4, 0.4, 0.75)
canta(SIGUE + 6 * 3 * NEGRA, frase(12, 16), 4, -0.4, 0.75)
for i in range(6, 18):
    e = compas(i, t, NEGRA, 0.85)
    if i % 2 == 0:
        cuerdas(t - 0.1, t + 6 * NEGRA - 0.2, PAD[ACORDES[i]], 1.15 if 8 <= i < 12 else 0.95)
    t = e
# «El veintiséis…»: se le acaba la cuerda. Cada nota, más tarde y más floja.
pua(t + 0.02, 'C5', 0.50, 0.1, 1)
pua(t + 0.90, 'G4', 0.17, -0.2, 1)
pua(t + 1.95, 'E5', 0.34, 0.1, 1)
# Después de los tres disparos, sola y despacio, acaba en el saludo.
ne = (SALUDO - 62.75) / 6
b = compas(20, 62.75, ne, 0.80, 0.24)
b = compas(21, b, ne, 0.72, 0.22)
pua(SALUDO, 'C4', 0.60, 0.1, 1)
pua(SALUDO, 'C5', 0.30, -0.1, 1)
pua(SALUDO + 0.02, 'E4', 0.26, -0.3, 1)
cuerdas(62.6, 65.1, PAD['C'], 0.55)
cuerdas(65.1, 67.6, PAD['G'], 0.55)
cuerdas(67.6, 70.3, PAD['C'], 0.60, baja=0.9)
cuerdas(70.1, 71.9, PAD['Dm'], 0.55, sube=0.8, baja=0.1)      # «Y el alemán…»: se espera algo

# Vuelve la guerra: la misma melodía, en menor y sola, sobre cuerdas graves.
for a, b, ac, v in ((VUELVE, 75.0, 'Cm', 0.95), (75.0, 77.2, 'Fm', 1.0), (77.2, 79.3, 'Gm', 1.05), (79.65, 81.65, 'Cm', 0.9), (81.65, 83.85, 'Fm', 0.95), (83.85, 86.05, 'Cm', 0.95), (86.05, 88.05, 'Gm', 1.0)):
    cuerdas(a, b, PAD[ac], v)
b = 75.05
for nota, d in (('G4', 1.5), ('Ab4', .5), ('G4', 1), ('Eb4', 2.6), ('G4', 1.5), ('Ab4', .5), ('G4', 1), ('Eb4', 2.2)):
    if b < 79.0 or b > 80.2:
        pua(b, nota, 0.36, 0.1, 1)
    b += d * 0.60
for k, nota in enumerate(('C5', 'G4', 'Eb4', 'C5', 'Ab4', 'F4', 'C5', 'G4', 'Eb4', 'D5', 'Bb4')):
    pua(81.75 + k * 0.56, nota, 0.17, 0.25 * math.sin(k * 2), 1)
# La pregunta: vuelven las cuatro notas, y se quedan abiertas para el bucle.
cuerdas(89.5, 90.75, PAD['Cm'], 0.8, sube=0.05, baja=0.7)
cuerdas(FINAL, 94.15, PAD['F'], 0.8, sube=0.5, baja=1.2)
for dt, nota, v in ((0, 'G4', 0.55), (0.78, 'A4', 0.50), (1.04, 'G4', 0.50), (1.56, 'E4', 0.42)):
    pua(FINAL + 0.05 + dt, nota, v, 0.1, 1)
    pua(FINAL + 0.05 + dt, nota, v * 0.3, -0.2, 2)

# Casi en silencio en los disparos, en los cañones y antes del nombre.
E.escribe(os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '48-tregua', 'musica'),
          puerta=[(60.2, 1), (60.5, 0.14), (62.45, 0.14), (62.7, 1), (71.75, 1), (71.95, 0.12), (73.2, 0.12), (73.45, 1), (79.1, 1), (79.25, 0.2), (79.65, 0.2), (79.95, 1), (88.3, 1), (88.65, 0.14), (89.33, 0.14), (89.47, 1)])
