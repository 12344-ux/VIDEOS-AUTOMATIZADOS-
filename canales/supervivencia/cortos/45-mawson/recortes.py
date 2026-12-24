#!/usr/bin/env python3
"""
Los retoques de las planchas de Mawson. Con el python de FastSD (lleva OpenCV) y antes de ampliar:

  ~/herramientas-videos/fastsdcpu/env/bin/python canales/supervivencia/cortos/45-mawson/recortes.py ninnis ninnis_vacia hueco llaman uno grasa mitones corren silueta

ninnis:       la cara, dentro de la capucha, en sombra (en el canal no se ven), y la lona verde del trineo, que parecía de ahora, en caqui.
ninnis_vacia: el mismo sitio sin él, sin los perros, sin el trineo y sin la sombra de todos: «Y Ninnis ya no está».
hueco:        la luz naranja, más cerca de la de Ninnis: es el mismo sitio, dos segundos después.
llaman:       dos botas de más (el de la derecha tenía tres piernas).
uno:          las huellas de delante: por ahí todavía no ha pasado nadie.
grasa:        las vendas quedaban detrás del subtítulo: todo, 95 px más arriba.
mitones:      una segunda cuerda y otro hoyo, que se iban al horizonte.
corren:       el pantalón del de en medio parecía un vaquero de ahora: en lana marrón.
silueta:      el trineo le salió con ruedas, como un carrito: fuera (el cielo y la nieve, por separado; la bota que tapaba, la otra en espejo).
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'comun'))
from retoques import Planchas, fondo, grano, mascara, quita, sube   # noqa: E402

P = Planchas(__file__)


def ninnis():
    im = P.cruda('ninnis').astype(np.float32)
    cara = mascara(im.shape, [(291, 541), (297, 531), (311, 527), (325, 531), (332, 542), (332, 553), (325, 561), (313, 566), (300, 561), (292, 551)], 2.6)
    im = im * (1 - cara) + (cv2.GaussianBlur(im, (0, 0), 11) * 0.30 + grano(im.shape, 1.6)) * cara          # la sombra de la capucha, sin facciones
    zona = mascara(im.shape, [(392, 514), (548, 514), (578, 545), (576, 602), (545, 598), (535, 560), (392, 552)], 2.0)[:, :, 0]
    b, g, r = cv2.split(im)
    luz = 0.2 * b + 0.55 * g + 0.25 * r
    verde = np.clip(((np.maximum(b, g) - r) / (luz + 12) - 0.27) / 0.10, 0, 1) * zona                          # la lona; el cielo, menos verde, no entra
    P.guarda('ninnis', im * (1 - verde[:, :, None]) + np.stack([luz * 0.70, luz * 0.88, luz * 1.02], 2) * verde[:, :, None])


def ninnis_vacia():
    im = cv2.imread(P.dir + 'ninnis.png').astype(np.float32)
    H, W = im.shape[:2]
    todo = [(-40, 742), (140, 722), (222, 706), (218, 640), (236, 575), (262, 480), (350, 476), (372, 520), (392, 500), (556, 498), (592, 540), (612, 680), (660, 676), (660, 800), (650, 860), (590, 884), (572, 950), (450, 1000),
            (120, 1004), (-40, 985)]
    m = mascara(im.shape, todo, 0.6)[:, :, 0]
    base = fondo(im, m)
    # Y encima, la textura de la nieve de al lado: lejos, la de la izquierda; en medio y cerca, la del primer plano (sin las patas: por debajo de la fila 1000)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    toma = lambda t, sx, sy: cv2.remap(t, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)   # noqa: E731
    paso = lambda a, b: np.clip((y - a) / (b - a), 0, 1)[:, :, None]                                    # noqa: E731
    fina, gruesa = im - cv2.GaussianBlur(im, (0, 0), 14), im - cv2.GaussianBlur(im, (0, 0), 34)
    u = np.clip((x - 390) / 60, 0, 1)[:, :, None]
    lejos = toma(fina, np.maximum(np.where(x > 214, 428 - x, x), 0), y) * (1 - u) + toma(fina, np.minimum(x - 390, 212), y) * u
    medio = toma(fina, 719 - x * 1.1, 1000 + (y - 600) * 1.35)
    cerca = toma(gruesa, 40 + x / 0.9, 1278 - (1005 - y) / 0.95)
    nieve = base + (lejos * (1 - paso(600, 670)) + medio * paso(600, 670) * 0.75) * (1 - paso(742, 800)) + cerca * paso(742, 800)
    a = cv2.GaussianBlur(m, (0, 0), 5)[:, :, None]
    P.guarda('ninnis_vacia', im * (1 - a) + (nieve + grano(im.shape, 1.5, 45)) * a)


def tono(im, modelo, cuanto):
    """Los colores (no la luz) de im, acercados a los de modelo: media y dispersión en Lab."""
    a, b = (cv2.cvtColor((x / 255).astype(np.float32), cv2.COLOR_BGR2Lab) for x in (im, modelo))
    for c in (1, 2):
        otro = (a[:, :, c] - a[:, :, c].mean()) * (b[:, :, c].std() / a[:, :, c].std()) + b[:, :, c].mean()
        a[:, :, c] += (otro - a[:, :, c]) * cuanto
    return cv2.cvtColor(a, cv2.COLOR_Lab2BGR) * 255


def hueco():
    P.guarda('hueco', tono(P.cruda('hueco'), cv2.imread(P.dir + 'ninnis_vacia.png'), 0.6))


def llaman():
    pierna_i = [(345, 850), (482, 850), (476, 930), (461, 955), (467, 1000), (474, 1030), (460, 1056), (460, 1168), (383, 1168), (383, 1062), (371, 1032), (353, 960)]
    pierna_d = [(480, 850), (640, 850), (658, 940), (704, 985), (698, 1064), (664, 1064), (640, 1034), (588, 1018), (566, 996), (549, 940), (510, 890)]
    im = quita(P.cruda('llaman'), [(258, 1012), (264, 984), (290, 972), (330, 970), (354, 976), (366, 1000), (371, 1032), (362, 1050), (361, 1100), (348, 1126), (330, 1137), (310, 1128), (292, 1116), (290, 1078), (276, 1070), (258, 1048)],
               -10, 140, [pierna_i])
    im = quita(im, [(456, 962), (466, 938), (494, 927), (526, 930), (548, 940), (556, 965), (552, 990), (545, 1008), (546, 1030), (554, 1055), (562, 1085), (578, 1108), (587, 1130), (574, 1144), (545, 1148), (522, 1138), (506, 1118), (498, 1090), (488, 1064),
                    (474, 1046), (473, 1030), (466, 1000), (461, 975)], 110, 135, [pierna_i, pierna_d])
    P.guarda('llaman', im)


def uno():
    huellas = [(350, 508), (366, 430), (380, 320), (394, 225), (422, 176), (408, 128), (396, 60), (412, 40), (440, 100), (448, 140), (462, 156), (440, 215), (424, 320), (412, 430), (402, 508), (388, 518), (366, 513)]
    hombre = [(326, 700), (326, 560), (340, 524), (354, 504), (384, 504), (398, 540), (400, 600), (396, 700)]
    P.guarda('uno', quita(P.cruda('uno'), huellas, 96, 0, ajeno=[hombre], textura=18))


def grasa():
    P.guarda('grasa', sube(P.cruda('grasa'), 95, 1090))


def mitones():
    cuerda = [(338, 418), (352, 392), (384, 345), (386, 262), (328, 222), (320, 158), (350, 92), (370, -5), (540, -5), (560, 130), (590, 190), (520, 232), (470, 256), (462, 292), (440, 330), (412, 362), (378, 400), (368, 422)]
    borde = [(300, 412), (420, 412), (420, 520), (300, 520)]
    P.guarda('mitones', quita(P.cruda('mitones'), cuerda, -215, 0, ajeno=[borde], textura=16, borde=5))


def corren():
    im = P.cruda('corren').astype(np.float32)
    m = mascara(im.shape, [(288, 960), (300, 925), (340, 905), (412, 900), (418, 960), (410, 1030), (396, 1085), (380, 1120), (344, 1130), (326, 1165), (316, 1130), (306, 1080), (292, 1010)], 2.5)
    luz = (im @ np.float32([0.2, 0.55, 0.25]))[:, :, None]
    azul = np.clip((im[:, :, :1] - im[:, :, 2:] + 14) / 16, 0, 1)                # la nieve de detrás, clara, no entra
    a = m * azul * np.clip((120 - luz) / 30, 0, 1)
    P.guarda('corren', im * (1 - a) + luz * np.float32([0.50, 0.68, 0.84]) * a)


def silueta():
    im = P.cruda('silueta').astype(np.float32)
    y, x = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
    carro = [(50, 1112), (64, 1080), (98, 1030), (90, 960), (116, 880), (126, 810), (152, 802), (254, 818), (274, 850), (284, 905), (330, 930), (332, 1110)]
    piernas = [(262, 740), (490, 740), (490, 1000), (484, 1076), (268, 1076), (262, 930), (272, 900)]
    ventana = mascara(im.shape, [(158, 860), (240, 860), (246, 880), (246, 910), (156, 910)], 3)[:, :, 0]             # por dentro del carro se ve el cielo de verdad
    m, p = mascara(im.shape, carro, 2.5)[:, :, 0] * (1 - ventana), mascara(im.shape, piernas, 1.5)[:, :, 0]
    m = np.where(y > 1066, cv2.GaussianBlur(m, (0, 0), 6), m)
    # el cielo, fila a fila: del borde del carro al resplandor (el de encima, el de dentro y, más abajo, el de entre las piernas), con el grano del cielo de al lado
    fila = np.arange(im.shape[0])
    orilla = np.interp(fila, [790, 812, 880, 960, 1030, 1080], [116, 114, 106, 80, 86, 54])
    izq = np.stack([im[k, int(o) - 16:int(o) - 2].mean(0) for k, o in enumerate(orilla)])
    luz = np.stack([np.interp(fila, np.r_[700:812, 850:908, 935:1012], np.r_[im[700:812, 256:264, c].mean(1), im[850:908, 232:242, c].mean(1), im[935:1012, 377:384, c].mean(1)]) for c in range(3)], 1)
    izq, luz = (cv2.GaussianBlur(v.astype(np.float32)[:, None], (1, 0), sigmaX=0.1, sigmaY=6) for v in (izq, luz))
    o = orilla.astype(np.float32)[:, None]
    u = np.clip((x - o) / (246 - o), 0, 1)[:, :, None]
    lado = np.abs((x - o) % (2 * (o - 12)) - (o - 12))                                                                # ida y vuelta por el cielo de la izquierda
    cielo = izq + (luz - izq) * u * u * (3 - 2 * u) + cv2.remap(im - cv2.GaussianBlur(im, (0, 0), 7), lado.astype(np.float32), y, cv2.INTER_LINEAR)
    # la nieve: oscura, con una franja clara al fondo, a contraluz
    horizonte = 1059 - (x - 60) * 0.107 + 2.0 * np.sin(x / 17) + 1.2 * np.sin(x / 6.1)
    fina = (im - cv2.GaussianBlur(im, (0, 0), 14))[np.minimum(y + 84, 1279).astype(int), x.astype(int)]
    nieve = fondo(im, np.maximum.reduce([m, p, (y < horizonte + 36).astype(np.float32)])) + fina
    banda = np.clip((horizonte + 24 - (x - 60) * 0.04 + 3 * np.sin(x / 29) + 2 * np.sin(x / 9) - y) / 9, 0, 1)
    nieve += (np.float32([98, 147, 167]) + 2.5 * fina - nieve) * (banda * 0.85)[:, :, None]
    im = im * (1 - m[:, :, None]) + np.where((y < horizonte)[:, :, None], cielo, nieve) * m[:, :, None]
    # la barra que cruzaba el pantalón (la tela de al lado, en espejo) y la bota que tapaba el carro (la otra pierna, en espejo)
    b = mascara(im.shape, [(288, 836), (306, 836), (306, 925), (285, 925)], 2.4)
    im = im * (1 - b) + cv2.remap(im, 614 - x, y, cv2.INTER_LINEAR) * b
    resto = mascara(im.shape, [(338, 955), (358, 960), (365, 950), (365, 985), (370, 1000), (370, 1057), (326, 1057)], 1.2)          # lo que asomaba de la bota de antes
    im = im * (1 - resto) + cv2.remap(im, x + 31, y, cv2.INTER_LINEAR) * resto
    bota = [(753 - a, b) for a, b in [(390, 896), (471, 896), (477, 920), (472, 936), (468, 960), (465, 1000), (465, 1030), (478, 1050), (481, 1064), (466, 1071), (430, 1068), (418, 1065), (416, 1036), (409, 1005), (403, 960), (398, 935), (391, 915)]]
    b = mascara(im.shape, bota, 1.3) * np.clip((y - 898) / 24, 0, 1)[:, :, None]
    P.guarda('silueta', im * (1 - b) + cv2.remap(P.cruda('silueta').astype(np.float32), 753 - x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * b)


if __name__ == '__main__':
    P.lanza(globals())
