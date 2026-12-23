# Montaje del corto 39 de supervivencia, «Sobrevivió al Niágara y lo mató una cáscara de naranja» (Bobby Leach, 25 de julio de 1911): el octavo con el
# arranque «A este hombre…». Lo que lo distingue: la caída de 51 metros dura en pantalla lo que dura de verdad (3,2 s), los golpes que le contestan
# desde dentro del barril se ven y se oyen, y el secreto tachado es lo que lo mató. Con una zona interior:
#   0–6 gancho → 6–9 el secreto tachado → 9–17 quién es → 17–31 quiere ser el primero (y no lo es) → 31–45 el barril, el río y la caída → 45–66 lo sacan,
#   contesta y recorre el mundo → 66–77 la cáscara → 77–83 las dos caídas, a la misma escala → la pregunta y la imagen del principio
# Una tensión: si no lo mató el Niágara, ¿qué fue? Nada del cuerpo: del accidente, un zapato; de la amputación, una radiografía dibujada.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
CAIDA = json.load(open(os.path.join(AQUI, 'recursos', 'caida.json')))
QUIEN = dict(clase='etiqueta', x=80, tam=76)
CAE = w('metros', 1, mas=-0.04) - 2.0         # el salto: 41,66 s; el barril toca el agua 3,36 s después
AGUA = CAE + CAIDA['antes'] + CAIDA['cae']
TOC = [w('martillo', fin=True, mas=d) for d in (0.10, 0.46, 0.82)]          # los tres martillazos, en la pausa
RESPONDE = [w('contestan', fin=True, mas=d) for d in (0.10, 0.42, 0.74)]    # y la respuesta, un poco más deprisa: el tercero tiene que dar tiempo a leerse

# 0–6 s. EL GANCHO.
escena('s01', 'gancho', 0, foto='gancho', conf=dict(modo='inicio', camara=[1.1, 0, -20], cifra='<small>A este hombre</small><br>no lo mató', tam=178, interlinea=0.98, y=206, linea='el Niágara', tam_linea=196, late=['Niágara', 1, 0.0]))
escena('s02', 'borde', w('Se tiró', mas=-0.12))
escena('s03', 'remolino', w('dentro', 1, mas=-0.10), foto='remolino', centro=[542, 992], minutos=False, golpe=[], gira=30, zoom=[1.24, 1.12])
escena('s04', 'foto', w('Y salió', mas=-0.12), foto='sale', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[
    dict(html='Y salió', clase='golpe', x=76, y=206, tam=200, en=['salió', 1, -0.08], modo='grande'), dict(html='vivo', clase='sello', x=76, y=394, tam=230, en=['vivo', 1, -0.04], modo='sello')]))
# 6–9 s. EL SECRETO TACHADO.
escena('s05', 'ficha', w('Lo mató', 2, mas=-0.12), fondo='tumba', conf=dict(cab='LO QUE LO MATÓ', linea='Quizá está en tu cocina.', tapada='una cáscara<br>de naranja', tam=158, modo='oculta', en=0.03, fondo_en=0.0,
       escribe=[['algo', 1, 0.1], ['cocina', 1, 0.0]], barra=['mató', 2, 0.0], late=['cocina', 1, -0.05]))

# 9–17 s. QUIÉN ES.
escena('s06', 'mapa', w('Mil', mas=-0.12), conf=dict(camara=[[540, 800, 1.1], [MAPA['niagara'][0] + 20, MAPA['niagara'][1] - 4, 6.0]], va=[0.0, 1.2], capas=[['resto', MAPA['canada']], ['resto', MAPA['eeuu']], ['agua', MAPA['lagos']]],
       nombres=[['CANADÁ', *MAPA['et_canada']], ['EE. UU.', *MAPA['et_eeuu']]], puntos=[dict(xy=MAPA['niagara'], en=0.18, texto='Cataratas del Niágara', lado='abajo')],
       textos=[dict(html='1911', y=206, tam=330, en=0.02)]))
escena('s07', 'foto', w('Bobi', 1, mas=-0.12), foto='barril', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(QUIEN, html='Bobby Leach', y=214, tam=96, en=['Lich', 1, -0.1], modo='aparece'), dict(html='+50 años', clase='sello', x=80, y=338, tam=170, en=['cincuenta', 1, -0.05], modo='sello')]))
escena('s08', 'foto', w('y ha', mas=-0.10), foto='puente', conf=dict(camara=[1.0, 1.14, 0, 40], techo=True, textos=[dict(html='Puentes', clase='golpe', x=76, y=206, tam=230, en=['puentes', 1, -0.05], modo='grande')]))
escena('s09', 'foto', w('globos', mas=-0.08), foto='globo', conf=dict(camara=[1.12, 1.0, 0, 0], techo=True, textos=[dict(html='Globos', clase='golpe', x=76, y=206, tam=230, en=['globos', 1, 0.0], modo='grande')]))
escena('s10', 'foto', w('trampolines', mas=-0.08), foto='circo', conf=dict(camara=[1.0, 1.16, 0, 0], techo=True, textos=[dict(html='Trampolines', clase='golpe', x=76, y=206, tam=178, en=['trampolines', 1, 0.0], modo='grande')]))
# 17–31 s. QUIERE SER EL PRIMERO, y no lo es.
escena('s11', 'alto', w('Ahora quiere', mas=-0.12))
escena('s12', 'foto', w('El primer', 2, mas=-0.12), foto='annie', conf=dict(camara=[1.16, 1.12, 0, 0], brillo=0.2, textos=[
    dict(html='El primer', clase='golpe', x=76, y=300, tam=230, en=['primer', 2, -0.1], modo='grande'), dict(html='¿hombre?', clase='sello', x=76, y=520, tam=214, en=['hombre', 3, -0.04], modo='sello')]))
escena('s13', 'foto', w('porque', mas=-0.12), foto='annie', conf=dict(camara=[1.12, 1.0, 0, 0], brillo=1.0, techo=True, textos=[dict(QUIEN, html='Annie Taylor', y=214, tam=92, en=['Ani', 1, 0.0], modo='aparece')]))
escena('s14', 'foto', w('maestra', mas=-0.10), foto='annie_cerca', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[
    dict(html='63', clase='grande', x=70, y=206, tam=420, en=['sesenta', 1, -0.04], modo='grande'), dict(html='años ese día', clase='sello', x=76, y=578, tam=124, en=['tres', 1, -0.1], modo='sello')]))
escena('s15', 'foto', w('Y al salir', mas=-0.12), foto='canon', conf=dict(camara=[1.0, 1.36, 0, 0], origen='50% 48%', techo=True, destellos=[['cañón', 1, 0.34]], temblores=[['cañón', 1, 0.34]], textos=[
    dict(html='«Prefiero ponerme<br>delante de un cañón»', clase='diario', x=76, y=226, tam=78, en=['Prefiero', 1, -0.05], modo='entra')]))
# 31–45 s. EL BARRIL, EL RÍO Y LA CAÍDA.
escena('s16', 'corte', w('A Bobi', mas=-0.12), modo='amarra')
escena('s17', 'foto', w('Y lo sueltan', mas=-0.12), foto='rio', conf=dict(camara=[1.0, 1.12, 0, -30]))
escena('s18', 'foto', w('Choca', mas=-0.10), foto='roca', conf=dict(camara=[1.18, 1.0, 0, 0], destellos=[['Choca', 1, 0.05]], temblores=[['Choca', 1, 0.05], ['roca', 1, 0.0]]))
escena('s19', 'corte', w('Se abre', mas=-0.10), modo='golpe')
escena('s20', 'foto', w('Y sigue', mas=-0.12), foto='rio_cerca', conf=dict(camara=[1.0, 1.2, 0, 0], origen='50% 30%'))
escena('s21', 'foto', w('En la orilla', mas=-0.12), foto='publico', conf=dict(camara=[1.0, 1.1, 0, 0], filtros=[[['calladas', 1, -0.05], 0.7, 'brightness(0.72) saturate(0.5) contrast(1.05)']]))
escena('s22', 'caida', CAE, datos=CAIDA)
# 45–66 s. LO SACAN, CONTESTA Y RECORRE EL MUNDO.
escena('s23', 'remolino', AGUA, foto='remolino', centro=[542, 992], minutos=False, golpe=['51<i>m</i>', 'en 3,2 segundos'], gira=52, zoom=[1.5, 1.0])
escena('s24', 'remolino', w('y da', mas=-0.10), foto='remolino', centro=[542, 992], minutos=True, golpe=[], gira=120, zoom=[1.0, 1.06])
escena('s25', 'foto', w('Lo sacan', mas=-0.12), foto='cuerda', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s26', 'toc', w('Y un hombre', mas=-0.12), modo='fuera', foto='martillo', golpes=TOC, centro=[400, 1010], zoom=[1.0, 1.1], brillo=1.0)
escena('s27', 'toc', w('Desde adentro', mas=-0.14), modo='dentro', foto='acero', golpes=RESPONDE, centro=[556, 932], zoom=[1.0, 1.3], brillo=0.7)
escena('s28', 'corte', w('Sale con', mas=-0.02), modo='roto')
escena('s29', 'foto', w('Y pide', mas=-0.12), foto='sale', conf=dict(camara=[1.24, 1.12, 0, 40]))
escena('s30', 'foto', w('Pasa seis', mas=-0.12), foto='hospital', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, textos=[dict(html='6 meses', clase='grande', x=76, y=206, tam=290, en=['seis', 1, -0.04], modo='grande')]))
escena('s31', 'foto', w('Y luego', mas=-0.12), foto='gira', conf=dict(camara=[1.0, 1.12, 0, 0]))
# 66–77 s. LA CÁSCARA.
escena('s32', 'foto', w('Quince', mas=-0.12), foto='gira', conf=dict(camara=[1.12, 1.16, 0, 0], brillo=0.4, textos=[dict(html='15 años', clase='grande', x=76, y=300, tam=300, en=['Quince', 1, -0.02], modo='grande'), dict(html='después', clase='sello', x=76, y=560, tam=190, en=['después', 1, -0.06], modo='sello')]))
escena('s33', 'foto', w('camina', mas=-0.12), foto='calle', conf=dict(camara=[1.0, 1.14, 0, 0], techo=True, textos=[dict(QUIEN, html='Auckland, Nueva Zelanda · 1926', y=214, tam=64, en=['calle', 1, 0.0], modo='aparece')]))
escena('s34', 'foto', w('Y se resbala', mas=-0.12), foto='resbala', conf=dict(camara=[1.0, 1.16, 0, 0], temblores=[['resbala', 1, 0.1]]))
escena('s35', 'ficha', w('Con una', 2, mas=-0.12), fondo='naranja', conf=dict(cab='LO QUE LO MATÓ', linea='Quizá está en tu cocina.', tapada='una cáscara<br>de naranja', tam=158, modo='revela', en=0.0, quita=['cáscara', 1, 0.0], fondo_en=0.0, fondo_luz=0.5, sube=150))
escena('s36', 'foto', w('naranja', fin=True, mas=0.12), foto='naranja', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s37', 'pierna', w('Se rompe', mas=-0.12))
escena('s38', 'foto', w('Y dos', mas=-0.12), foto='tumba', conf=dict(camara=[1.0, 1.1, 0, 0]))
# 77–83 s. LAS DOS CAÍDAS, y la pregunta.
escena('s39', 'escala', w('Sobrevivió', mas=-0.12))
escena('s40', 'gancho', w('¿Tú', mas=-0.14), foto='gancho', conf=dict(modo='vuelta', cifra='¿Te habrías<br>metido', tam=190, interlinea=0.96, y=206, linea='ahí?', tam_linea=230, en_cifra=['habrías', 1, -0.14], en_linea=['ese', 1, 0.0]))

DURACION = w('barril?', 5, fin=True, mas=1.6)
sin_subtitulos(0, w('Se tiró', mas=-0.12))                                   # el gancho
sin_subtitulos(w('Y salió', mas=-0.12), w('Lo mató', 2, mas=-0.12))
sin_subtitulos(w('Mil', mas=-0.12), w('Bobi', 1, mas=-0.12))                  # 1911
sin_subtitulos(w('puentes', mas=-0.12), w('Ahora quiere', mas=-0.12))         # puentes, globos, trampolines: ya lo dicen los rótulos, y el subtítulo tapaba al hombre
sin_subtitulos(w('El primer', 2, mas=-0.1), w('porque', mas=-0.12))              # ¿el primer hombre?
sin_subtitulos(w('«Prefiero', mas=-0.1), w('A Bobi', mas=-0.12))              # el cañón
sin_subtitulos(w('calladas', fin=True, mas=0.01), AGUA)                      # la caída
sin_subtitulos(w('Quince', mas=-0.12), w('camina', mas=-0.12))
sin_subtitulos(w('¿Tú', mas=-0.14), DURACION)                                # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se calla con el público y vuelve cuando le contestan; otra vez, cuando resbala.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('once', fin=True, mas=-0.1), 0.085), (w('once', fin=True, mas=0.0), 0.15), (w('Bobi', 1, mas=-0.05), 0.15), (w('Bobi', 1, mas=0.05), 0.085), (w('orilla', mas=0.0), 0.085), (w('calladas', mas=0.0), 0.026), (AGUA, 0.028), (w('flote', mas=0.0), 0.075), (w('martillo', mas=0.0), 0.07), (TOC[0], 0.026), (w('contestan', fin=True, mas=0.0), 0.028),
               (w('Sale con', mas=0.0), 0.085), (w('Zelanda', fin=True, mas=0.0), 0.085), (w('resbala', mas=0.0), 0.026), (w('Se rompe', mas=0.0), 0.03), (w('muere', mas=0.0), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, en las pausas de la voz (se ajustan con audio/revisar_mezcla.py).
sonido('0219', 0.0, vol=0.11, ini=6.0, dur=w('dentro', 1, mas=-0.1), fi=0.03, fo=0.9)              # la catarata, hasta que el barril pasa el borde
sonido('2363', w('circo', fin=True, mas=0.0), vol=0.10, ini=1.0, dur=0.9, fi=0.05, fo=0.5)         # el circo
sonido('1806', w('cañón', fin=True, mas=0.17), vol=0.21, dur=0.5, fo=0.2)                           # el cañón…
sonido('1807', w('cañón', fin=True, mas=0.22), vol=0.2, dur=0.2)                                    # …y su eco
sonido('3132', w('río', fin=True, mas=-0.1), vol=0.10, ini=2.0, dur=3.3, fi=0.3, fo=0.9)            # el río
sonido('3590', w('roca', fin=True, mas=0.03), vol=0.09, ini=0.14, dur=0.4, fo=0.25)                 # el acero contra la roca
sonido('3515', w('En la orilla', mas=-0.3), vol=0.09, ini=20.0, dur=w('calladas', mas=0.2) - w('En la orilla', mas=-0.3), fi=0.4, fo=0.8)   # el público… se calla
sonido('0219', CAE, vol=0.12, ini=2.0, dur=AGUA - CAE + 0.1, fi=2.4, fo=0.12)                       # la catarata, cada vez más cerca
sonido('1519', AGUA - 0.10, vol=0.13, ini=0.24, dur=0.45, fi=0.02, fo=0.28)                         # el agua
for t in TOC:
    sonido('3589', t - 0.01, vol=0.15, ini=0.12, dur=0.34, fo=0.14)                                # toc, toc, toc
for t in RESPONDE:
    sonido('3589', t - 0.01, vol=0.055, ini=0.12, dur=0.34, fo=0.14)                               # y desde adentro, flojito
sonido('0004', w('cigarro', fin=True, mas=0.0), vol=0.22, ini=0.24, dur=0.5, fo=0.2)                # el cigarro
sonido('2728', w('Quince', mas=-0.3), vol=0.2, ini=4.0, dur=w('resbala', mas=0.1) - w('Quince', mas=-0.3), fi=0.4, fo=0.25)   # la calle
sonido('1801', w('resbala', fin=True, mas=0.02), vol=0.13, dur=0.5, fo=0.2)                         # resbala
sonido('0219', DURACION - 1.5, vol=0.11, ini=4.5, dur=1.5, fi=0.9, fo=0.03)                        # la catarata vuelve, para empalmar con el principio
