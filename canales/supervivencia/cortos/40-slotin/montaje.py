# Corto 40 de supervivencia · Louis Slotin y el núcleo del demonio (Los Álamos, 21 de mayo de 1946): se arriesgó sin necesidad y no volvió.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/40-slotin
# De la serie «A este hombre…» (cortos 32 a 40). Vertical y en bucle: la última imagen, con la pregunta («¿héroe o imprudente?»), acaba en el primer encuadre.
# El hilo: ¿qué error cometieron en el hospital? Se abre en el segundo 5 y se contesta en el 76, al 87 %: lo pusieron en el cuarto, y en la cama, de Harry.
# El experimento es una maqueta en 3D a escala (video/maqueta/nucleo.c, nucleo.py): la bola de 8,9 cm, las dos tapas de 22,9 y el destornillador. De los nueve días
# no se enseña ni se cuenta nada: solo que murió. A Slotin y a Harry, nunca de cara. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
GOLPE = dict(cierra=0.38, resbala=1.24)          # cuándo se cierra la tapa en esos planos (nucleo.py)
TITULO = dict(y=196, tam=172, tam_linea=110)     # el del gancho, igual en sus dos planos
CORTE = 1.10                                     # de las manos a la maqueta, con «resbaló»
FICHA = dict(cab='EL ERROR DEL HOSPITAL', linea='Lo pusieron en…', tapada='El cuarto<br>de Harry', tam=176)


def nucleo(id, desde, clip, titulo=0):
    """Un plano de la maqueta en 3D (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'nucleo', desde, clip=clip, golpe=GOLPE.get(clip, 0), puntos={n: p[n] for n in ('bi', 'bd', 'cuna')}, titulo=titulo)


escena('s01', 'gancho', 0, foto='gancho',
       conf=dict(TITULO, modo='inicio', camara=[1.04, 0, 0], cifra='<small>A este hombre</small><br>se le resbaló', linea='un destornillador'))
nucleo('s01b', CORTE, 'cierra', TITULO)
escena('s02', 'calendario', w('Nueve', n=1, mas=-0.12), modo='nueve')
escena('s03', 'ficha', w('Y en el', mas=-0.12), fondo='pasillo',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_en=0.0, escribe=[['hospital', 1, 0.0], ['cometieron', 1, 0.35]], barra=['error', 1, -0.1], late=['escalofríos', 1, 0.0]))
escena('s04', 'foto', w('Nuevo México', mas=-0.12), foto='alamos',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[
           dict(html='Nuevo México', clase='golpe', x=76, y=206, tam=166, en=['Nuevo', 1, -0.05], modo='grande'),
           dict(html='1946', clase='sello', x=76, y=362, tam=210, en=['cuarenta', 1, 0.0], modo='sello')]))
escena('s05', 'foto', w('Luis', mas=-0.12), foto='alamos_cerca',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(QUIEN, html='Louis Slotin', y=226, tam=96, en=['Luis', 1, 0.0]),
           dict(html='35 años', clase='golpe', x=76, y=350, tam=210, en=['treinta', 1, -0.05], modo='grande')]))
escena('s06', 'foto', w('Con sus manos', mas=-0.12), foto='esfera',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[dict(html='Con sus manos', clase='golpe', x=76, y=210, tam=150, en=['manos', 1, -0.05], modo='grande')]))
escena('s07', 'foto', w('de la primera', mas=-0.12), foto='trinity',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, destellos=[0.02], textos=[
           dict(html='La primera', clase='golpe', x=76, y=206, tam=180, en=['primera', 1, -0.05], modo='grande'),
           dict(html='bomba atómica', clase='sello', x=76, y=372, tam=140, en=['bomba', 1, 0.0], modo='sello')]))
nucleo('s08', w('Ahora', mas=-0.12), 'bola')
nucleo('s09', w('Una bola', mas=-0.12), 'naranja')
nucleo('s10', w('Está tibia', mas=-0.12), 'tibia')
escena('s11', 'japon', w('Es la bomba', mas=-0.12), **MAPA)
nucleo('s12', w('Para estudiarla', mas=-0.12), 'tapa')
escena('s13', 'corte', w('Si se', mas=-0.12))
nucleo('s14', w('Hay unas', mas=-0.12), 'cunas')
nucleo('s15', w('y pone', mas=-0.12), 'destor')
escena('s16', 'foto', w('Cuentan', mas=-0.12), foto='fermi',
       conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 20%', techo=True, textos=[
           dict(QUIEN, html='Enrico Fermi', y=196, tam=84, en=['Fermi', 1, -0.05]),
           dict(html='Premio Nobel', clase='golpe', x=76, y=300, tam=136, en=['premio', 1, -0.05], modo='grande')]))
escena('s17', 'foto', w('Así', mas=-0.12), foto='fermi_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 30%', techo=True, textos=[
           dict(html='En un año,', clase='golpe', x=76, y=192, tam=176, en=['un', 4, -0.05], modo='grande'),
           dict(html='muerto', clase='sello', x=76, y=354, tam=184, en=['muerto', 2, 0.0], modo='sello')]))
escena('s18', 'sala', w('Veintiuno de', mas=-0.12), modo='siete')
escena('s19', 'foto', w('Con una', mas=-0.12), foto='manos', conf=dict(camara=[1.0, 1.1, 0, 0]))
nucleo('s20', w('Con la otra', mas=-0.12), 'gira')
nucleo('s21', w('Y se le', mas=-0.12), 'resbala')
escena('s22', 'foto', w('Un destello', mas=-0.12), foto='ventanas',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, destellos=[0.03], textos=[dict(html='Un destello', clase='golpe', x=76, y=210, tam=182, en=['destello', 1, -0.05], modo='grande')]))
escena('s23', 'sala', w('Una ola', mas=-0.12), modo='onda')
nucleo('s24', w('Él tira', mas=-0.12), 'tira')
nucleo('s25', w('Y dice', mas=-0.12), 'quieta')
escena('s26', 'sala', w('Su cuerpo', mas=-0.12), modo='escudo')
escena('s27', 'foto', w('Él ya sabía', mas=-0.12), foto='espera',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Él lo sabía', clase='golpe', x=76, y=210, tam=200, en=['sabía', 1, -0.05], modo='grande')]))
nucleo('s28', w('Nueve meses', mas=-0.12), 'misma')
escena('s29', 'foto', w('a su compañero', mas=-0.12), foto='harry',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(QUIEN, html='Harry Daghlian, 24 años', y=226, tam=84, en=0.02)]))
escena('s30', 'calendario', w('También era martes', mas=-0.12), modo='martes')
PUERTA = '70% 46%'                               # la puerta de la que sale la luz, en la plancha del pasillo
escena('s31', 'foto', w('¿Y el error', mas=-0.12), foto='pasillo',
       conf=dict(camara=[1.0, 1.3, 0, 0], origen=PUERTA, techo=True, textos=[dict(html='¿Y el error?', clase='golpe', x=76, y=210, tam=180, en=['error', 2, -0.05], modo='grande')]))
escena('s32', 'ficha', w('Lo pusieron', mas=-0.12), fondo='pasillo',
       conf=dict(FICHA, modo='revela', en=0.02, quita=['cuarto', 1, 0.05], fondo_ya=1.3, fondo_origen=PUERTA))
escena('s33', 'foto', w('Murió en', mas=-0.12), foto='cama',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='En la misma', clase='golpe', x=76, y=206, tam=180, en=['misma', 2, -0.1], modo='grande'),
           dict(html='cama', clase='sello', x=76, y=372, tam=230, en=['cama', 1, 0.0], modo='sello')]))
escena('s34', 'remoto', w('Desde entonces', mas=-0.12), foto='remoto', clip='tapa', esquinas=[[200, 353], [791, 353], [791, 841], [200, 841]])   # la pantalla del televisor, en px del vídeo
escena('s35', 'foto', w('A cuatrocientos', mas=-0.12), foto='canon',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[dict(html='A 400 <i class="m">m</i>', clase='sello', x=76, y=214, tam=250, en=['cuatrocientos', 1, -0.05], modo='sello')]))
escena('s36', 'gancho', w('¿Fue', mas=-0.12), foto='gancho',
       conf=dict(modo='vuelta', cifra='¿Fue un<br>héroe…', tam=184, y=192, interlinea=0.99, linea='o un imprudente?', tam_linea=116, en_cifra=['héroe', 1, -0.12], en_linea=['imprudente', 1, -0.12]))
DURACION = w('imprudente', fin=True, mas=1.6)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Nueve', n=1, mas=-0.12))                                  # el gancho
sin_subtitulos(w('Y se le', mas=-0.12), w('Un destello', mas=-0.12))           # se le resbala
sin_subtitulos(w('Y dice', mas=-0.12), w('Su cuerpo', mas=-0.12))              # lo que dijo
sin_subtitulos(w('Lo pusieron', mas=-0.12), w('Murió en', mas=-0.12))          # el error
sin_subtitulos(w('¿Fue', mas=-0.12), DURACION)                                 # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se calla casi del todo en el golpe y vuelve con «Desde entonces», tras la cama.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('Y se le', mas=0.0), 0.085), (w('resbala', mas=0.0), 0.025), (w('Un destello', mas=0.2), 0.025), (w('Su cuerpo', mas=0.0), 0.085),
               (w('Lo pusieron', mas=0.0), 0.085), (w('Harry', 2, mas=0.2), 0.03), (w('Desde', mas=-0.2), 0.03), (w('Desde', mas=0.6), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (sonidos.py; se ajustan con audio/revisar_mezcla.py).
sonido('cierre', CORTE + GOLPE['cierra'], vol=0.10, ini=0.0, dur=1.3, fo=0.7)                                    # la tapa se cierra y salta el destello (gancho)
sonido('cierre', w('Y se le', mas=-0.12) + GOLPE['resbala'], vol=0.21, ini=0.0, dur=1.25, fo=0.5)       # …y otra vez, en el silencio
sonido('suelo', w('Él tira', mas=-0.12) + 1.12, vol=0.20, ini=0.0, dur=1.2, fo=0.3)                     # la tapa, contra el suelo
