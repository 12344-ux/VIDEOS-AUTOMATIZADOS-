"""
El mapa del corto 31 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: de Japón a Lubang, en Filipinas, unos
3.000 km al sur. Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/31-onoda/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

TOKIO = (139.75, 35.68)
LUBANG = (120.1645, 13.7836)      # el centro de la imagen de satélite (lubang.py: E 842000, N 1525000 en la zona UTM 50)


def main():
    P = geo.paises()
    p = geo.Azimutal(128.0, 25.5, 0.36, 540, 690)
    caja = (-300, -500, 1400, 2300)
    xy = lambda c: [round(v, 2) for v in p(*c)]
    lado = lambda r: max(max(c[i] for c in r) - min(c[i] for c in r) for i in (0, 1))
    anillos = lambda nombres, minimo: [r[0] for n in nombres for r in P[n] if lado(r[0]) > minimo]   # sin los islotes: pesan y no se ven
    otros = ['China', 'Taiwan', 'South Korea', 'North Korea', 'Russia', 'Mongolia', 'Vietnam', 'Laos', 'Cambodia', 'Thailand', 'Myanmar', 'Malaysia', 'Brunei', 'Indonesia', 'Palau',
             'N. Mariana Is.', 'Guam', 'Micronesia', 'Papua New Guinea']
    a, b = p(TOKIO[0], TOKIO[1]), p(*LUBANG)
    km = geo.distancia(TOKIO, LUBANG)
    # El viaje: una curva por el mar, al este de Taiwán.
    m = p(131.5, 21.0)
    ruta = 'M{:.1f},{:.1f}Q{:.1f},{:.1f} {:.1f},{:.1f}'.format(*a, *m, *b)
    datos = dict(japon=geo.camino(anillos(['Japan'], 0.12), p, 0.8, caja), filipinas=geo.camino(anillos(['Philippines'], 0.12), p, 0.6, caja),
                 resto=geo.camino(anillos([n for n in otros if n in P], 0.5), p, 2.5, caja), ruta=ruta, isla=xy(LUBANG), tokio=xy(TOKIO),
                 ancho=round((p(LUBANG[0] + 0.1, LUBANG[1])[0] - p(LUBANG[0] - 0.1, LUBANG[1])[0]) / 0.2 * 64 / (111.32 * 0.9713), 4),     # los 64 km de la imagen, en unidades del mapa
                 et_japon=xy((134.6, 38.3)), et_filipinas=xy((126.2, 9.2)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 60 else len(v)) for k, v in datos.items()}, km, [n for n in otros if n not in P])


if __name__ == '__main__':
    main()
