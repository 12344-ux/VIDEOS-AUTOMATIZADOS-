# Corto 35 de supervivencia · Adelir de Carli, el padre de los globos (Brasil, 20 de abril de 2008): se arriesgó por una causa y no volvió.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/35-carli
# De la serie «A este hombre…» (cortos 32 a 35). Vertical y en bucle: la cámara se acerca con la pregunta («¿lo habrías dejado subir?») hasta el
# primer fotograma (MIL GLOBOS). El hilo: ¿qué fue lo último que pidió? Se abre en el segundo 4 y se contesta en el 58, al 68 %, tras el silencio.
# El vuelo es una maqueta en 3D a escala (video/maqueta/globos.c, maqueta.sh, recursos/globos.json): mil globos de verdad, contados. Del padre, ni la
# cara ni el cuerpo; la burla se cuenta para quitarle el sitio, no para repetirla. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))


def globos(id, desde, clip):
    """Un plano de la maqueta en 3D (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'globos', desde, clip=clip, puntos={n: p[n] for n in ('hombre',)})


globos('s01', 0, 'gancho')
escena('s02', 'foto', w('Era un', mas=-0.12), foto='cura',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, filtros=[[['no', 1, -0.05], 0.7, 'brightness(0.5) saturate(0)']], textos=[
           dict(html='Era un', clase='golpe', x=76, y=204, tam=190, en=['Era', 1, -0.05], modo='grande'),
           dict(html='cura', clase='sello', x=76, y=380, tam=210, en=['cura', 1, 0.0], modo='sello')]))
escena('s03', 'ficha', w('Y casi', mas=-0.12), fondo='noche3d',
       conf=dict(cab='LO ÚLTIMO QUE PIDIÓ', linea='Pidió…', tapada='que le<br>enseñaran<br>a usar el GPS', tam=146, modo='oculta', en=0.03, fondo_en=0.0,
                 escribe=[['sabe', 1, -0.05], ['sabe', 1, 0.5]], barra=['qué', 1, -0.05], late=['pidió', 1, 0.0]))
escena('s04', 'mapa', w('Brasil', mas=-0.12), modo='inicio', **MAPA)
escena('s05', 'foto', w('El padre', mas=-0.12), foto='cura_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(QUIEN, html='Padre Adelir de Carli', y=230, tam=84, en=['padre', 1, -0.05])]))
escena('s06', 'foto', w('quiere construir', mas=-0.12), foto='camiones',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='Un refugio', clase='golpe', x=76, y=204, tam=190, en=['refugio', 1, -0.05], modo='grande'),
           dict(html='para camioneros', clase='sello', x=76, y=382, tam=124, en=['camioneros', 1, -0.1], modo='sello')]))
escena('s07', 'foto', w('No hay dinero', mas=-0.22), foto='camiones_cerca',
       conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, filtros=[[['dinero', 1, -0.05], 0.5, 'brightness(0.6) saturate(0.35)']], textos=[
           dict(html='No hay dinero', clase='golpe', x=76, y=210, tam=170, en=['No', 2, -0.18], modo='grande')]))
globos('s08', w('Así que', mas=-0.05), 'racimo')
escena('s09', 'foto', w('Se apunta', mas=-0.12), foto='parapente',
       conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[
           dict(html='No va a la teoría', clase='golpe', x=76, y=210, tam=142, en=['salta', 1, 0.0], modo='grande'),
           dict(html='expulsado', clase='sello', x=76, y=352, tam=190, en=['expulsan', 1, 0.0], modo='sello')]))
globos('s10', w('En enero', mas=-0.12), 'prueba')
escena('s11', 'foto', w('Veinte de', mas=-0.12), foto='plaza',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, lluvia=['está', 1, -0.1], textos=[
           dict(QUIEN, html='20 de abril de 2008', y=226, tam=80, en=['Veinte', 1, -0.05]),
           dict(html='1.000 globos', clase='golpe', x=76, y=338, tam=196, en=['mil', 4, -0.05], modo='grande')]))
globos('s12', w('Él cree', mas=-0.12), 'nubes')
escena('s13', 'foto', w('Celebra misa', mas=-0.12), foto='misa', conf=dict(camara=[1.0, 1.07, 0, 0]))
escena('s14', 'foto', w('se sienta', mas=-0.12), foto='silla', conf=dict(camara=[1.0, 1.1, 0, 0]))
globos('s15', w('y sube', mas=-0.12), 'sube')
globos('s16', w('En veinte', mas=-0.12), 'trepa')
globos('s17', w('Por teléfono', mas=-0.12), 'frio')
escena('s18', 'mapa', w('Quería ir', mas=-0.12), modo='viento', **MAPA)
globos('s19', w('Se hace', mas=-0.12), 'noche')
escena('s20', 'gps', w('Lleva un', mas=-0.12), foto='gps')
globos('s21', w('Entonces llama', mas=-0.12), 'llama')
escena('s22', 'ficha', w('y pide', mas=-0.12), fondo='noche3d',
       conf=dict(cab='LO ÚLTIMO QUE PIDIÓ', linea='Pidió…', tapada='que le<br>enseñaran<br>a usar el GPS', tam=146, modo='revela', en=['alguien', 1, -0.1], quita=['alguien', 1, 0.0], fondo_ya=1.0))
globos('s23', w('Cerca de', mas=-0.12), 'corte')
escena('s24', 'foto', w('Al día', mas=-0.12), foto='globos_mar',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Él, no', clase='sello', x=76, y=214, tam=230, en=['Él', 3, 0.0], modo='sello')]))
escena('s25', 'foto', w('Dos meses', mas=-0.12), foto='remolcador',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='2 meses y medio', clase='golpe', x=76, y=210, tam=160, en=['meses', 1, -0.1], modo='grande'),
           dict(html='después', clase='sello', x=76, y=362, tam=150, en=['después', 1, -0.05], modo='sello')]))
escena('s26', 'mapa', w('su cuerpo', mas=-0.12), modo='rio', **MAPA)
escena('s27', 'burla', w('En internet', mas=-0.12), fondo='dia3d')
escena('s28', 'foto', w('Pero ese', mas=-0.12), foto='calle', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s29', 'foto', w('los guardias', mas=-0.12), foto='calle_cerca',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Los denunció', clase='golpe', x=76, y=210, tam=184, en=['torturaban', 1, -0.05], modo='grande')]))
escena('s30', 'foto', w('Y subió', mas=-0.12), foto='cabina',
       conf=dict(camara=[1.08, 1.0, 0, 0], techo=True, textos=[dict(html='Por ellos', clase='sello', x=76, y=214, tam=200, en=['camioneros', 2, -0.05], modo='sello')]))
globos('s31', w('¿Tú', mas=-0.12), 'final')
DURACION = w('subir', fin=True, mas=1.6)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Y casi', mas=-0.12))                                    # el gancho
sin_subtitulos(w('y sube', mas=-0.12), w('En veinte', mas=-0.12))            # Y SUBE
sin_subtitulos(w('Hace', 1, mas=-0.12), w('Quería ir', mas=-0.12))              # la llamada
sin_subtitulos(w('que alguien', mas=-0.12), w('Cerca de', mas=-0.12))        # lo último que pidió
sin_subtitulos(w('¿Tú', mas=-0.12), DURACION)                                # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando llama y no vuelve hasta los globos en el mar.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('Entonces llama', mas=0.0), 0.085), (w('y pide', mas=0.0), 0.028), (w('comunicación', fin=True, mas=0.2), 0.028), (w('siguiente', mas=0.0), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('0155', 0.0, vol=0.10, ini=3.0, dur=2.6, fi=0.05, fo=0.9)                               # el viento, arriba
sonido('0740', w('mil', 4, fin=True, mas=0.0), vol=0.26, ini=8.0, dur=1.6, fi=0.25, fo=0.6)     # llueve
sonido('2363', w('sube', 2, mas=0.05), vol=0.14, ini=1.0, dur=1.5, fi=0.15, fo=0.9)            # la gente aplaude: se va
sonido('1614', w('llama', fin=True, mas=0.03), vol=0.04, ini=0.0, dur=0.42, fi=0.02, fo=0.05)  # el tono de llamada…
sonido('1614', w('cosa', fin=True, mas=0.08), vol=0.05, ini=0.0, dur=0.72, fi=0.02, fo=0.05)   # …otra vez, antes de saber qué pide
sonido('1610', w('comunicación', fin=True, mas=0.03), vol=0.035, ini=0.0, dur=0.62, fo=0.02)   # y se corta
sonido('0155', DURACION - 1.5, vol=0.10, ini=3.0, dur=1.5, fi=0.9, fo=0.03)                   # el viento vuelve, para empalmar con el principio
