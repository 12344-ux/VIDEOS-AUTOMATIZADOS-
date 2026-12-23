"""
El mapa del corto 40 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: Japón, con las dos ciudades sobre las que cayó una
bomba atómica (Hiroshima, 6 de agosto de 1945, y Nagasaki, 9 de agosto) y un tercer punto sin nombre: la bola de Slotin era el núcleo de la bomba
siguiente, que habría estado lista desde mediados de agosto; Japón se rindió el 15 y no se decidió dónde caería. Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/40-slotin/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

HIROSHIMA = (132.4553, 34.3853)
NAGASAKI = (129.8690, 32.7520)
TERCERA = (138.60, 36.30)     # en medio de Japón, a propósito: el blanco no llegó a decidirse


def main():
    P = geo.paises()
    p = geo.Azimutal(134.6, 35.6, 0.80, 540, 690)
    caja = (-900, -900, 2100, 2900)
    xy = lambda c: [round(v, 1) for v in p(*c)]
    datos = dict(japon=geo.camino([r[0] for r in P['Japan'] if geo.area_km2(r[0]) > 12], p, 0.9, caja),
                 resto=(geo.camino([r[0] for r in P['South Korea'] if geo.area_km2(r[0]) > 40], p, 1.6, caja)
                        + geo.camino([r[0] for n in ('North Korea', 'China', 'Russia') for r in geo.paises('countries-110m')[n]], p, 4.0, caja)),
                 hiroshima=xy(HIROSHIMA), nagasaki=xy(NAGASAKI), tercera=xy(TERCERA))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()})


if __name__ == '__main__':
    main()
