"""
Los planos cercanos de un corto: recorta una plancha (720 × 1280) y la amplía con EDSR, una o dos veces, hasta 1080 × 1920.
Acercar la cámara sobre la plancha ya ampliada los dejaba blandos. Salen del bloque «cercas» de recursos/imagenes.json, con el
mismo encuadre que `camara` = zoom y `origen` = ox oy en escenas/foto.html:

  "cercas": [{"nombre": "ruth_cerca", "de": "foto_ruth", "zoom": 1.25, "ox": 0.5, "oy": 1.0, "nota": "por encima del subtítulo"}]

Lo llama la etapa `imagenes` de canales/preparar-corto.sh. Para rehacer una, borrar su .jpg o nombrarla:
  ~/herramientas-videos/fastsdcpu/env/bin/python imagen/cercas.py recursos/imagenes.json carpeta/img [nombre…]
"""
import json
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ampliar import ampliar, ruta_modelo  # noqa: E402


def cerca(plancha, zoom, ox, oy, sesion, tamano=(1080, 1920)):
    """PIL → PIL: el encuadre de `zoom` con `origen` ox oy, al tamaño del vídeo."""
    (W, H), k = plancha.size, 1 - 1 / zoom
    grande = plancha.crop(tuple(round(v) for v in (ox * k * W, oy * k * H, ox * k * W + W / zoom, oy * k * H + H / zoom)))
    for _ in range(2):   # la segunda pasada, solo si hace falta
        if grande.width < 0.88 * tamano[0]:
            grande = ampliar(grande, sesion)
    return grande.resize(tamano, Image.LANCZOS)


if __name__ == '__main__':
    conf, carpeta, nombres = sys.argv[1], sys.argv[2], sys.argv[3:]
    faltan = [c for c in json.load(open(conf)).get('cercas', [])
              if (c['nombre'] in nombres if nombres else not os.path.exists(os.path.join(carpeta, c['nombre'] + '.jpg')))]
    if faltan:
        import onnxruntime as ort
        s = ort.InferenceSession(ruta_modelo(), providers=['CPUExecutionProvider'])
    for c in faltan:
        im = Image.open(os.path.join(carpeta, c['de'] + '.png')).convert('RGB')
        cerca(im, c['zoom'], c['ox'], c['oy'], s).save(os.path.join(carpeta, c['nombre'] + '.jpg'), quality=93)
        print(f"{c['nombre']}: {c['de']} × {c['zoom']}")
