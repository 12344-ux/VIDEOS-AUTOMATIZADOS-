"""
El mapa del corto 29 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: el Índico entre la India e
Indonesia, con las islas Andamán y, a unos 50 km de su capital, Port Blair, Sentinel del Norte. Escribe recursos/mapa.json.

  python3 canales/supervivencia/cortos/29-chau/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

ISLA = (92.24, 11.55)         # Sentinel del Norte (Wikipedia: 11°33′ N, 92°14′ E)
# El bosque de la isla, de la imagen de Sentinel-2 (isla.py): Natural Earth la dibuja con cuatro puntos.
CONTORNO = [(92.2174, 11.5925), (92.2146, 11.5881), (92.2077, 11.5853), (92.2083, 11.583), (92.2131, 11.5779), (92.2149, 11.574), (92.2148, 11.571), (92.2089, 11.56), (92.2076, 11.55),
            (92.2081, 11.5467), (92.2109, 11.5432), (92.2108, 11.5409), (92.2136, 11.5328), (92.2159, 11.5287), (92.2191, 11.5264), (92.2226, 11.5298), (92.2352, 11.5252), (92.2506, 11.526),
            (92.254, 11.5242), (92.2587, 11.5188), (92.2609, 11.518), (92.2662, 11.5206), (92.2702, 11.5228), (92.2725, 11.5312), (92.2753, 11.5345), (92.2743, 11.5405), (92.2717, 11.5474),
            (92.2701, 11.5482), (92.2688, 11.5548), (92.2684, 11.5615), (92.2698, 11.5656), (92.2682, 11.57), (92.2701, 11.574), (92.2717, 11.584), (92.2665, 11.5875), (92.2634, 11.5898),
            (92.2492, 11.5905), (92.2443, 11.5921), (92.2353, 11.5935), (92.2332, 11.5935), (92.233, 11.5886), (92.2299, 11.5873), (92.2209, 11.5919)]


def main():
    P = geo.paises()
    p = geo.Azimutal(89.0, 13.5, 0.30, 540, 800)
    caja = (-700, -900, 1900, 2700)
    xy = lambda c: [round(v, 2) for v in p(*c)]
    anillos = lambda nombres: [r[0] for n in nombres for r in P[n]]
    otras = lambda rs: [r for r in rs if max(abs(c[0] - ISLA[0]) + abs(c[1] - ISLA[1]) for c in r) > 0.3]   # sin la isla de Natural Earth: va la de verdad
    datos = dict(
        india=geo.camino(otras(anillos(['India'])), p, 0.35, caja),
        resto=geo.camino(anillos(['Myanmar', 'Bangladesh', 'Sri Lanka', 'Thailand', 'Malaysia', 'Indonesia', 'Nepal', 'Bhutan', 'China', 'Laos', 'Cambodia', 'Vietnam', 'Pakistan']), p, 1.2, caja),
        contorno='M' + 'L'.join('{:.3f},{:.3f}'.format(*p(*c)) for c in CONTORNO) + 'Z', isla=xy(ISLA), et_india=xy((79.2, 19.5)), et_indico=xy((86.5, 7.6)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()})


if __name__ == '__main__':
    main()
