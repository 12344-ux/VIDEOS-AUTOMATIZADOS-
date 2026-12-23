"""
Retoques de las planchas del corto 36, antes de ampliarlas (salidas/supervivencia/cortos/36-packard/img/; la original queda en img/crudas/).

  gancho    sube 150 px: el buzo quedaba justo detrás del subtítulo; por abajo, la mandíbula sigue en espejo y se funde a negro
  ataque    sube 130 px, por lo mismo: el subtítulo le caía en la cabeza
  buzo      la capucha de neopreno (salió con el pelo al aire, y en la boca de la ballena la lleva)
  escupe    salió con tres piernas: se borra la de la izquierda con la bruma de al lado
  flota     los brazos al aire: se le ponen las mangas del kayak
  kayak     salió con dos franjas negras, como una película: se amplía, el cielo sigue por arriba y la proa, por abajo

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/36-packard/recortes.py [plancha…]
"""
import os
import shutil
import sys

import cv2
import numpy as np

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')
IMG = os.path.join(REPO, 'salidas', 'supervivencia', 'cortos', '36-packard', 'img')


def gancho(im, n=150, k=340):
    abajo = cv2.GaussianBlur(im[-n:][::-1], (0, 0), 5) + (im - cv2.GaussianBlur(im, (0, 0), 2))[-n:]
    im = np.concatenate([im[n:], abajo])
    im[-k:] *= (1 - 0.94 * np.linspace(0, 1, k) ** 0.8)[:, None, None]
    return im


def buzo(im):
    # El pelo, por su forma, más oscuro y sin color; un borde de goma por la cara y por el cuello
    m = np.zeros(im.shape[:2], np.float32)
    pelo = np.array([[370, 398], [366, 372], [376, 354], [396, 342], [420, 338], [446, 342], [470, 352], [486, 370], [496, 396], [493, 412], [484, 430], [470, 446], [452, 452],
                     [440, 470], [432, 486], [404, 470], [384, 446], [372, 424]], np.int32)
    cv2.fillPoly(m, [pelo], 1.0, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.6)[:, :, None]
    gris = cv2.GaussianBlur(im, (0, 0), 3.2).mean(axis=2, keepdims=True)
    luz = np.clip((gris - 22) / 120, 0, 1)
    goma = np.concatenate([18 + 44 * luz, 18 + 46 * luz, 15 + 42 * luz], axis=2) + 0.35 * (im - cv2.GaussianBlur(im, (0, 0), 1.2))
    im = im * (1 - m) + goma * m
    cv2.polylines(im, [np.array([[488, 420], [478, 438], [464, 450]], np.int32)], False, (40, 44, 40), 2, cv2.LINE_AA)
    return im


def escupe(im):
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array([[280, 474], [304, 457], [320, 466], [334, 492], [346, 508], [356, 520], [357, 534], [361, 545], [359, 556], [355, 573], [346, 566], [334, 540],
                               [320, 520], [300, 503], [283, 488]], np.int32)], 255)
    u8 = np.clip(im, 0, 255).astype(np.uint8)
    otro = cv2.warpAffine(u8, np.float32([[1, 0, 84], [0, 1, -6]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT)   # la bruma de 84 px a la izquierda
    # el borde que toca la otra pierna no entra en la cuenta de la luz: la bruma manda en todo el contorno
    base = u8.copy()
    junto = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0
    base[junto & (np.arange(im.shape[1])[None, :] > 350)] = otro[junto & (np.arange(im.shape[1])[None, :] > 350)]
    x, y, w, h = cv2.boundingRect(m)
    listo = cv2.seamlessClone(otro, base, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)
    a = cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), 0.8)[..., None]
    return im * (1 - a) + listo.astype(np.float32) * a


def kayak(im, k=1.2, arriba=110, pie=130):
    cuadro = cv2.resize(im[200:1067], None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[:, 62:782]
    grano = lambda n: (im - cv2.GaussianBlur(im, (0, 0), 2))[220:220 + n]
    cielo = cv2.GaussianBlur(cuadro[:260][::-1], (0, 0), 16)[-arriba:] + grano(arriba)
    abajo = 1280 - arriba - (len(cuadro) - pie)
    proa = cv2.resize(cuadro[-pie:], (720, abajo), interpolation=cv2.INTER_CUBIC)
    todo = np.concatenate([cielo, cuadro[:-pie], proa])
    # la costura del cielo, fundida
    b = cv2.GaussianBlur(todo, (0, 0), 12)
    a = np.exp(-((np.arange(1280) - arriba) / 22.0) ** 2)[:, None, None]
    return todo * (1 - a) + (b + (todo - cv2.GaussianBlur(todo, (0, 0), 2))) * a



def flota(im):
    """Las mangas: en la plancha del kayak las lleva largas y aquí salió con los brazos al aire."""
    m = np.zeros(im.shape[:2], np.float32)
    for pol in ([(655, 345), (700, 340), (790, 378), (858, 362), (886, 408), (830, 455), (735, 474), (690, 492), (664, 440)],
                [(150, 470), (280, 398), (345, 380), (382, 378), (404, 480), (385, 600), (330, 584), (300, 520), (150, 520)]):
        cv2.fillPoly(m, [np.int32([(190 + x / 3, 570 + y / 3) for x, y in pol])], 1.0)
    m = cv2.GaussianBlur(m, (0, 0), 1.1)[..., None]
    luz = im @ np.float32([0.114, 0.587, 0.299])
    luz = np.minimum(luz, 96 + 0.45 * np.maximum(0, luz - 96))[..., None]            # tela, no piel mojada
    return im * (1 - m) + luz * np.float32([0.44, 0.86, 1.52]) * 1.1 * m


ARREGLOS = {'gancho': gancho, 'ataque': lambda im: gancho(im, 130, 200), 'buzo': buzo, 'escupe': escupe, 'kayak': kayak, 'flota': flota}


def main():
    os.makedirs(os.path.join(IMG, 'crudas'), exist_ok=True)
    for n in sys.argv[1:] or ARREGLOS:
        png, cruda = os.path.join(IMG, n + '.png'), os.path.join(IMG, 'crudas', n + '.png')
        if not os.path.exists(cruda):
            shutil.copy2(png, cruda)
        im = ARREGLOS[n](cv2.imread(cruda).astype(np.float32))
        cv2.imwrite(png, np.clip(im, 0, 255).astype(np.uint8))
        for sufijo in ('_1920.png', '.jpg'):   # la ampliación vieja, si la hay
            if os.path.exists(os.path.join(IMG, n + sufijo)):
                os.remove(os.path.join(IMG, n + sufijo))
        print('retocada', n)


if __name__ == '__main__':
    main()
