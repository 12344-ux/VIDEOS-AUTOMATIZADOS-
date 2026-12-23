# Montaje del corto 36 de supervivencia, «Se lo tragó una ballena» (Michael Packard, 11 de junio de 2021, frente a Provincetown): el quinto con el
# arranque «A este hombre…» (los otros, 32 a 35). Lo que lo distingue: un cronómetro en tiempo real corre encima de todo lo que pasa dentro de la
# boca, y la voz está medida para que sean treinta segundos de verdad (de «negro», 17,47 s, a «Treinta», 47,50 s). Con una zona interior:
#   0–2 gancho → 2–8 el dilema: treinta segundos, vivo, y el secreto tachado (la garganta) → 8–17 cómo bucea y la embestida → 17–47,5 dentro, con el
#   cronómetro → 47,5–57 sale volando → 58–67 por qué no se lo tragó: se destapa el secreto → 67–79 en Chile pasa otra vez, y con cámara → la pregunta
# Una tensión: ¿qué lo salvó? A él y a los dos de Chile, nunca de cara. Lo de Chile lleva «recreación»: el vídeo de verdad existe y es de ellos.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapas.json')))
QUIEN = dict(clase='etiqueta', x=80, tam=76)
NEGRO = w('negro')              # aquí empieza el cronómetro
TREINTA = w('Treinta', 2)       # y aquí llega a 0:30 (30,03 s después)

# 0–2 s. EL GANCHO: desde dentro de la boca.
escena('s01', 'gancho', 0, foto='gancho', conf=dict(modo='inicio', camara=[1.12, 0, 40], cifra='<small>A este hombre</small><br>se lo tragó', tam=196, interlinea=0.98, y=206,
       linea='una ballena', tam_linea=150, late=['ballena', 1, 0.0]))
escena('s02', 'foto', w('Estuvo', mas=-0.14), foto='dentro', conf=dict(camara=[1.22, 1.1, 0, 20], techo=True, temblores=[['treinta', 1, 0.05]], textos=[
    dict(html='30', clase='grande', x=70, y=214, tam=430, en=['treinta', 1, -0.04], modo='grande'), dict(html='segundos', clase='sello', x=76, y=592, tam=140, en=['segundos', 1, -0.02], modo='sello')]))
escena('s03', 'foto', w('Y salió', mas=-0.12), foto='muelle', conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[
    dict(html='Salió vivo', clase='sello', x=76, y=214, tam=196, en=['vivo', 1, -0.05], modo='sello')]))
# 5,5–8 s. EL SECRETO TACHADO.
escena('s04', 'ficha', w('Lo salvó', mas=-0.12), fondo='dentro', conf=dict(cab='DEL TAMAÑO DE TU PUÑO', linea='Lo salvó…', tapada='la garganta<br>de la ballena', tam=150, modo='oculta',
       en=0.03, fondo_en=0.0, escribe=[['Lo', 2, 0.0], ['algo', 1, 0.0]], barra=['algo', 1, 0.0], late=['puño', 1, -0.1]))

# 8–17 s. QUIÉN ES Y LA EMBESTIDA.
escena('s05', 'mapa', w('Estados', mas=-0.12), conf=dict(camara=[[430, 800, 1.5], [MAPA['cod'][0] + 14, MAPA['cod'][1] + 6, 15]], va=[0.0, 1.5], capas=[['resto', MAPA['canada']], ['prota', MAPA['eeuu']]],
       nombres=[['ESTADOS UNIDOS', *MAPA['et_eeuu']], ['ATLÁNTICO', *MAPA['et_atlantico'], 'agua']], puntos=[dict(xy=MAPA['cod'], en=0.9)],
       textos=[dict(html='Cape Cod', y=206, tam=206, en=['Unidos', 1, 0.0]), dict(html='junio de 2021', clase='sello', y=418, tam=112, en=['dos', 1, 0.0], modo='sello')]))
escena('s06', 'foto', w('Máikel', 1, mas=-0.12), foto='buzo', conf=dict(camara=[1.0, 1.09, 0, 0], techo=True, textos=[
    dict(QUIEN, html='Michael Packard · 56 años', y=214, en=['Pákard', 1, 0.0], modo='aparece'), dict(QUIEN, html='pesca langostas a mano', y=318, tam=64, en=['bucea', 1, 0.0], modo='aparece')]))
escena('s07', 'foto', w('Ya casi', mas=-0.12), foto='baja', conf=dict(camara=[1.0, 1.14, 0, -46], techo=True, textos=[
    dict(html='14 <i class="m">m</i>', clase='grande', x=76, y=214, tam=300, en=['toca', 1, 0.0], modo='grande')]))
escena('s08', 'foto', w('Y de pronto', mas=-0.10), foto='ataque', conf=dict(camara=[1.0, 1.34, 0, 40], origen='50% 45%', filtros=[[0.0, 0.9, 'brightness(0.62) saturate(0.7) contrast(1)'], [['camión', 1, -0.12], 0.14, 'brightness(1.2) saturate(1.1) contrast(1.1)']],
       temblores=[['atropellara', 1, 0.1], ['camión', 1, 0.0], ['camión', 1, 0.24]]))

# 17,5–47,5 s. DENTRO, EN TIEMPO REAL.
encima('crono', 'cronometro', NEGRO, TREINTA)
escena('s09', 'cierra', w('Todo', 1, mas=-0.10), foto='ataque', cierra=['negro', 1, 0.0], zoom0=1.34, zoom1=1.9)
escena('s10', 'foto', w('Y el tubo', mas=-0.10), foto='regulador', conf=dict(camara=[1.0, 1.12, -60, 60], techo=True, brillo=0.5, filtros=[[['tubo', 1, 0.0], 0.3, 'brightness(1) saturate(1) contrast(1)']], temblores=[['salió', 2, 0.05]]))
escena('s11', 'foto', w('Lo busca', mas=-0.12), foto='regulador', conf=dict(camara=[1.5, 1.62, 330, -260], techo=True, brillo=0.42, pulso=16))
escena('s12', 'foto', w('y lo encuentra', mas=-0.08), foto='mano', conf=dict(camara=[1.14, 1.0, 0, 0], brillo=0.5, filtros=[[['encuentra', 1, -0.05], 0.16, 'brightness(1.08) saturate(1) contrast(1)']], temblores=[['encuentra', 1, 0.05]]))
escena('s13', 'foto', w('Piensa: un', mas=-0.12), foto='tiburon', conf=dict(camara=[1.0, 1.2, 0, 20], filtros=[[['Pero', 1, -0.05], 0.3, 'brightness(0.42) saturate(0) contrast(1)']], textos=[
    dict(html='Sin dientes', clase='sello', x=76, y=470, tam=190, en=['dientes', 1, -0.06], modo='sello')]))
escena('s14', 'revela', w('Y entonces lo', mas=-0.12), foto='ballena', modo='revela', boca=[250, 900], talla=0.34, zoom=2.6, mar='#0b0a09')
escena('s15', 'boca', w('La lengua', mas=-0.12), modo='aprieta')
escena('s16', 'foto', w('Empuja', mas=-0.12), foto='dentro', conf=dict(camara=[1.3, 1.36, 0, 40], brillo=0.82, temblores=[['Empuja', 1, 0.05], ['Empuja', 1, 0.3]]))
escena('s17', 'foto', w('Patea', mas=-0.10), foto='dentro', conf=dict(camara=[1.62, 1.56, -70, -330], brillo=0.82, temblores=[['Patea', 1, 0.04], ['Patea', 1, 0.28]]))
escena('s18', 'foto', w('No se abre', mas=-0.10), foto='dentro', conf=dict(camara=[1.18, 1.1, 0, 0], brillo=0.6, filtros=[[['abre', 1, 0.0], 0.3, 'brightness(0.32) saturate(0.5) contrast(1)']], temblores=[['abre', 1, 0.0]], textos=[
    dict(html='No se abre', clase='sello', x=76, y=640, tam=190, en=['No', 3, -0.08], modo='sello')]))
escena('s19', 'respira', w('Se obliga', mas=-0.01), foto='dentro')
escena('s20', 'foto', w('Piensa en su', mas=-0.14), foto='familia', conf=dict(camara=[1.0, 1.07, 0, 0], techo=True, brillo=0.92))
escena('s21', 'foto', w('«Así', mas=-0.16), foto='dentro', conf=dict(camara=[1.36, 1.5, 0, 30], brillo=0.24, textos=[
    dict(html='«Así vas a', clase='diario', x=80, y=480, tam=108, en=['Así', 1, 0.0], modo='escribe', duracion=0.42), dict(html='morir, Michael.', clase='diario', x=80, y=600, tam=108, en=['morir', 1, 0.0], modo='escribe', duracion=0.62),
    dict(html='En la boca', clase='diario', x=80, y=790, tam=108, en=['En', 4, 0.0], modo='escribe', duracion=0.42), dict(html='de una ballena».', clase='diario', x=80, y=910, tam=104, en=['de', 5, 0.0], modo='escribe', duracion=0.6)]))
escena('s22', 'treinta', TREINTA, foto='dentro')

# 49–58 s. LA LUZ.
escena('s23', 'foto', w('Y de repente', mas=-0.10), foto='gancho', conf=dict(camara=[1.05, 1.22, 0, -60], origen='50% 68%', brillo=0.07, filtros=[[['hay', 1, -0.12], 0.5, 'brightness(1.3) saturate(1.05) contrast(1)']]))
escena('s24', 'revela', w('La ballena sube', mas=-0.10), foto='ballena', modo='sube', boca=[250, 900], talla=0.34, zoom=1, mar='#0e2f38')
escena('s25', 'foto', w('sacude', mas=-0.08), foto='gancho', conf=dict(camara=[1.4, 1.5, 0, -40], origen='50% 68%', pulso=46, temblores=[0.1, 0.34, 0.58, 0.82, 1.06]))
escena('s26', 'foto', w('y lo escupe', mas=-0.10), foto='escupe', conf=dict(camara=[1.24, 1.0, 0, 0], temblores=[['escupe', 1, 0.0], ['escupe', 1, 0.22]]))
escena('s27', 'foto', w('Su compañero', mas=-0.12), foto='barco', conf=dict(camara=[1.0, 1.1, 0, 20]))
escena('s28', 'foto', w('Ni un hueso', mas=-0.12), foto='muelle', conf=dict(camara=[1.2, 1.26, 0, 30], techo=True, textos=[
    dict(html='Ni un hueso', clase='golpe', x=76, y=206, tam=190, en=['Ni', 1, 0.0], modo='grande'), dict(html='roto', clase='sello', x=76, y=386, tam=220, en=['roto', 1, -0.05], modo='sello')]))

# 58–67 s. NADIE LE CREE, Y EL SECRETO.
escena('s29', 'mentiroso', w('En internet', mas=-0.12), foto='muelle')
escena('s30', 'boca', w('¿Y por', mas=-0.12), modo='garganta')
escena('s31', 'ficha', w('La garganta', mas=-0.12), fondo='puno', conf=dict(cab='DEL TAMAÑO DE TU PUÑO', linea='Lo salvó…', tapada='la garganta<br>de la ballena', tam=150, modo='revela',
       en=0.0, quita=['garganta', 1, 0.05], fondo_en=0.9, sube=90))
escena('s32', 'foto', w('es del', mas=-0.10), foto='puno', conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, temblores=[['puño', 2, 0.05]], textos=[
    dict(html='un puño', clase='sello', x=76, y=214, tam=236, en=['puño', 2, -0.05], modo='sello')]))

# 67–79 s. Y EN CHILE, CON CÁMARA.
escena('s33', 'mapa', w('Cuatro', mas=-0.12), conf=dict(camara=[[470, 640, 1.0], [MAPA['aguila'][0], MAPA['aguila'][1], 9]], va=[0.5, 2.3], capas=[['resto', MAPA['vecinos']], ['prota', MAPA['chile']]],
       nombres=[['CHILE', *MAPA['et_chile']], ['ARGENTINA', *MAPA['et_argentina']]], puntos=[dict(xy=MAPA['aguila'], en=1.3)],
       textos=[dict(html='+4 años', y=206, tam=230, en=['años', 1, 0.0]), dict(html='Chile, 2025', clase='sello', y=430, tam=124, en=['Chile', 1, 0.0], modo='sello')]))
TRAGA = w('esto', fin=True, mas=0.08)
encima('visor', 'grabando', w('un papá', mas=-0.12), w('Y esta', mas=-0.12), traga=TRAGA)
escena('s34', 'foto', w('un papá', mas=-0.12), foto='kayak', conf=dict(camara=[1.1, 1.2, 0, 0], pulso=11))
escena('s35', 'foto', TRAGA - 0.04, foto='traga', conf=dict(camara=[1.12, 1.3, 0, 0], pulso=22, temblores=[0.05, 0.28, 0.5]))
escena('s36', 'foto', TRAGA + 0.95, foto='vacio', conf=dict(camara=[1.1, 1.16, 0, 0], pulso=14))
escena('s37', 'foto', TRAGA + 3.0, foto='flota', conf=dict(camara=[1.2, 1.1, 0, 0], pulso=11, temblores=[0.03], textos=[
    dict(html='ileso', clase='sello', x=100, y=640, tam=210, en=['ileso', 1, -0.05], modo='sello')]))
escena('s38', 'telefono', w('Y esta', mas=-0.12), foto='traga')
# LA PREGUNTA, y la imagen del principio.
escena('s39', 'gancho', w('Y tú', mas=-0.16), foto='gancho', conf=dict(modo='vuelta', cifra='¿Le habrías<br>creído?', tam=194, interlinea=0.99, y=206, linea='', en_cifra=['habrías', 1, -0.1], en_linea=['creído', 1, 0.0]))

DURACION = w('creído', fin=True, mas=1.5)
sin_subtitulos(0, w('Estuvo', mas=-0.12))                                    # el gancho
sin_subtitulos(w('¿le', 2, mas=-0.1), DURACION)                               # la pregunta
sin_subtitulos(w('«Así', mas=-0.1), w('ballena', 3, fin=True, mas=0.2))

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando todo se pone negro y en los dos golpes; con la luz, vuelve.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('camión', mas=0.2), 0.085), (NEGRO, 0.038), (w('No ve', mas=0.0), 0.038), (w('boca', 1, mas=0.0), 0.06), (w('dientes', fin=True, mas=0.0), 0.06), (w('dientes', fin=True, mas=0.35), 0.026),
               (w('entiende', mas=0.0), 0.03), (w('ballena', 2, mas=0.1), 0.085), (w('morir', mas=0.0), 0.085), (w('ballena', 3, fin=True, mas=0.0), 0.028), (w('Treinta', 2, mas=0.0), 0.03),
               (w('luz', mas=0.0), 0.09), (w('Y pasa', mas=0.0), 0.085), (TRAGA, 0.06), (w('La ballena lo', mas=0.0), 0.06), (w('Sale', mas=0.0), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, en las pausas de la voz (se ajustan con audio/revisar_mezcla.py).
sonido('0183', 0.0, vol=0.10, ini=6.3, dur=2.2, fi=0.03, fo=0.8)                                   # burbujas: bajo el agua
sonido('1519', w('camión', fin=True, mas=0.0), vol=0.20, ini=0.27, dur=0.55, fi=0.01, fo=0.3)     # el golpe
for i in range(2):
    sonido('latido', w('negro', fin=True, mas=0.22 + 0.66 * i), vol=0.17, dur=0.5, fo=0.12)        # a oscuras, su corazón
sonido('0183', w('boca', 1, fin=True, mas=0.0), vol=0.15, ini=6.5, dur=0.55, fi=0.02, fo=0.15)    # se le escapa el aire
sonido('0183', w('encuentra', fin=True, mas=0.02), vol=0.16, ini=7.7, dur=0.6, fi=0.03, fo=0.2)   # y vuelve a respirar
sonido('latido', w('dientes', fin=True, mas=0.24), vol=0.17, dur=0.5, fo=0.12)                     # antes de entenderlo
for i in range(2):
    sonido('latido', w('ballena', 3, fin=True, mas=0.18 + 0.56 * i), vol=0.17, dur=0.5, fo=0.12)   # y antes de los treinta segundos
sonido('1521', w('escupe', fin=True, mas=0.07), vol=0.115, ini=0.30, dur=1.0, fi=0.01, fo=0.7)     # sale volando del agua
sonido('1519', TRAGA + 0.05, vol=0.24, ini=0.28, dur=1.0, fi=0.01, fo=0.5)                                # la ballena de Chile
sonido('1521', w('segundos', 3, fin=True, mas=-0.02), vol=0.13, ini=0.29, dur=0.6, fi=0.02, fo=0.35)  # lo suelta
sonido('0183', DURACION - 1.35, vol=0.15, ini=4.95, dur=1.35, fi=0.7, fo=0.03)                     # las burbujas vuelven, para empalmar con el principio
