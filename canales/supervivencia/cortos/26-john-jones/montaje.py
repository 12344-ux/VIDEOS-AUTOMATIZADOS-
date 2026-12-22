# Corto 26 de supervivencia · John Jones, atrapado en la cueva Nutty Putty (Utah, 2009): el tercero de la línea nueva, y no volvió.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/26-john-jones
# Vertical y en bucle: la cámara baja por la cueva ya sellada con la pregunta, «¿Tú entrarías?», y acaba en el encuadre del primer
# fotograma, donde vuelve a estar John con su lámpara (27 HORAS · CABEZA ABAJO). El secreto tachado: la pieza que falló (segundo 7),
# que se lee al 79 % (EL ANCLAJE DEL TECHO), justo después de verlo saltar. La cueva es una maqueta en 3D (maqueta.sh, recursos/cueva.json):
# la profundidad y las personas, a escala; el recorrido, un esquema. John, su familia, los rescatistas y los jóvenes de 2004 son
# personas reales: nunca de cara; de su muerte solo se ve apagarse la luz. Retención: ../../../RETENCION.md.
import json
import os
import subprocess

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

FICHA = dict(cab='Lo que falló', linea='Solo falló una pieza:', tapada='El anclaje<br>del techo', tam=178)
QUIEN = dict(clase='etiqueta', x=80)


def cueva(id, desde, clip, *puntos):
    """Un plano de la maqueta, con dónde cae cada punto en cada cuadro (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'cueva', desde, clip=clip, puntos={n: p[n] for n in puntos})


cueva('s01', 0, 'gancho', 'fuera')
escena('s02', 'foto', w('Y casi', mas=-0.12), foto='cuerda', conf=dict(camara=[1.0, 1.08, 0, 20], techo=True))
escena('s03', 'ficha', w('Solo falló', mas=-0.12), fondo='cuerda',
       conf=dict(FICHA, modo='oculta', en=0.05, fondo_en=0.0, escribe=[['Solo', 1, -0.05], ['pieza', 1, 0.0]], barra=['una', 2, -0.05], late=['pieza', 1, -0.05]))
escena('s04', 'foto', w('Utah', mas=-0.12), foto='colina',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='NOV 2009', clase='diario', x=80, y=226, tam=96, en=['Utah', 1, -0.05], modo='escribe', duracion=0.45),
           dict(QUIEN, html='Utah, Estados Unidos', y=350, tam=60, en=['noviembre', 1, -0.05])]))
escena('s05', 'foto', w('Yon Yóns', mas=-0.12), foto='medico',
       conf=dict(camara=[1.0, 1.14, 0, 40], techo=True, textos=[
           dict(QUIEN, html='John Jones', y=230, tam=76, en=['Yóns', 1, -0.1]),
           dict(QUIEN, html='Estudia medicina', y=336, tam=64, en=['medicina', 1, -0.05])]))
escena('s06', 'foto', w('Tiene veintiséis', mas=-0.12), foto='familia',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(QUIEN, html='26 años', x=560, y=226, tam=76, en=['veintiséis', 1, -0.05]),
           dict(QUIEN, html='Una hija', x=560, y=330, tam=62, en=['hija', 1, -0.05]),
           dict(QUIEN, html='Y otro en camino', x=560, y=418, tam=62, en=['otro', 1, -0.05])]))   # a la derecha: a la izquierda va la niña a hombros
escena('s07', 'foto', w('Está en casa', mas=-0.12), foto='entrada',
       conf=dict(camara=[1.0, 1.14, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Cueva Nutty Putty', y=230, tam=72, en=['cueva', 2, -0.05])]))
escena('s08', 'foto', w('como cuando', mas=-0.12), foto='ninos', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True))
cueva('s09', w('Busca', mas=-0.12), 'sala', 'agujero', 'canal')
escena('s10', 'foto', w('Ve un', mas=-0.12), foto='agujero', conf=dict(camara=[1.0, 1.16, 0, 20], techo=True))
cueva('s11', w('Y se mete', mas=-0.12), 'entra', 'otra_sala', 'tunel')
escena('s12', 'hojas', w('Queda encajado', mas=-0.12))
escena('s13', 'foto', w('Su hermano', 2, mas=-0.12), foto='hermano',
       conf=dict(camara=[1.0, 1.14, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Josh, su hermano', y=230, tam=68, en=['hermano', 2, -0.05])]))
cueva('s14', w('Están a casi', mas=-0.12), 'hondo', 'cota0', 'cota38')
escena('s15', 'foto', w('Acuden', mas=-0.12), foto='rescate',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='137', clase='golpe', x=76, y=206, tam=300, en=['ciento', 1, -0.05], modo='grande'),
           dict(QUIEN, html='rescatistas', y=480, tam=72, en=['treinta', 1, 0.0])]))
cueva('s16', w('Solo seis', mas=-0.12), 'seis', 'r1', 'r2', 'r3', 'r4', 'r5', 'r6')
escena('s17', 'foto', w('Hay esperanza', mas=-0.12), foto='colina_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='2004', clase='diario', x=80, y=226, tam=130, en=['cinco', 1, -0.05], modo='escribe', duracion=0.4)]))
escena('s17b', 'foto', w('dos jóvenes', mas=-0.12), foto='atasco', conf=dict(camara=[1.0, 1.1, 0, 20], techo=True))
escena('s17c', 'foto', w('Y salieron', mas=-0.12), foto='jovenes',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='Vivos', clase='sello', x=80, y=236, tam=190, en=['vivos', 1, -0.12], modo='sello')]))
escena('s18', 'foto', w('Clavan', mas=-0.12), foto='polea', conf=dict(camara=[1.0, 1.1, 0, 20], techo=True))
cueva('s19', w('tiran', mas=-0.12), 'sube')
escena('s20', 'foto', w('Come', mas=-0.12), foto='radio_cerca',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Emily, su esposa', y=230, tam=68, en=['bebe', 1, -0.05])]))
cueva('s21', w('Y entonces', mas=-1.16), 'rompe', 'anclaje')   # salta en silencio, y luego la voz lo cuenta
escena('s22', 'ficha', w('anclaje', mas=-0.08), fondo='polea',
       conf=dict(FICHA, modo='revela', en=0.0, fondo_en=0.0, quita=['anclaje', 1, 0.3]))
cueva('s23', w('Yon vuelve', mas=-0.12), 'cae')
escena('s24', 'foto', w('Sacarlo era', mas=-0.12), foto='vencidos', conf=dict(camara=[1.0, 1.08, 0, 20], techo=True))
escena('s25', 'foto', w('Su familia', mas=-0.12), foto='despedida', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True))
escena('s26', 'foto', w('sellan', mas=-0.2), foto='sellada',
       conf=dict(camara=[1.08, 1.0, 0, 0], techo=True, temblores=[0.02, 0.3]))   # la voladura con que la cerraron
escena('s27', 'foto', w('En junio', mas=-0.12), foto='bebe',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='JUN 2010', clase='diario', x=80, y=230, tam=84, en=['junio', 1, -0.05], modo='escribe', duracion=0.45),
           dict(QUIEN, html='John', y=344, tam=84, en=['Yon', 4, -0.05])]))
cueva('s28', w('Tú', mas=-0.3), 'final')
DURACION = w('entrarías', fin=True, mas=1.35)   # la pregunta, 2 s en pantalla

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Más de', mas=-0.12))                                     # el gancho
sin_subtitulos(w('anclaje', mas=-0.08), w('Yon vuelve', mas=-0.12))           # la pieza, revelada en la ficha
sin_subtitulos(w('Tú', mas=-0.3), DURACION)                                   # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando salta el anclaje y cuando se apaga la lámpara.
musica('lecho', 0, DURACION, vol=0.08, fi=0.05, fo=0.1,
       puntos=[(w('Y entonces', mas=-1.5), 0.08), (w('Y entonces', mas=-1.05), 0.03), (w('Yon vuelve', mas=-0.2), 0.05), (w('Casi a', mas=0.0), 0.05),
               (w('detiene', mas=0.0), 0.02), (w('Sacarlo era', mas=-0.5), 0.02), (w('Sacarlo era', mas=0.6), 0.08), (DURACION - 0.1, 0.08)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
LATIDO = os.path.join(os.path.dirname(TRABAJO), 'sfx', 'latido.wav')
if not os.path.exists(LATIDO):   # el 0243 (BigSoundBank, CC0) es subgrave puro, y un móvil no lo da: se satura para que tenga armónicos
    subprocess.run(['python3', os.path.join(AQUI, '../../../../audio/efectos.py'), 'bajar', '0243', '-d', os.path.dirname(LATIDO)], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(os.path.dirname(LATIDO), '0243.wav'), '-af',
                    'highpass=f=45,volume=16dB,asoftclip=type=atan,highpass=f=90,lowpass=f=1100,volume=-3dB', '-ar', '48000', LATIDO], check=True)
sonido('2453', w('Y se mete', mas=-0.12 + 7.55 - 0.45), vol=0.31, ini=0.0, dur=0.95, fo=0.35)          # queda encajado, en la pausa
sonido('2206', w('Y entonces', mas=-1.16 + 0.62 - 0.12), vol=0.36, ini=0.53, dur=0.45, fo=0.2)         # la roca se parte…
sonido('1771', w('Y entonces', mas=-1.16 + 0.62 - 0.10), vol=0.55, ini=0.0, dur=0.62, fo=0.4)         # …y el anclaje salta
sonido('latido', w('Yon vuelve', mas=-0.12 + 1.78 - 0.05), vol=0.22)                                 # dos latidos en silencio, con la lámpara
sonido('latido', w('Yon vuelve', mas=-0.12 + 2.52 - 0.05), vol=0.165, dur=0.5, fo=0.12)
sonido('1023', w('sellan', mas=-0.25), vol=0.2, ini=0.0, dur=2.2, fo=1.2)                            # la voladura con que la cerraron
