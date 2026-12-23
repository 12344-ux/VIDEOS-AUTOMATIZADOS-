# Corto 32 de supervivencia · Marcos Rodríguez Pantoja (Sierra Morena, España, 1953–1965): a este hombre lo criaron los lobos.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/32-pantoja
# De la serie «A este hombre…» (cortos 32 a 35). Vertical y en bucle: la pregunta («¿quiénes eran los salvajes?») cae sobre el primer encuadre.
# El hilo: ¿qué fue lo único que le reclamó su padre? Se abre en el segundo 6 y se contesta en el 75, al 84 %: la chaqueta. La chaqueta marrón,
# demasiado grande, la lleva puesta desde la primera vez que se le ve de niño: quien vuelve a mirar el vídeo la encuentra.
# Marcos, siempre de espaldas; los golpes no se ven. Los aullidos son de lobos de verdad (Yellowstone). Retención: ../../../RETENCION.md.
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)
HOMBRE = '<small>A este hombre</small><br>'
FICHA = dict(cab='12 AÑOS DESPUÉS', linea='Su padre le reclamó…', tapada='La<br>chaqueta', tam=196)

escena('s01', 'gancho', 0, foto='gancho',
       conf=dict(modo='inicio', camara=[1.12, 0, 0], cifra=HOMBRE + 'lo criaron', tam=212, y=196, linea='los lobos', tam_linea=212, late=['lobos', 1, -0.05]))
escena('s02', 'foto', w('Vivió', mas=-0.12), foto='arroyo',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(html='12 años', clase='golpe', x=76, y=204, tam=230, en=['doce', 1, -0.05], modo='grande'),
           dict(html='sin hablar con nadie', clase='sello', x=76, y=426, tam=100, en=['sin', 1, -0.22], modo='sello')]))
escena('s03', 'foto', w('Y cuando', mas=-0.12), foto='padre', conf=dict(camara=[1.0, 1.06, 0, 0]))
escena('s04', 'ficha', w('su padre', 1, mas=-0.12), fondo='padre',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_en=0.0, escribe=[['su', 1, 0.0], ['reclamó', 1, 0.3]], barra=['una', 1, -0.1], late=['cosa', 1, 0.0]))
escena('s05', 'foto', w('España', mas=-0.12), foto='nino',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(QUIEN, html='España', y=226, tam=88, en=['España', 1, 0.0]),
           dict(html='1953', clase='golpe', x=76, y=340, tam=190, en=['novecientos', 1, 0.0], modo='grande')]))
escena('s06', 'foto', w('Marcos Rodríguez', mas=-0.12), foto='nino_cerca',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
           dict(QUIEN, html='Marcos Rodríguez Pantoja', y=226, tam=80, en=['Marcos', 1, 0.0]),
           dict(html='7 años', clase='golpe', x=76, y=340, tam=230, en=['siete', 1, -0.05], modo='grande')]))
escena('s07', 'foto', w('Su madre', mas=-0.12), foto='vela', conf=dict(camara=[1.0, 1.06, 0, 0], filtros=[[['murió', 1, 0.05], 0.3, 'brightness(0.35)']]))
escena('s08', 'foto', w('Su madrastra', mas=-0.12), foto='fuera', conf=dict(camara=[1.24, 1.32, 0, 0], origen='50% 100%', lluvia=0.0))   # subida: el subtítulo caía sobre su cabeza
escena('s09', 'foto', w('Y su padre', 1, mas=-0.12), foto='venta',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='Vendido', clase='sello', x=76, y=214, tam=230, en=['vende', 1, -0.05], modo='sello')]))
escena('s10', 'foto', w('Lo mandan', mas=-0.12), foto='cabras',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(QUIEN, html='Sierra Morena', y=226, tam=88, en=['sierra', 2, -0.05]),
           dict(html='300 cabras', clase='golpe', x=76, y=340, tam=200, en=['trescientas', 1, -0.05], modo='grande')]))
escena('s11', 'foto', w('con un viejo', mas=-0.12), foto='cabras_cerca', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s12', 'foto', w('El viejo', mas=-0.12), foto='fuego', conf=dict(camara=[1.0, 1.1, 0, 0], destellos=[['fuego', 1, 0.0]]))
escena('s13', 'foto', w('Un día sale', mas=-0.12), foto='pastor_va',
       conf=dict(camara=[1.0, 1.05, 0, 0], suave=0.5, niebla=dict(en=['cazar', 1, 0.1], hasta=['vuelve', 1, 0.1], alfa=0.97, tono=['126, 138, 138', '66, 75, 78'])))
escena('s14', 'foto', w('Marcos no', mas=-0.12), foto='solo',
       conf=dict(camara=[1.6, 1.12, 0, 0], origen='50% 100%', techo=True, textos=[dict(html='Solo', clase='golpe', x=76, y=204, tam=290, en=['solo', 1, -0.05], modo='grande')]))
escena('s15', 'foto', w('Una tormenta', mas=-0.12), foto='tormenta', conf=dict(camara=[1.0, 1.1, 0, 0], lluvia=0.0, destellos=[['tormenta', 1, 0.1]]))
escena('s16', 'foto', w('Adentro', 1, mas=-0.12), foto='cachorros',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='Cachorros<br>de lobo', clase='golpe', x=76, y=204, tam=150, en=['cachorros', 1, -0.05], modo='grande')]))
escena('s17', 'foto', w('Se duerme', mas=-0.12), foto='duerme', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s18', 'ojos', w('Y entonces', mas=-0.12), modo='madre', primero=0)
escena('s19', 'foto', w('La loba', mas=-0.12), foto='loba', conf=dict(camara=[1.0, 1.12, 0, 0], temblores=[['gruñe', 1, 0.0]]))
escena('s20', 'foto', w('Pero le', mas=-0.12), foto='carne', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s21', 'foto', w('y le lame', mas=-0.12), foto='lame', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s22', 'foto', w('Esa es', mas=-0.12), foto='panza',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='«La única mamá', clase='golpe', x=76, y=204, tam=118, en=['única', 1, -0.05], modo='grande'),
           dict(html='que reconozco»', clase='golpe', x=76, y=320, tam=118, en=['que', 1, -0.05], modo='grande')]))
escena('s23', 'foto', w('¿Suena', mas=-0.12), foto='grabadora',
       conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[
           dict(html='¿Un cuento?', clase='golpe', x=76, y=204, tam=190, en=['cuento', 1, -0.05], modo='grande', sale=['seis', 1, -0.25]),
           dict(html='6 meses', clase='golpe', x=76, y=204, tam=230, en=['seis', 1, -0.05], modo='grande')]))
escena('s24', 'foto', w('Su historia', mas=-0.12), foto='grabadora_cerca',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='nunca cambió', clase='sello', x=76, y=214, tam=156, en=['nunca', 1, 0.0], modo='sello')]))
escena('s25', 'foto', w('Pasan doce', mas=-0.12), foto='manada',
       conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[dict(html='12 años', clase='golpe', x=76, y=204, tam=250, en=['doce', 2, -0.05], modo='grande')]))
escena('s26', 'foto', w('Anda descalzo', mas=-0.12), foto='pies', conf=dict(camara=[1.0, 1.08, 0, 0]))
escena('s27', 'foto', w('caza y', mas=-0.12), foto='aulla',
       conf=dict(camara=[1.0, 1.08, 0, 0], textos=[dict(html='Hablar', clase='golpe', x=150, y=360, tam=290, color='#0b0a09', en=['olvida', 1, -0.45], modo='borra', duracion=0.9)]))
escena('s28', 'foto', w('Un día lo', mas=-0.12), foto='guardias',
       conf=dict(camara=[1.0, 1.32, 0, 0], origen='51% 45%', techo=True, textos=[
           dict(html='1965', clase='golpe', x=76, y=204, tam=290, en=['día', 2, -0.05], modo='grande')]))
escena('s29', 'foto', w('Se lo llevan', mas=-0.12), foto='amarrado', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s30', 'papel', w('Unas monjas', mas=-0.12), foto='monja',
       conf=dict(camara=[1.0, 1.06, 0, 0], tinta='#efeade', giro=0, mezcla='screen', suave=True, renglones=[
           dict(x=470, y=292, tam=150, palabras=[['Mi', w('le enseñan')], ['mamá', w('enseñan', mas=0.1)]]),
           dict(x=470, y=452, tam=150, palabras=[['me', w('a hablar')], ['mima', w('hablar', 3)]])]))
escena('s31', 'foto', w('Oye una', mas=-0.12), foto='radio', conf=dict(camara=[1.0, 1.1, 0, 0], brillo=1.35))
escena('s32', 'foto', w('y la rompe', mas=-0.12), foto='radio_rota', conf=dict(camara=[1.12, 1.0, 0, 0], temblores=[['rompe', 1, 0.0]]))
escena('s33', 'radio', w('quería salvar', mas=-0.12))
escena('s34', 'foto', w('Y la gente', mas=-0.12), foto='monedas',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
           dict(html='Lo engaña', clase='golpe', x=76, y=196, tam=106, en=['engaña', 1, -0.05], modo='grande'),
           dict(html='le roba', clase='sello', x=76, y=990, tam=138, en=['le', 8, -0.05], modo='sello')]))
escena('s35', 'foto', w('burla', 1, mas=-0.14), foto='bar',
       conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='se burla', clase='golpe', x=76, y=184, tam=176, en=0.02, modo='grande')]))
escena('s36', 'foto', w('¿Y su', 2, mas=-0.12), foto='padre',
       conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='12 años después', clase='golpe', x=76, y=210, tam=150, en=['después', 1, -0.05], modo='grande')]))
escena('s37', 'ficha', w('solo le', mas=-0.12), fondo='padre',
       conf=dict(FICHA, modo='oculta', en=0.03, fondo_en=0.0, escribe=[0.0, 0.05], barra=0.0, late=['cosa', 2, 0.0]))
escena('s38', 'ficha', w('que había', mas=-0.12), fondo='padre', conf=dict(FICHA, modo='revela', en=0.0, fondo_fijo=1.0, quita=['chaqueta', 1, -0.1]))
escena('s39', 'foto', w('chaqueta', 1, fin=True, mas=0.22), foto='chaqueta', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s40', 'foto', w('Marcos vuelve', mas=-0.12), foto='viejo', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s41', 'ojos', w('lobos', 2, fin=True, mas=0.10), modo='ladera', primero=0.45)
escena('s42', 'foto', w('Decía que', mas=-0.12), foto='viejo_cerca',
       conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[dict(html='No olía a lobo', clase='golpe', x=76, y=210, tam=168, en=['que', 4, -0.08], modo='grande')]))
escena('s43', 'ojos', w('Olía a', 2, mas=-0.12), modo='apaga', primero=0)
escena('s44', 'gancho', w('Entonces', 2, mas=-0.12), foto='gancho',
       conf=dict(modo='vuelta', cifra='¿Quiénes<br>eran', tam=212, interlinea=0.99, y=196, linea='los salvajes?', tam_linea=146, en_cifra=['quiénes', 1, -0.1], en_linea=['salvajes', 1, -0.3]))
DURACION = w('salvajes', fin=True, mas=1.6)

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Vivió', mas=-0.12))                                     # el gancho
sin_subtitulos(w('quiénes', mas=-0.2), DURACION)                             # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira con los ojos de la madre y antes de la chaqueta.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('ellos', fin=True), 0.085), (w('Y entonces', mas=0.0), 0.034), (w('gruñe', fin=True), 0.034), (w('carne', fin=True), 0.085),
               (w('cosa', 2, mas=0.0), 0.085), (w('cosa', 2, fin=True), 0.036), (w('chaqueta', 1, fin=True), 0.036), (w('Marcos vuelve'), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('aullido_uno', 0.0, vol=0.135, ini=1.05, dur=3.0, fi=0.1, fo=0.9)                                  # el aullido de lejos, con el gancho
sonido('0740', w('tormenta', mas=-0.05), vol=0.20, ini=5.9, dur=1.75, fi=0.02, fo=0.6)                    # el trueno, con el fogonazo
sonido('grunido', w('madre', 2, fin=True, mas=0.06), vol=0.135, ini=0.35, dur=1.55, fi=0.08, fo=0.4)       # gruñe en lo oscuro, antes de que se la vea
sonido('aullido_dos', w('amarrado', fin=True, mas=-0.05), vol=0.125, ini=1.35, dur=1.65, fi=0.12, fo=0.5)  # se lo llevan aullando
sonido('1121', w('rompe', mas=0.06), vol=0.20, dur=0.9, fo=0.4)                                           # la radio, contra el suelo
sonido('aullido_uno', w('lobos', 2, fin=True, mas=0.02), vol=0.21, ini=1.0, dur=3.1, fi=0.1, fo=1.0)      # le contestan, en la pausa…
sonido('manada', w('contestan', mas=0.1), vol=0.2, ini=2.0, dur=2.2, fi=0.3, fo=1.0)                      # …y se suma la manada
