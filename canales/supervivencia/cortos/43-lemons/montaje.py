# Montaje del corto 43 de supervivencia, «Le quedaban cinco minutos de aire» (Chris Lemons, buzo; mar del Norte, 18 de septiembre de 2012): el décimo con el
# arranque «A este hombre…». Lo que lo distingue: el mar en 3D y a escala (video/maqueta/mar.c), del barco en la tormenta al fondo, con el cable por el que le
# llega todo; y los 33 minutos en casillas, cinco de aire y 28 sin nada, que cuentan encima desde que revienta. Con una zona interior:
#   0–7 gancho y el secreto tachado → 7–18 quién es y lo que cuelga de un cable → 18–33 el barco se va, y el cable revienta → 33–51 a oscuras: cinco minutos, la
#   campana que no está, a quién le habla → 51–58 el robot: la mano, y ya no → 58–69 el barco vuelve; dos soplos → 69–79 el secreto: el frío → 79–87 vuelve a
#   bajar, se casa, y la pregunta
# Una tensión: ¿cómo se aguantan 28 minutos sin aire? A Lemons y a su compañero, siempre con el casco puesto, de espaldas o de lejos: son personas reales.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
QUIEN = dict(clase='etiqueta', x=80, tam=76)


def mar(id, desde, clip, *puntos):
    """Un plano del mar en 3D (recursos/mar.json, video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'mar', desde, clip=clip, puntos={n: p[n] for n in puntos})


# 0–7 s. EL GANCHO Y EL SECRETO.
escena('s01', 'gancho', 0, foto='gancho', conf=dict(modo='inicio', cifra='<small>A este hombre<br>le quedaban</small><br>5 minutos', tam=200, interlinea=0.98, y=104, linea='de aire', tam_linea=190, late=['cinco', 1, 0.0], en_cifra=None))
escena('s02', 'celdas', w('Tardaron', mas=-0.12), foto='ovillo')
escena('s03', 'ficha', w('Y lo salvó', mas=-0.12), fondo='hielo', conf=dict(cab='LO QUE LO SALVÓ', linea='Lo mismo que lo mataba:', tapada='el frío', tam=236, modo='oculta', en=0.03, fondo_en=0.0, escribe=[['salvó', 1, -0.05], ['justo', 1, 0.0]], barra=['justo', 1, 0.05], late=['matando', 1, -0.05]))

# 7–18 s. QUIÉN ES, Y LO QUE CUELGA DE UN CABLE.
escena('s04', 'foto', w('Dos mil', mas=-0.12), foto='barco', conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[dict(html='2012', clase='grande', x=70, y=196, tam=300, en=['Dos', 1, 0.0], modo='grande'), dict(html='Mar del Norte', clase='sello', x=76, y=470, tam=112, en=['mar', 1, 0.0], modo='sello')]))
escena('s05', 'foto', w('Cris', mas=-0.12), foto='trabajo', conf=dict(camara=[1.12, 1.0, 0, 0], textos=[dict(QUIEN, html='Chris Lemons', y=214, en=['Cris', 1, 0.0], modo='aparece'), dict(html='buzo', clase='diario', x=84, y=330, tam=70, en=['buzo', 1, 0.0], modo='aparece')]))
mar('s06', w('arregla', mas=-0.12), 'baja', *[f'm{i}' for i in range(10, 91, 10)])
mar('s07', w('Un solo', mas=-0.12), 'cable', 'chris', 'campana')

# 18–33 s. EL BARCO SE VA, Y EL CABLE REVIENTA.
escena('s08', 'foto', w('Arriba', 1, mas=-0.12), foto='barco', conf=dict(camara=[1.5, 1.32, 0, 40], origen='50% 46%', pulso=12, textos=[dict(html='Tormenta', clase='golpe', x=76, y=214, tam=170, en=['tormenta', 1, 0.0], modo='grande')]))
escena('s09', 'foto', w('Y falla', mas=-0.12), foto='puente', conf=dict(camara=[1.0, 1.14, 0, 0], techo=True, filtros=[[['falla', 1, 0.0], 0.06, 'brightness(1.5) saturate(1.3) contrast(1)'], [['falla', 1, 0.12], 0.2, 'brightness(0.85) saturate(1.1) contrast(1)'], [['sujeta', 1, 0.0], 0.06, 'brightness(1.4) saturate(1.3) contrast(1)'], [['sujeta', 1, 0.12], 0.2, 'brightness(0.85) saturate(1.1) contrast(1)']],
       textos=[dict(html='Falla el control', clase='sello', x=76, y=214, tam=130, en=['falla', 1, 0.0], modo='sello')]))
mar('s10', w('Ocho', mas=-0.12), 'deriva', 'chris')
escena('s11', 'foto', w('Su compañero', mas=-0.12), foto='manos', conf=dict(camara=[1.0, 1.16, 0, 0], textos=[dict(QUIEN, html='Dave', y=214, en=['Deiv', 1, 0.0], modo='aparece'), dict(html='su compañero', clase='diario', x=84, y=330, tam=62, en=['Deiv', 1, 0.1], modo='aparece')]))
mar('s12', w('El barco se', mas=-0.12), 'dave', 'dave')
escena('s13', 'foto', w('El cable', mas=-0.12), foto='cable', conf=dict(camara=[1.0, 1.08, 0, 0], pulso=5))
escena('s14', 'foto', w('Cruje', mas=-0.10), foto='cable', conf=dict(camara=[1.42, 1.48, 0, 0], pulso=9, temblores=[[['Cruje', 1, 0.05], 10]]))
escena('s15', 'foto', w('Se tensa', mas=-0.10), foto='cable', conf=dict(camara=[1.95, 2.25, 0, 0], pulso=17, temblores=[[['tensa', 1, 0.05], 14]]))
CORTA = w('revienta', fin=True, mas=-0.12)
escena('s16', 'apagon', CORTA)

# 33–51 s. A OSCURAS: CINCO MINUTOS.
escena('s17', 'foto', w('Le queda', mas=-0.12), foto='botella', conf=dict(camara=[1.0, 1.16, 0, 0], textos=[dict(html='Emergencia', clase='golpe', x=76, y=214, tam=130, en=['emergencia', 1, 0.0], modo='grande'), dict(html='5 minutos', clase='sello', x=76, y=352, tam=140, en=['cinco', 2, 0.0], modo='sello')]))
escena('s18', 'foto', w('Trepa', mas=-0.12), foto='trepa', conf=dict(camara=[1.14, 1.0, 0, 0], brillo=0.85))
escena('s19', 'hueco', w('buscando', mas=-0.10), foto='nada', sitio=[560, 740, 1.5], n=2)
escena('s20', 'foto', w('Entonces', mas=-0.12), foto='ovillo', conf=dict(camara=[1.22, 1.06, 0, 0], brillo=0.95))
escena('s21', 'foto', w('y le pide', mas=-0.10), foto='casa', conf=dict(camara=[1.0, 1.14, 0, 0], textos=[dict(QUIEN, html='Morag', y=214, en=['Mórag', 1, 0.0], modo='aparece'), dict(html='su prometida', clase='diario', x=84, y=330, tam=62, en=['prometida', 1, -0.1], modo='aparece')]))
escena('s22', 'manometro', w('Respira lo', mas=-0.12), foto='botella')

# 51–58 s. EL ROBOT.
escena('s23', 'foto', w('Minuto veintidós', mas=-0.12), foto='robot', conf=dict(camara=[0.98, 1.22, 0, 0], textos=[dict(html='Minuto 22', clase='golpe', x=76, y=214, tam=150, en=['veintidós', 1, 0.0], modo='grande')]))
escena('s24', 'foto', w('Todavía', mas=-0.12), foto='pantalla', conf=dict(camara=[1.0, 1.16, 0, 0], textos=[dict(html='Mueve la mano', clase='diario', x=80, y=230, tam=60, en=['mueve', 1, 0.0], modo='escribe')]))
escena('s25', 'foto', w('Minuto veinticinco', mas=-0.12), foto='pantalla', conf=dict(camara=[1.5, 1.6, 0, 0], brillo=0.8, filtros=[[['no', 3, 0.0], 0.15, 'brightness(0.5) saturate(0.2) contrast(1)']], textos=[dict(html='Minuto 25', clase='golpe', x=76, y=214, tam=150, en=['veinticinco', 1, 0.0], modo='grande'), dict(html='Ya no', clase='sello', x=76, y=372, tam=140, en=['Ya', 2, 0.0], modo='sello')]))

# 58–69 s. EL BARCO VUELVE. DOS SOPLOS.
mar('s26', w('Por fin', mas=-0.12), 'vuelve', 'chris')
escena('s27', 'foto', w('Deiv sale', mas=-0.12), foto='rescate', conf=dict(camara=[1.0, 1.16, 0, 0]))
escena('s28', 'foto', w('Le quitan', mas=-0.12), foto='casco', conf=dict(camara=[1.0, 1.14, 0, 0], filtros=[[['azul', 1, -0.05], 0.4, 'brightness(0.62) saturate(0.5) contrast(1) hue-rotate(170deg)']], textos=[dict(html='No respira', clase='golpe', x=76, y=214, tam=150, en=['No', 4, 0.0], modo='grande')]))
escena('s29', 'soplos', w('Dos soplos', mas=-0.12))
escena('s30', 'foto', w('Y respira', mas=-0.08), foto='campana', conf=dict(camara=[1.12, 1.0, 0, 0], filtros=[[0.0, 0.5, 'brightness(1.12) saturate(1.05) contrast(1)']], textos=[dict(html='Respira', clase='golpe', x=76, y=214, tam=210, en=['respira', 3, 0.0], modo='grande')]))

# 69–79 s. EL SECRETO: EL FRÍO.
escena('s31', 'ficha', w('Cómo', mas=-0.12), fondo='hielo', conf=dict(cab='LO QUE LO SALVÓ', linea='Lo mismo que lo mataba:', tapada='el frío', tam=236, modo='revela', en=0.0, quita=['frío', 1, 0.0], fondo_en=0.0))
escena('s32', 'frio', w('El agua', mas=-0.12), foto='hielo', ntres=2)

# 79–87 s. VUELVE A BAJAR, SE CASA, Y LA PREGUNTA.
escena('s33', 'foto', w('Tres semanas', mas=-0.12), foto='baja', conf=dict(camara=[1.0, 1.14, 0, 0], techo=True, textos=[dict(html='3 semanas', clase='golpe', x=76, y=210, tam=180, en=['Tres', 3, 0.0], modo='grande'), dict(html='después', clase='sello', x=76, y=392, tam=130, en=['después', 1, 0.0], modo='sello')]))
escena('s34', 'foto', w('Y se casó', mas=-0.12), foto='boda', conf=dict(camara=[1.1, 1.0, 0, 0], suave=0.9))
escena('s35', 'gancho', w('Si te', mas=-0.12), foto='gancho', conf=dict(modo='vuelta', cifra='¿A quién le<br>hablarías?', tam=206, interlinea=0.99, y=196, linea='', en_cifra=['quién', 1, -0.14], en_linea=['quién', 1, 0.0]))
DURACION = w('hablarías', fin=True, mas=1.3)

# --- Los 33 minutos, encima: de la botella a la aguja, y del robot al casco
PARA = w('casco', fin=True, mas=0.05)
encima('min1', 'minutos', w('Le queda', mas=-0.12), w('Respira lo', mas=-0.12), pasos=[[w('emergencia'), 0], [w('Respira lo'), 4.7]], fin=w('cinco', 2))
encima('min2', 'minutos', w('Minuto veintidós', mas=-0.12), w('Dos soplos', mas=-0.12), fin=PARA,
       pasos=[[w('Minuto', 1), 5], [w('veintidós', mas=0.08), 22], [w('Minuto', 2), 24], [w('veinticinco'), 25], [w('Por fin'), 26], [w('vuelve', fin=True), 30], [w('campana', 2), 32], [PARA, 33]])

sin_subtitulos(0, w('Tardaron', mas=-0.14))              # el gancho
sin_subtitulos(w('quién', mas=-0.16), DURACION)           # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se calla cuando revienta el cable, y vuelve cuando respira.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('tensa', mas=0.0), 0.085), (CORTA, 0.026), (w('Trepa', mas=0.0), 0.042), (w('buscando', mas=0.0), 0.075), (w('último', mas=0.0), 0.075), (w('queda', 2, fin=True, mas=0.2), 0.026), (w('Minuto', 1), 0.03), (w('robot', mas=0.0), 0.07),
               (w('Minuto', 2), 0.07), (w('no', 4), 0.03), (w('Por fin', mas=0.0), 0.07), (w('azul', mas=0.0), 0.07), (w('respira', 2, fin=True), 0.038), (w('respira', 3, mas=0.0), 0.034), (w('respira', 3, fin=True), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, en las pausas de la voz (se ajustan con audio/revisar_mezcla.py). Las burbujas abren y cierran el corto.
sonido('0183', 0.0, vol=0.10, ini=6.3, dur=2.6, fi=0.03, fo=0.8)                                              # bajo el agua
sonido('2570', w('matando', 1, fin=True, mas=0.05), vol=0.097, ini=2.0, dur=w('arregla') - w('matando', 1, fin=True) + 0.4, fi=0.3, fo=0.5)       # la tormenta
sonido('0183', w('arregla', mas=0.3), vol=0.06, ini=8.0, dur=4.0, fi=0.5, fo=1.0)                              # y abajo
sonido('2570', w('calor', 1, fin=True, mas=0.05), vol=0.16, ini=6.0, dur=w('Y falla') - w('calor', 1, fin=True) + 0.3, fi=0.15, fo=0.4)
sonido('0173', w('tormenta', fin=True, mas=0.02), vol=0.036, dur=w('Ocho') - w('tormenta', fin=True), fi=0.02, fo=0.1)                       # la alarma del puente
sonido('0303', w('hierro', fin=True, mas=0.0), vol=0.077, dur=0.5, fo=0.15)                                     # el cable cruje
sonido('1818', w('Cruje', fin=True, mas=0.0), vol=0.4, dur=0.5, fo=0.1)
sonido('0303', w('tensa', fin=True, mas=0.02), vol=0.174, dur=0.78, fo=0.05)
sonido('2853', CORTA, vol=0.194, dur=0.35, fo=0.2)                                                             # revienta
sonido('1023', CORTA + 0.02, vol=0.271, dur=1.0, fo=0.6)
sonido('0183', w('calor', 2, fin=True, mas=0.0), vol=0.097, ini=7.7, dur=0.65, fi=0.03, fo=0.2)                # abre la botella
for i in range(2):
    sonido('latido', w('queda', 2, fin=True, mas=0.2 + 0.62 * i), vol=0.19 - 0.05 * i, dur=0.5, fo=0.12)      # la última bocanada
sonido('1501', w('campana', 2, fin=True, mas=0.02), vol=0.155, dur=0.55, fo=0.2)                                # la escotilla
sonido('2132', w('boca', 1, fin=True, mas=-0.1), vol=0.10, ini=0.3, dur=0.5, fi=0.1, fo=0.2)                   # un soplo
sonido('2132', w('boca', 2, fin=True, mas=0.0), vol=0.087, ini=0.3, dur=0.9, fi=0.1, fo=0.4)                    # y otro
sonido('0183', DURACION - 1.5, vol=0.12, ini=4.8, dur=1.5, fi=0.7, fo=0.03)                                   # las burbujas vuelven, para empalmar con el principio
