"""
Los efectos del corto 41, compuestos con sonidos reales de BigSoundBank (CC0): el techo que se arranca (una explosión, chapas y el viento que entra), las ruedas que
tocan la pista y el metal que se abre al final.

  python3 audio/efectos.py bajar 1807 1776 0303 0155 2368 1801 -d salidas/supervivencia/cortos/41-aloha/sfx
  python3 canales/supervivencia/cortos/41-aloha/sonidos.py
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from mezclar_efecto import capa, escribe, golpe  # noqa: E402

S = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '41-aloha', 'sfx')
r = lambda n: os.path.join(S, n + '.wav')

VIENTO = lambda en, dura, vol, fi, fo: capa(r('0155'), 19.0, dura, en=en, vol=vol, fi=fi, fo=fo, alto=90)
escribe(r('arranque'), [capa(r('1807'), 0.0, 0.22, tono=0.45, vol=1.0, fo=0.2), golpe(0.0, 150, 42, 0.6, 1.0), capa(r('1776'), 0.03, 1.1, tono=0.6, vol=0.75, fo=0.7), capa(r('0303'), 0.1, 1.2, en=0.03, tono=0.7, vol=0.7, fo=0.7, alto=120),
                        VIENTO(0.04, 1.8, 0.75, 0.05, 1.2)], 1.9)
escribe(r('viento'), [VIENTO(0.0, 2.6, 1.0, 0.03, 1.2)], 2.6)
escribe(r('llantas'), [golpe(0.0, 95, 48, 0.35, 0.7), capa(r('2368'), 0.08, 1.25, en=0.01, tono=0.86, vol=1.0, fo=0.7)], 1.35)
escribe(r('rasga'), [capa(r('0303'), 0.05, 0.95, tono=0.8, vol=0.8, fi=0.15, fo=0.2, alto=120), capa(r('1776'), 0.03, 0.6, en=0.25, tono=0.6, vol=0.5, fo=0.3), VIENTO(0.15, 0.85, 0.7, 0.5, 0.05)], 1.0)
