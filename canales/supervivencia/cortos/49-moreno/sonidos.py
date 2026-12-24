"""
Los efectos del corto 49, compuestos con sonidos reales de BigSoundBank (CC0) y un aire sintetizado aquí: el latigazo de cada cable al soltarse, el viento de la
caída (crece con la velocidad de verdad, la de torre.py), el choque del andamio en el callejón y el golpe de la pregunta.

  python3 audio/efectos.py bajar 2949 2951 1773 1776 1777 1778 1806 1807 -d salidas/supervivencia/cortos/49-moreno/sfx
  python3 canales/supervivencia/cortos/49-moreno/sonidos.py
"""
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from mezclar_efecto import SR, capa, escribe, filtra, golpe  # noqa: E402

S = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '49-moreno', 'sfx')
r = lambda n: os.path.join(S, n + '.wav')

# El cable: un latigazo, más grave que el de un látigo de cuero, con el tañido del acero y un golpe sordo. El segundo, distinto y algo más bajo.
for i, (lat, en, tono, bar) in enumerate((('2951', 0.235, 0.78, 0.92), ('2949', 0.185, 0.70, 0.80))):
    escribe(r(f'cable{i + 1}'), [capa(r(lat), en, 0.40, tono=tono, vol=0.9, fo=0.3, alto=160), capa(r('1773'), 0.03, 0.34, en=0.012, tono=bar, vol=0.62, fo=0.28, alto=240),
                                 golpe(0.0, 230, 92, 0.22, 0.6)], 0.62)

# El viento: ruido por bandas, cada vez más agudo y más fuerte (con el cuadrado de la velocidad). 5,94 s, los de la caída.
VT, G, H = 50.0, 9.81, 144.0
D = VT / G * math.acosh(math.exp(G * H / VT ** 2))
n = int(D * SR)
t = np.arange(n) / SR
v = np.tanh(G * t / VT) * VT
azar = np.random.default_rng(49)
y = np.zeros((n, 2))
for lo, hi, a, b in ((170, 420, 0.9, 0.35), (420, 1000, 0.55, 0.9), (1000, 2400, 0.12, 0.75), (2400, 5200, 0.0, 0.34)):   # la banda, y cuánto pesa parado y a 41 m/s
    x = np.stack([filtra(azar.standard_normal((n, 1)), lo, hi)[:, 0] for _ in (0, 1)], 1)
    x /= x.std()
    y += x * (a + (b - a) * (v / v[-1]) ** 1.3)[:, None]
baten = 1 + 0.22 * np.sin(2 * np.pi * np.cumsum(2.2 + 0.11 * v) / SR) + 0.10 * np.sin(2 * np.pi * np.cumsum(5.3 + 0.2 * v) / SR + 1)   # las ráfagas, que se aceleran
y *= (baten * (0.10 + 0.90 * (v / v[-1]) ** 2) * np.minimum(1, t / 0.4))[:, None]
y[-int(0.012 * SR):] *= np.linspace(1, 0, int(0.012 * SR))[:, None]
escribe(r('viento'), [(0.0, y)], D, pico=0.7)

# El choque: el estampido sordo, los hierros en tres golpes y los que siguen cayendo.
escribe(r('choque'), [capa(r('1807'), 0.0, 0.21, tono=0.66, vol=1.0, fo=0.14, alto=60), golpe(0.0, 165, 54, 0.6, 1.0), capa(r('1777'), 0.03, 0.9, tono=0.74, vol=0.95, fo=0.6, alto=110),
                      capa(r('1778'), 0.05, 1.1, en=0.07, tono=0.66, vol=0.7, fo=0.7, alto=130), capa(r('1776'), 0.03, 0.8, en=0.30, tono=0.95, vol=0.36, fo=0.6, alto=200),
                      capa(r('1776'), 0.03, 0.5, en=0.60, tono=1.12, vol=0.15, fo=0.4, alto=260), capa(r('1777'), 0.03, 0.5, en=0.86, tono=1.25, vol=0.08, fo=0.4, alto=260),
                      capa(r('1806'), 0.0, 0.69, en=0.02, tono=0.8, vol=0.55, fo=0.5, alto=70)], 1.6)

# La pregunta: un golpe sordo y corto.
escribe(r('pregunta'), [golpe(0.0, 190, 72, 0.5, 0.9), capa(r('1807'), 0.0, 0.2, tono=0.62, vol=0.5, fo=0.15, alto=80, bajo=1800)], 0.75)
