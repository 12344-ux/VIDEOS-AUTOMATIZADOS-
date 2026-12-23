# Corto 47 de supervivencia · Joe Burrus (Fresno, California, 31 de octubre de 1990): el mago que pidió que lo enterraran vivo bajo tierra y cemento.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/47-burrus
# Prueba del arranque «A este hombre…» (el 46, «A esta gente…»). Vertical y en bucle: la tierra de la pala cae a la fosa y abajo está el primer fotograma.
# El hilo: ¿cómo probó la caja? Se abre en el segundo 6 y se contesta en el 77, al 86 %: se subió encima y saltó. Por medio, los tres avisos, numerados.
# La fosa, el patio y los ochenta hombres (video/maqueta/fosa.c, fosa.py) son maquetas en 3D; la tierra que cae en el gancho, comun/tierra.py. Nunca el cuerpo:
# el derrumbe se ve desde arriba y sin nadie dentro. Lo que cuenta una sola fuente, en PUBLICACION.md. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=84)
FICHA = dict(cab='CÓMO PROBÓ LA CAJA', linea='Antes de meterse…', tapada='Saltó encima', tam=170)
TITULO = dict(cifra='<small>A este hombre</small><br>lo enterraron<br>vivo', tam=160, y=150, linea='y lo pidió él', tam_linea=136)
SUELO = 1.0                             # cuándo se hunde el suelo en el plano «cae» (fosa.py)
SALTO = 1.78                            # cuándo cae sobre la tapa en el plano «salta»
CAE = w('se hunde', fin=True, mas=0.36) - SUELO      # el plano empieza para que el golpe caiga en la pausa, ya sin voz


def plano(id, desde, clip, golpe=0, **mas):
    """Un plano de las maquetas en 3D (video/maqueta/maqueta.py), con los puntos a los que se pegan sus rótulos."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    usa = dict(capas=('fondo', 'tierra0', 'cemento0')).get(clip, ())
    escena(id, 'plano', desde, clip=clip, golpe=golpe, puntos={n: p[n] for n in usa}, **mas)


def aviso(n, en):
    return dict(html=f'Aviso {n}', clase='sello', x=76, y=214, tam=170, en=en, modo='sello')


escena('s01', 'gancho', 0, clip='gancho', foto='gancho', conf=dict(TITULO, modo='inicio', camara=[1.05, 0, 0], late=['pidió', 1, -0.05]))
plano('s02', w('Con más', mas=-0.12), 'peso')
escena('s03', 'foto', w('Antes', mas=-0.12), foto='caja',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='¿Aguantaba?', clase='golpe', x=76, y=206, tam=170, en=['aguantaba', 1, -0.05], modo='grande')]))
escena('s04', 'ficha', w('Y casi', mas=-0.12), fondo='caja',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_ya=1.1, escribe=[['casi', 1, 0.0], ['cuenta', 1, 0.1]], barra=['cómo', 1, 0.0], late=['lo', 3, 0.0]))
escena('s05', 'foto', w('California', mas=-0.12), foto='parque',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[
           dict(html='California', clase='golpe', x=76, y=206, tam=200, en=['California', 1, 0.0], modo='grande'),
           dict(html='1990', clase='sello', x=76, y=394, tam=190, en=['mil', 1, 0.0], modo='sello')]))
escena('s06', 'foto', w('Yósef', mas=-0.12), foto='mago',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[dict(QUIEN, html='Joseph Burrus', y=226, en=['Yósef', 1, 0.0]), dict(QUIEN, html='mago, 32 años', y=340, tam=72, en=['mago', 1, 0.0])]))
escena('s07', 'foto', w('Fue adicto', mas=-0.12), foto='adicto', conf=dict(camara=[1.0, 1.05, 0, 0], techo=True, textos=[dict(html='Fue adicto', clase='golpe', x=76, y=206, tam=200, en=['adicto', 1, -0.05], modo='grande')]))
escena('s08', 'foto', w('Y esta noche', mas=-0.12), foto='mago_cerca', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s09', 'foto', w('para ayudar', mas=-0.12), foto='centro',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Para ayudar', clase='golpe', x=76, y=206, tam=190, en=['ayudar', 1, -0.05], modo='grande')]))
escena('s10', 'foto', w('Dice que', mas=-0.12), foto='caja_noche',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='La caja', clase='golpe', x=76, y=206, tam=210, en=['Dice', 1, 0.15], modo='grande'),
           dict(html='es la droga', clase='sello', x=76, y=404, tam=160, en=['caja', 2, 0.05], modo='sello')]))
escena('s11', 'foto', w('Y que salir', mas=-0.12), foto='salir',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[
           dict(html='Salir', clase='golpe', x=76, y=206, tam=220, en=['salir', 2, 0.0], modo='grande'),
           dict(html='es curarse', clase='sello', x=76, y=412, tam=170, en=['curarse', 1, 0.0], modo='sello')]))
escena('s12', 'foto', w('Cree que', mas=-0.12), foto='houdini', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(QUIEN, html='Harry Houdini', y=226, en=['Júdini', 1, 0.0])]))
escena('s13', 'fechas', w('Que también', mas=-0.12), modo='octubre', fondo='')
escena('s14', 'foto', w('El truco', mas=-0.12), foto='tierra',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='Un año antes', clase='golpe', x=76, y=206, tam=170, en=['truco', 1, 0.0], modo='grande'),
           dict(html='con tierra', clase='sello', x=76, y=368, tam=180, en=['tierra', 1, 0.0], modo='sello')]))
escena('s15', 'foto', w('Esta vez', mas=-0.12), foto='camion', clip='camion', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='Cemento', clase='sello', x=76, y=214, tam=230, en=['cemento', 1, 0.0], modo='sello')]))
escena('s16', 'fechas', w('Y hubo', mas=-0.12), modo='avisos', fondo='camion')
escena('s17', 'foto', w('Uno', 2, mas=-0.12), foto='caja_cerca', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[aviso(1, ['Uno', 2, 0.05])]))
escena('s18', 'foto', w('Se le cae', mas=-0.12), foto='grieta', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, temblores=[['cae', 1, 0.0]], textos=[dict(aviso(1, 0.0), modo='aparece')]))
escena('s19', 'foto', w('y él', mas=-0.12), foto='pegamento', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Con pegamento', clase='sello', x=76, y=214, tam=150, en=['pegamento', 1, 0.0], modo='sello')]))
escena('s20', 'foto', w('Dos', 2, mas=-0.12), foto='nina', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[aviso(2, ['Dos', 2, 0.05]), dict(html='8 años', clase='golpe', x=76, y=408, tam=170, en=['ocho', 1, 0.0], modo='grande')]))
escena('s21', 'foto', w('Se va a', mas=-0.12), foto='nina_cerca', conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[dict(html='«Se va a morir»', clase='golpe', x=76, y=206, tam=142, en=0.02, modo='grande')]))
escena('s22', 'foto', w('Lo esposan', mas=-0.12), foto='esposas', conf=dict(camara=[1.0, 1.06, 0, 0], temblores=[['esposan', 1, 0.1]]))
escena('s23', 'foto', w('lo encadenan', mas=-0.12), foto='cadenas', conf=dict(camara=[1.0, 1.06, 0, 0], temblores=[['encadenan', 1, 0.1]]))
plano('s24', w('y lo bajan', mas=-0.12), 'baja')
plano('s25', w('Empiezan', mas=-0.12), 'dentro')
TOC = [f0 + w('golpes', fin=True) for f0 in (0.10, 0.48, 0.86)]          # los tres golpes, en la pausa
escena('s26', 'foto', w('Y se oyen', mas=-0.12), foto='golpes', clip='golpes',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, temblores=[['golpes', 1, d, 'fin'] for d in (0.10, 0.48, 0.86)], textos=[
           dict(html='Toc', clase='golpe', x=76, y=640, tam=205, en=['golpes', 1, 0.10, 'fin'], modo='sello'),
           dict(html='toc', clase='golpe', x=396, y=640, tam=205, en=['golpes', 1, 0.48, 'fin'], modo='sello'),
           dict(html='toc', clase='golpe', x=716, y=640, tam=205, en=['golpes', 1, 0.86, 'fin'], modo='sello')]))
escena('s27', 'foto', w('Tres', 2, mas=-0.12), foto='cadenas_cerca', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, temblores=[['aprieta', 1, 0.05]], textos=[aviso(3, ['Tres', 2, 0.05])]))
escena('s28', 'foto', w('Abren', mas=-0.12), foto='cadena', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s29', 'foto', w('Podía salir', mas=-0.12), foto='salir', conf=dict(camara=[1.05, 1.12, 0, 0], techo=True, textos=[dict(html='Podía salir', clase='golpe', x=76, y=206, tam=190, en=['salir', 3, -0.05], modo='grande')]))
escena('s30', 'foto', w('Podía irse', mas=-0.12), foto='hijos', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='Con sus 2 hijos', clase='golpe', x=76, y=206, tam=136, en=['casa', 1, 0.12], modo='grande')]))
escena('s31', 'foto', w('Pero levanta', mas=-0.12), foto='pulgares', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, temblores=[['levanta', 1, 0.05]]))
plano('s32', w('Y pide', mas=-0.12), 'otra')
plano('s33', w('Un metro', 1, mas=-0.12), 'capas')
escena('s34', 'foto', w('El camión', mas=-0.12), foto='camion_va', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='El camión se va', clase='golpe', x=76, y=206, tam=140, en=['va', 2, -0.1], modo='grande')]))
plano('s35', CAE, 'cae', golpe=SUELO)
escena('s36', 'foto', w('Todos', mas=-0.12), foto='cavan', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Todos a cavar', clase='golpe', x=76, y=206, tam=158, en=['Todos', 1, 0.05], modo='grande')]))
escena('s37', 'foto', w('No llegan', mas=-0.12), foto='silencio', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s38', 'ficha', w('¿Y cómo', mas=-0.12), fondo='caja', conf=dict(FICHA, modo='oculta', en=0.03, fondo_en=0.0, escribe=[-1, -0.5], barra=['probó', 2, 0.0], late=['caja', 6, -0.3]))
plano('s39', w('Se subió', mas=-0.12), 'salta', golpe=SALTO)
plano('s40', w('Probó el', mas=-0.12), 'ochenta')
escena('s41', 'papel', w('Nadie había', mas=-0.12), foto='libreta',
       conf=dict(camara=[1.0, 1.05, 0, 0], tinta='#23222b', giro=-2, renglones=[      # la cuenta que nadie hizo: 6.350 kilos entre los 80 de un hombre
           dict(x=150, y=470, tam=200, palabras=[['6.350', w('Nadie había', mas=0.05)], ['kg', w('Nadie había', mas=0.2)]]),
           dict(x=150, y=660, tam=200, palabras=[['÷', w('había', 2)], ['80', w('había', 2, mas=0.06)], ['kg', w('había', 2, mas=0.15)]]),
           dict(x=150, y=880, tam=172, palabras=[['=', w('cuenta', 2, mas=-0.12)], ['80', w('cuenta', 2)], ['hombres', w('cuenta', 2, mas=0.12)]])]))
escena('s42', 'pala', w('Si fueras', mas=-0.12), foto='pala', detras='gancho_0', gancho=TITULO, x=537, y=1245, sale=[570, 700], muestra=[560, 620], abre=0.66, cabe=3.0)
DURACION = w('enterrar', fin=True, mas=1.75)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Con más', mas=-0.12))                                     # el gancho
sin_subtitulos(w('Fue adicto', mas=-0.12), w('Y esta noche', mas=-0.12))       # fue adicto
sin_subtitulos(w('Y hubo', mas=-0.12), w('Uno', 2, mas=-0.12))                 # tres avisos
sin_subtitulos(w('Se va a', mas=-0.12), w('Lo esposan', mas=-0.12))            # «se va a morir»
sin_subtitulos(w('Se subió', mas=-0.12), w('Probó el', mas=-0.12))             # se subió, y saltó
sin_subtitulos(w('Si fueras', mas=-0.12), DURACION)                            # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se calla casi del todo en los golpes desde dentro y cuando se hunde el suelo.
HUNDE = CAE + SUELO
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('Y se oyen', mas=-0.1), 0.085), (w('Y se oyen', mas=0.4), 0.030), (w('Tres', 2, mas=-0.1), 0.030), (w('Tres', 2, mas=0.5), 0.085),
               (w('Y de golpe', mas=0.0), 0.085), (w('Y de golpe', mas=0.6), 0.030), (w('La caja no', mas=-0.1), 0.030), (w('La caja no', mas=0.6), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (sonidos.py; se ajustan con audio/revisar_mezcla.py).
sonido('palada1', 0.62, vol=0.14, ini=0.0, dur=0.8, fo=0.3)                                 # la primera palada, en el gancho
for i, t in enumerate(TOC):                                                                # los golpes desde dentro, en la pausa
    sonido(f'toc{i + 1}', t, vol=0.375, ini=0.0, dur=0.42, fo=0.1)
sonido('hunde', HUNDE, vol=0.26, ini=0.0, dur=0.72, fo=0.46)                                  # el suelo se hunde
sonido('salto', w('Se subió', mas=-0.12) + SALTO, vol=0.30, ini=0.0, dur=0.7, fo=0.3)         # cae encima de la caja
sonido('palada2', DURACION - 0.20, vol=0.20, ini=0.0, dur=0.20, fo=0.08)                     # la última palada: vuelta al principio
