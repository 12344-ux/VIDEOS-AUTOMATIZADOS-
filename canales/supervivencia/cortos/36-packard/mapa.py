"""
Los mapas del corto 36 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: Cape Cod, en la costa este de Estados Unidos
(Provincetown, donde buceaba Michael Packard), y el sur de Chile (Bahía El Águila, en el estrecho de Magallanes). Escribe recursos/mapas.json.

  python3 canales/supervivencia/cortos/36-packard/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

PROVINCETOWN = (-70.22, 42.05)   # Herring Cove, al sur de Race Point
AGUILA = (-70.98, -53.79)        # Bahía El Águila, al sur de Punta Arenas
CAJA = (-900, -900, 2100, 2900)


def main():
    P = geo.paises()
    p = geo.Azimutal(*PROVINCETOWN, 0.36, 540, 800)
    q = geo.Azimutal(-70.5, -44.0, 0.33, 540, 800)
    xy = lambda pr, c: [round(v, 1) for v in pr(*c)]
    datos = dict(
        eeuu=geo.camino([r[0] for r in P['United States of America']], p, 0.12, CAJA, (540, 800, 26)), canada=geo.camino([r[0] for r in P['Canada']], p, 0.5, CAJA, (540, 800, 60)),
        cod=xy(p, PROVINCETOWN), et_eeuu=xy(p, (-78.5, 40.8)), et_canada=xy(p, (-74.5, 47.5)), et_atlantico=xy(p, (-64.8, 39.2)),
        chile=geo.camino([r[0] for r in P['Chile']], q, 0.12, CAJA, (*q(*AGUILA), 26)),
        vecinos=geo.camino([r[0] for n in ('Argentina', 'Bolivia', 'Paraguay', 'Uruguay', 'Brazil', 'Peru') for r in P[n]], q, 0.4, CAJA, (*q(*AGUILA), 60)),
        aguila=xy(q, AGUILA), et_chile=xy(q, (-76.5, -34.5)), et_argentina=xy(q, (-65.5, -36.5)), et_pacifico=xy(q, (-82.5, -44.5)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapas.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()})


if __name__ == '__main__':
    main()
