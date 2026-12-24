# Montaje del corto 45 de supervivencia, «Se le cayeron las plantas de los pies» (Douglas Mawson, Antártida, de diciembre de 1912 a febrero de 1913): el duodécimo con el
# arranque «A este hombre…». Lo que lo distingue: las tres siluetas que cuentan encima quién queda, la grieta en 3D (video/maqueta/grieta.c) y el pie dibujado a tinta. Con una
# zona interior:
#   0–10,6 gancho y la pregunta tachada → 10,6–25 tres hombres; la grieta se traga a Ninnis → 25–42 quedan dos, los perros, queda uno, y 160 km → 42–52 las plantas de los pies →
#   52–63 colgado sobre el abismo: trepa, el borde se rompe y vuelve a trepar → 63–69 la base… y el barco que se va → 69–77 corren, y la pregunta → otro paso
# Una tensión: ¿llega?, ¿y qué le preguntaron? Ni caras, ni agonía, ni burla: a Ninnis se lo traga el hielo fuera de cuadro y Mertz es una cruz en la nieve.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))


def clip(id, desde, nombre, **conf):
    """Un plano de la grieta en 3D (recursos/grieta.json, video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', nombre + '.json')))['puntos']
    escena(id, 'clip', desde, clip=nombre, puntos={n: p[n] for n in ('abismo',)}, conf=conf)


# --- Los tres, encima: quién queda. Mawson, en medio.
EQUIPO, PUENTE, PREGUNTA, VUELTA = w('Dáglas', mas=-0.12), w('Cruza', mas=-0.12), w('Cuál', mas=-0.12), w('¿Tú', mas=-0.12)
encima('tres', 'tres', EQUIPO, VUELTA, sitios=[[EQUIPO, 540, 540, 1.7, 180], [PUENTE, 880, 330, 0.72, 92], [w('Lo miran', mas=-0.12), 880, 330, 0.72, 92], [PREGUNTA, 540, 1420, 2.0, 165]],
       nombres=[EQUIPO, PUENTE], enciende=[w('dos', 1), w('Dáglas', 1), w('compañeros', 1)], apaga=[w('ya no está'), None, w('muere')], vuelven=PREGUNTA,
       turno=[[w('Cuál'), 0], [w('los tres'), 1], [w('tres', 1), 2], [w('eres'), 9], [w('eres', fin=True, mas=0.2), 0], [w('eres', fin=True, mas=0.4), 1], [w('eres', fin=True, mas=0.6), 2], [w('eres', fin=True, mas=0.8), 9]],
       calla=[[w('y las plantas', mas=-0.12), w('Se las vuelve', mas=-0.12)], [w('Y encima', mas=-0.12), w('Un mes', mas=-0.12)]])

# 0–10,6 s. EL GANCHO Y LA PREGUNTA TACHADA.
escena('s01', 'gancho', 0, foto='gancho', conf=dict(modo='inicio', cifra='<small>A este hombre<br>se le cayeron</small><br>las plantas', tam=200, interlinea=0.98, y=104, linea='de los pies', tam_linea=184, late=['pies', 1, 0.0]))
escena('s02', 'pie', w('Se las volvió', mas=-0.12), modo='vuelve')
escena('s03', 'foto', w('y siguió', mas=-0.12), foto='camina', conf=dict(camara=[1.0, 1.12, 0, 0], suave=0.9, pulso=6))
escena('s04', 'ficha', w('Y cuando', mas=-0.12), fondo='silueta', conf=dict(cab='AL LLEGAR, LE PREGUNTARON', linea='Una sola pregunta:', tapada='¿Cuál de los<br>tres eres?', tam=160, modo='oculta', en=0.03, fondo_en=0.0, escribe=[['cuando', 1, 0.0], ['hicieron', 1, 0.0]], barra=['pregunta', 1, 0.0], late=['dice', 1, 0.0]))

# 10,6–25 s. TRES HOMBRES. LA GRIETA.
escena('s05', 'foto', w('Antártida', mas=-0.12), foto='equipo', conf=dict(camara=[1.0, 1.08, 0, 0], techo=True, suave=0.9, textos=[dict(html='1912', clase='grande', x=70, y=196, tam=320, en=0.1, modo='grande'), dict(html='Antártida', clase='sello', x=76, y=478, tam=130, en=0.05, modo='sello')]))
escena('s06', 'foto', EQUIPO, foto='equipo', conf=dict(camara=[1.26, 1.38, 0, 0], origen='50% 20%', suave=0.9, techo=True))
clip('s07', PUENTE, 'puente', textos=[dict(html='La nieve<br>la tapa', clase='golpe', x=76, y=206, tam=130, en=['Cruza', 1, 0.05])], suave=0.9)
escena('s08', 'foto', w('Mira', mas=-0.12), foto='ninnis', conf=dict(camara=[1.24, 1.42, 0, 0], origen='50% 100%', suave=0.9))
escena('s09', 'foto', w('ya no está', mas=-0.03), foto='ninnis_vacia', conf=dict(camara=[1.42, 1.48, 0, 0], origen='50% 100%', suave=0.35))
escena('s10', 'foto', w('Se lo tragó', mas=-0.12), foto='hueco', conf=dict(camara=[1.1, 1.46, 0, 0], origen='50% 100%', suave=0.7))
clip('s11', w('Con los', mas=-0.12), 'traga', techo=True, textos=[dict(html='Los perros', clase='golpe', x=76, y=206, tam=140, en=['perros', 2, 0.0], tacha=['perros', 2, 0.35]), dict(html='La tienda', clase='golpe', x=76, y=350, tam=140, en=['tienda', 1, 0.0], tacha=['tienda', 1, 0.3]),
     dict(html='La comida', clase='golpe', x=76, y=494, tam=140, en=['comida', 1, -0.05], tacha=['comida', 1, 0.3])])

# 25–42 s. QUEDAN DOS. QUEDA UNO.
escena('s12', 'foto', w('Lo llaman', mas=-0.12), foto='llaman', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, suave=0.9, textos=[dict(html='3 horas', clase='golpe', x=76, y=206, tam=190, en=['horas', 1, 0.0], modo='grande')], filtros=[[['Nadie', 1, 0.0], 0.6, 'brightness(0.72) saturate(0.55) contrast(1)']]))
escena('s13', 'foto', w('Quedan dos', mas=-0.12), foto='llaman', conf=dict(camara=[1.55, 1.62, 0, 0], brillo=0.72, suave=0.9, textos=[dict(html='Quedan<br>2', clase='golpe', x=76, y=206, tam=206, en=0.12, modo='grande')]))
escena('s14', 'regreso', w('A quinientos', mas=-0.12), hielo=MAPA['hielo'], ruta=MAPA['ruta'], de=0, a=500, en='quinientos', aqui='Aquí', camara=[526, 690, 1.0, 1.06], muestra=True)
escena('s15', 'foto', w('Para seguir', mas=-0.12), foto='perro', conf=dict(camara=[1.0, 1.12, 0, 0], suave=0.9, filtros=[[['perros', 3, 0.0], 0.5, 'brightness(0.6) saturate(0.5) contrast(1)']]))
escena('s16', 'foto', w('Y enferman', mas=-0.12), foto='carpa', conf=dict(camara=[1.12, 1.27, 0, 0], origen='50% 100%', techo=True, nieve=dict(n=70, vx=-900, vy=160, alfa=0.5), textos=[dict(html='¿El hígado?', clase='golpe', x=76, y=212, tam=128, en=['envenenó', 1, 0.0], modo='grande'), dict(html='demasiada<br>vitamina A', clase='diario', x=80, y=372, tam=60, en=['hígado', 1, 0.0], modo='aparece')]))
escena('s17', 'foto', w('Veinticinco', mas=-0.12), foto='cruz', conf=dict(camara=[1.0, 1.14, 0, 0], suave=0.9, nieve=dict(n=60, vx=-700, vy=200, alfa=0.45), textos=[dict(html='25 días<br>después', clase='golpe', x=76, y=206, tam=150, en=['Veinticinco', 1, 0.05], modo='grande')]))
escena('s18', 'foto', w('Queda uno', mas=-0.12), foto='uno', conf=dict(camara=[1.34, 1.2, 0, 0], techo=True, suave=0.9, textos=[dict(html='Queda<br>1', clase='golpe', x=76, y=206, tam=206, en=0.12, modo='grande')]))
escena('s19', 'regreso', w('Y le faltan', mas=-0.12), hielo=MAPA['hielo'], ruta=MAPA['ruta'], de=500, a=160, en='sesenta', aqui='Mawson', camara=[470, 716, 1.04, 1.32], muestra=False)

# 42–52 s. LAS PLANTAS DE LOS PIES.
escena('s20', 'foto', w('Siente', mas=-0.12), foto='camina', conf=dict(camara=[1.72, 2.05, 0, 0], origen='50% 98%', suave=0.9, pulso=8))
escena('s21', 'foto', w('Se quita', mas=-0.12), foto='calcetin', conf=dict(camara=[1.37, 1.52, 0, 0], origen='50% 0%', suave=0.6))
escena('s22', 'pie', w('y las plantas', mas=-0.12), modo='queda')
escena('s23', 'foto', w('Se las vuelve', mas=-0.12), foto='grasa', conf=dict(camara=[1.0, 1.1, 0, 0], textos=[dict(html='Grasa', clase='golpe', x=76, y=196, tam=156, en=['grasa', 1, 0.0], modo='grande'), dict(html='y vendas', clase='golpe', x=76, y=336, tam=156, en=['vendas', 1, 0.0], modo='grande')]))
escena('s24', 'pie', w('Y encima', mas=-0.12), modo='pares')

# 52–63 s. COLGADO SOBRE EL ABISMO.
clip('s25', w('Días después', n=2, mas=-0.12), 'abre', suave=0.9, temblores=[['abre', 1, 0.0]])
clip('s26', w('Queda colgado', mas=-0.12), 'cuelga', suave=0.7)
clip('s27', w('Trepa', mas=-0.12), 'trepa', suave=0.9)
escena('s28', 'foto', w('Llega al', mas=-0.12), foto='mitones', conf=dict(camara=[1.08, 1.22, 0, 0], origen='50% 100%', suave=0.5, pulso=8))
clip('s29', w('y el borde', mas=-0.12), 'rompe', suave=0.9, temblores=[['rompe', 1, 0.0]])
clip('s30', w('Ya no le', mas=-0.12), 'vencido', suave=0.7)
clip('s31', w('Y vuelve', mas=-0.12), 'otra', suave=0.9)

# 63–69 s. LA BASE… Y EL BARCO QUE SE VA.
escena('s32', 'foto', w('Un mes', mas=-0.12), foto='camina', conf=dict(camara=[1.14, 1.22, 0, 0], origen='50% 0%', suave=0.9, textos=[dict(html='1 mes', clase='grande', x=70, y=176, tam=280, en=['mes', 1, 0.0], modo='grande'), dict(html='solo', clase='sello', x=76, y=430, tam=140, en=['solo', 1, 0.0], modo='sello')]))
escena('s33', 'foto', w('Y por fin', mas=-0.12), foto='base', conf=dict(camara=[1.04, 1.24, 0, 0], origen='50% 100%', suave=0.7))
escena('s34', 'foto', w('y su barco', mas=-0.12), foto='barco', conf=dict(camara=[1.32, 1.17, 0, 0], origen='50% 100%', suave=0.7))
escena('s35', 'foto', w('Se había ido', mas=-0.12), foto='barco', conf=dict(camara=[1.11, 1.02, 0, 0], origen='50% 100%', suave=0.7, techo=True, textos=[dict(html='Unas horas<br>antes', clase='golpe', x=76, y=206, tam=140, en=['unas', 1, 0.0], modo='grande')]))

# 69–77 s. CORREN, Y LA PREGUNTA.
escena('s36', 'foto', w('Unos compañeros', mas=-0.12), foto='corren', conf=dict(camara=[1.0, 1.1, 0, 0], origen='50% 22%', suave=0.6))
escena('s37', 'foto', w('Corren', mas=-0.12), foto='corren', conf=dict(camara=[1.2, 1.34, 0, 0], origen='50% 22%', suave=0.6, pulso=20))
escena('s38', 'foto', w('Lo miran', mas=-0.12), foto='silueta', conf=dict(camara=[1.0, 1.2, 0, 0]))
escena('s39', 'ficha', PREGUNTA, fondo='silueta', conf=dict(cab='AL LLEGAR, LE PREGUNTARON', linea='Una sola pregunta:', tapada='¿Cuál de los<br>tres eres?', tam=160, modo='revela', en=0.0, quita=['Cuál', 1, 0.05], fondo_ya=1.2, sube=110))
escena('s40', 'gancho', VUELTA, foto='gancho', conf=dict(modo='vuelta', cifra='¿Tú habrías<br>dado otro<br>paso?', tam=200, interlinea=0.99, y=150, linea='', en_cifra=['Tú', 1, -0.10], en_linea=['Tú', 1, 0.0]))
DURACION = w('paso', fin=True, mas=1.35)

sin_subtitulos(0, w('Se las volvió', mas=-0.14))         # el gancho
sin_subtitulos(PREGUNTA, DURACION)                       # las dos preguntas

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se calla cuando Ninnis ya no está, cuando nadie contesta, colgado de la cuerda y antes de la pregunta.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('atrás', mas=0.0), 0.085), (w('ya no está'), 0.022), (w('hielo', fin=True), 0.03), (w('mejores'), 0.08), (w('horas', 1), 0.075), (w('Nadie'), 0.024), (w('Quedan dos'), 0.03), (w('quinientos'), 0.08), (w('muere'), 0.08), (w('lado', fin=True), 0.034), (w('Queda uno'), 0.034),
               (w('faltan'), 0.08), (w('suelo'), 0.08), (w('abre'), 0.024), (w('abismo'), 0.03), (w('Trepa'), 0.07), (w('borde', 2), 0.07), (w('rompe'), 0.022), (w('fuerzas'), 0.024), (w('trepar', fin=True), 0.085), (w('aleja'), 0.08), (w('antes'), 0.04), (w('Corren'), 0.085), (w('preguntan'), 0.05), (w('preguntan', fin=True), 0.022),
               (w('eres'), 0.024), (w('eres', fin=True), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, en las pausas de la voz (se ajustan con audio/revisar_mezcla.py). El viento abre y cierra el corto.
sonido('0155', 0.0, vol=0.12, ini=4.0, dur=3.2, fi=0.03, fo=0.9)                                              # el viento
sonido('3363', w('caminando', 1, fin=True, mas=0.0), vol=0.24, ini=1.0, dur=0.55, fi=0.03, fo=0.15)           # pasos en la nieve
sonido('2955', w('perros', 1, fin=True, mas=0.05), vol=0.14, ini=0.0, dur=0.5, fo=0.2)                        # los perros
sonido('2206', w('grieta', fin=True, mas=0.02), vol=0.22, dur=0.5, fo=0.25)                                   # la nieve cruje
sonido('2205', w('está', 1, fin=True, mas=0.03), vol=0.329, dur=0.8, fo=0.4)                                   # se hunde
sonido('1023', w('está', 1, fin=True, mas=0.06), vol=0.194, dur=0.9, fo=0.5)
sonido('0155', w('horas', 1, fin=True, mas=-0.1), vol=0.16, ini=9.0, dur=w('Quedan dos') - w('horas', 1, fin=True) + 0.2, fi=0.2, fo=0.4)      # nadie contesta: el viento
sonido('latido', w('uno', fin=True, mas=0.02), vol=0.094, dur=0.45, fo=0.1)                                    # queda uno
sonido('2205', w('abre', fin=True, mas=-0.03), vol=0.36, dur=0.8, fo=0.35)                                   # el suelo se abre
sonido('1818', w('abre', fin=True, mas=0.02), vol=0.145, ini=0.5, dur=0.8, fo=0.15)                              # y la cuerda corre
sonido('3211', w('abismo', fin=True, mas=0.0), vol=0.26, ini=0.2, dur=0.6, fi=0.05, fo=0.15)                  # cuelga: la cuerda cruje
sonido('2205', w('rompe', fin=True, mas=0.0), vol=0.36, dur=0.8, fo=0.4)                                      # el borde
sonido('1023', w('rompe', fin=True, mas=0.05), vol=0.164, dur=0.8, fo=0.5)
sonido('3211', w('fuerzas', fin=True, mas=0.0), vol=0.22, ini=1.0, dur=0.45, fi=0.05, fo=0.12)
sonido('0261', w('aleja', fin=True, mas=-0.05), vol=0.048, ini=0.5, dur=0.75, fi=0.1, fo=0.35)                 # la sirena del barco
sonido('2890', w('Corren', fin=True, mas=-0.02), vol=0.3, ini=0.0, dur=0.5, fo=0.12)                          # corren
sonido('0155', DURACION - 1.6, vol=0.12, ini=2.4, dur=1.6, fi=0.8, fo=0.03)                                   # el viento vuelve, para empalmar con el principio
