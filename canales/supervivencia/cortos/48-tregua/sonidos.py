"""
Los efectos del corto 48, compuestos con sonidos reales de BigSoundBank (CC0): los tres disparos al aire del capitán inglés, los dos del alemán (más lejos), los
cañones de la Navidad de 1915 y el golpe del nombre.

  python3 audio/efectos.py bajar 2853 2854 1806 1807 -d salidas/supervivencia/cortos/48-tregua/sfx
  python3 canales/supervivencia/cortos/48-tregua/sonidos.py
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from mezclar_efecto import capa, escribe, golpe  # noqa: E402

S = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '48-tregua', 'sfx')
r = lambda n: os.path.join(S, n + '.wav')

# Un revólver al aire, en campo abierto: el chasquido seco, algo más agudo que el del fusil, y el eco del bosque. Los tres, distintos.
for i, (n, tono) in enumerate((('2853', 1.16), ('2854', 1.10), ('2853', 1.05))):
    eco = [capa(r(n), 0.0, 0.62, en=en, tono=tono * 0.94, vol=v, fi=0.01, fo=0.4, alto=170, bajo=bajo) for en, v, bajo in ((0.17, 0.26, 1500), (0.33, 0.17, 1000), (0.52, 0.10, 800))]
    escribe(r(f'tiro{i + 1}'), [capa(r(n), 0.0, 0.62, tono=tono, vol=1.0, fo=0.4, alto=120), golpe(0.0, 210, 95, 0.16, 0.45), *eco], 1.0)
# Los del alemán, a ochenta metros: sin el chasquido, más graves y con más cola.
for i, (n, tono) in enumerate((('2854', 0.86), ('2853', 0.82))):
    eco = [capa(r(n), 0.0, 0.75, en=en, tono=tono * 0.94, vol=v, fi=0.01, fo=0.5, alto=170, bajo=900) for en, v in ((0.21, 0.30), (0.42, 0.19), (0.66, 0.11))]
    escribe(r(f'lejos{i + 1}'), [capa(r(n), 0.0, 0.75, tono=tono, vol=1.0, fi=0.006, fo=0.5, alto=130, bajo=2600), golpe(0.004, 170, 85, 0.2, 0.35), *eco], 1.1)
# Los cañones: el estampido y su eco.
escribe(r('canon'), [capa(r('1807'), 0.0, 0.21, tono=0.80, vol=1.0, fo=0.12, alto=70), capa(r('1806'), 0.0, 0.70, en=0.02, tono=0.90, vol=0.9, fo=0.5, alto=80), golpe(0.0, 150, 62, 0.5, 0.5),
                     *(capa(r('1806'), 0.0, 0.70, en=en, tono=0.82, vol=v, fi=0.03, fo=0.55, alto=90, bajo=b) for en, v, b in ((0.20, 0.34, 1100), (0.42, 0.24, 800), (0.68, 0.14, 650)))], 1.3)
# El nombre: un golpe sordo y corto.
escribe(r('nombre'), [golpe(0.0, 190, 72, 0.5, 0.9), capa(r('1807'), 0.0, 0.2, tono=0.62, vol=0.5, fo=0.15, alto=80, bajo=1800)], 0.75)
