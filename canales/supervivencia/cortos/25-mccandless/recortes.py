"""
Tres retoques de las planchas del corto, después de la etapa `imagenes` de preparar-corto.sh y con el servidor de imágenes apagado (los planos
cercanos corrientes van en el bloque «cercas» de recursos/imagenes.json):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/25-mccandless/recortes.py [equipo] [cazadores] [helicoptero]

- equipo: la mesa se alarga por arriba (en espejo: las tablas son verticales y no se nota) para que los objetos bajen y el rótulo del rifle
  quepa encima; y a la tapa del libro se le quitan unas letras inventadas.
- cazadores: al de la izquierda se le quita un cañón de más; y el encuadre sube, para que el subtítulo no les tape la cabeza.
- helicoptero: se le quita una pieza inventada de la cola; y todo sube (el bosque se estira por abajo), para que el autobús quede por encima
  del subtítulo.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../../../..'))
IMG = os.path.join(REPO, 'salidas/supervivencia/cortos', os.path.basename(AQUI), 'img')
BAJA = 215   # píxeles que bajan los objetos: la mesa vacía que hay por encima del rifle
CANON = [(96, 780), (103, 778), (134, 860), (157, 908), (148, 922), (128, 874), (118, 850)]   # el cañón de más, en la plancha (720 × 1280)


COLA = [(486, 384), (560, 384), (612, 378), (622, 362), (634, 364), (634, 424), (560, 426), (492, 426)]
VARILLA = [(574, 324), (587, 278), (599, 278), (590, 326)]


def difumina(tam, puntos, radio):
    m = Image.new('L', tam, 0)
    ImageDraw.Draw(m).polygon(puntos, fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(radio)), float)[..., None] / 255


def equipo(im):
    """De la plancha ampliada (1080 × 1920) a la imagen del montaje."""
    a = np.asarray(im.convert('RGB'), float)
    # Las letras (x 262–440, y 392–492) se tapan con la parte lisa de la misma tapa, 100 px más abajo, con el borde difuminado.
    m = difumina(im.size, [(268, 396), (434, 396), (434, 488), (268, 488)], 7)
    a = a * (1 - m) + np.roll(a, -100, axis=0) * m
    a = np.concatenate([a[1:BAJA + 1][::-1], a])[:1920]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))


def cazadores(im):
    """De la plancha (720 × 1280) al encuadre sin ampliar."""
    import cv2
    a = np.asarray(im.convert('RGB'))
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).polygon(CANON, fill=255)
    m = np.asarray(m.filter(ImageFilter.MaxFilter(3)))
    chaqueta = cv2.inpaint(a[..., ::-1].copy(), m, 4, cv2.INPAINT_TELEA)[..., ::-1].astype(float)
    grano = a[950:1010, 170:215].astype(float)
    tela = grano.mean((0, 1))   # el relleno sale azulado: su luz, con el color de la chaqueta
    chaqueta = chaqueta.mean(-1, keepdims=True) * tela / tela.mean() + np.tile(grano - tela, (22, 17, 1))[:1280, :720] * 0.8
    # Hasta el hombro, los matorrales de al lado; de ahí abajo, la chaqueta.
    y = np.arange(1280)[:, None, None]
    t = np.clip((y - 848) / 14, 0, 1)
    nuevo = np.roll(a, 26, axis=1) * (1 - t) + chaqueta * t
    b = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.6)), float)[..., None] / 255
    b = np.clip(b * 1.5, 0, 1)
    a = np.clip(a * (1 - b) + nuevo * b, 0, 255).astype('uint8')
    z = 1.17
    w, h = round(720 / z), round(1280 / z)
    return Image.fromarray(a).crop(((720 - w) // 2, 1280 - h, (720 - w) // 2 + w, 1280))


def helicoptero(im):
    """De la plancha (720 × 1280) a la escena subida, sin ampliar."""
    import cv2
    a = np.asarray(im.convert('RGB'))
    m = Image.new('L', im.size, 0)
    for pieza in (COLA, VARILLA):
        ImageDraw.Draw(m).polygon(pieza, fill=255)
    m = np.asarray(m.filter(ImageFilter.MaxFilter(5)))
    cielo = cv2.GaussianBlur(cv2.inpaint(a[..., ::-1].copy(), m, 9, cv2.INPAINT_TELEA), (0, 0), 6)[..., ::-1].astype(float)
    grano = a[330:370, 560:610].astype(float)
    cielo += np.tile(grano - cv2.GaussianBlur(grano, (0, 0), 3), (32, 15, 1))[:1280, :720]
    b = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.5)), float)[..., None] / 255
    a = np.clip(a * (1 - b) + cielo * b, 0, 255).astype('uint8')
    # 150 px hacia arriba; desde los 800, el bosque se estira poco a poco hasta llegar al pie.
    y = np.arange(1280, dtype=np.float32)
    t = np.clip((y - 800) / 480, 0, 1)
    fy = np.where(y < 800, y + 150, 950 + 480 * t - 151 * t * t).astype(np.float32)
    x = np.arange(720, dtype=np.float32)
    return Image.fromarray(cv2.remap(a, np.tile(x, (1280, 1)), np.tile(fy[:, None], (1, 720)), cv2.INTER_CUBIC))


if __name__ == '__main__':
    que = sys.argv[1:] or ['equipo', 'cazadores', 'helicoptero']
    if 'equipo' in que:
        ruta = os.path.join(IMG, 'equipo.jpg')   # se rehace desde la ampliación: se puede repetir
        equipo(Image.open(ruta.replace('.jpg', '_1920.png'))).save(ruta, quality=93)
        print('equipo: la mesa alargada y la tapa sin letras')
    if {'cazadores', 'helicoptero'} & set(que):
        import onnxruntime as ort
        sys.path.insert(0, os.path.join(REPO, 'imagen'))
        from ampliar import ampliar, ruta_modelo
        s = ort.InferenceSession(ruta_modelo(), providers=['CPUExecutionProvider'])
        for nombre, hacer, sale in (('cazadores', cazadores, 'cazadores_cerca'), ('helicoptero', helicoptero, 'helicoptero_alto')):
            if nombre in que:
                im = ampliar(hacer(Image.open(os.path.join(IMG, nombre + '.png'))), s)
                im.resize((1080, 1920), Image.LANCZOS).save(os.path.join(IMG, sale + '.jpg'), quality=93)
                print(sale + ': hecha')
