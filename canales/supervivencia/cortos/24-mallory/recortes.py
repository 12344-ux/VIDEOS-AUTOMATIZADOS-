"""
Dos imágenes del corto que no salen tal cual de su plancha, después de la etapa `imagenes` de preparar-corto.sh y con el servidor
de imágenes apagado (los planos cercanos corrientes van en el bloque «cercas» de recursos/imagenes.json):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/24-mallory/recortes.py [gafas] [amigo]

- gafas: están al pie de la plancha de los objetos; la manta se alarga por abajo para que queden por encima del subtítulo.
- amigo: FLUX le puso al de la derecha un tercer brazo que sujeta un piolet; se funde con la sombra de la librería.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../../../..'))
sys.path.insert(0, os.path.join(REPO, 'imagen'))
from ampliar import ampliar, ruta_modelo  # noqa: E402

IMG = os.path.join(REPO, 'salidas', os.path.relpath(AQUI, os.path.join(REPO, 'canales')), 'img')
# El brazo de más, entre la espalda y el respaldo, en la plancha (720 × 1280).
BRAZO = [(598, 777), (614, 794), (627, 814), (631, 846), (636, 864), (704, 858), (716, 832), (706, 800), (692, 783), (672, 766), (656, 772), (636, 780)]


def amigo():
    ruta = os.path.join(IMG, 'amigo.png')   # se rehace desde la ampliación: se puede repetir
    grande = Image.open(ruta.replace('.png', '_1920.png')).convert('RGB').resize((1080, 1920), Image.LANCZOS)
    m = Image.new('L', grande.size, 0)
    ImageDraw.Draw(m).polygon([(x * 1.5, y * 1.5) for x, y in BRAZO], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), float)[..., None] / 255
    im = np.asarray(grande, float)
    sombra = im[1040:1130, 1010:1075]   # la librería a oscuras, al lado: su color y su grano
    grano = np.tile(sombra - sombra.mean((0, 1)), (22, 17, 1))[:1920, :1080]
    im = im * (1 - m) + (sombra.mean((0, 1)) * 0.8 + grano) * m
    Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(ruta.replace('.png', '.jpg'), quality=93)
    print('amigo: sin el brazo de más')


def gafas(sesion):
    im = np.asarray(Image.open(os.path.join(IMG, 'objetos.png')).convert('RGB'), float)
    x0, y0, ancho, alto, H = 107, 595, 506, 900, im.shape[0]
    y = np.arange(y0, y0 + alto)
    vaiven = (y - H) % 280   # por debajo de la plancha, los últimos 140 renglones de manta, ida y vuelta
    im = im[np.where(y < H, y, H - 1 - np.minimum(vaiven, 279 - vaiven))][:, x0:x0 + ancho]
    im *= np.interp(y, [H - 60, y0 + alto], [1, 0.45])[:, None, None]
    grande = ampliar(Image.fromarray(im.astype('uint8')), sesion)
    grande.resize((1080, 1920), Image.LANCZOS).save(os.path.join(IMG, 'gafas_cerca.jpg'), quality=93)
    print('gafas_cerca: objetos, con la manta alargada')


if __name__ == '__main__':
    import onnxruntime as ort
    s = ort.InferenceSession(ruta_modelo(), providers=['CPUExecutionProvider'])
    for que in sys.argv[1:] or ['gafas', 'amigo']:
        amigo() if que == 'amigo' else gafas(s)
