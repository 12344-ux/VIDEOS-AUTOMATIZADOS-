# Corto 23 de supervivencia · Tsutomu Yamaguchi, que sobrevivió a las dos bombas atómicas (Hiroshima, 6 de agosto de 1945, y
# Nagasaki, el 9). Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/23-yamaguchi
# Vertical, 83,9 s, en bucle: el último plano («que nunca haya una tercera») es el primero (2 BOMBAS ATÓMICAS ·
# SOBREVIVIÓ A LAS DOS) y la frase empalma con «Este hombre sobrevivió a dos bombas atómicas». El secreto tachado: qué salvó
# a su esposa y a su bebé (segundo 4), que se lee al 86 % (la primera bomba: habían salido a buscar pomada para sus
# quemaduras). La luz blanca llena la pantalla con sus palabras en negro las dos veces; los 3 km de cada bomba, dibujados a
# escala (escenas/tres_km.html), y el mapa (mapa.py y escenas/mapa.html), otras dos. Yamaguchi, su familia y su jefe son
# personas reales: nunca de cara. Retención: ../../../RETENCION.md.
import json
import os

M = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

FICHA = dict(cab='Su esposa y su bebé', linea='Los salvó:', tapada='La primera<br>bomba', tam=170)
GANCHO = dict(cifra='2 bombas<br>atómicas', tam=232, interlinea=0.98, y=172, unidad='', linea='Sobrevivió a las dos')
QUIEN = dict(clase='etiqueta', x=80)

escena('s01', 'gancho', 0, foto='hongo', conf=dict(GANCHO, camara=[1.08, 0, 24], modo='inicio'))
escena('s01b', 'foto', w('Con tres días', mas=-0.12), foto='hongo_cerca',   # el mismo plano, más cerca (recortes.py): el sello
       conf=dict(camara=[1.0, 1.06, 0, 0], origen='50% 62%', techo=True, textos=[
           dict(html='En 3 días', clase='sello', x=80, y=250, tam=170, en=['tres', 1, -0.05], modo='sello')]))
escena('s02', 'ficha', w('Y lo que salvó', mas=-0.12), fondo='tunel',
       conf=dict(FICHA, modo='oculta', en=0.05, escribe=[['salvó', 1, -0.05], ['esposa', 1, 0.0, 'fin']],
                 barra=['bebé', 1, -0.05], late=['imposible', 1, -0.05]))
escena('s03', 'mapa', w('Hiroshima', 1, mas=-0.12), modo='lugar', **M)
escena('s04', 'foto', w('Tsutomu', mas=-0.12), foto='viaje',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(QUIEN, html='Tsutomu Yamaguchi', y=230, tam=72, en=['Tsutomu', 1, -0.05]),
           dict(QUIEN, html='Ingeniero, 29 años', y=330, en=['ingeniero', 1, -0.05]),
           dict(QUIEN, html='3 meses fuera', y=412, en=['tres', 2, -0.05])]))
escena('s05', 'foto', w('Hoy es', mas=-0.12), foto='maleta',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Último día', y=230, tam=72, en=['último', 1, -0.05])]))
escena('s06', 'avion', w('A las ocho', mas=-0.12), conf=dict(modo='pasa', hora=dict(html='8:15', en=['ocho', 1, -0.05])))
escena('s06b', 'avion', w('Y ve caer', mas=-0.12), conf=dict(modo='cae'))   # el mismo cielo, más cerca: lo que cae
escena('s07', 'tres_km', w('una luz', mas=-0.04), modo='uno')
escena('s08', 'foto', w('Le quema', mas=-0.12), foto='campo',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(QUIEN, html='Quemaduras', y=230, tam=72, en=['quema', 1, -0.05]),
           dict(QUIEN, html='Tímpanos rotos', y=330, tam=72, en=['tímpanos', 1, -0.05])]))
escena('s09', 'foto', w('Esa bomba', mas=-0.12), foto='ruinas',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='Muertos hasta fin de 1945', clase='diario', x=80, y=230, tam=52, en=['matará', 1, -0.05], modo='escribe', duracion=0.6),
           dict(html='140.000', clase='golpe', x=76, y=300, tam=250, en=['ciento', 1, -0.05], modo='aparece')]))
escena('s10', 'foto', w('Él pasa', mas=-0.12), foto='refugio', conf=dict(camara=[1.0, 1.1, 0, 20], techo=True))
escena('s11', 'foto', w('Al día siguiente', mas=-0.12), foto='tren',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(QUIEN, html='7 de agosto', y=230, tam=72, en=['día', 2, -0.05])]))
escena('s12', 'mapa', w('Vuelve', mas=-0.12), modo='viaje', **M)
escena('s13', 'foto', w('Nueve', mas=-0.12), foto='vendas',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(html='9 AGO 1945', clase='diario', x=80, y=230, tam=76, en=['Nueve', 1, -0.05], modo='escribe', duracion=0.6)]))
escena('s14', 'foto', w('Le cuenta', mas=-0.12), foto='jefe',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='Las 11 de la mañana', clase='diario', x=80, y=230, tam=64, en=['cuenta', 1, -0.05], modo='escribe', duracion=0.7)]))
escena('s14b', 'foto', w('El jefe', mas=-0.12), foto='jefe_cerca',   # más cerca, hacia el jefe
       conf=dict(camara=[1.0, 1.06, 0, 0], origen='60% 40%', techo=True, textos=[
           dict(html='¿Una sola bomba?', clase='diario', x=80, y=230, tam=80, en=['no', 1, -0.05], modo='escribe', duracion=0.8)]))
escena('s14c', 'foto', w('Y en ese momento', mas=-0.12), foto='jefe_ventana',   # y más: la ventana
       conf=dict(camara=[1.0, 1.1, 0, 0], origen='50% 40%'))
escena('s15', 'luz', w('la misma', mas=-0.04), foto='luz',
       conf=dict(camara=[1.12, 1.0, 0, 0], renglones=[['La misma', ['misma', 1, 0.0], 226], ['luz', ['luz', 2, 0.0]], ['blanca', ['blanca', 2, 0.0]]],
                 quema=['llena', 1, 0.05], tiembla=['oficina', 1, 0.42, 'fin']))
escena('s16', 'tres_km', w('Es la segunda', mas=-0.12), modo='dos')
escena('s17', 'foto', w('Él cree', mas=-0.12), foto='nube',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(html='«Creí que la nube', clase='diario', x=80, y=226, tam=74, en=['cree', 2, -0.05], modo='escribe', duracion=0.6),
           dict(html='me había seguido', clase='diario', x=80, y=322, tam=74, en=['siguió', 1, -0.15], modo='escribe', duracion=0.5),
           dict(html='desde Hiroshima»', clase='diario', x=80, y=418, tam=74, en=['desde', 1, 0.1], modo='escribe', duracion=0.5)]))
escena('s18', 'foto', w('Sale vivo', mas=-0.12), foto='casa',
       conf=dict(camara=[1.0, 1.08, 0, 20], techo=True, textos=[
           dict(html='Vivo otra vez', clase='sello', x=80, y=250, tam=140, en=['vivo', 1, -0.05], modo='sello')]))
escena('s18b', 'foto', w('Está destrozada', mas=-0.12), foto='casa', conf=dict(camara=[1.3, 1.36, 0, 0], origen='50% 42%', techo=True))
escena('s18c', 'foto', w('Pero su esposa', mas=-0.12), foto='casa_cerca', conf=dict(camara=[1.0, 1.11, 0, 0], origen='50% 42%', techo=True))   # ¿y ellos?
escena('s19', 'foto', w('no están', mas=-0.1), foto='tunel',
       conf=dict(camara=[1.0, 1.14, 0, 0], origen='50% 55%', techo=True, textos=[
           dict(QUIEN, html='En un túnel', y=230, tam=72, en=0.12)]))
escena('s20', 'foto', w('Habían', mas=-0.12), foto='pomada', conf=dict(camara=[1.2, 1.32, 0, 0], origen='46% 100%', techo=True))   # la lata, encima del subtítulo
escena('s21', 'ficha', w('A ellos', mas=-0.4), fondo='tunel',
       conf=dict(FICHA, modo='revela', en=0.05, fondo_en=0.0, quita=['primera', 1, -0.05]))
escena('s22', 'reconocido', w('Fue el único', mas=-0.12))
escena('s23', 'foto', w('Vivió hasta', mas=-0.12), foto='farolillos',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='1916–2010', clase='diario', x=84, y=230, tam=64, en=['Vivió', 1, 0.0], modo='escribe', duracion=0.5),
           dict(html='93 años', clase='golpe', x=76, y=330, tam=200, en=['noventa', 1, -0.05], modo='grande')]))
escena('s24', 'gancho', w('Y pidió', mas=-0.12), foto='hongo',
       conf=dict(GANCHO, modo='vuelta', en_cifra=['cosa', 1, 0.1], en_linea=['nunca', 1, 0.0]))
DURACION = w('tercera', fin=True, mas=0.9)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Y lo que salvó', mas=-0.12))                         # el gancho y EN 3 DÍAS
sin_subtitulos(w('A las ocho', mas=-0.12), w('oye', mas=-0.1))             # 8:15
sin_subtitulos(w('una luz', mas=-0.1), w('La bomba', mas=-0.2))          # LUZ BLANCA, que se quema
sin_subtitulos(w('Esa bomba', mas=-0.1), w('Él pasa', mas=-0.12))        # 140.000 muertos
sin_subtitulos(w('A Nagasaki', mas=-0.1), w('Nueve', mas=-0.12))         # NAGASAKI
sin_subtitulos(w('la misma', mas=-0.1), w('Es la segunda', mas=-0.12))   # LA MISMA LUZ BLANCA, y la oficina que salta
sin_subtitulos(w('Él cree', mas=-0.1), w('Sale vivo', mas=-0.12))        # la cita, a máquina
sin_subtitulos(w('A ellos', mas=-0.4), w('Fue el único', mas=-0.12))     # la primera bomba, revelada en la ficha
sin_subtitulos(w('Vivió hasta', mas=-0.12), w('Y pidió', mas=-0.12))     # 93 años

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira en las dos luces y en la revelación.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('una luz', mas=-0.3), 0.085), (w('una luz', mas=0.1), 0.03), (w('Le quema', mas=-0.2), 0.03), (w('Le quema', mas=0.8), 0.085),
               (w('la misma', mas=-0.3), 0.085), (w('la misma', mas=0.1), 0.03), (w('Es la segunda', mas=0.2), 0.03), (w('Es la segunda', mas=1.0), 0.085),
               (w('A ellos', mas=-0.7), 0.085), (w('A ellos', mas=-0.2), 0.045), (w('Fue el único', mas=-0.1), 0.045), (w('Fue el único', mas=0.8), 0.085),
               (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py). La luz llega sin
# ruido y el trueno, después, en su pausa: a 3 km fue así.
sonido('3008', w('oye', mas=-0.4), vol=0.2, ini=0.8, dur=3.4, fi=0.5, fo=1.3)                    # el avión que oye
sonido('1023', w('él', 1, fin=True, mas=0.42), vol=0.75, ini=0.0, dur=2.6, fo=1.8)              # la onda de Hiroshima llega hasta él (tiembla)
sonido('1023', w('oficina', fin=True, mas=0.42), vol=0.7, ini=0.0, dur=2.6, fo=1.8)             # la de Nagasaki, en la oficina (tiembla)
sonido('2681', w('oficina', fin=True, mas=0.44), vol=0.13, ini=11.77, dur=1.3, fo=0.5)          # y la ventana, que revienta
