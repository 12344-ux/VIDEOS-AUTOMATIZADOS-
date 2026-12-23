"""
El mapa del corto 35 (Natural Earth 1:10 millones, dominio público), en la pantalla de 1080 × 1920: el sur de Brasil, de donde salió el padre
Adelir de Carli (Paranaguá), a dónde quería llegar (Dourados, tierra adentro), a dónde lo llevó el viento (el último contacto, frente a São
Francisco do Sul) y dónde encontraron su cuerpo (a unos 100 km de Macaé, Río de Janeiro). El recorrido sobre el mar es un esquema. Escribe
recursos/mapa.json.

  python3 canales/supervivencia/cortos/35-carli/mapa.py
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', '..', '..', 'geografia', 'kit'))
import geo  # noqa: E402

PARANAGUA = (-48.51, -25.52)
DOURADOS = (-54.81, -22.22)
ULTIMO = (-48.10, -26.25)     # a unos 48 km de la costa (en.wiki, Tribuna do Paraná), frente a São Francisco do Sul
CUERPO = (-41.10, -23.05)     # a unos 100 km de Macaé
RIO = (-43.20, -22.95)


def main():
    P = geo.paises()
    p = geo.Azimutal(-48.2, -24.6, 0.72, 540, 800)
    caja = (-900, -900, 2100, 2900)
    xy = lambda c: [round(v, 1) for v in p(*c)]
    datos = dict(brasil=geo.camino([r[0] for r in P['Brazil']], p, 0.5, caja),
                 resto=geo.camino([r[0] for n in ('Paraguay', 'Argentina', 'Uruguay', 'Bolivia') for r in P[n]], p, 0.9, caja),
                 salida=xy(PARANAGUA), destino=xy(DOURADOS), ultimo=xy(ULTIMO), cuerpo=xy(CUERPO), rio=xy(RIO), et_brasil=xy((-49.6, -21.2)), et_mar=xy((-44.4, -27.2)))
    json.dump(datos, open(os.path.join(AQUI, 'recursos', 'mapa.json'), 'w'), separators=(',', ':'))
    print({k: (v if len(str(v)) < 40 else len(v)) for k, v in datos.items()})
    print(f'a Dourados, {geo.distancia(PARANAGUA, DOURADOS):.0f} km · al último contacto, {geo.distancia(PARANAGUA, ULTIMO):.0f} km · del último contacto al cuerpo, {geo.distancia(ULTIMO, CUERPO):.0f} km')


if __name__ == '__main__':
    main()
