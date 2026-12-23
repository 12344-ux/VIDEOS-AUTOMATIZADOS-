"""
El mapa del corto 39 (Natural Earth, dominio público), en la pantalla de 1080 × 1920: las cataratas del Niágara, entre el lago Erie y el Ontario.
Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/39-leach/mapa.py
"""
import json
import os
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

NIAGARA = (-79.0747, 43.0773)
CAJA = (-900, -900, 2100, 2900)
LAGOS = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_lakes.geojson'


def lagos():
    ruta = os.path.join(geo.DATOS, 'ne_50m_lakes.geojson')
    if not os.path.exists(ruta):
        urllib.request.urlretrieve(LAGOS, ruta)
    sale = []
    for r in json.load(open(ruta))['features']:
        g = r['geometry']
        if (r['properties'].get('name') or '') in ('Lake Erie', 'Lake Ontario', 'Lake Huron', 'Lake Michigan', 'Lake Superior', 'Lake Saint Clair'):
            sale += [p[0] for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'])]
    return sale


def main():
    P = geo.paises()
    p = geo.Azimutal(*NIAGARA, 0.36, 540, 800)
    xy = lambda pr, c: [round(v, 1) for v in pr(*c)]
    datos = dict(
        eeuu=geo.camino([r[0] for r in P['United States of America']], p, 0.3, CAJA, (540, 800, 40)), canada=geo.camino([r[0] for r in P['Canada']], p, 0.5, CAJA, (540, 800, 40)),
        lagos=geo.camino(lagos(), p, 0.12, CAJA), niagara=xy(p, NIAGARA), et_eeuu=xy(p, (-86.5, 38.2)), et_canada=xy(p, (-73.0, 47.3)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()})


if __name__ == '__main__':
    main()
