# Corto 27 de supervivencia · Philippe Petit, sobre un cable entre las Torres Gemelas (Nueva York, 1974): se arriesgó sin necesidad y volvió.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/27-petit
# Vertical y en bucle: la cámara vuelve a su espalda con la pregunta, «¿Arte? ¿O locura?», y acaba en el encuadre del primer fotograma
# (410 METROS · SIN RED). El secreto: por qué lo hizo («habló de tres naranjas», segundo 6), que se resuelve al 83 %. El hilo del vídeo es
# una línea: la del lápiz en la revista de 1968, el hilo de la flecha, el cable y, cuando las torres ya no están, la que queda en el aire.
# Las torres, la distancia y el cable son una maqueta en 3D a escala (maqueta.sh, recursos/torres.json); la ciudad, un esquema, y en los
# planos lejanos la figura va agrandada. Petit, sus amigos y los policías son personas reales: nunca de cara. Del 11 de septiembre, ni
# aviones ni humo: dos haces de luz, como el homenaje de cada año. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80)
HOJA = dict(x=118, y=196, ang=1.2, esc=1.42)   # dónde cae el dibujo en la plancha «revista»


def torres(id, desde, clip, *puntos):
    """Un plano de la maqueta, con dónde cae cada punto en cada cuadro (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'torres', desde, clip=clip, puntos={n: p[n] for n in puntos})


torres('s01', 0, 'gancho')
torres('s02', w('Sin red', mas=-0.12), 'abismo')
escena('s03', 'foto', w('Le preguntaron', mas=0.36), foto='microfonos',   # «Y sin permiso» necesita su segundo largo
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, fogonazos=[[0.18, 866, 300], [0.74, 117, 320]], textos=[
           dict(html='¿Por qué?', clase='golpe', x=76, y=214, tam=210, en=['por', 1, -0.05], modo='grande')]))
escena('s04', 'naranjas', w('Y habló', mas=-0.12), conf=dict(una=1, alto=600))
escena('s05', 'foto', w('París', mas=-0.12), foto='paris',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='PARÍS, 1968', clase='diario', x=80, y=226, tam=100, en=['París', 1, -0.05], modo='escribe', duracion=0.6)]))
escena('s06', 'foto', w('Filíp', mas=-0.12), foto='dentista',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Philippe Petit', y=230, tam=76, en=['Filíp', 1, -0.05]),
           dict(QUIEN, html='18 años', y=336, tam=64, en=['dieciocho', 1, -0.05])]))
escena('s07', 'pagina', w('En la sala', mas=-0.12), foto='revista', conf=dict(HOJA, modo='dibuja', camara=[1.0, 1.1, 0, 20]))
escena('s08', 'foto', w('Se lleva', mas=-0.12), foto='huida', conf=dict(camara=[1.0, 1.12, 0, 20], techo=True))
escena('s09', 'foto', w('Se prepara', mas=-0.12), foto='prado_cerca',   # los pies y el cable, por encima del subtítulo
       conf=dict(camara=[1.0, 1.05, 0, -14], techo=True, textos=[
           dict(html='6 años', clase='golpe', x=76, y=214, tam=230, en=['prepara', 1, 0.05], modo='grande')]))
escena('s10', 'foto', w('Cruza las torres', mas=-0.12), foto='notredame',   # retocada (recortes.py): un solo hombre, sobre su cable
       conf=dict(camara=[1.04, 1.22, 0, 60], techo=True, textos=[
           dict(QUIEN, html='Notre-Dame, 1971', y=226, tam=72, en=['torres', 3, -0.05])]))
escena('s11', 'foto', w('y un puente', mas=-0.12), foto='sidney',      # retocada (recortes.py)
       conf=dict(camara=[1.0, 1.1, 0, 60], techo=True, textos=[
           dict(QUIEN, html='Sídney, 1973', y=226, tam=72, en=['puente', 1, -0.05]),
           dict(html='Sin permiso', clase='sello', x=80, y=640, tam=130, en=['sin', 3, -0.14], modo='sello')]))
escena('s12', 'foto', w('En Nueva', 2, mas=-0.12), foto='obrero_cerca',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='+200 veces', clase='golpe', x=76, y=214, tam=200, en=['más', 1, -0.05], modo='grande')]))
escena('s13', 'foto', w('disfrazado', mas=-0.2), foto='periodista', conf=dict(camara=[1.0, 1.06, 0, 0], techo=True))
torres('s14', w('Agosto', mas=-0.12), 'noche')
escena('s15', 'foto', w('De noche', mas=-0.12), foto='montacargas_cerca',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='200 kilos', clase='golpe', x=76, y=214, tam=210, en=['doscientos', 1, -0.05], modo='grande')]))
escena('s16', 'foto', w('Se esconden', mas=-0.12), foto='lona', conf=dict(camara=[1.06, 1.18, 0, 30]))   # el guardia, por debajo del subtítulo
torres('s17', w('Y cómo', mas=-0.12), 'vacio', 'esqA', 'esqB')
escena('s18', 'foto', w('Con un arco', mas=-0.12), foto='arco', conf=dict(camara=[1.0, 1.12, 0, 20]))
torres('s19', w('La flecha', mas=-0.85), 'flecha')   # vuela y se clava en silencio; luego la voz lo cuenta
torres('s20', w('Amanece', mas=-0.12), 'amanece', 'suelo', 'alto')
escena('s21', 'foto', w('pone un pie', mas=-0.12), foto='pie', conf=dict(camara=[1.16, 1.0, 0, 0]))   # se abre: el cable, bajo la punta, y la calle
torres('s22', w('Y camina', mas=-0.12), 'cruza', 'esqA', 'esqB')
torres('s23', w('Se arrodilla', mas=-0.12), 'arrodilla')
torres('s24', w('Se acuesta', mas=-0.12), 'acuesta')
torres('s25', w('Baila', mas=-0.12), 'baila')
torres('s26', w('La policía', mas=-0.12), 'azoteas', 'azA', 'azB')
escena('s27', 'foto', w('A los cuarenta', mas=-0.12), foto='multitud_cerca',
       conf=dict(camara=[1.0, 1.08, 0, -20], techo=True, textos=[
           dict(html='45 minutos', clase='golpe', x=76, y=214, tam=200, en=['cuarenta', 1, -0.05], modo='grande')]))
escena('s28', 'foto', w('se entrega', mas=-0.12), foto='esposado', conf=dict(camara=[1.0, 1.1, 0, 0], fogonazos=[[0.3, 368, 235], [0.95, 875, 255], [1.45, 368, 235]]))   # subida (recortes.py)
escena('s29', 'foto', w('Actuar', mas=-0.12), foto='parque',   # retocada (recortes.py)
       conf=dict(camara=[1.0, 1.1, 0, 20], textos=[
           dict(html='Actuar gratis', clase='sello', x=80, y=226, tam=130, en=['gratis', 1, -0.12], modo='sello')]))
escena('s30', 'foto', w('Y por qué', mas=-0.12), foto='microfonos',
       conf=dict(camara=[1.12, 1.18, 0, 20], techo=True, fogonazos=[[0.42, 866, 300]], textos=[
           dict(html='¿Por qué?', clase='golpe', x=76, y=214, tam=210, en=['por', 2, -0.05], modo='grande')]))
escena('s31', 'naranjas', w('Si veo tres', mas=-0.12), conf=dict(alto=400, textos=[['«Si veo tres naranjas,', 'Si', 1], ['tengo que hacer malabares.', 'tengo', 1]]))
escena('s32', 'pagina', w('Si veo dos', mas=-0.12), foto='revista', conf=dict(HOJA, modo='cruza', camara=[1.35, 2.1, -63, 265]))
torres('s33', w('Las torres ya', mas=-0.12), 'ausencia')
escena('s34', 'foto', w('Él, a los', mas=-0.12), foto='catedral',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='74 años', clase='golpe', x=76, y=214, tam=230, en=['setenta', 2, -0.05], modo='grande'),
           dict(QUIEN, html='Nueva York, agosto de 2024', y=440, tam=56, en=['volvió', 1, -0.05])]))
torres('s35', w('Arte', mas=-0.14), 'final')
DURACION = w('locura', fin=True, mas=1.6)   # la pregunta, 2 s en pantalla

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Le preguntaron', mas=-0.12))                             # el gancho
sin_subtitulos(w('Si veo tres', mas=-0.12), w('Si veo dos', mas=-0.12))       # la cita de las naranjas, a máquina
sin_subtitulos(w('Arte', mas=-0.14), DURACION)                                # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando las torres ya no están.
musica('lecho', 0, DURACION, vol=0.075, fi=0.05, fo=0.1,
       puntos=[(w('Las torres ya', mas=-0.8), 0.075), (w('Las torres ya', mas=-0.2), 0.03), (w('Él, a los', mas=-0.3), 0.03), (w('Él, a los', mas=0.5), 0.075), (DURACION - 0.1, 0.075)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('1801', w('Sin red', mas=-0.56), vol=0.215, ini=0.0, dur=0.55, fo=0.2)                      # el vacío: la cámara se asoma, en la pausa
sonido('2394', w('Y habló', mas=-0.31), vol=0.17)                                                # el disparo de una cámara (destello)
sonido('1795', w('La flecha', mas=-0.85 + 0.16 - 0.30), vol=0.38, ini=0.0, dur=0.6, fo=0.25)        # la flecha sale, con el corte…
sonido('1955', w('La flecha', mas=-0.85 + 0.54 - 0.15), vol=0.62, ini=0.0, dur=0.34, fo=0.17)        # …y se clava en la otra azotea, en silencio
sonido('2557', w('El castigo', mas=-0.40 - 0.30), vol=0.8, ini=0.45, dur=0.7, fi=0.02, fo=0.2)       # las esposas se cierran, en la pausa
