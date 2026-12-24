# Corto 48 de supervivencia · La tregua de Navidad (Flandes, del 24 al 26 de diciembre de 1914): los mandaron a matarse y salieron a darse la mano.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/48-tregua
# Tercera pareja del arranque «A esta gente…» / «A este hombre…» (el 49). Vertical y en bucle: por la escalera de la trinchera se sale al primer fotograma.
# El hilo: ¿a qué soldado le dio vergüenza la tregua? Se abre en el segundo 5 y se contesta en el 88. La tierra de nadie es una maqueta en 3D
# (video/maqueta/trinchera.c, trinchera.py) y la música está compuesta aquí (musica.py): «Noche de paz», y «Adeste fideles» cuando la cantan los dos.
# Del cabo, nunca la cara. Lo que cuenta una sola fuente, en PUBLICACION.md. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

FICHA = dict(cab='EL QUE SINTIÓ VERGÜENZA', linea='Se llamaba…', tapada='Adolf Hitler', tam=168)
TITULO = dict(cifra='<small>A esta gente</small><br>la mandaron<br>a matarse', tam=160, y=136, linea='Y en Nochebuena…', tam_linea=118)
TIROS = [w('aire', fin=True, mas=d) for d in (0.22, 0.70, 1.18)]            # los tres del capitán inglés, en la pausa
TIC = 4.50                                                                  # cuándo dispara el alemán en el plano «capitanes» (trinchera.py): el segundo, medio segundo después


def plano(id, desde, clip, **mas):
    """Un plano de la maqueta en 3D (video/maqueta/maqueta.py), con los puntos a los que se pegan sus rótulos."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    usa = dict(metros=('ingles', 'aleman'), mitad=('ingles', 'aleman', 'medio')).get(clip, ())
    escena(id, 'plano', desde, clip=clip, puntos={n: p[n] for n in usa}, **mas)


def golpe(html, en, y=206, tam=170, **mas):
    return dict(dict(html=html, clase='golpe', x=76, y=y, tam=tam, en=en, modo='grande'), **mas)


def sello(html, en, y=214, tam=170, **mas):
    return dict(dict(html=html, clase='sello', x=76, y=y, tam=tam, en=en, modo='sello'), **mas)


escena('s01', 'gancho', 0, foto='gancho', conf=dict(TITULO, modo='inicio', camara=[1.06, 0, 0], late=['Nochebuena', 1, 0.0]))
escena('s02', 'foto', w('salieron', mas=-0.12), foto='mano', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s03', 'foto', w('Pero', mas=-0.12), foto='cabo', conf=dict(camara=[1.0, 1.05, 0, 0]))
escena('s04', 'ficha', w('aquello', mas=-0.12), fondo='cabo',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_ya=1.05, escribe=[['Y', 2, -0.1], ['nombre', 1, 0.2]], barra=['nombre', 1, 0.2], late=['conoces', 1, 0.0]))
escena('s05', 'foto', w('Flandes', mas=-0.12), foto='barro',
       conf=dict(camara=[1.0, 1.10, 0, 0], techo=True, textos=[golpe('Flandes', ['Flandes', 1, 0.0], tam=210), sello('1914', ['mil', 1, 0.0], y=404, tam=190)]))
escena('s06', 'foto', w('Llevan', mas=-0.12), foto='barro_cerca', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[golpe('5 meses<br>de guerra', ['cinco', 1, 0.0], tam=180)]))
plano('s07', w('Ingleses', 1, mas=-0.12), 'metros')
escena('s08', 'foto', w('La noche', mas=-0.12), foto='alambre',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[golpe('24 de<br>diciembre', ['veinticuatro', 1, -0.1], tam=180)]))
plano('s09', w('Y en el lado', mas=-0.12), 'luces')
escena('s10', 'foto', w('Son', mas=-0.12), foto='arbol', conf=dict(camara=[1.0, 1.10, 0, 0]))
CANTAN = 24.96                                                              # musica.py: la primera nota
escena('s11', 'cantan', w('Y empiezan', mas=-0.12), foto='cantan',
       tam=300, notas=[CANTAN, CANTAN + 0.9, CANTAN + 1.2, CANTAN + 1.8])                # sol, la, sol, mi
escena('s12', 'foto', w('Los ingleses', mas=-0.12), foto='ingleses', conf=dict(camara=[1.0, 1.05, 0, 0]))
plano('s13', w('Y acaban', mas=-0.12), 'lados')
plano('s14', w('Un alemán', 1, mas=-0.12), 'mitad')
escena('s15', 'foto', w('Y un hombre', mas=-0.12), foto='sale',
       conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[golpe('Sin fusil', ['sin', 1, 0.0], tam=200)]))
escena('s16', 'foto', w('Nadie', 1, mas=-0.12), foto='sale_cerca', conf=dict(camara=[1.0, 1.04, 0, 0]))
plano('s17', w('Sale otro', mas=-0.12), 'salen')
escena('s18', 'foto', w('Se dan', mas=-0.12), foto='saludo', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s19', 'foto', w('Cambian', mas=-0.12), foto='cosas', conf=dict(camara=[1.10, 1.13, 50, 0], textos=[
    dict(html=p, clase='etiqueta', x=48, y=y, tam=60, en=[p, 1, 0.0]) for p, y in (('tabaco', 200), ('botones', 532), ('chocolate', 764))]))
escena('s20', 'foto', w('Entierran', mas=-0.12), foto='cruces', conf=dict(camara=[1.0, 1.06, 0, 0]))
escena('s21', 'foto', w('Un alemán le', mas=-0.12), foto='barbero', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s22', 'foto', w('Antes', mas=-0.12), foto='barberia',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[golpe('Antes de<br>la guerra', ['Antes', 1, 0.0], y=170, tam=150)]))
escena('s23', 'balon', w('Y cuentan', mas=-0.12), foto='balon')
escena('s24', 'foto', w('El veintiséis', mas=-0.12), foto='capitan',
       conf=dict(camara=[1.0, 1.05, 0, 0], techo=True, textos=[golpe('26 de diciembre', ['veintiséis', 1, -0.1], y=150, tam=148)]))
escena('s25', 'tiros', w('dispara tres', mas=-0.12), foto='capitan_cerca', tiros=TIROS, boca=[530, 470])
escena('s26', 'papel', w('Y levanta', mas=-0.12), foto='bandera',
       conf=dict(suave=True, camara=[1.0, 1.05, 0, 0], tinta='#1d2230', giro=-2, renglones=[
           dict(x=275, y=470, tam=190, palabras=[['MERRY', w('Feliz', mas=-0.02)]]), dict(x=196, y=680, tam=146, palabras=[['CHRISTMAS', w('Navidad', 2, mas=-0.04)]])]))
escena('s27', 'papel', w('El capitán alemán', mas=-0.12), foto='gracias',
       conf=dict(suave=True, camara=[1.0, 1.05, 0, 0], tinta='#1d2230', giro=2, renglones=[
           dict(x=250, y=470, tam=200, palabras=[['THANK', w('Gracias', mas=-0.04)]]), dict(x=330, y=690, tam=200, palabras=[['YOU', w('Gracias', mas=0.12)]])]))
CAP = w('Se saludan', mas=-0.12)
plano('s28', CAP, 'capitanes')
escena('s29', 'foto', w('La guerra había', mas=-0.12), foto='arbol_caido', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s30', 'foto', w('Los jefes', mas=-0.12), foto='orden_cerca',
       conf=dict(camara=[1.0, 1.05, 0, 0], suave=True, textos=[
           dict(html='Orden a las tropas', clase='diario', x=110, y=330, tam=70, en=-1, modo='escribe', color='#2a2118'),
           sello('Prohibido', ['prohibieron', 1, -0.05], y=560, tam=200, giro=-7)]))
CANON = w('cañones', fin=True, mas=0.08)                                    # la descarga, con su golpe
escena('s31', 'foto', w('Y la Navidad', mas=-0.12), foto='canones_antes',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[golpe('Navidad<br>de 1915', ['Navidad', 3, 0.0], tam=180)]))
escena('s31b', 'foto', CANON, foto='canones', conf=dict(camara=[1.14, 1.17, 0, 0], temblores=[0.02], filtros=[[0.0, 0.05, 'brightness(1.6)'], [0.09, 0.35, 'brightness(1)']]))
plano('s32', w('para que', mas=-0.12), 'oscuro')
escena('s33', 'ficha', w('¿Y a quién', mas=-0.12), fondo='cabo', conf=dict(FICHA, modo='oculta', en=0.03, fondo_en=0.0, escribe=[-1, -0.5], barra=['quién', 1, 0.0], late=['dio', 2, 0.0]))
escena('s34', 'foto', w('A un cabo', mas=-0.12), foto='cabo_solo',
       conf=dict(camara=[1.0, 1.05, 0, 0], techo=True, textos=[dict(html='un cabo alemán', clase='etiqueta', x=80, y=226, tam=84, en=['cabo', 1, 0.0]), dict(html='25 años', clase='etiqueta', x=80, y=340, tam=84, en=['veinticinco', 1, 0.0])]))
escena('s35', 'foto', w('¿Es que', mas=-0.12), foto='cabo_cerca',
       conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[golpe('«¿Es que no<br>les queda<br>honor?»', 0.02, tam=165)]))
NOMBRE = w('llamaba', fin=True, mas=0.36)
escena('s36', 'ficha', w('Se llamaba', mas=-0.12), fondo='cabo', conf=dict(FICHA, modo='revela', en=0.03, fondo_en=0.0, fondo_zoom=1.12, quita=round(NOMBRE - w('Se llamaba', mas=-0.12), 3)))
escena('s37', 'foto', w('¿Tú habrías', mas=-0.12), foto='fusil',
       conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[golpe('¿Tú habrías<br>salido', ['habrías', 1, -0.06], y=150, tam=176), sello('sin el fusil?', ['sin', 2, 0.0], y=492, tam=166)]))
DURACION = w('fusil', 2, fin=True, mas=1.75)
escena('s38', 'gancho', DURACION - 0.5, foto='gancho', conf=dict(TITULO, modo='vuelta', en_cifra=0.08, en_linea=0.14))

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('salieron', mas=-0.12))                                    # el gancho
sin_subtitulos(w('Llevan', mas=-0.12), w('Ingleses', 1, mas=-0.12))               # cinco meses de guerra
sin_subtitulos(w('Noche de paz', mas=-0.12), w('Los ingleses', mas=-0.12))     # «Stille Nacht»
sin_subtitulos(w('Antes', mas=-0.12), w('era su', mas=-0.12))                  # antes de la guerra
sin_subtitulos(w('¿Es que', mas=-0.12), w('cuentan', 2, mas=-0.05))            # la frase del cabo
sin_subtitulos(w('¿Tú habrías', mas=-0.12), DURACION)                          # la pregunta

# --- Música (musica.py): 16–20 LU bajo la voz; en las pausas de la canción sube a primer plano. Los silencios de los disparos ya van en la pieza.
PAZ, FIN_PAZ = w('paz', fin=True), w('Los ingleses')
musica('lecho', 0, DURACION, vol=0.085, fi=0.02, fo=0.1,
       puntos=[(PAZ, 0.085), (PAZ + 0.15, 0.30), (FIN_PAZ - 0.25, 0.30), (FIN_PAZ + 0.05, 0.10), (w('canción', fin=True), 0.10), (w('canción', fin=True, mas=0.12), 0.20),
               (w('Un alemán', 1, mas=-0.15), 0.20), (w('Un alemán', 1, mas=0.05), 0.085), (DURACION - 1.5, 0.085), (DURACION - 1.2, 0.16), (DURACION - 0.4, 0.16), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (sonidos.py; se ajustan con audio/revisar_mezcla.py).
for i, t in enumerate(TIROS):                                                  # los tres disparos al aire, en la pausa
    sonido(f'tiro{i + 1}', t, vol=0.42, ini=0.0, dur=1.0, fo=0.4)
for i in range(2):                                                             # los dos del alemán: más lejos
    sonido(f'lejos{i + 1}', CAP + TIC + 0.5 * i, vol=0.34, ini=0.0, dur=1.1, fo=0.4)
sonido('canon', CANON, vol=0.34, ini=0.0, dur=1.2, fo=0.5)                     # los cañones de 1915
sonido('nombre', NOMBRE, vol=0.24, ini=0.0, dur=0.7, fo=0.5)                    # el nombre: se destapa en la pausa, y luego lo dice la voz
