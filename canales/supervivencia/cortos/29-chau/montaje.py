# Corto 29 de supervivencia · John Allen Chau en Sentinel del Norte (Andamán, India, noviembre de 2018): se arriesgó sin necesidad y no volvió.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/29-chau
# Vertical y en bucle: la cámara se aleja de la isla con la pregunta, «¿Fe, o imprudencia?», y acaba en el primer fotograma (ISLA PROHIBIDA).
# El hilo es una pregunta: ¿qué le habían hecho a ese pueblo? Se abre en el segundo 6 y se contesta en el 61, al 75 %: en 1880 se llevaron de la
# isla a dos ancianos y cuatro niños. Los tres intentos llevan su número para no perderse.
# La isla es la de verdad, en 3D: imagen de Sentinel-2 y relieve de Copernicus (isla.py, maqueta.sh, recursos/isla.json); los recorridos son un
# esquema. Los sentineleses, siempre lejos y en silueta, y nunca «salvajes»: la historia cuenta por qué temen a los de fuera. De Chau, ni el
# cuerpo ni el entierro que vieron los pescadores; sus palabras son las de su diario y su carta, traducidas. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
TINTA = '#1d2a4d'


def isla(id, desde, clip, *puntos):
    """Un plano de la isla en 3D, con dónde cae cada punto en cada cuadro (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'isla', desde, clip=clip, puntos={n: p[n] for n in puntos})


CERCO, ZONA = [f'k{i:02d}' for i in range(48)], [f'z{i:02d}' for i in range(48)]
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))

isla('s01', 0, 'gancho', *CERCO)
escena('s02', 'foto', w('Yon Chau entró', mas=-0.12), foto='orilla',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(QUIEN, html='John Chau', y=230, tam=88, en=['Yon', 1, -0.05])]))
isla('s03', w('Lo echaron', mas=-0.12), 'intentos', 'i1a', 'i1b', 'i2a', 'i2b', 'i3a', 'i3b', 'n1', 'n2', 'n3')
escena('s04', 'ficha', w('Y casi', mas=-0.12), fondo='playa',
       conf=dict(cab='LO QUE CASI NADIE CUENTA', linea='¿Qué les habían hecho?', tapada='2 ancianos<br>y 4 niños', tam=150, modo='oculta', en=0.03,
                 fondo_en=0.0, escribe=[['lo', 2, -0.1], ['hecho', 1, 0.2]], barra=['ese', 1, -0.05], late=['pueblo', 1, -0.05]))
escena('s05', 'mapa', w('Es Sentinel', mas=-0.12), **MAPA)
isla('s06', w('Ahí vive', mas=-0.12), 'vuelo')
escena('s07', 'foto', w('Nadie sabe', mas=-0.12), foto='siluetas',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='¿50? ¿200?', clase='golpe', x=76, y=214, tam=200, en=['cuántos', 1, -0.05], modo='grande')]))
escena('s08', 'foto', w('ni entiende', mas=-0.12), foto='hogueras',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='Idioma: <b>nadie lo habla</b>', clase='golpe', x=76, y=226, tam=100, en=['entiende', 1, -0.05], modo='grande')]))
escena('s09', 'foto', w('Yon tiene', mas=-0.12), foto='joven',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='26 años', clase='golpe', x=76, y=214, tam=220, en=['veintiséis', 1, -0.05], modo='grande')]))
escena('s10', 'foto', w('y sueña', mas=-0.12), foto='joven_cerca', conf=dict(camara=[1.0, 1.16, 0, 30]))
escena('s11', 'foto', w('Quiere hablarles', mas=-0.12), foto='mochila', conf=dict(camara=[1.0, 1.24, 0, 20], origen='35% 36%'))
escena('s12', 'foto', w('Noviembre', mas=-0.12), foto='cuarto',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='NOV 2018', clase='diario', x=80, y=226, tam=120, en=['Noviembre', 1, -0.05], modo='escribe', duracion=0.5),
           dict(QUIEN, html='11 días de encierro', y=380, en=['Noviembre', 1, 0.1])]))
escena('s13', 'foto', w('Unos pescadores', mas=-0.12), foto='barco',
       conf=dict(camara=[1.0, 1.14, 0, 20], techo=True, textos=[dict(QUIEN, html='De noche y a escondidas', y=230, en=['noche', 1, -0.05])]))
escena('s14', 'foto', w('Al amanecer', mas=-0.12), foto='kayak',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(html='Intento 1', clase='sello', x=80, y=226, tam=130, en=['Al', 1, 0.0], modo='sello')]))
escena('s15', 'foto', w('Me llamo', mas=-0.12), foto='kayak_cerca',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='«Me llamo John.', clase='golpe', x=76, y=214, tam=132, en=['Me', 1, -0.08], modo='grande'),
           dict(html='<b>Los amo», grita</b>', clase='golpe', x=76, y=346, tam=132, en=['Los', 2, -0.08], modo='grande')]))
escena('s16', 'foto', w('Dos hombres', mas=-0.12), foto='arcos', conf=dict(camara=[1.0, 1.22, 0, 40], origen='50% 45%'))
escena('s17', 'foto', w('Yon huye', mas=-0.12), foto='huye', conf=dict(camara=[1.12, 1.0, 0, 0]))
escena('s18', 'foto', w('Horas después', mas=-0.12), foto='kayak_2',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(html='Intento 2', clase='sello', x=80, y=226, tam=130, en=['Horas', 1, 0.0], modo='sello')]))
escena('s19', 'foto', w('Un niño', mas=-0.12), foto='nino', conf=dict(camara=[1.3, 1.6, 0, 0], origen='48% 51%'))
CLAVA = w('y la flecha', mas=-0.12)          # el golpe, en la pausa: la Biblia, intacta, un instante antes
escena('s20', 'flecha', w('dispara', fin=True, mas=0.1), foto='biblia',
       conf=dict(camara=[1.35, 1.42], origen='752px 231px', golpe=round(CLAVA - w('dispara', fin=True, mas=0.1), 3), x=693, y=498, ang=-146))
escena('s21', 'foto', w('Vuelve nadando', mas=-0.12), foto='nada_barco', conf=dict(camara=[1.0, 1.1, 0, 20]))
escena('s22', 'papel', w('No quiero', mas=-0.12), foto='diario_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 20], origen='50% 25%', tinta=TINTA, giro=-2, renglones=[
           dict(x=155, y=226, tam=170, palabras=[['No', w('No quiero')]]),
           dict(x=140, y=386, tam=164, palabras=[['quiero', w('quiero')]]),
           dict(x=590, y=300, tam=190, palabras=[['morir', w('morir')]])]))
escena('s23', 'papel', w('Y a sus', mas=-0.12), foto='carta',
       conf=dict(camara=[1.0, 1.08, 0, 20], tinta=TINTA, giro=0, velo=w('No se', mas=-0.12), renglones=[
           dict(x=230, y=400, tam=152, palabras=[['No', w('No se')], ['se', w('se enojen')], ['enojen', w('enojen')]]),
           dict(x=230, y=560, tam=152, palabras=[['con', w('con ellos')], ['ellos,', w('ellos')]]),
           dict(x=230, y=720, tam=152, palabras=[['ni', w('ni con')], ['con', w('con Dios')], ['Dios,', w('Dios')]]),
           dict(x=230, y=880, tam=152, palabras=[['si', w('si me')], ['me', w('me matan')], ['matan.', w('matan')]])]))
escena('s24', 'foto', w('Al día', mas=-0.12), foto='despide',
       conf=dict(camara=[1.06, 1.16, 0, 0], origen='50% 100%', techo=True, textos=[dict(html='Intento 3', clase='sello', x=80, y=226, tam=130, en=['Al', 3, 0.0], modo='sello')]))
escena('s25', 'foto', w('y nada', mas=-0.12), foto='nado', conf=dict(camara=[1.0, 1.16, 0, 30]))
escena('s26', 'foto', w('No lo vuelven', mas=-0.12), foto='vacia', conf=dict(camara=[1.14, 1.0, 0, 0]))
escena('s27', 'ficha', w('Y qué', mas=-0.12), fondo='playa',
       conf=dict(cab='LO QUE CASI NADIE CUENTA', linea='¿Qué les habían hecho?', tapada='2 ancianos<br>y 4 niños', tam=150, modo='oculta', en=0.0,
                 fondo_en=0.0, escribe=[-0.2, -0.1], barra=['Y', 9, 0.0], late=['ese', 2, -0.05]))
escena('s28', 'foto', w('En mil', mas=-0.12), foto='vapor',
       conf=dict(camara=[1.0, 1.2, 0, 0], origen='46% 52%', techo=True, textos=[dict(html='1880', clase='golpe', x=76, y=204, tam=300, en=['mil', 2, -0.05], modo='grande')]))
escena('s29', 'foto', w('un oficial', mas=-0.12), foto='bote', conf=dict(camara=[1.0, 1.2, 0, 0], origen='50% 50%'))
escena('s30', 'ficha', w('dos ancianos', mas=-0.3), fondo='bote',
       conf=dict(cab='LO QUE CASI NADIE CUENTA', linea='Se los llevaron', tapada='2 ancianos<br>y 4 niños', tam=170, modo='revela', en=0.0, fondo_ya=1.2, quita=['dos', 4, -0.05]))
escena('s31', 'foto', w('Los ancianos', mas=-0.12), foto='esteras', conf=dict(camara=[1.2, 1.3, 0, 0], origen='50% 100%'))
escena('s32', 'foto', w('A los niños', mas=-0.12), foto='regalos', conf=dict(camara=[1.2, 1.3, 0, 0], origen='50% 100%'))
escena('s33', 'papel', w('Él mismo', mas=-0.12), foto='libro_cerca',
       conf=dict(camara=[1.0, 1.06, 0, 0], origen='50% 0%', tinta='#3a2414', giro=-1, velo=w('Solo hemos', mas=-0.12), renglones=[
           dict(x=84, y=226, tam=150, palabras=[['Solo', w('Solo hemos')]]), dict(x=84, y=372, tam=150, palabras=[['hemos', w('hemos')]]),
           dict(x=66, y=530, tam=112, palabras=[['aumentado', w('aumentado')]]),
           dict(x=600, y=280, tam=180, palabras=[['su', w('su terror')]]), dict(x=600, y=450, tam=180, palabras=[['terror', w('terror')]])]))
isla('s34', w('Hoy nadie', mas=-0.12), 'circulo', *CERCO, *ZONA)
escena('s35', 'foto', w('La familia', mas=-0.12), foto='manos', conf=dict(camara=[1.0, 1.1, 0, 20]))
isla('s36', w('Lo de Yon', mas=-0.12), 'final')
DURACION = w('imprudencia', fin=True, mas=1.7)   # la pregunta, 2 s en pantalla

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Yon Chau entró', mas=-0.12))            # el gancho
sin_subtitulos(w('Me llamo', mas=-0.12), w('Dos hombres', mas=-0.12))   # lo que gritó
sin_subtitulos(w('No quiero', mas=-0.12), w('Y a sus', mas=-0.12))      # el diario
sin_subtitulos(w('No se', mas=-0.12), w('Al día', mas=-0.12))           # la carta
sin_subtitulos(w('Solo hemos', mas=-0.12), w('Hoy nadie', mas=-0.12))   # el libro
sin_subtitulos(w('fe', mas=-0.2), DURACION)                             # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando no lo vuelven a ver.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('No lo vuelven', mas=-0.9), 0.085), (w('No lo vuelven', mas=-0.4), 0.03), (w('Y qué', mas=-0.2), 0.03), (w('En mil', mas=0.0), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('1795', w('dispara', fin=True, mas=0.0), vol=0.3, ini=0.0, dur=0.4, fo=0.12)      # la flecha sale…
sonido('1955', CLAVA - 0.08, vol=0.34, ini=0.0, dur=0.34, fo=0.17)          # …y se clava en la Biblia, con el corte
sonido('0226', w('En mil', mas=-0.36), vol=0.135, ini=0.0, dur=1.3, fo=0.6)                # el vapor del barco, 1880
