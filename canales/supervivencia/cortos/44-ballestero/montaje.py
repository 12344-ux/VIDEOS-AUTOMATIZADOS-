# Montaje del corto 44 de supervivencia, «Cruzó el Atlántico para llegar donde su papá» (Juan Manuel Ballestero, de Porto Santo a Mar del Plata, marzo-junio de 2020): el
# undécimo con el arranque «A este hombre…». Lo que lo distingue: el velero de nueve metros en 3D, con todo el océano debajo (video/maqueta/mar.c), la ruta sobre la Tierra
# (orbita.c) y, encima, los kilómetros que le faltan hasta su papá. Con una zona interior:
#   0–7 gancho → 7–10 el secreto tachado → 10–21 el mundo se encierra: él en una isla, su papá al otro lado → 21–36 sale; Cabo Verde, la luz y la calma → 36–45 la radio, y lo que
#   se imagina → 45–59 el secreto: en el fondo está el barco de su papá, y lo que pasó en 1977 → 59–76 vuelve por él: la ola, el puerto y el abrazo → la pregunta
# Una tensión: ¿llega?, ¿y qué hay en el fondo? A Ballestero y a su papá, siempre de espaldas o de lejos: son personas reales.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
QUIEN = dict(clase='etiqueta', x=80, tam=76)


def clip(id, desde, nombre, puntos=(), **conf):
    """Un plano en 3D (recursos/mar.json o recursos/ruta.json, video/maqueta/maqueta.py) con sus rótulos."""
    p = json.load(open(os.path.join(TRABAJO, 'video', nombre + '.json')))['puntos']
    escena(id, 'clip', desde, clip=nombre, puntos={n: p[n] for n in puntos}, conf=conf)


# --- Los kilómetros hasta su papá, encima del viaje (en línea recta, calculados con las coordenadas de cada sitio)
SALE, LLEGA = w('Tres semanas', mas=-0.12), w('Entra', mas=-0.12)
encima('bajada', 'bajada', SALE, w('Tres días', mas=-0.12), fin=w('puerto', mas=0.0),
       pasos=[[SALE, 0, 8980], [w('Verde', 1), 0.232, 6980], [w('Esa noche'), 0.24, 6910], [w('Y luego'), 0.27, 6740], [w('viento', fin=True), 0.275, 6700], [w('Y qué'), 0.302, 6550], [w('Cuarenta'), 0.302, 6550], [w('Una ola'), 0.73, 2800],
              [w('Lo arregla'), 0.751, 2580], [LLEGA, 0.97, 260], [w('puerto', fin=True), 1, 0]],
       marcas=[[0.232, 'Cabo Verde', w('Cabo', 1)], [1, 'su papá', SALE], [0.751, 'Brasil', w('Brasil')]],
       calla=[[w('Y luego', mas=-0.12), w('Cada noche', mas=-0.12)], [w('Y qué', mas=-0.12), w('Cuarenta', mas=-0.12)]])

# 0–7 s. EL GANCHO Y EL SECRETO TACHADO.
escena('s01', 'gancho', 0, foto='gancho', conf=dict(modo='inicio', cifra='<small>A este hombre</small><br>le cancelaron', tam=152, interlinea=0.98, y=112, linea='el vuelo', tam_linea=204, late=['vuelo', 1, 0.0]))
clip('s02', w('Y cruzó', mas=-0.10), 'cruza', textos=[dict(html='9.000<i> km</i>', clase='grande', x=70, y=150, tam=250, en=['cruzó', 1, 0.12])])
clip('s03', w('solo', 1, mas=-0.10), 'solo', textos=[dict(html='Solo', clase='grande', x=70, y=150, tam=330, en=['solo', 1, 0.05])])
escena('s04', 'foto', w('Su papá', 1, mas=-0.12), foto='padre', conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[dict(html='90', clase='grande', x=70, y=196, tam=400, en=['noventa', 1, 0.0], modo='grande'), dict(html='años', clase='sello', x=76, y=546, tam=150, en=['años', 1, 0.0], modo='sello')]))
escena('s05', 'ficha', w('Y en el', mas=-0.12), fondo='abismo', conf=dict(cab='EN EL FONDO DE ESA RUTA', linea='Hay algo de su papá:', tapada='su barco', tam=230, modo='oculta', en=0.03, fondo_en=0.0, escribe=[['fondo', 1, -0.05], ['papá', 2, 0.0]], barra=['algo', 1, 0.0], late=['papá', 2, 0.1]))

# 10–21 s. EL MUNDO SE ENCIERRA: ÉL EN UNA ISLA Y SU PAPÁ AL OTRO LADO.
escena('s06', 'vuelos', w('Marzo', mas=-0.12), foto='cierra', modo='caen', paso=0.13, n=1)
escena('s07', 'foto', w('Juan', mas=-0.12), foto='velero', conf=dict(camara=[1.0, 1.1, 0, 0], textos=[dict(QUIEN, html='Juan Manuel Ballestero', y=214, en=['Juan', 1, 0.0], modo='aparece'), dict(html='navegante', clase='diario', x=84, y=330, tam=62, en=['Ballestero', 1, 0.1], modo='aparece')]))
clip('s08', w('en una isla', mas=-0.12), 'separa', ('PortoSanto', 'MarDelPlata'), sitios=[dict(punto='PortoSanto', html='Porto Santo<small>Portugal</small>', clase='caja', dx=-180, dy=70, en=['isla', 1, 0.0], sale=['papá', 3, 0.0]), dict(punto='MarDelPlata', html='Mar del Plata<small>Argentina</small>', clase='caja', dx=-190, dy=60, en=['papá', 3, 0.1])],
     anillos=[dict(punto='MarDelPlata', r=44, en=['Argentina', 1, 0.0])])
escena('s09', 'vuelos', w('Ya no hay', mas=-0.12), foto='cierra', modo='ninguno', paso=0, n=1)
clip('s10', w('Pero tiene', mas=-0.12), 'nueve', ('proa', 'popa'), medida=dict(de='popa', a='proa', texto='9 metros', dy=60, tam=140, en=['nueve', 1, 0.0]))

# 21–36 s. SALE. CABO VERDE, LA LUZ Y LA CALMA.
escena('s11', 'foto', w('Le advierten', mas=-0.12), foto='velero', conf=dict(camara=[1.5, 1.62, 0, 0], brillo=0.62, textos=[dict(html='Si sales…', clase='diario', x=80, y=214, tam=80, en=['si', 1, 0.0], modo='escribe'), dict(html='quizá no puedas<br>volver', clase='golpe', x=76, y=330, tam=128, en=['quizá', 1, 0.0], modo='grande')]))
escena('s12', 'foto', w('Y sale', mas=-0.12), foto='salida', conf=dict(camara=[1.42, 1.52, 0, 0], origen='50% 98%', suave=0.75))   # más cerca: él, por encima del subtítulo
clip('s13', SALE, 'cabo', ('CaboVerde',), sitios=[dict(punto='CaboVerde', html='Cabo Verde', clase='caja', dx=60, dy=60, en=['Cabo', 1, 0.0])])
escena('s14', 'foto', w('la policía', mas=-0.12), foto='patrulla', conf=dict(camara=[1.0, 1.14, 0, 0], filtros=[[0.35, 0.12, 'brightness(1.35) saturate(1.5) contrast(1)'], [0.55, 0.3, 'brightness(0.95) saturate(1) contrast(1)'], [1.05, 0.12, 'brightness(1.35) saturate(1.5) contrast(1)'], [1.25, 0.3, 'brightness(0.95) saturate(1) contrast(1)']],
       textos=[dict(html='Prohibido<br>entrar', clase='golpe', x=76, y=206, tam=140, en=['no', 3, 0.0], modo='grande')]))
escena('s15', 'luz', w('Esa noche', mas=-0.12), foto='luz', sitio=[190, 850])
escena('s16', 'foto', w('Y luego', mas=-0.12), foto='calma', conf=dict(camara=[1.18, 1.0, 0, 0], suave=0.9, techo=True, textos=[dict(html='Nada', clase='grande', x=70, y=200, tam=300, en=['nada', 1, 0.0], modo='grande')]))
DIAS = [w('Siete', 1), w('viento', fin=True)]
escena('s17', 'foto', w('Siete', 1, mas=-0.12), foto='calma', conf=dict(camara=[1.5, 1.62, 0, 40], suave=0.9, techo=True, cuenta=dict(etiqueta='<span style="color:#f2ede4">días quieto</span>', x=80, y=214, pasos=[[i + 1, round(0.12 + i * (DIAS[1] - DIAS[0]) / 7, 2)] for i in range(7)])))

# 36–45 s. LA RADIO, Y LO QUE SE IMAGINA.
escena('s18', 'foto', w('Cada noche', mas=-0.12), foto='radio', conf=dict(camara=[1.0, 1.12, 0, 0], textos=[dict(html='«Murieron mil»', clase='diario', x=80, y=230, tam=66, en=['Murieron', 1, 0.0], modo='escribe')]))
escena('s19', 'foto', w('Y él no', mas=-0.12), foto='radio', conf=dict(camara=[1.42, 1.5, 0, 0], brillo=0.7, pulso=5, filtros=[[['nadie', 1, 0.0], 0.4, 'brightness(0.34) saturate(0.7) contrast(1)']]))
escena('s20', 'foto', w('Llega', mas=-0.12), foto='pasto', conf=dict(camara=[1.0, 1.1, 0, 0]))
escena('s21', 'foto', w('Solo el', mas=-0.12), foto='pasto', conf=dict(camara=[1.4, 1.52, 0, 0], filtros=[[0.0, 0.8, 'brightness(0.75) saturate(0.5) contrast(1)']]))

# 45–59 s. EL SECRETO: EN EL FONDO, EL BARCO DE SU PAPÁ.
# La bajada en 3D llega a oscuras, y ahí se enciende el pecio (una plancha: el del 3D se quedaba corto al lado)
clip('s22', w('Y qué', mas=-0.12), 'fondo', techo=False)
escena('s22b', 'foto', w('El barco', mas=-0.10), foto='pecio', conf=dict(camara=[1.0, 1.12, 0, 0], brillo=0.05, filtros=[[['barco', 1, -0.12], 0.4, 'brightness(1.12) saturate(1) contrast(1)']],
       textos=[dict(html='El barco de', clase='golpe', x=76, y=206, tam=150, en=['barco', 1, 0.0], modo='grande'), dict(html='su papá', clase='sello', x=76, y=356, tam=190, en=['papá', 4, 0.0], modo='sello')]))
escena('s23', 'foto', w('En mil', mas=-0.12), foto='incendio', conf=dict(camara=[1.34, 1.46, 0, 0], origen='50% 100%', pulso=5, textos=[dict(html='1977', clase='grande', x=70, y=196, tam=340, en=['novecientos', 1, 0.0], modo='grande')]))
clip('s24', w('ahí', mas=-0.12), 'ahi', ('Pecio', 'CaboVerde'), sitios=[dict(punto='CaboVerde', html='Cabo Verde', dx=-430, dy=-40, en=['Cabo', 2, 0.0]), dict(punto='Pecio', html='ahí', clase='caja', tam=110, dx=90, dy=-60, en=['ahí', 1, 0.0])], anillos=[dict(punto='Pecio', r=60, en=['ahí', 1, 0.0])])
escena('s25', 'foto', w('Él y veinte', mas=-0.12), foto='bote', conf=dict(camara=[1.42, 1.54, 0, 0], origen='50% 100%', techo=True, suave=0.9, pulso=6, textos=[dict(html='2 días', clase='golpe', x=76, y=206, tam=200, en=['dos', 2, 0.0], modo='grande'), dict(html='en un bote', clase='sello', x=76, y=410, tam=130, en=['dos', 2, 0.12], modo='sello')]))
escena('s26', 'foto', w('Y volvió', mas=-0.12), foto='nino', conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, suave=0.9, textos=[dict(html='4 años', clase='golpe', x=76, y=206, tam=180, en=['cuatro', 1, 0.0], modo='grande')]))

# 59–76 s. VUELVE POR ÉL.
escena('s27', 'foto', w('Cuarenta', mas=-0.12), foto='timon', conf=dict(camara=[1.68, 1.56, 0, 0], origen='50% 0%', techo=True, suave=0.9, textos=[dict(html='43 años', clase='golpe', x=76, y=206, tam=170, en=['Cuarenta', 1, 0.0], modo='grande'), dict(html='después', clase='sello', x=76, y=380, tam=130, en=['después', 2, 0.0], modo='sello')]))
clip('s28', w('Una ola', mas=-0.12), 'tumba', temblores=[['rompe', 1, 0.05]])
escena('s29', 'foto', w('frente', mas=-0.12), foto='ola', conf=dict(camara=[1.12, 1.24, 0, 0], origen='50% 98%', suave=0.6, pulso=14, textos=[dict(html='Brasil', clase='sello', x=76, y=214, tam=130, en=['Brasil', 1, 0.0], modo='sello')]))
escena('s30', 'foto', w('Lo arregla', mas=-0.12), foto='gancho', conf=dict(camara=[1.3, 1.16, 0, 0], pulso=8))
clip('s31', w('Ochenta', mas=-0.12), 'llega', textos=[dict(html='85', clase='grande', x=70, y=196, tam=380, en=['Ochenta', 1, 0.05]), dict(html='días', clase='sello', x=76, y=530, tam=150, en=['días', 3, 0.0])])
escena('s32', 'foto', LLEGA, foto='puerto', conf=dict(camara=[1.36, 1.46, 0, 0], origen='50% 100%', suave=0.8, textos=[dict(html='Mar del Plata', clase='golpe', x=76, y=206, tam=118, en=['puerto', 1, 0.0], modo='grande')]))
escena('s33', 'foto', w('Tres días', mas=-0.12), foto='espera', conf=dict(camara=[1.38, 1.46, 0, 0], origen='62% 100%', techo=True, suave=0.8, cuenta=dict(etiqueta='<span style="color:#f2ede4">días más a bordo</span>', x=80, y=214, pasos=[[1, ['Tres', 3, 0.0]], [2, ['más', 1, 0.0]], [3, ['bordo', 1, 0.0]]])))
escena('s34', 'foto', w('Y por fin', mas=-0.12), foto='abrazo', conf=dict(camara=[1.0, 1.14, 0, 0], origen='50% 60%'))
escena('s35', 'gancho', w('Y tú', mas=-0.12), foto='gancho', conf=dict(modo='vuelta', cifra='¿Por quién<br>cruzarías<br>un océano?', tam=196, interlinea=0.99, y=150, linea='', en_cifra=['quién', 1, -0.14], en_linea=['quién', 1, 0.0]))
DURACION = w('océano', fin=True, mas=1.3)

sin_subtitulos(0, w('Y cruzó', mas=-0.12))              # el gancho
sin_subtitulos(w('El barco', mas=-0.12), w('En mil', mas=-0.14))    # el rótulo dice lo mismo
sin_subtitulos(w('Y tú', mas=-0.14), DURACION)           # la pregunta

# --- EL SONIDO. El mar, solo donde hay mar; en la calma («nada») se calla casi todo. La puerta, la sirena de la patrulla, la radio y el fuego, en las pausas de la voz.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('ruta', mas=0.0), 0.085), (w('papá', 2, fin=True), 0.03), (w('Marzo'), 0.08), (w('volver'), 0.05), (w('sale', fin=True), 0.085), (w('oscuridad'), 0.06), (w('marinero'), 0.05), (w('nada'), 0.024),
               (w('viento', fin=True), 0.024), (w('radio'), 0.05), (w('nadie', 1, fin=True), 0.05), (w('crecido', fin=True), 0.038), (w('fondo', 2), 0.046), (w('papá', 4), 0.046), (w('papá', 4, fin=True), 0.03), (w('novecientos'), 0.075),
               (w('bote', fin=True), 0.07), (w('casa', 2, fin=True), 0.04), (w('hijo', 1), 0.06), (w('Cuarenta'), 0.08), (w('él', 3, fin=True), 0.09), (w('sigue', 2, fin=True), 0.08), (w('Ochenta'), 0.085), (w('virus', fin=True), 0.05),
               (w('fin'), 0.05), (w('papá', 5), 0.1), (w('papá', 5, fin=True, mas=0.4), 0.1), (w('tú', fin=True), 0.03), (w('océano', fin=True), 0.085), (DURACION - 0.1, 0.085)])
sonido('2570', 0.0, vol=0.11, ini=6.0, dur=3.6, fi=0.03, fo=0.6)                                               # el mar
sonido('1023', w('solo', 1, fin=True, mas=0.0), vol=0.242, dur=0.8, fo=0.5)                                    # solo
sonido('3211', w('papá', 2, fin=True, mas=0.02), vol=0.26, ini=0.2, dur=0.6, fi=0.04, fo=0.15)                # el secreto: un casco que cruje
sonido('1501', w('encierra', fin=True, mas=0.0), vol=0.135, dur=0.45, fo=0.15)                                 # el mundo se encierra
sonido('1448', w('sale', fin=True, mas=-0.05), vol=0.10, ini=30.0, dur=w('policía') - w('sale', fin=True), fi=0.1, fo=0.6)      # el agua contra el casco
sonido('0261', w('entrar', fin=True, mas=-0.02), vol=0.058, ini=0.5, dur=0.55, fi=0.03, fo=0.2)                # la patrulla
sonido('0155', w('oscuridad'), vol=0.12, ini=9.0, dur=1.3, fi=0.3, fo=0.5)                                    # la noche
sonido('3420', w('viento', fin=True, mas=0.02), vol=0.2, ini=0.2, dur=0.5, fi=0.05, fo=0.15)                  # sin viento: solo cruje el velero
sonido('0313', w('radio', mas=-0.1), vol=0.06, ini=0.3, dur=1.1, fi=0.1, fo=0.1)                              # la radio
sonido('0313', w('mil', 2, fin=True, mas=0.0), vol=0.2, ini=1.6, dur=0.45, fi=0.03, fo=0.12)
sonido('1023', w('papá', 4, fin=True, mas=0.0), vol=0.261, dur=0.9, fo=0.5)                                    # el barco de su papá
sonido('3211', w('papá', 4, fin=True, mas=0.1), vol=0.2, ini=0.8, dur=0.55, fi=0.05, fo=0.15)
sonido('0987', w('incendió', mas=-0.2), vol=0.5, ini=0.7, dur=2.7, fi=0.2, fo=0.4)                            # el incendio
sonido('2570', w('él', 3, fin=True, mas=-0.1), vol=0.15, ini=293.2, dur=2.7, fi=0.3, fo=0.8)                  # la ola
sonido('1521', w('Brasil', fin=True, mas=-0.02), vol=0.11, ini=0.30, dur=0.6, fi=0.02, fo=0.3)
sonido('3507', w('navegar', fin=True, mas=0.0), vol=0.09, ini=0.4, dur=0.55, fi=0.05, fo=0.2)                 # el puerto
sonido('2570', DURACION - 1.5, vol=0.11, ini=4.5, dur=1.5, fi=0.7, fo=0.03)                                   # y el mar vuelve, para empalmar con el principio
