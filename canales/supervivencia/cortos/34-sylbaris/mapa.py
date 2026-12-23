"""
El mapa del corto 34 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: el Caribe, con Colombia y Venezuela
abajo, y la isla de Martinica, que se acerca hasta que entra el volcán en 3D. Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/34-sylbaris/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

PIERRE = (-61.1775, 14.7422)  # Saint-Pierre (el centro de la maqueta, pelee.py)
CARTAGENA = (-75.51, 10.40)
MARTINICA = (-61.4, -60.7, 14.35, 14.95)


def main():
    P = geo.paises()
    p = geo.Azimutal(-67.0, 13.2, 0.44, 540, 820)
    caja = (-900, -900, 2100, 2900)
    xy = lambda c: [round(v, 2) for v in p(*c)]
    dentro = lambda r: all(MARTINICA[0] < x < MARTINICA[1] and MARTINICA[2] < y < MARTINICA[3] for x, y in r)
    todos = [(n, r[0]) for n, pols in P.items() for r in pols]
    isla = [r for n, r in todos if dentro(r)]
    datos = dict(isla=geo.camino(isla, p, 0.02, caja), colombia=geo.camino([r for n, r in todos if n == 'Colombia'], p, 0.6, caja),
                 resto=geo.camino([r for n, r in todos if n != 'Colombia' and not dentro(r) and -100 < r[0][0] < -30 and -15 < r[0][1] < 40], p, 1.0, caja),
                 pierre=xy(PIERRE), et_colombia=xy((-73.6, 6.6)), et_venezuela=xy((-66.0, 7.6)), et_caribe=xy((-70.6, 14.9)), et_isla=xy((-61.0, 14.65)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()}, f'· {len(isla)} islas en Martinica · de Cartagena, {geo.distancia(PIERRE, CARTAGENA):.0f} km')


if __name__ == '__main__':
    main()
