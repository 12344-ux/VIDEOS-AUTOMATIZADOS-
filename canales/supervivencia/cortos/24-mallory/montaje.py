# Corto 24 de supervivencia · George Mallory, perdido en el Everest en 1924 (y el primero de la línea nueva: no volvió). Lo
# monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/24-mallory
# Vertical, 82 s, en bucle: «¿Valió la pena?», la pregunta que se queda para los comentarios, cae escrita en grande sobre el
# primer plano, y al volver a empezar solo cambia el texto (75 AÑOS · PERDIDO EN EL EVEREST). El secreto tachado: lo que faltaba entre sus cosas (segundo 4), que se lee al 83 % (la foto de
# Ruth, que iba a dejar en la cima). El Everest en 3D sale de su relieve real (video/relieve, recursos/lugar.json y vuelos.json) y sus
# rótulos van pegados al terreno (escenas/everest.html): las nubes se cierran en 1924 y, al abrirse, es 1999. Mallory, Irvine,
# Ruth y sus hijos son personas reales: nunca de cara, y nada del cuerpo. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

FICHA = dict(cab='Lo que faltaba', linea='No estaba en su ropa:', tapada='La foto<br>de Ruth', tam=180)
VENTISCA = dict(n=150, vx=760, vy=200)
GANCHO = dict(cifra='75 años', tam=300, y=196, unidad='', linea='Perdido en el Everest', nieve=VENTISCA)
QUIEN = dict(clase='etiqueta', x=80)


def everest(id, desde, clip, *puntos):
    """Un vuelo sobre el Everest, con dónde cae cada punto en cada cuadro (video/relieve/volar.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'everest', desde, clip=clip, modo=clip, puntos={n: p[n] for n in puntos})


escena('s01', 'gancho', 0, foto='arista', conf=dict(GANCHO, camara=[1.07, 0, 26], modo='inicio'))
escena('s01b', 'foto', w('setenta', mas=-0.12), foto='arista',   # el mismo plano, más cerca: él y la montaña
       conf=dict(camara=[1.34, 1.44, 0, 0], origen='50% 62%', techo=True, nieve=dict(VENTISCA, vx=1100, vy=280), textos=[
           dict(html='1924 – 1999', clase='sello', x=80, y=250, tam=150, en=['setenta', 1, -0.05], modo='sello')]))
escena('s02', 'ficha', w('Y entre', mas=-0.12), fondo='objetos',   # detrás, sus cosas
       conf=dict(FICHA, modo='oculta', en=0.05, fondo_en=0.0, escribe=[['cosas', 1, -0.05], ['faltaba', 1, 0.0, 'fin']],
                 barra=['algo', 1, -0.05], late=['cambiar', 1, -0.05]))
everest('s03', w('Mil novecientos veinticuatro', mas=-0.12), 'acercarse', 'cima')
escena('s04', 'foto', w('Yorch', mas=-0.12), foto='clase',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(QUIEN, html='George Mallory', y=230, tam=72, en=['Yorch', 1, -0.05]),
           dict(QUIEN, html='Profesor, 37 años', y=330, en=['profesor', 1, -0.05]),
           dict(QUIEN, html='2 expediciones', y=412, en=['dos', 1, -0.05])]))
escena('s05', 'foto', w('En la última', mas=-0.12), foto='avalancha',
       conf=dict(camara=[1.0, 1.16, 0, 60], techo=True, temblores=[['avalancha', 1, 0.0], ['avalancha', 1, 0.3], ['mató', 1, 0.1]], textos=[
           dict(html='1922', clase='diario', x=80, y=226, tam=72, en=['última', 1, -0.05], modo='escribe', duracion=0.35),
           dict(html='7 muertos', clase='golpe', x=76, y=318, tam=210, en=['siete', 1, -0.05], modo='grande')]))
escena('s06', 'foto', w('Tiene esposa', mas=-0.12), foto='familia',
       conf=dict(camara=[1.0, 1.05, 0, 0], origen='50% 60%', techo=True, textos=[
           dict(QUIEN, html='Esposa y 3 hijos', y=230, tam=72, en=['esposa', 1, -0.05])]))
escena('s06b', 'foto', w('Y aun así', mas=-0.12), foto='familia_lejos', conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 50%', techo=True))
escena('s07', 'foto', w('Cuando le', mas=-0.12), foto='conferencia',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='The New York Times, 1923', clase='diario', x=80, y=226, tam=46, en=0.05, modo='escribe', duracion=0.4),
           dict(html='¿Por qué el Everest?', clase='diario', x=80, y=310, tam=68, en=['preguntan', 1, -0.05], modo='escribe', duracion=0.8, sale=['Porque', 1, -0.36]),
           dict(html='«Porque<br>está ahí»', clase='golpe', x=76, y=306, tam=220, en=['Porque', 1, -0.05], modo='grande')]))
escena('s08', 'foto', w('A un amigo', mas=-0.12), foto='amigo',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='«Más parecido a<br>la guerra que<br>a la aventura»', clase='diario', x=80, y=226, tam=70, en=['confiesa', 1, -0.05])]))
escena('s09', 'foto', w('Lleva una foto', mas=-0.12), foto='ruth_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 45%', techo=True, textos=[
           dict(QUIEN, html='Ruth Mallory', y=230, tam=72, en=['Rut', 1, -0.05]),
           dict(QUIEN, html='Para la cima', y=330, en=['dejarla', 1, -0.05])]))
escena('s10', 'foto', w('Ocho de junio', mas=-0.12), foto='tienda',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, nieve=VENTISCA, textos=[
           dict(html='8 JUN 1924', clase='diario', x=80, y=230, tam=76, en=['Ocho', 1, -0.05], modo='escribe', duracion=0.6),
           dict(QUIEN, html='Andrew Irvine, 22 años', y=344, tam=60, en=['Ándriu', 1, -0.05])]))
escena('s11', 'foto', w('Con ropa', mas=-0.12), foto='botas',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, nieve=dict(VENTISCA, vx=1100, vy=280), textos=[
           dict(QUIEN, html='Lana y algodón', y=230, tam=72, en=['lana', 1, -0.05]),
           dict(QUIEN, html='Botas con clavos', y=330, tam=72, en=['botas', 1, -0.05])]))
escena('s12', 'foto', w('Desde abajo', mas=-0.12), foto='odell',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='12:50', clase='diario', x=80, y=230, tam=110, en=['abajo', 1, -0.05], modo='escribe', duracion=0.4)]))
everest('s13', w('Dos puntos', mas=-0.12), 'nube', 'cima', 'dos')   # las nubes se cierran en 1924 y se abren en 1999
escena('s14', 'foto', w('Una expedición', mas=-0.12), foto='buscadores',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(html='1 MAY 1999', clase='diario', x=80, y=230, tam=76, en=['expedición', 1, -0.05], modo='escribe', duracion=0.6)]))
everest('s15', w('Sigue allí', mas=-0.12), 'hallazgo', 'hallazgo')
escena('s16', 'foto', w('con una cuerda', mas=-0.12), foto='cuerda',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(QUIEN, html='Cuerda rota', y=230, tam=72, en=['cuerda', 1, -0.05])]))
escena('s17', 'foto', w('En los bolsillos', mas=-0.12), foto='objetos',
       conf=dict(camara=[1.0, 1.08, 0, -40], techo=True, textos=[
           dict(QUIEN, html='Cartas', y=300, tam=64, en=['cartas', 1, -0.05]),
           dict(QUIEN, html='Altímetro', y=860, tam=64, en=['altímetro', 1, -0.05])]))
escena('s17b', 'foto', w('y las gafas', mas=-0.1), foto='gafas_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 45%', techo=True, textos=[
           dict(QUIEN, html='Gafas de nieve', y=470, tam=64, en=['gafas', 1, -0.05]),
           dict(html='Guardadas', clase='sello', x=80, y=250, tam=150, en=['guardadas', 1, -0.05], modo='sello')]))
escena('s18', 'foto', w('Quizá era', mas=-0.12), foto='noche',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='¿De noche?', clase='diario', x=80, y=230, tam=84, en=['noche', 1, -0.05], modo='escribe', duracion=0.35),
           dict(html='¿Ya bajaba?', clase='diario', x=80, y=340, tam=84, en=['bajaba', 1, -0.1], modo='escribe', duracion=0.35)]))
escena('s19', 'ficha', w('Pero la foto', mas=-0.4), fondo='foto_ruth',
       conf=dict(FICHA, modo='revela', en=0.05, fondo_en=0.0, quita=['foto', 2, -0.05]))
escena('s20', 'foto', w('Si la dejó', mas=-0.12), foto='cima_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 60%', techo=True, textos=[
           dict(html='¿Los<br>primeros?', clase='golpe', x=76, y=216, tam=230, en=['llegaron', 1, -0.05], modo='grande')]))
everest('s21', w('Veintinueve', mas=-0.12), 'cima', 'dos', 'r1', 'r2', 'r3', 'r4', 'r5', 'r6', 'cima')
escena('s22', 'foto', w('La cámara', mas=-0.12), foto='camara',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, destellos=[['cámara', 1, 0.02]], textos=[
           dict(html='Nunca ha<br>aparecido', clase='sello', x=80, y=240, tam=150, en=['nunca', 2, -0.05], modo='sello')]))
escena('s23', 'foto', w('En casa', mas=-0.12), foto='ventana', conf=dict(camara=[1.0, 1.1, 0, 20], techo=True))
escena('s24', 'gancho', w('Valió', mas=-0.4), foto='arista',
       conf=dict(GANCHO, modo='vuelta', cifra='¿Valió<br>la pena?', tam=200, interlinea=0.98, y=176, linea='', en_cifra=['valió', 1, -0.05]))
DURACION = w('pena', fin=True, mas=1.45)   # la pregunta, 2 s en pantalla

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Y entre', mas=-0.12))                               # el gancho y 1924 – 1999
sin_subtitulos(w('Mil novecientos veinticuatro', mas=-0.1), w('Nadie', 1, mas=-0.12))   # 1924
sin_subtitulos(w('Porque', mas=-0.1), w('A un amigo', mas=-0.12))        # «Porque está ahí»
sin_subtitulos(w('Mayo', mas=-0.1), w('Una expedición', mas=-0.12))      # 1924 → 1999
sin_subtitulos(w('Pero la foto', mas=-0.4), w('Si la dejó', mas=-0.12))  # la foto de Ruth, revelada en la ficha
sin_subtitulos(w('Veintinueve', mas=-0.12), w('La cámara', mas=-0.12))   # 29 años antes
sin_subtitulos(w('Valió', mas=-0.3), DURACION)                           # ¿Valió la pena?

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando las nubes los tapan y en la revelación.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('Las nubes se', mas=0.2), 0.085), (w('Y nadie', mas=0.0), 0.05), (w('Mayo', mas=-0.2), 0.05), (w('Mayo', mas=0.8), 0.085),
               (w('Pero la foto', mas=-0.7), 0.085), (w('Pero la foto', mas=-0.2), 0.05), (w('Si la dejó', mas=-0.1), 0.05), (w('Si la dejó', mas=0.8), 0.085),
               (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('2570', w('avalancha', mas=-0.1), vol=0.14, ini=293.2, dur=2.6, fi=0.1, fo=1.0)              # el alud (tiembla)
sonido('0154', w('Las nubes se', mas=-0.25), vol=0.105, ini=0.0, dur=2.0, fi=0.7, fo=0.5)          # la ráfaga que cierra las nubes
sonido('2394', w('La cámara', mas=-0.02), vol=0.3)                                                # el disparo de la cámara (destello)
