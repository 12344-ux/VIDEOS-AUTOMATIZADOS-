"""
Los efectos del corto 46, compuestos con sonidos reales de BigSoundBank (CC0): la columna de agua que rompe el techo, los tres apagones de la palanca, la torre
que se hunde y el techo que revienta al final.

  python3 audio/efectos.py bajar 1519 1520 1521 3061 3062 3063 0219 1807 -d salidas/supervivencia/cortos/46-peigneur/sfx
  python3 canales/supervivencia/cortos/46-peigneur/sonidos.py
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from mezclar_efecto import capa, escribe, golpe  # noqa: E402

S = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '46-peigneur', 'sfx')
r = lambda n: os.path.join(S, n + '.wav')

AGUA = lambda en, dura, vol, fi, fo, tono=0.55: capa(r('0219'), 4.0, dura, en=en, tono=tono, vol=vol, fi=fi, fo=fo, alto=70)
escribe(r('columna'), [golpe(0.0, 130, 40, 0.8, 0.9), capa(r('1521'), 0.28, 2.0, tono=0.55, vol=0.9, fo=1.2, alto=60), AGUA(0.0, 2.5, 0.8, 0.02, 1.4)], 2.5)
for i, n in enumerate(('3061', '3062', '3063')):      # la palanca: el golpe seco y el eco de la mina detrás
    escribe(r(f'apagon{i + 1}'), [capa(r(n), 0.0, 0.7, tono=0.62, vol=1.0, fo=0.4), capa(r(n), 0.0, 0.5, en=0.075, tono=0.55, vol=0.35, fo=0.4, bajo=1800), golpe(0.0, 120, 52, 0.28, 0.75)], 0.8)
escribe(r('hunde'), [golpe(0.0, 90, 34, 0.9, 0.8), capa(r('1521'), 0.28, 1.9, tono=0.5, vol=1.0, fo=1.1, alto=50), capa(r('1519'), 0.27, 1.1, en=0.18, tono=0.6, vol=0.6, fo=0.8), AGUA(0.1, 1.7, 0.5, 0.2, 1.2)], 1.9)
escribe(r('revienta'), [capa(r('1807'), 0.0, 0.5, tono=0.4, vol=0.9, fo=0.3), golpe(0.0, 140, 40, 0.6, 1.0), capa(r('1521'), 0.28, 0.95, en=0.05, tono=0.6, vol=0.9, fo=0.15, alto=60), AGUA(0.0, 1.0, 0.7, 0.35, 0.06)], 1.0)
