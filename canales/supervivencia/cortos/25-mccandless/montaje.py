# Corto 25 de supervivencia · Chris McCandless, «Hacia rutas salvajes» (Alaska, 1992): el segundo de la línea nueva, el de
# demanda probada. Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/25-mccandless
# Vertical y en bucle: «¿Valiente o imprudente?», la pregunta que se queda para los comentarios, cae sobre el primer plano y, al
# volver a empezar, solo cambia el texto (113 DÍAS · SOLO EN ALASKA). El secreto tachado: lo que no llevaba (UN MAPA). El
# mapa es el de verdad (mapa.py: relieve de Copernicus; ríos, senda y cable de OpenStreetMap) y se despliega cuando la voz cuenta
# que el cable estaba a menos de dos kilómetros. McCandless, su familia, quien lo llevó y los cazadores son personas reales:
# nunca de cara, y nada de su cuerpo. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

FICHA = dict(cab='Lo que no llevaba', linea='Podía haberlo salvado:', tapada='Un mapa', tam=230)
VENTISCA = dict(n=110, vx=220, vy=260)
GANCHO = dict(cifra='113 días', tam=300, y=196, unidad='', linea='Solo en Alaska', nieve=VENTISCA)
QUIEN = dict(clase='etiqueta', x=80)
MAPA = json.load(open(os.path.join(AQUI, 'recursos/mapa.json')))


def mapa(id, desde, modo, **p):
    """La hoja (mapa.py): «viaje», «vuelta» y «cable» son los modos de escenas/mapa.html."""
    escena(id, 'mapa', desde, modo=modo, mapa=MAPA, lamina='mapa_papel' if modo == 'cable' else 'mapa_noche', **p)


def renglon(x, y, tam, *palabras):
    """Un renglón escrito a mano: [(texto, palabra de la voz, aparición, desfase)…]."""
    return dict(x=x, y=y, tam=tam, palabras=[[t, round(w(p, n, mas=d), 3)] for t, p, n, d in palabras])


escena('s01', 'gancho', 0, foto='autobus', conf=dict(GANCHO, camara=[1.07, 0, 26], modo='inicio'))
escena('s02', 'ficha', w('Y no', mas=-0.12), fondo='equipo',
       conf=dict(FICHA, modo='oculta', en=0.05, fondo_en=0.0, escribe=[['llevaba', 1, -0.05], ['haberle', 1, 0.0, 'fin']],
                 barra=['algo', 1, -0.05], late=['vida', 1, -0.05]))
escena('s03', 'foto', w('Mil novecientos noventa', mas=-0.12), foto='graduado',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(html='1990', clase='diario', x=80, y=226, tam=110, en=['Mil', 1, -0.05], modo='escribe', duracion=0.4),
           dict(QUIEN, html='Chris McCandless', y=366, tam=72, en=['Cris', 1, -0.05]),
           dict(QUIEN, html='22 años', y=466, en=['veintidós', 1, -0.05])]))
escena('s04', 'foto', w('Regala', mas=-0.12), foto='sobre',
       conf=dict(camara=[1.0, 1.1, 0, 20], textos=[   # la cifra, sobre el buzón: arriba está la farola
           dict(html='24.000 $', clase='golpe', x=76, y=600, tam=250, en=['veinticuatro', 1, -0.05], modo='grande')]))
escena('s05', 'foto', w('Abandona', mas=-0.12), foto='coche_cerca', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True))
escena('s05b', 'foto', w('quema', mas=-0.12), foto='fuego_cerca', conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 60%'))
escena('s05c', 'foto', w('desaparece', mas=-0.12), foto='billetes', conf=dict(camara=[1.12, 1.0, 0, 0], origen='78% 37%', techo=True))   # se abre: él, lejos
escena('s06', 'foto', w('Ni su familia', mas=-0.12), foto='cartas',
       conf=dict(camara=[1.06, 1.14, 0, 20], origen='50% 20%', techo=True, textos=[   # el fajo, siempre por debajo del subtítulo
           dict(QUIEN, html='Sus cartas, devueltas', y=230, tam=64, en=['familia', 1, -0.05])]))
escena('s07', 'foto', w('Dos años', mas=-0.12), foto='carretera',
       conf=dict(camara=[1.0, 1.14, 0, 40], techo=True, nieve=dict(VENTISCA, n=60), textos=[
           dict(html='ABR 1992', clase='diario', x=80, y=230, tam=84, en=['Dos', 1, -0.05], modo='escribe', duracion=0.5)]))
escena('s07b', 'foto', w('Quiere', mas=-0.12), foto='solo_cerca', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, nieve=dict(VENTISCA, n=60)))
escena('s08', 'foto', w('El hombre', mas=-0.12), foto='camioneta', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s08b', 'foto', w('Él dice', mas=-0.12), foto='no_cerca',
       conf=dict(camara=[1.0, 1.06, 0, 0], textos=[dict(html='«No»', clase='golpe', x=76, y=226, tam=260, en=['no', 2, -0.05], modo='grande')]))
escena('s09', 'foto', w('Carga', mas=-0.12), foto='equipo',   # retocada por recortes.py
       conf=dict(camara=[1.0, 1.06, 0, 0], origen='50% 38%', textos=[
           dict(QUIEN, html='Un rifle', y=336, tam=64, en=['rifle', 1, -0.05]),
           dict(QUIEN, html='Libros', x=222, y=1000, tam=64, en=['libros', 1, -0.05]),
           dict(QUIEN, html='4,5 <i class="m">kg</i> de arroz', x=530, y=1000, tam=64, en=['menos', 1, -0.05])]))
mapa('s10', w('Cruza un río', mas=-0.22), 'viaje')
escena('s11', 'foto', w('Será su casa', mas=-0.12), foto='dentro', conf=dict(camara=[1.0, 1.08, 0, 20], techo=True))
escena('s11b', 'foto', w('Come', mas=-0.12), foto='diario_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, cuenta=dict(etiqueta='Día', x=80, y=236, pasos=[
           [5, ['Come', 1, 0.0]], [18, ['caza', 1, 0.0]], [31, ['lee', 1, 0.0]], [46, ['escribe', 1, 0.0]], [67, ['meses', 1, 0.0]]])))
mapa('s12', w('En julio', mas=-0.12), 'vuelta')
escena('s13', 'foto', w('No puede cruzar', mas=-0.12), foto='rio',
       conf=dict(camara=[1.0, 1.12, 0, 30], brillo=0.8, techo=True, lluvia=True, textos=[   # más oscuro: el subtítulo cae sobre la espuma
           dict(html='«Solo.', clase='diario', x=80, y=230, tam=120, en=['Solo', 3, -0.05]),
           dict(html='Asustado»', clase='diario', x=80, y=384, tam=120, en=['Asustado', 1, -0.05])]))
escena('s14', 'foto', w('Vuelve al autobús', mas=-0.12), foto='dentro', conf=dict(camara=[1.12, 1.06, 0, 0], origen='60% 55%', brillo=0.5, techo=True))   # el mismo sitio, a oscuras
escena('s14b', 'foto', w('La comida', mas=-0.12), foto='cuenco_cerca', conf=dict(camara=[1.0, 1.08, 0, 0], origen='50% 50%', techo=True))
escena('s15', 'papel', w('Deja una nota', mas=-0.12), foto='nota',
       conf=dict(camara=[1.0, 1.08, 0, 0], tinta='#1d2430', giro=-1.2, renglones=[
           renglon(205, 505, 200, ('S.O.S.', 'nota', 1, 0.0)),
           renglon(205, 730, 116, ('NECESITO', 'Necesito', 1, -0.05)),
           renglon(205, 858, 116, ('AYUDA.', 'ayuda', 1, -0.05), ('ESTOY', 'Estoy', 1, -0.05)),
           renglon(205, 986, 116, ('DEMASIADO', 'demasiado', 1, -0.05)),
           renglon(205, 1114, 116, ('DÉBIL', 'débil', 1, -0.05), ('PARA', 'para', 1, -0.05)),
           renglon(205, 1242, 116, ('SALIR', 'salir', 1, -0.05))]))
escena('s16', 'foto', w('Nadie pasa', mas=-0.12), foto='soledad_cerca', conf=dict(camara=[1.22, 1.0, 0, 0], origen='50% 55%', techo=True))   # se aleja: la inmensidad
escena('s17', 'papel', w('En un libro', mas=-0.12), foto='libro',
       conf=dict(camara=[1.0, 1.08, 0, 0], origen='40% 45%', tinta='#34323a', giro=-2, velo=w('La', 4, mas=-0.3), renglones=[
           renglon(142, 424, 146, ('La', 'La', 4, -0.05), ('felicidad', 'felicidad', 1, -0.05)),
           renglon(142, 580, 146, ('solo', 'solo', 4, -0.05), ('es', 'es', 1, -0.05), ('real', 'real', 1, -0.05)),
           renglon(142, 736, 146, ('cuando', 'cuando', 1, -0.05), ('se', 'se', 2, -0.05)),
           renglon(142, 892, 146, ('comparte', 'comparte', 1, -0.05))]))
escena('s18', 'foto', w('En septiembre', mas=-0.12), foto='cazadores_cerca',   # de recortes.py
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='6 SEP 1992', clase='diario', x=80, y=230, tam=76, en=['septiembre', 1, -0.05], modo='escribe', duracion=0.6),
           dict(QUIEN, html='24 años', y=344, tam=72, en=['Tenía', 1, -0.05])]))
mapa('s19', w('Se dio', mas=-0.76), 'cable')   # se despliega en la pausa: abierta del todo cuando vuelve la voz
escena('s20', 'ficha', w('Él no llevaba', mas=-0.3), fondo='mapa_papel',
       conf=dict(FICHA, modo='revela', en=0.05, fondo_en=0.0, quita=['ninguno', 1, -0.05]))
escena('s21', 'foto', w('Otros fueron', mas=-0.12), foto='viajeros', conf=dict(camara=[1.0, 1.1, 0, 0], origen='50% 55%', techo=True))
escena('s21b', 'foto', w('Dos se ahogaron', mas=-0.12), foto='mochila',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(html='2 ahogados', clase='golpe', x=76, y=226, tam=200, en=['ahogaron', 1, -0.05], modo='grande')]))
escena('s22', 'foto', w('En dos mil veinte', mas=-0.12), foto='helicoptero_alto',   # de recortes.py
       conf=dict(camara=[1.0, 1.08, 0, -14], origen='50% 45%', textos=[   # la fecha, en el hueco a la izquierda de los cables
           dict(html='18 JUN', clase='diario', x=80, y=664, tam=84, en=['mil', 3, -0.05], modo='escribe', duracion=0.35),
           dict(html='2020', clase='diario', x=80, y=764, tam=84, en=['veinte', 1, 0.0], modo='escribe', duracion=0.25)]))
escena('s23', 'gancho', w('Fue valiente', mas=-0.4), foto='autobus',
       conf=dict(GANCHO, modo='vuelta', cifra='¿Valiente o<br>imprudente?', tam=196, interlinea=0.98, y=176, linea='', en_cifra=['valiente', 1, -0.05]))
DURACION = w('imprudente', fin=True, mas=1.2)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Y no', mas=-0.12))                                      # el gancho
sin_subtitulos(w('Solo', 3, mas=-0.1), w('Vuelve al', mas=-0.12))            # «Solo. Asustado»
sin_subtitulos(w('Deja una', mas=-0.12), w('Nadie pasa', mas=-0.12))         # la nota, escrita en el papel
sin_subtitulos(w('La felicidad', mas=-0.1), w('En septiembre', mas=-0.12))   # la frase del libro
sin_subtitulos(w('Se dio', mas=-0.1), w('Salía', mas=-0.1))                   # los rótulos del mapa dicen lo mismo
sin_subtitulos(w('Él no llevaba', mas=-0.3), w('Otros fueron', mas=-0.12))   # un mapa, revelado en la ficha
sin_subtitulos(w('Fue valiente', mas=-0.4), DURACION)                        # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira en la nota, en el libro y en la revelación.
musica('lecho', 0, DURACION, vol=0.068, fi=0.05, fo=0.1, puntos=[(DURACION - 0.1, 0.068)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('1341', w('quema', mas=-0.35), vol=0.155, ini=0.0, dur=2.0, fi=0.01, fo=0.9)                 # la gasolina que prende, con el corte: arden los billetes
sonido('3132', w('crecido', mas=-0.4), vol=0.2, ini=4.0, dur=2.6, fi=0.5, fo=1.2)                   # el río, crecido
sonido('2797', w('Se dio', mas=-1.13), vol=0.8, ini=0.25, dur=1.5, fi=0.02, fo=0.3)                 # el mapa que se abre, en la pausa
sonido('0264', w('se lo llevaron', mas=-0.3), vol=0.063, ini=0.2, dur=3.2, fi=0.5, fo=1.2)          # el helicóptero
