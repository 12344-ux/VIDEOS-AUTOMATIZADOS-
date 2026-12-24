# Corto 49 de supervivencia · Alcides Moreno (Nueva York, 7 de diciembre de 2007): cayó con su andamio del piso 47 y volvió a hablar el día de Navidad.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/49-moreno
# Tercera pareja del arranque «A este hombre…» / «A esta gente…» (el 48). Vertical y en bucle: por el callejón se mira arriba, y allí sigue él.
# El hilo: ¿qué preguntó al volver a hablar? Se abre en el segundo 7 y se contesta en el 85. La torre, el andamio y la caída son una maqueta en 3D
# (video/maqueta/torre.c, torre.py), y la caída va en tiempo real: los segundos que cuenta la voz son los de verdad. La música está compuesta aquí (musica.py).
# Vive, y su familia también: nunca la cara, ni el cuerpo del hermano, ni la agonía. Lo que cuenta una sola fuente, en PUBLICACION.md. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

FICHA = dict(cab='LO PRIMERO QUE DIJO', linea='Una pregunta:', tapada='¿Y yo qué hice?', tam=142)
TITULO = dict(cifra='<small>A este hombre</small><br>se le cayó<br>el andamio', tam=160, y=136, linea='en el piso 47', tam_linea=128)
CABLE1, CABLE2 = w('Se suelta', 1, mas=-0.36), w('Se suelta', 2, mas=-0.36)   # cuándo salta cada cable: en la pausa, justo antes de que lo diga la voz
SALTA = 0.06                                                                 # y en qué segundo de su plano (torre.py)
CAE = w('Uno') - 1.0                                                         # la caída: «uno» es el primer segundo
SUELO = CAE + 5.94                                                           # el golpe (torre.py)


def plano(id, desde, clip, en=None):
    """Un plano de la maqueta en 3D (video/maqueta/maqueta.py), con los puntos a los que se pegan sus rótulos y los segundos en que pasa cada cosa."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    usa = dict(cables=('izq', 'der'), suelta1=('izq',), suelta2=('der',), arriba=[f'v{i}' for i in range(13)], pisos=('p3i', 'p3d', 'p10i', 'p10d', 'p47i', 'p47d', 'base')).get(clip, ())
    escena(id, 'plano', desde, clip=clip, puntos={n: p[n] for n in usa}, en=en or {})


def golpe(html, en, y=206, tam=180, **mas):
    return dict(dict(html=html, clase='golpe', x=76, y=y, tam=tam, en=en, modo='grande'), **mas)


def sello(html, en, y=214, tam=170, **mas):
    return dict(dict(html=html, clase='sello', x=76, y=y, tam=tam, en=en, modo='sello'), **mas)


def etiqueta(html, en, y, x=80, tam=84, **mas):
    return dict(dict(html=html, clase='etiqueta', x=x, y=y, tam=tam, en=en), **mas)


escena('s01', 'gancho', 0, foto='gancho', conf=dict(TITULO, modo='inicio', camara=[1.07, 0, 0], late=['cuarenta', 1, 0.0]))
escena('s02', 'foto', w('Con él', 1, mas=-0.12), foto='gancho_b', conf=dict(camara=[1.0, 1.10, 0, 0]))
escena('s03', 'foto', w('Y el día', mas=-0.12), clip='navidad', foto='navidad', conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[golpe('Navidad', ['Navidad', 1, 0.0], tam=220)]))
escena('s04', 'ficha', w('Lo primero', mas=-0.12), fondo='navidad',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_ya=1.06, escribe=[['fue', 1, -0.05], ['pregunta', 1, 0.3]], barra=['pregunta', 1, 0.05], late=['pregunta', 1, 0.42]))
escena('s05', 'foto', w('Nueva York', mas=-0.12), foto='ciudad',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[golpe('Nueva York', ['Nueva', 1, 0.0], tam=196), sello('2007', ['dos', 1, 0.0], y=396, tam=190)]))
escena('s06', 'foto', w('Alcides Moreno', mas=-0.12), foto='hermanos',
       conf=dict(camara=[1.0, 1.07, 0, 0], techo=True, textos=[etiqueta('Alcides Moreno', ['Alcides', 1, 0.0], 206), etiqueta('de Ecuador', ['ecuatoriano', 1, 0.0], 318, tam=72), etiqueta('su hermano Edgar', ['hermano', 1, 0.0], 418, tam=72)]))
plano('s07', w('Siete de', mas=-0.12), 'torre', dict(fecha=w('Siete de')))
escena('s08', 'foto', w('Suben a', mas=-0.12), foto='azotea', conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[golpe('0 °C', ['cero', 1, 0.0], tam=250)]))
escena('s09', 'foto', w('con un balde', mas=-0.12), clip='balde', foto='balde', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s10', 'foto', w('El andamio había', mas=-0.12), foto='motor', conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 30%'))
escena('s11', 'papel', w('Les dijeron', mas=-0.12), foto='motor_cerca',
       conf=dict(camara=[1.0, 1.04, 0, 0], tinta='#20283c', giro=-3, renglones=[dict(x=292, y=640, tam=165, palabras=[['arreglado', w('arreglado', mas=-0.04)]])],
                 segun=dict(html='Según la familia', y=296, en=w('Les dijeron', mas=0.05))))
plano('s12', w('Se montan', mas=-0.12), 'montan')
plano('s13', w('Y los cables', mas=-0.12), 'cables', dict(cables=w('cables', 1), mal=w('mal')))
plano('s14', CABLE1 - SALTA, 'suelta1', dict(salta=CABLE1))
plano('s15', w('Y su hermano cae', mas=-0.12), 'cuelga')
plano('s16', CABLE2 - SALTA, 'suelta2', dict(salta=CABLE2))
escena('s17', 'foto', w('Alcides se', mas=-0.12), foto='mandos', conf=dict(camara=[1.0, 1.10, 0, 0]))
plano('s18', w('y baja', mas=-0.12), 'parado', dict(cuenta=w('Cuenta')))
escena('s19', 'caida', CAE, n=[w('Uno'), w('Dos', 2), w('Tres', 1), w('Cuatro', 1), w('Cinco')])
plano('s20', SUELO, 'arriba', dict(metros=w('Ciento')))
escena('s21', 'foto', w('Arriba', mas=-0.12), clip='balde_cerca', foto='balde_cerca', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s22', 'foto', w('Su hermano murió', mas=-0.12), foto='flores', conf=dict(camara=[1.0, 1.05, 0, 0]))
escena('s23', 'foto', w('A él lo', mas=-0.12), clip='hierros', foto='hierros', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s24', 'foto', w('Respira', mas=-0.12), foto='guante', conf=dict(camara=[1.0, 1.10, 0, 0], techo=True, textos=[golpe('Respira', ['Respira', 1, 0.0], tam=230)]))
plano('s25', w('Del tercer', mas=-0.12), 'pisos',
      dict(piso3=w('tercer'), mitad=w('muere'), piso10=w('décimo'), todos=w('casi todos'), aleja=w('Él cayó', mas=-0.25), piso47=w('cuarenta', 3)))
escena('s26', 'foto', w('No se atreven', mas=-0.12), foto='urgencias', conf=dict(camara=[1.0, 1.06, 0, 0]))
escena('s27', 'foto', w('lo operan', mas=-0.12), foto='urgencias_cerca', conf=dict(camara=[1.0, 1.07, 0, 0], techo=True, textos=[golpe('Allí mismo', ['allí', 1, 0.0], tam=190)]))
escena('s28', 'bolsas', w('Con veinticuatro', mas=-0.12), foto='urgencias', en=dict(cuenta=w('veinticuatro'), doble=w('bolsas', mas=-0.16)))
escena('s29', 'foto', w('Casi tres', mas=-0.12), clip='dormido', foto='dormido', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[golpe('18 días', ['tres', 2, 0.0], tam=230)]))
escena('s30', 'foto', w('Y su mujer', mas=-0.12), foto='mano', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s31', 'foto', w('y se la', mas=-0.12), clip='mejilla', foto='mejilla', conf=dict(camara=[1.0, 1.05, 0, 0]))
escena('s32', 'foto', w('Llega la', mas=-0.12), foto='arbolito', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[golpe('25 de<br>diciembre', ['Navidad', 2, 0.0], tam=180)]))
escena('s33', 'foto', w('Él estira', mas=-0.12), foto='enfermera', conf=dict(camara=[1.07, 1.12, 0, 0], origen='0% 55%'))   # sin el borde derecho: ahí asomaba la cabeza de él
escena('s34', 'foto', w('y le acaricia', mas=-0.12), foto='enfermera_cerca', conf=dict(camara=[1.0, 1.06, 0, 0]))
escena('s35', 'foto', w('Y Rosario le', mas=-0.12), foto='rosario',
       conf=dict(camara=[1.28, 1.34, 0, 0], origen='51% 33%', techo=True, textos=[golpe('«Eso no.', ['Eso', 1, 0.0], tam=210), sello('Tu mujer soy yo»', ['Tu', 1, -0.08], y=404, tam=126)]))
escena('s36', 'foto', w('Él se gira', mas=-0.12), foto='gira', conf=dict(camara=[1.0, 1.05, 0, 0]))
PREGUNTA = w('primera vez', fin=True, mas=0.36)                               # se destapa y golpea en la pausa; luego lo dice la voz
escena('s37', 'ficha', w('Y habla', mas=-0.12), fondo='gira', conf=dict(FICHA, modo='revela', en=0.03, fondo_ya=1.05, quita=round(PREGUNTA - w('Y habla', mas=-0.12), 3)))
escena('s38', 'foto', w('Volvió a caminar', mas=-0.12), foto='camina_cerca', conf=dict(camara=[1.0, 1.06, 0, 0]))
escena('s39', 'foto', w('Y tuvo', mas=-0.12), foto='camina', conf=dict(camara=[1.0, 1.10, 0, 0], techo=True, textos=[golpe('«Por él será<br>que sigo vivo»', round(w('Por él') - w('Y tuvo', mas=-0.12), 3), tam=160)]))
escena('s40', 'foto', w('¿Tú qué', mas=-0.12), foto='cielo',
       conf=dict(camara=[1.0, 1.10, 0, 0], origen='55% 8%', techo=True, textos=[golpe('¿Suerte…', ['Suerte', 1, -0.05], tam=220), sello('o milagro?', ['milagro', 1, -0.05], y=412, tam=190)]))
DURACION = w('milagro', fin=True, mas=1.75)
escena('s41', 'gancho', DURACION - 0.5, foto='gancho', conf=dict(TITULO, modo='vuelta', en_cifra=0.08, en_linea=0.14))

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Con él', 1, mas=-0.12))                                   # el gancho
sin_subtitulos(w('Cuenta', mas=-0.12), w('Ciento', mas=-0.12))                 # la caída
sin_subtitulos(w('Respira', mas=-0.12), w('Y quiere', mas=-0.12))
sin_subtitulos(w('Del tercer', mas=-0.12), w('No se atreven', mas=-0.12))      # los pisos
sin_subtitulos(w('Eso no', mas=-0.05), w('Él se gira', mas=-0.12))             # lo que dice Rosario
sin_subtitulos(w('Por él', mas=-0.12), w('dice', 2, mas=-0.03))
sin_subtitulos(w('¿Suerte', mas=-0.12), DURACION)                              # la pregunta

# --- Música (musica.py): 16–20 LU bajo la voz; en el respiro de «Llega la Navidad» sube a primer plano. Los silencios de los golpes ya van en la pieza.
CAJA, HABLA = w('Navidad', 2, fin=True), w('Él estira')
musica('lecho', 0, DURACION, vol=0.078, fi=0.02, fo=0.1,
       puntos=[(CAE, 0.078), (SUELO - 0.6, 0.14), (SUELO, 0.14), (SUELO + 0.8, 0.078), (CAJA, 0.078), (CAJA + 0.10, 0.28), (HABLA - 0.25, 0.28), (HABLA + 0.05, 0.06), (HABLA + 2.6, 0.06), (HABLA + 3.2, 0.078),
               (w('Por él') - 0.4, 0.078), (w('Por él'), 0.062), (DURACION - 1.5, 0.062), (DURACION - 1.2, 0.16), (DURACION - 0.4, 0.16), (DURACION - 0.1, 0.078)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (sonidos.py; se ajustan con audio/revisar_mezcla.py).
sonido('cable1', CABLE1, vol=0.33, ini=0.0, dur=0.6, fo=0.3)                   # los dos cables, en su pausa
sonido('cable2', CABLE2, vol=0.29, ini=0.0, dur=0.6, fo=0.3)
sonido('viento', CAE, vol=0.125, ini=0.0, dur=5.94, fo=0.02)                    # la caída
sonido('choque', SUELO, vol=0.25, ini=0.0, dur=1.3, fo=0.5)                    # y el suelo
sonido('pregunta', PREGUNTA, vol=0.24, ini=0.0, dur=0.7, fo=0.4)               # lo que preguntó
