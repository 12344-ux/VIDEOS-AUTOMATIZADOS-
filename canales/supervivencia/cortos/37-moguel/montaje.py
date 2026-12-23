# Montaje del corto 37 de supervivencia, «Lo fusilaron y vivió 61 años más» (Wenceslao Moguel, batalla de Halachó, Yucatán, marzo de 1915): el sexto con
# el arranque «A este hombre…». Lo que lo distingue: las balas se cuentan una a una en una pared de adobe, la descarga y el tiro de gracia caen en un
# silencio, y el secreto tachado es el manto de un santo. Con una zona interior:
#   0–5,5 gancho → 5,5–8,5 el secreto tachado → 8,5–23 quién es y cómo caen → 23–42 el pelotón, la cuenta de las balas y el tiro de gracia → 42–56 despierta
#   entre los muertos y lo tapan: se destapa el secreto → 56–77 lo que no tocaron las balas, Nueva York y el libro → la pregunta y la imagen del principio
# Una tensión: ¿cómo se sobrevive a eso? Las fuentes no se ponen de acuerdo (tres, siete, ocho o nueve balas; arrastrado o a gatas): la voz lo dice.
# Nada de cuerpos: los sombreros, la pared y el manto. Y a Moguel, de espaldas o con el sombrero tapándole la cara.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
QUIEN = dict(clase='etiqueta', x=80, tam=76)
DESCARGA = w('Dios', fin=True, mas=0.62)        # en la pausa que se le abrió a la voz (27,7 a 29,2 s)
GRACIA = w('gracia', 2, fin=True, mas=0.06)     # el tiro de gracia, en la pausa de los puntos suspensivos

# 0–5,5 s. EL GANCHO.
escena('s01', 'gancho', 0, foto='gancho', conf=dict(modo='inicio', camara=[1.1, 0, -30], cifra='<small>A este hombre</small><br>lo', tam=196, interlinea=0.98, y=206, linea='fusilaron', tam_linea=206, late=['fusilaron', 1, 0.0]))
escena('s02', 'foto', w('Le dieron', mas=-0.12), foto='pistola', conf=dict(camara=[1.0, 1.14, 0, 0], techo=True, textos=[
    dict(html='Y el tiro', clase='golpe', x=76, y=206, tam=170, en=['tiro', 1, -0.05], modo='grande'), dict(html='de gracia', clase='sello', x=76, y=372, tam=190, en=['gracia', 1, -0.08], modo='sello')]))
escena('s03', 'foto', w('Y vivió', mas=-0.12), foto='joven', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
    dict(html='+61', clase='grande', x=70, y=206, tam=420, en=['sesenta', 1, -0.04], modo='grande'), dict(html='años', clase='sello', x=76, y=578, tam=150, en=['años', 1, -0.02], modo='sello')]))
# 5,5–8,5 s. EL SECRETO TACHADO.
escena('s04', 'ficha', w('Esa noche', mas=-0.12), fondo='iglesia', conf=dict(cab='ESA NOCHE LO ESCONDIERON', linea='Debajo de…', tapada='el manto<br>del santo', tam=170, modo='oculta',
       en=0.03, fondo_en=0.0, escribe=[['escondieron', 1, 0.1], ['de', 2, 0.1]], barra=['algo', 1, 0.0], late=['sagrado', 1, -0.1]))

# 8,5–23 s. QUIÉN ES Y CÓMO CAEN.
escena('s05', 'mapa', w('Yucatán', mas=-0.12), conf=dict(camara=[[380, 760, 1.05], [MAPA['halacho'][0] + 40, MAPA['halacho'][1] - 6, 5.6]], va=[0.0, 1.7], capas=[['resto', MAPA['resto']], ['prota', MAPA['mexico']]],
       nombres=[['MÉXICO', *MAPA['et_mexico']], ['GOLFO', *MAPA['et_golfo'], 'agua']], puntos=[dict(xy=MAPA['halacho'], en=0.8, texto='Halachó')],
       textos=[dict(html='Yucatán', y=206, tam=220, en=['Yucatán', 1, 0.02]), dict(html='marzo de 1915', clase='sello', y=420, tam=116, en=['mil', 1, 0.0], modo='sello')]))
escena('s06', 'foto', w('Wenceslao', 1, mas=-0.12), foto='joven', conf=dict(camara=[1.24, 1.12, 0, 0], techo=True, textos=[dict(QUIEN, html='Wenceslao Moguel', y=214, en=['Moguel', 1, 0.0], modo='aparece')]))
escena('s07', 'foto', w('y pelea', mas=-0.10), foto='muchachos', conf=dict(camara=[1.16, 1.25, 0, 0], origen='50% 100%'))
escena('s08', 'foto', w('que nunca', mas=-0.08), foto='muchachos_cerca', conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[dict(html='Nunca han disparado', clase='etiqueta', x=80, y=214, tam=84, en=['disparado', 1, -0.1], modo='aparece')]))
escena('s09', 'mil', w('Enfrente', mas=-0.12))
escena('s10', 'foto', w('con ametralladoras', mas=-0.08), foto='ametralladoras', conf=dict(camara=[1.14, 1.0, 0, 0], temblores=[['ametralladoras', 1, 0.0], ['ametralladoras', 1, 0.22]]))
escena('s11', 'foto', w('Al caer', mas=-0.12), foto='rinden', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s12', 'reloj', w('El juicio', mas=-0.12), foto='juicio')

# 23–42 s. EL PELOTÓN.
escena('s13', 'grupos', w('Los fusilan', mas=-0.12), foto='pared')
escena('s14', 'foto', w('Se encomienda', mas=-0.12), foto='peloton', conf=dict(camara=[1.04, 1.32, 0, 0], origen='50% 30%', destellos=[DESCARGA - w('Se encomienda', mas=-0.12)], temblores=[DESCARGA - w('Se encomienda', mas=-0.12), DESCARGA - w('Se encomienda', mas=-0.12) + 0.22]))
escena('s15', 'cae', w('Las balas', mas=-0.10), foto='peloton')
escena('s16', 'pared', w('Unos', mas=-0.10), foto='pared')
escena('s17', 'vivo', w('Pero sigue', mas=-0.12), foto='noche')
escena('s18', 'foto', w('Entonces un', mas=-0.12), foto='coronel', conf=dict(camara=[1.0, 1.16, 0, -30]))
escena('s19', 'foto', w('con la pistola', mas=-0.10), foto='pistola', conf=dict(camara=[1.3, 1.18, 0, 0], origen='50% 100%', brillo=0.9))
escena('s20', 'foto', w('El tiro de', 2, mas=-0.12), foto='coronel_cerca', conf=dict(camara=[1.0, 1.1, 0, 0], brillo=0.8, filtros=[[['gracia', 2, 0.0], 0.3, 'brightness(0.4) saturate(0.3) contrast(1)']]))
escena('s21', 'foto', GRACIA, foto='sombrero', conf=dict(camara=[1.1, 1.0, 0, 0], brillo=0.95, destellos=[0.0], temblores=[0.02, 0.2]))
escena('s22', 'foto', w('Y poco', mas=-0.12), foto='jinete', conf=dict(camara=[1.0, 1.12, 0, 0], pulso=9))
escena('s23', 'orden', w('que no fusilen', mas=-0.12), foto='jinete')

# 45,6–56 s. DESPIERTA, Y EL MANTO.
escena('s24', 'parpados', w('Ya de', mas=-0.12), foto='noche', conf=dict(camara=[1.12, 1.04, 0, 0], abre=[[['despierta', 1, -0.05], 0.55], [['despierta', 1, 0.42], 0.0], [['despierta', 1, 0.6], 1.0]]))
escena('s25', 'parpados', w('Cree que', mas=-0.10), foto='noche', conf=dict(camara=[1.04, 1.2, 0, 0], abre=[[-1.0, 1.0]], tono=[['infierno', 1, -0.35], 0.5, '#ff3a10', 'multiply'], brillo=1.35))
escena('s26', 'foto', w('Cuentan', 2, mas=-0.12), foto='iglesia', conf=dict(camara=[1.0, 1.12, 0, 0]))
escena('s27', 'foto', w('Y que', mas=-0.12), foto='santo', conf=dict(camara=[1.16, 1.1, 0, 0], brillo=0.3))
escena('s28', 'ficha', w('con el manto', mas=-0.10), fondo='santo', conf=dict(cab='ESA NOCHE LO ESCONDIERON', linea='Debajo de…', tapada='el manto<br>del santo', tam=170, modo='revela', en=0.0, quita=['manto', 1, 0.0], fondo_fijo=1.0, fondo_luz=0.62, sube=140))
escena('s28b', 'foto', w('santo', 1, fin=True, mas=0.16), foto='santo', conf=dict(camara=[1.0, 1.1, 0, 0], brillo=0.62, filtros=[[0.0, 0.3, 'brightness(1.14) saturate(1.08) contrast(1)']]))

# 56–77 s. LO QUE NO TOCARON LAS BALAS, NUEVA YORK Y EL LIBRO.
escena('s29', 'cuerpo', w('En el hospital', mas=-0.12), modo='vital')
escena('s30', 'cuerpo', w('Le quedó', mas=-0.12), modo='cara')
escena('s31', 'foto', w('Y con ella', mas=-0.12), foto='broadway', conf=dict(camara=[1.0, 1.12, 0, 0]))
escena('s32', 'cartel', w('«El Fusilado»', mas=-0.12), foto='broadway')
escena('s33', 'foto', w('Una noche', mas=-0.12), foto='teatro', conf=dict(camara=[1.0, 1.14, 0, 20]))
escena('s34', 'foto', w('Había', mas=-0.12), foto='ametralladoras', conf=dict(camara=[1.0, 1.1, 0, 0], brillo=0.8, filtros=[[0.0, 0.05, 'brightness(0.85) saturate(0) contrast(1.1)']], techo=True, textos=[
    dict(html='1915', clase='grande', x=76, y=206, tam=300, en=['misma', 1, -0.05], modo='grande')]))
escena('s35', 'foto', w('Wenceslao lo', mas=-0.12), foto='escenario', conf=dict(camara=[1.0, 1.12, 0, 0], origen='50% 40%'))
escena('s36', 'libro', w('Al final', mas=-0.12), foto='libro', caja=[250, 560, 580, 0])
# LA PREGUNTA, y la imagen del principio.
escena('s37', 'foto', w('Y tú', mas=-0.14), foto='santo', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='¿Milagro?', clase='golpe', x=76, y=214, tam=212, en=['Milagro', 2, -0.08], modo='grande')]))
escena('s38', 'gancho', w('o mala', mas=-0.14), foto='gancho', conf=dict(modo='vuelta', cifra='¿O mala<br>puntería?', tam=212, interlinea=0.99, y=206, linea='', en_cifra=['mala', 1, -0.14], en_linea=['mala', 1, 0.0]))

DURACION = w('puntería', fin=True, mas=1.6)
sin_subtitulos(0, w('Y vivió', mas=-0.12))                                   # el gancho
sin_subtitulos(w('que no fusilen', mas=-0.1), w('Ya de', mas=-0.12))          # la orden
sin_subtitulos(w('«El Fusilado»', mas=-0.12), w('Una noche', mas=-0.12))      # el cartel
sin_subtitulos(w('Lo llamó', mas=0.4), w('Y tú', mas=-0.12))                  # el título del libro
sin_subtitulos(w('¿Milagro', 2, mas=-0.14), DURACION)                           # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira con la descarga y con el tiro de gracia; con el manto, sube.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('encomienda', mas=0.0), 0.085), (DESCARGA - 0.15, 0.026), (w('Las balas', mas=0.0), 0.028), (w('nueve', mas=0.0), 0.07), (w('mano', mas=0.0), 0.07), (w('El tiro de', 2, mas=0.0), 0.034),
               (w('Y poco', mas=0.0), 0.055), (w('orden', mas=0.0), 0.08), (w('manto', mas=0.0), 0.08), (w('santo', 1, fin=True, mas=0.2), 0.105), (w('En el hospital', mas=0.0), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, en las pausas de la voz (se ajustan con audio/revisar_mezcla.py).
sonido('2853', w('fusilaron', fin=True, mas=0.05), vol=0.2, dur=0.42, fo=0.2)                      # el gancho: un disparo
for i in range(5):
    sonido('2853', w('ametralladoras', fin=True, mas=0.03 + 0.085 * i), vol=0.09, dur=0.16, fo=0.05)   # la ráfaga
sonido('2816', w('hora', fin=True, mas=0.02), vol=0.45, ini=0.05, dur=0.5, fi=0.03, fo=0.12)        # el juicio, por reloj
sonido('1987', w('último', fin=True, mas=0.03), vol=0.55, dur=0.5, fo=0.1)                           # cargan los fusiles
for d, v in ((0.0, 0.40), (0.03, 0.28), (0.075, 0.24), (0.11, 0.18)):
    sonido('2853', DESCARGA + d, vol=v, dur=0.8, fo=0.3)                                           # la descarga, y silencio
sonido('2853', GRACIA + 0.03, vol=0.25, dur=1.0, fo=0.4)                                                  # el tiro de gracia
sonido('1470', w('nadie', fin=True, mas=0.0), vol=0.055, ini=2.0, dur=w('Cuentan', 2) - w('nadie', fin=True), fi=0.4, fo=0.9)   # la noche: grillos
sonido('2363', w('Fusilado»', fin=True, mas=0.02), vol=0.13, ini=1.0, dur=1.3, fi=0.1, fo=0.8)      # Nueva York aplaude
