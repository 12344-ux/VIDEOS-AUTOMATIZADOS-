# Montaje del corto 38 de supervivencia, «Saltó sin paracaídas» (Nicholas Alkemade, artillero de cola de un Lancaster, 24 de marzo de 1944): el séptimo con
# el arranque «A este hombre…». Lo que lo distingue: el corto dura lo que la caída. Un altímetro baja en el borde durante todo el vídeo (5.486 m en el primer
# fotograma, 0 en el último) y la voz lo descubre al final («Lo mismo que este video»). Con una zona interior:
#   0–7 gancho → 7–9,5 el secreto tachado → 9,5–22 quién es y por qué el paracaídas no va con él → 22–39 el ataque, la puerta y la elección → 39–47 la caída,
#   sin música → 47–62 el hueco, las ramas y la nieve → 62–77 no le creen: «busquen mi avión», y se destapa el secreto → 78–85 los cuatro que no volvieron y
#   lo que dura una caída así → la pregunta y la imagen del principio
# Una tensión: ¿cómo se sobrevive a eso, y quién te lo va a creer? A Alkemade, de espaldas, de lejos o tapado por la máscara. De los que murieron, solo la cuenta.
import json
import math
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()
MAPA = json.load(open(os.path.join(AQUI, 'recursos', 'mapa.json')))
QUIEN = dict(clase='etiqueta', x=80, tam=76)
DURACION = w('saltado', fin=True, mas=1.5)


def caida(dura, h0=5486.0, paso=0.01):
    """La altura cada 0,5 s de quien cae desde h0 metros y tarda `dura` segundos: gravedad y aire, más fino arriba (cálculo propio). El único dato que se
    ajusta es la velocidad límite a nivel del mar: sale de unos 200 km/h, la de un cuerpo que cae de espaldas."""
    def cae(v0):
        h, v, t, tabla = h0, 0.0, 0.0, []
        while h > 0 and t < 200:
            if len(tabla) <= t * 2 + 1e-6:
                tabla.append(round(h))
            v += (9.81 - 9.81 * (v / v0) ** 2 * math.exp(-h / 8500)) * paso
            h -= v * paso
            t += paso
        return t, tabla
    a, b = 40.0, 80.0
    for _ in range(40):
        v0 = (a + b) / 2
        a, b = (v0, b) if cae(v0)[0] > dura else (a, v0)
    print(f'  caída: {dura:.1f} s desde {h0:.0f} m con {v0 * 3.6:.0f} km/h de velocidad límite abajo')
    return cae(v0)[1] + [0]


TABLA = caida(DURACION)
encima('alt', 'altimetro', 0, DURACION, tabla=TABLA, late=[['cinco', 1], ['altura', 1], ['lo', 4]])

# 0–7 s. EL GANCHO.
escena('s01', 'gancho', 0, foto='gancho', conf=dict(modo='inicio', camara=[1.1, 0, 36], cifra='<small>A este hombre</small><br>se le quemó', tam=166, interlinea=0.98, y=112, linea='el paracaídas', tam_linea=146, late=['paracaídas', 1, 0.0]))
escena('s02', 'foto', w('Iba', mas=-0.12), foto='bombarderos', conf=dict(camara=[1.18, 1.04, 0, 0], techo=True, textos=[
    dict(html='5.500 m', clase='grande', x=70, y=330, tam=280, en=['cinco', 1, -0.05], modo='grande')]))
escena('s03', 'cae', w('Y saltó', mas=-0.12), clip='salta', apaga='', pausa=[], titulo=[['Saltó', 'saltó'], ['igual', 'igual']])
escena('s04', 'foto', w('Cayó vivo', mas=-0.12), foto='cigarro', conf=dict(camara=[1.0, 1.06, 0, 0], techo=True, textos=[dict(html='Cayó vivo', clase='sello', x=76, y=340, tam=190, en=['vivo', 1, -0.05], modo='sello')]))
# 7–9,5 s. EL SECRETO TACHADO.
escena('s05', 'ficha', w('Y una sola', mas=-0.12), fondo='restos', conf=dict(cab='LO QUE PROBÓ QUE NO MENTÍA', linea='En los restos del avión:', tapada='la argolla<br>sin jalar', tam=170, modo='oculta',
       en=0.03, fondo_en=0.0, escribe=[['una', 1, 0.0], ['probó', 1, 0.2]], barra=['cosa', 1, 0.0], late=['mentía', 1, -0.1]))

# 9,5–22 s. QUIÉN ES, Y DÓNDE VA EL PARACAÍDAS.
escena('s06', 'foto', w('Mil', 2, mas=-0.12), foto='bombarderos', conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[dict(html='1944', clase='grande', x=70, y=330, tam=330, en=['Mil', 2, 0.0], modo='grande')]))
escena('s07', 'foto', w('Nícolas', 1, mas=-0.12), foto='torreta', conf=dict(camara=[1.0, 1.12, 0, 0], techo=True, textos=[
    dict(QUIEN, html='Nicholas Alkemade', y=214, en=['Álkemeid', 1, 0.0], modo='aparece'), dict(html='21 años', clase='sello', x=80, y=350, tam=130, en=['veintiún', 1, 0.0], modo='sello')]))
escena('s08', 'avion', w('vuela', mas=-0.10), modo='cola')
escena('s09', 'cabina', w('Su cabina', mas=-0.12))

# 22–39 s. EL ATAQUE, LA PUERTA Y LA ELECCIÓN.
escena('s10', 'mapa', w('De noche', mas=-0.12), conf=dict(camara=[[486, 760, 1.0], [520, 772, 1.12]], cy=700, quedan=True, capas=[['resto', MAPA['tierra']]],
       nombres=[['INGLATERRA', *MAPA['et_ing']], ['MAR DEL NORTE', MAPA['et_mar'][0], MAPA['et_mar'][1] + 66, 'agua']], puntos=[dict(xy=MAPA['berlin'], en=['Berlín', 1, -0.5], texto='Berlín', lado='abajo')],
       ruta=dict(pts=[MAPA['berlin'], MAPA['cae']], en=['Berlín', 1, -0.3], hasta=['Berlín', 1, 0.5]),
       textos=[dict(html='24 de marzo', y=214, clase='diario', x=80, tam=66, en=0.05), dict(html='de vuelta', clase='sello', y=316, tam=130, en=['volviendo', 1, 0.0], modo='sello')]))
escena('s11', 'foto', w('un caza', mas=-0.10), foto='caza', conf=dict(camara=[1.44, 1.22, 0, 0], origen='50% 72%', temblores=[['ataca', 1, 0.0], ['ataca', 1, 0.16], ['ataca', 1, 0.32]], destellos=[['ataca', 1, 0.02]]))
escena('s12', 'foto', w('El avión', mas=-0.12), foto='arde', conf=dict(camara=[1.0, 1.14, 0, 0], pulso=12))
escena('s13', 'avion', w('El piloto', mas=-0.12), modo='orden')
escena('s14', 'puertas', w('Nícolas abre', mas=-0.12), foto='puerta')
escena('s15', 'foto', w('La máscara', mas=-0.12), foto='mascara', conf=dict(camara=[1.0, 1.2, 0, 0], pulso=9, filtros=[[['derrite', 1, 0.0], 0.5, 'brightness(1.18) saturate(1.2) contrast(1.05)']]))
escena('s16', 'dilema', w('Puede', mas=-0.12), arriba='puerta', abajo='bombarderos', ya=-120, yb=560)

# 39–47 s. LA CAÍDA (8,5 s, sin música: el viento).
CAE = w('Se tira', mas=-0.12)
escena('s17', 'cae', CAE, clip='cae', apaga='desmaya', pausa=[[['noche', 2], ['hay', 1]]], titulo=[])

# 47–62 s. EL HUECO, LAS RAMAS Y LA NIEVE.
escena('s18', 'parpados', w('Tres horas', mas=-0.12), foto='hueco', conf=dict(camara=[1.16, 1.06, 0, 0], abre=[[['abre', 2, 0.0], 0.5], [['ojos', 1, 0.0], 0.0], [['ojos', 1, 0.2], 1.0]],
       textos=[dict(html='3 horas después', clase='diario', x=80, y=230, tam=72, en=['Tres', 1, 0.0])]))
escena('s19', 'hueco', w('Ve estrellas', mas=-0.12), foto='hueco', centro=[548, 846], radio=212)
escena('s20', 'pinos', w('Las ramas', mas=-0.12))
escena('s21', 'foto', w('No tiene', mas=-0.12), foto='hueco', conf=dict(camara=[1.1, 1.16, 0, 0], brillo=0.34, textos=[
    dict(html='0', clase='grande', x=70, y=214, tam=520, en=0.12, modo='grande'), dict(html='huesos rotos', clase='sello', x=76, y=690, tam=150, en=['hueso', 1, 0.0], modo='sello')]))
escena('s22', 'foto', w('Perdió', mas=-0.12), foto='calcetines', conf=dict(camara=[1.12, 1.0, 0, 0]))
escena('s23', 'foto', w('Y enciende', mas=-0.12), foto='cigarro', conf=dict(camara=[1.06, 1.18, 0, 0], brillo=0.72, filtros=[[['cigarrillo', 1, -0.05], 0.18, 'brightness(1.25) saturate(1.1) contrast(1)'], [['cigarrillo', 1, 0.3], 0.4, 'brightness(0.95) saturate(1) contrast(1)']]))

# 62–77 s. NO LE CREEN, Y EL SECRETO.
escena('s24', 'foto', w('Lo atrapan', mas=-0.12), foto='cigarro', conf=dict(camara=[1.18, 1.26, 0, 0], brillo=0.5, haz=dict(en=0.05), temblores=[0.05]))
escena('s25', 'foto', w('La Gestapo', mas=-0.12), foto='gestapo', conf=dict(camara=[1.0, 1.1, 0, 0], techo=True, textos=[dict(html='¡Espía!', clase='sello', x=76, y=214, tam=210, en=['espía', 1, -0.05], modo='sello')]))
escena('s26', 'foto', w('y que escondió', mas=-0.08), foto='gestapo_cerca', conf=dict(camara=[1.12, 1.0, 0, 0]))
escena('s27', 'foto', w('Cómo demuestras', mas=-0.12), foto='hueco', conf=dict(camara=[1.22, 1.1, 0, 0], brillo=0.4, textos=[
    dict(html='¿Cómo lo', clase='golpe', x=76, y=230, tam=210, en=['Cómo', 1, 0.0], modo='grande'), dict(html='demuestras?', clase='sello', x=76, y=462, tam=160, en=['demuestras', 1, 0.0], modo='sello')]))
escena('s28', 'foto', w('Nícolas les', mas=-0.12), foto='gestapo', conf=dict(camara=[1.3, 1.42, 0, 40], brillo=0.85))
escena('s29', 'busca', w('busquen', mas=-0.12), foto='hueco')
escena('s30', 'foto', w('Y ahí', mas=-0.14), foto='restos', conf=dict(camara=[1.0, 1.16, 0, 0]))
escena('s31', 'foto', w('Quemado', mas=-0.10), foto='restos_cerca', conf=dict(camara=[1.1, 1.0, 0, 0], brillo=0.9))
escena('s32', 'ficha', w('y con la', mas=-0.12), fondo='argolla', conf=dict(cab='LO QUE PROBÓ QUE NO MENTÍA', linea='En los restos del avión:', tapada='la argolla<br>sin jalar', tam=170, modo='revela', en=0.0, quita=['argolla', 1, 0.05], fondo_fijo=1.0, fondo_luz=0.6, sube=140))
escena('s33', 'foto', w('jalar', fin=True, mas=0.02), foto='argolla', conf=dict(camara=[1.0, 1.14, 0, 0], brillo=0.75, filtros=[[0.0, 0.3, 'brightness(1.15) saturate(1.08) contrast(1)']]))
escena('s34', 'verdad', w('Era', mas=-0.26), foto='gestapo')

# 78–88 s. LOS QUE NO VOLVIERON, LO QUE DURA Y LA PREGUNTA.
escena('s35', 'avion', w('Pero cuatro', mas=-0.06), modo='vuelven')
escena('s36', 'columna', w('Una caída', mas=-0.12), tabla=TABLA)
escena('s37', 'llevas', w('Lo mismo', mas=-0.12), foto='bombarderos')
escena('s38', 'foto', w('Y tú', mas=-0.12), foto='puerta', conf=dict(camara=[1.0, 1.1, 0, 0], pulso=10))
escena('s39', 'gancho', w('habrías', mas=-0.14), foto='gancho', conf=dict(modo='vuelta', cifra='¿Habrías<br>saltado?', tam=206, interlinea=0.99, y=196, linea='', en_cifra=['habrías', 1, -0.14], en_linea=['habrías', 1, 0.0]))

sin_subtitulos(0, w('Iba', mas=-0.12))                                         # el gancho
sin_subtitulos(w('Cómo demuestras', mas=-0.14), w('Nícolas les', mas=-0.12))     # la pregunta de la Gestapo
sin_subtitulos(w('habrías', mas=-0.16), DURACION)                              # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). En la caída se calla («No hay ruido») y vuelve cuando flota; otra vez, al desmayarse.
musica('lecho', 0, DURACION, vol=0.085, fi=0.05, fo=0.1,
       puntos=[(w('saltar', 2, mas=0.0), 0.085), (CAE, 0.028), (w('No siente', mas=0.0), 0.028), (w('flota', mas=0.0), 0.075), (w('desmaya', mas=0.0), 0.08), (w('desmaya', fin=True, mas=0.4), 0.038), (w('Tres horas', mas=0.0), 0.038),
               (w('estrellas', 2, mas=0.0), 0.085), (w('mi avión', mas=0.0), 0.085), (w('avión', 2, fin=True, mas=0.1), 0.028), (w('Y ahí', mas=0.0), 0.03), (w('argolla', mas=0.0), 0.085), (DURACION - 0.1, 0.085)])

# --- Efectos: pocos y fuertes, en las pausas de la voz (se ajustan con audio/revisar_mezcla.py). El viento de la caída abre y cierra el corto.
sonido('0155', 0.0, vol=0.11, ini=3.0, dur=2.6, fi=0.03, fo=0.9)                                    # el viento
for i in range(4):
    sonido('2853', w('abajo', fin=True, mas=0.0 + 0.085 * i), vol=0.09, dur=0.16, fo=0.05)          # el caza dispara
sonido('0987', w('arde', fin=True, mas=-0.05), vol=0.42, ini=0.7, dur=0.55, fi=0.03, fo=0.2)        # el avión arde
sonido('1501', w('paracaídas', 3, fin=True, mas=0.0), vol=0.17, dur=0.5, fo=0.2)                    # las puertas de la torreta
sonido('0987', w('llamas', fin=True, mas=-0.1), vol=0.45, ini=3.4, dur=1.15, fi=0.1, fo=0.35)       # el fuego
sonido('0155', w('saltar', 2, fin=True, mas=0.0), vol=0.145, ini=3.0, dur=w('ruido', mas=0.0) - w('saltar', 2, fin=True), fi=0.5, fo=0.35)   # se tira: el viento… y nada
sonido('0155', w('cae', fin=True, mas=0.0), vol=0.06, ini=8.0, dur=w('desmaya', fin=True, mas=0.6) - w('cae', fin=True), fi=0.6, fo=0.6)   # muy lejos
sonido('latido', w('desmaya', fin=True, mas=0.45), vol=0.17, dur=0.5, fo=0.12)                       # se desmaya
sonido('1300', w('él', 1, fin=True, mas=-0.08), vol=0.30, ini=0.16, dur=0.6, fo=0.2)                 # atraviesa las copas
sonido('1299', w('frenaron', fin=True, mas=-0.02), vol=0.30, ini=1.1, dur=0.42, fo=0.15)             # las ramas
sonido('1806', w('frenaron', fin=True, mas=0.12), vol=0.18, dur=0.4, fo=0.2)                          # y la nieve
sonido('0004', w('botas', fin=True, mas=-0.02), vol=0.22, ini=0.24, dur=0.5, fo=0.2)                  # la cerilla
sonido('1501', w('atrapan', fin=True, mas=0.0), vol=0.14, dur=0.45, fo=0.2)                           # la puerta de la celda
sonido('0155', w('avión', 2, fin=True, mas=-0.1), vol=0.09, ini=2.0, dur=1.5, fi=0.25, fo=0.8)        # el campo, en silencio
sonido('1987', w('jalar', fin=True, mas=0.02), vol=0.5, dur=0.5, fo=0.1)                              # la argolla, en su sitio
sonido('0155', w('Lo mismo', mas=0.0), vol=0.11, ini=round(3.0 - (DURACION - w('Lo mismo')) + 6.0, 2), dur=DURACION - w('Lo mismo'), fi=1.6, fo=0.03)   # el viento vuelve, para empalmar con el principio
