# Corto 46 de supervivencia · El lago Peigneur (Luisiana, 20 de noviembre de 1980): el lago que se coló por un agujero, contado desde abajo, por los mineros.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/46-peigneur
# Prueba del arranque «A esta gente…» (el 47, «A este hombre…»). Vertical y en bucle: al final, el techo de la mina revienta y detrás está el primer fotograma.
# El hilo: ¿de qué tamaño era el agujero? Se abre en el segundo 8 y se contesta en el 78, al 87 %: como una pizza. Y otro por medio: ¿y la gente de la mina?
# El lago (video/maqueta/lago.c, lago.py) y la mina en corte (mina.c, mina.py) son maquetas en 3D a escala; el agua de las planchas se mueve
# (comun/corriente.py). Nadie murió: se dice que salieron todos. Las cifras que las fuentes dan distintas, en PUBLICACION.md. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=84)
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
FICHA = dict(cab='EL AGUJERO QUE VACIÓ EL LAGO', linea='Medía…', tapada='36 cm', tam=250)
TITULO = dict(cifra='<small>A esta gente</small><br>se le vació', tam=196, y=560, linea='un lago encima', tam_linea=138, sombra=0.62)
APAGA = [0.86, 1.30, 1.74]              # los tres apagones del plano «luces» (mina.py)
CAE = 3.45                              # cuándo desaparece la torre en el plano «hunde» (lago.py)


def plano(id, desde, clip, **mas):
    """Un plano de las maquetas en 3D (video/maqueta/maqueta.py), con los puntos a los que se pegan sus rótulos."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    usa = dict(sube=('m100', 'm200', 'm300', 'lago'), escala=('lago', 'suelo'), siete=[f'h{i}' for i in range(1, 8)], broca=('broca',), hunde=('pie', 'cima')).get(clip, ())
    escena(id, 'plano', desde, clip=clip, apaga=APAGA, puntos={n: p[n] for n in usa}, **mas)


escena('s01', 'gancho', 0, clip='gancho', foto='gancho', conf=dict(TITULO, modo='inicio', camara=[1.05, 0, 0], late=['lago', 1, -0.05]))
plano('s02', w('Unas', mas=-0.12), 'sube')
escena('s03', 'foto', w('El lago se', mas=-0.12), clip='agujero', foto='agujero',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='Se coló', clase='golpe', x=76, y=206, tam=200, en=['coló', 1, -0.05], modo='grande'),
           dict(html='por un agujero', clase='sello', x=76, y=394, tam=142, en=['agujero', 1, -0.42], modo='sello')]))
escena('s04', 'ficha', w('Y casi', mas=-0.12), fondo='agujero',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_ya=1.1, escribe=[['casi', 1, 0.0], ['nadie', 1, 0.2]], barra=['acierta', 1, 0.0], late=['tamaño', 1, 0.0]))
escena('s05', 'canal', w('Luisiana', mas=-0.12), modo='llega', **MAPA)
escena('s06', 'foto', w('Un lago', 2, mas=-0.12), foto='lago',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='3 <i class="m">m</i>', clase='grande', x=76, y=206, tam=330, en=['tres', 1, -0.05], modo='grande'),
           dict(html='de hondo', clase='sello', x=76, y=486, tam=160, en=['hondo', 1, 0.0], modo='sello')]))
plano('s07', w('Debajo', n=1, mas=-0.12), 'escala')
plano('s08', w('Y en medio', mas=-0.12), 'siete')
plano('s09', w('La broca', mas=-0.12), 'broca')
plano('s10', w('Y la torre', mas=-0.12), 'ladea')
escena('s11', 'foto', w('Huyen', mas=-0.12), foto='orilla',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='Los siete,<br>a salvo', clase='golpe', x=76, y=206, tam=136, en=['orilla', 1, 0.0], modo='grande')]))
plano('s12', w('Una torre', mas=-0.12), 'hunde')
escena('s13', 'foto', w('Abajo', mas=-0.12), clip='barro', foto='barro',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='Abajo', clase='golpe', x=76, y=206, tam=220, en=['Abajo', 1, 0.0], modo='grande'),
           dict(html='un río de barro', clase='sello', x=76, y=412, tam=134, en=['río', 1, -0.45], modo='sello')]))
escena('s14', 'foto', w('El electricista', mas=-0.12), foto='interruptor',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, temblores=[['apaga', 1, 0.05]], filtros=[[['apaga', 1, 0.05], 0.06, 'brightness(0.3) saturate(1) contrast(1)'], [['enciende', 1, 0.05], 0.08, 'brightness(1) saturate(1) contrast(1)']],
                 textos=[dict(QUIEN, html='Junius Gaddison', y=226, en=['electricista', 1, 0.0]), dict(QUIEN, html='el electricista', y=340, tam=64, en=['electricista', 1, 0.2])]))
plano('s15', w('Tres veces', mas=-0.12), 'luces')
escena('s16', 'foto', w('Algunos', mas=-0.12), foto='reunion',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='¿Una reunión?', clase='golpe', x=76, y=206, tam=166, en=['reunión', 1, -0.05], modo='grande')]))
plano('s17', w('Pero en', mas=-0.12), 'hondo')
escena('s18', 'foto', w('Un capataz', mas=-0.12), foto='capataz',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[dict(QUIEN, html='Randy LaSalle', y=226, en=['capataz', 1, 0.0]), dict(QUIEN, html='capataz', y=340, tam=64, en=['capataz', 1, 0.2])]))
plano('s19', w('se mete', mas=-0.12), 'busca')
escena('s20', 'foto', w('Solo hay', mas=-0.12), foto='ascensor',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='Uno solo', clase='golpe', x=76, y=206, tam=210, en=['Solo', 1, 0.0], modo='grande'),
           dict(html='ascensor', clase='sello', x=76, y=402, tam=170, en=['ascensor', 1, 0.0], modo='sello')]))
plano('s21', w('Arriba', mas=-0.12), 'remolino')
escena('s22', 'foto', w('camiones', mas=-0.12), foto='arboles',
       conf=dict(camara=[1.0, 1.12, 0, 0], temblores=[['camiones', 1, 0.0], ['árboles', 1, 0.0]]))      # sin rótulo: taparía los camiones
plano('s23', w('En tres', 2, mas=-0.12), 'vacia')
escena('s24', 'foto', w('no queda', mas=-0.12), foto='vacio',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='No queda lago', clase='sello', x=76, y=214, tam=150, en=['queda', 1, -0.2], modo='sello')]))
escena('s25', 'canal', w('El canal', mas=-0.12), modo='reves', **MAPA)
escena('s26', 'foto', w('Y el mar', mas=-0.12), clip='cascada', foto='cascada',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='50 <i class="m">m</i>', clase='grande', x=76, y=206, tam=330, en=['cincuenta', 2, -0.05], modo='grande'),
           dict(html='de caída', clase='sello', x=76, y=486, tam=160, en=['metros', 5, 0.0], modo='sello')]))
plano('s27', w('Dos días', mas=-0.12), 'corchos')
escena('s28', 'foto', w('¿Y la gente', mas=-0.12), foto='jaula',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='¿Y la gente?', clase='golpe', x=76, y=206, tam=186, en=['gente', 3, -0.05], modo='grande')]))
escena('s29', 'foto', w('Salieron', mas=-0.12), foto='todos',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='Salieron', clase='golpe', x=76, y=206, tam=220, en=['Salieron', 1, -0.05], modo='grande'),
           dict(html='todos', clase='sello', x=76, y=412, tam=250, en=['todos', 1, 0.0], modo='sello')]))
escena('s30', 'ficha', w('¿Y el agujero', mas=-0.12), fondo='agujero',
       conf=dict(FICHA, modo='revela', en=0.03, fondo_en=0.0, quita=['treinta', 1, 0.0]))
escena('s31', 'medida', w('Como una', mas=-0.12), foto='pizza', y=975, x0=74, x1=1021)
escena('s32', 'foto', w('¿De quién', mas=-0.12), foto='mapas',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[
           dict(html='¿La culpa?', clase='golpe', x=76, y=206, tam=200, en=['culpa', 1, -0.05], modo='grande'),
           dict(html='sin pruebas', clase='sello', x=76, y=394, tam=170, en=['probar', 1, 0.0], modo='sello')]))
escena('s33', 'foto', w('La prueba', mas=-0.12), foto='papeles',
       conf=dict(camara=[1.0, 1.2, 0, 0], techo=True, textos=[
           dict(html='La prueba…', clase='golpe', x=76, y=206, tam=186, en=['prueba', 1, -0.05], modo='grande'),
           dict(html='se la tragó', clase='sello', x=76, y=382, tam=170, en=['tragó', 1, 0.0], modo='sello')]))
escena('s34', 'techo', w('Y tú', mas=-0.12), foto='techo', detras='gancho_0', gancho=TITULO, zoom=1.43, x=557, y=1082, abre=0.62)
DURACION = w('un lago', 3, fin=True, mas=1.75)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Unas', mas=-0.12))                                       # el gancho
sin_subtitulos(w('Luisiana', mas=-0.12), w('Un lago', 2, mas=-0.12))            # Luisiana, 1980
sin_subtitulos(w('desaparece', mas=-0.12), w('Abajo', mas=-0.12))             # desaparece en 3 metros
sin_subtitulos(w('Tres veces', mas=-0.12), w('Es la señal', mas=-0.12))       # 1, 2, 3
sin_subtitulos(w('En tres', 2, mas=-0.12), w('El canal', mas=-0.12))             # 3 horas, no queda lago
sin_subtitulos(w('Salieron', mas=-0.12), w('¿Y el agujero', mas=-0.12))       # salieron todos
sin_subtitulos(w('Como una', mas=-0.12), w('¿De quién', mas=-0.12))           # una pizza
sin_subtitulos(w('Y tú', mas=-0.12), DURACION)                                # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se calla casi del todo en los tres apagones.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('Tres veces', mas=-0.2), 0.085), (w('Tres veces', fin=True), 0.030), (w('Es la señal', mas=-0.1), 0.030), (w('Es la señal', mas=0.6), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (sonidos.py; se ajustan con audio/revisar_mezcla.py).
sonido('columna', 0.0, vol=0.10, ini=0.0, dur=2.4, fo=1.2)                                  # el agua que rompe el techo (gancho)
sonido('hunde', w('Una torre', mas=-0.12) + CAE, vol=0.13, ini=0.0, dur=1.6, fo=0.8)          # la torre desaparece
for i, t in enumerate(APAGA):                                                              # los tres apagones, en la pausa
    sonido(f'apagon{i + 1}', w('Tres veces', mas=-0.12) + t, vol=(0.26, 0.27, 0.185)[i], ini=0.0, dur=(0.42, 0.42, 0.28)[i], fo=(0.2, 0.2, 0.14)[i])   # el tercero, corto: la voz entra 0,3 s después
sonido('revienta', DURACION - 0.62, vol=0.26, ini=0.0, dur=0.62, fo=0.05)                    # el techo revienta: vuelta al principio
