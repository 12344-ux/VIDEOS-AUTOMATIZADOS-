"""
Los efectos del corto 47, compuestos con sonidos reales de BigSoundBank (CC0): la tierra que cae sobre la tapa (gancho y final), los tres golpes desde dentro, el
suelo que se hunde y el salto encima de la caja.

  python3 audio/efectos.py bajar 0319 0320 1837 1838 2453 1841 3216 1807 -d salidas/supervivencia/cortos/47-burrus/sfx
  python3 canales/supervivencia/cortos/47-burrus/sonidos.py
"""
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'comun'))
from mezclar_efecto import capa, escribe, golpe  # noqa: E402

S = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '47-burrus', 'sfx')
r = lambda n: os.path.join(S, n + '.wav')

# Una palada: el golpe sordo de la tierra en la tapa hueca y las piedrecitas que ruedan detrás.
PIEDRAS = lambda en, dura, vol, desde=4.30: capa(r('3216'), desde, dura, en=en, tono=0.85, vol=vol, fi=0.004, fo=dura * 0.7, alto=400)
escribe(r('palada1'), [golpe(0.0, 170, 90, 0.22, 0.45), capa(r('1837'), 0.50, 0.55, tono=0.85, vol=1.0, fo=0.4, alto=110), PIEDRAS(0.0, 0.6, 0.75)], 0.8)
escribe(r('palada2'), [golpe(0.0, 155, 84, 0.24, 0.45), capa(r('1838'), 0.85, 0.55, tono=0.80, vol=1.0, fo=0.4, alto=110), PIEDRAS(0.0, 0.65, 0.70, 6.2)], 0.85)
# Los golpes desde dentro: nudillos en el plástico, apagados por la tierra. Tres iguales no: cada uno, un poco más fuerte.
for i, (n, d, k) in enumerate((('0319', 0.33, 0.8), ('0320', 0.13, 0.9), ('0319', 0.53, 1.0))):
    escribe(r(f'toc{i + 1}'), [capa(r(n), d, 0.17, tono=0.78, vol=1.0 * k, fo=0.12, bajo=4200), golpe(0.0, 230, 125, 0.18, 0.50 * k)], 0.42)
# El suelo se hunde: un golpe grande y seco, y la tierra que se asienta. (Con el golpe más grave, el 95 % quedaba bajo 150 Hz: en un móvil no suena.)
escribe(r('hunde'), [golpe(0.0, 150, 58, 0.55, 0.62), capa(r('1807'), 0.0, 0.30, tono=0.70, vol=1.0, fo=0.2, alto=90), capa(r('2453'), 0.18, 0.8, en=0.0, tono=0.75, vol=0.9, fo=0.5, alto=90), PIEDRAS(0.02, 1.2, 0.8), PIEDRAS(0.10, 1.0, 0.5, 9.0)], 1.3)
# El salto: los dos pies en la tapa, que suena a caja vacía.
escribe(r('salto'), [golpe(0.0, 200, 100, 0.26, 0.55), capa(r('1841'), 0.55, 0.5, tono=0.90, vol=1.0, fo=0.35, alto=100), capa(r('0320'), 0.13, 0.16, en=0.012, tono=0.55, vol=0.5, fo=0.12)], 0.75)
