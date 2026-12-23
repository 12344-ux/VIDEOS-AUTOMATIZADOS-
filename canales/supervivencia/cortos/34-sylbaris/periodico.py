"""
La portada del corto 34: una recreación de «Les Colonies», el periódico de Saint-Pierre, del 7 de mayo de 1902, la víspera de la erupción.
Solo se leen la cabecera y la fecha: los artículos son renglones grises, para no inventar lo que decía. Escribe periodico.jpg (1080 × 1920)
en salidas/, con las planchas.

  python3 canales/supervivencia/cortos/34-sylbaris/periodico.py
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, '..', '..', '..', '..', 'salidas', 'supervivencia', 'cortos', '34-sylbaris', 'img')
LETRA = '/usr/share/fonts/truetype/liberation/LiberationSerif-{}.ttf'
ANCHO, ALTO = 1240, 1700


def hoja(rng):
    im = Image.new('L', (ANCHO, ALTO), 255)
    d = ImageDraw.Draw(im)
    f = lambda n, t='Bold': ImageFont.truetype(LETRA.format(t), n)
    centro = lambda y, t, fu: d.text((ANCHO / 2, y), t, font=fu, fill=26, anchor='mm')
    d.line((60, 62, ANCHO - 60, 62), fill=40, width=3)
    centro(100, 'SAINT-PIERRE  ·  MARTINIQUE', f(34, 'Regular'))
    centro(214, 'LES COLONIES', f(158))
    for y in (312, 320, 378):
        d.line((60, y, ANCHO - 60, y), fill=40, width=3 if y != 320 else 1)
    centro(350, 'Mercredi 7 mai 1902', f(42, 'Italic'))
    n, hueco = 4, 26
    col = (ANCHO - 120 - hueco * (n - 1)) / n
    for c in range(n):
        x, y = 60 + c * (col + hueco), 412
        if c:
            d.line((x - hueco / 2, 404, x - hueco / 2, ALTO - 70), fill=120, width=2)
        while y < ALTO - 90:
            if rng.random() < 0.10 or y == 412:                      # un titular: dos rayas gruesas
                for k in (0, 1):
                    a = col * rng.uniform(0.62, 0.95)
                    d.rectangle((x + (col - a) / 2, y, x + (col + a) / 2, y + 11), fill=70)
                    y += 25
                y += 12
            for _ in range(int(rng.integers(5, 12))):                 # un párrafo: renglones de palabras
                px = x + (18 if _ == 0 else 0)
                while px < x + col - 14:
                    a = min(rng.uniform(12, 52), x + col - px)
                    d.rectangle((px, y, px + a, y + 5), fill=int(rng.integers(105, 150)))
                    px += a + 8
                y += 14
                if y > ALTO - 90:
                    break
            y += 11
    return im.filter(ImageFilter.GaussianBlur(0.8))


def main():
    rng = np.random.default_rng(1902)
    tinta = np.asarray(hoja(rng), dtype=np.float32) / 255
    ruido = lambda k, s: np.asarray(Image.fromarray((rng.random((ALTO // k + 2, ANCHO // k + 2)) * 255).astype(np.uint8)).resize((ANCHO, ALTO), Image.BICUBIC).filter(ImageFilter.GaussianBlur(s)), dtype=np.float32) / 255 - 0.5
    y, x = np.mgrid[0:ALTO, 0:ANCHO].astype(np.float32)
    borde = np.minimum(np.minimum(x, ANCHO - x), np.minimum(y, ALTO - y))
    luz = 0.93 + 0.22 * ruido(90, 12) + 0.10 * ruido(6, 1) + 0.05 * (rng.random((ALTO, ANCHO)) - 0.5) - 0.20 * np.exp(-borde / 46)
    luz -= 0.10 * np.exp(-((y - ALTO * 0.5) / 7) ** 2) - 0.05 * np.exp(-((y - ALTO * 0.5 - 14) / 10) ** 2)      # el pliegue
    papel = np.array([226, 210, 176], np.float32)[None, None] * luz[..., None]
    tono = tinta[..., None] * (0.92 + 0.08) + (1 - tinta[..., None]) * 0.0
    rgb = papel * (0.16 + 0.84 * tono)
    pagina = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('RGBA')
    mesa = np.asarray(Image.fromarray((rng.random((7, 1500)) * 255).astype(np.uint8)).resize((1080, 1920), Image.BICUBIC).rotate(90, expand=True).resize((1080, 1920)), dtype=np.float32) / 255
    fondo = Image.fromarray(np.clip(np.array([64, 44, 30], np.float32)[None, None] * (0.55 + 0.75 * mesa[..., None]), 0, 255).astype(np.uint8)).convert('RGBA')
    pagina = pagina.resize((1000, round(1000 * ALTO / ANCHO)), Image.LANCZOS).rotate(3.2, expand=True, resample=Image.BICUBIC)
    px, py = (1080 - pagina.width) // 2 + 6, 560
    sombra = Image.new('RGBA', fondo.size, (0, 0, 0, 0))
    sombra.paste((0, 0, 0, 190), (px + 14, py + 26), pagina.split()[3])
    fondo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)))
    fondo.alpha_composite(pagina, (px, py))
    a = np.asarray(fondo.convert('RGB'), dtype=np.float32)
    yy, xx = np.mgrid[0:1920, 0:1080].astype(np.float32)
    foco = np.clip(1.16 - 0.75 * (((xx - 520) / 1050) ** 2 + ((yy - 860) / 1200) ** 2), 0.25, 1.2)[..., None]            # una lámpara desde arriba
    a = a * foco * np.array([1.05, 0.98, 0.88], np.float32) + rng.normal(0, 4, a.shape)
    os.makedirs(SALIDA, exist_ok=True)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(SALIDA, 'periodico.jpg'), quality=93)
    print('periodico.jpg')


if __name__ == '__main__':
    main()
