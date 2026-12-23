# Corto 30 de supervivencia · Timothy Treadwell, el hombre de los osos (Katmai, Alaska, octubre de 2003): se arriesgó sin necesidad y no volvió.
# Lo monta el kit de BusinessForMen con la marca del canal:
#   python3 canales/businessformen/kit/montar.py --canal canales/supervivencia cortos/30-treadwell
# Vertical y en bucle: la pregunta, «¿Los salvó, o los condenó?», cae sobre el primer fotograma (13 VERANOS ENTRE OSOS).
# El hilo es una pregunta: ya estaba a salvo, ¿por quién volvió? Se abre en el segundo 5, se da una pista justa a los 18 (los nombres que les pone
# a los osos: uno se llama Downey) y se contesta en el 58, al 67 %: Downey no es una mujer, es una osa.
# Los lugares son los de verdad, en 3D: imagen de Sentinel-2 y relieve de Copernicus (kaflia.py, maqueta.sh, recursos/kaflia.json); por dónde va cada
# sendero es un esquema. De la muerte, ni el ataque ni los cuerpos ni el sonido: la pantalla en negro que vio la cámara, y las botas en la puerta.
# Quien muere con él, Amie Huguenard, tiene nombre, edad y miedo. Retención: ../../../RETENCION.md.
import json
import os

formato(1080, 1920, voz0=0.1, cola=0.7)
subtitulos()

QUIEN = dict(clase='etiqueta', x=80, tam=76)


def lugar(id, desde, clip, *puntos):
    """Un plano del lugar en 3D, con dónde cae cada punto en cada cuadro (video/maqueta/maqueta.py)."""
    p = json.load(open(os.path.join(TRABAJO, 'video', clip + '.json')))['puntos']
    escena(id, 'kaflia', desde, clip=clip, puntos={n: p[n] for n in puntos})


SENDAS = [f's{i}_{j}' for i in range(5) for j in range(17)]

escena('s01', 'gancho', 0, foto='gancho', conf=dict(cifra='13<br>veranos', tam=250, interlinea=0.86, y=214, linea='entre osos', camara=[1.07, 0, -20], modo='inicio'))
escena('s02', 'foto', w('Sin armas', mas=-0.12), foto='gancho',
       conf=dict(camara=[1.34, 1.42, 0, 60], origen='50% 62%', techo=True, textos=[dict(html='Sin armas', clase='sello', x=76, y=226, tam=190, en=['Sin', 1, 0.02], modo='sello')]))
escena('s03', 'foto', w('Ya estaba', mas=0.19), foto='hidroavion', conf=dict(camara=[1.0, 1.1, 0, 20]))      # un poco después de la voz: que «sin armas» se lea
escena('s04', 'ficha', w('y volvió', mas=-0.12), fondo='valle_vacio',
       conf=dict(cab='KATMAI, ALASKA · 2003', linea='Volvió por…', tapada='una osa', tam=210, modo='oculta', en=0.03, fondo_en=0.0,
                 escribe=[['Volvió', 2, -0.1], ['por', 1, 0.25]], barra=['ella', 1, -0.05], late=['ella', 1, -0.02]))
escena('s05', 'foto', w('Las drogas', mas=-0.12), foto='hospital',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(QUIEN, html='Timothy Treadwell', y=230, en=['Tímoti', 1, -0.4])]))
escena('s06', 'foto', w('Un amigo', mas=-0.12), foto='postal',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[dict(html='«Ve a Alaska»', clase='golpe', x=76, y=214, tam=150, en=['Ve', 1, -0.2], modo='grande')]))
escena('s07', 'foto', w('Mira a los', mas=-0.12), foto='primer_oso', conf=dict(camara=[1.0, 1.12, 0, 20]))
escena('s08', 'foto', w('Y por ellos', mas=-0.12), foto='brazos',
       conf=dict(camara=[1.0, 1.12, 0, 30], techo=True, textos=[
           dict(html='No tenía vida', clase='golpe', x=76, y=214, tam=128, en=['no', 1, -0.05], modo='grande'),
           dict(html='<b>Ahora tengo una</b>', clase='golpe', x=76, y=338, tam=128, en=['Ahora', 1, -0.05], modo='grande')]))
escena('s09', 'foto', w('Cada verano', mas=-0.12), foto='carpa_osos',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Booble', x=100, y=800, tam=66, en=['pone', 1, -0.3]),
           dict(QUIEN, html='Mr. Chocolate', x=400, y=668, tam=66, en=['pone', 1, 0.0]),
           dict(QUIEN, html='Downey', x=715, y=806, tam=66, en=['nombre', 1, 0.05])]))
escena('s10', 'foto', w('su cámara', mas=-0.12), foto='camara',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='«Moriré por ellos…', clase='golpe', x=76, y=214, tam=111, en=['Moriré', 1, -0.05], modo='grande'),
           dict(html='<span class="bloque">pero no en</span><br><span class="bloque">sus garras»</span>', clase='golpe', x=76, y=322, tam=150, en=['pero', 1, -0.05], modo='grande')]))
escena('s11', 'foto', w('En la televisión', mas=-0.12), foto='plato',
       conf=dict(camara=[1.0, 1.14, 0, 40], origen='50% 30%', techo=True, textos=[
           dict(QUIEN, html='En la televisión, 2001', y=230, en=['televisión', 1, -0.05])]))
escena('s11b', 'foto', w('Un día', mas=-0.12), foto='plato',
       conf=dict(camara=[1.4, 1.52, 0, 0], origen='50% 32%', techo=True, textos=[
           dict(html='«¿Leeremos que', clase='golpe', x=76, y=214, tam=124, en=['leeremos', 1, -0.05], modo='grande'),
           dict(html='<b>te comió un oso?»</b>', clase='golpe', x=76, y=334, tam=124, en=['que', 1, -0.08], modo='grande')]))
escena('s12', 'foto', w('Todos se', mas=-0.12), foto='plato_cerca', conf=dict(camara=[1.0, 1.08, 0, 20], temblores=[['ríen', 1, 0.0]]))
lugar('s13', w('Y es que', mas=-0.12), 'parque')
escena('s14', 'foto', w('nunca ha', mas=-0.12), foto='cascada',
       conf=dict(camara=[1.1, 1.22, 0, 0], origen='50% 0%', techo=True, textos=[dict(html='0 muertes', clase='golpe', x=76, y=214, tam=218, en=['nunca', 1, -0.05], modo='grande')]))
escena('s15', 'foto', w('Septiembre', mas=-0.12), foto='se_van',
       conf=dict(camara=[1.0, 1.14, 0, 30], techo=True, textos=[
           dict(html='SEP 2003', clase='diario', x=80, y=226, tam=120, en=['Septiembre', 1, -0.05], modo='escribe', duracion=0.5),
           dict(QUIEN, html='Amie Huguenard, 37 años', y=380, en=['novia', 1, -0.7])]))
escena('s16', 'foto', w('En el aeropuerto', mas=-0.12), foto='mostrador',
       conf=dict(camara=[1.0, 1.16, 0, 20], techo=True, textos=[dict(QUIEN, html='26 de septiembre', y=230, en=0.05)]))
escena('s16b', 'foto', w('por el precio', mas=-0.12), foto='mostrador', conf=dict(camara=[1.4, 1.55, 0, 0], origen='34% 42%'))
escena('s17', 'foto', w('Y decide', mas=-0.12), foto='vuelve', conf=dict(camara=[1.0, 1.12, 0, 20]))
escena('s18', 'foto', w('Porque le', mas=-0.12), foto='prismaticos',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(html='¿Downey?', clase='golpe', x=76, y=214, tam=215, en=['falta', 1, -0.15], modo='grande')]))
escena('s19', 'foto', w('No la ha', mas=-0.12), foto='valle_vacio', conf=dict(camara=[1.14, 1.0, 0, 0]))
escena('s20', 'foto', w('Eimi va', mas=-0.12), foto='amie', conf=dict(camara=[1.0, 1.1, 0, 20]))
escena('s21', 'foto', w('Los osos le', mas=-0.12), foto='sombra', conf=dict(camara=[1.0, 1.14, 0, 20], origen='50% 35%'))
escena('s22', 'foto', w('Ya es', mas=-0.12), foto='salmon',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[dict(html='OCT 2003', clase='diario', x=80, y=226, tam=120, en=['Ya', 2, 0.0], modo='escribe', duracion=0.4)]))
lugar('s23', w('Y la carpa', mas=-0.12), 'caminos', 'carpa', *SENDAS)
escena('s24', 'foto', w('El domingo', mas=-0.12), foto='telefono',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(QUIEN, html='Domingo, 5 de octubre', y=230, en=['domingo', 1, -0.05]),
           dict(html='¡La encontró!', clase='golpe', x=76, y=352, tam=156, en=['encontró', 1, -0.12], modo='grande')]))
escena('s25', 'ficha', w('Dauni no es', mas=-0.12), fondo='downey',
       conf=dict(cab='KATMAI, ALASKA · 2003', linea='Volvió por Downey:', tapada='una osa', tam=210, modo='revela', en=0.0, fondo_en=['Es', 4, 0.1], quita=['Es', 4, -0.02]))
escena('s26', 'foto', w('Su favorita', mas=-0.12), foto='downey', conf=dict(camara=[1.0, 1.08, 0, 20]))
escena('s27', 'foto', w('Volver fue', mas=-0.12), foto='juntos',
       conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[
           dict(html='«La mejor decisión<br>de mi vida»', clase='golpe', x=76, y=214, tam=116, en=['mejor', 1, -0.05], modo='grande')]))
escena('s28', 'foto', w('Menos de', mas=-0.12), foto='campamento',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, lluvia=True, textos=[dict(html='Menos de<br>3 horas', clase='golpe', x=76, y=214, tam=190, en=['Menos', 1, 0.0], modo='grande')]))
escena('s29', 'foto', w('un oso entra', mas=-0.12), foto='acecho', conf=dict(camara=[1.0, 1.2, 0, 20], origen='50% 38%', lluvia=True))
escena('s30', 'rec', w('La cámara graba', mas=-0.3))
escena('s31', 'foto', w('con la tapa', mas=-0.12), foto='tapa', conf=dict(camara=[1.0, 1.12, 0, 20], techo=True, textos=[dict(QUIEN, html='Solo quedó el sonido', y=230, en=0.03)]))
escena('s32', 'foto', w('Esa cinta', mas=-0.12), foto='caja',
       conf=dict(camara=[1.0, 1.14, 0, 20], origen='50% 40%', techo=True, textos=[dict(html='Nunca publicada', clase='sello', x=76, y=226, tam=124, en=['nunca', 2, -0.05], modo='sello')]))
GOLPE = w('rompió', mas=0.02)                 # el martillo cae con «rompió»
escena('s33', 'foto', w('Su amiga', mas=-0.12), foto='martillo',
       conf=dict(camara=[1.0, 1.12, 0, 20], origen='50% 40%', techo=True, temblores=[['rompió', 1, 0.02]], destellos=[['rompió', 1, 0.02]]))
escena('s34', 'foto', w('Murieron', mas=-0.3), foto='botas', conf=dict(camara=[1.0, 1.08, 0, 20]))
escena('s35', 'foto', w('Y los guardaparques', mas=-0.12), foto='guardas',
       conf=dict(camara=[1.0, 1.1, 0, 20], techo=True, textos=[dict(html='2 osos', clase='golpe', x=76, y=214, tam=230, en=['dos', 3, -0.3], modo='grande')]))
escena('s36', 'foto', w('Uno tenía', mas=-0.12), foto='joven',
       conf=dict(camara=[1.0, 1.14, 0, 30], techo=True, textos=[dict(html='3 años', clase='golpe', x=76, y=214, tam=230, en=['tres', 3, -0.05], modo='grande')]))
escena('s36b', 'foto', w('Seguramente', mas=-0.12), foto='joven', conf=dict(camara=[1.4, 1.5, 0, 0], origen='50% 40%'))
escena('s37', 'gancho', w('Trédwel quería', mas=-0.12), foto='gancho',
       conf=dict(cifra='¿Los salvó', tam=200, interlinea=1.0, y=204, linea='o los condenó?', modo='vuelta', en_cifra=['Los', 7, -0.08], en_linea=['condenó', 1, -0.2]))
DURACION = w('condenó', fin=True, mas=1.7)   # la pregunta, 2 s en pantalla

# Subtítulos, salvo donde la pantalla ya escribe en grande lo que dice la voz.
sin_subtitulos(0, w('Ya estaba', mas=-0.12))                                 # el gancho
sin_subtitulos(w('Moriré', mas=-0.12), w('En la televisión', mas=-0.12))      # lo que le dice a su cámara
sin_subtitulos(w('Los salvó', mas=-0.2), DURACION)                           # la pregunta

# --- Música: 16–20 LU bajo la voz (CANAL.md). Se retira cuando el oso entra al campamento y no vuelve hasta los guardaparques.
musica('lecho', 0, DURACION, vol=0.079, fi=0.05, fo=0.1,
       puntos=[(w('Menos de', mas=-0.5), 0.079), (w('un oso entra', mas=0.0), 0.03), (w('Murieron', mas=0.0), 0.03), (w('Y los guardaparques', mas=0.3), 0.079), (DURACION - 0.1, 0.079)])

# --- Efectos: pocos y fuertes, cada uno con su golpe en pantalla (se ajustan con audio/revisar_mezcla.py).
sonido('3008', w('Ya estaba', mas=0.1), vol=0.3, ini=1.4, dur=1.25, fi=0.08, fo=0.5)       # el hidroavión que se lo lleva de los osos
sonido('1299', w('un oso entra', mas=-0.3), vol=0.49, ini=3.62, dur=0.5, fo=0.2)            # una rama cruje fuera de la carpa, y ya no hay música
sonido('0005', GOLPE - 0.02, vol=0.59, ini=7.12, dur=0.42, fo=0.12)                          # el martillo
