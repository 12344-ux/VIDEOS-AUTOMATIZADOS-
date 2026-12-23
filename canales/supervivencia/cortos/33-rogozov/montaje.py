# Corto 33 de supervivencia · Leonid Rógozov (Novolázarevskaya, Antártida, 1961): el médico que se operó a sí mismo.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/33-rogozov
# De la serie «A este hombre…» (cortos 32 a 35). Vertical y en bucle: la pregunta («¿habrías sostenido el espejo?») cae sobre el primer encuadre.
# El gancho tiene dos tiempos: unas manos de cirujano y, al alejarse, el paciente al que pertenecen: es él.
# El hilo: ¿qué lo traicionó? Se abre en el segundo 5 y se contesta en el 50, al 58 %, con el golpe de la pantalla que se da la vuelta como un espejo.
# Nada de sangre ni de la herida: lo de dentro va en una lámina de medicina, a línea (escenas/cuerpo.html). Rógozov y sus compañeros, nunca de cara;
# la frase del diario es suya, traducida. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
CERCA = dict(zoom=1.8, origen='53% 22.8%')          # el encuadre de gancho_cerca (recursos/imagenes.json) dentro de gancho
HOMBRE = '<small>A este hombre</small><br>'

escena('s01', 'gancho', 0, foto='gancho_cerca',
       conf=dict(modo='inicio', camara=[1.05, 0, 0], cifra=HOMBRE + 'lo operaron', tam=194, y=250, linea='en la Antártida', tam_linea=131, late=['Antártida', 1, -0.05]))
escena('s02', 'foto', w('El cirujano', mas=-0.12), foto='gancho',
       conf=dict(camara=[CERCA['zoom'] * 1.05, 1.0, 0, 0], origen=CERCA['origen'], techo=True, textos=[
           dict(html='El cirujano', clase='golpe', x=76, y=214, tam=190, en=['cirujano', 1, -0.05], modo='grande'),
           dict(html='era él', clase='sello', x=76, y=392, tam=190, en=['él', 1, 0.05], modo='sello')]))
escena('s03', 'ficha', w('Y en plena', mas=-0.12), fondo='techo',
       conf=dict(cab='EN PLENA OPERACIÓN', linea='Lo traicionó…', tapada='El espejo', tam=226, modo='oculta', en=0.03, fondo_en=0.0,
                 escribe=[['lo', 2, -0.05], ['traicionó', 1, 0.3]], barra=['debía', 1, -0.1], late=['ayudarlo', 1, 0.0]))
escena('s04', 'mapa', w('Mil novecientos', mas=-0.12), **MAPA)
escena('s05', 'foto', w('Leonid', mas=-0.12), foto='medico',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Leonid Rógozov', y=226, tam=88, en=['Leonid', 1, 0.05]),
           dict(html='27 años', clase='golpe', x=76, y=340, tam=200, en=['veintisiete', 1, -0.05], modo='grande')]))
escena('s06', 'foto', w('y es el', mas=-0.12), foto='medico_cerca',
       conf=dict(camara=[1.0, 1.14, 0, 0], techo=True, textos=[
           dict(html='El único', clase='golpe', x=76, y=204, tam=200, en=['único', 1, -0.05], modo='grande'),
           dict(html='médico', clase='sello', x=76, y=388, tam=200, en=['médico', 1, 0.0], modo='sello')]))
escena('s07', 'foto', w('Una mañana', mas=-0.12), foto='dolor', conf=dict(camara=[1.0, 1.12, 0, 0], temblores=[['duele', 1, 0.0]]))
escena('s08', 'cuerpo', w('A la derecha', mas=-0.12), modo='punto')
escena('s09', 'cuerpo', w('Lo ha operado', mas=-0.12), modo='nombre')
escena('s10', 'foto', w('El barco', mas=-0.12), foto='barco',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[
           dict(html='El barco vuelve', clase='golpe', x=76, y=210, tam=140, en=['barco', 1, -0.05], modo='grande'),
           dict(html='en 1 año', clase='sello', x=76, y=352, tam=200, en=['dentro', 1, -0.05], modo='sello')]))
escena('s11', 'foto', w('Y con la', mas=-0.12), foto='avion',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, nieve=dict(n=240, vx=-1500, vy=260, alfa=0.85), textos=[
           dict(html='Ningún avión', clase='golpe', x=76, y=210, tam=186, en=['ningún', 1, -0.05], modo='grande')]))
escena('s12', 'cuerpo', w('Si el', mas=-0.12), modo='revienta')
TINTA = '#1d2a4d'
escena('s13', 'papel', w('En su diario', mas=-0.12), foto='diario_cerca',
       conf=dict(camara=[1.0, 1.07, 0, 0], tinta=TINTA, giro=-1.5, velo=w('No puedo', mas=-0.12), renglones=[
           dict(x=120, y=300, tam=150, palabras=[['No', w('No puedo')], ['puedo', w('puedo')]]),
           dict(x=120, y=450, tam=150, palabras=[['cruzarme', w('cruzarme')]]),
           dict(x=120, y=600, tam=150, palabras=[['de', w('de brazos')], ['brazos', w('brazos')]]),
           dict(x=120, y=750, tam=150, palabras=[['y', w('y rendirme')], ['rendirme', w('rendirme')]])]))
escena('s14', 'dos', w('Elige a', mas=-0.12), izq='chofer', der='meteorologo', xi=-270, xd=-270)
escena('s15', 'foto', w('Les enseña', mas=-0.12), foto='ensena',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[dict(QUIEN, html='Por si se desmaya', y=230, tam=92, en=['por', 1, -0.05])]))
escena('s16', 'reloj', w('Dos de la', mas=-0.12), modo='dos')
escena('s17', 'foto', w('Se anestesia', mas=-0.12), foto='jeringa', conf=dict(camara=[1.0, 1.12, 0, 0]))
escena('s18', 'cuerpo', w('Por dentro', mas=-0.12), modo='capas')
escena('s19', 'foto', w('Uno sostiene', mas=-0.12), foto='lampara', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s20', 'foto', w('El otro', mas=-0.12), foto='espejo', conf=dict(camara=[1.0, 1.14, 0, 0]))
escena('s21', 'foto', w('Están más', mas=-0.12), foto='lampara_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], filtros=[[['más', 1, -0.05], 0.9, 'brightness(1.75) saturate(0) contrast(0.72)']]))
escena('s22', 'espejo', w('Y el espejo', mas=-0.12), fondo='espejo')
escena('s23', 'cuerpo', w('Corta donde', mas=-0.12), modo='corte')
escena('s24', 'foto', w('Se cose', mas=-0.12), foto='aguja', conf=dict(camara=[1.0, 1.12, 0, 0]))
escena('s25', 'foto', w('Aparta el', mas=-0.12), foto='guantes',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[
           dict(html='Sin guantes', clase='golpe', x=76, y=204, tam=190, en=['guantes', 1, -0.05], modo='grande'),
           dict(html='al tacto', clase='sello', x=76, y=382, tam=190, en=['tacto', 1, 0.0], modo='sello')]))
escena('s26', 'reloj', w('Cada cinco', mas=-0.12), modo='pausas')
escena('s27', 'mareo', w('Todo le', mas=-0.12), foto='techo')
escena('s28', 'cuerpo', w('Por fin', mas=-0.12), modo='mancha')
escena('s29', 'reloj', w('Casi dos', mas=-0.12), modo='final')
escena('s30', 'cuerpo', w('da la última', mas=-0.12), modo='puntada')
escena('s31', 'foto', w('Y antes', mas=-0.12), foto='lavar', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s32', 'foto', w('cómo lavar', mas=-0.12), foto='lavar_cerca', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s33', 'foto', w('Dos semanas', mas=-0.12), foto='vuelve',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='2 semanas<br>después', clase='golpe', x=76, y=204, tam=186, en=['semanas', 1, -0.05], modo='grande')]))
escena('s34', 'foto', w('Hoy, para', mas=-0.12), foto='villa_alta',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='Hoy', clase='golpe', x=76, y=204, tam=220, en=['Hoy', 1, -0.05], modo='grande'),
           dict(QUIEN, html='Villa Las Estrellas, Chile', y=420, tam=72, en=['pueblo', 1, -0.05])]))
escena('s35', 'foto', w('primero te', mas=-0.12), foto='villa_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='Requisito:', clase='golpe', x=76, y=204, tam=170, en=['primero', 1, -0.05], modo='grande'),
           dict(html='sin apéndice', clase='sello', x=76, y=366, tam=170, en=['apéndice', 2, -0.1], modo='sello')]))
escena('s36', 'gancho', w('Y tú', mas=-0.12), foto='gancho_cerca',
       conf=dict(modo='vuelta', cifra='¿Habrías<br>sostenido', tam=214, interlinea=0.98, y=230, linea='el espejo?', tam_linea=170, en_cifra=['habrías', 1, -0.1], en_linea=['espejo', 4, -0.08]))
DURACION = w('espejo', 4, fin=True, mas=1.7)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Y en plena', mas=-0.12))                                # el gancho
sin_subtitulos(w('Mil novecientos', mas=-0.12), w('Leonid', mas=-0.12))     # 1961
sin_subtitulos(w('No puedo', mas=-0.12), w('Elige a', mas=-0.12))            # el diario
sin_subtitulos(w('habrías', 1, mas=-0.2), DURACION)                          # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira antes del golpe del espejo.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('Están más', mas=0.0), 0.085), (w('batas', fin=True), 0.028), (w('revés', fin=True, mas=0.1), 0.028), (w('Corta donde', mas=0.6), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('1801', w('era', 1, mas=-0.42), vol=0.13, ini=0.0, dur=0.6, fo=0.25)                 # la cámara se aleja: el paciente es él, en la pausa
sonido('0146', w('Y con la', mas=-0.3), vol=0.12, ini=2.0, dur=3.0, fi=0.4, fo=0.7)        # la tormenta
sonido('2816', w('Dos de la', mas=-0.50), vol=0.55, ini=0.05, dur=1.75, fi=0.05, fo=0.5)    # el reloj, en la pausa
sonido('2888', w('revés', fin=True, mas=-0.16), vol=0.95, ini=1.58, dur=0.8, fo=0.4)        # el destello del cristal, cuando la pantalla acaba de darse la vuelta
sonido('latido', w('Por fin', mas=-0.52), vol=0.15, dur=0.52, fo=0.12)                       # el mareo: su corazón, en la pausa
