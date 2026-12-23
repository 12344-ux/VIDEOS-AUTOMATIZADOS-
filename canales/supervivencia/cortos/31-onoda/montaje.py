# Corto 31 de supervivencia · Hiroo Onoda, el soldado que siguió en guerra 29 años (Lubang, Filipinas, 1945–1974): sobrevive, pero por una orden.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/31-onoda
# Vertical y en bucle: la pregunta, «¿Lo admiras, o lo juzgas?», cae sobre el primer fotograma (29 AÑOS EN GUERRA).
# El hilo es una pregunta: ¿quién era el vendedor de libros que lo sacó de la selva? Se abre en el segundo 9 y se contesta en el 66, al 75 %: su
# antiguo jefe, que le había prometido «volveremos por ti». La promesa (1944) y su cumplimiento (1974) son el mismo plano: una mano en el hombro.
# La isla es la de verdad, en 3D: imagen de Sentinel-2 y relieve de Copernicus (lubang.py, maqueta.sh, recursos/lubang.json); el desembarco y la
# subida son un esquema. Lo que su grupo hizo a los vecinos se cuenta, y antes de preguntar. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
TINTA = '#23211d'


def isla(id, desde, clip, *puntos):
    """Un plano de la isla en 3D, con dónde cae cada punto en cada cuadro (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'lubang', desde, clip=clip, puntos={n: p[n] for n in puntos})


MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
FICHA = dict(cab='LUBANG, FILIPINAS · 1974', linea='El librero era…', tapada='su antiguo<br>jefe', tam=170)

escena('s01', 'gancho', 0, foto='gancho', conf=dict(cifra='29 años', tam=290, y=214, linea='en guerra', camara=[1.07, 0, -20], modo='inicio'))
escena('s02', 'foto', w('en una guerra', mas=-0.12), foto='gancho',
       conf=dict(camara=[1.34, 1.46, 0, 60], origen='50% 62%', techo=True, textos=[
           dict(html='Terminada<br>en 1945', clase='sello', x=76, y=226, tam=150, en=['guerra', 1, 0.1], modo='sello')]))
escena('s03', 'foto', w('Ni aviones', mas=-0.12), foto='avion', conf=dict(camara=[1.0, 1.12, 0, 20]))
escena('s04', 'foto', w('ni patrullas', mas=-0.12), foto='patrulla', conf=dict(camara=[1.14, 1.26, 0, 0], origen='50% 100%'))
escena('s05', 'foto', w('ni su hermano', mas=-0.12), foto='hermano', conf=dict(camara=[1.0, 1.12, 0, 20]))
escena('s06', 'foto', w('lo sacaron', mas=-0.12), foto='escucha', conf=dict(camara=[1.12, 1.0, 0, 0]))
escena('s07', 'foto', w('Lo sacó', mas=-0.12), foto='libreria',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(html='Un vendedor<br>de libros', clase='golpe', x=76, y=214, tam=170, en=['sacó', 1, -0.1], modo='grande')]))
escena('s08', 'ficha', w('Y no era', mas=-0.12), fondo='libreria',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_en=0.0, escribe=[['Y', 1, -0.05], ['era', 1, 0.3]], barra=['vendedor', 2, -0.05], late=['cualquiera', 1, -0.05]))
escena('s09', 'foto', w('Jiró Onoda', mas=-0.12), foto='oficial',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[dict(QUIEN, html='Hiroo Onoda, 22 años', y=230, en=0.05)]))
escena('s10', 'mapa', w('Japón lo', n=1, mas=-0.12), **MAPA)
escena('s11', 'papel', w('La orden: prohibido', mas=-0.12), foto='orden',
       conf=dict(camara=[1.25, 1.32, 0, 0], origen='100% 30%', tinta=TINTA, giro=0, velo=w('La orden: prohibido', mas=0.3), renglones=[
           dict(x=404, y=330, tam=150, palabras=[['Prohibido', w('prohibido rendirse')]]), dict(x=404, y=470, tam=150, palabras=[['rendirse.', w('rendirse')]]),
           dict(x=404, y=670, tam=150, palabras=[['Prohibido', w('Prohibido morir')]]), dict(x=404, y=810, tam=150, palabras=[['morir.', w('morir')]])]))
escena('s12', 'foto', w('Pase lo', mas=-0.12), foto='promesa_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[dict(html='«Volveremos<br>por ti»', clase='golpe', x=76, y=214, tam=166, en=['volveremos', 1, -0.05], modo='grande')]))
isla('s13', w('Estados Unidos', mas=-0.12), 'toma', 'tilik', *[f'{q}{i}' for q in 'ab' for i in range(3)], *[f'{q}{i}' for q in 'gh' for i in range(4)])
escena('s14', 'papel', w('Un día encuentran', mas=-0.12), foto='nota',
       conf=dict(camara=[1.0, 1.08, 0, 20], tinta=TINTA, giro=0, velo=w('La guerra', n=1, mas=-0.12), renglones=[
           dict(x=290, y=440, tam=150, palabras=[['La', w('La guerra', n=1)], ['guerra', w('guerra terminó. Bajen')]]), dict(x=290, y=580, tam=150, palabras=[['terminó.', w('terminó. Bajen')]]),
           dict(x=290, y=770, tam=180, palabras=[['Bajen', w('Bajen')]])]))
escena('s15', 'foto', w('Es una trampa', mas=-0.12), foto='fogata',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[dict(html='Trampa', clase='sello', x=76, y=925, tam=210, en=['trampa', 1, 0.0], modo='sello')]))
escena('s16', 'foto', w('Un avión', mas=-0.12), foto='cartas',
       conf=dict(camara=[1.0, 1.14, 0, 60], techo=True, textos=[dict(html='1952', clase='golpe', x=76, y=204, tam=260, en=0.05, modo='grande')]))
escena('s17', 'foto', w('y fotos', mas=-0.12), foto='foto',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[dict(html='Otra trampa', clase='sello', x=76, y=212, tam=158, en=['Otra', 1, 0.0], modo='sello')]))
escena('s18', 'voz', w('Su hermano le', mas=-0.12), foto='hermano',
       conf=dict(camara=[1.0, 1.1, 0, 20], y=560, altavoz=[312, 596], textos=[dict(html='1959', clase='cifra', y=204, en=0.05)]))
escena('s19', 'voz', w('y al final', mas=-0.12), foto='escucha', conf=dict(camara=[1.0, 1.1, 0, 20], y=405, quiebra=round(w('quiebra') - w('y al final', mas=-0.12) - 0.1, 3)))
escena('s20', 'foto', w('Es un impostor', mas=-0.12), foto='escucha_cerca',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[dict(html='«Es un<br>impostor»', clase='golpe', x=76, y=214, tam=190, en=['impostor', 1, -0.1], modo='grande')]))
escena('s20b', 'foto', w('Ya no pudo', mas=-0.12), foto='hermano_cerca', conf=dict(camara=[1.0, 1.08, 0, 20]))
escena('s21', 'foto', w('Era su hermano', mas=-0.35), foto='hermano_triste',
       conf=dict(camara=[1.0, 1.06, 0, 20], techo=True, textos=[dict(html='Era su hermano', clase='golpe', x=76, y=214, tam=139, en=['Era', 2, -0.05], modo='grande')]))
escena('s22', 'foto', w('Era el último', mas=0.16), foto='se_van',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[dict(QUIEN, html='El último día', y=230, en=['último', 1, -0.05])]))
escena('s23', 'foto', w('El hombre pisa', mas=-0.12), foto='luna',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[dict(html='1969', clase='golpe', x=76, y=204, tam=260, en=0.05, modo='grande')]))
escena('s24', 'foto', w('Él sigue', mas=-0.12), foto='luna_selva', conf=dict(camara=[1.0, 1.08, 0, 20]))
escena('s25', 'cuatro', w('Uno de los', mas=-0.12),
       conf=dict(camara=[1.0, 1.1], origen='61% 46%', fotos=[f'assets/img/{n}.jpg' for n in ('cuatro', 'cuatro_3', 'cuatro_2', 'cuatro_1')], el=[655, 638], van=[
           dict(en=round(w('entrega') - w('Uno de los', mas=-0.12), 3), x=883, y=850, txt='1950'), dict(en=round(w('otros dos') - w('Uno de los', mas=-0.12), 3), x=207, y=850, txt='1954'),
           dict(en=round(w('los matan') - w('Uno de los', mas=-0.12), 3), x=444, y=850, txt='1972')]))
escena('s26', 'foto', w('En el setenta', mas=-0.12), foto='viajero',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='1974', clase='golpe', x=76, y=204, tam=260, en=0.05, modo='grande'), dict(QUIEN, html='Norio Suzuki', y=440, en=['cuatro', 1, -0.1])]))
escena('s27', 'lista', w('Busca tres', mas=-0.12), foto='cuaderno',
       conf=dict(camara=[1.0, 1.05, 0, 0], origen='50% 30%', tinta=TINTA, giro=-1, cosas=[
           dict(txt='1. Onoda', x=165, y=290, tam=140, en=round(w('Onoda, un') - w('Busca tres', mas=-0.12), 3), dib=[790, 262, 1.0]),
           dict(txt='2. Un panda', x=165, y=510, tam=140, en=round(w('un panda') - w('Busca tres', mas=-0.12), 3), dib=[790, 482, 1.0]),
           dict(txt='3. El hombre<br>de las nieves', x=165, y=735, tam=124, en=round(w('hombre de') - w('Busca tres', mas=-0.12), 3), dib=[790, 700, 1.0])],
           marca=dict(en=round(w('encuentra') - w('Busca tres', mas=-0.12), 3), x=642, y=302, escala=0.94)))
escena('s28', 'foto', w('Pero Onoda', mas=-0.12), foto='encuentro', conf=dict(camara=[1.0, 1.1, 0, 20]))
escena('s29', 'foto', w('Solo me rindo', mas=-0.12), foto='dos_fuego',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='«Solo si me lo', clase='golpe', x=76, y=214, tam=140, en=['si', 1, -0.08], modo='grande'),
           dict(html='<b>ordena mi jefe»</b>', clase='golpe', x=76, y=348, tam=140, en=['ordena', 1, -0.05], modo='grande')]))
escena('s30', 'ficha', w('Y su jefe', mas=-0.12), fondo='mostrador',
       conf=dict(FICHA, modo='revela', en=0.0, fondo_en=['Ahora', 1, 0.0], quita=['Ahora', 1, 0.0], sube=125, fondo_zoom=1.35, fondo_origen='80% 0%', fondo_luz=0.72))
isla('s31', w('Vuela a', mas=-0.12), 'vuelo')
escena('s32', 'foto', w('le lee', mas=-0.12), foto='lee',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[dict(html='La guerra<br>terminó', clase='golpe', x=76, y=206, tam=160, en=['guerra', 4, -0.05], modo='grande')]))
escena('s33', 'foto', w('Volveremos por', n=2, mas=-0.12), foto='promesa_cerca',
       conf=dict(camara=[1.0, 1.05, 0, 0], techo=True, textos=[dict(html='Dic 1944', clase='golpe', x=76, y=204, tam=260, en=0.05, modo='grande')]))
escena('s34', 'foto', w('Volvieron', mas=-0.12), foto='vuelven_cerca',
       conf=dict(camara=[1.05, 1.12, 0, 0], techo=True, textos=[
           dict(html='Mar 1974', clase='golpe', x=76, y=204, tam=260, en=0.0, modo='grande'), dict(html='29 años tarde', clase='sello', x=76, y=450, tam=130, en=['años', 3, -0.3], modo='sello')]))
escena('s35', 'foto', w('Onoda descarga', mas=-0.12), foto='fusil', conf=dict(camara=[1.0, 1.14, 0, 20], origen='50% 40%'))
escena('s36', 'foto', w('y llora', mas=-0.12), foto='llora', conf=dict(camara=[1.0, 1.06, 0, 20]))
escena('s37', 'foto', w('En Japón', mas=-0.12), foto='multitud',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(html='Un héroe', clase='golpe', x=76, y=214, tam=220, en=['reciben', 1, 0.1], modo='grande')]))
escena('s38', 'foto', w('En la isla', mas=-0.12), foto='campesinos_cerca', conf=dict(camara=[1.0, 1.06, 0, 10]))
escena('s39', 'foto', w('Su grupo', mas=-0.12), foto='sombreros',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(html='30 vecinos', clase='golpe', x=76, y=214, tam=210, en=['treinta', 1, -0.3], modo='grande')]))
escena('s40', 'gancho', w('Lo admiras', mas=-0.3), foto='gancho',
       conf=dict(cifra='¿Lo admiras', tam=182, interlinea=1.0, y=206, linea='o lo juzgas?', modo='vuelta', en_cifra=['Lo', 8, -0.08], en_linea=['juzgas', 1, -0.2]))
DURACION = w('juzgas', fin=True, mas=1.7)   # la pregunta, 2 s en pantalla

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Ni aviones', mas=-0.12))                                # el gancho
sin_subtitulos(w('prohibido rendirse', mas=-0.12), w('Pase lo', mas=-0.12))   # la orden
sin_subtitulos(w('La guerra', n=1, mas=-0.12), w('Es una trampa', mas=-0.12))      # la nota
sin_subtitulos(w('Lo admiras', mas=-0.3), DURACION)                          # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando la voz del hermano se quiebra y vuelve con la Luna.
musica('lecho', 0, DURACION, vol=0.07, fi=0.05, fo=0.1,
       puntos=[(w('y al final', mas=-0.5), 0.07), (w('y al final', mas=0.2), 0.03), (w('búsqueda', fin=True, mas=-0.1), 0.03), (w('búsqueda', fin=True, mas=0.4), 0.07),
               (w('fusil', fin=True, mas=0.0), 0.07), (w('fusil', fin=True, mas=0.25), 0.035), (w('llora', fin=True, mas=0.1), 0.035), (w('En Japón', mas=0.2), 0.07),
               (DURACION - 0.1, 0.07)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('3142', w('Su hermano le', mas=-0.55), vol=0.09, ini=0.44, dur=0.45, fi=0.03, fo=0.2)   # el altavoz se acopla antes de cantar
sonido('1989', w('descarga', mas=-0.05), vol=0.6, ini=0.0, dur=0.7, fo=0.1)                  # el cerrojo…
sonido('1369', w('fusil', fin=True, mas=0.36), vol=0.24, ini=0.0, dur=0.5, fo=0.2)          # …y el cartucho que cae, en el silencio de antes de llorar
HEROE = w('héroe', fin=True)
sonido('0237', w('En Japón', mas=-0.12), vol=0.105, ini=2.2, dur=w('En la isla', mas=-0.12) - w('En Japón', mas=-0.12), fi=0.05, fo=0.03,
       puntos=[(HEROE, 0.105), (HEROE + 0.12, 0.19)])                                           # la multitud, que se corta en seco con «En la isla, no»
