# Montaje del corto 42 de supervivencia, «Le desapareció su país» (Serguéi Krikaliov, cosmonauta: 311 días en la Mir, de mayo de 1991 a marzo de 1992): el
# noveno con el arranque «A este hombre…». Lo que lo distingue: la Tierra de verdad en 3D (video/maqueta/orbita.c), con las quince repúblicas encendidas, que se
# apagan una a una en su fecha. Encima de todo el vuelo, en el rincón, los días que lleva arriba y el país, cada vez más chico. Con una zona interior:
#   0–7 gancho → 7–9 el secreto tachado → 9–19 quién es y qué deja abajo → 19–24 el golpe y las primeras que se van → 24–38 la nave que venía por él, con dos
#   invitados → 38–46 le piden quedarse; las vueltas y el país que encoge → 46–58 su ciudad, la bandera, quince países → 58–72 «abandonado»… y el secreto: podía
#   bajar cuando quisiera → 72–82 el regreso: subió soviético y bajó ruso → la pregunta y la ventana del principio
# Una tensión: ¿por qué no baja? A Krikaliov, de espaldas, de lejos o una silueta. Lo que dijo o sintió no se cuenta: solo lo que hizo.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
REC = lambda n: json.load(open(os.path.join(AQUI, 'recursos', n)))
MAPA, LETRAS = REC('mapa.json')['rep'], REC('letras.json')
PTS = lambda clip, nombres: {n: json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos'][n] for n in nombres}
QUIEN = dict(clase='etiqueta', x=80, tam=76)

# --- Cuándo se apaga cada república, en segundos del vídeo (los mismos tiempos que las pistas r1 a r15 de recursos/orbita.json)
SEVAN, VUELTAS, QUINCE = w('Moscú', fin=True, mas=0.08), w('Cada día', mas=-0.12), w('Donde', mas=-0.12)
P = REC('orbita.json')['planos']
NOMBRES = ['Rusia', 'Ucrania', 'Bielorrusia', 'Kazajistan', 'Uzbekistan', 'Turkmenistan', 'Kirguistan', 'Tayikistan', 'Georgia', 'Armenia', 'Azerbaiyan', 'Moldavia', 'Estonia', 'Letonia', 'Lituania']


def apaga(plano, desde):
    """{república: segundo del vídeo en que se apaga} de un plano del globo."""
    return {n: desde + P[plano]['pistas'][f'r{i}'][0][0] for i, n in enumerate(NOMBRES, 1) if isinstance(P[plano]['pistas'].get(f'r{i}'), list)}


APAGA = {**apaga('sevan', SEVAN), **apaga('vueltas', VUELTAS), **apaga('quince', QUINCE)}
REP = [dict(d=r['d'], t=round(APAGA[n], 2)) for r, n in zip(MAPA, NOMBRES)]

DESPEGA, ATERRIZA = w('Mayo', mas=-0.12), w('En marzo', mas=-0.12)
encima('dias', 'dias', DESPEGA, ATERRIZA, rep=REP, fin=w('Trescientos', fin=True, mas=0.1),
       pasos=[[w('despega'), 0], [w('tanques'), 92], [w('ir', fin=True), 98], [w('octubre'), 138], [w('vuelta'), 145], [w('dieciséis'), 146], [APAGA['Kazajistan'], 212], [w('diciembre'), 221],
              [w('Podía'), 250], [w('sola', fin=True), 300], [w('Trescientos', fin=True), 311]],
       tapa=[[w('Abajo', mas=-0.12), w('En agosto', mas=-0.12)], [SEVAN, w('En octubre', mas=-0.12)], [w('Pero adentro', mas=-0.12), w('Ya se lo', mas=-0.12)], [VUELTAS, w('Y él sigue', mas=-0.12)]],
       calla=[[w('El veinticinco', mas=-0.12), w('Donde había', mas=-0.12)], [w('Pero esto', mas=-0.12), w('Él y su', mas=-0.12)]])

# 0–7 s. EL GANCHO.
escena('s01', 'ventana', 0, modo='inicio', clip='ventana', frente='gancho_frente')
escena('s02', 'foto', w('mientras', mas=-0.12), foto='mir', conf=dict(camara=[1.16, 1.0, 0, 0]))
escena('s03', 'meses', w('Iba', mas=-0.12), foto='pasillo')
# 7–9 s. EL SECRETO TACHADO.
escena('s04', 'ficha', w('Y hay', mas=-0.12), fondo='periodicos', conf=dict(cab='LO QUE CASI NADIE CUENTA', linea='El «abandonado»…', tapada='podía bajar<br>cuando quisiera', tam=134, modo='oculta',
       en=0.03, fondo_en=0.0, escribe=[['algo', 1, -0.05], ['nadie', 1, -0.1]], barra=['nadie', 1, 0.0], late=['cuenta', 1, -0.1]))

# 9–19 s. QUIÉN ES, Y QUÉ DEJA ABAJO.
escena('s05', 'foto', DESPEGA, foto='despegue', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Mayo de<br>1991', clase='golpe', x=76, y=206, tam=170, en=['Mayo', 1, 0.0], modo='grande')]))
escena('s06', 'foto', w('Serguéi', mas=-0.12), foto='despegue', conf=dict(camara=[1.5, 1.32, 0, 60], origen='50% 62%', pulso=9, textos=[dict(QUIEN, html='Serguéi Krikaliov', y=214, en=['Serguéi', 1, 0.0], modo='aparece'), dict(html='cosmonauta', clase='diario', x=84, y=330, tam=62, en=['Krikaliov', 1, 0.1], modo='aparece')]))
escena('s07', 'foto', w('hacia', mas=-0.08), foto='mir', conf=dict(camara=[1.0, 1.14, 0, 0], textos=[dict(QUIEN, html='Estación Mir', y=214, en=['estación', 1, 0.0], modo='aparece')]))
escena('s08', 'globo', w('Abajo', mas=-0.12), clip='pais', puntos=[], van=[])

# 19–24 s. EL GOLPE Y LAS PRIMERAS QUE SE VAN.
escena('s09', 'foto', w('En agosto', mas=-0.12), foto='tanques', conf=dict(camara=[1.0, 1.12, 0, 0], pulso=7, techo=True, textos=[dict(html='19 de agosto', clase='golpe', x=76, y=206, tam=112, en=['agosto', 1, 0.0], modo='grande'), dict(html='Moscú', clase='sello', x=76, y=330, tam=120, en=['tanques', 1, 0.2], modo='sello')]))
escena('s10', 'globo', SEVAN, clip='sevan', puntos=PTS('sevan', ('Estonia', 'Letonia', 'Ucrania', 'Bielorrusia', 'Moldavia')),
       van=[[n, n, round(APAGA[n] - SEVAN, 2), dx, dy] for n, dx, dy in (('Estonia', -40, -72), ('Letonia', -40, -16), ('Ucrania', -100, -44), ('Bielorrusia', -70, -36), ('Moldavia', -190, -14))])

# 24–38 s. LA NAVE QUE VENÍA POR ÉL.
escena('s11', 'foto', w('En octubre', mas=-0.12), foto='soyuz', conf=dict(camara=[0.96, 1.24, 0, 0], textos=[dict(html='Octubre', clase='golpe', x=76, y=206, tam=150, en=['octubre', 1, 0.0], modo='grande')]))
escena('s12', 'asientos', w('Pero adentro', mas=-0.12), foto='asientos', modo='suben', sitio=[[265, 830], [549, 830], [828, 830]], hueco=[264, 610], brillo=0.72, no=0)
escena('s13', 'globo', w('Y un kazajo', mas=-0.12), clip='base', puntos=PTS('base', ('Kazajistan', 'Baikonur')), van=[])
escena('s14', 'asientos', w('De vuelta', mas=-0.12), foto='asientos', modo='bajan', sitio=[[265, 830], [549, 830], [828, 830]], hueco=[264, 610], brillo=0.6, no=1)

# 38–46 s. QUÉDATE. Y LAS VUELTAS.
escena('s15', 'foto', w('Ya se lo', mas=-0.12), foto='radio', conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[dict(html='«Quédate»', clase='golpe', x=70, y=214, tam=150, en=['quédate', 1, 0.0], modo='grande'), dict(html='Aceptó', clase='sello', x=76, y=372, tam=140, en=['aceptó', 1, 0.0], modo='sello')]))
escena('s16', 'globo', VUELTAS, clip='vueltas', puntos=[], van=[round(APAGA[n] - VUELTAS, 2) for n in ('Kirguistan', 'Uzbekistan', 'Tayikistan', 'Armenia', 'Azerbaiyan', 'Turkmenistan', 'Kazajistan')])

# 46–58 s. SU CIUDAD, LA BANDERA Y QUINCE PAÍSES.
escena('s17', 'senal', w('Hasta', mas=-0.12), foto='ciudad', caja=[156, 458, 806, 736, 0], letras=LETRAS)
escena('s18', 'bandera', w('El veinticinco', mas=-0.12), foto='bandera', asta=[536, 292, 1000], ancho=292, tapa=1004)
escena('s19', 'globo', QUINCE, clip='quince', puntos=[], van=[])
escena('s20', 'foto', w('Y él sigue', mas=-0.12), foto='afuera', conf=dict(camara=[1.28, 1.02, 0, 0]))

# 58–72 s. «ABANDONADO», Y EL SECRETO.
escena('s21', 'periodico', w('Los periódicos', mas=-0.12), foto='periodicos', caja=[372, 578, 480, 0.5], renglones=[[90, '¿Abandonado'], [80, 'en el espacio?']])
escena('s22', 'ficha', w('Pero esto', mas=-0.12), fondo='periodicos', conf=dict(cab='LO QUE CASI NADIE CUENTA', linea='El «abandonado»…', tapada='podía bajar<br>cuando quisiera', tam=134, modo='revela', en=0.0, quita=['Podía', 1, 0.0], fondo_ya=1.02))
escena('s23', 'foto', w('Él y su', mas=-0.12), foto='nave', conf=dict(camara=[1.0, 1.2, 0, 0], textos=[dict(html='Una nave', clase='golpe', x=76, y=220, tam=172, en=['nave', 2, 0.0], modo='grande'), dict(html='lista', clase='sello', x=76, y=398, tam=170, en=['lista', 1, 0.0], modo='sello')]))
escena('s24', 'foto', w('Pero si', mas=-0.12), foto='vacia', conf=dict(camara=[1.0, 1.14, 0, 0], filtros=[[['sola', 1, -0.05], 0.12, 'brightness(0.45) saturate(0.8) contrast(1)'], [['sola', 1, 0.12], 0.1, 'brightness(0.8) saturate(1) contrast(1)'], [['sola', 1, 0.26], 0.3, 'brightness(0.16) saturate(0.6) contrast(1)']]))
escena('s25', 'foto', w('Así que', mas=-0.12), foto='pasillo', conf=dict(camara=[1.3, 1.16, 0, 0], techo=True, textos=[dict(html='311', clase='grande', x=70, y=206, tam=430, en=['Trescientos', 1, 0.0], modo='grande'), dict(html='días', clase='sello', x=76, y=590, tam=170, en=['días', 1, 0.0], modo='sello')]))

# 72–84 s. EL REGRESO Y LA PREGUNTA.
escena('s26', 'foto', ATERRIZA, foto='capsula', conf=dict(camara=[1.14, 1.26, 0, 0], origen='50% 100%', suave=0.9, textos=[dict(html='Marzo de 1992', clase='golpe', x=76, y=214, tam=130, en=['marzo', 1, 0.0], modo='grande')]))
escena('s27', 'foto', w('No puede ni', mas=-0.12), foto='cargado', conf=dict(camara=[1.14, 1.0, 0, 0], suave=0.9, pulso=7))
escena('s28', 'parche', w('Subió', mas=-0.12), foto='parche', caja=[252, 652, 610, 420, -2])
escena('s29', 'foto', w('Y dos años', mas=-0.12), foto='shuttle', conf=dict(camara=[2.3, 2.0, 0, 0], origen='50% 72%', pulso=10))
escena('s30', 'foto', w('en una nave', mas=-0.12), foto='shuttle', conf=dict(camara=[1.12, 1.0, 0, 0], suave=0.9, textos=[dict(html='1994', clase='grande', x=70, y=206, tam=250, en=['nave', 3, 0.0], modo='grande')]))
escena('s31', 'ventana', w('Y tú', mas=-0.12), modo='vuelta', clip='vuelve', frente='gancho_frente')

DURACION = w('quedado', fin=True, mas=1.36)
sin_subtitulos(0, w('mientras', mas=-0.14))              # el gancho
sin_subtitulos(w('Y tú', mas=-0.14), DURACION)            # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se aparta en el secreto y cuando la estación se queda sola.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('sigue', mas=0.0), 0.085), (w('arriba', fin=True, mas=0.1), 0.05), (w('cuenta', 2, fin=True, mas=0.0), 0.06), (w('Podía', mas=-0.3), 0.032), (w('quisiera', fin=True, mas=0.0), 0.03), (w('nave', 2, mas=0.0), 0.085),
               (w('quedaba', mas=0.0), 0.085), (w('sola', fin=True, mas=0.05), 0.04), (w('Trescientos', mas=0.0), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, en las pausas de la voz (se ajustan con audio/revisar_mezcla.py). La ventilación de la estación abre y cierra el corto.
sonido('2435', 0.0, vol=0.035, ini=2.0, dur=4.6, fi=0.03, fo=0.6)
sonido('3061', w('país', 1, fin=True, mas=-0.02), vol=0.213, dur=0.6, fo=0.3)                          # el país se apaga
sonido('1341', w('uno', 1, fin=True, mas=-0.05), vol=0.203, dur=3.4, fo=1.2)                           # el despegue
sonido('0631', w('En agosto', mas=-0.3), vol=0.16, ini=12.0, dur=w('Moscú', fin=True, mas=0.5) - w('En agosto', mas=-0.3), fi=0.3, fo=0.3)   # las orugas de los tanques
for n in ('Lituania', 'Estonia', 'Letonia', 'Ucrania', 'Bielorrusia', 'Moldavia'):
    sonido('0321', APAGA[n], vol=0.34, ini=0.2, dur=0.2, fo=0.06)                                     # un interruptor por cada una que se va
sonido('0313', w('él', 1, fin=True, mas=0.02), vol=0.106, dur=0.75, fi=0.03, fo=0.15)                  # la radio
sonido('1023', w('roja', fin=True, mas=-0.02), vol=0.32, dur=0.9, fo=0.5)                             # la bandera
sonido('1501', w('quisiera', fin=True, mas=0.02), vol=0.135, dur=0.6, fo=0.2)                          # la escotilla de la nave
sonido('3061', w('sola', fin=True, mas=-0.04), vol=0.213, dur=0.7, fo=0.3)                             # la estación se apaga
sonido('1023', w('aterriza', fin=True, mas=-0.02), vol=0.291, dur=0.8, fo=0.4)                         # la cápsula toca tierra
sonido('1341', w('subir', fin=True, mas=-0.05), vol=0.164, dur=1.9, fo=0.9)                            # y vuelve a despegar
sonido('2435', w('Y él sigue', mas=-0.2), vol=0.05, ini=2.0, dur=2.0, fi=0.4, fo=0.5)                        # arriba, solo
sonido('2435', w('Y tú', mas=-0.3), vol=0.035, ini=round(2.0 - (DURACION - w('Y tú', mas=-0.3)) + 6.0, 2), dur=DURACION - w('Y tú', mas=-0.3), fi=0.8, fo=0.03)   # y empalma con el principio
