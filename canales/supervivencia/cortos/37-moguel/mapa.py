"""
El mapa del corto 37 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: México y, en la península de Yucatán, Halachó.
Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/37-moguel/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

HALACHO = (-90.08, 20.48)
CAJA = (-900, -900, 2100, 2900)


def main():
    P = geo.paises()
    p = geo.Azimutal(*HALACHO, 0.36, 540, 800)
    xy = lambda c: [round(v, 1) for v in p(*c)]
    datos = dict(mexico=geo.camino([r[0] for r in P['Mexico']], p, 0.12, CAJA, (540, 800, 40)),
                 resto=geo.camino([r[0] for n in ('United States of America', 'Guatemala', 'Belize', 'Honduras', 'El Salvador', 'Cuba', 'Nicaragua') for r in P[n]], p, 0.5, CAJA, (540, 800, 70)),
                 halacho=xy(HALACHO), et_mexico=xy((-101.5, 23.4)), et_golfo=xy((-92.5, 24.6)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()})


if __name__ == '__main__':
    main()
