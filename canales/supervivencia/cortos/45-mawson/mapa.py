"""
El mapa del corto 45 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: la costa de Adelia, la base de Mawson en el cabo
Denison y el camino de vuelta desde donde cayó Ninnis. Escribe recursos/mapa.json.

La ruta es aproximada: los dos extremos son los de las fuentes (cabo Denison, 67° 0′ S 142° 40′ E; la grieta de Ninnis, 68° 54′ S 151° 33′ E) y, entre ellos,
va por el interior del hielo, cruzando los dos glaciares que hoy se llaman Mertz y Ninnis. «A 500 km» son los que ya habían recorrido, no la línea recta.

  python3 canales/supervivencia/cortos/45-mawson/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

BASE = (142.66, -67.00)
GRIETA = (151.55, -68.90)
# De la grieta a la base: el camino de vuelta, más adentro que el de ida.
VUELTA = [GRIETA, (150.2, -69.02), (148.8, -68.88), (147.6, -68.58), (146.6, -68.30), (145.6, -67.98), (144.6, -67.62), (143.6, -67.30), BASE]


def ligero(anillo, p, cerca=(-260, -260, 1340, 2100)):
    """El contorno, entero donde se ve y a grandes trazos donde no (la Antártida completa pesaba 216 kB)."""
    d, u = [], None
    for c in anillo:
        x, y = p(*c); dentro = cerca[0] < x < cerca[2] and cerca[1] < y < cerca[3]
        if u is None or (x - u[0]) ** 2 + (y - u[1]) ** 2 > (1.6 if dentro else 240) ** 2:
            d.append(f'{x:.1f} {y:.1f}'); u = (x, y)
    return 'M' + 'L'.join(d) + 'Z' if len(d) > 3 else ''


def main():
    P = geo.paises()
    p = geo.Azimutal(147.1, -68.0, 1.86, 540, 790)
    xy = lambda c: [round(v, 1) for v in p(*c)]
    # Una curva que pasa por todos los puntos (Catmull-Rom), con sus kilómetros a lo largo del camino, a escala de los 500 que cuentan las fuentes.
    pts = [xy(c) for c in VUELTA]
    ext = [pts[0]] + pts + [pts[-1]]
    curva = []
    for i in range(len(pts) - 1):
        a, b, c, d = ext[i:i + 4]
        for k in range(12):
            t = k / 12
            curva.append([round(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3), 1) for j in (0, 1)])
    curva.append(pts[-1])
    datos = dict(hielo=''.join(ligero(r[0], p) for r in P['Antarctica'] if geo.area_km2(r[0]) > 30 and any(geo.distancia(c, (147.1, -68.0)) < 1200 for c in r[0][::20])), ruta=curva, base=xy(BASE), grieta=xy(GRIETA))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()}, f'· en línea recta, {geo.distancia(BASE, GRIETA):.0f} km; por el camino dibujado, '
          f'{sum(geo.distancia(a, b) for a, b in zip(VUELTA, VUELTA[1:])):.0f} km')


if __name__ == '__main__':
    main()
