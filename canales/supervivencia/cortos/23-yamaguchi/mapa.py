"""
El mapa de Tsutomu Yamaguchi (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: Japón entero y
el oeste, de Hiroshima a Nagasaki. El 7 de agosto de 1945 tomó un tren en Hiroshima y llegó a Nagasaki, su ciudad, el día 8
(History, Tokyo Weekender). El trazado del tren va en esquema, por las estaciones de la línea San'yō, el túnel de Kanmon
(abierto en 1942) y Kyūshū. Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/23-yamaguchi/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

HIROSHIMA = (132.4553, 34.3853)
NAGASAKI = (129.8690, 32.7520)
# Hiroshima, Iwakuni, Yanai, Tokuyama, Hōfu, Ogōri, Asa, Shimonoseki, Kokura, Orio, Hakata, Tosu, Saga, Hizen-Yamaguchi, Isahaya.
TREN = [HIROSHIMA, (132.224, 34.164), (132.106, 33.966), (131.803, 34.051), (131.568, 34.053), (131.397, 34.093), (131.161, 34.053),
        (130.922, 33.950), (130.883, 33.887), (130.711, 33.864), (130.421, 33.590), (130.520, 33.370), (130.298, 33.264),
        (130.159, 33.214), (130.042, 32.852), NAGASAKI]


def main():
    P = geo.paises()
    p = geo.Azimutal(131.2, 33.6, 1.0, 540, 900)
    caja = (-1300, -1700, 2700, 2300)
    xy = lambda c: [round(v, 2) for v in p(*c)]
    anillos = lambda nombres: [r[0] for n in nombres for r in P[n]]
    datos = dict(
        japon=geo.camino([r for r in anillos(['Japan']) if geo.area_km2(r) > 12], p, 0.9, caja),
        # Corea del Sur sale de cerca; lo demás, solo en el plano general de Japón: contornos a 1:110 millones (pesan 70 veces menos).
        resto=(geo.camino([r for r in anillos(['South Korea']) if geo.area_km2(r) > 40], p, 2.0, caja)
               + geo.camino([r[0] for n in ('North Korea', 'China', 'Russia') for r in geo.paises('countries-110m')[n]], p, 5.0, caja)),
        hiroshima=xy(HIROSHIMA), nagasaki=xy(NAGASAKI), tren='M' + 'L'.join(','.join(str(v) for v in xy(c)) for c in TREN),
        centro=xy((137.6, 37.3)), et_japon=xy((141.6, 34.6)), et_corea=xy((127.9, 36.6)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print(f"Hiroshima {datos['hiroshima']} · Nagasaki {datos['nagasaki']} · en línea recta {geo.distancia(HIROSHIMA, NAGASAKI):.0f} km · "
          f"tren {sum(geo.distancia(a, b) for a, b in zip(TREN, TREN[1:])):.0f} km en esquema · centro {datos['centro']} · "
          f"tamaños {[len(datos[k]) for k in ('japon', 'resto')]}")


if __name__ == '__main__':
    main()
