"""
El mapa del corto 33 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: de la punta de África a la costa de la
Antártida, donde está Novolázarevskaya, la base soviética de Leonid Rógozov (1961). Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/33-rogozov/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

BASE = (11.83, -70.77)        # Novolázarevskaya (Wikipedia: 70°46′ S, 11°50′ E)
CABO = (18.42, -33.92)        # Ciudad del Cabo


def main():
    P = geo.paises()
    p = geo.Azimutal(14.0, -56.0, 0.150, 540, 830)
    caja = (-900, -900, 2100, 2900)
    xy = lambda c: [round(v, 1) for v in p(*c)]
    cerca = lambda r: max(geo.distancia(c, (14.0, -56.0)) for c in r) < 9500     # lejos del centro, la proyección lo deforma todo
    africa = [r[0] for n, pols in P.items() if n in ('South Africa', 'Namibia', 'Botswana', 'Lesotho', 'eSwatini', 'Mozambique', 'Zimbabwe', 'Angola', 'Zambia', 'Madagascar') for r in pols]
    datos = dict(hielo=geo.camino([r[0] for r in P['Antarctica'] if geo.area_km2(r[0]) > 300], p, 0.35, caja), africa=geo.camino([r for r in africa if cerca(r)], p, 0.8, caja),
                 base=xy(BASE), cabo=xy(CABO), et_africa=xy((27.5, -23.0)), et_hielo=xy((16, -76.2)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()}, f'· de Ciudad del Cabo a la base, {geo.distancia(BASE, CABO):.0f} km')


if __name__ == '__main__':
    main()
