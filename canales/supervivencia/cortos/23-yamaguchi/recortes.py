"""
Lo que se saca de las planchas del corto, después de la etapa `imagenes` de preparar-corto.sh y con el servidor de imágenes
apagado (con FLUX cargado, una segunda pasada de EDSR acabó con la memoria y el sistema cerró el servidor):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/23-yamaguchi/recortes.py [nombre…]

- Planos cercanos (RECORTES): cada uno se recorta de su plancha (720 × 1280) y se amplía con EDSR, una o dos veces. Acercar la
  cámara sobre la plancha ya ampliada los dejaba blandos.
- cielo: la plancha `avion` en dos capas, cielo.jpg (el cielo y los tejados, sin nada en el aire) y paracaidas_frente.png (con
  transparencia), para que el paracaídas caiga de verdad (escenas/avion.html).
- borrones: letras inventadas por FLUX, difuminadas en la plancha ya ampliada.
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
# nombre: (plancha, zoom, ox, oy), el mismo encuadre que `camara` = zoom con `origen` = ox oy.
RECORTES = {
    'hongo_cerca': ('hongo', 1.42, 0.50, 0.62),
    'jefe_cerca': ('jefe', 1.50, 0.60, 0.65),   # el subtítulo cae en la chaqueta, no en la venda blanca
    'jefe_ventana': ('jefe', 2.30, 0.66, 0.14),
    'casa_cerca': ('casa', 1.75, 0.50, 0.42),   # la cabeza queda debajo del subtítulo
}
BORRONES = {'tren': [(190, 831, 284, 852)]}   # la placa de la locomotora, (x0, y0, x1, y1) a 1080 × 1920
PARACAIDAS = (140, 430, 580, 965)             # el paracaídas y su carga en la plancha `avion`
NUDO = (353, 822)                             # donde se juntan las cuerdas
DESTELLO = (335, 175, 395, 240)               # el avión que pintó FLUX: un destello que no se entiende


def recorte(nombre, sesion):
    plancha, zoom, ox, oy = RECORTES[nombre]
    im = Image.open(os.path.join(IMG, plancha + '.png')).convert('RGB')
    (W, H), k = im.size, 1 - 1 / zoom
    caja = tuple(round(v) for v in (ox * k * W, oy * k * H, ox * k * W + W / zoom, oy * k * H + H / zoom))
    grande = ampliar(im.crop(caja), sesion)
    if grande.width < 950:   # la segunda pasada, solo si hace falta: gasta cuatro veces más memoria
        grande = ampliar(grande, sesion)
    grande.resize((1080, 1920), Image.LANCZOS).save(os.path.join(IMG, nombre + '.jpg'), quality=93)
    print(f'{nombre}: {plancha} {caja} → 1080 × 1920')


def cielo(sesion):
    from scipy import ndimage
    suave = ndimage.gaussian_filter
    im = np.asarray(Image.open(os.path.join(IMG, 'avion.png')).convert('RGB')).astype(float)
    H, W, _ = im.shape
    Y, X = np.mgrid[0:H, 0:W]
    dentro = [(X >= x0) & (X < x1) & (Y >= y0) & (Y < y1) for x0, y0, x1, y1 in (PARACAIDAS, DESTELLO)]
    libre = (Y < 860) & ~dentro[0] & ~dentro[1]   # cielo seguro: por encima de los tejados
    # El cielo es un degradado liso: un polinomio por color, lo que le falte tomado de alrededor y el grano de una zona limpia.
    x, y = X / W * 2 - 1, Y / H * 2 - 1
    M = np.stack([x**i * y**j for i in range(5) for j in range(5 - i)], -1)
    fondo = np.stack([M @ np.linalg.lstsq(M[libre], im[..., c][libre], rcond=None)[0] for c in range(3)], -1)
    peso = suave(libre.astype(float), 40) + 1e-4
    fondo += np.stack([suave((im - fondo)[..., c] * libre, 40) / peso for c in range(3)], -1)
    resto = im - fondo
    x0, y0, x1, y1 = PARACAIDAS
    d = suave(np.abs(resto).max(-1), 0.7)

    def mayor(m):   # la mancha más grande, con sus huecos rellenos: sin las motas del grano
        m = ndimage.binary_opening(ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=4)), iterations=2)
        g, n = ndimage.label(m)
        return g == 1 + np.argmax(ndimage.sum(m, g, range(1, n + 1)))
    tela = mayor((d > 26) & dentro[0] & (Y < NUDO[1] - 60))
    carga = mayor((d > 30) & dentro[0] & (Y > NUDO[1] - 4) & (abs(X - NUDO[0]) < 14))
    # El cielo sin nada en el aire: solo se repinta lo que ocupaban (con las cuerdas), con el borde fundido.
    tapa = tela | ((d > 9) & (dentro[0] | dentro[1])) | ((abs(X - NUDO[0] - 12) < 20) & (Y > 940) & (Y < 1010)) | (dentro[0] & (Y > 600) & (abs(X - NUDO[0]) < 30 + 0.9 * np.clip(NUDO[1] - Y, 0, None)))
    tapa = np.clip(suave(ndimage.binary_dilation(tapa, iterations=9).astype(float), 3), 0, 1)[..., None]
    grano = np.tile(np.concatenate([resto[5:165], resto[5:165][::-1]]), (1 + H // 320, 1, 1))[:H]
    limpio = im * (1 - tapa) + (fondo + grano - suave(grano, (12, 12, 0))) * tapa
    ampliar(Image.fromarray(np.clip(limpio, 0, 255).astype('uint8')), sesion).resize((1080, 1920), Image.LANCZOS).save(
        os.path.join(IMG, 'cielo.jpg'), quality=93)
    # El paracaídas: la tela y la carga, recortadas; las cuerdas de FLUX, finas y a medias, se dibujan otra vez.
    caja = np.s_[y0:y1, x0:x1]
    a = suave(ndimage.binary_erosion(tela | carga, iterations=1).astype(float), 0.8)[caja]
    p, b = im[caja], fondo[caja]
    color = np.where(a[..., None] > 0.05, (p - (1 - a[..., None]) * b) / np.maximum(a[..., None], 0.05), p)
    capa = ampliar(Image.fromarray(np.clip(color, 0, 255).astype('uint8')), sesion)
    alfa = ampliar(Image.fromarray((np.repeat(a[..., None], 3, -1) * 255).astype('uint8')), sesion).convert('L')
    capa.putalpha(alfa)
    k, n = 2, 4   # la capa va al doble de la plancha; las cuerdas se dibujan 4 veces más grandes y se reducen
    hilos = Image.new('L', (capa.width * n, capa.height * n), 0)
    g = ImageDraw.Draw(hilos)
    columnas = np.where(tela.any(0))[0]
    for q in np.linspace(columnas[0] + 12, columnas[-1] - 12, 15).round().astype(int):
        bajo = np.where(tela[:, q])[0][-1] - 4
        g.line([((q - x0) * k * n, (bajo - y0) * k * n), ((NUDO[0] - x0) * k * n, (NUDO[1] - y0) * k * n)], fill=165, width=round(2.0 * n))
    todo = Image.new('RGBA', capa.size, (214, 224, 222, 255))
    todo.putalpha(hilos.resize(capa.size, Image.LANCZOS))
    # El gancho que une el nudo con la carga.
    gancho = Image.new('L', hilos.size, 0)
    g, cx, cy = ImageDraw.Draw(gancho), (NUDO[0] - x0) * k * n, (NUDO[1] - y0) * k * n
    g.line([(cx, cy), (cx, (np.where(carga.any(1))[0][0] + 3 - y0) * k * n)], fill=255, width=round(3.4 * n))
    g.ellipse([cx - 5 * n, cy - 7 * n, cx + 5 * n, cy + 9 * n], fill=255)
    hierro = Image.new('RGBA', capa.size, (62, 68, 58, 255))
    hierro.putalpha(gancho.resize(capa.size, Image.LANCZOS))
    todo.alpha_composite(hierro)
    todo.alpha_composite(capa)
    todo.save(os.path.join(IMG, 'paracaidas_frente.png'))
    print(f'cielo.jpg y paracaidas_frente.png ({todo.width} × {todo.height})')


def borrones():
    for nombre, cajas in BORRONES.items():
        ruta = os.path.join(IMG, nombre + '.jpg')
        im = Image.open(ruta).convert('RGB')
        for c in cajas:
            im.paste(im.crop(c).filter(ImageFilter.GaussianBlur(14)), c)
        im.save(ruta, quality=95)
        print(f'{nombre}: difuminado {cajas}')


if __name__ == '__main__':
    import onnxruntime as ort
    s = ort.InferenceSession(ruta_modelo(), providers=['CPUExecutionProvider'])
    for que in sys.argv[1:] or [*RECORTES, 'cielo', 'borrones']:
        borrones() if que == 'borrones' else cielo(s) if que == 'cielo' else recorte(que, s)
