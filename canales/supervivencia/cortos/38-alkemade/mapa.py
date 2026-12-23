"""
El mapa del corto 38 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: el mar del Norte y Alemania, solo la tierra y sin
fronteras (las de hoy no son las de 1944), con Berlín, el sitio donde cayó (cerca de Schmallenberg) y la base de su escuadrón, en Inglaterra (Witchford).
Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/38-alkemade/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

BERLIN, CAE, BASE = (13.40, 52.52), (8.28, 51.15), (0.21, 52.38)
CAJA = (-900, -900, 2100, 2900)


def main():
    p = geo.Azimutal(8.0, 52.0, 0.9, 540, 760)
    xy = lambda c: [round(v, 1) for v in p(*c)]
    tierra = geo.paises(objeto='land')['tierra']
    datos = dict(tierra=geo.camino([r[0] for r in tierra if len(r[0]) > 60], p, 2.4, CAJA, (540, 760, 420)), berlin=xy(BERLIN), cae=xy(CAE), base=xy(BASE),
                 et_ing=xy((2.3, 51.45)), et_mar=xy((3.9, 54.2)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()}, f'Berlín–{geo.distancia(BERLIN, CAE):.0f} km–cae–{geo.distancia(CAE, BASE):.0f} km–base')


if __name__ == '__main__':
    main()
