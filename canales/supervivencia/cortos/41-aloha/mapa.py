"""
El mapa del corto 41 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: las islas de Hawái, con el vuelo 243 de Aloha del
28 de abril de 1988: salió de Hilo (13:25) hacia Honolulu; a las 13:46, a 7.300 m, unos 42 km al sureste de Kahului, perdió el techo, y a las 13:58
aterrizó en Kahului, en la isla de Maui (informe NTSB AAR-89/03). La ruta, en esquema. Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/41-aloha/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

HILO = (-155.048, 19.721)
HONOLULU = (-157.922, 21.319)
KAHULUI = (-156.430, 20.899)
TECHO = (-156.20, 20.58)     # 23 millas náuticas al sur-sureste de Kahului


def main():
    p = geo.Azimutal(-156.55, 20.42, 2.15, 540, 690)
    caja = (-900, -900, 2100, 2900)
    xy = lambda c: [round(v, 1) for v in p(*c)]
    islas = [r[0] for r in geo.paises()['United States of America'] if all(-161 < x < -154 and 18 < y < 23 for x, y in r[0])]
    datos = dict(islas=geo.camino(islas, p, 1.0, caja), hilo=xy(HILO), honolulu=xy(HONOLULU), kahului=xy(KAHULUI), techo=xy(TECHO), grande=xy((-155.5, 19.6)), maui=xy((-156.25, 20.78)), oahu=xy((-157.98, 21.48)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()}, len(islas), 'islas')
    print(f'de Hilo a Honolulu, {geo.distancia(HILO, HONOLULU):.0f} km · del techo a Kahului, {geo.distancia(TECHO, KAHULUI):.0f} km')


if __name__ == '__main__':
    main()
