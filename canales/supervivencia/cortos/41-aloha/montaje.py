# Corto 41 de supervivencia · El vuelo 243 de Aloha (Hawái, 28 de abril de 1988): el avión que se quedó sin techo a 7.300 metros. Vuelven 94 de 95.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/41-aloha
# Prueba del arranque «A esta gente…» (el 40, «A este hombre…»). Vertical y en bucle: al final, el metal se abre por la grieta y detrás está el primer fotograma.
# El hilo: ¿qué vio la pasajera al subir? Se abre en el segundo 5 y se contesta en el 70, al 79 %: una grieta, junto a la puerta.
# El avión es una maqueta en 3D a escala (video/maqueta/avion.c, avion.py), con el trozo que le faltó. De Clarabelle Lansing, ni la cara ni la caída: solo que ya no
# está. La pasajera que vio la grieta no se nombra. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
GOLPE = dict(arranca=1.02, aterriza=0.42)        # cuándo se suelta el techo y cuándo tocan las ruedas en esos planos (avion.py)
FICHA = dict(cab='LO QUE VIO LA PASAJERA', linea='Al subir vio…', tapada='Una grieta', tam=196)
GRIETA = dict(foto='remaches', detras='techo', x=165, y=910)             # la fila de remaches de debajo de la puerta de la foto


def avion(id, desde, clip):
    """Un plano de la maqueta en 3D (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'avion', desde, clip=clip, golpe=GOLPE.get(clip, 0), puntos={n: p[n] for n in ('desde', 'hasta')})


escena('s01', 'gancho', 0, foto='techo',
       conf=dict(modo='inicio', camara=[1.0, 0, 0], cifra='<small>A esta gente</small><br>se le voló', tam=200, y=196, linea='el techo', tam_linea=220, late=['techo', 1, -0.05]))
avion('s02', w('del avión', mas=-0.12), 'saca')
escena('s03', 'ficha', w('Y una', mas=-0.12), fondo='puerta',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_en=0.0, escribe=[['visto', 1, -0.05], ['subir', 1, 0.2]], barra=['algo', 1, 0.0], late=['dijo', 1, 0.0]))
escena('s04', 'hawai', w('Hawái', mas=-0.12), modo='inicio', **MAPA)
escena('s05', 'hawai', w('Noventa', n=1, mas=-0.12), modo='vuelo', **MAPA)
avion('s06', w('El avión tiene', mas=-0.12), 'viejo')
escena('s07', 'foto', w('Clarabel, la', mas=-0.12), foto='clarabel',
       conf=dict(camara=[1.0, 1.08, 0, 0], textos=[dict(QUIEN, html='Clarabelle Lansing', y=640, tam=92, en=['Clarabel', 1, 0.05])]))      # en la espalda: la cabeza, con las flores, arriba
escena('s08', 'foto', w('lleva', mas=-0.12), foto='clarabel_cerca',
       conf=dict(camara=[1.0, 1.1, 0, 0], textos=[
           dict(html='37 años', clase='golpe', x=230, y=752, tam=200, en=['treinta', 1, -0.05], modo='grande'),
           dict(html='volando', clase='sello', x=230, y=936, tam=180, en=['volando', 1, 0.0], modo='sello')]))
escena('s09', 'foto', w('Siempre', mas=-0.12), foto='flores', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s10', 'foto', w('Le está', mas=-0.12), foto='vaso', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s11', 'foto', w('Sus manos', mas=-0.12), foto='vaso_cerca', conf=dict(camara=[1.0, 1.14, 0, 0]))
avion('s12', w('Y el techo', mas=-0.12), 'arranca')
avion('s13', w('Cinco', 2, mas=-0.12), 'hueco')
escena('s14', 'foto', w('Y Clarabel', mas=-0.12), foto='flor',
       conf=dict(camara=[1.16, 1.03, 0, 20], textos=[dict(html='Ya no está', clase='golpe', x=76, y=204, tam=204, en=['ya', 1, -0.05], modo='grande')]))
escena('s15', 'foto', w('El piloto', mas=-0.12), foto='vuelta', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s16', 'foto', w('Donde', mas=-0.12), foto='vuelta_cerca',
       conf=dict(camara=[1.0, 1.16, 0, 0], techo=True, textos=[
           dict(html='Donde iba el techo', clase='golpe', x=76, y=206, tam=118, en=['Donde', 1, -0.05], modo='grande'),
           dict(html='cielo azul', clase='sello', x=76, y=330, tam=190, en=['cielo', 1, 0.0], modo='sello')]))
escena('s17', 'foto', w('El viento', n=1, mas=-0.12), foto='viento',
       conf=dict(camara=[1.1, 1.0, 0, 0], techo=True, temblores=[['entra', 1, 0.0], ['quinientos', 1, 0.3]], textos=[
           dict(html='500', clase='grande', x=76, y=206, tam=330, en=['quinientos', 1, -0.05], modo='grande'),
           dict(html='<i class="m">km</i> por hora', clase='sello', x=76, y=486, tam=140, en=['kilómetros', 1, 0.0], modo='sello')]))
escena('s18', 'foto', w('Otra azafata', mas=-0.12), foto='arrastra',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, temblores=[['arrastra', 1, 0.0]], textos=[dict(QUIEN, html='Michelle Honda', y=226, tam=96, en=['azafata', 1, 0.0])]))
escena('s18b', 'foto', w('para calmar', mas=-0.12), foto='arrastra_cerca', conf=dict(camara=[1.0, 1.12, 0, 0], temblores=[['calmar', 1, 0.0]]))
escena('s19', 'foto', w('Los pasajeros la', mas=-0.12), foto='agarran',
       conf=dict(camara=[1.1, 1.0, 0, 0], techo=True, temblores=[['lleve', 1, 0.0]], textos=[dict(html='La agarran', clase='golpe', x=76, y=210, tam=190, en=['agarran', 1, -0.05], modo='grande')]))
avion('s20', w('El piso', mas=-0.12), 'dobla')
escena('s21', 'tablero', w('Falla', mas=-0.12))
escena('s22', 'hawai', w('Trece', mas=-0.12), modo='maui', **MAPA)
avion('s23', w('minutos después', fin=True, mas=0.2), 'aterriza')
escena('s24', 'asientos', w('De noventa', mas=-0.12))
avion('s25', w('¿Por qué', mas=-0.12), 'gente')
escena('s26', 'foto', w('Los pasajeros llevaban', mas=-0.12), foto='cinturon',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[
           dict(html='El cinturón', clase='golpe', x=76, y=206, tam=184, en=['pasajeros', 2, -0.05], modo='grande'),
           dict(html='puesto', clase='sello', x=76, y=386, tam=210, en=['puesto', 1, 0.0], modo='sello')]))
escena('s27', 'foto', w('¿Y qué', mas=-0.12), foto='puerta',
       conf=dict(camara=[1.0, 1.16, 0, 0], techo=True, textos=[
           dict(html='¿Qué había', clase='golpe', x=76, y=206, tam=190, en=['qué', 2, -0.05], modo='grande'),
           dict(html='visto?', clase='sello', x=76, y=400, tam=200, en=['visto', 2, 0.0], modo='sello')]))
escena('s28', 'grieta', w('Una grieta', mas=-0.12), modo='grieta', abre=0.7, **GRIETA)
escena('s29', 'foto', w('Los que', mas=-0.12), foto='mecanico',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='La revisión', clase='golpe', x=76, y=206, tam=190, en=['revisaban', 1, -0.05], modo='grande'),
           dict(html='no la vio', clase='sello', x=76, y=382, tam=200, en=['no', 6, 0.0], modo='sello')]))
escena('s30', 'foto', w('Desde ese', mas=-0.12), foto='hangar',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='Aviones viejos', clase='golpe', x=76, y=206, tam=146, en=['aviones', 1, -0.05], modo='grande'),
           dict(html='otra revisión', clase='sello', x=76, y=344, tam=146, en=['revisan', 1, 0.0], modo='sello')]))
escena('s31', 'foto', w('A Clarabel', mas=-0.12), foto='busqueda', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s32', 'foto', w('En el aeropuerto', mas=-0.12), foto='jardin',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[
           dict(QUIEN, html='Aeropuerto de Honolulu', y=226, tam=76, en=['aeropuerto', 1, -0.05]),
           dict(html='Jardín C. B. Lansing', clase='sello', x=76, y=344, tam=104, en=['jardín', 1, 0.0], modo='sello')]))
escena('s33', 'grieta', w('Y tú', mas=-0.12), modo='avisas', abre=0.7, **GRIETA)
DURACION = w('avisas', fin=True, mas=1.75)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('A siete', mas=-0.12))                                     # el gancho
sin_subtitulos(w('Y el techo', mas=-0.12), w('Cinco', 2, mas=-0.12))           # se va
sin_subtitulos(w('toca', mas=-0.12), w('Los pasajeros llevaban', mas=-0.12))   # toca tierra, 95 y 94, ¿por qué nadie más?
sin_subtitulos(w('Y tú', mas=-0.12), DURACION)                                 # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se calla casi del todo cuando se va el techo y vuelve con el piloto.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('Y el techo', mas=0.0), 0.085), (w('Y el techo', fin=True, mas=0.3), 0.034), (w('El piloto', mas=-0.3), 0.034), (w('El piloto', mas=0.7), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (sonidos.py; se ajustan con audio/revisar_mezcla.py).
sonido('viento', 0.0, vol=0.10, ini=0.05, dur=2.4, fo=1.2)                                              # el aire que se lleva el techo (gancho)
sonido('arranque', w('Y el techo', mas=-0.12) + GOLPE['arranca'], vol=0.24, ini=0.0, dur=1.3, fo=0.5)    # el techo se arranca, en el silencio
sonido('llantas', w('minutos después', fin=True, mas=0.2) + GOLPE['aterriza'], vol=0.14, ini=0.0, dur=0.8, fo=0.5)         # las ruedas, en la pista
sonido('rasga', DURACION - 0.9, vol=0.25, ini=0.0, dur=0.9, fo=0.05)                                    # el metal se abre: vuelta al principio
