# Corto 28 de supervivencia · Alex Honnold, El Capitán sin cuerda (Yosemite, 3 de junio de 2017): se arriesgó sin necesidad y volvió.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/28-honnold
# Vertical y en bucle: la cámara vuelve de la pared entera hasta su espalda con la pregunta, «Si fuera tu hijo, ¿qué le dirías?», y acaba en
# el encuadre del primer fotograma (900 METROS · SIN CUERDA). El hilo es una pregunta: ¿dónde está el miedo? No sale en el escáner (segundo 5),
# le hace bajarse de la pared (31) y quien de verdad lo pasaba era su madre (61, al 76 %).
# El Capitán es el de verdad, en 3D: el relieve del USGS (capitan.py, maqueta.sh, recursos/capitan.json); la piel de la roca y la ruta son
# aproximadas. Los cerebros son un esquema. Honnold, su madre y sus amigos son personas reales: nunca de cara; de sus hijas, ni el nombre. Otros
# escaladores que subían sin cuerda murieron: se dice una vez, sin nombres ni imágenes, y nada se cuenta como algo que imitar.
# Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80)


def pared(id, desde, clip, *puntos):
    """Un plano de El Capitán en 3D, con dónde cae cada punto en cada cuadro (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'capitan', desde, clip=clip, puntos={n: p[n] for n in puntos})


RUTA = [f'r{i:02d}' for i in range(17)]

pared('s01', 0, 'gancho', 'dificil')
escena('s02', 'cerebro', w('Le buscaron', mas=-0.12), modo='busca')
escena('s03', 'foto', w('Álex', mas=-0.12), foto='camioneta',
       conf=dict(camara=[1.0, 1.12, 0, -30], techo=True, textos=[
           dict(QUIEN, html='Alex Honnold', y=230, tam=80, en=['Álex', 1, -0.05]),
           dict(QUIEN, html='30 años', y=340, tam=68, en=['treinta', 1, -0.05])]))
escena('s03b', 'foto', w('y vive', mas=-0.12), foto='camioneta_cerca', conf=dict(camara=[1.0, 1.06, 0, 20]))
escena('s04', 'foto', w('En un escáner', mas=-0.12), foto='escaner',
       conf=dict(camara=[1.0, 1.14, 0, 40], techo=True, fogonazos=[[['doscientas', 1, 0.0], 540, 640], [['fotos', 1, 0.0], 540, 640], [['terribles', 1, 0.0], 540, 640]], textos=[
           dict(html='MAR 2016', clase='diario', x=80, y=226, tam=84, en=['En', 3, -0.05], modo='escribe', duracion=0.5),
           dict(html='200 fotos terribles', clase='sello', x=80, y=340, tam=104, en=['doscientas', 1, -0.05], modo='sello')]))
escena('s05', 'cerebro', w('A otro', mas=-0.12), modo='compara')
escena('s06', 'foto', w('Pero el miedo', mas=-0.12), foto='bosque_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='Sí estaba', clase='golpe', x=76, y=214, tam=210, en=['estaba', 1, -0.05], modo='grande')]))
pared('s07', w('Noviembre', mas=-0.12), 'torres', 'lampara', 't0', 't1', 't2', 't3')
pared('s08', w('A la altura', mas=-0.12), 'noche', 'lampara', 'pie')
escena('s09', 'foto', w('se agarra', mas=-0.12), foto='clavo', conf=dict(camara=[1.0, 1.12, -20, 30], origen='70% 34%'))
pared('s10', w('y se baja', mas=-0.12), 'baja')
escena('s11', 'foto', w('Y qué hace', mas=-0.12), foto='ensayo',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(html='Ensayar', clase='sello', x=80, y=226, tam=190, en=['Ensayar', 1, -0.12], modo='sello')]))
escena('s12', 'memoria', w('hasta saberse', mas=-0.12))
pared('s13', w('El paso más', mas=-0.12), 'altura', 'cuerpo', 'dificil', 'h1', 'h2', 'h3', 'h4', 'h5')
escena('s14', 'foto', w('El agarre', mas=-0.12), foto='agarre',
       conf=dict(camara=[1.0, 1.1, 0, 20], origen='0% 43%', textos=[      # la medida, junto al canto de la roca
           dict(html='<div style="width:190px;height:38px;border:solid #ff5e1a;border-width:7px 0;background:rgba(255,94,26,.3)"></div>', clase='golpe', x=0, y=806, tam=10, en=['mide', 1, 0.0], modo='aparece'),
           dict(html='3 <i class="m">mm</i>', clase='sello', x=40, y=890, tam=210, en=['tres', 2, -0.05], modo='sello')]))
escena('s15', 'foto', w('Tres de junio', mas=-0.12), foto='amanecer',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='3 JUN 2017', clase='diario', x=80, y=226, tam=110, en=['Tres', 3, -0.05], modo='escribe', duracion=0.7)]))
pared('s16', w('cinco y media', mas=-0.12), 'sube', *RUTA)
escena('s17', 'foto', w('Sus amigos', mas=-0.12), foto='camaras', conf=dict(camara=[1.0, 1.1, 0, 20]))
escena('s18', 'foto', w('En el paso', mas=-0.12), foto='no_mira', conf=dict(camara=[1.0, 1.1, 0, 20]))
escena('s18b', 'foto', w('No puede mirar', mas=-0.12), foto='no_mira_cerca', conf=dict(camara=[1.0, 1.06, 0, 10]))
escena('s19', 'foto', w('Pasa', mas=-0.94), foto='crux',      # un segundo entero sin voz ni música, con su corazón
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='Pasa', clase='sello', x=80, y=226, tam=220, en=['Pasa', 1, -0.12], modo='sello')]))
pared('s20', w('A las nueve', mas=-0.12), 'cima', *RUTA)
escena('s21', 'foto', w('Nadie', mas=-0.12), foto='cumbre',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[
           dict(html='El primero', clase='golpe', x=76, y=214, tam=200, en=['había', 1, -0.05], modo='grande')]))
escena('s22', 'ficha', w('Sabes', mas=-0.12), fondo='mirador',
       conf=dict(cab='EL CAPITÁN', linea='¿Quién pasaba miedo?', tapada='Su madre', tam=200, modo='revela', en=0.03, fondo_en=['Su', 1, 0.0], quita=['madre', 1, -0.12]))
escena('s23', 'foto', w('Le aterraban', mas=-0.12), foto='mirador',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='Por ella…', clase='golpe', x=76, y=214, tam=170, en=['ella', 1, -0.3], modo='grande'),
           dict(html='<b>y por él</b>', clase='golpe', x=76, y=372, tam=170, en=['por', 2, -0.3], modo='grande')]))
escena('s24', 'foto', w('sesenta años', mas=-0.1), foto='rocodromo_cerca',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='60', clase='golpe', x=70, y=204, tam=270, en=['sesenta', 2, -0.05], modo='grande'),
           dict(html='años', clase='golpe', x=74, y=462, tam=130, en=['sesenta', 2, 0.1], modo='grande')]))
escena('s25', 'foto', w('A los sesenta y seis', mas=-0.12), foto='juntos',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='66', clase='golpe', x=70, y=204, tam=270, en=['sesenta', 3, -0.05], modo='grande'),      # en el mismo sitio que el 60
           dict(html='años', clase='golpe', x=74, y=462, tam=130, en=['sesenta', 3, 0.1], modo='grande')]))
escena('s25b', 'foto', w('Con cuerda', n=2, mas=-0.12), foto='juntos_cerca',
       conf=dict(camara=[1.0, 1.06, 0, 10], techo=True, textos=[dict(html='Con<br>cuerda', clase='sello', x=60, y=226, tam=120, en=['Con', 2, -0.1], modo='sello')]))
escena('s26', 'foto', w('Él hoy', mas=-0.12), foto='zapatos', conf=dict(camara=[1.0, 1.1, 0, 20]))
escena('s27', 'foto', w('y sigue', mas=-0.12), foto='taipei',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(QUIEN, html='Taipéi, enero de 2026', y=226, tam=66, en=['sigue', 1, -0.05]),
           dict(html='508 <i class="m">m</i>', clase='golpe', x=76, y=320, tam=190, en=['subiendo', 1, -0.05], modo='grande'),
           dict(html='<div style="width:132px;height:132px;border:8px solid #ff5e1a;border-radius:50%"></div>', clase='golpe', x=466, y=764, tam=10, en=['subiendo', 1, 0.3], modo='aparece')]))   # él, que mide 40 px
escena('s28', 'foto', w('Otros', mas=-0.12), foto='tiza', conf=dict(camara=[1.0, 1.1, 0, 20]))
pared('s29', w('Si fuera', mas=-0.12), 'final')
DURACION = w('dirías', fin=True, mas=1.6)   # la pregunta, 2 s en pantalla

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Le buscaron', mas=-0.12))            # el gancho
sin_subtitulos(w('Tres de junio', mas=-0.12), w('cinco y media', mas=-0.12))   # la fecha
sin_subtitulos(w('Pasa', mas=-0.2), w('A las nueve', mas=-0.12))   # «Pasa»
sin_subtitulos(w('Si fuera', mas=-0.12), DURACION)        # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Casi se calla en el segundo sin voz del paso difícil.
musica('lecho', 0, DURACION, vol=0.058, fi=0.05, fo=0.1,
       puntos=[(w('Pasa', mas=-1.35), 0.058), (w('Pasa', mas=-0.95), 0.024), (w('Pasa', mas=0.35), 0.024), (w('Pasa', mas=0.8), 0.058), (DURACION - 0.1, 0.058)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('1801', w('Sin cuerda', n=1, mas=-0.55), vol=0.108, ini=0.0, dur=0.6, fo=0.25)      # el vacío: la cámara acaba de alejarse, en la pausa
sonido('1771', w('clavo', mas=-0.05), vol=0.34, ini=0.0, dur=0.5, fo=0.3)                 # la mano en el clavo
sonido('latido', w('Pasa', mas=-0.86), vol=0.168, dur=0.5, fo=0.12)                       # su corazón, dos veces, en el segundo sin voz
sonido('latido', w('Pasa', mas=-0.42), vol=0.185, dur=0.4, fo=0.12)
sonido('2557', w('Con cuerda', n=2, mas=-0.3), vol=0.3, ini=0.0, dur=0.35, fo=0.1)       # el mosquetón se cierra, con el corte
