# Vídeos automatizados

Crear **vídeos largos a partir de un prompt**, con **edición de nivel agencia**, en local: sin GPU,
sin servicios de pago y sin que el texto salga de la máquina. Todo funciona en la CPU de una sesión en
la nube de Claude Code. Las imágenes generadas son material de apoyo; el vídeo lo hace la edición.

## Estado (31 de octubre de 2026)

**El canal en marcha es BusinessForMen** (negocios, en español; marca «Consejo»: grafito, blanco y carmesí). Su **primer vídeo, «Por qué quiebran empresas que ganan dinero», está terminado: 6 min 19 s**, 43 escenas de edición hechas a mano en HyperFrames y ancladas palabra a palabra a la voz (`canales/businessformen/kit/` y `canales/businessformen/videos/01-flujo-de-caja/`), con su miniatura, su descripción con fuentes y sus subtítulos (`PUBLICACION.md`). Las reglas de edición del canal están en `canales/businessformen/EDICION.md`.

**Y doce cortos verticales para Reels, TikTok y Facebook** (`canales/businessformen/cortos/`), de 37–54 s, con una
historia real cada uno: «La cláusula», «La cuerda» y «Para siempre»; «El ancla», «El perrito» y «La pizza»; «El
sueldo» (Ford), «La fórmula» (Coca-Cola) y «La cámara» (Kodak); y «La carta» (McDonald's), «El pegamento» (Post-it) y
«La multa» (Blockbuster). El mismo archivo vale para las tres apps: sin logos de ninguna ni «sígueme», con el gancho en
el fotograma 0, subtítulos quemados, la imagen a pantalla completa y final en bucle. **La nueva receta** (la voz M2 de
supervivencia, sin música y solo con efectos: ambiente, transiciones y acciones) la estrenó el de Ford, que «se movió
más»; la llevan también las versiones m2 de Coca-Cola y Kodak (`montar.py --variante m2`) y, de serie, los cortos 10–12.

**Dos canales nuevos en prueba, elegidos con el rastreador:** geografía con mapas animados y historias reales de
supervivencia, cada uno con su marca y su voz, para Shorts y Reels. Su primer corto de cada uno está hecho:
«¿Por qué Chile es tan largo?» (60 s, `canales/geografia/cortos/01-chile/`) y, en supervivencia, veintinueve: «La chica que
cayó del cielo» (69 s), «60 horas bajo el mar» (69 s), «438 días a la deriva» (67 s), «Dado por muerto en el Everest»
(Lincoln Hall, 78 s), «69 días bajo tierra» (los 33 de Chile, 80 s), «9 días en el Sahara» (Mauro Prosperi, 73 s),
«80 minutos bajo el hielo» (Anna Bågenholm, 66 s), «Cortó la cuerda» (Joe Simpson, 72 s) y, para la audiencia
colombiana (que no funcionaron), «40 días en la selva» (los cuatro niños del Guaviare, 81 s) y «El náufrago» (Luis
Alejandro Velasco, 85 s); y, de vuelta a la fórmula normal, «La cueva» (los niños de Tailandia, 85 s), «Apolo 13»
(87 s), «Cinco días bajo una roca» (Aron Ralston, 79 s), «El verdadero Robinson Crusoe» (Alexander Selkirk, 87 s), «72 días
en los Andes» (74 s), «Tres semanas solo en el Amazonas» (Yossi Ghinsberg, 72 s), «133 días solo en una balsa» (Poon Lim,
77 s), «Atrapados en el hielo» (la expedición del Endurance de Shackleton, 82 s), «Insumergible» (Violet Jessop, la
camarera de los tres gemelos del Titanic, 78 s), «Fuera del avión» (el vuelo 5390 de British Airways, 80 s), «Lo imposible»
(la familia de María Belón en el tsunami de 2004, 83 s), «El duodécimo hombre» (Jan Baalsrud, Noruega, 1943, 78 s) y «Dos
bombas atómicas» (Tsutomu Yamaguchi, Hiroshima y Nagasaki, 1945, 84 s), en `canales/supervivencia/cortos/`,
con la estrategia de retención de [canales/RETENCION.md](canales/RETENCION.md) y el sonido medido antes de renderizar.
Desde el 22-dic el canal cuenta también las de quienes se arriesgaron y no volvieron (dan el doble de comentarios, medido en
YouTube): «75 años perdido en el Everest» (George Mallory, 1924, 82 s), con el Everest en 3D dibujado desde su relieve real
(`video/relieve/`); «113 días solo en Alaska» (Chris McCandless, 1992, 81 s), con el mapa de verdad que él no llevaba; «27 horas cabeza
abajo» (John Jones, la cueva Nutty Putty, 2009, 86 s), «Isla prohibida» (John Allen Chau en Sentinel del Norte, 2018, 83 s) y «13 veranos entre osos»
(Timothy Treadwell en Katmai, 2003, 87 s), y, de los que volvieron, «410 metros, sin red» (Philippe Petit entre las Torres Gemelas, 1974, 85 s), «900 metros,
sin cuerda» (Alex Honnold en El Capitán, 2017, 81 s) y «29 años en guerra» (Hiroo Onoda en Lubang, 1974, 88 s): los seis con maquetas en 3D a escala
(`video/maqueta/`), y las de los cuatro últimos, el sitio real con su relieve y su color.
Y desde el 23-dic, cuatro más para probar el arranque «A este hombre…», que según las estadísticas del usuario se recibe mejor (cortos 32 a 35, ver
[CANAL.md](canales/supervivencia/CANAL.md)): «Lo criaron los lobos» (Marcos Rodríguez Pantoja, Sierra Morena, 1953, 90 s), «Lo operaron en la Antártida» (Leonid Rógozov, el médico que se
quitó su propio apéndice, 1961, 88 s), «Lo salvó un calabozo» (Ludger Sylbaris y el volcán de la Martinica, 1902, 84 s) y «Mil globos» (el padre Adelir de Carli, Brasil, 2008, 85 s).
Y otros cuatro con el mismo arranque (36 a 39): «Se lo tragó una ballena» (Michael Packard, Cape Cod, 2021, 83 s), «El Fusilado» (Wenceslao Moguel, Yucatán, 1915, 82 s), «Saltó sin
paracaídas» (Nicholas Alkemade, 1944, 88 s: dura lo mismo que su caída) y «No lo mató el Niágara» (Bobby Leach, 1911, 87 s). Y dos más para confirmarlo, uno con
«A este hombre…» y otro con «A esta gente…» (cortos 40 y 41): «Se le resbaló un destornillador» (Louis Slotin y el «núcleo del demonio», Los Álamos, 1946, 88 s) y «Se le voló el techo»
(el vuelo 243 de Aloha, Hawái, 1988, 88 s). Con ellos, la segunda pareja (46 y 47): «Se le vació un lago encima» (el lago Peigneur, Luisiana, 1980, 90 s), contada desde la mina,
y «Lo enterraron vivo… y lo pidió él» (el mago Joe Burrus, Fresno, 1990, 89 s).
Y la tercera, con fecha (48 y 49): «La mandaron a matarse. Y en Nochebuena…» (la tregua de Navidad de 1914, 94 s, para el 24 de diciembre) y «Se le cayó el andamio en el piso 47» (Alcides Moreno, Nueva York,
2007, 96 s, para el 25), las dos con la música compuesta aquí a la medida de la voz (`cortos/comun/sintesis.py`).
Y cuatro más (42 a 45): «Le desapareció su país» (Serguéi Krikaliov, en órbita mientras se acababa la Unión Soviética, 1991, 85 s), «Cinco minutos de aire» (Chris Lemons, mar del Norte, 2012, 87 s), «Cruzó el Atlántico para
llegar donde su papá» (Juan Manuel Ballestero, 2020, 79 s) y «Se le cayeron las plantas de los pies» (Douglas Mawson, Antártida, 1913, 80 s), con tres maquetas nuevas: la Tierra entera, el mar en corte y una grieta en el hielo.

**Un tercer canal, de incidentes sin resolver** (3-nov, `canales/incidentes/`): casos reales que nadie ha explicado, como
expedientes numerados, con su marca (negro, blanco frío y el verde de una pantalla de radar), la voz M5 y el visor en cada
plano. El primero, «No es un avión» (la desaparición del piloto Frederick Valentich sobre el estrecho de Bass en 1978,
unos 79 s, `canales/incidentes/cortos/01-valentich/`), con la radio de Melbourne dibujada (la hora, la onda y la
transcripción) y el mapa del estrecho; y el segundo, «El ovni Tic Tac» (los cazas del Nimitz frente a California en 2004,
unos 86 s, `canales/incidentes/cortos/02-tictac/`), con el radar del crucero, el encuentro visto desde arriba, el salto de
97 km en el mapa y una recreación de la cámara térmica.

**Antes, «El mecanismo de Anticitera», unos 10 minutos** (apertura y ocho capítulos; en pausa), en el estilo A,
con la voz M1, para el canal de historia y misterios. Se hace con un kit que arma cada capítulo en HyperFrames desde una
descripción corta anclada a las palabras de la narración (`videos/anticitera/kit/`), con dibujos animados para cada
idea difícil (engranajes, órbita, espirales, mapa, línea de tiempo). Todo se rehace con `preparar-apertura.sh`,
`preparar.sh` y `unir.sh`; el detalle, en la [bitácora](docs/bitacora.md#sesión-3--30-de-octubre-de-2026) y en
[videos/anticitera/](videos/anticitera/SPEC.md).

![Anticitera en 16 fotogramas](docs/resultados/anticitera-hoja.jpg)

| Pieza | Herramienta | Estado |
| --- | --- | --- |
| Voz | Supertonic-3 M1 (principal) y Piper `es_AR-daniela-high` | ✅ `voz/narrar.py` |
| Imágenes | FastSD CPU + OpenVINO, modelos FLUX.3 Image Klein y SDXS | ✅ `imagen/generar.py` |
| Ampliación ×2 | EDSR de FastSD (ONNX) | ✅ `imagen/ampliar.py` |
| Tiempo de cada palabra | Alineación forzada en español (wav2vec2), o la de fonemas de Piper | ✅ `voz/alinear.py` |
| Música de fondo | MusicGen estéreo (uso no comercial); antes, síntesis con numpy | ✅ `audio/musica_ia.py` |
| Música para uso comercial | ACE-Step 1.5 (MIT) en C++ para la CPU (acestep.cpp), opcional | ✅ `./instalar.sh musica` |
| Efectos de sonido | Grabaciones CC0 de BigSoundBank y la biblioteca de HyperFrames; un latido sintetizado que se oye en un móvil | ✅ `audio/efectos.py`, `audio/tecleo.py`, `audio/latido.py` |
| Mezcla de audio | Agache de la música bajo la voz, −14 LUFS | ✅ `audio/mezclar.py` |
| Animaciones en canvas | Canvas en Chromium → MP4 con desenfoque de movimiento | ✅ `video/renderizar_canvas.mjs` |
| Relieve real en 3D | Copernicus DEM GLO-30 y un trazador de rayos propio en C | ✅ `video/relieve/` |
| Motor de edición y motion | HyperFrames 0.8.216 + GSAP; WebGL con llvmpipe de Mesa | ✅ instalado y medido, `video/hf.sh` |
| 2.5D y recortes | Depth Anything V2 Small, capas con OpenCV, BiRefNet lite | ✅ `imagen/profundidad.py`, `capas25d.py`, `recortar.py` |
| Volumen de entrega | loudnorm en dos pasadas a −15 LUFS (los cortos, a −14 y con `BUCLE=1`: el bucle no salta) | ✅ `video/entregar.sh` |
| Entrega de un corto | Render, entrega y comprobaciones del MP4 (formato, volumen, pico, silencios, bucle, hoja de fotogramas y lo que se oye, transcrito a ciegas) | ✅ `canales/entregar-corto.sh` |
| Montaje de un vídeo largo | Kit del estilo A: capítulos desde una descripción anclada a la voz | ✅ `videos/anticitera/kit/montar.py` |
| Lecho de música | Una pieza de MusicGen extendida a la duración de un tramo | ✅ `audio/lecho.py` |
| Estilo de animación | A, editorial cinematográfico, elegido tras probar tres ([estilos/](estilos/README.md)) | ✅ elegido |
| Guion a partir del prompt | Lo escribe Claude en la sesión, con los datos comprobados en la web | ✅ probado en Anticitera |
| Montaje de agencia (BusinessForMen) | Una subcomposición por escena, con la marca y anclada a las palabras | ✅ `canales/businessformen/kit/montar.py` |
| Subtítulos | SRT desde los tiempos de la voz, con nombres y cifras bien escritos | ✅ `canales/businessformen/kit/subtitulos.py` |
| Cortos verticales | El mismo kit en 1080 × 1920: subtítulos quemados, zona segura de las apps y bucle | ✅ `canales/businessformen/cortos/` |
| Rastreador de nichos | Dataset de 5.600 M de vídeos de TikTok (DuckDB), API de YouTube con RSS, desmontaje de vídeos | ✅ `rastreador/` ([primer informe](rastreador/informes/2026-10-30.md)) |
| Varios canales | La marca de cada canal en `marca/canal.json` (voz, fuentes, colores); recursos de un corto con un comando | ✅ `montar.py --canal`, `canales/preparar-corto.sh` |
| Mapas animados | Fronteras de Natural Earth, proyección local a escala real y medidas propias | ✅ `canales/geografia/kit/geo.py` |
| Mezcla revisada | Cada efecto frente a la voz (EBU R128) sin renderizar, con el volumen que cabe | ✅ `audio/revisar_mezcla.py` |

## Empezar en una sesión nueva

Cada sesión arranca en una máquina limpia, así que lo primero es instalar las herramientas. El
instalador las deja fuera del repositorio, en `~/herramientas-videos`, porque pesan unos 14 GB:

```bash
./instalar.sh              # voz + imagen + edición (HyperFrames y modelos de apoyo)
./instalar.sh comprobar    # qué hay y qué falta
./instalar.sh precargar    # sesión reanudada: lee las herramientas en segundo plano (unos 6 min)
```

En una sesión nueva tarda unos 5–10 minutos (estimado por las velocidades de descarga medidas:
la mayor parte son los modelos de Hugging Face). Si ya está instalado, solo comprueba (7 s). Para que
se haga solo al abrir cada sesión, ver [docs/entorno.md](docs/entorno.md).

Necesita que la red del entorno permita `huggingface.co` y su CDN (`*.hf.co`).

## Cómo se usa cada pieza

```bash
# Imagen (la primera llamada arranca un servidor que deja el modelo cargado)
python3 imagen/generar.py "a lighthouse on a rocky coast at sunset, semi-realistic digital illustration" \
  -o faro.png --ancho 768 --alto 432
python3 imagen/generar.py "..." -o boceto.png --modelo sdxs     # medio segundo
python3 imagen/generar.py --lote escenas.json                   # varias de una vez

# Voz (con el Python del entorno de Piper): Supertonic-3 M1 por defecto
~/herramientas-videos/piper/bin/python voz/narrar.py --guion guion.json -o narracion.wav
~/herramientas-videos/piper/bin/python voz/narrar.py --guion guion.json -o narracion.wav --voz es_AR-daniela-high

# Música y mezcla
python3 audio/musica.py --duracion 60 -o musica.wav
python3 audio/mezclar.py --voz narracion.wav --musica musica.wav -o mezcla.wav

# Título animado (o cualquier escena HTML con window.cuadro(t))
node video/renderizar_canvas.mjs video/plantilla_titulo.html titulo.mp4 --duracion 5 \
  --param titulo="El faro" --param subtitulo="Capítulo 1" --audio mezcla.wav

# Edición con HyperFrames (desde la carpeta de un proyecto, ver estilos/)
../../video/hf.sh check --json
../../video/hf.sh render -o video.mp4 --quality high --crf 20   # ya con la calidad de entrega
video/entregar.sh video.mp4 entrega.mp4 -15 copiar   # −15 LUFS; el vídeo se copia sin recomprimir

# Apoyo a la edición (con el Python del entorno de FastSD)
PY=~/herramientas-videos/fastsdcpu/env/bin/python
$PY imagen/profundidad.py faro.png -o faro_prof.png         # mapa de profundidad, 3 s
$PY imagen/capas25d.py faro.png faro_prof.png -o faro        # sujeto y fondo para el 2.5D
$PY imagen/recortar.py brujula.png -o brujula_recorte.png --ajustar
$PY audio/musica_ia.py "slow cinematic ambient, soft piano, 70 bpm" -o musica.wav --duracion 12
python3 audio/efectos.py buscar "match" "typewriter"          # efectos CC0
python3 audio/efectos.py bajar 0004 -d sfx/
```

Los prompts de imagen funcionan mejor en inglés y descriptivos: sujeto, lugar, luz y estilo.

## Rendimiento medido aquí

La máquina cambia entre sesiones: siempre 4 núcleos, 15 GB de RAM y sin GPU, pero en las sesiones 1 y 3 fue un
Xeon con AMX y en la 2 un Cascade Lake a 2,8 GHz sin AMX.

| Tarea | Sesión 1 (con AMX) | Sesión 2 (sin AMX) | Sesión 3 (con AMX) | RAM |
| --- | --- | --- | --- | --- |
| Imagen FLUX.3 Image Klein, 512 × 512 | 37–39 s (73 s la primera) | 85 s (18,5 s por paso; 104 s la primera) | — | 8,2 GB |
| Imagen FLUX.3 Image Klein, 768 × 432 (16:9) | 53 s (95 s la primera) | — | — | 8,2 GB |
| Imagen FLUX.3 Image Klein, 1280 × 720 | 138–211 s | 328 s (246 s con 3 pasos) | 82–98 s (102–112 s en lote con otra tarea) | 8,2–12 GB |
| Imagen FLUX.2 klein 4B, 512 × 512 | 39–43 s | — | — | 9,3 GB |
| Imagen SDXS, 512 × 512 | 0,5 s (8–17 s la primera) | — | — | 5,0 GB |
| Voz Piper: 10 s de narración | 14,5 s, incluida la carga | — | — | — |
| Voz Supertonic-3 con tiempos de palabras | 7 s en 14 s | 58 s en 61 s (síntesis 41 s) | 8 min 26 s en 8 min 33 s (con FLUX a la vez) | 2 GB |
| Música sintetizada: 14 s | 1,9 s | — | — | — |
| Música MusicGen estéreo | 12 s en 50–55 s | 12 s en 69–96 s; en lote de 4, 31 s por cada 10 s | 4 piezas de 30 s en 410 s | 3 GB |
| Música ACE-Step 1.5 (turbo Q8, LM 1.7B): 34 s | 4 min 38 s (LM 47 s + síntesis 231 s); 3 piezas juntas, 151 s + 656 s | — | — | 5,8 GB |
| Título animado: 4 s a 720p30 | 14 s | — | — | — |
| Profundidad (Depth Anything V2 Small) | 3 s por imagen | 5 s | — | — |
| Recorte (BiRefNet lite), 768 × 768 | 27 s | — | — | — |
| Render HyperFrames: 10 s a 1080p30 | 2 min–3 min 14 s, según el estilo | estilo A: 66 s (195 s al empezar); B: 114 s | estilo A con dibujos: 27–30 s | — |
| Ampliar ×2 con EDSR | — | 7 s desde 960 × 544; 12,5 s desde 1280 × 720 | 6 s desde 1280 × 720 | — |
| Entrega de 10 s de vídeo | — | 2,2 s copiando; 47 s recomprimiendo con preset slow | — | — |

«La primera» incluye cargar el modelo en memoria. La comparativa completa, con imágenes, está en
[docs/investigacion-imagenes.md](docs/investigacion-imagenes.md).

![Comparativa de modelos](docs/resultados/comparativa.jpg)

## Estructura

```
instalar.sh                 instala y comprueba las herramientas (fuera del repo)
imagen/generar.py           prompt → PNG; arranca y reutiliza imagen/servidor.py
imagen/servidor.py          servidor local que mantiene FastSD cargado y guarda PNG sin pérdida
imagen/en-pausa.sh          ejecuta un comando con ese servidor en pausa y lo reanuda al acabar (a la vez, los dos se estorban)
imagen/profundidad.py       mapa de profundidad (Depth Anything V2 Small)
imagen/capas25d.py          sujeto y fondo rellenado para el 2.5D por capas
imagen/recortar.py          quita el fondo de un objeto (BiRefNet lite)
imagen/ampliar.py           amplía ×2 con EDSR (el de FastSD) y encaja en 1920 × 1080
imagen/cercas.py            los planos cercanos de un corto, recortados de sus planchas y ampliados (bloque «cercas» de imagenes.json)
imagen/pruebas/             banco de pruebas: comparar modelos y montar hojas comparativas
voz/narrar.py               texto o guion → WAV + JSON con los tiempos de cada frase y palabra
voz/alinear.py              tiempo de cada palabra de cualquier voz (alineación forzada)
voz/supertonic_frases.py    síntesis con Supertonic-3 (la usa narrar.py)
voz/pausas.py               alarga o acorta las pausas de una voz ya generada (también dentro de una frase), sin volver a generarla ni a alinearla
voz/oir.py                  transcribe a ciegas la voz (o la mezcla final) y avisa de las frases que no se entienden
audio/musica_ia.py          música de fondo con MusicGen
audio/efectos.py            busca y baja efectos de sonido CC0 (BigSoundBank)
audio/tecleo.py             pista de máquina de escribir con teclas reales
audio/musica.py             música de fondo sintetizada (la primera versión)
audio/mezclar.py            voz + música con agache y volumen estándar
audio/revisar_mezcla.py     cuánto suena cada efecto de un proyecto frente a la voz (antes de renderizar)
video/hf.sh                 HyperFrames con la configuración del entorno (WebGL con llvmpipe, 2 Chromium)
video/chrome-llvmpipe.sh    Chrome para HyperFrames: WebGL en llvmpipe y la página en la CPU
video/entregar.sh           versión de entrega: −15 LUFS y archivo más ligero
video/revisar_entrega.py    comprueba el MP4 entregado (volumen, pico, silencios, bucle) y saca una hoja de fotogramas
video/parpadeos.py          busca en el MP4 lo que aparece y desaparece en 1 a 6 fotogramas, que en la hoja no se ve
video/renderizar_canvas.mjs escena HTML animada → MP4
video/plantilla_titulo.html plantilla de título animado
video/relieve/              vuelos en 3D sobre el relieve real de cualquier sitio (Copernicus DEM), dibujados en la CPU
video/maqueta/              maquetas en 3D a escala, dibujadas en la CPU: una cueva por dentro (cueva.c), las Torres Gemelas (torres.c), lugares reales con su relieve y, si hace falta,
                            su volcán en erupción (paisaje.c), un hombre en el cielo, con mil globos o cayendo de un avión en llamas (globos.c), un Boeing 737 con su cabina (avion.c),
                            un experimento de mesa con la luz de una foto: caminos de luz, metales y enfoque (nucleo.c), un lago que se vacía por un remolino (lago.c), la mina de sal de debajo,
                            con su barro, su ascensor y sus apagones (mina.c), una fosa por dentro, sus capas de tierra y
                            cemento y cuánto pesan (fosa.c), la Tierra entera con sus países y una ruta (orbita.c), el mar en corte, del barco al fondo (mar.c), una grieta en el hielo (grieta.c),
                            dos trincheras con su tierra de nadie, de noche y con velas (trinchera.c), y un rascacielos con su andamio colgado, sus cables y la caída, en tiempo real (torre.c)
estilos/                    las tres pruebas de estilo en HyperFrames y su preparar.sh
videos/anticitera/          el primer vídeo: guion, prompts, preparar-apertura.sh y la apertura en HyperFrames
canales/businessformen/     el primer canal: marca, kit de montaje (montar.py, también para los demás canales), vídeos y cortos
canales/geografia/          canal de prueba de geografía: marca, kit de mapas (geo.py) y cortos
canales/supervivencia/      canal de prueba de historias reales de supervivencia: marca, reglas de sonido y cortos
                            (con sus plantillas comunes en cortos/comun/, donde también están corriente.py, que mueve el agua de una plancha, y tierra.py, que le echa paladas encima o hace saltar el suelo,
                            vapor.py, el vapor o el polvo que sube, nieva.py, la nieve detrás de una ventana y las luces de un árbol, sintesis.py, que compone y sintetiza la
                            música: una caja de música, cuerdas y un coro que tararea, y retoques.py, que arregla lo que FLUX dibuja mal)
canales/RETENCION.md        cómo se escribe y se monta un corto para que se vea entero
canales/preparar-corto.sh   fuentes, texturas, voz, música e imágenes de un corto de cualquier canal
canales/revisar-corto.py    mientras se monta: escenas y anclas, ancho de los rótulos, hoja de fotogramas (con imágenes provisionales), check al final de cada escena y cortes
canales/entregar-corto.sh   render, entrega con los ajustes de los cortos y todas las comprobaciones, en un comando
rastreador/                 nichos y vídeos que funcionan: tiktok.py (dataset), youtube.py (Shorts), desmontar.py; informes/
docs/                       bitácora, investigaciones (imagen, edición y rastreador de nichos), estilo, entorno y resultados
CLAUDE.md                   contexto e instrucciones para Claude en cada sesión
```

## Siguiente paso

Que el usuario vea los cortos 7–9 de BusinessForMen (`salidas/businessformen/cortos/*/entrega/`) y los de los canales
nuevos (`salidas/geografia/cortos/*/entrega/` y `salidas/supervivencia/cortos/*/entrega/`), elija los nombres de los
canales y los publique; medir a las 48 h y
a los 7 días y, mientras, producir la semana con el mismo kit. El plan está en
[docs/bitacora.md](docs/bitacora.md#siguiente-paso).

![Las tres pruebas de estilo](docs/resultados/comparativa-estilos.jpg)

## Licencias

El código del repositorio es del proyecto. Las herramientas y modelos se descargan aparte, cada
uno con su licencia:

- FastSD CPU y stable-diffusion.cpp: MIT. Piper: GPL-3.0 (se usa como programa externo).
- FLUX.3 Image Klein: FLUX Kommunity License, gratis para personas y empresas de menos de 5 M$ al año.
- FLUX.2 klein 4B: Apache 2.0. SDXS: OpenRAIL++.
- HyperFrames: Apache 2.0. GSAP: licencia gratuita de GreenSock. Fuentes de las pruebas: OFL
  (Special Elite: Apache 2.0).
- Depth Anything V2 Small: Apache 2.0. BiRefNet lite: MIT. MusicGen: CC BY-NC 4.0, **solo uso no
  comercial**. Para uso comercial (anuncios, vídeos que se moneticen): ACE-Step 1.5, MIT; su ficha dice que se
  entrenó con música licenciada y libre de derechos y que lo generado se puede usar comercialmente.
- Efectos: BigSoundBank, CC0; biblioteca de HyperFrames, licencia de Pixabay.
- Relieve de los vuelos en 3D: Copernicus DEM GLO-30, uso libre **citándolo** en la descripción de cada vídeo: «© DLR e.V.
  2010–2014 y © Airbus Defence and Space GmbH 2014–2018, cedido en COPERNICUS por la Unión Europea y la ESA».
- Ríos, sendas y puntos del mapa del corto 25 (`recursos/osm.json`): © OpenStreetMap contributors, licencia ODbL; también hay que
  citarlos en la descripción.
- Supertonic-3: Open RAIL-M. Permite uso comercial, pero obliga a avisar de que el contenido está
  generado por máquina y prohíbe suplantar a personas. Alineador wav2vec2 en español: Apache 2.0.
- Voces de Piper: `es_AR-daniela-high` se entrenó con datos CC BY-SA 4.0 (OpenSLR 61) y
  `es_MX-claude-high` con datos Apache 2.0. Conviene revisarlas antes de un uso comercial.
