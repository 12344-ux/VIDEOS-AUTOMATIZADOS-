"""
Los efectos del corto 40, compuestos con sonidos reales de BigSoundBank (CC0): la tapa de metal que se cierra y el destello, y la tapa contra el suelo.

  python3 audio/efectos.py bajar 2957 1110 3589 0950 1483 1776 1771 -d salidas/supervivencia/cortos/40-slotin/sfx
  python3 canales/supervivencia/cortos/40-slotin/sonidos.py
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from mezclar_efecto import capa, escribe, golpe  # noqa: E402

S = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '40-slotin', 'sfx')
r = lambda n: os.path.join(S, n + '.wav')

# Metal contra metal (una cazuela, un yunque y un cuenco, más graves: pesan más) y, con el golpe, el chispazo de un arco eléctrico que se apaga.
METAL = [capa(r('2957'), 3.2, 0.45, tono=0.62, vol=0.9, fo=0.3), capa(r('3589'), 0.1, 0.9, tono=0.55, vol=0.75, fo=0.6), capa(r('1110'), 0.06, 1.7, tono=0.5, vol=0.55, fo=1.0), golpe(0.0, 120, 52, 0.4, 0.8)]
escribe(r('cierre'), METAL + [capa(r('0950'), 0.36, 1.5, en=0.03, tono=0.8, vol=0.7, fi=0.004, fo=1.2, alto=300), capa(r('1483'), 0.12, 1.75, en=0.02, tono=0.8, vol=0.42, fo=1.2)], 1.9)
# La tapa cae al suelo, rebota y se queda quieta.
escribe(r('suelo'), [capa(r('2957'), 3.2, 0.35, tono=0.7, vol=1.0, fo=0.2), capa(r('1776'), 0.03, 1.0, tono=0.7, vol=0.85, fo=0.6), golpe(0.0, 110, 55, 0.25, 0.6),
                     capa(r('2957'), 0.4, 0.3, en=0.27, tono=0.75, vol=0.5, fo=0.2), capa(r('1771'), 0.08, 0.6, en=0.46, tono=0.8, vol=0.35, fo=0.4)], 1.25)
