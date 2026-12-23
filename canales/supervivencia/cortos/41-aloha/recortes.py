"""
Retoques de las planchas del corto 41, sobre el PNG de FLUX y antes de ampliarlo (la original queda en salidas/…/41-aloha/flux/):

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/41-aloha/recortes.py techo puerta flor vuelta viento arrastra cinturon busqueda remaches

techo (la portada): al fondo del pasillo salió la cola del avión, con un mástil y la boca de un motor. Los pasajeros miran hacia delante: allí va la parte de
delante, que conservó el techo, con la puerta de la cabina.
puerta: la pasajera salió descalza. Unos zapatos bajos, oscuros.
flor: salió naranja; es la flor roja que Clarabelle lleva en el pelo en la plancha «flores».
vuelta: los asientos que ve el piloto salieron vacíos, y a bordo siguen todos los pasajeros: cabezas por encima de los respaldos, con el pelo al viento.
viento: salió con el techo puesto. Cielo en su lugar, con las nubes corriendo, el borde de la chapa rota y los papeles por delante.
arrastra: a la mano izquierda le faltaba un dedo (es la otra, en espejo) y se le adivinaba la cara (en sombra: a la gente real no se la enseñamos).
cinturon: la luz, solo en la hebilla.
busqueda: una mancha morada en el helicóptero.
remaches: la fila por la que corre la grieta, más abajo que la pregunta del final.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoque import Corto, grano, mezcla, poligono, rellena  # noqa: E402

C = Corto('41-aloha')


def techo():
    f = C.original('techo').astype(np.float32)
    forma, (yy, xx) = f.shape[:2], np.mgrid[0:f.shape[0], 0:f.shape[1]].astype(np.float32)
    entero = f.copy()
    # 1. El mástil: cielo de lado a lado.
    palo = poligono(forma, [(367, 312), (391, 312), (392, 512), (366, 512)]) > 0.5
    f = mezcla(f, rellena(f, palo, np.zeros(forma, bool)) + grano(forma, 3.6, 1, 0.55), poligono(forma, [(369, 314), (389, 314), (390, 520), (368, 520)], 1.5))
    # 2. La cola: cielo hasta las cabezas (abajo no hay borde que copiar).
    pelo = lambda x: np.interp(x, [296, 310, 320, 326, 336, 346, 354, 362, 368, 392, 398, 405, 412, 422, 432, 441, 450], [600, 597, 589, 583, 583, 588, 593, 596, 603, 603, 595, 587, 584, 583, 589, 597, 603])
    izq, der = [(276, 536), (292, 560), (305, 566), (312, 575), (313, 600)], [(446, 603), (433, 590), (436, 578), (446, 566), (460, 556), (474, 540), (484, 531)]
    zona = poligono(forma, [(286, 508), (300, 506), (470, 506), (484, 520)] + der[::-1] + [(x, pelo(x)) for x in range(446, 312, -4)] + izq[::-1]) > 0.5
    f = mezcla(f, rellena(f, zona, (yy > pelo(xx) - 2) | (yy > 532)) + grano(forma, 3.6, 2, 0.55), zona.astype(np.float32))
    # 3. La parte de delante: un arco de chapa rota y, dentro, el mamparo y la puerta de la cabina.
    a = np.linspace(np.pi, 2 * np.pi, 90)
    rot = np.random.default_rng(5).normal(0, 1, 90)
    r = 1 + 0.018 * np.convolve(rot, np.ones(3) / 3, 'same') + 0.02 * np.abs(np.sin(a * 9))
    arco = lambda rx, ry, k=1: [(378 + rx * np.cos(t) * q, 604 + ry * np.sin(t) * q) for t, q in zip(a, r if k else np.ones(90))] + [(378 + rx, 610), (378 - rx, 610)]
    luz = np.clip(0.93 + (378 - xx) / 420 + (560 - yy) / 600, 0.76, 1.08)[..., None]
    chapa = np.array([186, 212, 220], np.float32) * luz
    f = mezcla(f, chapa + grano(forma, 4, 3, 0.6), poligono(forma, arco(67, 88), 0.8))
    f = mezcla(f, np.array([40, 46, 46], np.float32), poligono(forma, arco(61.5, 80), 0.7))
    dentro = np.array([92, 112, 120], np.float32) * np.clip(1.15 - (604 - yy) / 150 + (xx - 378) / 500, 0.4, 1.2)[..., None]
    f = mezcla(f, dentro + grano(forma, 3.5, 4, 0.6), poligono(forma, arco(59, 76, 0), 0.8))
    f = mezcla(f, np.array([132, 152, 158], np.float32), poligono(forma, [(360, 545), (397, 545), (397, 612), (360, 612)], 0.8))
    f = mezcla(f, np.array([34, 38, 36], np.float32) + grano(forma, 3, 6, 0.6), poligono(forma, [(363, 548), (394, 548), (394, 614), (363, 614)], 0.7))
    # 4. Las cabezas y el pasillo, por delante.
    f = mezcla(f, entero, poligono(forma, [(x, pelo(x)) for x in range(296, 452, 2)] + [(452, 700), (296, 700)], 0.9))
    C.guarda('techo', f)


def puerta():
    f = C.original('puerta').astype(np.float32)
    forma = f.shape[:2]
    for p in ([(188, 622), (215, 640), (238, 680), (262, 700), (300, 694), (340, 690), (347, 740), (338, 778), (300, 786), (260, 774), (223, 734), (194, 686), (184, 650)],
              [(436, 700), (470, 706), (505, 704), (530, 684), (560, 648), (594, 634), (592, 664), (568, 702), (550, 747), (542, 792), (505, 806), (466, 803), (440, 788), (434, 740)]):
        p = np.array(p, np.float32) / 4 + (250, 1040)
        y0, y1 = p[:, 1].min(), p[:, 1].max()
        tono = np.array([20, 22, 30], np.float32) * (1.25 - 0.55 * (np.arange(forma[0], dtype=np.float32)[:, None, None] - y0) / (y1 - y0))
        f = mezcla(f, tono + grano(forma, 5, 7, 0.7), poligono(forma, p, 0.7))
    C.guarda('puerta', f)


def flor():
    f = C.original('flor').astype(np.float32)
    b, g, r = cv2.split(cv2.GaussianBlur(f, (0, 0), 1.5))
    m = np.clip((r - 1.12 * g - 0.25 * b) / 30, 0, 1)[..., None]                        # lo que tira a rojo: los pétalos
    C.guarda('flor', mezcla(f, f * np.array([0.95, 0.52, 0.98], np.float32), m))


def vuelta():
    f = C.original('vuelta').astype(np.float32)
    forma, entero = f.shape[:2], f.copy()
    yy, xx = np.mgrid[0:forma[0], 0:forma[1]].astype(np.float32)
    a4 = lambda pts: [(260 + x / 4, 620 + y / 4) for x, y in pts]                        # medido sobre el recorte (260, 620) ampliado 4 veces
    # De la fila del fondo a la de delante: centro y radio de la cabeza, pelo (BGR), y el borde de arriba del asiento que la tapa.
    for i, (cx, cy, r, pelo, borde) in enumerate([
            (664, 634, 38, (50, 58, 58), [(590, 628), (640, 632), (670, 662), (690, 720), (700, 800)]),
            (1020, 628, 38, (44, 50, 46), [(972, 780), (985, 692), (1010, 654), (1050, 644)]),
            (552, 582, 50, (42, 48, 46), [(480, 578), (550, 590), (580, 630), (592, 700), (600, 800)]),
            (1086, 592, 48, (62, 82, 92), [(1044, 780), (1052, 684), (1080, 624), (1130, 602), (1200, 594)]),
            (398, 590, 64, (96, 108, 104), [(300, 604), (330, 628), (400, 638), (450, 644), (490, 668), (515, 722), (530, 800)]),
            (1156, 604, 58, (36, 44, 44), [(1086, 800), (1092, 722), (1120, 662), (1170, 638), (1266, 628)]),
            (222, 622, 78, (34, 42, 40), [(148, 658), (200, 662), (250, 692), (300, 748), (340, 812)]),
            (1216, 630, 66, (42, 56, 66), [(1130, 800), (1140, 732), (1180, 672), (1262, 644)])]):
        az = np.random.default_rng(40 + i)
        ang = np.linspace(0, 2 * np.pi, 60, endpoint=False)
        mechon = np.abs(np.convolve(np.tile(az.normal(0, 1, 60), 3), [0.25, 0.5, 0.25], 'same')[60:120]) * np.clip(-np.sin(ang) + 0.25, 0, 1)
        k = r * (0.96 + 0.17 * mechon + 0.03 * np.sin(2 * ang + i))
        m = poligono(forma, a4([(cx + 0.95 * q * np.cos(t) + 0.20 * r * h, cy + 1.08 * q * np.sin(t)) for q, t, h in zip(k, ang, mechon)]), 1.1)
        X, Y = (xx - 260) * 4, (yy - 620) * 4
        hebra = np.interp(((X - cx) / r + 0.35 * ((Y - cy) / r) ** 2) * 14, np.arange(-40, 40), cv2.GaussianBlur(az.normal(0, 1, (1, 80)), (3, 1), 0)[0])
        luz = np.clip(0.86 + 0.09 * hebra + 1.5 * np.clip(((X - cx) ** 2 / 0.95 + (Y - cy) ** 2 / 1.17) / r ** 2 - 0.66, 0, 0.7) * np.clip((cy - Y) / r + 0.35, 0, 1), 0.5, 2.2)[..., None]
        lejos = np.clip((90 - r) / 170, 0.05, 0.3)
        color = np.array(pelo, np.float32) * luz * (1 - lejos) + np.array([170, 190, 170], np.float32) * lejos
        f = mezcla(f, color + grano(forma, 4, 50 + i, 0.45), m)
        asiento = borde + ([(borde[-1][0], 1100), (borde[0][0] - (40 if cx < 800 else 0), 1100)] if cx < 800 else [(1266, 1100), (borde[0][0], 1100)])
        f = mezcla(f, entero, poligono(forma, a4(asiento), 0.6))
    # El marco de la puerta, por delante de la fila más cercana.
    f = mezcla(f, entero, poligono(forma, a4([(0, 0), (150, 0), (150, 1120), (0, 1120)]), 0.5))
    f = mezcla(f, entero, poligono(forma, a4([(1284, 0), (1440, 0), (1440, 1120), (1264, 1120), (1264, 620)]), 0.5))
    C.guarda('vuelta', f)


def viento():
    f = C.original('viento').astype(np.float32)
    forma, entero = f.shape[:2], f.copy()
    yy, xx = np.mgrid[0:forma[0], 0:forma[1]].astype(np.float32)
    az = np.random.default_rng(11)
    # Lo que queda de las paredes: una línea rota por encima de las ventanillas.
    base = [(0, 372), (60, 392), (120, 420), (180, 444), (240, 464), (300, 486), (330, 488), (412, 482), (545, 482), (566, 460), (600, 436), (640, 414), (680, 390), (720, 362)]
    x = np.concatenate([[0], np.cumsum(az.choice([3, 5, 8, 13, 21, 30], 90, p=[0.24, 0.24, 0.2, 0.16, 0.1, 0.06]))]).astype(np.float32)
    x = np.append(x[x < 720], 720)
    y = np.interp(x, [p[0] for p in base], [p[1] for p in base])
    trozo = np.interp(x, np.arange(0, 760, 38), az.normal(0, 13, 20))                       # a trozos, más arriba o más abajo
    roto = np.where((x > 318) & (x < 540), 0, 1) * (trozo + az.normal(0, 4.5, len(x)))
    borde = list(zip(x, y + roto))
    cielo_ = poligono(forma, [(-5, -5)] + [(-5, borde[0][1])] + borde + [(725, borde[-1][1]), (725, -5)], 0.7)
    # El cielo: nubes estiradas que salen del punto de fuga.
    dx, dy = xx - 372, yy - 500
    ang, rho = np.arctan2(dy, dx), np.log(np.hypot(dx, dy * 1.15) + 12)
    nube = np.zeros(forma, np.float32)
    for k, (na, nr, peso) in enumerate([(26, 5, 0.55), (60, 9, 0.30), (150, 14, 0.15)]):
        ruido = cv2.GaussianBlur(np.random.default_rng(20 + k).random((64, 512)).astype(np.float32), (0, 0), 1.0)
        ruido = (ruido - ruido.mean()) / ruido.std()
        nube += peso * cv2.remap(ruido, ((ang + np.pi) / (2 * np.pi) * na * 2.2) % 500, (rho * nr) % 60, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    nube = np.clip(nube * 0.55 + 0.12 + 0.35 * np.clip((yy - 150) / 330, 0, 1), 0, 1) ** 1.3
    t = np.clip(yy / 480, 0, 1)[..., None]
    azul = np.array([112, 78, 34], np.float32) * (1 - t) + np.array([164, 146, 104], np.float32) * t
    cielo = azul * (1 - 0.82 * nube[..., None]) + np.array([206, 218, 212], np.float32) * 0.82 * nube[..., None]
    f = mezcla(f, cielo + grano(forma, 5, 12, 0.55), cielo_)
    # El canto de la chapa: un filo claro y, debajo, su sombra.
    sup = np.interp(xx[0], [b[0] for b in borde], [b[1] for b in borde])[None, :]
    lado = ((xx < 318) | (xx > 540)).astype(np.float32)
    filo = np.exp(-((yy - sup - 1.2) / 1.5) ** 2) * lado
    sombra = np.exp(-np.clip(yy - sup - 3, 0, 99) / 9) * (yy > sup + 2) * lado
    f = mezcla(f, f * 0.55, sombra * 0.75)
    f = mezcla(f, np.array([196, 212, 212], np.float32), filo * 0.9)
    # Por delante, los papeles y el pelo de la mujer.
    for p in ([(543, 183), (553, 158), (588, 157), (586, 185), (592, 215), (594, 238), (590, 255), (584, 268), (580, 260), (567, 258), (564, 240), (552, 212)],
              [(411, 246), (418, 233), (435, 224), (439, 211), (441, 226), (445, 238), (450, 249), (441, 256), (430, 268), (415, 263)],
              [(133, 424), (139, 400), (155, 378), (180, 352), (195, 340), (201, 352), (190, 368), (184, 378), (170, 394), (158, 402)],
              [(421, 412), (428, 420), (441, 420), (450, 437), (459, 455), (447, 461), (445, 480), (443, 518), (437, 516), (434, 462), (424, 436)],
              [(498, 418), (506, 428), (528, 433), (551, 433), (545, 470), (535, 515), (513, 575), (500, 560), (480, 553), (459, 554), (464, 515), (460, 505), (472, 488), (485, 455)]):
        f = mezcla(f, entero * 1.1, poligono(forma, p, 0.8))
    b, g, r = cv2.split(entero)
    pelo = np.clip((r - b - 14) / 22, 0, 1) * poligono(forma, [(170, 560), (176, 520), (300, 470), (312, 438), (384, 438), (384, 500), (420, 520), (420, 570)], 2)
    f = mezcla(f, entero, pelo)
    C.guarda('viento', f)


def arrastra():
    f = C.original('arrastra').astype(np.float32)
    forma = f.shape[:2]
    # La mano buena, en espejo y un poco girada alrededor de la muñeca: de (455, 1040) a (243, 1040).
    a = np.radians(4)
    M = np.array([[-np.cos(a), np.sin(a)], [np.sin(a), np.cos(a)]])
    M = np.hstack([M, (np.array([243, 1040]) - M @ np.array([455, 1040]))[:, None]])
    otra = cv2.warpAffine(f, M, (forma[1], forma[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    f = mezcla(f, otra, poligono(forma, [(221, 1030), (266, 1030), (274, 1052), (296, 1070), (300, 1118), (288, 1138), (262, 1149), (200, 1149), (176, 1136), (175, 1108), (203, 1072), (217, 1048)], 2.2))
    # La cara, en sombra.
    cara = poligono(forma, [(312, 660), (345, 662), (372, 690), (396, 724), (386, 752), (360, 764), (330, 762), (314, 742)], 5)
    cuello = poligono(forma, [(314, 742), (386, 752), (374, 776), (356, 792), (338, 786), (320, 762)], 5)
    f = mezcla(f, f * np.array([0.34, 0.27, 0.21], np.float32) + np.array([5, 5, 5], np.float32), cara)
    f = mezcla(f, f * 0.55, cuello * (1 - cara))
    C.guarda('arrastra', f)


def cinturon():
    f = C.original('cinturon').astype(np.float32)
    yy, xx = np.mgrid[0:f.shape[0], 0:f.shape[1]].astype(np.float32)
    luz = np.exp(-((xx - 360) / 440) ** 2 - ((yy - 560) / np.where(yy < 560, 230, 190)) ** 2)
    C.guarda('cinturon', f * (0.14 + 0.94 * luz)[..., None])


def busqueda():
    f = C.original('busqueda').astype(np.float32)
    forma = f.shape[:2]
    zona = poligono(forma, [(340, 382), (362, 382), (362, 408), (340, 408)])
    b, g, r = cv2.split(cv2.GaussianBlur(f, (0, 0), 0.8))
    morado = cv2.dilate(((np.maximum(b, r) - g > 14) & (b > g + 4) & (zona > 0.5)).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2)
    f = mezcla(f, rellena(f, morado > 0, np.zeros(forma, bool)) + grano(forma, 4, 3, 0.6), cv2.GaussianBlur(morado.astype(np.float32), (0, 0), 0.7))
    C.guarda('busqueda', f)


def remaches():
    f = C.original('remaches')
    C.guarda('remaches', np.vstack([f[70:0:-1], f[:-70]]))                              # arriba, en espejo: queda en sombra, bajo el rótulo


if __name__ == '__main__':
    for n in sys.argv[1:]:
        globals()[n]()
        print(n)
