# Corto 34 de supervivencia · Ludger Sylbaris (Saint-Pierre, Martinica, 8 de mayo de 1902): a este hombre lo salvó un calabozo.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/34-sylbaris
# De la serie «A este hombre…» (cortos 32 a 35). Vertical y en bucle: la pregunta («¿Suerte, o destino?») cae sobre el primer encuadre.
# El hilo: ¿por qué estaba ahí? Se abre en el segundo 5 («por algo que parece mentira») y se contesta en el 66, al 80 %: se había escapado a una fiesta.
# El volcán es el de verdad, en 3D (pelee.py, maqueta.sh, recursos/pelee.json); la columna y la nube ardiente son una reconstrucción. El calabozo,
# en corte, es un esquema. De los muertos, la cifra y las ruinas vacías; de las quemaduras, una silueta. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
HOMBRE = '<small>A este hombre</small><br>'


def pelee(id, desde, clip, *puntos):
    """Un plano del volcán en 3D, con dónde cae cada punto en cada cuadro (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'pelee', desde, clip=clip, puntos={n: p[n] for n in puntos})


escena('s01', 'gancho', 0, foto='gancho',
       conf=dict(modo='inicio', camara=[1.12, 0, 0], cifra=HOMBRE + 'lo salvó', tam=230, y=196, linea='un calabozo', tam_linea=176, late=['calabozo', 1, -0.05]))
pelee('s02', w('Afuera', mas=-0.12), 'anticipo', 'ciudad')
escena('s03', 'ficha', w('Y lo habían', mas=-0.12), fondo='preso',
       conf=dict(cab='POR ESO ESTABA AHÍ', linea='Lo encerraron…', tapada='Se escapó<br>a una fiesta', tam=172, modo='oculta', en=0.03, fondo_en=0.0,
                 escribe=[['encerrado', 1, -0.1], ['por', 1, 0.0]], barra=['algo', 1, -0.05], late=['mentira', 1, 0.0]))
escena('s04', 'mapa', w('Isla de', mas=-0.12), **MAPA)
pelee('s05', w('Mil novecientos', mas=-0.12), 'llega', 'ciudad')
escena('s06', 'foto', w('Lúdyer', mas=-0.12), foto='preso',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(QUIEN, html='Ludger Sylbaris', y=226, tam=88, en=['Lúdyer', 1, 0.0]),
           dict(html='27 años', clase='golpe', x=76, y=340, tam=200, en=['veintisiete', 1, -0.05], modo='grande')]))
escena('s07', 'foto', w('está preso', mas=-0.12), foto='preso_cerca',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='Preso', clase='golpe', x=76, y=204, tam=210, en=['preso', 1, -0.05], modo='grande'),
           dict(html='por una pelea', clase='sello', x=76, y=398, tam=150, en=['por', 2, -0.05], modo='sello')]))
pelee('s08', w('Encima de', mas=-0.12), 'humo', 'cumbre', 'ciudad')
escena('s09', 'foto', w('dos semanas', mas=-0.12), foto='ceniza',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, nieve=dict(n=150, vx=-60, vy=230, alfa=0.55), textos=[
           dict(html='2 semanas', clase='golpe', x=76, y=204, tam=200, en=['dos', 2, -0.05], modo='grande'),
           dict(html='echando ceniza', clase='sello', x=76, y=390, tam=136, en=['ceniza', 1, -0.15], modo='sello')]))
escena('s10', 'foto', w('Los animales', mas=-0.12), foto='pajaros', conf=dict(camara=[1.0, 1.1, 0, 0], nieve=dict(n=90, vx=-40, vy=200, alfa=0.5)))
escena('s11', 'foto', w('Hay gente', mas=-0.12), foto='carros', conf=dict(camara=[1.0, 1.07, 0, 0], nieve=dict(n=110, vx=-60, vy=230, alfa=0.5)))
escena('s12', 'foto', w('Pero el', mas=-0.12), foto='periodico',
       conf=dict(camara=[1.0, 1.1, 0, -30], textos=[
           dict(html='Domingo: elecciones', clase='golpe', x=76, y=214, tam=130, en=['domingo', 1, -0.05], modo='grande', sale=['periódico', 1, -0.3]),
           dict(QUIEN, html='Según el periódico', y=226, tam=78, en=['periódico', 1, -0.1]),
           dict(html='no hay peligro', clase='sello', x=76, y=346, tam=156, en=['no', 1, -0.25], modo='sello')]))
escena('s13', 'foto', w('Siete de', mas=-0.12), foto='guardia',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[
           dict(QUIEN, html='7 de mayo', y=226, tam=88, en=['Siete', 1, -0.05]),
           dict(html='8 días', clase='golpe', x=76, y=340, tam=200, en=['ocho', 1, -0.05], modo='grande'),
           dict(html='de calabozo', clase='sello', x=76, y=524, tam=150, en=['calabozo', 2, -0.1], modo='sello')]))
escena('s14', 'celda', w('Es una', mas=-0.12), modo='corte')
escena('s15', 'foto', w('Solo hay', mas=-0.12), foto='celda',
       conf=dict(camara=[1.0, 1.35, 0, 0], origen='61% 47%', techo=True, textos=[dict(html='Una rendija', clase='golpe', x=76, y=210, tam=190, en=['rendija', 1, -0.05], modo='grande')]))
escena('s16', 'celda', w('y la puerta', mas=-0.12), modo='espalda')
escena('s17', 'foto', w('A la mañana', mas=-0.12), foto='celda',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, filtros=[[['se', 3, 0.0], 0.55, 'brightness(0.03) saturate(0.2)']], textos=[
           dict(QUIEN, html='8 de mayo, 7:52', y=226, tam=88, en=['mañana', 1, -0.05])]))
pelee('s18', w('El volcán', 2, mas=-0.12), 'estalla', 'ciudad')
escena('s19', 'celda', w('Por la', 1, mas=-0.12), modo='aire')
escena('s20', 'foto', w('Moja su', mas=-0.12), foto='tapa', conf=dict(camara=[1.0, 1.12, 0, 0], temblores=[['tapa', 1, 0.0]]))
escena('s21', 'quemaduras', w('Se le', mas=-0.12))
escena('s22', 'voces', w('Grita', mas=-0.16), foto='ruinas', centro=[555, 1400])
escena('s23', 'foto', w('Pasa tres', mas=-0.12), foto='lluvia',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='3 días', clase='golpe', x=76, y=204, tam=230, en=['tres', 1, -0.05], modo='grande')]))
escena('s24', 'foto', w('Hasta que', mas=-0.12), foto='rescate', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s25', 'ficha', w('¿Y por qué', mas=-0.12), fondo='preso',
       conf=dict(cab='POR ESO ESTABA AHÍ', linea='Lo encerraron…', tapada='Se escapó<br>a una fiesta', tam=172, modo='oculta', en=0.03, fondo_en=0.0,
                 escribe=[0.0, 0.05], barra=0.0, late=['calabozo', 3, 0.0]))
escena('s26', 'foto', w('Se había', mas=-0.12), foto='escapa',
       conf=dict(camara=[1.0, 1.1, 0, 0], textos=[dict(html='Se escapó', clase='golpe', x=76, y=830, tam=210, en=['escapado', 1, -0.05], modo='grande')]))
escena('s27', 'foto', w('para irse', mas=-0.12), foto='fiesta',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[dict(html='A una fiesta', clase='sello', x=76, y=214, tam=184, en=['irse', 1, 0.0], modo='sello')]))
escena('s28', 'foto', w('Y por la mañana', mas=-0.12), foto='vuelve',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Y volvió solo', clase='golpe', x=76, y=210, tam=184, en=['volvió', 1, -0.05], modo='grande')]))
escena('s29', 'foto', w('Lo perdonaron', mas=-0.12), foto='rescate_cerca',
       conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[dict(html='Perdonado', clase='sello', x=76, y=214, tam=200, en=['perdonaron', 1, 0.05], modo='sello')]))
escena('s30', 'foto', w('Y recorrió', mas=-0.12), foto='circo', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s31', 'foto', w('dentro de', mas=-0.12), foto='circo_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='Una copia', clase='golpe', x=76, y=204, tam=200, en=['copia', 1, -0.05], modo='grande')]))
escena('s32', 'foto', w('La de verdad', mas=-0.12), foto='hoy',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='La de verdad', clase='golpe', x=76, y=204, tam=170, en=['verdad', 1, -0.05], modo='grande'),
           dict(html='sigue en pie', clase='sello', x=76, y=362, tam=150, en=['sigue', 1, -0.08], modo='sello')]))
escena('s33', 'gancho', w('¿Suerte', mas=-0.12), foto='gancho',
       conf=dict(modo='vuelta', cifra='¿Suerte', tam=290, interlinea=0.99, y=190, linea='o destino?', tam_linea=200, en_cifra=['Suerte', 1, -0.1], en_linea=['destino', 1, -0.08]))
DURACION = w('destino', fin=True, mas=1.7)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Afuera', mas=-0.12))                                    # el gancho
sin_subtitulos(w('Mil novecientos', mas=-0.12), w('Lúdyer', mas=-0.12))      # 1902
sin_subtitulos(w('Se le', mas=-0.12), w('Pasa tres', mas=-0.12))             # la silueta y el grito
sin_subtitulos(w('¿Suerte', mas=-0.12), DURACION)                            # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando se hace de noche y vuelve con la fiesta.
musica('lecho', 0, DURACION, vol=0.064, fi=0.05, fo=0.1,
       puntos=[(w('desayuno', mas=0.0), 0.064), (w('Y de pronto', mas=0.0), 0.028), (w('Pasa tres', mas=0.0), 0.028), (w('alguien', mas=0.0), 0.064), (DURACION - 0.1, 0.064)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('1501', w('calabozo', 2, fin=True, mas=-0.04), vol=0.2, dur=0.7, fo=0.2)               # la puerta del calabozo se cierra, en la pausa
T0 = w('revienta', mas=-0.05)                                                                 # el volcán revienta; el rugido crece hasta que la nube lo tapa todo…
sonido('3114', T0, vol=0.20, ini=1.05, dur=w('minuto', fin=True, mas=0.52) - T0, fi=0.02, fo=0.08,
       puntos=[(T0 + 0.2, 0.20), (w('lado'), 0.09), (w('Una nube'), 0.09), (w('minuto'), 0.09), (w('minuto', fin=True, mas=0.1), 0.14), (w('minuto', fin=True, mas=0.5), 0.32)])
sonido('0226', w('ardiendo', mas=0.1), vol=0.055, ini=0.3, dur=1.5, fi=0.1, fo=0.6)            # …y, tras el silencio, el aire se mete por la rendija
sonido('0155', w('Grita', fin=True, mas=0.05), vol=0.1, ini=2.0, dur=2.6, fi=0.3, fo=0.8)     # nadie: el viento en las ruinas
