# Bitácora

## Sesión 1 — 29 de octubre de 2026

Punto de partida: ninguna herramienta instalada. Objetivo final: vídeos largos desde un prompt.

### 1. Animación por código → vídeo

- Primer ejercicio: un anuncio de 5 s en estilo motion graphics, para otro proyecto (no está en este repositorio).
- La técnica que funcionó: una escena en canvas cuyo dibujo depende solo del tiempo, `dibujar(t)`.
  Chromium (Playwright) pinta cada cuadro y ffmpeg une los PNG. Es exacto y repetible.
- Desenfoque de movimiento: dos subcuadros por cuadro (120 por segundo para 60 fps), promediados con
  el filtro `tmix` de ffmpeg. Equivale a un obturador de 180°.
- Codificación: H.264 CRF 16 `preset slow`, yuv420p con etiquetas BT.709, AAC a 192 kbps y `+faststart`.
- Coste: 5 s a 1080p60, unos 40 s de render.
- Quedó como `video/renderizar_canvas.mjs` y `video/plantilla_titulo.html`.

### 2. Música y efectos sintetizados

- Con numpy: bombo, charles, palmas, bajo, pad de acordes, campanas y barridos de ruido con filtro
  móvil, más reverb por convolución. Los golpes caían en el pulso de la animación (125 BPM).
- Volumen: la primera mezcla dio −9,8 LUFS, demasiado comprimida por la saturación. Normalizando antes
  de saturar quedó entre −12 y −13 LUFS.
- Quedó como `audio/musica.py` (fondo de cualquier duración) y `audio/mezclar.py` (agache y −14 LUFS).

### 3. Voz con Piper

- Piper 1.8.0 en un entorno de Python aparte; las voces salen de `rhasspy/piper-voices` en Hugging Face.
- Al principio no bajaban: la página de Hugging Face respondía, pero los archivos grandes salen de su
  CDN (`us.aws.cdn.hf.co`), que hubo que añadir a la red permitida del entorno.
- Voces probadas: `es_AR-daniela-high` (ritmo natural) y `es_MX-claude-high` (lenta; hay que acelerarla
  un 20 % con `--velocidad 0.8`). El usuario aún no ha elegido.
- La pronunciación se comprueba antes de sintetizar con el fonetizador de Piper:
  `piper.phonemize_espeak.EspeakPhonemizer().phonemize('es-419', texto)`. Un nombre propio raro se lee
  bien o se escribe como suena.
- Mezcla: con la música al 35 % mientras habla la voz (agache del 65 %, ataque de 8 ms, liberación de
  180 ms), la voz queda unos 10 dB por encima. Con un agache del 55 % fueron 8 dB, y sin normalizar la
  voz solo 3 dB.
- Quedó como `voz/narrar.py`, que además devuelve el inicio y el fin de cada frase.

### 4. Investigación: imágenes sin GPU

- Método: búsquedas web, README de repositorios públicos leídos por `raw.githubusercontent.com` y
  metadatos de Hugging Face (licencia y si piden cuenta) por su API.
- Descubrimos herramientas y modelos posteriores a la fecha de corte de Claude: FLUX.3 Image Klein
  (15-oct-2026), FLUX.2 klein (ene-2026), Iris-3B y Z-Image-Turbo, y que FastSD CPU y
  stable-diffusion.cpp ya los soportan.
- Descartado: servicios en internet (el texto saldría del entorno) y modelos que no caben en 15 GB
  (FLUX.1-schnell en OpenVINO, Qwen-Image, MOSS-Image, Lens).
- El control de seguridad bloqueó compilar stable-diffusion.cpp hasta que el usuario lo autorizó.
- Detalle y fuentes: [investigacion-imagenes.md](investigacion-imagenes.md).

### 5. Pruebas reales de imagen

- Tres prompts por cinco combinaciones de modelo y motor, a 512 px y semilla 42.
- Lo principal: con el mismo modelo, OpenVINO fue unas 8 veces más rápido que stable-diffusion.cpp.
- FLUX.3 Image Klein: 37 s por imagen. SDXS: 0,5 s. Las estimaciones previas fallaron en los dos sentidos.

![Comparativa](resultados/comparativa.jpg)

### 6. Este repositorio

- Herramientas fuera del repositorio, en `~/herramientas-videos`, instaladas por `instalar.sh` con
  versiones fijadas.
- Probado: instalación desde cero en una carpeta nueva (voz e imagen), generación de imagen y voz con
  ella, y reejecución sobre lo ya instalado (7 s).
- `imagen/servidor.py` existe porque la API de FastSD devuelve JPEG con pérdida.
- En formato de vídeo, 768 × 432, FLUX.3 tarda 53 s por imagen:

![Ejemplos 16:9](resultados/ejemplos-16x9.jpg)

### 7. Nuevo rumbo: edición de nivel agencia

- El usuario no quiere vídeos de «imagen + voz»: quiere edición profesional, de agencia de branding.
  Las imágenes son un recurso del montaje; lo que manda es qué pasa en pantalla, cuándo, dónde y cómo.
- Investigación (web y repositorios públicos) en [investigacion-edicion.md](investigacion-edicion.md).
  Hallazgo principal: **HyperFrames** (HeyGen, Apache 2.0, 2026): vídeo como HTML + GSAP, render
  determinista, ~450 bloques, y guías de motion medidas cuadro a cuadro en películas profesionales.
- Comprobado sin instalar: funciona con nuestro Chromium (`HYPERFRAMES_BROWSER_PATH`), la telemetría
  se apaga con `HYPERFRAMES_NO_TELEMETRY=1`, y Node 22 y FFmpeg ya están.
- Imagen: FLUX.3 Image Klein sigue siendo el mejor viable. Qwen-Image-2.1 e Ideogram 4 lideran los
  rankings pero aquí no caben o tardarían unos 20 min por imagen.
- Tres estilos propuestos en [estilo.md](estilo.md), con fotogramas de estilo hechos aquí. Recomendado:
  **A. Editorial cinematográfico**, con B (suizo) y C (collage) como modos. Pendiente de que el usuario elija.
- Aprendido al hacer los fotogramas:
  - La composición se pide en el prompt de la imagen («sujeto en el tercio derecho, espacio negativo a la
    izquierda»), no se fuerza después recortando: escalar una plancha de 1024 px para encuadrarla la ablanda.
  - Un objeto sin recortar deja su fondo como un rectángulo: para el collage hacen falta recortes reales (BiRefNet).
  - Revisar cada fotograma buscando choques de texto con imágenes y frases destacadas partidas.
  - FLUX.3 a 1024 × 576 tarda unos 90 s por imagen con el modelo cargado.

### 8. Pruebas de los tres estilos

- El usuario pidió una prueba de 16:9 y 10 s en cada estilo para decidir, y dio permiso para instalar lo
  necesario. Resultado en [estilos/](../estilos/README.md): «El faro», con la misma historia, voz e
  imágenes en los tres; cambian la puesta en escena, la tipografía, el tratamiento, la música y el sonido.

![Comparativa de estilos](resultados/comparativa-estilos.jpg)

- **HyperFrames 0.8.216** instalado con npm en `~/herramientas-videos/hyperframes` (`./instalar.sh edicion`).
  `video/hf.sh` lo lanza con la configuración del entorno. Render de 10 s a 1080p30 en esta CPU:
  A 2 min 1 s (WebGL por software), B 2 min 31 s, C 3 min 14 s (el desenfoque de una cámara que gira y
  escala obliga a capturar con capturas de pantalla, más lentas). `check` y `snapshot` tardan 7–17 s.
- **Imágenes**: FLUX.3 a 1280 × 720 tardó 138–211 s por imagen. «Negative space for a title» hizo que FLUX
  escribiera letras inventadas en la imagen: no nombrar el texto en el prompt y añadir «no text».
- **Profundidad**: Depth Anything V2 Small (Apache 2.0, ONNX) da mapas limpios en 3 s por imagen
  (`imagen/profundidad.py`). Desplazar una imagen con su profundidad dobla el borde del sujeto; se
  resolvió en capas (`imagen/capas25d.py`, OpenCV del entorno de FastSD): 1,5 s por imagen.
- **Recortes**: BiRefNet lite (MIT, ONNX) recorta la brújula pedida «sobre fondo blanco» en 27 s
  (`imagen/recortar.py`). HyperFrames trae `remove-background`, sin probar.
- **Voz**: Whisper (el `transcribe` de HyperFrames) entendió «Caucao» y se desvió hasta 0,8 s en los
  tiempos. Piper 1.8 da la alineación de fonemas si su entorno tiene `onnx`: `voz/narrar.py` ahora devuelve
  el inicio y el fin de cada palabra, exactos.
- **Música**: MusicGen estéreo small (Meta, CC BY-NC: no comercial) en el entorno de FastSD:
  12 s de audio en 50–55 s (`audio/musica_ia.py`). Los tempos pedidos salieron bien (120 y 90 BPM medidos).
  La guía de sonido de HyperFrames desaconseja sintetizar música con código: por eso un modelo.
- **Efectos**: la biblioteca de HyperFrames (21 sonidos, licencia de Pixabay) no tiene papel, cinta ni
  sello. Freesound, Pixabay y la web de Wikimedia están bloqueados o limitados (403 y 429), y la búsqueda
  de Openverse no responde. **BigSoundBank** sí llega y es CC0: `audio/efectos.py` busca, comprueba la
  licencia de cada sonido y baja WAV. `audio/tecleo.py` arma una máquina de escribir con teclas reales.
- **Fuentes**: de Google Fonts vía jsDelivr (`@fontsource`): Cormorant Garamond, Hanken Grotesk, Archivo
  variable, IM Fell English, Special Elite y La Belle Aurore.
- **Mezcla**: con las pistas separadas en HyperFrames (agache con `data-automation`, limitador en la voz)
  salieron −16,2, −15,5 y −17,9 LUFS. `video/entregar.sh` los iguala a −15 LUFS y baja el peso (A pasó de
  75 MB a 23 MB: el grano dispara el bitrate).
- **Memoria**: cargar BiRefNet mientras el servidor de imágenes tenía FLUX cargado llenó los 15 GB y el
  sistema mató el servidor. Apagarlo (`generar.py --parar`) antes de otros modelos.
- Revisión con `check` de HyperFrames: encontró textos con poco contraste sobre el cielo (resuelto con una
  «ventana» de etalonaje), tipografía por debajo de 28 px (el mínimo legible en un móvil), un subtítulo
  que no daba tiempo a leer y un primer fotograma vacío. También da falsos avisos; están en el README de
  `estilos/`.
- Después de entregar se corrigieron tres detalles en el repositorio que no están en los vídeos enviados:
  la firma de A entra en 7,7 s en vez de 8,3 s, y en B se quitó el recorte del iris al abrirse y se
  marcaron las máscaras del pie.

### 9. La voz principal

- El usuario quería una voz masculina de español latinoamericano neutro; daniela (acento argentino) se
  queda como segunda voz. Se buscó en Hugging Face (modelos de voz en español ordenados por tendencia,
  «me gusta» y descargas) y se probó la misma frase con cada candidata, igualada a −16 LUFS:

| Voz | Tono medio (F0) | Tiempo (frase de 7 s) | Notas |
| --- | --- | --- | --- |
| Piper `es_MX-claude-high` | 187 Hz | 6,5 s | aguda; Whisper entendió «vio» por «guió» |
| Piper `es_MX-ald-medium` | 146 Hz | 2,9 s | igual con «guió» |
| **Supertonic-3 M1** | 134 Hz | 2,8 s | **la elegida** |
| Supertonic-3 M2 / M3 / M4 / M5 | 88 / 98 / 119 / 95 Hz | 2,4–3,7 s | M2 la más grave |
| Kokoro-82M `em_alex` / `em_santa` | 132 / 138 Hz | 2 s | con espeak `es-419` para el seseo |
| VoxCPM2 (diseño de voz por descripción) | — | 47–78 s, más 68 s de carga | 2B, 5 GB; corre en CPU en bf16 |

- **Elegida: Supertonic-3 M1** (Supertone, ONNX). Muy rápida: unas 2,5 veces más rápida que el tiempo
  real. Ya es la voz por defecto de `voz/narrar.py`; `./instalar.sh voz` la instala con sus 10 voces.
- **Licencia de Supertonic-3: Open RAIL-M.** Permite uso comercial, pero su anexo A prohíbe difundir el
  contenido sin avisar de forma clara de que está generado por una máquina: **cada vídeo con esta voz
  debe decirlo** (descripción o rótulo).
- Tiempo de cada palabra: Supertonic no lo da. `voz/alinear.py` hace alineación forzada CTC con un
  wav2vec2 en español (`jonatasgrosman/wav2vec2-large-xlsr-53-spanish`, Apache 2.0, 1,3 GB): frente a la
  alineación exacta de Piper, 17 ms de error medio y 40 ms como máximo en el inicio de cada palabra.
  Whisper (whisper.cpp de HyperFrames) quedó en 160 ms de media y 630 ms como máximo; con DTW (que solo
  funciona con `-nfa`, sin flash attention), en 135 ms y siempre tarde.
- `narrar.py` con M1: la narración de «El faro» (7 s) sale en 14 s con síntesis y alineación.
- El control de seguridad bloqueó instalar Kokoro, Supertonic y VoxCPM2 hasta que el usuario los
  autorizó por su nombre. phonon-40m-es (solo español, 40M) pide cuenta de Hugging Face.
- Se borraron VoxCPM2 y Kokoro para liberar disco (quedaban 3,9 GB). Si un canal futuro pide otra voz, se
  reinstalan: `uv pip install kokoro==0.9.4 "misaki[en]"` o `voxcpm==2.0.3` con torch 2.8 de CPU.

### Decisiones

- Imagen: FastSD CPU con OpenVINO. Calidad: FLUX.3 Image Klein. Bocetos: SDXS. Si el uso pasa a ser
  comercial: FLUX.2 klein 4B (Apache 2.0).
- **Estilo de la casa: A, editorial cinematográfico.** Lo eligió el usuario al ver las pruebas: «le diste
  vida a las imágenes». B y C quedan en `estilos/` por si un tramo los pide como modos.
- **Voz principal: Supertonic-3 M1.** Segunda voz: Piper `es_AR-daniela-high`. Todo vídeo con Supertonic
  avisa de que la voz está generada por máquina (licencia Open RAIL-M).
- Edición: HyperFrames + GSAP. Apoyo: Depth Anything V2 Small (2.5D), BiRefNet lite (recortes),
  MusicGen estéreo small (música, no comercial) y BigSoundBank (efectos CC0).
- Todo en local, sin APIs externas.
- Prompts de imagen en inglés, descriptivos.

### Pendiente

- ~~Definir el nicho de los vídeos y la forma de trabajar~~ (hecho en la sesión 2).
- Idea del usuario para más adelante: con el sistema montado, varios canales de nichos distintos, cada uno
  con su voz (y quizá su modo de estilo). Ahora se elige la voz del nicho principal; el sistema debe dejar
  elegir la voz por canal.

## Sesión 2 — 29 de octubre de 2026, noche

### 1. Nicho y primer vídeo

- Nicho del primer canal: **historia y misterios**. Lo eligió el usuario entre cuatro (con historias de
  negocios, ciencia y casos sin resolver): encaja con el estilo A y FLUX dibuja bien épocas, lugares y
  objetos sin depender de caras ni de fotos reales.
- Primer vídeo: **el mecanismo de Anticitera**, de 8–10 min, porque deja animar engranajes y diales con
  gráficos vectoriales, no solo con imágenes. Fuentes reunidas: Wikipedia (inglés y español), el modelo
  de la UCL de 2021 (Scientific Reports: 30 engranajes en 82 fragmentos, un tercio del aparato), el anillo
  de 354–355 agujeros de Glasgow (2024; Freeth lo discute) y el preprint de Mar del Plata de 2025 sobre
  atascos (sin revisar; sus autores piden cautela).

### 2. Velocidad: dónde se va el tiempo y qué se ganó

El usuario pidió, antes de empezar, hacer el proceso más rápido sin bajar la calidad y sin cambiar la
forma de trabajar. Todo se midió aquí con la prueba de 10 s del estilo A.

- **La máquina cambia entre sesiones.** Esta era un Xeon Cascade Lake a 2,8 GHz (4 núcleos, AVX-512 VNNI,
  **sin AMX**); la de la sesión 1 tenía AMX. FLUX.3 a 1280 × 720 tardó aquí 328 s por imagen (4 pasos de
  ~75 s, el texto 16 s y el VAE unos 10 s), frente a 138–211 s en la sesión 1. MusicGen, 69–96 s por 12 s.
- **Disco al reanudar.** La sesión volvió de una copia guardada: la primera lectura de cada archivo iba a
  10–40 MB/s, y el servidor tardó 17 min en dar la primera imagen (11 de ellos esperando al disco). Un
  archivo ya leído se lee después a 2,2 GB/s. `./instalar.sh precargar` lee las herramientas (15 GB) en
  bloques grandes, cuatro archivos a la vez: 5 min 51 s, en segundo plano.
- **Render del estilo A: de 195 s a 100 s por cada 10 s de vídeo, con la misma imagen** (en PNG sin
  comprimir, un 0,001 % de los píxeles cambia en 1 nivel). El shader de las planchas tomaba 16 muestras
  por píxel también sin desenfoque; ahora toma una. Con el cuadro más barato, HyperFrames pasa solo de 1
  a 2 Chromium (calibra el número según lo que tarda un cuadro): el shader viejo con 2 a la fuerza, 168 s.
  - 3 y 4 Chromium no mejoran (105 y 104 s): con 2, la CPU ya va llena.
  - Sin las planchas, el texto solo tarda 25 s: el WebGL por software (SwiftShader) sigue siendo unas tres
    cuartas partes del coste.
  - A 24 fps, 87 s (−14 %). `--quality draft`, para revisar: 72 s. `high` (preset fast) y las texturas en
    RGBA no cambian nada.
- **Entrega sin recomprimir.** Renderizar ya con `--crf 20` y entregar con `entregar.sh … copiar`:
  2,2 s por cada 10 s, frente a 47 s con la recompresión en preset slow (unos 40 min para 9 min de
  vídeo). Contra una referencia sin pérdida (`--crf 0`), la calidad sube: PSNR 41,3 dB y SSIM 0,949
  frente a 40,5 dB y 0,941 de render a CRF 16 más recompresión. Pesa algo más: 30 MB frente a 23 por
  cada 10 s. Si hay que recomprimir, preset medium: 27 s con la misma calidad que slow. Las pasadas de
  volumen ya no decodifican la imagen (`-vn`).
- **FLUX.3** (la misma semilla y el mismo prompt que `faro.png`, comparados a tamaño real):
  - 3 pasos: 246 s en vez de 328, muy parecida, con algo menos de textura en el cielo y el mar. 2 pasos:
    175 s, claramente más plana y blanda. Se queda en 4 salvo que el usuario decida otra cosa.
  - Caché de compilación de OpenVINO (FastSD la desactiva): la carga baja de 69 s a 14 s, pero ocupa
    5,1 GB de disco. No se activa: basta con no recargar el modelo a mitad de un trabajo.
  - La cuantización dinámica de OpenVINO ya está activa con el mejor valor (grupo 32: 19 s por paso a
    512 px; sin ella, 29 s; con 128, 31 s).
  - El coste crece más que los píxeles: 18,5 s por paso a 512 × 512 y 72 s a 1280 × 720 (3,5 veces los
    píxeles, 4 veces el tiempo). Generar a 960 × 544 y ampliar ×2 con EDSR: ver el apartado 3.
- **Música**: MusicGen en lote, 4 pistas de 10 s a la vez en 123 s (31 s cada una) frente a 53,5 s una
  sola. Conviene generar todas las piezas de un vídeo juntas: `audio/musica_ia.py` ya las agrupa en lotes
  de 4 (`--lote`). Las pistas cambian respecto a generarlas sueltas con la misma semilla.
- **Voz**: Supertonic M1 dijo 58 s de narración en 41 s. La alineación pasaba la pista entera de una vez
  por wav2vec2, cuya atención crece con el cuadrado de la duración: 9 min pedirían unos 46 GB de RAM.
  Ahora va frase a frase (`alinear.py --frases`, que usa `narrar.py`): 20 s frente a 28 s en 1 min, con
  los mismos tiempos (inicios a 6 ms de media, 17 ms como máximo) y mejor el final de la última palabra.
- **Servidor de imágenes**: `generar.py --parar` no lo apagaba mientras generaba (atendía una petición
  cada vez y no contestaba a `/estado`) y se quedó encendido con 12 GB mientras arrancaban otros modelos.
  Ahora contesta siempre y sigue generando de una en una.
- Visto y no probado: renderizar en la nube de HeyGen o en Lambda (sacaría el proyecto de la máquina) y
  MusicGen convertido a OpenVINO (otro modelo que bajar, sin cifras publicadas). Mesa llvmpipe en lugar de
  SwiftShader: probado en el apartado 3.

### 3. EDSR y llvmpipe (pruebas pedidas por el usuario)

El usuario eligió **4 pasos y 30 fps** (la calidad manda) y pidió probar el EDSR y llvmpipe.

- **EDSR** (el ampliador ×2 de FastSD, `rupeshs/edsr-onnx`, 5,5 MB; `imagen/ampliar.py`): 7 s desde
  960 × 544 y 12,5 s desde 1280 × 720. FLUX a 960 × 544 tarda 166 s (pasos de 38 s), la mitad que a
  1280 × 720. Comparado con la misma imagen (la de 1280 reducida) y midiendo la nitidez con la varianza
  del laplaciano en la linterna y el muro:
  - camino de ahora (1280 + Lanczos y máscara de enfoque): 326 y 147;
  - **1280 + EDSR: 397 y 181**, más nítida y limpia por 11 s más;
  - 1120 + EDSR: 245 y 92; 960 + EDSR: 219 y 64 (960 + Lanczos: 116 y 44).
  - Para ganar tiempo no sirve: desde 960 o 1120 recupera los bordes pero no la textura fina, la misma
    clase de pérdida que con 3 pasos. Sí sirve para ampliar las planchas de 1280.
  - En «manos» y «haz», 1280 + EDSR frente al camino de ahora: piel 210 frente a 160, latón 204 frente a
    174, faro y reflejos 272 frente a 201, cielo 329 frente a 242; sin halos ni artefactos. Las estrellas
    siguen todas, pero salen como puntos más finos y algo menos brillantes (sin el halo de la máscara de
    enfoque): en un cielo nocturno que deba leerse, reforzarlas en el etalonaje.
- Al reanudar la sesión otra vez, `./instalar.sh precargar` tardó 55 s: el disco ya estaba casi todo en local.
- **llvmpipe**: Ubuntu responde (`archive.ubuntu.com`), así que se instalaron `libegl1` y `libegl-mesa0`
  (la parte EGL del Mesa 25.2.8 de la máquina). El shader de las planchas a 1920 × 1080, aislado: 51 ms
  por cuadro frente a 139 ms de SwiftShader (con desenfoque, 194 frente a 394).
  - En HyperFrames, con `--browser-gpu` (llvmpipe para todo): estilo A 83,5 s frente a 94 s, estilo B
    118 s frente a 138 s, pero solo texto **36 s frente a 25 s**: dibujar el texto y el CSS con llvmpipe
    es más lento que en la CPU.
  - Con `video/chrome-llvmpipe.sh`, que deja el WebGL en llvmpipe y dibuja y compone la página en la CPU:
    **estilo A 70 s, estilo B 114 s, solo texto 24 s**. Los cuadros salen iguales salvo el dibujo del grano
    (el azar del shader usa `sin()`, que cada motor calcula a su manera): sin grano, PSNR 48–50 dB y 6
    niveles como mucho; ningún píxel del texto cambia más de 30 niveles.
  - En modo «hardware» la calibración de HyperFrames elige 1 Chromium (85 s): `hf.sh` pone 2 por cada 4
    núcleos si no se pide otra cosa.
- **Preset fast** (`--quality high --crf 20`): la misma calidad que medium contra una referencia sin
  pérdida (PSNR 41,205 dB los dos, SSIM 0,9480 y 0,9479), un 3 % más de peso y el render de 72,5 s a 65,6 s.
- Total en esta máquina: **los 10 s del estilo A, de 195 s al principio de la sesión a 66 s.**

| 9 min de vídeo en esta máquina (35 planchas, 6 piezas de música de 30 s) | Al empezar la sesión | Ahora |
| --- | --- | --- |
| Cargar FLUX en una sesión reanudada | 11 min | en segundo plano (precarga) |
| Planchas FLUX.3, 4 pasos, 1280 × 720 | 191 min | 191 min (+7 min si se amplían con EDSR) |
| Voz y tiempos de palabras | no cabía en la RAM | ~9 min |
| Música | 17 min | ~25 min (con pistas de 30 s, medido en la apertura; en lote) |
| Render a 30 fps | 175 min | ~56 min (6,2 s por segundo, medido en la apertura) |
| Entrega | ~40 min | ~2 min |
| **Total de máquina** | **~7,5 h** | **~4,8 h** |

Las planchas son ya el 70 % del tiempo y, con 4 pasos a 1280 × 720, solo bajan en una máquina con AMX
(138–211 s por plancha en la sesión 1, frente a 328 s aquí). Mientras se generan, Claude escribe las
composiciones, así que ese tiempo no se suma al suyo.

### 4. La apertura de «El mecanismo de Anticitera» (34 s)

El usuario pidió hacerla de una vez, sin paradas. Proyecto en `videos/anticitera/` (guion, prompts, semillas
y `preparar-apertura.sh` para rehacerlo todo; la composición en `apertura/`, con SPEC.md, STORYLINES.md y
REVIEW.md). Datos comprobados en la Wikipedia: Kontos y los buzos de Symi, 1900, 45 m; el mecanismo, sacado en
1901 como un solo bulto y visto con un engranaje en 1902; la rueda mayor, de 13 cm y 223 dientes.

- Forma: un zoom continuo en el que cada plano abre el siguiente (el rayo trae el amanecer, el barrido baja
  al buzo, la oscuridad del fondo descubre las estatuas, un oscurecido lleva al bronce, el escáner revela la
  rueda y se atraviesa su buje). El título solo lo dice la pantalla, tras la última palabra de la voz.
- El escáner revela los contornos de la propia plancha (`lineas_rueda.py`: bordes de Canny solo en la corona,
  los radios y el buje), así que cuadra con la imagen por construcción. El tren de ruedas del título usa
  dientes del mecanismo real (64, 38, 48 y 24), engranados y girando con sus relaciones.
- Tiempos en esta máquina (sin AMX): voz 29,7 s en 43 s; música, 2 variantes de 30 s en lote en 573 s (2,2
  veces lo que salía extrapolando desde pistas de 10 s); 5 planchas de 312–375 s; EDSR 11–12,5 s cada una;
  profundidad y capas 2–2,5 s. Recursos en total: 38 min 40 s. Render: 34 s en 210 s (6,2 s por segundo de
  vídeo, llvmpipe y 2 Chromium), 86 MB; la entrega, a −14,9 LUFS copiando el vídeo.
- La revisión (check, `snapshot --review`, costuras y hoja de móvil) encontró y se corrigió: la franja
  borrosa de las capas 2.5D en la isla y las estatuas (`capas25d.py --suavidad 0.012 --margen 12`), flechas
  que parecían barras, una línea guía sobre un rótulo, un dato bajo una rueda, el empuje lento del fondo al
  final (un tic de vídeo generado), dos tiempos de lectura cortos, la tormenta inicial demasiado floja
  (−34,6 dB de media frente a −18,5 con la voz: subida 8–10 dB) y la música solo 7 dB bajo la voz (ahora ~10).
- Música: la variante 1, elegida midiendo (la 2 tenía el 71 % de la energía bajo 150 Hz, inaudible en un móvil).
- `subtitulos.srt` para YouTube, sacado de los tiempos de cada palabra (`subtitulos.py`, sin palabras sueltas).
- Aviso de la licencia de Supertonic en pantalla al final: «Voz sintética generada por IA».
- Al reanudar la sesión otra vez, la precarga tardó 7 min 32 s.

### Decisiones (sesión 2)

- Nicho: historia y misterios. Primer vídeo: Anticitera, de 8–10 min.
- **FLUX.3 con 4 pasos a 1280 × 720 y vídeo a 30 fps** (elección del usuario).
- Render: el shader de una muestra sin desenfoque; WebGL con llvmpipe y la página en la CPU
  (`video/chrome-llvmpipe.sh`, lo pone `hf.sh` si está el EGL de Mesa); 2 Chromium por cada 4 núcleos;
  el render final con `--quality high --crf 20` y la entrega copiando el vídeo.
- Al reanudar una sesión, `./instalar.sh precargar` en segundo plano.
- Orden de un vídeo largo, cargando cada modelo una sola vez: guion → voz y tiempos → música (todas las
  piezas en un lote) → planchas de FLUX en un lote, en segundo plano mientras Claude escribe las
  composiciones → profundidad y capas → render por capítulos → entrega.

### Pendiente (sesión 2)

- Que el usuario vea la comparación y diga si las planchas se amplían con EDSR (más nitidez, 11 s más por
  plancha) en lugar de con Lanczos y máscara de enfoque.
- Un kit de componentes del estilo A (plancha 2.5D, rótulos, capítulos, subtítulos, datos) que se rellene
  desde el guion, para escribir 9 minutos de composiciones sin hacerlas a mano una a una; y, si el usuario
  quiere, subagentes en paralelo por capítulos (la guía de HyperFrames lo recomienda a partir de 6 escenas).

## Sesión 3 — 30 de octubre de 2026

El usuario vio la apertura («estuvo genial») y pidió el vídeo completo, trabajando sin paradas mientras él no
estaba. El trabajo de la sesión 2 estaba en otra rama sin unir: se trajo por avance rápido.

### 1. La máquina y los tiempos

- Esta vez la CPU tiene AMX (como en la sesión 1). FLUX.3 a 1280 × 720 con 4 pasos: **82–98 s por plancha** (85–92 lo
  normal; 172 s si coincide con la voz). En la sesión 2, sin AMX, 328 s. EDSR: 6 s por plancha (12,5 s en la 2).
- MusicGen, pistas de 30 s: 2 a la vez en 297–305 s; 4 a la vez en 410 s (1070 s compartiendo la CPU).
- La sesión se reanudó a mitad desde una copia guardada: todo lo que había en disco siguió ahí (planchas, música),
  pero no los procesos. La precarga tardó 8 min 50 s; los lechos de música, leídos en frío, 5 min 21 s.

### 2. La voz, reproducible

- **Supertonic no era determinista**: parte de `np.random.randn` sin semilla y cada ejecución daba otra toma (en la
  apertura, palabras hasta 0,3 s más tarde y 0,4 s más de duración). `voz/supertonic_frases.py` fija ahora la semilla
  de cada frase con el CRC32 de su texto: dos ejecuciones dan el mismo WAV, byte a byte.
- Para no tocar la apertura ya aprobada, `voz/ajustar.py` estira o encoge cada tramo entre palabras ancla (atempo de
  ffmpeg, sin cambiar el tono) hasta los tiempos de la composición: 8 anclas, todos los tramos a menos de un 3 %.
  Las anclas que pedían un 10–29 % se quitaron: se oiría.
- La narración de los ocho capítulos (1263 palabras, 8 min 26 s de voz) salió en 8 min 33 s, a la vez que FLUX.

### 3. Guion y datos

- Ocho capítulos tras la apertura: el olvido (1902–1951), cómo se miró dentro (Price, Karakalos, Wright, 2005), el
  frente, la Luna que acelera (perno y ranura), las espirales de la cara trasera, los planetas (UCL 2021), quién lo
  hizo y lo que queda sin saber (Glasgow 2024, Mar del Plata 2025). Unos 10 min con la apertura.
- Datos comprobados con búsquedas web; fuentes y cautelas en `videos/anticitera/FUENTES.md`. Los nombres difíciles se
  escriben como suenan para la voz («Prais», «Máikel Rait», «Glásgou») y los subtítulos los devuelven a su ortografía.

### 4. El kit del estilo A (`videos/anticitera/kit/`)

- `montar.py` arma cada capítulo como proyecto de HyperFrames desde una descripción corta (`montaje/capN.py`): tomas
  de plancha con su cámara y su paso (corte con oscurecido, barrido, oscuro, destello, zoom a través), rótulos
  (etiqueta, nombre, cifra con contador, dato con tachado, título, «a máquina», pie), líneas guía, gráficos y sonidos.
  **Todo se ancla a la palabra de la narración** (`w("palabra")`), así que rehacer la voz no descuadra nada; avisa de
  las palabras que salen más de una vez y de los rótulos que no dan tiempo a leer.
- `planchas.html`: el motor de la apertura con caché de texturas y saturación por plano. `ayuda.js`: los gráficos son
  función del tiempo (evento `hf-seek`), y pueden seguir la cámara de la plancha (una rueda dibujada sobre la de la
  lupa o la de la radiografía).
- Gráficos (`graficos/`): rueda, frente (rueda mayor, zodíaco, 365 días, Sol, Luna y esfera de fases), órbita de
  Kepler con marcas de igual tiempo, perno y ranura (±6,5°, ejes a 1,1 mm, montado sobre la rueda que gira), espirales
  (235 y 223 casillas, signos Σ y Η, dial de los juegos), tercio conservado, mapa (costas de Natural Earth, `mapa.py`),
  línea de tiempo, griego (ΠΛΑΝΗΤΑΙ, ΨΞΒ, ΨΜΒ), retrógrado, cosmos de anillos, anillo de 354 agujeros y atasco.
- Fallos encontrados al revisar: ids de rótulos repetidos entre tomas (todas comparten documento, y GSAP animaba los
  de otra), anclas en la primera aparición de una palabra repetida («cuenta», «fragmentos», «dos»), etiquetas en
  versalitas más anchas de lo calculado (unos 46 px por letra a 28 px con 0,32 em) que pisaban los dibujos, y patrones
  de trazos medidos en unidades de `pathLength` en vez de píxeles.

### 5. Recursos

- 28 planchas nuevas en 48 min con su EDSR, profundidad y capas. Se reencuadraron dos: Olimpia (unas gradas parecían
  modernas) y la radiografía (salió a la izquierda). Rodas (casas blancas y barcos de otra época) se cambió por el mapa.
- Música: una pieza por capítulo; **las piezas 4 y 5 tenían el 98 % y el 65 % de la energía bajo 150 Hz** y se
  rehicieron (0 % y 6 %). `audio/lecho.py` las extiende a la duración del capítulo con fundidos de potencia constante
  y las deja a −16 LUFS.
- Efectos CC0 de BigSoundBank: manivela, interruptor, zumbido de transformador, máquina de escribir, grillos, fuego,
  yunque, monedas, cajón, pasos.

### 6. Render y unión

- `check` sin errores en los nueve proyectos; los avisos que quedan, explicados en `videos/anticitera/REVIEW.md`.
- **Render de los nueve proyectos: 28 min 41 s** para 9 min 58,5 s de vídeo, a 2,7–3,0 s por segundo (la apertura,
  34 s en 103 s; los capítulos, con sus dibujos, 2,8 s por segundo). En la sesión 2, sin AMX, eran 6,2 s por segundo.
- `unir.sh` une sin recomprimir (1 min 16 s). Las partes salían de −18,2 a −20,8 LUFS (el capítulo IV, 2,6 dB más
  bajo que la apertura): ahora cada una se iguala a −19 LUFS en coma flotante antes de unirlas. El total, a −15,2 LUFS;
  el pico real, a −1,3 dB (con el tope de −1,5 de `entregar.sh` el AAC acababa en −0,9: `PICO=-2`).
- El vídeo: 1920 × 1080 a 30 fps, 17 956 cuadros, 1,1 GB. Subtítulos de todo el vídeo (244) en
  `videos/anticitera/subtitulos.srt`, con la ortografía real de los nombres, y los minutos de cada capítulo en
  `capitulos.txt`. Una versión a 720p para verlo en el móvil.
- Tiempo de máquina de todo el vídeo en esta CPU: planchas con su posproceso 48 min, voz 9 min, música unos 15 min,
  render y unión 30 min: **unas 1 h 45 min**, la mitad que lo estimado en la sesión 2 sin AMX (~4,8 h).

![Anticitera en 16 fotogramas](resultados/anticitera-hoja.jpg)

### Decisiones (sesión 3)

- EDSR para ampliar las planchas (lo recomendado en la sesión 2; la nitidez se nota en piel, latón y reflejos).
- Un proyecto de HyperFrames por capítulo, unidos sin recomprimir (`unir.sh`); el sonido de cada parte se recorta a la
  duración exacta de su vídeo antes de unirlo.
- Las imágenes son ilustraciones generadas: lo dice la tarjeta final, junto al aviso de voz sintética.

### 7. Revisión tras la primera entrega (y pausa)

- **Lo que dijo el usuario:** la edición bajó mucho respecto a la apertura de 35 s; en muchas partes no se entiende lo
  que se ve (una plancha con glifos inventados mientras la voz habla de letras griegas) y quedó en «imágenes con voz».
- **Diagnóstico** con `videos/anticitera/kit/auditar.py` (24 fotogramas por minuto, cada uno con lo que dice la voz en
  ese instante): imágenes que no corresponden a lo dicho, planos de 8 a 20 s sin que pase nada, letra pequeña para
  el móvil y esquemas finos y abstractos.
- **Reglas de la revisión:** un plano por idea (de 3 a 6 s); en cada plano, una acción anclada a la palabra que la
  nombra (un aro con guía y rótulo, un foco, el escáner, un golpe de zoom, un dibujo); etiquetas de 36 px y datos de
  46 px; trazos más gruesos; cambiar las planchas que contradicen a la voz.
- **Piezas nuevas** (en `graficos/`): `senal` (aros que siguen la cámara de la plancha, foco, guía y rótulo con halo
  oscuro, aro a trazos que cae), `rayos` con `kit/rayosx.py` (un escáner que deja ver una versión «radiografía» de la
  plancha con ruedas ocultas), `inscripcion` (letras griegas que aparecen con la luz rasante), `grieta` (grietas que se
  abren con ancho variable) y `lunas` (la Luna noche a noche, con pasos desiguales). `frente` nombra las agujas, enciende
  las fases una a una y se acerca a cada anillo cuando la voz lo nombra. `montar.py`: `D(..., tam=)`.
- **Planchas nuevas:** `tapa2` (bronce liso, base de la inscripción), `fragmentos`, `vitrina2` y `bulto`; 86–88 s cada
  una con FLUX.3 (la primera, 383 s con la carga del modelo).
- **Hecho:** capítulos I y II rehechos, revisados y renderizados (`renders/cap1.mp4` y `cap2.mp4`; los de la primera
  versión, en `renders/v1/`). El II se le envió al usuario como piloto, a 720p. El III tiene el montaje nuevo escrito
  (`montaje/cap3.py`) sin revisar ni renderizar; del IV al VIII, sin revisar. Las versiones anteriores de los montajes,
  en `montaje/capN_v1.py`.
- **Decisión:** el usuario para aquí Anticitera, sin gastar más tiempo en este vídeo, y cambia de rumbo (ver el
  punto 8).

### 8. Nuevo rumbo: BusinessForMen

- **El canal:** BusinessForMen, en español. Negocios para un público sobre todo masculino: gestión empresarial,
  administración de recursos, organización interna, branding, marketing digital, negociación y éxito empresarial,
  con la idea de hacerse un caballero profesional con mentalidad de negocios. Marca premium, con un rojo propio y
  negro. No es un documental (salvo que el tema lo pida) y los vídeos no llevan capítulos.
- **Regla del canal:** se debe entender; si no se entiende, no comunica. Edición «HIPER PRO» (término del usuario):
  de estudio y de agencia.
- **Decidido con el usuario:** el nombre es BusinessForMen (sin apóstrofo, que YouTube no admite en el identificador);
  seguimos en este repositorio; mismo método y mismas licencias hasta que avise de que se monetiza; la voz,
  Supertonic-3 M1.
- **Primer paso:** pruebas de marca, tres identidades con el mismo texto (unos 15 s), cada una con su logo animado y
  una miniatura, en `canales/businessformen/marca/`.

### 9. Pruebas de marca de BusinessForMen

- **Qué:** tres identidades con el mismo texto de 13,6 s sobre la MAAN (la mejor alternativa a un acuerdo negociado),
  cada una con su logo animado al final y una miniatura: **Sastre** (burdeos `#8E1B2C`, Bodoni Moda y Jost, lenta y
  fina), **Consejo** (carmesí `#B0122F`, Inter Tight y Plex Mono, rápida, cortes secos) y **Lacre** (rojo lacre
  `#B3261E`, Archivo Narrow e Instrument Serif, tipografía que golpea y un sello que se estampa). Detalle en
  `canales/businessformen/marca/README.md`; se repiten con su `preparar.sh`.
- **Medido:** voz, 1 min 47 s; música, 3 × 20 s en 207 s más 49 s de carga; imagen de FLUX, 113 s con la carga;
  render, de 30 a 32 s por vídeo de 18,8 s (todo CSS: 1,7 s por segundo de vídeo, frente a los 2,8 s del estilo A con
  WebGL); entrega a −15 LUFS, de 2,7 a 3,5 MB.
- **La música de «Consejo»:** la primera tenía el 90 % de la energía bajo 150 Hz («pulse» da sub-bajo). Se pidieron dos
  más brillantes: una con el 75 % por encima de 150 Hz (la elegida) y otra con el 82 % por encima de 6 kHz (casi solo
  agudos). Pedir instrumentos del registro medio y medir siempre.
- **Lo que enseñó HyperFrames:** las plantillas no pueden estar en la raíz del proyecto (cuentan como otra
  composición); las capas a pantalla completa empiezan ocultas por CSS; animar `letter-spacing` da saltos; un subrayado
  absoluto dentro de un elemento en línea no se ve (hace falta `inline-block`); y partir una palabra en letras hace que
  `check` cuente cada letra como una palabra al medir el tiempo de lectura.
- **Enviado al usuario:** la hoja comparativa y los tres vídeos. Falta que elija.

### 10. La marca elegida y el primer guion

- **Decidido con el usuario:** la marca es la ruta **Consejo**. Los vídeos tienen que ser impredecibles: nada de
  «texto a un lado e imagen al otro» repetido como una plantilla de PowerPoint (el defecto de Anticitera), golpes de
  marca como la pantalla roja de «Estás pidiendo», storytelling con casos reales de empresas y guiones de estudio.
- **Escrito:** las reglas de edición y un repertorio de quince recursos (`canales/businessformen/EDICION.md`), y el
  borrador del primer vídeo, «Por qué quiebran empresas que ganan dinero»
  (`canales/businessformen/videos/01-flujo-de-caja/GUION.md`): hilo en W. T. Grant, eco en Carillion, contraste en
  Amazon y cuatro reglas; 964 palabras, unos 7 min con el ritmo medido de la voz (2,57 palabras por segundo).
- **Datos comprobados con búsquedas** y anotados con su fuente en el guion; quedan tres por contrastar en una segunda
  fuente antes de producir.

### 11. Producción: el primer tramo del vídeo 1 (0:00–2:28)

- **El usuario aprobó el guion** y pidió producir los primeros 2–3 minutos de una vez. Hecho: del gancho a «crecer
  hasta morir», con el logo al final (2 min 28 s).
- **Kit del canal** (`canales/businessformen/kit/`): `montar.py` junta las escenas (una subcomposición por escena,
  anclada a las palabras de la voz), la música y los efectos; `marca.css` y `ayuda.js` son la marca Consejo y sus
  animaciones. 18 escenas en `videos/01-flujo-de-caja/escenas/`, cada una con un recurso distinto del anterior
  (`EDICION.md`): cifras que cuentan, la pantalla roja, un titular recreado, la pregunta a negro, cuadros que se llenan,
  la factura sobre el taller, la pantalla partida, CAJA con monedas dentro, el ciclo de caja con el punto que lo
  recorre, el sello PENDIENTE, el almacén que se queda sin color, la línea de los plazos y la gráfica que acaba en rojo.
- **Medido:** voz de 143,3 s en 1 min 12 s (2,6 palabras por segundo, más rápida de lo calculado: el tramo de 2:43 del
  guion dura 2:23); tres imágenes de FLUX, 110 s la primera con la carga y 84 s las otras; cuatro músicas de 20 s en
  un lote, unos 4 min; render, 205 s para 2 min 28 s (1,4 s por segundo de vídeo; todo CSS y SVG, sin WebGL); entrega
  a −15,2 LUFS, 29 MB. Enviado al usuario.
- **La música, otra vez:** la primera tanda («pulse», «driving electronic») salió con el 94 % y el 99 % de la energía
  bajo 150 Hz; en la segunda, las dos de cuerdas punteadas, con el 74 % y el 71 %. Se usan dos de cuerdas frotadas con
  marimba (0 % y 26 %).
- **Lo que rompió HyperFrames:** el CSS de cada subcomposición queda encerrado bajo su `data-composition-id`, así que
  la raíz de la plantilla no puede llevar estilos (hace falta un contenedor interior); las tildes de las mayúsculas
  asomaban por encima de la máscara (ahora las palabras suben desde el 140 %); `trocea()` perdía los `<br>`.

### 12. El vídeo 1, completo (6 min 19 s)

- **El usuario vio el primer tramo** («¡Está BRUTAL, qué estilazo!… te mantiene enganchado») y pidió terminarlo.
  Hecho: la historia de W. T. Grant, Carillion, Amazon, las cuatro reglas y el cierre, con 25 escenas nuevas (43 en
  total) y el logo al final. El gancho sigue igual: la voz nueva da los mismos tiempos en el primer tramo (0 palabras
  distintas en las 384 primeras), así que sus escenas no se tocaron.
- **Datos contrastados** antes de escribir: Carillion, 376 M£ en dividendos entre 2012 y 2016, 217 M£ más que la caja
  de sus operaciones (informe del Parlamento), unos 420 contratos públicos, 29 M£ en caja frente a casi 7.000 M£ en la
  liquidación; W. T. Grant, operaciones que no generaban caja hasta 1973 (Largay y Stickney) y 37,8 M$ de beneficio
  en el ejercicio cerrado en enero de 1973. La línea de beneficio de 1966–1973 se dibuja en «forma aproximada» y solo
  se rotulan los extremos, que tienen fuente.
- **Recursos y tiempos:** voz completa (98 frases, 374,7 s) en 4 min 15 s; cuatro músicas más (semilla 13) en 267 s,
  esta vez todas limpias de graves (1 %, 6 %, 2 % y 13 % bajo 150 Hz: piano y chelo, cuerdas sostenidas, piano
  eléctrico con violines, cuerdas y piano); tres imágenes de FLUX con su EDSR en 5 min 15 s (la tienda de los 60, la
  tienda vacía y la grúa sobre un hospital, las tres a la primera); 77 fotogramas de revisión en 37 s.
- **Recursos de la segunda parte:** el mapa de Estados Unidos (us-atlas, dominio público) con mil puntos que se
  encienden desde Lynn y, más tarde, se apagan hacia allí; el gráfico de beneficio plano y caja hundida, con lo
  atrapado entre las dos; el depósito con agujero (entra deuda, salen dividendos); el sello QUIEBRA que sacude el plano;
  el estudio de 1980 recreado y la línea de tiempo «10 años antes»; 1975 que gira como un cuentakilómetros hasta 2018;
  las barras de dividendos con lo que no salió del negocio en rojo; 120 cuadros, uno por día; 29 M£ frente a un cuadrado
  rojo 241 veces mayor, a escala; IMPRUDENCIA, ARROGANCIA, CODICIA; AL REVÉS boca abajo; la línea de tiempo del ciclo
  negativo de Amazon; la carta de 2004 con BENEFICIO tachado; las cuatro reglas con su índice (semanas, la tabla de
  13 semanas con la 9 en rojo, el ciclo que encoge, la flecha que choca con un muro); la tienda vacía con LE FALTABA
  CAJA; el tercer golpe rojo, LA CAJA ES REALIDAD; y la llamada a suscribirse con el botón de la marca.
- **Revisión de director** sobre los fotogramas con la frase de la voz debajo. Se corrigió: el año con punto de miles
  («1.963»), el nombre que pisaba el mapa (el mapa bajó), la tarjeta que asomaba antes de entrar, el «$» que tocaba la
  pila, la cifra que se salía del margen, un punto rojo en el extremo de cada trazo aún sin dibujar (remates redondos:
  ahora `traza()` lo oculta hasta que empieza; también lo tenía el primer tramo), el «2018» que se cortaba antes de
  aterrizar y que dejaba un hueco junto al 1 (cifras tabulares: ahora cada columna va a su sitio con el avance medido
  de cada cifra) y la carta que se transparentaba bajo el texto. `check`: sin errores ni avisos.
- **Para subir** (`canales/businessformen/videos/01-flujo-de-caja/PUBLICACION.md`): título, descripción con fuentes,
  los avisos (voz generada con IA, MusicGen CC BY-NC, imágenes generadas) y etiquetas; dos miniaturas (`miniatura.sh`:
  las cifras +38 M$ / −120 M$ o GANABA DINERO / Y QUEBRÓ); subtítulos SRT (`kit/subtitulos.py`) con los nombres bien
  escritos («Dóbliu Ti Grant» → «W. T. Grant», `recursos/pantalla.json`) y las cantidades en cifras.
- **Render y entrega:** 8 min 48 s para 6 min 19 s (1,39 s por segundo de vídeo, como el primer tramo; todo CSS y
  SVG); entrega a −15,1 LUFS, pico real −1,6 dBTP, 76 MB. Los fotogramas sacados del MP4 coinciden con la revisión.
- **El sonido de los golpes:** los `impact-bass` son casi todo subgrave (97–100 % de la energía bajo 80 Hz) y subían
  a −11 LUFS momentáneos, 5 LU por encima de la voz durante más de un segundo (en un móvil no se nota; con auriculares
  o en una tele, sí). `video/entregar.sh` tiene ahora `GRAVES=-20`: comprime la banda bajo 120 Hz (relación 4) antes
  de normalizar, sin tocar el vídeo. Con eso quedan a 1–2 LU de la voz, con picos como los de la propia voz.
- **Miniaturas:** la A (+38 M$ / −120 M$) y la B (GANABA DINERO / Y QUEBRÓ), sobre la tienda vacía; las dos se leen
  a tamaño de móvil. En la primera versión de la A el bloque rojo tapaba la etiqueta CAJA.
- **Se rompió y se arregló:** editar `preparar.sh` mientras corría (la trampa ya anotada): se devolvió el archivo a su
  versión hasta que acabó. `const L` en una plantilla chocaba con la `L` de `ayuda.js` (el JS de la plantilla comparte
  ámbito con las ayudas). Un `tl.set(…, 0)` no se pinta en el primer fotograma de la escena: lo que nace oculto va con
  CSS o con `fromTo`.

## Sesión 4 — 30 de octubre de 2026, tarde

Máquina nueva (Xeon con AMX). El trabajo de la sesión 3 estaba en otra rama sin unir: se trajo por avance rápido. La
instalación se hizo en dos pasadas: el `instalar.sh` de `main` y luego el nuevo, que añade EDSR y el EGL de Mesa.

### 1. Tres cortos verticales para Reels, TikTok y Facebook

- **Pedido del usuario:** tres vídeos cortos del canal para las tres apps; investigar temas, tipo de vídeo y edición;
  ganchos más agresivos; sin «sígueme» al final ni logos de las apps, para subir el mismo archivo a las tres.
- **Investigación** (búsquedas web; casi todo guías de marketing, sin datos oficiales): el gancho decide en 1–3 s y el
  fotograma 0 hace de portada; lo educativo funciona en 30–60 s; muchos lo ven sin sonido (subtítulos quemados);
  zonas seguras distintas en cada guía (se tomó la más conservadora); el bucle hace que se vuelva a ver; Instagram no
  recomienda Reels con marca de agua de otra app (Mosseri, 2021) y el logo propio no penaliza; TikTok y Meta piden
  marcar el contenido generado con IA. Las reglas quedaron en `canales/businessformen/cortos/README.md`.
- **Temas** (casos reales, lejos de los ya muy vistos como Blockbuster o Kodak), uno por área del canal:
  «La cláusula» (negociación: IBM y la cláusula de Microsoft), «La cuerda» (organización: la fábrica de Fremont, NUMMI
  y la cuerda andon) y «Para siempre» (marca: De Beers y el anillo de diamantes). Cada dato con dos fuentes, leídas
  aquí cuando se pudo (la transcripción de This American Life, Wikipedia); en `GUION.md` de cada corto.
- **Formatos:** el error de un gigante, antes y después con giro, el mito desmontado. Gancho escrito en el fotograma 0,
  un golpe rojo para la lección (dos en el 3) con la firma BFM dentro, y bucle: el último plano vuelve al primero.

### 2. El kit, en vertical

- `kit/montar.py`: `formato(1080, 1920, voz0=0.1, cola=…)`, subtítulos quemados (`subtitulos()`, grupos de 1–4
  palabras con la palabra que suena en un bloque rojo; `sin_subtitulos()` donde la pantalla ya lo escribe), plantillas
  comunes (`cortos/comun/golpe.html`), efectos propios en `<trabajo>/sfx/` y `kit/corto.css` (zona segura: lo que se lee
  entre x 80–940 e y 200–1130; subtítulos de 1168 a 1320). Los vídeos horizontales siguen igual.
- Los subtítulos no parten nombres («Estados | Unidos») ni cantidades («75.000 | dólares») y escriben «5 %»: el «por
  ciento» se marca antes de pasar las cifras, que si no convierten «ciento» en «100».
- Efectos reales de BigSoundBank (CC0): firma a lápiz, papel, caja registradora, puerta de coche, copa, persiana,
  cuerda, cuchillo, timbre industrial y máquina de escribir con campanilla. `audio/graves.py` mide los graves.

### 3. Recursos y tiempos (Xeon con AMX)

- **Voz:** el primer corto, 2 min 55 s (carga en frío de Supertonic y del alineador); los otros dos, 28 s cada uno.
  Duraciones: 47,8, 48,1 y 52,7 s.
- **Música:** cuatro candidatas de 30 s en 10 min 9 s. Dos salieron con el 85 % y el 99 % de la energía bajo 150 Hz
  (unas cuerdas en staccato que con otra semilla habían dado un 0 %): segunda tanda, 13 min 7 s compartiendo la CPU, con
  tres limpias. Además de los graves hay que mirar la energía por tramos: una se apagaba a los 15 s y otra a los 25 s.
- **Imágenes:** siete de FLUX.3 a 720 × 1280, 87–97 s cada una (337 s la primera, con la carga) y EDSR a 1080 × 1920 en
  6 s. Todas valieron a la primera; tres pidieron recolocar el texto (el anillo en el centro; la fábrica limpia, clara).
- `check`, unos 20 s por corto; `snapshot --review`, 45 s.

### 4. La revisión

- `check` encontró: el bloque de la firma pisado por la frase del golpe (las frases de 150 px partían en tres renglones:
  las mayúsculas de Inter Tight 800 ocupan unos 0,6 em por letra), textos que no duraban lo que se tarda en leerlos,
  «FOR» negro sobre rojo (2,8:1) y texto oscuro bajo el subrayado rojo de la cláusula.
- **Revisión de director** con las hojas de fotogramas: tras el gancho había casi un segundo de negro (el 25 aparecía
  al decirlo: ahora cuenta desde el corte), arranques de escena vacíos (las cinco figuras, la rejilla de anillos y la
  línea del precio están desde el corte), el golpe rojo vacío medio segundo (la etiqueta va grande, palabra a palabra)
  y el sello rosado: `mix-blend-mode: destination-out` no existe en CSS; el desgaste va con `mask-image`, como en el vídeo 1.
- Lo que el dibujo sí casa: la cuerda dibujada cae en la misma x y con el mismo amarillo que la de la foto, así que el
  corte de «una cuerda» a la imagen es un corte casado.

### 5. Render y entrega

- **Render** (`--quality high --crf 20`): 85, 78 y 84 s para 48,8, 49,2 y 53,8 s de vídeo (1,6–1,7 s por segundo; todo
  CSS y SVG). **Entrega** con `GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar`: −14,3, −14,4 y −14,4 LUFS, pico real
  −1,7/−1,8 dBTP; 19, 11 y 10 MB. 1080 × 1920, 30 fps, H.264 y AAC: el mismo archivo para las tres apps.
- Los fotogramas sacados de los MP4 coinciden con la revisión. El sonido empieza a los 0,11 s y llega hasta el último
  fotograma (`hf.sh audio`): el bucle no tiene silencio. Medido, no escuchado.
- Lo más flojo: los arranques de tres escenas (De Beers, «General Motors quiso copiarlo», «La gente no compra»), unos
  0,2 s casi en negro antes de la primera palabra; y la música, elegida por la descripción y las medidas, sin oírla.
- Para subir, `PUBLICACION.md` de cada corto: texto, etiquetas, fuentes y el aviso de IA (voz, imágenes y música).

### 6. Tres cortos más, que se entiendan mejor (30–31 de octubre)

- **Pedido del usuario:** «3 vídeos más, con mejor edición y que se entiendan un poco más, de temas interesantes».
- **Temas**, cotidianos y con una sola idea cada uno: «El ancla» (precios y negociación: el iPad a 999 $ que cayó a
  499 $ en la presentación de 2010, y la ruleta trucada de Tversky y Kahneman, 1974), «El perrito» (modelo de negocio:
  el perrito con bebida de Costco, a 1,50 $ desde 1985; las cuotas de socio son el 1,9 % de lo que ingresa y equivalen
  al 51 % del beneficio operativo, informe 10-K de 2025) y «La pizza» (marketing y honestidad: Domino's dijo en un
  anuncio de 2009 que su pizza era mala, cambió la receta y sus ventas en los mismos locales subieron un 14,3 % el
  trimestre siguiente). Cada dato con sus fuentes en el `GUION.md` del corto; donde no coinciden (el año de la frase de
  Costco, las palabras exactas de Jobs), el guion no lo concreta.
- **Para que se entienda:** una fecha por corto como mucho, frases cortas, la voz un 4 % más pausada
  (`recursos/velocidad`, que lee `preparar.sh`) y un dibujo para cada mecanismo: el 999 se queda tachado y en la regla
  mientras se lee el 499; la ruleta y las dos respuestas en barras; las dos barras enteras de Costco (en la de lo que
  ingresa, las cuotas son una raya; en la del beneficio, más de la mitad); la columna de ventas que sube.

### 7. Lo nuevo de la edición

- **Transiciones que solapan las escenas** (`entrada=` en `escena()`): la cortina roja de la marca, barridos y subidas
  con un filo rojo en el borde, e iris que se abre desde un objeto (el 999, el perrito). Son un `clip-path` en la raíz de
  la escena; la anterior se alarga lo que dura la entrada, en pistas alternas y con `z-index` creciente.
- **2.5D por capas:** Depth Anything V2 Small (`imagen/profundidad.py`: 7,8 s la primera, 1 s las demás) y
  `imagen/capas25d.py` (1–3 s) separan el frente del fondo, y `profundidad()` los mueve a ritmos distintos. Se probó en
  cinco fotos y se quedó en tres: el auditorio (el público en silueta delante de la pantalla), el perrito (corte en 0,08:
  delante, el perrito, el vaso y la mesa; detrás, solo el negro) y las manos con la masa (0,3). En la pizza y en el
  almacén el corte cruzaba la pizza y las estanterías con una franja borrosa: ahí va un acercamiento sin capas.
- **El texto, dentro de la foto:** el 999 $ y el 499 $ en la pantalla del auditorio; las críticas, proyectadas en la
  sala de reuniones.
- Ninguna escena empieza vacía (el golpe rojo sí, 0,2 s, con el impacto: es el golpe) y cada cifra sale en la palabra
  que la dice (el 999 que se inclina en «entonces» y cae a 499, el 25 % y el 45 %, el +14,3 %).

### 8. Recursos y tiempos (Xeon con AMX; la máquina se reinició a mitad)

- **Voz:** 51,2, 47,6 y 42,0 s de narración, en 44, 28 y 25 s.
- **Música:** una tercera tanda de MusicGen, cuatro candidatas de 30 s en 9 min 15 s. Una se apagaba a los 20 s; las
  otras tres, con el 1–8 % de la energía bajo 150 Hz, son los lechos de los tres cortos.
- **Imágenes:** seis de FLUX.3 en 84–89 s cada una (120 s la primera, con la carga); EDSR, 6 s. Tras el reinicio se
  rehízo el perrito sobre fondo oscuro (en la bandeja roja, el texto blanco no se leía y no tenía nada de premium):
  412,9 s, porque el modelo se leyó en frío; con `./instalar.sh precargar` antes no habría pasado.
- **Render:** 80, 78 y 70 s para 52,2, 48,5 y 43,1 s de vídeo (1,6 s por segundo, como los cortos 1–3).

### 9. Revisión y entrega

- `check` y las hojas de fotogramas encontraron: titulares que partían en un renglón más (las mayúsculas, otra vez:
  ahora con `<br>` puestos a mano y `nowrap`), una clase `.pal` que chocaba con la de `trocea()`, el `small` de los
  nombres de las críticas que `trocea()` se comía, `className` en `tl.set` (GSAP no lo anima: el resaltado va con
  `backgroundColor`), un riser que dejaba un hueco en silencio y fotos que no servían para el texto (la pizza y la masa,
  demasiado claras: el texto va en una tarjeta grafito).
- **Revisión de los MP4**, con fotogramas sacados a tamaño real (en la hoja de miniaturas no se veía): la franja
  borrosa del 2.5D cruzaba la pizza (también en el fotograma 0, la portada), el pan del perrito y las estanterías del
  almacén; con el perrito recortado en 0,15, el interior del vaso salía con una mancha oscura (está más lejos que su
  borde: se recortó en 0,08). La ruleta, al subir, tapaba «TVERSKY Y KAHNEMAN» con su puntero. Y «Lo dijo en la tele»
  no estaba en el fotograma 0 (`aparece(…, 0, 0.01)` empieza invisible) y su segunda etiqueta partía en dos renglones.
  Arreglado, comprobado con `snapshot --at` y vuelto a renderizar.
- **Entrega** (`GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar`): −14,5, −14,6 y −14,7 LUFS, pico real −1,8, −1,7 y
  −1,5 dBTP; 9,4, 14 y 12 MB. Sin silencios en ningún punto (el bucle no se corta). El corto 4 salió primero con un pico
  real de +1,4 dBTP: el limitador de loudnorm, en modo dinámico, no alcanza el primer instante, y el golpe del gancho
  está en el fotograma 0. `entregar.sh` pone ahora 3 s de silencio delante de loudnorm y los quita después: −1,8 dBTP.
- Lo más flojo: la música, otra vez elegida por la descripción y las medidas, sin oírla.

## Sesión 5 — 30 de octubre de 2026, noche

Máquina nueva (Xeon con AMX). `main` sigue en la sesión 1; el trabajo de la 4 estaba en otra rama sin unir y se trajo
por avance rápido. **Instalación completa en 2 min 31 s** (la estimación era de 5–10 min). El usuario avisó de que otra
sesión de Claude puede trabajar a la vez en el repositorio: cada una en su rama, mirando la otra antes de cada commit.

### 1. Investigación: un rastreador de nichos virales para cortos

- **Pedido del usuario:** dejar de hacer contenido a ciegas; buscar en repositorios públicos una herramienta que
  rastree nichos potentes y virales de vídeo corto que podamos recrear. Detalle y fuentes en
  [investigacion-rastreador.md](investigacion-rastreador.md).
- **La red ya no es la de la sesión 1:** desde aquí llegan YouTube (web, RSS y la API oficial, que solo pide clave),
  TikTok, Instagram, la Graph API de Meta y el RSS de Google Trends. Reddit da 403 y la API de GitHub está cerrada
  para esta sesión (los README, por `raw.githubusercontent.com`; la fecha del último commit, con un `git clone`
  sin blobs).
- **No hay una herramienta abierta que lo haga todo.** Para Shorts, los buscadores de atípicos (Bangermap,
  yt-competitor-outlier-pipeline, viral-shorts; Outlier-Lab solo para vídeos largos) usan el mismo método: el
  múltiplo de un vídeo sobre la mediana de su propio canal. TikTok e Instagram solo tienen scrapers no oficiales,
  frágiles y contra sus términos (TikTok-Api pide la cookie de una sesión y proxys; instaloader, iniciar sesión).
  TrendRadar es de noticias de portales chinos; last30days, para documentar un tema.
- **El hallazgo:** un dataset de Hugging Face con 5.598 millones de vídeos de TikTok (vistas, guardados, compartidos,
  idioma, país, hashtags, texto en pantalla, marca de IA; un archivo por mes hasta octubre de 2026, 460 GB). Se
  recogió con la API privada de la app (contra los términos de TikTok) y es CC BY-NC. El visor de Hugging Face lee
  filas sueltas, pero su filtro da error 500 con ese tamaño: para consultarlo hace falta DuckDB.
- **Probado con código propio:** el RSS de un canal de YouTube da sus 15 últimos vídeos con las vistas, y los Shorts
  llevan `/shorts/` en el enlace (la lista `UUSH…` de solo Shorts da 404 por RSS). El Creative Center de TikTok
  redirige a «TikTok One Creative Suite», una aplicación sin datos en el HTML. El RSS de Google Trends da 10 búsquedas
  por país, de actualidad. El control de seguridad paró una comprobación con un User-Agent de navegador
  («Bot Check Circumvention»): las pruebas van con peticiones normales a fuentes públicas u oficiales.
- **Recomendación:** un rastreador propio con tres piezas, el mapa de nichos de TikTok (dataset y DuckDB, una vez al
  mes), los Shorts atípicos de la semana (API de YouTube y RSS) y el desmontaje de cada atípico (gancho, cortes,
  estructura) para recrear la mecánica con el kit, nunca el contenido.

### 2. El rastreador de nichos, construido y probado

- **Lo decidió el usuario:** usar el dataset de TikTok (sabiendo de dónde salen sus datos), instalar lo necesario y
  «crear una bestia de los nichos». Creó una clave de la API de YouTube (datos públicos) y la guardó como secreto del
  entorno. La primera vez el proxy la mandaba como `Authorization: Bearer` y Google respondía 401 («Expected OAuth 2
  access token»); con la cabecera `X-Goog-Api-Key` y sin prefijo, funciona. Esta sesión la vio sin reiniciarse.
- **Instalado** en `~/herramientas-videos/rastreador` (22 s, 81 MB): DuckDB 2.0.0, yt-dlp 2026.10.26 y pytz.
  DuckDB baja sus extensiones por http y sin proxy, y fallaba: httpfs se baja por https y se instala del archivo
  (`./instalar.sh rastreador`, probado desde cero en una carpeta nueva).
- **`rastreador/tiktok.py`:** extrae los vídeos en español de un mes leyendo solo las columnas necesarias. Septiembre:
  5.066.308 vídeos en 263 s, 230 MB en local, 5,4 GB de RAM; agosto, 4.957.042 en 271 s. Después, ranking de
  nichos, temas por palabras y vídeos destacados en 6–16 s. Cuenta lo orgánico (sin anuncios ni colaboraciones) y los
  vídeos de 7 a 31 días: antes de los 7 días la mediana es de 240 vistas, después de unas 800.
- **Sesgos del dataset medidos:** 55 de los 99 millones de vídeos de septiembre son de Estados Unidos (en español, la
  mitad); no dice quién publica cada vídeo; y cada mes se mide en otro momento (agosto, sobre todo con 30–50 días y con
  menos vídeos recientes), así que el crecimiento salía de +200 a +1.400 % en casi todo. Ahora se comparan cuotas y
  aciertos relativos, y el informe se queda con la foto de un mes.
- **`rastreador/youtube.py`:** Shorts recientes por tema con su múltiplo sobre la mediana de su canal (RSS), vistas por
  hora y por suscriptor. Ordenando por vistas, la API no hace caso del idioma (0 de 50 en español para «ideas de
  negocio»); por relevancia, 34–44 de 50. Una búsqueda de 100 resultados, 3–5 s y unas 202 unidades; doce temas, 66 s.
- **`rastreador/desmontar.py`:** planos (detección de escenas de ffmpeg), transcripción con tiempos (whisper small en
  español de HyperFrames: 95 s la primera vez, con la descarga de 488 MB), palabras por segundo, gancho y hoja de
  fotogramas. Probado con un vídeo sintético con voz de M1: cortes al segundo exacto y transcripción sin errores.
  **Bajar vídeos de YouTube o TikTok desde aquí no se puede** (YouTube: «Sign in to confirm you're not a bot» y 403;
  TikTok rechaza la petición) y no se esquiva: el usuario guarda el vídeo desde la app y lo sube.
- **Primer informe** ([rastreador/informes/2026-10-30.md](../rastreador/informes/2026-10-30.md)), lo principal:
  - En TikTok en español, la ficción en serie hecha con IA es lo que más acierta: «frutinovelas» (71 % IA) llega a
    100.000 vistas en el 32,5 % de los vídeos, 6,3 veces la media (5,2 %); «brainrot», el 44,7 %. Lo marcado como IA,
    en conjunto, rinde algo menos (4,4 %): funciona cuando el formato es suyo.
  - Los vídeos de 60–180 s aciertan 2,5–3 veces más que los de menos de 30 s (8,2–10,1 % frente a 3,2–3,3 %). Los
    cortos del canal (48–54 s) están en la franja del 4,3 %.
  - «Negocios» en bloque acierta el 2,2 %: lo que funciona es concreto (ideas de negocio 18,3 %, historia 15,7 %,
    pastelería 18,4 %, banco 14,5 %, millonario 12,2 %). En Shorts, negociación e historia de empresas tienen 16 y 15
    atípicos; branding, ninguno.

### 3. Arbitraje entre idiomas: el nicho para un canal nuevo

- **Pedido del usuario:** sin el sesgo de BusinessForMen y sin frutinovelas, qué nicho probaría una semana en un canal
  de Shorts y una página de Reels de Facebook; mejor aún, lo que funciona en otros países y en español está poco
  explotado, para hacerlo mejor.
- **Hecho:** `tiktok.py` extrae varios idiomas en una lectura (inglés 31,3 M y portugués 1,3 M de vídeos de septiembre en
  297 s) y tiene `hueco`: la cuota de cada nicho en el otro idioma frente a la del español, con 25 nichos y sus hashtags
  en tres idiomas (`rastreador/equivalencias.json`). La primera versión hacía una consulta por nicho y tardaba más de
  2 min; con una pasada por idioma, 19 s.
- **Medido:** el español está menos saturado (5,2 % de los vídeos llega a 100.000 vistas; inglés 2,4 %; portugués
  6,5 %). Los vídeos de 60–90 s aciertan el doble que los de 30–60 s en los tres idiomas. Huecos: supervivencia (4,5),
  historias de Reddit (4,3), crimen real y animales (2,7); geografía acierta 3,5× en español con solo 336 vídeos al
  mes. En Shorts (unas 2.450 unidades de cuota): historias de Reddit, mediana de 56.100 vistas en español; geografía,
  9.800 (38.400 en inglés); supervivencia, 1.300 (18.900 en inglés).
- **Recomendación** ([rastreador/informes/2026-10-30-hueco.md](../rastreador/informes/2026-10-30-hueco.md)): geografía
  explicada con mapas animados, 60–90 s, dos al día durante una semana. Es donde nuestra ventaja (mapas vectoriales,
  motion graphics) pesa más, sin derechos de terceros ni riesgos. Reservas: historias reales de supervivencia (el hueco
  más puro) e historias de Reddit (los números más altos, pero con problemas de derechos y de contenido reutilizado).

### 4. Dos canales nuevos: geografía y supervivencia, un corto de cada uno

- **Pedido del usuario:** dos canales de YouTube y dos páginas de Facebook para probar geografía e historias reales de
  supervivencia, con una estrategia de retención excepcional y guiones más sencillos pero intrigantes; un vídeo de cada
  nicho, usando las herramientas que hagan falta (FLUX incluido).
- **La estrategia de retención** ([canales/RETENCION.md](../canales/RETENCION.md)): diez reglas, cada una con su
  porqué: el golpe en el fotograma 0, la pregunta abierta antes de los 10 s, un reenganche cada 15–20 s, algo que cambia
  en pantalla cada 1–3 s, el pago al 75–90 %, el último fotograma igual al primero (bucle), 60–90 s (la franja que
  acierta el doble en los tres idiomas), frases cortas y subtítulos quemados salvo cuando la pantalla escribe en grande
  lo que dice la voz. Con un esqueleto de guion por nicho y la lista de revisión (P0, P1, P2).
- **El kit, para varios canales:** `montar.py --canal canales/<canal>` toma la marca de `marca/canal.json` (nombre,
  fondo, voz, fuente y colores de los subtítulos) y sus `marca.css` y `corto.css`; sin `--canal`, BusinessForMen como
  siempre. `canales/preparar-corto.sh <canal> <corto>` deja fuentes, texturas, voz, candidatas de música con sus graves
  medidos e imágenes de FLUX ampliadas a 1080 × 1920.
- **Voces:** las nueve de Supertonic-3 con la misma frase, transcritas con Whisper para ver cuál se entiende mejor.
  Geografía, **F4** (femenina, clara, unas 3,2 palabras por segundo); supervivencia, **M2** (masculina, grave, de
  narrador). Las dos, distintas de la M1 de BusinessForMen.
- **Geografía** (`canales/geografia/`): marca de mapa (océano azul noche, tierra pizarra, el protagonista en amarillo
  `#FFC531`; Archivo e IBM Plex Mono) y `kit/geo.py`: fronteras de Natural Earth (dominio público, por jsDelivr),
  fronteras compartidas, recortes, una proyección azimutal local para comparar a escala real y medidas propias. Chile:
  4.274 km de norte a sur y 93 km en lo más estrecho, a 31,6° S (las cifras oficiales: unos 4.270 km y 90 km a 31°37′ S).
- **Corto 1, «¿Por qué Chile es tan largo?»** (59,7 s, 9 escenas): Chile puesto sobre Europa, de Noruega al Sáhara;
  tres razones (la muralla de los Andes, el tratado de 1881 con la frontera en las cumbres que dividen las aguas, la
  guerra del Pacífico y sus unos 700 km más al norte) y el bucle: «Y por eso Bolivia no tiene mar. Pero esa es otra
  historia», que deja en pantalla la pregunta del principio.
- **Supervivencia** (`canales/supervivencia/`): marca de cuaderno de campo (negro, naranja bengala `#FF5E1A`, Barlow
  Condensed y Special Elite a máquina). **Corto 1, «La chica que cayó del cielo»** (Juliane Koepcke, Perú, 1971;
  69,4 s, 14 escenas): el final va delante (17 años, cayó 3.000 m, sobrevivió); la historia, en presente y contada por
  días, con un contador que cruza el vídeo; la regla del padre aparece tachada en el segundo 29 y no se lee hasta el 42
  (bucle abierto de 13 s); «iban 92 personas», 92 puntos que se apagan menos uno, y vuelve el primer plano.
- **Medido (Xeon con AMX):** la voz, 59,1 s en unos 40 s y 68,7 s en unos 46 s (frase a frase y alineada); la música,
  dos candidatas de 30 s por canal en un lote (339 y 388 s); FLUX.3 Klein a 720 × 1280, de 109 a 276 s por imagen (2
  para Chile y 8 para Juliane, parte de ellas mientras se renderizaba Chile), y EDSR a 1080 × 1920 en 7–10 s; el render
  de Chile, 276 s con FLUX a la vez y 221 s solo (al rehacerlo); el de Juliane, 171 s.
- **Graves de la música, medidos antes de usarla:** en geografía, una candidata con el 3 % de la energía bajo 150 Hz (la
  elegida) y otra con el 79 % que además se apagaba a los 25 s; en supervivencia, una que se apaga (de −23 a −76 dB) y
  otra con el 30 % que crece de −25 a −17 dB (la elegida: sube con la historia).
- **La revisión** (fotogramas de cada escena, mirados como un director): títulos que partían línea, rótulos sobre el
  amarillo sin fondo, el perfil de los Andes en dientes de sierra, una gota visible antes de tiempo, etiquetas que se
  pisaban, el contador de días que empezaba en el 4, la ficha de la regla pequeña, «Día 9» sobre un cielo blanco, texto
  blanco sobre naranja (2,6:1; ahora oscuro), subtítulos que repetían lo que la pantalla escribe en grande (SOLA, NO LA
  VEN, SOBREVIVIÓ UNA) y «SOBREVIVIÓ UNA» encima de los puntos. Las trampas nuevas, en CLAUDE.md.
- **Entregas:** `salidas/geografia/cortos/01-chile/entrega/chile.mp4` (59,7 s, −14,0 LUFS, −1,9 dBTP, 9,7 MB; rehecho tras
  ver en el MP4 la cabecera del tratado encima de «ESQUEMA» y «ARGENTINA» tocando las cumbres) y
  `salidas/supervivencia/cortos/01-juliane/entrega/juliane.mp4` (69,4 s, −14,4 LUFS, −1,4 dBTP, 40 MB: el grano y la
  lluvia sobre fotos a sangre pesan cuatro veces más que los mapas). En los dos, el último fotograma es el primero (en
  Juliane, 1,9 de diferencia media sobre 255; en Chile, 0,5) y el sonido llega hasta el final (en Chile
  baja de −50 dB solo en los últimos 0,07 s). La ficha de publicación de cada uno (títulos, texto, fuentes y aviso de voz, imágenes y música
  generadas) está en su `PUBLICACION.md`, y los nombres propuestos para los canales, en su `CANAL.md`.
- **Lo que no se pudo comprobar:** qué día vio Juliane los gusanos y cuándo encontró el arroyo (ni su libro ni las
  entrevistas lo fechan): el contador de días es orientativo entre la caída y el refugio, y su ficha lo dice.

## Sesión 6 — 31 de octubre de 2026

La misma máquina (Xeon con AMX), con todo instalado; `./instalar.sh precargar` en segundo plano al empezar.

### 1. Los efectos de sonido, medidos (y corregidos en Juliane)

- **Pedido del usuario:** dos cortos nuevos para el canal de supervivencia, «cuidado con los efectos de sonido».
- **`audio/revisar_mezcla.py` (nuevo):** rehace la voz, la música y los efectos desde el `index.html` del proyecto (con
  sus volúmenes, recortes, fundidos y la automatización de la música) y mide la sonoridad momentánea (EBU R128, con el
  `ebur128` de ffmpeg). Por cada efecto: su peor momento frente a la voz y el volumen que cabe. Unos 10 s por proyecto,
  sin renderizar. Trampa: ffmpeg solo escribe la sonoridad de cada ventana con `-v verbose`.
- **Lo que tenía Juliane:** los efectos, en conjunto, **+1,4 LU por encima de la voz**; 39 efectos en 70 s (33 por
  minuto); el trueno, +8,5 LU sobre la voz; los dos golpes `impact-bass-2`, +13 y +15; el viento del principio, +9; y,
  a la vez, las teclas y un «whoosh» entre 19 y 28 LU por debajo (no se oían). 18 de los 39 pasaban del límite. En la
  revisión por fotogramas no se ve nada de esto: hay que medirlo.
- **Reglas del canal** (en `canales/supervivencia/CANAL.md` y en la lista P0 de `canales/RETENCION.md`): la voz manda
  (cada efecto, al menos 8 LU bajo ella mientras habla; en una pausa, no más de 3 LU bajo su nivel medio), un ambiente
  por lugar en vez de un efecto por palabra, golpes solo donde algo golpea en pantalla y uno grave por vídeo, ningún
  sonido de interfaz (pop, click, riser, whoosh) y 10–15 efectos por minuto como mucho.
- **Juliane, rehecho:** 17 efectos (15 por minuto), 0 avisos, los efectos 17,4 LU bajo la voz; la música del
  principio, de −6 a −8 LU bajo la voz. Vuelto a renderizar (218 s, con FLUX a la vez) y a entregar: 69,4 s,
  −14,6 LUFS, −1,6 dBTP, el bucle limpio (1,9 de diferencia media sobre 255) y ningún hueco de sonido.

### 2. Dos historias más, elegidas con el rastreador

- **Medido** (`rastreador/youtube.py`, unas 1.800 unidades de cuota): `nicho` sobre seis historias da medianas de 1–2 k
  en los dos idiomas, porque solo cuenta los Shorts que declaran su idioma. Buscando cada historia (10 años, por vistas
  por hora): **Harrison Okene**, 5,3 M, 5,3 M y 1,6 M en inglés (este, de hace 25 días) y como mucho 16.500 en
  español; **José Salvador Alvarenga**, 3,8 M y 2,3 M en inglés y ya 2,7 M y 546.000 en español; Poon Lim, 234.000.
- **Elegidas:** Okene (el hueco más claro) y Alvarenga (la demanda en español está probada, el protagonista es
  salvadoreño y la deriva se cuenta con un mapa). Cada dato, contrastado; lo que cambia según la fuente (60, 62 o 72
  horas; cuándo murió Ezequiel; la distancia) se dice de forma que valga para todas, y está en su `PUBLICACION.md`.

### 3. Los cortos 2 y 3 del canal

- **Plantillas comunes** (`canales/supervivencia/cortos/comun/`, `montar.py` ya las buscaba ahí): `gancho` (el final en
  el fotograma 0 y la vuelta para el bucle, con una sonda de profundidad opcional), `foto` (una imagen con rótulos,
  contador, lluvia, destellos, agua que sube y linterna, todo anclado a palabras desde `montaje.py`), `ficha` (el secreto
  tachado y su revelación) y `puntos` (las personas como puntos).
- **«60 horas bajo el mar»** (Okene, 68,7 s, 16 escenas): un corte del mar dibujado (el remolcador se mece, vuelca y se
  hunde boca abajo con la sonda de 0 a 30 m; la bolsa de aire; PRESIÓN ×4 y la cámara de descompresión); el secreto
  «cómo lo encontraron» se lee a los 47 s: «lo daban por muerto»; la mano, a los 52.
- **«438 días a la deriva»** (Alvarenga, 66,7 s, 18 escenas): mapas de Natural Earth en una azimutal centrada en el
  Pacífico (la deriva, el contador de días, ≈ 10.700 km en línea recta y 16 trayectorias de una simulación, todo en
  esquema); «¿Mentía?» se resuelve a los 62 s: «su historia encaja».
- **Sonido, medido antes de renderizar:** Okene, 11 efectos (el mar en la superficie, bajo el agua, el casco que cruje,
  el martillo, un golpe grave en la pausa de la mano) y Alvarenga, 10 (el agua contra la barca, la tormenta, la lluvia,
  el viento de la noche, la rompiente); 0 avisos y los efectos 17–18 LU bajo la voz en conjunto. «Bajo el agua» es el mar
  de BigSoundBank con un paso bajo de 420 Hz; el golpe en el casco, un yunque con paso bajo y eco.
- **Trampa:** en una azimutal equidistante centrada en el Pacífico, África rodea el antípoda y sale como un anillo que
  tapa todo el mapa (el mar salía color tierra): solo se dibuja la tierra a menos de unos 100° del centro.
- **La revisión** encontró: la sonda y el «−30 m» dentro de la franja de los subtítulos, «OCÉANO PACÍFICO» encima de
  «MÉXICO», un punto suelto (un trazo de largo cero con remate redondo), «1,2 M» en mayúsculas, rótulos que duraban menos
  de lo que se tarda en leerlos (`check` de HyperFrames: 0,5 s + 0,3 s por palabra; la última frase, 2 s) y la cabeza
  de Okene casi negra bajo el velo del gancho.
- **Medido (Xeon con AMX):** las dos voces, 94 s; la música, cuatro candidatas de 30 s en un lote, 579 s (Okene: 57 % y
  10 % bajo 150 Hz, la segunda; Alvarenga: 1 % y 0 %, la segunda, que no se apaga); FLUX.3, 13 imágenes a 720 × 1280: 107–133 s cada una
  sola (la primera, 143 s con la carga) y 157–259 s con un render a la vez; 33 min las 13 con la ampliación EDSR. Los
  renders: Okene, 196 s (con FLUX a la vez); Alvarenga, 172 s (solo).
- **Entregas** (en todas, el último fotograma es el primero y el sonido no se corta):
  `salidas/supervivencia/cortos/02-okene/entrega/okene.mp4` (68,7 s, −14,5 LUFS, −1,4 dBTP, 23 MB) y
  `salidas/supervivencia/cortos/03-alvarenga/entrega/alvarenga.mp4` (66,8 s, −14,5 LUFS, −1,5 dBTP, 40 MB). Fichas de
  publicación con fuentes y lo que varía según la fuente en el `PUBLICACION.md` de cada corto.
- **Lo que no se ha comprobado:** cómo suena de verdad (todo está medido, nada escuchado: que el usuario lo oiga en el
  móvil) y si el «bajo el agua» hecho con un paso bajo convence.

### 4. Tres cortos más para BusinessForMen (Ford, Coca-Cola y Kodak)

- **Pedido del usuario:** tres cortos más para BFM, porque a los tres últimos (el ancla, el perrito y la pizza, de la
  otra sesión) «les fue bien»: historias más sencillas, más fáciles de entender y mejor edición, con mejores imágenes.
  Que las imágenes se vean a pantalla completa («en los otros se veía como que la mitad»). Y, del sonido de los cortos de
  supervivencia: «a la próxima utiliza solo los efectos de sonido como el rayo y bájale más a la música».
- **Las dos ramas, unidas:** la de la otra sesión (`ccr-cf774c6c-5zcg4k`: los cortos 4–6, las transiciones de entrada,
  el 2.5D por capas y el arreglo del pico de `entregar.sh`) entra en esta. Chocaban `montar.py` (ahora conviven
  `--canal` y `entrada=`) y la bitácora (sus puntos 6–9 van al final de la sesión 4).
- **«Como la mitad»:** era el velo del kit, que oscurecía la foto de la mitad hacia abajo (de 0 a 0,82 entre el 40 y el
  62 % de la altura, y 0,96 abajo). El nuevo es ligero: la barra del móvil y los titulares arriba, una franja suave detrás
  de los subtítulos y el resto de la foto a la vista (el de antes queda como `.velo-denso`). También en supervivencia.
- **El sonido, con las reglas nuevas** (en el README de los cortos y en `canales/supervivencia/CANAL.md`): 2–4 efectos
  por corto, grabaciones reales con su golpe en pantalla y, si son fuertes, en las pausas (como el rayo): las monedas
  que caen, el silbato de la fábrica, los teléfonos, la botella que se abre, el disparo de una Instamatic, el arrastre
  del carrete, un portazo. La música, 16–20 LU por debajo de la voz (en los cortos 4–6 iba a 0,27; ahora, a 0,09–0,1).
  `revisar_mezcla.py` contaba como voz la cola de las palabras: ahora es voz a menos de 6 LU de su nivel medio
  (`--habla`), y un efecto en la pausa se mide con la regla de las pausas.
- **Temas, medidos con el rastreador** (Shorts en español): el sueldo de 5 $ de Ford, con dos Shorts recientes a 78× la
  mediana de su canal; la fórmula nueva de Coca-Cola (1985), 42× y 40×; la cámara digital de Kodak, 1,3 M. Una idea
  cada uno, con su dibujo: la puerta giratoria de Ford (entran más de 50.000 para 14.000 puestos) y sus dos barras; los
  dos vasos de la cata y los 79 días; la ficha de 1975 (una foto de 100 × 100 píxeles que tarda 23 s) y las dos curvas.
  Los datos, contrastados en el `GUION.md` de cada corto (los 5 $ eran el sueldo más una prima con condiciones; la frase
  «no se lo cuentes a nadie» de Kodak no tiene fuente clara y no se usa).
- **Plantillas comunes de BFM** (`cortos/comun/`): `gancho` (el fotograma 0 y la vuelta del bucle, con un destello
  opcional) y `foto` (la de supervivencia con la marca de BFM). Las escenas dibujadas, en cada corto.
- **Medido:** las tres voces (M1, un 4 % más pausada), 43,5, 42,3 y 42,8 s, en 288 s; la música, cuatro candidatas en
  663 s (33 %, 0 %, 1 % y 0 % bajo 150 Hz; la 4 se apaga a los 15 s y se usa recortada); las 12 imágenes (FLUX.3 a
  720 × 1280 y EDSR a 1080 × 1920), 2142 s con la carga del modelo en frío (los carretes, rehechos con otro prompt
  porque parecían ladrillos: 160 s con la carga). Toda la cadena de recursos, 3093 s. Los renders, 109, 111 y 117 s.
  Antes de entregar, `revisar_mezcla.py` con 0 avisos: la música, a 16,1, 17,4 y 16,4 LU por debajo de la voz.
- **Un render repetido:** en el golpe la música estaba callada del todo, y en la primera entrega del 07 quedaban dos
  huecos de silencio (0,26 y 0,37 s) en las pausas de la voz. Ahora baja a 0,025 sin callarse, y `revisar_mezcla.py`
  avisa de los huecos de la mezcla (ventanas de 50 ms a más de 30 dB por debajo de la voz) antes de renderizar.
- **Entregas** (`salidas/businessformen/cortos/0{7,8,9}-*/entrega/bfm-corto-*.mp4`): «El sueldo», 44,5 s, −14,5 LUFS,
  pico −1,8 dBTP, 22 MB; «La fórmula», 43,3 s, −14,6 LUFS, −1,4 dBTP, 23 MB; «La cámara», 43,9 s, −14,9 LUFS,
  −1,5 dBTP, 26 MB. El bucle, a 1,5–2 de diferencia media (sobre 255) entre el primer y el último fotograma. Sin huecos
  de sonido dentro del vídeo: en el 08 y el 09, solo los 60–80 ms finales del audio (el fundido de salida, en el punto de
  bucle). Revisados por fotogramas, no escuchados.

### 5. «El sueldo» otra vez: la voz de supervivencia y solo efectos

- **Pedido del usuario:** volver a entregar el de Ford «con la voz del canal de supervivencia, sin la música de fondo y
  solo con efectos de sonido, como transiciones o efectos adicionales».
- **Una variante, no otro corto:** `montar.py --variante m2` monta las mismas escenas con otra voz (`voz-m2/`) en otro
  proyecto (`proyecto-m2/`), y el `montaje.py` cambia con `VARIANTE` el sonido y los cortes. El original no cambia (los
  proyectos de los cortos 7–9 salen idénticos). `preparar.sh` hace la voz de la variante desde `recursos/variantes.json`.
- **La voz M2** (a velocidad 1,0, como en supervivencia): 40,3 s frente a los 43,5 de la M1 (al 1,04), en 121 s, y
  −19,9 LUFS (la M1, −21,4). Las mismas 114 palabras alineadas: todo se re-ancla solo. El vídeo dura 41,3 s.
- **El sonido, solo efectos** (22; de BigSoundBank, CC0, salvo un whoosh de la biblioteca de HyperFrames, de Pixabay):
  el ambiente (una imprenta Heidelberg como fábrica de 1914, alta donde se ve la cadena de montaje y baja en lo demás; la
  multitud de la verja, que se para en «se quedó»; y, cuando el interruptor apaga la fábrica en la lección, el viento
  dentro de la nave vacía), cinco whooshes distintos en los cortes y las acciones: las monedas, cuatro sellos con tres
  golpes secos distintos, el silbato, el interruptor que enciende los 14 puestos, la calculadora de manivela del
  contador y dos teclas. Elegidos por su espectrograma y sus medidas (`hf.sh audio`: arranque, pico y sonoridad; y
  `audio/graves.py`): los whooshes 1797–1799 y el cinematográfico de HyperFrames tenían el 61–94 % bajo 150 Hz, y el
  yunque, la cadena y la barra de acero, un tono metálico agudo.
- **El bucle no salta:** la imprenta de la vuelta acaba en el punto de la grabación donde empieza la del gancho.
- **Medido antes del render:** la primera mezcla tenía 10 de 21 efectos por encima del límite (los whooshes, a 0,1–0,2 s
  de la voz, cuentan «con voz» en las ventanas de 400 ms) y huecos en la lección (la fábrica, callada) y en el ambiente
  bajo (los valles de la máquina). Con los cortes que abren frase 0,38 s antes de ella, el golpe 0,55 s antes, los
  volúmenes que caben, el ambiente bajo a 0,045 y el viento en la lección: 0 avisos y ningún hueco, con los efectos
  16,4 LU por debajo de la voz en conjunto. `check`, sin avisos: antes daba `duplicate_audio_track`, y ahora `montar.py`
  pone en otra pista lo que se solapa.
- **Kit:** `sonido(…, puntos=[(t, v)])` para el volumen por tramos, y `preparar.sh` baja los efectos de BigSoundBank que
  piden los montajes (en una sesión nueva faltaban los de los cortos 1 y 4).
- **Render y entrega:** 103 s; `salidas/businessformen/cortos/07-el-sueldo/entrega/bfm-corto-07-el-sueldo-m2.mp4`,
  41,3 s, −14,6 LUFS, pico −1,8 dBTP, 21 MB, el bucle a 1,65 de diferencia media y ningún silencio en todo el archivo.
  En el MP4, cada whoosh queda 13–21 dB por encima del ambiente de su pausa, la cortina con el interruptor 15 dB, el
  final a −37 dB y el principio a −38 dB (el bucle no salta) y la pausa de la lección a −43 dB (el aire de la nave).
  Revisado por fotogramas y medido, no escuchado.

### 6. Coca-Cola y Kodak con la voz M2: la prueba

- **El usuario:** «Se movió más el vídeo con esa voz. Vamos a hacer los otros dos con esa voz y, si funcionan igual,
  dejamos esa para los nuevos vídeos de BFM». Se hacen con la misma receta que el de Ford (voz M2, sin música, solo
  efectos), para que la prueba compare lo mismo.
- **Las voces M2:** 40,2 s (Coca-Cola) y 40,3 s (Kodak), frente a los 42,3 y 42,8 de la M1, en 167 y 52 s (el segundo,
  con los modelos ya en memoria), a −21,8 y −21,9 LUFS.
- **El sonido**, con la misma lógica que el de Ford: el ambiente de cada sitio, un whoosh en cada corte (en la pausa), los
  golpes un fotograma después de su imagen y el bucle sin salto.
  - Coca-Cola: donde se ve la lata, el burbujeo de un refresco recién servido (el tramo estable de «Beer service»: en
    BigSoundBank no hay un burbujeo continuo); el murmullo de un bar en la cata, una oficina con gente hablando y dos
    teléfonos en las quejas y el aire de una sala en el estante, el calendario y la lección. Las botellas del estante como
    transición, el hielo del vaso que gana, cuatro sellos, las hojas de los 79 días y la botella que se abre.
  - Kodak: el aire del laboratorio (una ventilación: el neón tenía tonos fijos y sonaría a avería) y el viento en la
    fábrica abandonada. El disparo con el destello, un golpe en «3,6 kg», la cinta que arranca y el motor de una cámara de
    8 mm mientras se guarda la foto de 23 s, una moneda en cada «$», el lápiz de las curvas, el portazo de la quiebra y la
    cortina de la lección, que se cierra como un obturador.
- **Medido antes del render:** al principio, 8 avisos en cada uno (efectos a menos de 0,4 s de una palabra) y un hueco de
  50 ms en el cruce del bar con el burbujeo. Con los volúmenes que caben y el burbujeo entrando 0,25 s antes: 0 avisos y
  ningún hueco; `check`, sin avisos. Los proyectos originales salen idénticos.
- **Render y entrega:** 108 y 123 s (el de Kodak, con la entrega del otro en marcha).
  `bfm-corto-08-la-formula-m2.mp4`, 41,2 s, −14,4 LUFS, pico −1,4 dBTP, 22 MB; `bfm-corto-09-la-camara-m2.mp4`, 41,4 s,
  −14,4 LUFS, −1,5 dBTP, 24 MB. Ningún silencio y el bucle a 1,52 y 1,95 de diferencia media. Los whooshes quedan 9–22 dB
  por encima del ambiente de su pausa y las pausas de las lecciones, a −39 y −40 dB.
- **La entrega de los cortos en bucle** (`BUCLE=1` en `video/entregar.sh`): al medir el bucle en el MP4, el final sonaba
  5–6 dB más alto que el principio (en el Ford m2, −38 frente a −44 dB), y en el render enlazaban (−47 y −48). Es
  loudnorm: el pico lo obliga a su modo dinámico, que sube lo flojo (la cola, con solo ambiente), y con los 3 s de
  silencio delante dejaba los 2 primeros segundos, el gancho, 2–4 dB por debajo del resto. Con `BUCLE=1` el sonido se
  trata tres veces seguido y se queda el del medio. El final y el principio enlazan (−40,8 y −41,2 dB; −36,7 y −36,7),
  el gancho suena como el resto y la sincronía no cambia (0,1–0,3 ms). Una ganancia fija con limitador también
  arreglaba el bucle, pero recortaba unos 5 dB de los picos de la voz y el AAC acababa a −0,4 dBTP. Las entregas
  anteriores, también el Ford m2 publicado, son del método viejo.

### 7. Tres cortos más con la nueva receta: McDonald's, Post-it y Blockbuster

- **Pedido del usuario:** «crea 3 videos cortos más para BFM con esta nueva receta» (la voz M2, sin música y solo efectos,
  con historias sencillas y la imagen a pantalla completa).
- **Temas, medidos con el rastreador** (Shorts en español, 10 años): los hermanos McDonald, con «El verdadero origen de
  McDonald's» a 427.000 vistas (260 veces su canal) y otros dos de 445.000 y 517.000; el Post-it «inventado por error», a
  764.000 (70×) y 152.000 (1.634×); y Blockbuster y Netflix, a 2,7 M (24×). Se quedaron fuera Ratner y Tylenol (casi sin
  Shorts en español), Airbnb y los cereales (113.000, en la media de su canal), Steve Jobs en 1997 y la mesa de IKEA. Una
  idea por corto y lecciones distintas: organización (quitar), innovación (el error con uso) y clientes (cobrar por lo
  que les enfada; no es la de Kodak).
- **Datos contrastados** en el `GUION.md` de cada uno. Lo que no se usa: la cocina dibujada con tiza en una pista de
  tenis (sale en *El fundador*, no en las fuentes), el número de camareros, el año exacto del coro de Art Fry, que el
  jefe de Blockbuster «se riera» y la multa de *Apolo 13*.
- **Voces M2** (`recursos/modelo-voz`: `preparar.sh` elige ya la voz de cada corto): 36,2, 42,3 y 40,8 s.
- **Escenas dibujadas:** la carta de 1948 con 25 líneas y las 16 que se tachan (el contador baja de 25 a 9); la nota que
  pega, se despega sin dejar marca y vuelve a pegar; y dos barras a la misma escala, las multas (800 M$) y lo que pedía
  Netflix (50 M$), con el NO.
- **El sonido**, con la receta: en McDonald's, gente hablando fuera del puesto, la plancha de la cocina, los platos y los
  cubiertos que se llevan, el timbre del mostrador en los 15 centavos y los pedidos que no dan abasto; en Post-it, el aire
  de un despacho, el líquido que vierte el químico, la nota que pega y se despega (una cinta adhesiva), la nave de la
  iglesia, las páginas del libro y los teclados de la oficina; en Blockbuster, el videoclub, el tique de las multas que
  se imprime, el sobre en el buzón, el NO y la persiana metálica que baja y golpea con la cortina de la lección. Primera
  revisión: 7, 4 y 4 avisos y algunos huecos (el ambiente muy bajo en un plano y los fundidos de los cruces, que no se
  solapaban); con los volúmenes que caben y los cruces adelantados 0,25 s, 0 avisos y ningún hueco.
- **`preparar.sh`:** en una máquina recién arrancada se puso a generar con MusicGen las tres tandas de música de los
  cortos 1–6 (unos 30 min) antes de las imágenes, aunque estos cortos no llevan música; ahora genera solo las tandas que
  usan los lechos de los cortos pedidos. Y baja los efectos que piden los montajes (en una sesión nueva faltaban).
- **Imágenes:** 12 de FLUX.3 en 1.808 s (la primera, 209 s con la carga del modelo; las demás, 131–181 s) y EDSR, 9 s
  cada una. Dos rehechas (329 s): el laboratorio (el químico parecía una mujer y la voz dice «un químico») y la tienda (un
  cartel rojo con letras inventadas que, en la portada, parecía un logotipo). En el coro, el cantante salía de perfil: el
  encuadre (escala 1,5 desde la derecha) deja dentro los papelitos, el libro y las manos, y la cara fuera.
- **Comprobado antes del render:** `check`, sin avisos tras subir dos rótulos que se leían menos tiempo del necesario
  («Y les iba bien», «Un pegamento muy fuerte») y el sello LO QUE MÁS ODIABAN, que tapaba el nombre de la barra.
- **Render y entrega:** 105, 122 y 115 s (el 11, otra vez, 117 s: en la lección, la palabra «ha» quedaba sola en un
  renglón). `bfm-corto-10-la-carta.mp4`, 37,2 s, −14,5 LUFS, −1,8 dBTP, 27 MB; `bfm-corto-11-el-pegamento.mp4`, 43,3 s,
  −14,4 LUFS, −1,7 dBTP, 12 MB; `bfm-corto-12-la-multa.mp4`, 41,9 s, −14,4 LUFS, −1,5 dBTP, 18 MB. Entregados con
  `BUCLE=1`: el ambiente, a menos de 1,5 dB entre el final y el principio. Ningún silencio. Los whooshes quedan 10–21 dB
  por encima del ambiente de su pausa, y las pausas de las lecciones, a −40 y −41 dB (−30 en Blockbuster, con la cola de
  la persiana). Revisados por fotogramas y medidos, no escuchados.

## Sesión 7 — 31 de octubre de 2026, noche

Máquina nueva (Xeon a 2,1 GHz con AMX, como en las sesiones 1 y 3–6). `main` sigue en la sesión 1; el trabajo de la 6
estaba en otra rama sin unir (`ccr-4888b5fc-onnsee`, que ya contiene las de las sesiones 2–5) y se trajo por avance rápido.

### 1. Instalación y comprobación de cada pieza

- **Instalación en 10 min 58 s** con el `instalar.sh` de `main` (Hugging Face bajaba a ráfagas, de 4 a 24 MB/s; en la
  sesión 5 todo tardó 2 min 31 s) y, en paralelo, lo que añade el nuevo: el rastreador, el EGL de Mesa y HyperFrames
  (23 s) y el EDSR. `./instalar.sh comprobar`: todo, salvo los dos opcionales (FLUX.2 klein y stable-diffusion.cpp).
  15 GB; quedan 16 GB libres.
- huggingface_hub 1.33 (el que instala hoy FastSD) guarda los archivos grandes en un almacén común (`hf/hub/blobs/xx/`),
  enlazado desde la carpeta de cada modelo: el `du` de esa carpeta da unos MB. Para mirar un modelo a mano, con
  `HF_HOME=~/herramientas-videos/hf` (sin él busca en `~/.cache` y dice que falta).
- **Pruebas**, todas bien: la voz M2 del corto 12 (40,82 s y 100 palabras alineadas, como en la sesión 6, en 41 s con la
  carga en frío); HyperFrames, 3 s a 1080 × 1920 en 10 s con el WebGL en llvmpipe (`ANGLE (Mesa, llvmpipe (LLVM 20.1.2
  256 bits))`); DuckDB lee a distancia la cabecera del dataset de TikTok (98,6 M de vídeos en septiembre) en 3 s; y la
  API de YouTube responde con la clave del proxy.

### 2. El corto 12 rehecho de cero: el repositorio basta

- Con solo el repositorio y las herramientas, «La multa» desde cero: `preparar.sh 12-la-multa` (10 min 56 s: FLUX.3 a
  720 × 1280, 190 s la primera con la carga del modelo y 134–140 s las demás; EDSR, 8,5 s cada una), `montar.py`,
  `check` (0 errores, 0 avisos), `revisar_mezcla.py` (0 de 13 efectos por encima, ningún hueco), render de 108 s y
  entrega con `BUCLE=1`.
- **El proyecto montado sale idéntico al guardado en la sesión 6, byte a byte**, y la entrega, con las mismas cifras:
  41,9 s, −14,4 LUFS, −1,5 dBTP y 18 MB; el bucle, a 2,3 de diferencia media sobre 255.
- **Se rompió y se arregló:** `montar.py` se paraba con «no está el efecto «1800»». Los cortos 7–12 nombran sus
  whooshes (1795, 1796, 1800 y 1801) dentro de un bucle, y el grep de `preparar.sh` solo ve las llamadas `sonido('1234'`;
  en la sesión 6 ya estaban bajados de antes. Además, `canales/preparar-corto.sh` (geografía y supervivencia) no baja
  efectos. Ahora `montar.py` baja de BigSoundBank (CC0) el número que falte, a la carpeta de efectos de al lado.

### 3. Dos cortos más para supervivencia, elegidos con el rastreador

- **Pedido del usuario:** «Continúa con dos vídeos más para el canal de supervivencia, 2 videos cortos».
- **Medido** (`rastreador/youtube.py buscar`, 10 años, por vistas por hora, unas 2.900 unidades de cuota), en inglés y en
  español: Joe Simpson ya funciona en español (1,1 M hace dos meses, 236 veces su canal); Los 33, 18,5 M y uno de hace dos
  días a 387.000; los Andes, Yossi Ghinsberg y Callahan ya tienen versiones de cientos de miles en español; Anna Bågenholm,
  117.000; el náufrago de García Márquez casi no tiene Shorts en ningún idioma. **Lincoln Hall**: 167.000 en inglés (95
  veces un canal de 1.200 suscriptores) y ningún Short en español de más de 10.000, mientras que «lo dieron por muerto en el
  Everest» ya da 339.000 y 793.000 en español (casi todo Beck Weathers).
- **Elegidas:** Lincoln Hall (el hueco) y Los 33 de la mina San José (la demanda probada en español y lo más nuestro para
  un público hispano), que además alternan escenario con los anteriores (montaña y subsuelo tras selva, mar y océano).
- **Datos** de Wikipedia (inglés y español), American Alpine Club, AP (en NBC News), Christian Science Monitor y The Boston
  Globe; lo que varía según la fuente, en el `PUBLICACION.md` de cada uno. La ración de los 33: la versión que más circula
  («dos cucharadas de atún cada 48 horas») no aparece en las dos fuentes leídas, que dicen «una cucharada de atún cada dos
  días» (CSM) y «bocados de atún y sorbos de leche cada dos días» (AP); la voz se rehízo con «una cucharada».

### 4. Cómo están hechos

- **«Dado por muerto en el Everest»** (77,9 s, 14 escenas) y **«69 días bajo tierra»** (80,3 s, 15 escenas), con las
  plantillas del canal y dos escenas dibujadas nuevas: `perfil.html` (el Everest por la cara norte con las alturas a escala:
  la cima, el límite de 8.000 m que se dibuja, el oxígeno por respiración —menos de un tercio—, la noche con el contador de
  horas y los doce sherpas que suben y bajan) y `mina.html` (la mina en corte a escala: el bloque que cae y bloquea la
  rampa, la chimenea sin escalera, el refugio con 33 puntos, las sondas que se desvían, la del día 14 que no encuentra a
  nadie, la del día 17 a −688 m con los golpes y el papel que sube, y el pozo de rescate con la cápsula y los rescatados
  de 1 a 33). El gancho de la plantilla admite ya palabras en dos renglones (`cifra` con `<br>` y `tam`).
- **Voz** M2: 77,3 y 79,7 s, en unos 60 s cada una. **Música** (16 LU bajo la voz, la regla del canal): dos tandas
  descartadas (50 y 61 %, y 98 % de la energía bajo 150 Hz); las elegidas, «solo piano and high strings», con el 6 y el 7 %.
  El lecho, apuntado en `recursos/musica.json` (lo crea `preparar-corto.sh`) y 4 s más largo que el vídeo: con su propio
  fundido de salida dentro del vídeo dejaba un hueco en el punto de bucle.
- **Sonido** con la regla estricta del canal (solo efectos fuertes con su golpe en pantalla): en el Everest, una ráfaga de
  viento al caer la noche, un golpe grave muy bajo con HA MUERTO y los pasos en la nieve de los cuatro, que se cortan al ver
  algo junto al precipicio; en la mina, el derrumbe (una explosión lejana), tres golpes de yunque en la sonda y el grito
  de la calle. Los latidos de BigSoundBank son subgrave puro (81–100 % bajo 150 Hz): no se usan. `revisar_mezcla.py`: 0
  avisos y ningún hueco (al principio, la ráfaga a +3,4 LU sobre la voz y los golpes y el grito por encima del límite).
- **Imágenes:** 15 de FLUX.3 a 720 × 1280 (131–163 s cada una; 177 s la primera con la carga) y 8 rehechas tras mirarlas:
  la cima, dos veces (un pico más alto detrás de «la cima del Everest», el traje amarillo cuando en el gancho es rojo, y
  luego dos alpinistas, uno de cara), el delirio (las botellas de oxígeno parecían botellines), el amanecer (siete
  alpinistas cuando la voz dice cuatro), la renuncia, dos veces (Lincoln Hall de cara), la fiesta (banderas tricolores que no
  eran la de Chile; con la bandera descrita salió bien) y la cápsula (enorme; la Fénix 2 medía 54 cm).

### 5. Revisión, render y entrega

- **La revisión por fotogramas** encontró, además de las imágenes: la «m» de los metros en una cajita aparte (un `span`
  dentro del `span` del rótulo, que hereda su caja y su filete: va en `<i class="m">`; el «1,2 m» de Okene lo tiene
  igual), el velo de la noche tapando a Lincoln Hall, las torres de perforación que parecían flechas (ahora castilletes con
  el rótulo SONDAS), las ondas del sonido casi invisibles, el contador de rescatados encima de la fecha, una rejilla de 33
  puntos y un sello que se metían en la columna de botones (x > 940) y subtítulos que repetían HA MUERTO, VIVO y VUELVE A
  CASA. `check`: 0 errores y 0 avisos en los dos.
- **Render:** 3 min 32 s y 3 min 31 s (unos 2,7 s por segundo de vídeo; 4 min 15 s compartiendo la CPU con FLUX). Dos
  avisos del navegador (círculos con el radio vacío o negativo antes de que empiece su escena) se corrigieron y los vídeos
  salieron idénticos byte a byte: el render es determinista y no cambiaban ningún píxel.
- **Entregas:** `salidas/supervivencia/cortos/04-lincoln-hall/entrega/lincoln-hall.mp4` (77,95 s, −14,6 LUFS, −1,6 dBTP,
  52 MB) y `salidas/supervivencia/cortos/05-los-33/entrega/los-33.mp4` (80,34 s, −14,4 LUFS, −1,6 dBTP, 34 MB), con
  `BUCLE=1`. El último fotograma es el primero (2,27 y 2,13 de diferencia media sobre 255) y no hay ningún silencio. Medido
  y mirado, no escuchado; en «sentado» el traje no sale abierto (FLUX no hizo caso), lo dicen la voz y el rótulo.

### 6. El kit, más robusto

- `montar.py` avisa de las imágenes que faltan («saldrían en negro»): ni él ni el `check` de HyperFrames lo decían.
- `canales/preparar-corto.sh` crea el lecho desde `recursos/musica.json`; antes se hacía a mano y no quedaba guardado.
- **Error mío:** lancé la etapa `musica` de `preparar-corto.sh` para crear un lecho mientras FLUX generaba en segundo plano;
  esa etapa apaga el servidor de imágenes y cortó el lote (se perdieron unos 2 minutos). Además edité ese guion mientras otra
  instancia lo ejecutaba, que es una trampa ya anotada; esta vez no rompió nada. Las dos, en `CLAUDE.md`.
- Los sonidos procesados de Okene (`bajoagua`, `golpecasco`, `gemido`) no tienen guardado cómo se hicieron: anotado en el
  `CANAL.md`; en estos dos cortos, solo grabaciones sin procesar.

### 7. Tres cortos más de supervivencia: Prosperi, Bågenholm y Simpson (1 de noviembre)

- **Pedido del usuario:** «El canal de supervivencia es el que mejor está funcionando, vamos a crear otros 3 videos cortos
  con estas historias interesantes».
- **Medido** con `rastreador/youtube.py buscar` (10 años, por vistas por hora): **Mauro Prosperi**, el hueco más claro
  (1,5 M en inglés; en español, el mejor llega a 61.000); **Anna Bågenholm**, poca competencia en español (156.000 y
  117.000); **Joe Simpson**, la demanda probada en español (2,5 M y 1,1 M). Alternan escenario con los anteriores:
  desierto, hielo y montaña.
- **Datos** de Wikipedia (inglés), Offgrid, El Diario NY, Discover, ScienceAlert, Explorersweb, The Lancet y The Red
  Bulletin; lo que varía según la fuente, en el `PUBLICACION.md` de cada uno (los días y los kilos de Prosperi, la hora del
  primer latido de Bågenholm, cuánto aguantó Yates). Se deja fuera, a propósito, el intento de suicidio de Prosperi.

### 8. Cómo están hechos

- **«9 días en el Sahara»** (72,8 s, 17 escenas), **«80 minutos bajo el hielo»** (66,5 s, 16) y **«Cortó la cuerda»**
  (72,5 s, 16), con las plantillas del canal y tres escenas dibujadas nuevas: `mapa.html` (el sur de Marruecos y el oeste
  de Argelia de Natural Earth, Marruecos un poco más claro, la carrera, el camino en esquema hasta Tinduf y los 291 km),
  `hielo.html` (el río en corte con ella bajo el hielo, la bolsa de aire y los minutos; el termómetro de 37 a 13,7 °C; el
  monitor que vuelve a latir) y `grieta.html` (la pared con Simon arriba y Joe que baja por tramos, la ventisca, el
  precipicio y el corte, con Joe cayendo dentro de la grieta; la grieta en corte con la repisa a −60 m, la voz de Simon
  que no llega y el hielo que cuelga; la salida por abajo hacia la luz). Los dos alpinistas llevan su nombre al lado.
- **Voz** M2: 72,1, 65,8 y 71,9 s (1 min 32 s, 52 s y 58 s con la marca). **Música:** «solo piano and high strings»
  otra vez, 2 candidatas por corto en unos 6 min; de cada par, una válida (13, 10 y 11 % bajo 150 Hz) y, en dos de los
  tres, la otra se apagaba a los 15 s. El lecho del 8, con compresión suave (`audio/lecho.py --comprimir 3`, nuevo, y
  `comprimir` en `musica.json`): el piano tenía valles de −36 dB que dejaban microhuecos en las pausas de la voz.
- **Sonido**, con la regla estricta: la ráfaga de la tormenta de arena (la imagen tiembla), el aleteo de los murciélagos y
  el balido de las cabras; el hielo que se rompe y un pitido del monitor en cada latido dibujado (un solo pitido de
  BigSoundBank 1310 colocado en la punta de cada latido); la ráfaga de la ventisca, la cuerda que se va al cortarla y el
  golpe de Joe en la repisa. `revisar_mezcla.py`: 0 avisos y ningún hueco; la música, a 16,5–16,8 LU bajo la voz.
- **Imágenes:** 24 de FLUX.3 a 720 × 1280 (124–203 s, 144 s de media; unos 19–23 min por corto con el EDSR) y **11
  rehechas** tras mirarlas: dos con gente de más cuando la voz dice que estaba solo (la tormenta, con dos corredores; el
  oasis, con dos hombres), cinco con la cara de alguien real (el santuario, dos veces; la paciente del quirófano; Joe con la
  pierna rota, colgando y en la grieta), el lugareño de túnica donde debía estar el corredor (el santuario y el rebaño), la
  rescatada de rodillas como si estuviera bien y la cuerda del descenso que subía al cielo. Lo que funcionó, en el
  `CANAL.md`: «only one person in the whole image, no other people» y «his back to the camera, no face visible» («seen from
  behind» no basta). El descenso salió soleado: va oscurecido (la ventisca la enseña el dibujo de antes).

### 9. Lo que encontró la revisión

- **Un ancla con dos palabras cogía la primera aparición:** `w('Su familia')` era «una despedida a su familia» (44 s) y no
  «Su familia lo lleva en camello» (61 s): el mapa de Argelia entraba 13 s antes. El `montar.py` de los cortos no avisaba
  de las palabras repetidas (el aviso que anotaba `CLAUDE.md` era del kit de vídeos largos): ahora avisa, también con
  frases, y `n=1` explícito lo calla. Lo mismo pasaba con «ocho» («treinta y ocho años») y «pasa» («cuando pasa»).
- **Las anclas de los rótulos también:** «Años después» cogía «29 años», 47 s antes, y se montaba encima de «10 días
  después». `montar.py` avisa ahora de toda ancla de los parámetros de una escena que caiga fuera de ella; el aviso
  encontró enseguida otro fallo mío (un `sin_subtitulos` con «Y se», que escondía 8 subtítulos).
- **Un tween que acaba antes de que empiece su escena no se aplica:** la 2.ª escena del hielo (tras la foto de debajo del
  hielo) salía con el hielo entero, sin ella y sin el contador. El modo «hielo» va ahora en función del tiempo
  (`alBuscar`), como la cuerda y el monitor; corregida la trampa de `CLAUDE.md`, que decía que ya salía hecho.
- Además: la tilde de la Ñ de «NIÑA» asomaba por encima de la barra de la ficha (la barra sube ahora 22 px), el fondo de
  la grieta bajo la franja de los subtítulos, la etiqueta de Marruecos encima de la fecha, «13 coma siete» en los
  subtítulos (ahora «13,7»: `pantalla.json` acepta frases), dos cifras a la vez («6.344 m» con «más de 6.300 metros»),
  subtítulos que repetían un sello grande (QUÉDATE QUIETO, ROMPE LA REGLA, AGUANTA, 9 HORAS, SE RECUPERA, +1 HORA, 3 DÍAS)
  y un rótulo que repetía la frase en el campamento (ahora el sello A TIEMPO). Las cifras del gancho, más grandes.

### 10. Render y entrega

- **Render:** 3 min 46 s el 7 y 4 min 8 s el 8 (los dos compartiendo la CPU con FLUX) y 3 min 13 s el 6. `check`: 0
  errores y 0 avisos en los tres.
- **Entregas** (`BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar`):
  `salidas/supervivencia/cortos/06-prosperi/entrega/prosperi.mp4` (72,77 s, −14,4 LUFS, −1,6 dBTP, 54 MB),
  `07-bagenholm/entrega/bagenholm.mp4` (66,47 s, −14,5 LUFS, −1,5 dBTP, 48 MB) y `08-simpson/entrega/simpson.mp4`
  (72,47 s, −14,5 LUFS, −1,6 dBTP, 52 MB). El último fotograma es el primero (1,9, 2,8 y 2,4 de diferencia media sobre
  255), ningún silencio, y el principio y el final del bucle, a menos de 1,1 dB. Medido y mirado, no escuchado.
- **El reinicio de la máquina** (a mitad, con todo guardado en la rama) vació la caché de disco: `./instalar.sh precargar`
  tardó 16 min (compartiendo el disco con un `check`, que en frío pasó de 10 min) y la primera imagen después, 336 s con la
  carga de FLUX.

### 11. Dos cortos para la audiencia colombiana: los niños de la selva y el náufrago (1 de noviembre)

- **Pedido del usuario:** «más del 50 % de la audiencia son de Colombia y entre 50-60 años. Quiero que hagas dos vídeos
  cortos para el canal de supervivencia PERO que busques historias de supervivencia de Colombia quizás de esa época. El
  vídeo de los 33 pegó bien, y supongo que es porque es una historia conocida». Anotado en el `CANAL.md` y en `CLAUDE.md`.
- **Medido** (`rastreador/youtube.py buscar --region CO`, 10 años): los cuatro niños de la selva, demanda probada (4,8 M;
  1,35 M; 1,33 M); Armero, también (4,2 M), pero su historia más conocida es la de Omayra, que no sobrevivió, y las de
  los supervivientes son poco conocidas y delicadas: descartado; el náufrago de García Márquez, el mejor Short llega a
  2.856 vistas en canales pequeños: un hueco, con una historia que esa generación leyó en el colegio; Avianca 52, 99.000.
- **Elegidos:** **«40 días en la selva»** (los cuatro hermanos de la avioneta de Araracuara, 2023) y **«El náufrago»**
  (Luis Alejandro Velasco y el destructor Caldas, 1955). Datos de Wikipedia, Telemundo, Infobae, El País, El Colombiano,
  N+ y Cambio para los niños; de Wikipedia (inglés y español), Biografías y Vidas, Psyciencia, la Universidad de Lima y el
  propio libro para el náufrago (la lista «neveras, televisores, lavadoras» sale del texto del libro; «electrodomésticos»,
  de las otras dos). Lo que varía según la fuente, en el `PUBLICACION.md` de cada uno.

### 12. Cómo están hechos

- **«40 días en la selva»** (81,1 s, 15 escenas): el mapa de Colombia de Natural Earth (`mapa.py`, `escenas/mapa.html`),
  de Colombia entera con Bogotá a la ruta Araracuara–San José del Guaviare, con la avioneta que vuela, tiembla y cae en el
  punto del accidente (00°54′ N, 72°24′ O); sale en dos escenas y todo su estado va en función del tiempo. El contador de
  días hasta el 40 y la ficha «Quién los salvó → Su hermana de 13 años». Los niños son menores y reales: siempre de
  espaldas y de lejos; de la madre, solo que murió.
- **«El náufrago»** (84,8 s, 16 escenas): el destructor dibujado (`escenas/barco.html`) con la carga bajo lonas: en
  «golpe», el barco se escora, caen los ocho y Velasco (naranja) llega a la balsa; en «carga», las lonas se levantan y
  aparecen las neveras, los televisores y las lavadoras, que se sueltan y arrastran a los marineros. La ficha «Lo que
  pasó en el barco → No hubo tormenta» se revela sobre la cubierta llena de electrodomésticos; el final, con el libro.
- **Voz** M2: 80,2 y 83,8 s, los más largos del canal (dentro de 60–90). **Música:** «solo piano and high strings»:
  las cuatro candidatas, con el 0–2 % de graves. **Sonido:** las ramas al caer la avioneta, el helicóptero y los ladridos
  de Wilson; la ola, el chapuzón de los marineros, el avión que pasa y la carga que cae al mar. `revisar_mezcla.py`: 0
  avisos, sin huecos; la música a −16,9 y −18,0 LU.
- **Imágenes:** 18 de FLUX.3 (135–178 s; 278–349 s las que coincidieron con un render) y **ninguna rehecha**: los
  prompts llevaban desde el principio lo aprendido en los cortos 6–8 («only one person», «seen from behind, no faces
  visible»). La balsa salió más moderna que una de 1955 y el avión con un emblema rojo borroso: valen.
- **La revisión** encontró los rótulos del helicóptero encima de sus aspas y el barco pequeño para un móvil (20 % más
  grande y fuera de la franja de los subtítulos). Los avisos nuevos de `montar.py` señalaron dos anclas («En cubierta»,
  «La dictadura») que eran la primera aparición: `n=1`.
- **La máquina se reinició otra vez** entre el pedido y el trabajo: la voz iba lenta (caché vacía) y la precarga, en
  paralelo con la voz y la música, tardó 13 min 22 s.

### 13. Render y entrega

- **Render:** 5 min 42 s el 9 (con FLUX en paralelo) y 3 min 51 s el 10. `check`: 0 errores y 0 avisos en los dos.
- **Entregas** (`BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar`):
  `salidas/supervivencia/cortos/09-ninos-selva/entrega/ninos-selva.mp4` (81,11 s, −14,5 LUFS, −0,9 dBTP, 83 MB) y
  `10-velasco/entrega/velasco.mp4` (84,78 s, −14,5 LUFS, −1,7 dBTP, 51 MB). Bucle: 3,0 y 2,2 de diferencia media sobre
  255; ningún silencio. El −0,9 dBTP del 9 es un solo golpe de la propia voz («día cuarenta», 58,8 s; lo demás, por debajo
  de −2,2): con `PICO=-2.6` seguía en −0,9 y la sonoridad bajaba a −14,8, así que se quedó la entrega estándar.

## Sesión 8 — 2 de noviembre de 2026

Máquina nueva (Xeon a 2,1 GHz con AMX). Mi rama estaba en la sesión 1; el trabajo de la 7 (`ccr-0d6de690-khcyff`, que ya
contiene las demás) se trajo por avance rápido.

### 1. Instalación y un reinicio

- **Instalación en 8 min 14 s** (`./instalar.sh`): todo menos los dos opcionales; 15 GB, quedan 16 GB libres.
- **La máquina se reinició** a los pocos minutos y la caché de disco quedó vacía: la voz del corto 11 tardó 16 min 23 s, casi
  todo leyendo el alineador mientras `./instalar.sh precargar` (14 min 51 s) ocupaba el disco; hasta `ffprobe` tardó más de
  2 min. Con la precarga hecha, la voz del 12 salió en 1 min 21 s.

### 2. De vuelta a la fórmula normal

- **Pedido del usuario:** «No funcionaron los de Colombia, sigamos con la fórmula normal. Hagamos 2 videos cortos más para
  supervivencia». Anotado en el `CANAL.md` y en `CLAUDE.md`. (Antes, mientras se instalaba todo, se habían medido en
  `--region CO` los Andes, el vuelo 965 de Buga, Yungay, Avianca 052, Chapecoense y Yossi Ghinsberg: quedan como reserva.)
- **Medido** (`rastreador/youtube.py buscar`, 10 años, por vistas por hora, en inglés y en español; unas 6.000 unidades de
  cuota en el día): la **cueva de Tailandia** (2018), 62 M, 3,9 M y 1 M en inglés y, en español, 430.000 (un clip de
  noticias de hace 8 años) y 223.000; **Apolo 13**, 8 M y 4,5 M en inglés en canales de 16.000 y 2.000 suscriptores (con
  Artemis II en las noticias) y 2,1 M, 623.000 y 241.000 en español; Hugh Glass, 609.000 en español en un canal de 556
  suscriptores, pero su historia es casi toda leyenda; Alexander Selkirk, 524.000 en inglés y 11.000 en español; Aron
  Ralston, 4,1 M y 2,1 M en español; Shackleton, Mawson y Vesna Vulović, por debajo.
- **Elegidas:** la cueva (el hueco más grande, y lo más parecido a Los 33, que fue el que mejor funcionó) y Apolo 13 (la
  demanda probada en español). Las dos cambian de escenario (una cueva inundada y el espacio) y están muy documentadas.
- **Datos:** Wikipedia, History.com, The Nation Thailand y Gulf News («¿Cuántos son?» «Trece»), CNN y Business Insider (el
  oxígeno al 15 %), BigThink y Khaosod (la meditación) y The Globe and Mail (una excursión de una hora); NASA, el Smithsonian,
  Popular Science, Universe Today y AP/Al Jazeera (Artemis II superó el récord de distancia el 6 de abril de 2026). Lo que
  varía según la fuente, en el `PUBLICACION.md` de cada uno. Descartado por no estar claro: el calcetín del filtro (Houston lo
  propuso; no se sabe si lo usaron) y «tenemos un problema» (es la frase de la película: la real es «hemos tenido»).

### 3. Cómo están hechos

- **«La cueva»** (85,2 s, 19 escenas): el gancho 18 DÍAS · EN UNA CUEVA; el secreto tachado, «cómo los sacaron», que se lee al
  80 % («Sacarlos dormidos»); los doce como puntos, el contador de días del 2 al 10, «¿Cuántos son?» con un 13 enorme, Saman
  Kunan con respeto, el rescate uno a uno (8, 9 y 10 de julio) y «13 de 13 · Todos vivos». Escena dibujada nueva,
  `escenas/cueva.html`: la montaña en corte con un túnel irregular (la línea central muestreada y una banda de grosor
  variable), tres sifones que se llenan por separado (el agua es un rectángulo recortado por la banda), la regla de 4 km, el
  camino de salida, el oxígeno del 21 al 15 % y los trece que salen uno a uno con su fecha.
- **«Apolo 13»** (87,4 s, 18 escenas): el gancho 320.000 KM · DE LA TIERRA; el secreto, «lo que los salvó · lo tienes en casa»,
  que se lee al 76 % («Cinta, cartón y bolsas» sobre la foto del buzón). Dos escenas dibujadas nuevas: `trayectoria.html`
  (la Tierra y la Luna en esquema, la nave que avanza con la cifra de distancia, la explosión con destello y gas, y la vuelta a
  la Luna hasta 400.171 km) y `filtro.html` (el medidor de CO₂ que pasa de verde a PELIGRO, los tres astronautas que respiran,
  el filtro cuadrado que choca con el hueco redondo y el arreglo pieza a pieza). Y «Hecho para 2 · casi 4 días» con puntos.
- **Voz** M2: 84,6 y 86,8 s. **Música:** «solo piano and high strings», dos candidatas por corto (unos 6,5 min cada par); la
  cueva, la 1 (10 % bajo 150 Hz, estable); Apolo 13, la 2 (21 %), que empezaba a −31 dB: `audio/lecho.py --inicio` (nuevo, y
  `inicio` en `musica.json`, que `preparar-corto.sh` ya lee) le quita los primeros 4,5 s, y con `comprimir` 3 desaparecieron
  los microhuecos. Los dos lechos se rehacen idénticos, byte a byte, desde el repositorio.
- **Sonido** (BigSoundBank, CC0), con la regla estricta: el agua que llena el sifón, el trueno con el destello de las
  bicicletas, el chapoteo de los buzos y la tormenta que vuelve; la explosión lejana con el destello, el pitido de la radio de
  Houston (2380, «Aerospace communication beep»), el fuego de la reentrada y la cápsula que cae al mar. `revisar_mezcla.py`:
  0 avisos y ningún hueco; la música a −17,2 y −16,9 LU bajo la voz.
- **Imágenes:** 21 de FLUX.3 a 720 × 1280 (144–228 s; 60 min el lote con la ampliación, compartiendo la CPU con las
  revisiones) y **4 rehechas** (13 min 35 s con la carga): tres de la cueva en las que los niños salían de cara o de perfil
  (el grupo de la roca, la meditación en corro y los buzos de frente a los niños: ahora la cámara está detrás de ellos, con las
  linternas de frente) y la nave del gancho, un híbrido raro del módulo lunar y una cápsula (ahora, un Apolo reconocible).
  Dos planchas que no se usaban (la lluvia y la Luna) se quitaron de los `imagenes.json`.

### 4. Lo que encontró la revisión

- En los dibujos, antes de tener las imágenes (`snapshot --at`): el túnel parecía una onda y el dibujo se quedaba arriba con
  un corte negro debajo; la regla de 4 km pisaba su cifra; la nave empezaba más allá del punto de la explosión y volvía
  atrás (la ida es menos de la mitad del camino de retorno libre); el anillo y el gas de la explosión se veían antes de tiempo
  (`fromTo` pinta su origen al crearse: `immediateRender: false`); el color de la barra de CO₂ y el borde naranja del filtro no
  cambiaban (**el CSS pisa los atributos SVG `fill` y `stroke`**: con `el.style.fill` o tweens de `fill`/`stroke`, no de
  `attr`); los cascos parecían ojos (les puse hombros); y «TIERRA» bajaba hasta los subtítulos con el zoom.
- `montar.py` avisó de dos anclas mal cogidas: «Dieciocho» también estaba en la fecha («dos mil dieciocho») y el plano final
  se montaba en el segundo 10; «Dos días», dos veces.
- `check`: tiempos de lectura cortos (rótulos que entraban tarde, el sello «Todos vivos» de 0,24 s y las líneas finales de
  menos de 2 s) y sellos que no cabían (a 120 px, unas 15 letras): 0 errores y 0 avisos en los dos al final.

### 5. Render y entrega

- **Render:** 4 min 4 s la cueva y 3 min 55 s Apolo 13 (unos 2,8 s por segundo de vídeo), uno tras otro y con la CPU libre.
- **Entregas** (`BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar`, 30 s cada una):
  `salidas/supervivencia/cortos/11-tham-luang/entrega/tham-luang.mp4` (85,2 s, −14,5 LUFS, −1,7 dBTP, 73 MB) y
  `salidas/supervivencia/cortos/12-apolo-13/entrega/apolo-13.mp4` (87,4 s, −14,5 LUFS, −1,5 dBTP, 43 MB). El último fotograma
  es el primero (2,4 y 1,5 de diferencia media sobre 255) y no hay ningún silencio. El primer segundo y medio frente al último:
  0,9 dB en la cueva y 4,8 dB en Apolo 13, donde el final es casi solo música (la voz acaba en «…de casa» y quedan 0,9 s de
  cola); es el contenido, no el tratamiento. Medido y mirado, no escuchado.

## Sesión 9 — 3 de noviembre de 2026

La misma clase de máquina que en la 8 (Xeon a 2,1 GHz con AMX), con la sesión reanudada: todo seguía instalado.

### 1. La precarga y la red

- **`./instalar.sh precargar`, 15 min 53 s.** Mientras ocupaba el disco, la API de YouTube se agotaba en el saludo TLS y
  después respondía a 10 s por llamada: las mediciones se repitieron al terminar la precarga. Con la caché llena, cada voz
  salió en 1 min.

### 2. Las dos historias

- **Pedido del usuario:** «Excelente trabajo, haz dos videos cortos más para el canal de supervivencia». Con la fórmula
  normal (una con demanda probada en español y otra con hueco).
- **Medido** (`rastreador/youtube.py buscar`, 10 años): «127 horas historia real», 75 Shorts en español, y 12 de los 20 con
  más de 5.000 vistas pasan de 3× su canal (el mayor, 4,1 M); «el verdadero Robinson Crusoe», 36 Shorts y 7 de los 9 con
  más de 5.000 vistas pasan de 3× su canal, pero casi todos cuentan a Pedro Serrano (el náufrago español, 383.000 vistas):
  de Selkirk, uno solo, de 14.000. En inglés, Selkirk tenía 524.000 (sesión 8).
- **Elegidas:** **Aron Ralston** (la demanda probada: la película «127 horas») y **Alexander Selkirk** (el hueco: el
  Robinson Crusoe real, con un giro que toca a la audiencia: su barco se hundió frente a la actual Colombia). Cambian de
  escenario: un cañón del desierto y una isla del Pacífico.
- **Datos:** Wikipedia, Outside, CBS News, LA Daily Mirror y el libro de Ralston; Wikipedia, el Smithsonian, el relato de
  Woodes Rogers de 1709, Britannica y World History Encyclopedia. Lo que varía según la fuente, en el `PUBLICACION.md` de
  cada uno (la roca de 360 kg, «127 horas» frente a cinco días, quién lo encontró; dónde se hundió el barco, cuántos se
  salvaron, el árbol y los disparos, Defoe «en parte»).

### 3. Cómo están hechos

- **«Cinco días bajo una roca»** (79,1 s, 18 escenas): el gancho 5 DÍAS · BAJO UNA ROCA; el secreto tachado, «su error · antes
  de salir», que se lee al 60 % («No avisó a nadie»). Escena dibujada nueva, `escenas/canon.html`: el cañón en corte, con
  la roca que cae y se encaja (+350 kg, la mano, «Ni un centímetro»), los intentos (las esquirlas al picar, la cuerda, «No se
  mueve») y el rapel de 20 m con un solo brazo. El contador de días del 2 al 6, ARON · OCT 1975 · ABR 2003 a máquina y
  «13 hombres y un gato hidráulico» con puntos. Ralston, nunca de cara; nada de sangre ni de la amputación en imagen.
- **«El verdadero Robinson Crusoe»** (86,8 s, 19 escenas): el gancho 4 AÑOS · SOLO EN UNA ISLA; el secreto, «por qué se
  quedó · lo que temía», que se lee al 75 % («Que el barco se hundiera»). Mapa nuevo con Natural Earth (`mapa.py` y
  `escenas/mapa.html`, con la proyección azimutal de `geo.py`): del Pacífico a la isla frente a Chile, la regla de 670 km
  (673 hasta Valparaíso), el rumbo del barco hacia el norte (en esquema) hasta Malpelo, Colombia que se enciende con la X
  «Se hundió aquí» y el sello «Tenía razón», y el nombre de hoy: «Más a Tierra» tachado e «Isla Robinson Crusoe».
- **Voz** M2: 78,5 y 86,2 s. La de Selkirk se rehízo: «Se hundió.» en una frase aparte y sin la edad (va en un rótulo).
- **Música** («solo piano and high strings», dos candidatas por corto): 541 s las de Ralston (la 1, con el 48 % bajo
  150 Hz, descartada; la 2, el 26 %) y 379 s las de Selkirk (1 % las dos; la 2 se apagaba de −18 a −38 dB). La de Selkirk
  dejaba dos microhuecos de 0,05 s: una respiración de la pieza, 0,7 s a −34 dB; con `comprimir` 6 desaparecieron.
- **Sonido** (BigSoundBank, CC0): la roca que cae, la navaja al picar y al tallar y el helicóptero; el balido, dos disparos
  con sus destellos y la ola del naufragio. `revisar_mezcla.py`: 0 avisos y ningún hueco; la música a −16,9 y −16,7 LU.
- **Imágenes:** 12 y 13 de FLUX.3 a 720 × 1280 (107–268 s cada una; 26 min 16 s y 32 min 23 s los lotes, el segundo
  compartiendo la CPU con el render de Ralston). **Rehechas** las cinco de Selkirk en las que salía alguien de cara o sobraba
  alguien: la discusión con el capitán (ahora, en silueta), Selkirk dormido entre los gatos, Selkirk en el árbol, el
  encuentro con los marineros y el rescate (dos hombres en la playa cuando la voz dice «un hombre»): 13 min 5 s con la carga
  y la ampliación. **El árbol costó cuatro intentos:** en el 2.º, soldados como de la Primera Guerra Mundial («early 1700s
  uniforms» no basta: hay que describir el tricornio y la casaca) y un hombre que parecía un animal; en el 3.º, con la época
  ya bien, Selkirk miraba a cámara; y de dos candidatas en una sola carga (4 min 38 s), la buena: los soldados al pie del
  árbol y él trepando de espaldas, con la cara contra la corteza. La otra, por encima de su hombro, no dejaba ver que
  estuviera en un árbol.

### 4. Lo que encontró la revisión

- **Ralston:** `check` con 0 errores; los avisos, tiempos de lectura («Ni un centímetro» y «No se mueve» entraban con la
  palabra final, y el rótulo de la sangre, tarde) y uno de contraste falso en un subtítulo (el resaltado a medio pasar de una
  palabra a otra: mirado en el fotograma). «13 hombres y un gato hidráulico» salía con «Después», dos segundos antes de que la
  voz lo dijera: ahora va antes la foto del gato hidráulico («Para mover la roca») y la cifra con los trece puntos entra con
  «trece».
- **Selkirk:** «CHILE» y los rótulos pequeños del mapa, ilegibles de lejos y pisándose en la vista del Pacífico: ahora solo
  salen con el mapa cerca. El nombre de la isla quedaba entre Más a Tierra y Más Afuera (hoy Alejandro Selkirk) y no se
  sabía de cuál era: va encima de su punto, centrado. La costa cruzaba «Valparaíso»: los rótulos llevan un halo oscuro (con
  relleno opaco; si es semitransparente, el halo se ve por dentro de la letra). En el último mapa los nombres se leían
  pequeños en el móvil: la cámara se acerca más (de 2,6–3,0 a 3,2–3,6 aumentos) y la isla pasa a la izquierda para que
  siga viéndose la costa de Chile. Y tres rótulos que entraban tarde. `check`: 0 errores y un solo aviso, el contraste falso
  del subtítulo a medio pasar de «isla» a «se» (mirado en el fotograma).

### 5. Render y entrega

- **Ralston:** render en 4 min 9 s (con FLUX en paralelo); `salidas/supervivencia/cortos/13-ralston/entrega/ralston.mp4`
  (79,1 s, −14,6 LUFS, −1,6 dBTP, 60 MB). El último fotograma es el primero (2,6 de diferencia media sobre 255) y no hay
  ningún silencio; el final es 6,5 dB más bajo que el principio porque acaba en la cola de música (como en Apolo 13).
- **Selkirk:** render en 3 min 47 s, con la CPU libre; `salidas/supervivencia/cortos/14-selkirk/entrega/selkirk.mp4` (86,8 s,
  −14,5 LUFS, −1,7 dBTP, 76 MB). El último fotograma es el primero (2,7 sobre 255), ningún silencio, y el final, 3,1 dB por
  debajo del principio (la misma cola de música). Las dos entregas, con `BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14
  copiar` (27 y 26 s). Medido y mirado, no escuchado.

## Sesión 10 — 3 de noviembre de 2026 (tarde)

La máquina se reinició (la misma clase de Xeon con AMX y todo instalado: `./instalar.sh comprobar`, 61 s). La precarga
tardó 16 min 22 s, y durante ella la API de YouTube volvió a agotarse: se midió al terminar.

### 1. Un canal nuevo: incidentes sin resolver

- **Pedido del usuario:** «El canal supervivencia va muy bien pero vamos a hacer otro tipo de videos que atraiga a más
  población… de incidentes, cosas extrañas que no se resolvieron, por ejemplo un avistamiento de un objeto volador…
  Vamos a realizar el primer video corto para este canal».
- **Medido:** en TikTok en español, «terror y paranormal» llega a 100.000 vistas 2,4 veces más que la media y «misterios»,
  2,2 (informe del 30-oct). En Shorts (14 búsquedas en español en 72 s y 6 en inglés en 38 s, unas 4.000 unidades): el
  caso Valentich, 273.000 vistas en un canal de 4.700 suscriptores (30 veces su mediana, hace 60 días) y 766.000 en inglés;
  el «Tic Tac» del Nimitz, 1,5 M en inglés en un canal nuevo de 1.400 y 34.000 como mucho en español (el hueco, para el
  segundo); el Mary Celeste, 635.000 en español; las luces de Phoenix, 2,4 M en inglés y 18.000 en español; la señal Wow!,
  20 M y 2,1 M (pero ya tiene una explicación natural propuesta). Westall, Rendlesham y Varginha, casi nada.
- **Elegido:** **Frederick Valentich** (1978), la demanda probada y justo el ejemplo del usuario: un avistamiento y una
  desaparición, con la transcripción de la radio como prueba. Datos: la transcripción del Departamento de Transporte de
  Australia (19:06:14–19:12:28), su informe de 1982 («no se ha determinado»), Wikipedia, Skeptoid, Plane & Pilot y Flight
  Safety Australia; lo que varía, en `PUBLICACION.md` (el ruido, la pieza de 1983, las horas).
- **El canal** (`canales/incidentes/`, con su `CANAL.md`): expedientes numerados; negro, blanco frío y el verde fósforo de
  una pantalla de radar (`#62f59b`); Big Shoulders Display, Space Grotesk y JetBrains Mono (OFL, de @fontsource); el visor
  (cuatro esquinas finas) en cada plano. **Voz M5**, medida contra las otras con la misma frase: 97 Hz de tono mediano y 2,9
  palabras por segundo (M3, 111 Hz y 3,6; M4, 122 Hz; M1, 140 Hz; M2, la de supervivencia, 105 Hz).

### 2. Cómo está hecho «No es un avión» (78,9 s, 20 escenas)

- **Plantillas comunes nuevas** (`cortos/comun/`): `gancho` (la frase en grande con sus comillas en verde, la etiqueta en
  mono y el bloque verde), `foto` (la de supervivencia con esta marca, el visor y `apagones`: la imagen se apaga en
  «Desaparece» y vuelve con un destello en «Y vuelve») y `expediente` (la hoja de archivo: oculta, revela e informe, con un
  sello gastado con la máscara de desgaste).
- **Escenas dibujadas:** `radio.html` (la sala de radio de Melbourne muy oscurecida, el reloj de la conversación, una onda
  de osciloscopio con ruido determinista, la transcripción línea a línea, el micrófono abierto que cuenta de 00:00 a 00:17
  mientras el reloj corre de 19:12:28 a 19:12:45, y SIN SEÑAL) y `mapa.html` con `mapa.py` (Natural Earth: Australia
  entera y el estrecho de Bass en una sola proyección; la cámara baja siete veces en escala logarítmica, con la ruta del
  plan de vuelo, la avioneta, la zona aproximada del último contacto y la isla Flinders que se enciende en 1983).
- **Voz:** 76,9 s; se rehízo con dos pausas más largas (78,2 s; las frases, idénticas): 1,4 s tras «micrófono abierto», para
  que se oiga la radio, y 0,9 s tras «Y silencio».
- **Música:** la 1.ª tanda (semilla 201) no valió: una pieza con el 54 % de graves y la otra, buena de graves (23 %), pero en
  silencio desde los 22 s. La 2.ª (semilla 202, «solo piano and high strings… steady and continuous»): la 2, con el 11 % y
  estable (de −21 a −19 dB). 535 s cada tanda de dos.
- **Sonido** (BigSoundBank, CC0): la radio que se abre (0313), las luces que pasan (3006, un avión) y, en la pausa, la
  interferencia del micrófono abierto (0310) y un roce metálico (0303), que evocan el ruido sin pretender ser la grabación.
  `revisar_mezcla.py`: 0 avisos, ningún hueco, la música a −18,1 LU y los efectos de −8,7 a −14,2 LU bajo la voz.
- **Imágenes:** 11 de FLUX.3 (158–212 s cada una; 41 min 41 s el lote, con las revisiones a la vez) y **2 rehechas**: la del
  gancho, con la Cessna 182 dibujada como un biplano, y la vista desde la cabina, con seis luces en dos columnas cuando la voz
  dice cuatro («exactly four… in one horizontal row», «high-wing, the wing on top of the cabin»).

### 3. Lo que encontró la revisión

- **El mapa:** la cámara se desplazaba cientos de píxeles porque, en un `<g>` de SVG, el `transformOrigin` de GSAP cuenta
  desde la esquina de su dibujo (Australia llega a x −5.300): con `svgOrigin: "0 0"` cuadró. Rótulos del mapa por debajo de
  28 px, «ESTRECHO DE BASS» que duraba 0,6 s y «ÚLTIMO CONTACTO» encima de «ISLA KING».
- **La radio:** al subir, la línea anterior pisaba la onda: ahora se apilan hacia abajo y la de antes se apaga. `L` chocaba
  con la lista de palabras de `ayuda.js` (otra vez): `LIN`.
- **El final:** la frase de cierre estaba 1,3 s en pantalla (pide 2): el gancho vuelve con «Solo queda». Y el texto tapado
  del expediente ya no se escribe (solo su caja): el `check` medía el contraste de un texto que nadie ve.
- `check` al final: 0 errores y un aviso, el contraste falso del subtítulo a medio pasar de «dicen» a «que».

### 4. Render y entrega

- **Render:** 3 min 57 s, con la CPU libre. **Entrega** (`BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar`, 25 s):
  `salidas/incidentes/cortos/01-valentich/entrega/valentich.mp4` (78,9 s, −14,0 LUFS, −1,8 dBTP, 42 MB). El último fotograma
  es el primero (1,9 de diferencia media sobre 255), ningún silencio, y el final, 2,3 dB por debajo del principio (la cola de
  música). Medido y mirado, no escuchado.

### 5. El segundo expediente: «El ovni Tic Tac» (Nimitz, 14 de noviembre de 2004)

- **Pedido del usuario:** «Excelente, haz el segundo del ovni Tic Tac». Es el hueco medido: 1,5 M en inglés en un canal de
  1.400 suscriptores y 34.000 como mucho en español.
- **Fuente principal:** la declaración escrita de David Fravor ante el Comité de Supervisión de la Cámara (26-jul-2023, el
  PDF leído entero con `pdftotext`): el radar del Princeton llevaba dos semanas viendo objetos que bajaban de más de 80.000
  pies a 20.000, se quedaban horas y volvían a subir; la mancha blanca en un mar en calma; el objeto «Tic Tac», sin rotores
  ni alas; cómo se alineó con su avión y subió girando; «it rapidly accelerated and disappeared right in front of our
  aircraft»; y que el radar lo encontró en su punto de encuentro, a unas 60 millas, en menos de un minuto. Además, Wikipedia
  (el tamaño, unos 12 m; el vídeo: 2007, el NYT en 2017 y el Pentágono el 27-abr-2020) y la CBS (100 millas al suroeste de
  San Diego). Lo que varía, en `PUBLICACION.md` (la caída «en menos de un segundo» de la audiencia no está en su escrito y
  el vídeo no la dice).
- **Escenas dibujadas nuevas**, todas recreaciones y así rotuladas: `radar.html` (un radar con su barrido y la escala de
  altura: los tres objetos bajan de 24 a 6 km, tiemblan «horas» y se van por arriba), `encuentro.html` (vista desde arriba:
  el caza da la vuelta al círculo, el objeto sube por el lado contrario como si lo imitara, la línea de 800 m y la salida
  disparada con su estela y un destello; las alturas en mono, de 6.100 a 4.600 m y de 0 a 3.700), `flir.html` (la cámara
  térmica en grises, con «RECREACIÓN» en pantalla y el aro donde debería estar el calor de un motor) y el mapa frente a
  California (`mapa.py`: la zona del encuentro y el punto de encuentro, a 97 km, en esquema).
- **Voz** M5: 85,7 s, sobrevivió al reinicio de la máquina (que cortó la música a medias). **Música** («solo piano and high
  strings… steady and continuous», semilla 211): la 1, con el 6 % de graves (un valle a los 10–15 s: `comprimir` 6), y la 2,
  con el 75 %, descartada; 417 s con la carga en frío (94 s). **Efectos:** el sonar del radar dos veces (1920), los cazas
  (3004) y el rugido cuando el objeto se va (3006). `revisar_mezcla.py`: 0 avisos, la música de −15 a −21 LU.
- **La revisión con provisionales:** los miles sin punto (el es-ES de JavaScript no agrupa «4880»: `fmt()` del kit), el
  rótulo de «97 km» encima de «DESAPARECE AQUÍ», San Diego cortado por la derecha en el salto, el «CALIFORNIA» gigante
  asomando arriba, el HUD de la cámara térmica con poco contraste y un rótulo que duraba 1,2 s.
- **Con las imágenes buenas,** el único aviso del `check` era un contraste en el subtítulo «Unidos» y **no era falso**: en
  el gancho, el subtítulo blanco caía sobre la espuma blanca. El gancho tiene ahora `velo_en`: el velo pasa de 0,6 (el
  fotograma 0, la portada, con la imagen a la vista) a 1 cuando entran los subtítulos. `check`: 0 errores y 0 avisos.
- **Imágenes:** las 10, a la primera (130–170 s cada una; la primera, 593 s con la carga en frío tras el reinicio; 42 min
  37 s el lote con las ampliaciones): la cápsula blanca sobre la espuma, la flota, la sala de radar, los dos F/A-18F, la
  mancha vista desde arriba, la cabina en picado, el mar en calma, el Pentágono, la audiencia de espaldas y el horizonte.
- **Render:** 4 min 1 s. **Entrega** (`BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar`, 25 s):
  `salidas/incidentes/cortos/02-tictac/entrega/tictac.mp4` (86,3 s, −14,0 LUFS, −1,8 dBTP, 49 MB). El último fotograma es el
  primero (2,9 sobre 255), ningún silencio, y el final, 3,8 dB por debajo del principio (la cola de música). Medido y
  mirado, no escuchado.

## Sesión 11 — 3 de noviembre de 2026 (noche)

La máquina se reinició dos veces seguidas al empezar (la segunda cortó la precarga): se trabajó sin precargar, con
`preparar-corto.sh`, que retoma donde se quedó, y con los modelos cargando en frío.

### 1. Las dos historias

- **Pedido del usuario:** «Buen trabajo, crea dos vídeos cortos más para el canal de supervivencia». Con la fórmula normal.
- **Medido** (`rastreador/youtube.py buscar`, 10 años, 8 búsquedas en español en 35 s y 7 en inglés en 44 s): los **Andes de
  1972**, 14 M en un Short en español y 1,1 M y 868.000 en canales que se multiplican por 142 y 381, con 45 de los 53 vídeos
  de más de 5.000 vistas por encima de 3 veces su canal (en inglés, 18,5 M): la demanda más grande medida en el canal.
  **Yossi Ghinsberg** (Bolivia, 1981): 16 Shorts en español en diez años frente a 80 en inglés, y los que hay llegan a 2,3 M
  (119 veces su canal) y 678.000: el hueco de oferta. También medidos: Poon Lim (4,1 M en español, pero el mar a la deriva
  ya lo contó Alvarenga), Beck Weathers (770.000 con solo 7 Shorts, pero el Everest ya lo contó Lincoln Hall), Ricky Megee
  (1,4 M con 9 Shorts, un relato discutido), Steven Callahan (200.000) y Shackleton (183.000 en español, poco hueco).
- **Datos:** Wikipedia («Uruguayan Air Force Flight 571»: 45 a bordo, el glaciar a unos 3.600 m, la radio el día once, el
  alud del día diecisiete, la caminata de unos 60 km en diez días, la nota de Parrado atada a la piedra de Sergio Catalán y
  los 16 supervivientes) y, para Ghinsberg, Wikipedia y las entrevistas citadas (el lanzallamas con el spray y el mechero es
  su relato). Lo que varía, en los `PUBLICACION.md`.

### 2. Cómo están hechos

- **«72 días en los Andes»** (73,6 s, 18 escenas): el gancho 72 DÍAS · EN LOS ANDES; el secreto, lo que escribió en el papel,
  que se lee al 81 % («Vengo de un avión…»). Los 45 a bordo como puntos que al final se apagan hasta dejar 16, y el mapa
  (`mapa.py`, Natural Earth: el vuelo de Montevideo a Mendoza y a la cordillera, con la fecha y el avión; y la caminata, en
  esquema, con los días del 1 al 10, del Glaciar de las Lágrimas al valle del río Azufre). Lo que tuvieron que comer lo dice
  la voz una vez y con respeto: ninguna imagen.
- **«Tres semanas solo en el Amazonas»** (72,2 s, 20 escenas): el gancho 3 SEMANAS · SOLO EN EL AMAZONAS; el secreto, lo que
  usó contra el jaguar, que se lee al 65 % («Un spray y un mechero»). El mapa de Bolivia y del río Tuichi en esquema (Natural
  Earth no trae ríos), con la búsqueda en barca y los días del 1 al 3.
- **Voz** M2: los guiones salían de unas 245 palabras (más de 90 s): se recortaron a 220 antes de generar (72,9 y 71,6 s).
- **La revisión con provisionales:** el mapa de los Andes no se animaba entero porque definí una función `traza`, que ya
  existe en `ayuda.js` (como `L` en el corto 1 de incidentes): renombrada. Rótulos que se salían por la derecha al acercar la
  cámara («Glaciar de las Lágrimas», «Rurrenabaque») y «La Paz» gigante al acercarse a nueve aumentos.

### 3. Las imágenes y lo que encontró la revisión

- **Dos cortes más.** El proceso de la sesión se reinició a mitad del lote de los Andes (9 de 12 hechas) y, al relanzarlo,
  la tarea en segundo plano se cortó a los 30 min, que es su plazo por defecto (Ghinsberg iba por 4 de 11). Desde ahora,
  `preparar-corto.sh` se salta las planchas que ya tienen su PNG (antes solo miraba el JPG, que se hace al final del lote, y
  habría rehecho las 9) y los lotes largos se lanzan con 2 h de plazo. El servidor de FLUX atiende las peticiones de una en
  una (`una_a_una`): se pueden pedir candidatas sueltas mientras corre un lote, y se intercalan.
- **Imágenes contra la voz** (FLUX.3, unos 130–150 s cada una en el Xeon con AMX):
  - el choque salía con el avión entero bajo el rótulo «Sin alas», y la portada con sus hélices: «twin-engine turboprop…
    without wings» dibuja las alas y los motores (FLUX no hace caso del «without»). Describiendo lo que se ve («a bare smooth
    tube with only short jagged stubs where the wings were torn off») salieron bien;
  - en el río, tres hombres bien vestidos (llegaron dos, en harapos): con «exactly two thin exhausted young men in ragged
    layered clothes», dos;
  - en Ghinsberg, el grupo de cuatro salía con cinco o seis aunque el prompt dijera «exactly four… in single file» (en
    fila horizontal, cuatro); la balsa de la cascada parecía una escalera de pie sobre el agua («tipping over the edge»
    la arregló); y en la orilla, el momento del sello «Vivo», salía boca arriba, con la cara a medias y una ropa que
    parecía un vestido. Boca abajo y de espaldas se entiende, pero de las dos candidatas una tenía a los de la canoa (Kevin
    y Tico, personas reales) de cara: la otra, de espaldas. Mirar también a los secundarios.
- **El check** del corto 15: 0 errores y cuatro avisos de lectura, todos ciertos: «Santiago» a 22 px en el mapa (los tres
  nombres, a 28), «Montevideo» que salía del cuadro al acercar la cámara (se funde con los países), el sello «Ya no los
  buscan» 0,66 s en pantalla (entra con «radio»: 1,5 s) y «Mueren 8 más» 0,77 s (entra con el segundo «Mueren»). Y una
  escena de 8,5 s con un solo rótulo (el pacto): «La decisión más difícil», con la voz. El del 16, uno: «Hongos en los
  pies» 0,59 s, porque la voz dice «Los pies se le pudren por los hongos» y «hongos» es la última palabra (entra con
  «pies»). Los dos, después, 0 avisos; la mezcla, 0 avisos en los dos (música a 15–22 LU bajo la voz).

### 4. Render y entrega

- **Andes:** render en 6 min 22 s, con FLUX cargando en frío a la vez; `salidas/supervivencia/cortos/15-andes/entrega/andes.mp4`
  (73,6 s, −14,4 LUFS, −1,6 dBTP, 57 MB). El último fotograma es el primero (2,6 sobre 255), ningún silencio; el último
  segundo y medio, 10,7 dB por debajo del principio, pero es la pausa final de la voz: la música llega al bucle a −18,2 dB
  y empieza a −19,0 (medido en el lecho), sin salto.
- **Ghinsberg:** render en 3 min 28 s, con la CPU libre; `salidas/supervivencia/cortos/16-ghinsberg/entrega/ghinsberg.mp4`
  (72,2 s, −14,5 LUFS, −1,6 dBTP, 67 MB); bucle a 2,7 sobre 255, ningún silencio, el final 5,7 dB por debajo del principio.
- Las dos entregas con `BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar` (27 y 24 s), y los fotogramas sacados
  del MP4 coinciden con la revisión. Medido y mirado, no escuchado.

## Sesión 12 — 6 de noviembre de 2026

Máquina nueva (Xeon a 2,1 GHz con AMX). Mi rama (`claude/eloquent-newton-4i4ynf`) estaba en la sesión 1; el trabajo de la 11
(`ccr-b5358caa-o686hm`, que ya contiene las demás) se trajo por avance rápido. La máquina se reinició una vez a mitad (el disco
se conservó).

### 1. La red del entorno y la instalación

- **Pedido del usuario:** «Descarga las herramientas y crea dos vídeos más para el canal de supervivencia».
- **La sesión arrancó en el entorno «Default», sin ningún dominio permitido:** Hugging Face daba 403 en el proxy y
  `./instalar.sh` se paraba al empezar; tampoco llegaban jsDelivr, PyTorch, BigSoundBank ni Wikipedia. El entorno de las
  sesiones anteriores («Predeterminado») tiene la red sin restricciones, y a una sesión en marcha no se la puede pasar a uno
  así. Se creó, con la aprobación del usuario, el entorno personal **«VIDEOS-AUTOMATIZADOS-»** con la lista exacta de dominios
  que piden los scripts del repositorio (la tabla, en `docs/entorno.md`), y al primer intento faltó uno más: el índice de
  PyTorch redirige ahora a `download-r2.pytorch.org`.
- **Instalación: 13 min 50 s** (`./instalar.sh` completo, con la descarga de FLUX.3 en 27 s): todo `ok` menos los dos
  opcionales (FLUX.2 klein y stable-diffusion.cpp). Quedan 16 GB libres.
- **La clave de YouTube no se pudo poner:** el formulario de credenciales de la sesión solo guarda claves en `Authorization:
  Bearer`, y Google responde 401 con esa cabecera (`X-Goog-Api-Key` hay que ponerla a mano en los secretos de red del
  entorno). Sin ella, el rastreador no midió: las historias salieron de las candidatas que midió la sesión 11.
- La API de Wikipedia limita el ritmo (429 a la tercera petición seguida): se leyó artículo a artículo.

### 2. Las dos historias

- **Elegidas** (fórmula del canal: una con demanda probada en español y otra con hueco, cambiando de escenario respecto a
  los Andes y la Amazonía): **Poon Lim** (133 días solo en una balsa en el Atlántico, 1942–1943: 4,1 M de vistas en un
  Short en español, la demanda más grande de las candidatas que quedaban) y **la expedición del Endurance de Shackleton**
  (1914–1916: en español, 183.000 como mucho y el inglés en alza; la Antártida, escenario nuevo, y un final que toca a
  Latinoamérica: los rescató un barco de la Armada de Chile). Descartadas: Beck Weathers (repite el Everest de Lincoln Hall),
  Pedro Serrano (repite la isla de Selkirk), Hugh Glass (casi todo leyenda), Ricky Megee (relato discutido) y Steven Callahan
  (el mar otra vez, con menos demanda).
- **Datos:** para Poon Lim, las dos Wikipedias, uboat.net (54 a bordo, 53 muertos, un superviviente), Hartlepool History y
  Maritime Quest; para Shackleton, las dos Wikipedias de la expedición, la del Endurance y la de Luis Pardo, la Royal Navy, la
  Revista de Marina de la Armada de Chile, Emol, el National Oceanography Centre (el pecio, a 3.008 m en 2022) y la
  cronología de Cool Antarctica (497 días sin pisar tierra). Lo que varía, en el `PUBLICACION.md` de cada uno: el agua de la
  balsa (45 o 40 litros), si el primer anzuelo era el muelle o un cable de la linterna (el vídeo dice «una pieza»), el
  submarino que lo vio, la fecha en que llegó el Yelcho (una nota de Chilevisión da el 5 de agosto; las demás, el 30). Las
  cuatro lunas llenas de la balsa de Poon Lim, calculadas con el mes sinódico medio.
- **Guiones** de 239 y 233 palabras: voz M2 de 76,7 s (2 min 35 s con la carga en frío) y 81,2 s (1 min 23 s). Los nombres,
  escritos como suenan («Pun Lim», «Shákleton», «Endúrans», «Uédel») y devueltos a su grafía en los subtítulos con
  `pantalla.json`; comprobados con el propio alineador wav2vec2, que es un reconocedor de voz: oye «pun lim», «chakleton»,
  «endurans», «weadle» y «yelco». Y «mil trescientos» va en `pantalla.json` como «1.300»: `subtitulos.py` toma los números
  de 1000 a 2100 por años y lo escribía sin punto.

### 3. Cómo están hechos

- **«133 días solo en una balsa»** (Poon Lim, 77,4 s, 23 escenas): el gancho 133 DÍAS · SOLO EN UNA BALSA y, en el segundo 4,
  el tiburón bajo la balsa con NO SABÍA NADAR; el secreto, «lo que bebió cuando se quedó sin agua», que se lee al 74 %
  («Sangre de tiburón», sobre la lucha en silueta: nada de sangre en imagen). Dos escenas dibujadas nuevas: `mapa.html` con
  `mapa.py` (Natural Earth: el Atlántico entre Brasil y África, la fecha a máquina, el carguero por su ruta y la cámara que
  baja al punto del hundimiento, a 397 km de la costa; y la deriva hacia el oeste con los días del 1 al 133, el agua turbia
  de la costa y el rescate frente a Pará) y `balsa.html` (la balsa vista desde arriba con sus 2,4 m, el agua, las galletas
  y la linterna, la cuerda y los nudos de los días; y, sobre la foto de la noche, los nudos que se apagan y las cuatro lunas
  llenas). Los 54 del Benlomond como puntos que se apagan hasta dejar uno («1 de 54»).
- **«Atrapados en el hielo»** (Shackleton, 81,9 s, 23 escenas): el gancho 28 HOMBRES · ATRAPADOS EN EL HIELO; el secreto, de
  dónde venía el barco que los salvó, que se lee al 78 % («Chile»). Escenas dibujadas nuevas: `barco.html` (el Endurance de
  perfil, un bergantín goleta de casco negro metido en el hielo: los témpanos se levantan con «hielo», y con «aplasta» se
  escora, se raja y todo tiembla) y un `mapa.html` con cinco modos sobre una sola proyección: la Antártida entera con el plan
  de cruzarla por el polo y el barco que entra en el mar de Weddell y queda rodeado de témpanos; la isla Elefante y los
  1.300 km del bote hasta Georgia del Sur; Georgia del Sur de cerca, con Stromness al otro lado; los tres intentos que paró
  el hielo; y la ruta del Yelcho desde Punta Arenas con Chile encendido. Los nombres y los puntos del mapa guardan su tamaño
  en pantalla aunque la cámara se acerque. Los 22 de la isla, como puntos que al final se encienden («Vivos»).
- **Música** («solo piano and high strings»): las dos del Poon Lim con el 0 % de graves (la 1, de −13 a −20 dB; la 2, de −11
  a −23: la 1); las del Shackleton, una con el 31 % bajo 150 Hz (fuera) y otra con el 0 % pero en crescendo de −20 a −7 dB:
  sin sus primeros 4,5 s y con `comprimir` 6, el lecho va de −17 a −19 dB. 380 y 478 s cada par.
- **Sonido** (BigSoundBank, CC0): el torpedo (1023) y el trueno (3113), con sus destellos, el avión que pasa (3008) y el golpe
  de la jarra (2453); el hielo que aplasta el casco y el que se parte bajo el campamento (2206), la ola contra el bote (2570)
  y el silbato de vapor de Stromness (0226, «Whistling train», un silbato de vapor de verdad con varios tonos de 390 a 640
  Hz; los de foley eran un tono puro de 790 Hz). `revisar_mezcla.py`: 0 avisos y ningún hueco en los dos; la música, de 16 a
  17 LU bajo la voz en el 17 y de 15 a 21 en el 18 (el silbato, a 0,12, quedaba 2,7 LU bajo la voz: a 0,065).
- **Imágenes** (FLUX.3 a 720 × 1280 y EDSR): 13 y 12, unos 150 s cada una compartiendo la CPU. **Rehechas en el 17:** la gaviota
  (dos manos desde lados opuestos, como si hubiera dos personas), el avión (un aparato raro con un ala enorme y torcida:
  describiendo el casco en forma de barco y el ala recta encima, un hidroavión reconocible) y los pescadores (cuatro cuando la
  voz dice tres, y Poon Lim boca arriba con la cara a la vista: con «exactly three… in one horizontal row» y «lying face
  down», bien).

### 4. Lo que encontró la revisión

- **Un trazo que «se dibuja» en un mapa con `vector-effect: non-scaling-stroke`:** Chrome mide el guion del trazo en píxeles de
  pantalla. En cuanto la cámara acercaba el mapa, el naranja de la ruta iba por delante del barco y la deriva no salía de la X.
  Corregido multiplicando el largo por la escala de la cámara en cada fotograma; los mapas de los cortos anteriores usan el
  largo sin escalar (anotado en `CLAUDE.md`).
- **La escena del barco no se animaba:** `const f = $(".fecha")` choca con `f()` de `ayuda.js` (`invalid_inline_script_syntax`
  en el `check`). Y un camino del mapa llamado `entrada` se tomó por la transición de `escena()` (`KeyError`).
- **El mapa de cinco modos pasó de 300 líneas** (`composition_file_too_large`): con un comentario corto y líneas juntas, 295.
- **Los puntos:** 53 que se apagan de 0,04 en 0,04 s tardaban 2,1 s y el superviviente no llegaba a encenderse antes de que
  acabara la escena. `comun/puntos.html` acepta ahora `ritmo` (por defecto el de siempre, para que los cortos anteriores salgan
  iguales); el 17 usa 0,012.
- **Tiempos de lectura** (`check`, 14 avisos en el 17 y 3 en el 18, todos ciertos): rótulos que entraban con la última palabra
  y salían enseguida; se adelantan a la palabra que los anuncia. «Brasil» a 25 px; «OCÉANO ATLÁNTICO» cortado por la derecha;
  «ANTÁRTIDA» y «Polo Sur» medio visibles detrás de los subtítulos al acercarse la cámara; el hielo alrededor del Endurance,
  una bola en vez de un mar de témpanos; «Punta Arenas» cortado.
- **Contraste, uno cierto y uno falso:** la frase del récord («Espero que nadie tenga que batir este récord») caía sobre la
  luna llena (2,45:1): va en una caja oscura. El de «cinco» en el 18 es el resaltado a medio pasar a «meses» (mirado en el
  fotograma).
- **Subtítulos que repetían lo que la pantalla ya escribe en grande** (NO SABÍA NADAR, 2 MINUTOS, VIVO, 497 DÍAS, el contador
  de 36 horas, la ficha): fuera en esos tramos.

- **Las lunas, encima de la luna:** en el MP4 del 17 (no en la hoja de revisión) las cuatro lunas dibujadas caían sobre la
  luna enorme de la foto y una casi desaparecía. Van ahora entre la luna y el horizonte, con la foto más oscura: se rehízo
  el render.
- **La revelación del 18 duraba 0,7 s:** «Chile» se destapaba con la palabra y el mapa entraba enseguida. El mapa entra
  ahora con «agosto» (1,2 s de «CHILE» a la vista) y `comun/ficha.html` acepta `tam` (por defecto, los 128 px de siempre):
  «Chile», a 190.
- `check` al final: 0 errores y 0 avisos en el 17; en el 18, el contraste falso de «cinco».

### 5. Render y entrega

- **Poon Lim:** render en 4 min 38 s (compartiendo la CPU con el lote de FLUX del 18; el primero, antes de corregir las lunas,
  4 min 51 s); `salidas/supervivencia/cortos/17-poon-lim/entrega/poon-lim.mp4` (77,4 s, −14,4 LUFS, −1,4 dBTP, 61 MB). El
  último fotograma es el primero (3,0 de diferencia media sobre 255), ningún silencio, y el final 4,9 dB por debajo del
  principio: acaba en la cola de música.
- **Shackleton:** render en 3 min 42 s, con la CPU libre; `salidas/supervivencia/cortos/18-shackleton/entrega/shackleton.mp4`
  (81,9 s, −14,5 LUFS, −1,6 dBTP, 67 MB); bucle a 2,7 sobre 255, ningún silencio; el último segundo y medio, 9,9 dB por debajo
  del primero, porque es la pausa final de la voz (la música, 1,4 dB más baja en el corte del bucle).
- Las dos entregas con `BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar` (29 y 27 s), y los fotogramas sacados
  del MP4 coinciden con la revisión. Medido y mirado, no escuchado.
- **Tiempos de la sesión:** instalación 13 min 50 s; voces, 2 min 35 s y 1 min 23 s; música, 6 min 20 s y 8 min (dos
  candidatas de 30 s cada vez); imágenes, 40 min y 41 min con la ampliación (más 6 candidatas rehechas, intercaladas en el
  servidor); render, unos 4 min cada uno. Una copia de las dos entregas, en `/workspace/entregas/` para verlas desde la app.

## Sesión 13 — 7 de noviembre de 2026

Misma máquina que la 12 (Xeon a 2,1 GHz con AMX), reiniciada antes de empezar: las herramientas seguían instaladas y bastó
precargar (5 min 3 s). La sesión sigue en el entorno «VIDEOS-AUTOMATIZADOS-»; la clave de YouTube sigue sin estar.

### 1. Las dos historias

- **Pedido del usuario:** «Crea dos vídeos más para el canal de supervivencia».
- **Sin la clave de YouTube, se probó el dataset de TikTok** (`rastreador/tiktok.py`): octubre de 2026 está a medias (94.532
  vídeos en español), así que se extrajo septiembre entero (5.066.308 en español y 31.333.695 en inglés, 275 s). Para una
  historia concreta es demasiado escaso (Jessop, Shackleton, Poon Lim o Zamperini: 0 vídeos en español en el mes); para un
  tema sí da algo: el Titanic, 117 vídeos en español, compartidos 25,2 veces por cada mil vistas (3 veces la media del
  idioma, 7,8), y 860 en inglés (el mayor, 3,8 M). `tema()` fallaba con 0 vídeos (formateaba una mediana vacía): ahora lo
  dice y sigue.
- **Elegidas:** **Violet Jessop** (la demanda: el Titanic, y una protagonista nacida en Argentina) y **el vuelo 5390 de
  British Airways** (el hueco, y un escenario nuevo: el aire). Descartadas: Hugh Glass (casi todo leyenda), Beck Weathers
  (repite el Everest) y Pedro Serrano (repite la isla).
- **Datos:** las dos Wikipedias de cada historia y, para lo que solo cuentan las memorias de Violet Jessop (el cepillo de
  dientes, el cráneo roto), National Geographic, Mental Floss y Gizmodo. Lo que varía, en el `PUBLICACION.md` de cada uno.
  Dos cambios por las fuentes: «cogió» pasó a «se llevó» («coger» es vulgar en Argentina y México) y «Cinco meses después»,
  a «Menos de cinco meses después» (las dos Wikipedias: «fewer than five months»), con la voz rehecha (58 s).
- **Guiones** de 238 y 213 palabras: voz M2 de 77,0 s y 78,8 s. Nombres como suenan («Váiolet Yésop», «Titánic», «Olímpic»,
  «Británic», «Carpatia», «Brítish Érweis», «Bírmingam», «Lánkaster», «Náiyel Ógden», «Sauzámpton») y devueltos a su grafía
  con `pantalla.json`; el alineador oye «titanic», «olympic», «calpatia», «britanic» y «baiolet».

### 2. Cómo están hechos

- **«Insumergible»** (Violet Jessop, 77,7 s, 22 escenas): el gancho 3 BARCOS · SOBREVIVIÓ A LOS TRES sobre el Titanic de
  noche; el secreto, «lo que se llevó del Britannic», que se lee al 86 % («Su cepillo de dientes»: en el Titanic lo había
  perdido todo). Escena dibujada nueva, `gemelos.html`: los tres gemelos de la White Star de perfil (el Olympic y el Titanic,
  de casco negro y cuatro chimeneas color ante con la punta negra; el Britannic, barco hospital, blanco con la franja verde y
  las cruces rojas), uno encima de otro, con el año y el nombre a la vez que la voz; Violet es un punto naranja que baja de
  un barco al siguiente («la mandan a su gemelo»), y cada barco que deja atrás se queda con su sello (CHOQUE, HUNDIDO). Al
  final, los tres con Violet en cada uno. Sale cuatro veces: el Olympic, el paso al Titanic, el paso al Britannic y el
  repaso final («Volvió a trabajar en barcos»).
- **«Fuera del avión»** (el vuelo 5390, 79,5 s, 21 escenas): el gancho 5.000 METROS · FUERA DEL AVIÓN y, con «Y
  sobrevivió», el mismo plano más cerca con el sello; el secreto, el error «de menos de un milímetro», que se lee al 84 %
  («84 tornillos más finos»), y después 0,66 mm en grande. Tres escenas dibujadas nuevas: `cabina.html` (el morro del BAC
  One-Eleven de perfil por el lado del capitán, gris y azul sin logos, sobre las nubes: el contador de 13 minutos, el
  parabrisas que se enciende y sale volando con los papeles de la cabina; el capitán en naranja, medio cuerpo fuera y
  tumbado sobre el techo, con las piernas dentro a trazos y las rodillas enganchadas en los mandos; la cabeza que golpea el
  avión y, con «muerto», el capitán que se apaga a gris), `planta.html` (el avión desde arriba: si lo sueltan, el aire se lo
  lleva contra el ala o el motor de su lado, que se encienden con cada palabra) y un `mapa.html` con `mapa.py` (Natural
  Earth: la ruta prevista de Birmingham a Málaga, que se dibuja a guiones mientras la cámara se aleja, y el desvío de Didcot
  a Southampton con los minutos de 0 a 22). −17 °C y +600 km/h, en grande sobre la foto del capitán fuera del avión.
- **Música** («solo piano and high strings»): en el 19, la 1 con el 0 % de graves y de −17 a −24 dB por tramos de 1,5 s (con
  un valle de −28 que suaviza `comprimir` 3: el lecho va de −20 a −23 por tramos de 3 s); la 2, con el 46 % bajo 150 Hz,
  fuera. En el 20 no valió ninguna de la primera tanda (semilla 201: una con el 87 % bajo 150 Hz y la otra se apagaba de −21
  a −47 dB a mitad) y se pidió otra (semilla 202).
- **Sonido** (BigSoundBank, CC0): en el 19, el Hawke contra el Olympic y la mina (1023, con su temblor), el iceberg que raspa
  el casco (0303), la sirena del Carpathia al amanecer (0226) y Violet que cae al agua (1521); en el 20, el viento a 5.000 m
  al principio y al final del bucle (0154), el avión que despega y aterriza en el mapa (3008), el parabrisas que sale volando
  (1023, con el temblor), el viento por el hueco (0154) y la cabeza contra el avión (2453). La primera mezcla dejaba la mitad
  de los efectos entre 13 y 26 LU bajo la voz («casi no se oye»): subidos hasta 8,6–13,7 LU bajo ella. `revisar_mezcla.py`:
  0 avisos y ningún hueco en los dos.

### 3. Lo que encontró la revisión

- **En los dibujos, antes de tener las imágenes** (`snapshot --at`): el capitán salía como un palito y los dos círculos
  de las «manos» junto al parabrisas negro, vistos desde arriba, parecían un ojo: **`.prota` es una clase de `marca.css`** (la
  de los mapas, con `stroke-width: 3`) y pisaba el grosor de los trazos; el capitán va ahora con su clase. Los subtítulos
  blancos caían sobre nubes blancas: nubes más abajo y el velo del canal. La niebla de la descompresión, en círculos,
  parecían burbujas: ahora salen los papeles de la cabina y el aire se los lleva hacia la cola. «Málaga» quedaba detrás de
  los subtítulos y «INGLATERRA», de lejos, encima de «Birmingham». Y el punto de Violet entraba volando desde la esquina:
  **`svgOrigin` cuenta en el espacio del padre del elemento** (el lienzo, para un grupo suelto), no en el suyo; para escalar
  un grupo movido con `x`/`y` desde su sitio, `svgOrigin` con su posición.
- **`check`** (con imágenes provisionales en `proyecto/assets/img/`): 0 errores; avisos ciertos, dos rótulos que se leían
  menos de lo debido («El más grande del mundo», 1 s; «Vuelve a volar», 0,7 s) y un efecto que pasaba del final del vídeo.
- **Imágenes** (FLUX.3 a 720 × 1280 y EDSR): 15 y 10, de 122 a 250 s cada una según lo que compartía la CPU. **Rehechas en
  el 19:** el Titanic del gancho (un iceberg flotaba encima de las chimeneas), el bote (se le veía la cara a la joven del
  bebé, que es Violet: ahora el bote baja por el casco visto desde el agua, con siluetas), la noche en el bote (otra vez la
  cara: ahora el bote solo en el mar, de lejos), el choque (chimeneas rojas de la Cunard y un destructor moderno: con
  «four pale buff yellow funnels with black tops» y «an old grey 1890s naval cruiser with two tall funnels», bien) y el
  Britannic (navegaba tranquilo y parecía un ferri; con «sinking: its bow already under the water» sigue sin hundirse, pero
  ya es un barco hospital grande, con su franja y sus cruces, y los botes alejándose: el hundimiento lo cuentan la voz y
  los 55 MINUTOS). **Rehecha en el 20:** «agarra» (un hombre sentado de cara, que sería el capitán): ahora, de cerca, las
  manos que sujetan el cinturón del capitán, que sale por el parabrisas.
- **Con las imágenes buenas** (`snapshot --review`, 44 fotogramas en el 19): todo en su sitio. `check` del 19: 0 errores y un
  aviso, el contraste falso del subtítulo «años» a medio resaltar (mirado en el fotograma).

### 4. Render y entrega

- **Violet Jessop:** render en 4 min 17 s (compartiendo la CPU con el lote de FLUX del 20);
  `salidas/supervivencia/cortos/19-jessop/entrega/jessop.mp4` (77,7 s, −14,4 LUFS, −1,7 dBTP, 52 MB). El último fotograma es el
  primero (1,9 de diferencia media sobre 255), ningún silencio, y el último segundo y medio 5,5 dB por debajo del primero
  (la pausa final de la voz y la cola de la música). Los fotogramas sacados del MP4 coinciden con la revisión.
- **El vuelo 5390:** render en 3 min 33 s, con la CPU libre; `salidas/supervivencia/cortos/20-ba5390/entrega/ba5390.mp4`
  (79,6 s, −14,4 LUFS, −1,6 dBTP, 42 MB); bucle a 2,3 sobre 255, ningún silencio; el último segundo y medio, 7,6 dB por debajo
  del primero (la cola tras la última palabra, con el viento del principio para que el bucle no empiece en silencio).
  Antes del render, `check` con 0 errores y 0 avisos, y el sello «VIVO» adelantado (duraba 0,8 s). La música nueva, la 2 de
  la semilla 202: el 1 % bajo 150 Hz y de −18 a −23 dB por tramos de 1,5 s; a 0,1 quedaba a −14 LU de la voz al principio, y
  a 0,085, de 16 a 22 LU bajo ella.
- Las dos entregas con `BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar` (29 y 26 s). Medido y mirado, no
  escuchado.
- **Tiempos de la sesión:** precarga, 5 min; voces, 62 y 55 s (la del 20 rehecha, 58 s); música, 419 y 377 s, y 503 s la
  segunda tanda del 20; imágenes, 59 min el lote del 19 y 37 min el del 20 con la ampliación (más 12 candidatas intercaladas
  en el servidor); render, 4 min 17 s y 3 min 33 s. En el `imagenes.json` de cada corto quedan el prompt y la semilla
  buenos (los de las rehechas, nuevos), y la primera tanda de música del 20, en el `_descartadas` de su `musica.json`.

## Sesión 14 — 7 de noviembre de 2026 (tarde)

La misma máquina, reiniciada otra vez (Xeon a 2,1 GHz con AMX; el disco se conservó): todo instalado, precarga en 5 min
40 s. La clave de YouTube sigue sin estar (Google responde 403).

### 1. Las dos historias

- **Pedido del usuario:** «Crea dos vídeos más para el canal de supervivencia».
- **Medida, con el dataset de TikTok** (septiembre; sin la clave de YouTube): «The Impossible» en inglés, 82 vídeos con un
  acierto del 29,3 % (más de 100.000 vistas; el idioma, el 2,4 %); el tsunami en español, 51 vídeos, compartidos 12,3 veces
  por cada mil vistas (el idioma, 7,8). Jan Baalsrud: un solo vídeo en español (1.100 vistas, de una cuenta de historias
  reales de supervivencia) y ninguno en inglés. Para las demás candidatas el dataset no da para decidir (Zamperini 0,
  Onoda 31 en inglés y 12 en español, Vulović 1, Bethany Hamilton 2, Mawson 5, Ada Blackjack 4).
- **Elegidas:** **la familia de María Belón en el tsunami de 2004** (la demanda: la película «Lo imposible», española, y
  un escenario nuevo: el tsunami) y **Jan Baalsrud** (el hueco, y otro escenario nuevo: la guerra en la nieve del Ártico).
- **Fuentes:** la API de Wikipedia limita el ritmo (429 casi seguidos: hubo que esperar 25–40 s entre peticiones), y los
  agentes de lectura web no llegan a Wikipedia (su red no la resuelve) ni a The Guardian. Se leyeron la Wikipedia en español
  de María Belón, la inglesa de los efectos del tsunami en Tailandia (Khao Lak: 3.950 muertos confirmados, quizá más de
  4.500), las dos de Jan Baalsrud y la de la Operación Martin; lo demás, con búsquedas (Mamamia, CinéSérie, Ara, HistoryNet,
  Explorersweb). Lo que varía, en el `PUBLICACION.md` de cada uno.
- **Guiones** de 241 y 236 palabras: voz M2 de 82,0 s y 77,0 s («Kao Lak», «Quique», «Yan Bálsrud», «samis»; el
  alineador oye «kao lak», «kike», «yamvals rud», «samis»).

### 2. Cómo están hechos

- **«Lo imposible»** (la familia Belón, 82,7 s, 19 escenas): el gancho 5 DE 5 · VIVOS TRAS EL TSUNAMI sobre la ola que llega
  al hotel; el secreto, «adónde llegó su historia», que se lee al 88 % (EL CINE: «LO IMPOSIBLE»), con la sala de cine y
  Naomi Watts, a la que eligió la propia María. Escenas dibujadas nuevas: `familia.html`, los cinco como figuras sin cara
  con su nombre y su edad, en tres modos (juntos, con Quique y los niños en la piscina; separados por la ola, María y Lucas
  en un hospital y Quique encontrando a Tomás y a Simón; y otra vez los cinco: Simón baja en el hospital de su madre,
  después llegan el padre y Tomás, y con «Vivos» las cinco figuras se vuelven naranjas: 5 DE 5 · VIVOS), y un `mapa.html`
  con `mapa.py` (Tailandia se enciende y la cámara baja a Khao Lak con la fecha a máquina; y el terremoto frente a Sumatra
  con tres ondas que llegan a Khao Lak con la palabra: casi 4.000 muertos).
- **«El duodécimo hombre»** (Jan Baalsrud, 77,8 s, 21 escenas): el gancho 9 DEDOS · SE LOS CORTÓ ÉL MISMO sobre un hombre
  que sube por la nieve con un pie envuelto, y con «Y aun así escapó» el mismo plano más cerca con el sello ESCAPÓ; el
  secreto, «cómo cruzó la frontera», que se lee al 74 % (EN UN TRINEO DE RENOS, con pastores sami). Un `mapa.html` con
  `mapa.py` (el pesquero desde las Shetland hasta Toftefjord, con Noruega encendida; y, de cerca, la huida por los fiordos
  hasta la frontera, donde Suecia se enciende con «a salvo»), los doce como puntos (`comun/puntos.html`: SOLO ÉL, y los
  otros once se apagan), los 27 días en la camilla con un contador y 9 DEDOS en grande sobre la navaja (nada de heridas en
  imagen).
- **Música** («solo piano and high strings»): en el 21, la 2 (el 20 % bajo 150 Hz, por debajo del límite del canal, y de −16
  a −21 dB); la 1 tenía el 64 %. En el 22, la 1 (el 13 %, de −20 a −26 dB). 451 y 415 s cada par.
- **Sonido** (BigSoundBank, CC0): en el 21, el estruendo de la ola y el agua que lo arrastra todo (2570, con su temblor); en
  el 22, el viento del principio y del final del bucle y la ventisca (0154), el pesquero que vuelan (1023, con destello y
  temblor) y el alud (2570). `revisar_mezcla.py`: 0 avisos y ningún hueco; en el 22 la música quedaba a −14 LU de la voz al
  final: a 0,085, y 0,075 después de la revelación (de 16 a 22 LU bajo la voz).

### 3. Lo que encontró la revisión

- **La familia:** `const aparece` habría chocado con el `aparece` de `ayuda.js` (la escena entera se queda sin animar): se
  llama `asoma` (la lista de nombres prohibidos, ampliada en `CLAUDE.md`). Las figuras eran pequeñas y dejaban media
  pantalla vacía (un 30 % más grandes); la piscina parecía una barra (con olas dibujadas, se lee como agua); y el sello VIVOS
  tapaba la cruz del hospital (va al lado del 5 DE 5).
- **Textos que no cabían:** «SOBREVIVIERON AL TSUNAMI» (24 letras) no habría cabido en la línea naranja del gancho, donde
  caben unas 21 (medido en el 19): VIVOS TRAS EL TSUNAMI. «Manndalen, Noruega» (18 letras) rozaba el borde: «Manndalen».
  Y «TAILANDIA» salía a 27 px en el mapa (el `check` pide 28): a 54 en el dibujo.
- **Imágenes** (FLUX.3 a 720 × 1280 y EDSR): 11 y 14, de 158 a 354 s cada una según lo que compartía la CPU. **Rehecha en el
  21:** el rescate (se le veía la cara a la mujer de la camilla, que sería María): ahora los tailandeses se alejan con la
  camilla y ella va tapada hasta los hombros (la otra candidata, tapada entera, parecía un muerto). **Rehechas en el 22:**
  la camilla (se le veía la cara al hombre envuelto: ahora, de lejos y por detrás, cuatro campesinos diminutos la suben por
  la ladera de noche), el trineo («completely wrapped in furs with his head covered» le dejó la cara al aire tres veces de
  tres: ahora, desde lo alto, la fila de renos con el trineo y dos pastores diminutos) y el hospital (la primera le enseñaba
  la cara y los pies desnudos; con los pies vendados asomando, FLUX pintó los diez dedos de quien se cortó nueve, dos veces
  de dos: una cama vacía con muletas junto a la ventana). 13 candidatas en total, intercaladas en el servidor.
- **El trineo, bajo el subtítulo:** con la imagen nueva, en la escena de los pastores el subtítulo tapaba el trineo. El plano
  corta más cerca al quitarse la ficha (de 1,18 a 1,26, con el origen abajo) y el trineo y los pastores quedan encima.
- **`check`:** 0 errores en los dos; en el 22, un aviso, el contraste falso de «deja» (el subtítulo a medio resaltar, mirado
  en el fotograma). Con las imágenes buenas, `snapshot --review` de los dos (y las escenas del trineo y del hospital, otra
  vez tras cambiarlas): todo en su sitio y ninguna cara.

### 4. Render y entrega

- **La familia Belón:** render en 5 min 14 s (compartiendo la CPU con el lote de FLUX del 22);
  `salidas/supervivencia/cortos/21-belon/entrega/belon.mp4` (82,7 s, −14,5 LUFS, −1,7 dBTP, 65 MB). El último fotograma es
  el primero (2,5 de diferencia media sobre 255), ningún silencio, y el último segundo y medio 4,9 dB por debajo del primero
  (la pausa final de la voz y la cola de la música). Los fotogramas sacados del MP4 coinciden con la revisión.
- **Jan Baalsrud:** render en 3 min 48 s, con la CPU libre; `salidas/supervivencia/cortos/22-baalsrud/entrega/baalsrud.mp4`
  (77,8 s, −14,4 LUFS, −1,6 dBTP, 68 MB); bucle a 2,4 sobre 255, ningún silencio; el último segundo y medio, 6,2 dB por
  debajo del primero (la cola tras la última palabra, con el viento del principio para que el bucle no empiece en
  silencio). Los fotogramas sacados del MP4 coinciden con la revisión.
- Las dos entregas con `BUCLE=1 GRAVES=-20 PICO=-2 video/entregar.sh … -14 copiar` (35 y 28 s). Medido y
  mirado, no escuchado.
- **Tiempos de la sesión:** precarga, 5 min 40 s; voces, 59 y 55 s; música, 451 y 415 s; imágenes, 41 min el lote del 21 y
  55 min el del 22 con la ampliación (más 13 candidatas intercaladas en el servidor, de 122 a 214 s cada una); render, 5 min
  14 s y 3 min 48 s. En el `imagenes.json` de cada corto quedan el prompt y la semilla buenos (los de las rehechas,
  nuevos).

## Sesión 15 — 13 de noviembre de 2026

La misma máquina (Xeon a 2,1 GHz con AMX; el disco se conservó): precarga en 6 min 23 s.

### 1. Una prueba de anuncio con clips de un generador externo

- **El encargo:** probar anuncios de producto. Un generador de vídeo externo hace clips de 10 s (720 × 1280, 24 fps, con
  efectos de sonido) y aquí se hace la posproducción. El material del cliente (fotos, clips, guiones y entregas) va en
  `salidas/anuncios/`, fuera del repositorio.
- **Cómo se pidieron los clips:** una instrucción para el agente del generador y un paquete de prompts en inglés con los
  mismos bloques fijos copiados palabra por palabra en cada uno (personajes con casco y visera oscura, la moto sin marca,
  el estilo); una acción y un movimiento de cámara por clip, y la cámara a la velocidad de la moto con los cascos en la
  mitad de arriba, para poner textos junto a ellos sin seguimiento.
- **Lo que llegó (8 clips):** consistencia buena. Pero el generador puso emblemas de marcas reales (el diapasón de Yamaha en
  el depósito, un ala tipo Honda, un logo tipo AGV en un casco), una visera clara con la cara visible y el aparato dibujado
  a su manera, sin pantalla.
- **Lo que se hizo aquí:**
  - Los emblemas, borrados con seguimiento fotograma a fotograma (plantilla de OpenCV desde anclas medidas a mano, hacia
    delante y hacia atrás) e inpainting; interpolando entre anclas, el parche se perdía a mitad de tramo. Sobre un casco
    blanco, máscara y relleno más anchos y un poco de desenfoque, o queda una mancha gris.
  - La visera clara, oscurecida con una elipse difuminada que sigue la cabeza: parece ahumada.
  - El producto real: la foto del cliente recortada con BiRefNet (75 s) y ampliada con EDSR; las pantallas LCD
    redibujadas encima con una homografía (CSS `matrix3d`), para que muestren lo que pida cada plano, y los anillos RGB con
    un `conic-gradient` en `mix-blend-mode: color` que gira.
  - Las palabras que se lleva el viento: las letras de un bocadillo salen girando y desenfocadas, con un generador de
    números con semilla (con `Math.random`, cada proceso del render dibujaría otra cosa).
  - HyperFrames monta vídeo a 24 fps, como los clips (`data-media-start`, `data-volume`): render de 30 s en 73–85 s. El
    `check` avisa (`duplicate_audio_track`) de dos sonidos solapados en la misma pista: cada sonido, en una pista libre.

### 2. Música para uso comercial: ACE-Step 1.5

- Sin música, el anuncio parecía una demostración, y MusicGen no vale para esto (CC BY-NC). Lo que hay al día: ACE-Step 1.5
  (MIT; su ficha dice que se entrenó con música licenciada y libre de derechos y que lo generado se puede usar
  comercialmente), con una versión en C++ con GGML para la CPU (acestep.cpp). El usuario autorizó instalarlo:
  `./instalar.sh musica` (se compila con `-march=native` en unos 2 min; 5,4 GB de modelos: codificador de texto Q8, DiT
  turbo Q8, VAE y LM 1.7B Q8). Para que cupieran se borraron 6 renders intermedios de cortos ya entregados (338 MB).
- **Medido:** una pieza instrumental de 34 s en 4 min 38 s (el LM, 47 s y 3,9 GB; la síntesis, 231 s y 5,8 GB, 91 s de
  ellos el VAE). Tres juntas, 151 s + 656 s: el lote no gana tiempo.
- **Cómo salen:** bucles de frases de 8 s, sin entrada ni final, con pulso claro a los 120 BPM pedidos y el 65–85 % de la
  energía bajo 150 Hz. La estructura se hace en la edición: un primer tiempo de compás (el flujo espectral del bombo, de 40
  a 120 Hz) cae en el corte al producto; antes suena tapada (paso bajo a 380 Hz) y el filtro se abre en 1,4 s, con 0,12 s
  de corte justo antes del golpe; y se ecualiza para el móvil (paso alto a 40 Hz, −4 dB bajo 150 Hz, +2,5 dB a 3 kHz).
- **La mezcla:** el viento del gancho sonaba más que la música tras el golpe, que así parecía una bajada. Con −4 dB en los
  clips del gancho y la música a −15 LUFS, lo que va tras el golpe queda 1,5–2,5 LU por encima. Cuatro versiones (electrónica
  pop, rock indie, electrónica tecnológica y pop latino), entregadas a −14 LUFS para que el usuario elija de oído: medidas,
  no escuchadas.

### 3. La versión final del anuncio (14-nov)

- El usuario eligió la música C (electrónica de anuncio tecnológico) y pasó la página del producto y la animación de su
  marca (4,5 s, sin sonido). La frase del concepto pasa a la escena de la conversación, que es donde se cumple.
- **El cierre:** una hoja con el estilo de la página de la tienda (sus colores, su tipografía, Poppins, y sus etiquetas),
  para que quien pulse encuentre lo mismo que acaba de ver. El precio baja contando hasta el de la oferta, con el valor por
  casco; el botón se pulsa (el dedo sobre la flecha: sobre el texto tapaba la dirección), el carrito marca «1» y una cortina
  del rojo exacto de la marca enlaza con su animación.
- **La música** para en seco en el primer tiempo del compás en que entra la marca y deja una cola de reverberación de unos
  2,5 s (ruido que decae, convolucionado con el último medio segundo).
- Entregado: 34 s, −13,9 LUFS, −1,1 dBTP, ningún silencio; render en 95 s. Medido y mirado fotograma a fotograma, no
  escuchado. Si cambian el precio o la oferta, se cambian en el montaje y se renderiza otra vez.

## Sesión 16 — 21 de diciembre de 2026

Máquina nueva (Xeon a 2,1 GHz con AMX). Mi rama (`claude/serene-dirac-35vd10`) estaba en la sesión 1, igual que `main`; el
trabajo de las sesiones 2 a 15 (`claude/eloquent-newton-4i4ynf`, que contiene todas las demás ramas) se trajo por avance rápido.

### 1. La instalación, probada pieza a pieza

- **Pedido del usuario:** «Quiero que instales las herramientas para crear otro video para el canal de supervivencia».
- **Instalación: 3 min 45 s** (`./instalar.sh` completo; en la sesión 12 fueron 13 min 50 s). Todo `ok` menos los tres
  opcionales (FLUX.2 klein, stable-diffusion.cpp y ACE-Step). Quedan 46 GB libres.
- **La prueba, con el corto 22:** la voz M2 sale en 68 s y dura 77,04 s (los 77,0 anotados); el montaje, 21 escenas y 77,8 s;
  `check`, 0 errores y un aviso de contraste en 33 s, y `revisar_mezcla.py`, 0 avisos (con imágenes y música provisionales,
  ya borradas); FLUX.3 a 720 × 1280, 209 s con la carga y compartiendo la CPU; MusicGen, 5 s de audio en 17 s; un render de 5,6 s, en 24 s, y su
  entrega a −14,3 LUFS. También la profundidad (4 s), el recorte (16 s), la segunda voz (3 s) y el rastreador.
- **La clave de YouTube ya responde** (`www.googleapis.com/youtube/v3/`): por primera vez desde la sesión 11 se puede medir.
  La API de Wikipedia dio 429 las tres veces que se le preguntó.

### 2. Las candidatas del próximo corto, medidas

`rastreador/youtube.py buscar`, 10 años, una página por búsqueda (16 búsquedas). La mejor cifra de un Short en cada idioma:

| Historia | En español | En inglés | Nota |
| --- | --- | --- | --- |
| **Tsutomu Yamaguchi** (Hiroshima y Nagasaki) | 717.000 (24,6× su canal) | 21,7 M y 11,3 M | solo 25 de los 50 resultados son en español; escenario nuevo |
| Hiroo Onoda (29 años en la selva) | 173.000 (11,7×) | 59,9 M | creciendo en español; la selva ya salió tres veces |
| Ewa Wiśnierska (parapente, la nube de tormenta) | 755.000 (12,7×) y 554.000 (462×) | 1,2 M | en español, vídeos de 6–7 s |
| Vesna Vulović (la azafata) | 277.000 (103×) | 159.000 | se parece a Juliane |
| Louis Zamperini (47 días en una balsa) | 265.000 (8,3×) | 39.000 | el mar a la deriva, otra vez |
| Los buzos de Chernóbil | 57.000 (7,3×) | 43.000 | lo más visto de esa búsqueda es de otros temas o clips de la serie |
| Bethany Hamilton (el tiburón) | 16.000 | 49.000, sin contar el tráiler | poca demanda |
| Ada Blackjack (isla Wrangel) | ninguno pasa de 10.000 | 11.000 | sin demanda |

- **Recomendada: Tsutomu Yamaguchi.** Tiene a la vez la demanda en español y el hueco con el inglés, y es una historia conocida
  en todo el mundo, en un escenario que el canal no ha tocado. La segunda, Onoda (su grupo mató a civiles filipinos: habría que
  contarlo). Falta que el usuario lo confirme y contrastar los datos en dos fuentes.

### 3. El corto 23: «Dos bombas atómicas» (Tsutomu Yamaguchi)

- **Pedido del usuario:** «Sí, haz el corto de Tsutomu Yamaguchi». 83,9 s, 30 escenas, voz M2, 32 frases.
- **Datos.** La API de Wikipedia volvió a dar 429: búsquedas y siete páginas leídas (History, Mental Floss, Biography, RNZ con
  ABC, Tokyo Weekender, All That's Interesting y LADbible), más el Bulletin of the Atomic Scientists y un documento del
  National Security Archive para los 140.000 muertos. Lo que cambia de una a otra está en su `PUBLICACION.md`. Dos cuidados: lo que
  él vio caer en paracaídas eran los instrumentos de medida, no la bomba (la voz dice «algo»), y que la primera bomba «salvó» a su
  familia es la conclusión de la historia (las fuentes: «podrían haber muerto»).
- **El secreto:** qué salvó a su esposa y a su bebé, tachado en el segundo 4 y leído al 86 % (LA PRIMERA BOMBA: habían salido a
  buscar pomada para sus quemaduras). El final, «que nunca haya una tercera», empalma con el principio, «sobrevivió a dos».
- **Escenas propias:** `luz.html` y `tres_km.html` (la pantalla entera en blanco con las palabras en negro, LUZ BLANCA y, tres
  días después, LA MISMA LUZ BLANCA, que se queman; el blanco se encoge hasta la explosión, y la onda cruza los 3 km dibujados
  a escala; la segunda vez, debajo de la primera, con las dos distancias alineadas), `mapa.html` con `mapa.py` (de Hiroshima a «Su
  casa», que con la palabra es NAGASAKI) y `reconocido.html` (la ficha de 2009, con dos sellos SOBREVIVIÓ).
- **El avión, dibujado** (`avion.html`): FLUX no conoce el B-29 (salió un bimotor moderno y, pidiéndolo diminuto, un destello
  irreconocible). Va en SVG a escala de sus planos (43 m de ala, 30 de largo), sobre el cielo de la plancha. Los dos paracaídas que
  él contó son una capa sacada de esa misma imagen (`recortes.py cielo`), con las cuerdas redibujadas: caen y se mecen.
- **Planos cercanos, nuevos** (`recortes.py`): cada uno se recorta de su plancha de 720 × 1280 y se amplía con EDSR una o dos veces.
  Acercar la cámara sobre la imagen ya ampliada los dejaba blandos.
- **Sonido:** cuatro efectos (el avión que él oye, 3008; la onda de cada bomba, 1023; y la ventana que revienta, 2681 desde el
  segundo 11,77). La luz llega sin ruido y el trueno 0,4 s después de la frase, en una pausa de un segundo: a 3 km fue así.
  Música a −20 LU de la voz (`pieza_1`: el 11 % bajo 150 Hz; la 2, el 1 %, pero crecía 14 dB y saltaba al repetirse).

**Lo que encontró la revisión:**

- **`revisar_mezcla.py` medía mal tras una pausa larga.** En una ventana de silencio total ffmpeg escribe `nan`, el script se la
  saltaba y la voz quedaba desplazada frente a los efectos (aquí, 2 s al final). Con pausas de 1 s se notó: decía que había voz
  en plena pausa. Corregido: cuenta como −120. Solo pasa con pausas largas: en la voz del corto 22 no se
  perdía ninguna ventana; en esta, 22.
- **`audio/efectos.py` se presentaba como un navegador** y con el nombre del proyecto: ahora, `descarga-efectos/1.0` (la web
  responde igual).
- **FLUX y EDSR a la vez:** la segunda pasada de EDSR sobre 1014 × 1802 px acabó con la memoria y el sistema cerró el servidor de
  imágenes a mitad del lote (se perdió una imagen a medias). `recortes.py` hace la segunda pasada solo si hace falta, y va con
  el servidor apagado.
- **Tilde en la portada:** con el interlineado de `gancho.html` (0,84), la tilde de ATÓMICAS se montaba en la B y la O de
  BOMBAS. Parámetro nuevo `interlinea` (0,98 aquí), y también `y` en `gancho.html` y `tam` en los textos de `foto.html`.
- **Palabras repetidas en las plantillas:** `montar.py` avisa de las repetidas del montaje, no de las de `w()` dentro de una
  plantilla. En `tres_km.html`, `w("tres")` cogía «Con tres días»: un tiempo negativo desplaza toda la línea de tiempo de GSAP y
  la escena entera salía a destiempo.
- **Textos:** dos rótulos no daban tiempo a leerse («muertos antes de acabar el año», 1,1 s, y «En un túnel», 0,8 s; los señaló el
  `check`), el 3 km de Hiroshima pisaba NAGASAKI y el subtítulo blanco caía sobre la venda blanca (el plano del jefe, más abajo).
- **Cuatro imágenes rehechas:** un hombre con tres brazos en la oficina, un avión moderno, tres cúpulas iguales en las ruinas y la
  camisa del campo, rota y con la piel roja debajo: heridas, que este canal no enseña.

**Render y entrega:** 237 s de render (83,9 s, 30 fps) y 34 s de entrega. En el MP4: 1080 × 1920, −14,4 LUFS, pico −1,6 dBTP, ningún
silencio y el último fotograma igual al primero (2,2 de diferencia media sobre 255, el grano). `check`, 0 errores;
`revisar_mezcla.py`, 0 avisos de 4; la voz, transcrita a ciegas sobre el MP4 (con música y efectos), se
entiende en las 32 frases: coincide el 99 % de las letras. Veintiuna imágenes de FLUX.3 (las 16
que se usan y 5 descartadas), de 122 a 197 s cada una; los repuestos se intercalan en el lote. El corto entero, 1 h 23 min desde que
se pidió. Medido y mirado en hojas de fotogramas; escuchado, no: eso le toca al usuario.

### 4. Línea nueva en supervivencia: los que se arriesgaron, y los que no volvieron (22-dic)

- **Pedido del usuario:** «he notado que los vídeos por ejemplo en donde se ve que la gente arriesgo su vida sin sentido son los
  que generan más interacción, creo que podríamos hacer unos así y también otros no solo donde el protagonista sobrevivio sino donde
  lamentablemente no lo hizo, por ejemplo alguien escalando una montaña o algo así». El estilo, el mismo.
- **Medido antes de hacer nada, y se confirma:** 17 búsquedas en YouTube; comentarios por cada 1.000 vistas (mediana de los Shorts
  con más de 20.000): 0,59 en los de riesgo o muerte frente a 0,32 en los de supervivencia, y solo en español, 0,57 frente a 0,26. Los
  me gusta bajan (21,9 frente a 37,7). La tabla por historias y las reglas de la línea, en `canales/supervivencia/CANAL.md`.
- **Decidido:** la primera, el hueco (**George Mallory**: 2,79 M en un Short en inglés; en español, uno solo, de 1.000 vistas); la
  segunda, la demanda probada (**Chris McCandless**: 1,43 M en español y 14 de 24 Shorts por encima de 3 veces su canal).

### 5. El corto 24: «Lo que faltaba en su bolsillo» (George Mallory)

- 82 s, 27 escenas, voz M2, 33 frases. Once páginas de fuentes para los datos (PBS NOVA y el American Alpine Club, los de la
  expedición de 1999); lo que cambia de una a otra, en su `PUBLICACION.md`.
- **El secreto:** qué faltaba entre sus cosas, tachado en el segundo 4 y leído al 83 % (LA FOTO DE RUTH). El cierre, «¿Valió la
  pena?», empalma con «Lo encontraron en el Everest…». Ni el cuerpo ni su cara: la cuerda, los objetos y la ladera.
- **El Everest, en 3D y con su relieve real** (`video/relieve/`, nuevo): cuatro vuelos dibujados aquí, en la CPU, sobre los datos de
  altura de Copernicus (30 m), con la cumbre, el campamento, la ruta y el sitio del hallazgo en sus coordenadas. FLUX no sabe
  dibujar el Everest y las vistas de satélite no se pueden usar. Es un trazador de rayos en C (`relieve.c`): relieve, sombras del sol, nieve en lo
  tendido y roca en lo empinado, estratos, niebla y penacho; `volar.py` lee los fotogramas clave de un JSON y devuelve el vídeo y dónde
  cae cada rótulo en cada fotograma.
- **Vídeo dentro de una escena** (el kit no podía): `montar.py` copia el clip al proyecto y HyperFrames lo sincroniza; los rótulos lo
  siguen con las posiciones que da `volar.py` (`escenas/everest.html`). También nuevo: `/*INCLUYE:x.js*/` en las plantillas, y la ventisca de
  `comun/ventisca.js` (nieve en primer plano, igual en cada render).
- **Planos cercanos, ahora de serie** (`imagen/cercas.py`): un bloque «cercas» en `recursos/imagenes.json` y la etapa `imagenes` los saca
  sola: él alejándose de su familia, la foto de Ruth y la foto en la nieve, por encima del subtítulo. A mano (`recortes.py`), las
  gafas, que FLUX puso al pie de la plancha (la manta se alarga por abajo para subirlas), y un tercer brazo que sujetaba un piolet.
- **Sonido:** tres efectos con su golpe en pantalla (el alud, la ráfaga que cierra las nubes y el disparo de la cámara). Música, 17 LU
  bajo la voz (20 cuando desaparecen y en la revelación); los efectos, 13 LU por debajo, 0 avisos y ningún hueco.

**Lo que encontró la revisión:**

- **La familia tenía cuatro niños** (eran tres): FLUX no cuenta con «one woman and three small children»; sí con el total y
  uno a uno («exactly four people standing in one horizontal row: one tall woman, two little girls and one very small boy»).
- **La cuerda era un nudo de seis puntas**, no una cuerda rota: otra semilla y otra descripción («its torn end unravelled into three
  short frayed strands»).
- **Dos textos no daban tiempo a leerse** (los señaló el `check`): la cita del New York Times, 0,7 s, y la pregunta final, 1,5 s. Ahora la
  cita abre la escena y la pregunta aguanta 2 s.
- **El rótulo «Mallory e Irvine» se salía** por la derecha y la ruta hasta la cima era un hilo de 2 px: sitio nuevo y 13 px.
- **Dos efectos por encima de la voz y silencios en las pausas:** volúmenes más bajos y la música, sin callarse del todo.
- **Las pruebas mías frenaban a FLUX:** cada comando va en su grupo de planificación y `nice` no sirve entre grupos; los vuelos, con
  `echo 19 > /proc/self/autogroup`, usan solo lo que sobra.

**Render y entrega:** 6 min 30 s de render (con la voz y la música del corto 25 a la vez) y 32 s de entrega (`BUCLE=1 GRAVES=-20 PICO=-2 …
-14 copiar`: sin `PICO=-2`, el AAC acababa en −0,9 dBTP). En el MP4: 82,05 s, −14,5 LUFS, pico −1,7 dBTP, ningún silencio y el último
fotograma igual que el primero, salvo el texto. Transcrita a ciegas la mezcla final: parecido medio de 0,99 con el guion, y reconoce
hasta «George Mallory». Entregado: `salidas/supervivencia/cortos/24-mallory/entrega/mallory.mp4` (74 MB). Tiempos: 17 planchas en 71 min y los
cuatro vuelos (627 fotogramas), unos 55 min de CPU: 14 con los cuatro núcleos libres.

### 6. El corto 25: «113 días solo en Alaska» (Chris McCandless)

- 81 s, 30 escenas, voz M2, 25 frases. El de demanda probada de la línea nueva («Hacia rutas salvajes»). Los datos, contrastados
  en ocho páginas; lo que cambia de una a otra, en su `PUBLICACION.md`.
- **El secreto:** lo que no llevaba, tachado en el segundo 4 y leído casi al final (UN MAPA). El cierre, «¿Valiente o imprudente?», es la
  pregunta que la gente ya discute en los comentarios. Nada de su cuerpo: el autobús, la nota, el libro y el río.
- **El mapa es el de verdad** (`mapa.py` y `escenas/mapa.html`): el relieve, de Copernicus; el río Teklanika, la senda Stampede, el autobús y el
  cable, de OpenStreetMap (una sola consulta, guardada en `recursos/osm.json`). Dos hojas: la de noche, para la ida y la vuelta, y una
  topográfica impresa, con sus dobleces, que se despliega en 3D cuando la voz cuenta que el cable estaba a menos de dos kilómetros. Medido
  en el mapa: 1,28 km en línea recta y 1,40 por el río.
- **La nota y la frase del libro se escriben a mano** encima del papel (`escenas/papel.html`, fuente Caveat, OFL), palabra a palabra con la voz:
  las planchas se piden con el papel en blanco, porque FLUX no sabe escribir.
- **El relieve por encima de los 50° de latitud** (`video/relieve/terreno.py`): las hojas de Copernicus tienen allí menos columnas.
- **La voz, transcrita a ciegas antes de seguir:** «Caza. Lee.» se oía «casa» y «ley»: ahora es «Come lo que caza, lee y escribe un
  diario». Y «a menos de dos kilómetros» podía entenderse desde donde lo encontraron: se añadió «Se dio la vuelta aquí. Río abajo…».
- **Música:** de las dos piezas de MusicGen, una era casi una sola nota (un fa, el 88 % de la energía) y la otra, un piano en re menor con 17 dB
  entre sus acordes y sus colas. `audio/lecho.py` tiene ahora `--umbral` (y `musica.json`, «umbral»): con 4:1 desde −38 dBFS se quedan en 5
  y no deja huecos. La vuelta del lecho cae a compás: seis acordes de 3,74 s.
- **Sonido:** cuatro efectos, cada uno con su golpe en pantalla: el dinero que arde, el río crecido, el mapa que se abre (en la pausa) y el
  helicóptero. Medidos: la música, 17,5 LU bajo la voz; los efectos, 12; ninguno de los cuatro por encima de su límite y sin huecos.
- **Imágenes:** 18 planchas de FLUX.3 y siete planos cercanos sacados de ellas (bloque «cercas»), para que casi nada dure más de 4 s. Tres se
  repitieron: el saco de arroz seguía lleno cuando «la comida se acaba» (ahora, un cuenco casi vacío), el del equipaje quedaba bajo el
  subtítulo y el libro salía en diagonal. `recortes.py` retoca otras tres (la mesa del equipaje, los cazadores y el helicóptero).
- **Entrega con un solo comando** (`canales/entregar-corto.sh`, nuevo): render, sonido, comprobación del archivo (`video/revisar_entrega.py`) y
  transcripción a ciegas de lo que se oye en el MP4 (`voz/oir.py`). Los tres ajustes del sonido van dentro: en el 24 se olvidaron dos.

**Lo que encontró la revisión:** lo importante de cinco planchas caía justo detrás del subtítulo (el autobús en la inmensidad, los granos del cuenco, el arroz del equipaje, las
cabezas de los cazadores y el autobús colgado del helicóptero): se subió el encuadre o se estiró la imagen por abajo. Tres rótulos duraban menos de lo que se
tarda en leerlos (`line_unread` del `check`, y el público tiene de 50 a 60 años): el del arroz entra antes, la cámara del mapa espera medio segundo y
«Deshielo y lluvia» llega antes que la crecida. Un cazador llevaba un cañón de más y el helicóptero, una pieza inventada en la cola: borrados. La frase
del libro no cabía en una página fotografiada en diagonal: otra plancha, desde arriba. Y un subtítulo ya dicho se quedaba encima del último plano: ahora
el kit (`montar.py`) lo quita donde empieza un tramo sin subtítulos.

**Render y entrega:** render en 3 min 56 s y todo lo demás en uno más (`entregar-corto.sh`). MP4 de 1080 × 1920, h264, 30 fps, 2.437 fotogramas, 81,24 s y 77 MB;
−14,6 LUFS, LRA 2,0, pico −1,7 dBTP, sin silencios; el bucle, 19,3 de 255 de media y 3 de mediana (solo cambia el texto). La voz del MP4, transcrita a
ciegas: 39 frases, parecido medio 0,99 y una sola por debajo de 0,93 («Él dice que no» se oye «Él dice no»). Mirados los 40 fotogramas de la hoja, ocho a
tamaño mayor y el antes y el después de cada uno de los 29 cortes: bien. Entregado al usuario el 22-dic.

### 7. Dos más para la línea nueva: la elección, medida

- **Pedido del usuario:** «Buen trabajo Haz dos videos más para el de supervivencia». Uno de los que no vuelven y otro de los que se arriesgan sin
  necesidad y vuelven, para comparar los dos finales con la misma receta.
- **Medido** (YouTube, Shorts de los últimos diez años; comentarios por cada 1.000 vistas, mediana de los que pasan de 20.000):

| Historia | En español | En inglés | Decisión |
| --- | --- | --- | --- |
| John Jones, la cueva Nutty Putty | 5 Shorts, los 5 por encima de 20.000; hasta 1,40 M; 0,77 | 46 Shorts, hasta 35,0 M; 0,59; 10 de 11 pasan de 3 veces su canal | **corto 26** (no vuelve) |
| Philippe Petit, las Torres Gemelas | 25 Shorts, 9 por encima de 20.000; hasta 726.000 (42 veces su canal); 0,27 | 47 Shorts, hasta 19,6 M; 0,43; 9 de 12 pasan de 3 veces | **corto 27** (vuelve) |
| Alex Honnold, El Capitán sin cuerda | 32 Shorts, 17 por encima de 20.000; hasta 15,85 M; 0,76 | — | la siguiente: es la más fuerte, pero otra escalada tan pegada a Mallory |
| Evel Knievel, el Caesars Palace | 10 Shorts, 2 por encima de 20.000; 0,46 | — | floja en español |
| El globo de Andrée, Percy Fawcett, Joshua Slocum | menos de 7.000 vistas el mejor | — | descartadas |

### 8. El corto 26: «27 horas cabeza abajo» (John Jones, cueva Nutty Putty, 2009)

- 86 s, 30 escenas, voz M2, 32 frases. Datos contrastados en una docena de páginas (Salt Lake Tribune, KSL, Deseret News, AP); lo que cambia de una a
  otra, en su `PUBLICACION.md`.
- **El secreto:** «Solo falló una pieza», tachada en el segundo 7 y leída al 78 % (EL ANCLAJE DEL TECHO). El cierre, «¿Tú entrarías?», baja por la cueva
  ya sellada hasta el encuadre del primer fotograma.
- **La cueva, en 3D y a escala** (`video/maqueta/`, nuevo): un trazador de rayos en C que corta la montaña como una casa de muñecas y enseña los túneles, la
  profundidad (38 m), el hueco (25 × 46 cm) y a las personas del tamaño que tienen. Ni FLUX ni un mapa podían contarlo: dónde está, por qué no puede darse
  la vuelta y qué se rompe. Nueve planos, 35 s. El recorrido es un esquema, y así se dice en pantalla y en la descripción.
- **El tamaño del hueco se compara con algo que todos han tenido en la mano:** dos hojas de papel, que se cierran sobre él (`escenas/hojas.html`).
- **Nada de su cuerpo ni de la agonía:** en la maqueta, una lámpara que se apaga; después, los rescatistas sentados, la familia y la losa con flores. Acaba
  con su hijo, que nació en junio y se llama John, como él.
- **Los tres golpes suenan en silencio** (`voz/pausas.py`, nuevo): alarga una pausa de la voz ya generada sin volver a generarla ni a alinearla (comprobado:
  las 32 frases, idénticas muestra a muestra). El atasco, el anclaje que salta y dos latidos.
- **Sonido:** seis golpes y ninguno de relleno (el atasco, la roca que cede y el anclaje que salta, dos latidos y la losa). Música, 17 LU bajo la voz (21 y 24 en
  el anclaje y los latidos); los efectos, 0 avisos y ningún hueco.

**Lo que encontró la revisión:** los planos lejanos de la cueva se leían en la prueba suelta y no en el vídeo: los degradados de la plantilla los dejaban en 30 de 255 de brillo
medio y el túnel se confundía con la roca. «Revelado», un ajuste nuevo de la maqueta, aclara solo la luminancia (con una curva por canal, el naranja se iba al amarillo). El
bucle se quedaba a 36 px: la cámara llegaba al primer encuadre en 2,40 s y la escena acaba en 2,33; ahora empalma, y `video/revisar_entrega.py` mide ese desplazamiento. Tres planchas de 17 salieron
partidas en dos escenas o con un corte recto: el prompt pedía «solo suelo en el tercio de abajo»; con una composición natural salen enteras. El «6» de los rescatistas no aparecía (una palabra
repetida daba un tiempo negativo y GSAP corría la escena entera): `ayuda.js` lo avisa. Y seis de los siete primeros efectos sonaban por encima de lo permitido junto a una palabra: pausas más largas.

**Render y entrega:** 7 min 40 s de render (con las imágenes y las torres del 27 a la vez) y 2 min 40 s de entrega. MP4 de 1080 × 1920, h264, 30 fps, 2.582 fotogramas,
86,08 s y 117 MB (la roca, con tanta textura, pesa más); −14,6 LUFS, LRA 2,2, pico −1,0 dBTP (dos picos de la voz; el resto, por debajo de −1,7), sin silencios; el bucle, 5 de mediana y el
encuadre idéntico. Transcrito a ciegas: 34 frases, parecido medio 0,99 (la peor, 0,90, solo por cómo se escribe «John Jones»). Mirados los 40 fotogramas de la hoja y el antes y el después de los
29 cortes. Entregado el 22-dic. Tiempos: 17 planchas en 59 min, dos repetidas en 9 más, y los nueve planos de la cueva (1.104 fotogramas), a 1 s por
fotograma con la CPU libre.

### 9. El corto 27: «410 metros, sin red» (Philippe Petit, 1974)

- 85 s, 35 escenas, voz M2, 39 frases. Datos de once páginas (History, PBS, Biography, Time, el museo del 11-S…); lo que cambia, en su `PUBLICACION.md`.
- **El secreto:** por qué lo hizo. «Habló de tres naranjas» en el segundo 6, y se resuelve al 83 % con su propia frase. La pregunta final, «¿Arte? ¿O locura?», vuelve
  a su espalda, en el cable, donde empieza.
- **Las torres, en 3D y a escala** (`video/maqueta/torres.c`, con el mismo motor que la cueva): 63 m de lado, la azotea a 411 m, 42 m entre esquinas, la fachada
  de columnas estrechas y el sur de Manhattan en esquema. Trece planos: el vacío desde su espalda, la flecha que cruza con el hilo, el amanecer con la regla de 410 m, los ocho cruces y
  las poses. En los planos lejanos la figura va agrandada (si no, medía 4 px).
- **El hilo del vídeo es una línea:** la del lápiz que une las dos torres en la revista de 1968, el hilo de la flecha, el cable naranja y, cuando las torres ya no están, la
  que queda en el aire entre dos haces de luz. Del 11 de septiembre no se dice nada más.
- **La revista, a su tamaño:** la plancha salió de frente, en blanco y con el pliegue en medio, como un periódico desplegado; el dibujo de las torres (`escenas/pagina.html`) la
  llena entera y se traza a tinta mientras la voz lo cuenta. Al final, la línea del lápiz se vuelve cable y él la cruza.
- **Las planchas del funámbulo, retocadas** (`recortes.py`): a FLUX casi nunca le sale un hombre sobre un cable (falló en cinco de seis). En Notre-Dame y Sídney puso dos, uno flotando; en el parque lo dejó de pie en una
  barra y de cara; en la catedral, agarrado a una cuerda y con los pies en el aire; y en su propio pie, el cable pasaba por encima del zapato. El resto de cada imagen era muy bueno, así que se borró solo
  eso (con el cielo, los árboles o el vitral de al lado) y se le puso el cable naranja bajo los pies y la vara en las manos: 1 s por plancha, en vez de otros 4 min de FLUX sin garantía.
- **El pie sobre el cable:** la primera versión, de lado, no daba vértigo. La buena es lo que ve él: su zapato, el cable que sale por debajo y los taxis a 400 m.
- **Los flashes de los periodistas** nacen en su cámara (`fogonazos`, nuevo en `cortos/comun/foto.html`): los `destellos` que había son de relámpago y blanqueaban toda la pantalla.
- **Sonido:** cinco golpes (el vacío, una cámara, la flecha que sale, la flecha que se clava y las esposas), 0 avisos; música, 17 LU bajo la voz.

**Lo que encontró la revisión:** los subtítulos desaparecían desde la escena 31. El kit los ponía en la capa 30 y cada escena en la suya: este es el primer corto con más de 30 y la foto
los tapaba; ni el `check` ni los avisos lo decían (ahora van siempre por encima de la última). Los planos de noche de las torres salían a 40 de 255 de brillo medio, como los de la cueva: «revelado» también
(y `video/revisar_entrega.py` dice ya qué tramos quedan muy oscuros). Tres planos de la maqueta duraban menos que su escena y habrían acabado en negro: `montar.py` lo avisa. Seis planchas tenían lo importante
detrás del subtítulo (las esposas, los niños, los pies): plano cercano o la plancha entera más arriba. Y dos rótulos se quedaban menos de un segundo: entran con la palabra anterior.

**Render y entrega:** 5 min 16 s de render y 1 min 16 s de entrega, con la CPU libre. MP4 de 1080 × 1920, h264, 30 fps, 2.547 fotogramas, 84,91 s y 78 MB; −14,6 LUFS, LRA 2,6, pico
−1,5 dBTP, sin avisos; el bucle vuelve al mismo encuadre (2 de 255 de mediana, y lo que cambia es el rótulo). Transcritas a ciegas, las 39 frases, con un parecido medio de 1,00. Mirados los 34 cortes,
fotograma de antes y de después. Los tres tramos oscuros que marca la comprobación son a propósito: las naranjas sobre negro y el montacargas, que se lee bien. Tiempos: 19 planchas de FLUX.3, de 3 min 9 s a 22 min 53 s
cada una (mediana, 3 min 55 s; las más lentas, con los planos de las torres a la vez); EDSR, 11 s por plancha; los 13 planos de las torres (985 cuadros), 48 min con la CPU que sobraba.

### 10. Otros dos para la línea nueva: Alex Honnold y John Allen Chau

- **Pedido del usuario:** «Exelente trabajo vamos con otros 2». Las dos historias con más comentarios en español que quedaban de lo ya medido (0,76 y 0,66 por
  cada 1.000 vistas), y otra vez un final de cada: el que vuelve y el que no.
- **Lo nuevo:** los lugares, de verdad. `video/maqueta/paisaje.c` dibuja un sitio real en 3D con el mismo trazador de rayos: su relieve, su color visto desde un
  satélite y, encima, lo que esos datos no traen (la piel de la roca, el bosque árbol a árbol, el mar y las nubes). Todo con datos públicos y sin instalar nada.

### 11. El corto 28: «900 metros, sin cuerda» (Alex Honnold, El Capitán, 2017)

- 81 s, 32 escenas, voz M2. Datos de una docena de páginas (National Geographic, el American Alpine Journal, Nautilus, la Universidad Médica de Carolina del Sur…);
  lo que cambia de una a otra, en su `PUBLICACION.md`.
- **El hilo es el miedo:** «le buscaron el miedo en el cerebro y no apareció» en el segundo 3; en el 17, que sí estaba (una noche se agarró a un clavo y se bajó); y al 76 %,
  quién lo pasaba de verdad: su madre, que empezó a escalar cerca de los 60 y a los 66 subió El Capitán con él, con cuerda. El cierre deja de ser «¿lo harías tú?», que
  invita a imitarlo, y pasa a «Si fuera tu hijo, ¿qué le dirías?», que es la edad del público.
- **El Capitán, con su relieve:** láser del USGS de 2019, a un metro por punto (dominio público), y lo lejano, con los 30 m de Copernicus. Ocho planos: del hombre pegado
  a la roca a la pared entera en tres segundos y sin corte (el gancho y, al revés, el final en bucle), la noche con la lámpara y tres torres Eiffel a escala, el
  altímetro hasta el piso 60, los 500 m bajo sus pies y la ruta que se dibuja con el reloj (5:32 → 9:28).
- **El hombre de la roca es una plancha de FLUX pegada en la pared** (`capitan.py piel`), sin las anillas que le había puesto en la cintura (`recortes.py`): de cerca es una foto, de
  lejos desaparece y lo señala un círculo.
- **La técnica, contada con las manos:** los pasos aprendidos de memoria (mano, pie, mano…) como una coreografía que se enciende con la voz, y el agarre de 3 mm medido al
  lado de unos dedos.
- **Sonido:** cinco golpes (el vacío, la mano en el clavo, su corazón dos veces y el mosquetón que se cierra) y un segundo sin voz ni música antes de «Pasa».

**Lo que encontró la revisión:** al despegarse la cámara, la roca de alrededor del hombre hacía un caleidoscopio durante medio segundo, justo en el gancho: la plancha se
alargaba en espejo. Ahora sigue con la roca del otro lado, sin manchas grandes y con un borde ancho e irregular (`pegada()`, en `capitan.py`), y la cámara de la altura sale de donde solo se ve la plancha. Él llevaba pegado un cerco verdoso de la roca de FLUX y le faltaban
los zapatos: se recorta por el color (piel, camiseta y pelo sobre una roca verdosa) y no a ojo. De noche, la plancha pegada brillaba como un cartel: fuera. Su madre, en «Con
cuerda», quedaba detrás del subtítulo: otro encuadre. Y FLUX le había colgado cordinos y anillas a quien subió sin nada: borrados.

**Render y entrega:** 4 min 9 s de render y 1 min 6 s de entrega, con la CPU libre. MP4 de 1080 × 1920, h264, 30 fps, 2.445 fotogramas, 81,51 s y 117 MB (el grano del granito pesa); −14,6 LUFS, LRA 1,9,
pico −1,5 dBTP, sin avisos. Hubo que repetirlo: `revisar_entrega.py` avisó de que el bucle saltaba 5 px (la última clave de la cámara iba 1 centésima antes del final de la escena; ahora, 18). Transcritas a
ciegas, las 37 frases, con un parecido medio de 0,99. Mirados los 31 cortes, fotograma de antes y de después; ningún tramo a oscuras.

### 12. El corto 29: «Isla prohibida» (John Allen Chau, Sentinel del Norte, 2018)

- 83 s, 36 escenas, voz M2. Datos de una docena de páginas (New York Times, AP, GQ, National Geographic, Survival International…); lo que cambia, en su `PUBLICACION.md`.
- **El secreto es de ellos, no de él:** «¿Qué les habían hecho?», tachado en el segundo 7 y leído al 75 %: en 1880, un oficial británico se llevó a dos ancianos y cuatro
  niños; los ancianos murieron. Sin eso, la isla parece hostil porque sí; con eso, se entiende. Después, su perdón («No se enojen con ellos») y el de su familia. La pregunta,
  «¿Fe, o imprudencia?», la contesta el público.
- **La isla, la de verdad:** el color es una imagen de Sentinel-2 del 30 de marzo de 2024, sin nubes, y la altura, la de Copernicus. Cinco planos: la llegada, los tres intentos
  dibujados sobre el arrecife (un esquema, y así se rotula), el vuelo a ras de los árboles y la zona de 5 millas náuticas a escala, con la isla que se apaga al decir que
  a todos los puede matar una gripe.
- **El mapa acaba en la foto del satélite:** el contorno de Natural Earth no vale de cerca; el de la isla sale de la imagen y, al acercarse, la propia imagen lo sustituye.
- **Los sentineleses viven hoy:** siempre lejos y en silueta, y ni «salvajes» ni «edad de piedra». Tampoco el cuerpo ni el entierro: una playa vacía con unas huellas.
- **La flecha se clava de verdad** (`escenas/flecha.html`): la plancha es solo la mano con la Biblia; la flecha, dibujada con su madera, su cordel y el grano de la foto
  (`recortes.py`), llega volando en la pausa que deja la voz, se clava con el golpe y se queda vibrando. A FLUX no le salía: dos Biblias y cuatro manos.
- **Su letra, sin inventarla:** el diario, la carta y el libro del oficial se escriben palabra a palabra sobre papel en blanco (`cortos/comun/papel.html`, el del corto 25).
- **Sonido:** tres golpes (la flecha que sale, la flecha que se clava en la Biblia y el vapor de 1880).

**Lo que encontró la revisión:** diez planchas de 26 traían cosas que contradicen la historia, y se corrigieron sin repetirlas (`recortes.py`, 1–3 s cada una): un hombre esperando en la orilla
cuando nadó solo, una lancha a motor y dos bolas de radar en un vapor de 1880, ropa de ahora en los niños (quedan en silueta), una barca de más, una punta de remo por el hombro, letras
inventadas. Las siluetas «muy lejos» medían 36 px y no se veían: con su tamaño puesto en el prompt, bien. La ficha del secreto daba un parpadeo en negro cuando debajo seguía la misma imagen:
`fondo_ya`, nuevo en `cortos/comun/ficha.html`. Y el subtítulo escribía «Yon…» delante de los puntos suspensivos (la voz lo lee así para que se oiga «John»): corregido en `subtitulos.py`.

**Render y entrega:** 5 min 28 s de render y 1 min 18 s de entrega, con un plano de El Capitán a la vez. MP4 de 1080 × 1920, h264, 30 fps, 2.501 fotogramas, 83,37 s y 94 MB; −14,5 LUFS, LRA 2,1,
pico −1,6 dBTP, sin avisos; el bucle vuelve al mismo encuadre (2 de 255 de mediana, y lo que cambia es el rótulo). Transcritas a ciegas, las 34 frases, con un parecido medio de 0,99. Mirados los 35 cortes,
fotograma de antes y de después; ningún tramo a oscuras.

**Tiempos de los dos:** 47 planchas de FLUX.3, de 2 min 4 s a 4 min 16 s cada una (mediana, 2 min 32 s); EDSR, de 8 a 21 s por plancha; los cinco planos de la isla (495 cuadros), 36 min; los ocho de El
Capitán (809 cuadros), 56 min (los de lejos, con FLUX a la vez; con la CPU libre, entre 1 y 2 s por cuadro).

### 13. Otros dos para la línea nueva: Timothy Treadwell y Hiroo Onoda (23-dic)

- **Pedido del usuario:** «Buen trabajo, vamos con otros 2». Uno que no vuelve y uno que vuelve, como en las dos parejas anteriores. Medidos otra vez en YouTube (Shorts de los
  últimos diez años, en español, comentarios por 1.000 vistas, mediana): Treadwell, 0,85 (19 Shorts de más de 10.000 vistas, los mejores de 1,99 M y 1,50 M; el
  0,43 de la primera medida se quedó corto) y Onoda, 0,46, con 59,9 M en inglés y canales de 47 a 470 suscriptores que en noviembre y diciembre sacaron de 10.000 a 24.000 vistas.
- **Las siguientes, ya medidas:** Louis Slotin y el «núcleo del demonio» (40 Shorts en español, 19,9 M el mejor, y 1,37 M en 18 días en un canal de 2.440 suscriptores) y
  Anatoli Bugorski, el físico que metió la cabeza en un acelerador (9,2 M en 68 días). Dan muchas vistas y pocos comentarios (0,24 y 0,15). Con hueco: Dave Shaw, el buzo de
  Bushman's Hole (2 Shorts en español; 79.000 vistas en 12 días en un canal de 113 suscriptores; en inglés, 5,6 M).

### 14. El corto 30: «13 veranos entre osos» (Timothy Treadwell, Katmai, 2003)

- 87 s, 40 escenas, voz M2. Datos del informe del Servicio de Parques, Los Angeles Times, AP y una decena de páginas más; lo que cambia de una a otra, en su `PUBLICACION.md`.
- **El hilo es «ella»:** ya estaba a salvo y volvió por ella (segundo 6, tachado en la ficha). La pista, justa, a los 18 (les pone nombre a los osos: uno se llama Downey), y la
  respuesta al 67 %: Downey no es una mujer, es una osa. La pregunta final, «¿Los salvó, o los condenó?», vale para los osos y para ellos dos.
- **El lugar, de verdad:** la costa de Katmai y el lago de Kaflia, con el color de Sentinel-2 (16 de octubre de 2024, el mismo mes) y el relieve de Copernicus (`kaflia.py`). La cámara
  baja desde los volcanes hasta la carpa, justo donde se cruzan cinco senderos abiertos entre los alisos (un esquema, y así se rotula).
- **De la muerte, nada:** ni el ataque ni el sonido. Lo que vio la cámara, que fue nada (la tapa puesta y el contador hasta 6:21), y dos pares de botas en la puerta. La cinta real nunca se
  publicó y aquí ni se oye ni se recrea.
- **Quien muere con él tiene nombre, edad y miedo:** Amie Huguenard, 37 años.
- **Sonido:** tres golpes (el hidroavión que despega, una rama que cruje fuera de la carpa cuando la música ya se calló y el martillo que rompe la cinta).
- **30 planchas, y tres no valían:** «cámara» (salieron dos, una encima de otra), «juntos» (dos hombres; se repitió con él y Amie, que es lo que pasó) y «teléfono» (la antena parecía el cañón
  de un rifle a la espalda de quien iba sin armas: fuera en 1 s, `recortes.py`). Y en «su primer oso» salió casi rapado: el pelo, de la plancha «juntos», con la misma luz.
- **La revisión, ya con ellas:** los nombres, encima de cada oso; y «pero no en sus garras», de letra naranja a bloque naranja (sobre el cielo claro no se leía).
- **Pruebas y render:** 0 de 3 efectos por encima de la voz, música a −18 LU, sin huecos y sin errores en el navegador. 6 min 53 s de render y 1 min 21 s de entrega; −14,6 LUFS, pico real −1,4 dBTP y
  la transcripción a ciegas, 0,98 de parecido (falla en los nombres: «Eimi» y «Dauni», escritos como suenan). Lo muy oscuro, de 67,5 a 69,5 s, es la pantalla que vio la cámara.

### 15. El corto 31: «29 años en guerra» (Hiroo Onoda, Lubang, 1945–1974)

- 88 s, 41 escenas, voz M2. Datos de sus memorias citadas, los Archivos Nacionales de EE. UU., Time, SBS y una decena de páginas más; lo que cambia, en su `PUBLICACION.md`.
- **El hilo es un vendedor de libros:** ni aviones, ni patrullas, ni su hermano lo sacaron de la selva; lo sacó un librero. Quién era se tacha en el segundo 11 y se lee al 75 %: su antiguo jefe. La
  promesa de 1944 («volveremos por ti») y la de 1974 son el mismo plano, una mano en el hombro: se entiende sin explicarlo.
- **No es un héroe limpio:** «En Japón lo reciben como a un héroe. En la isla, no», y lo que su grupo hizo a unos treinta vecinos va justo antes de la pregunta.
- **La isla, la de verdad** (`lubang.py`): Sentinel-2 del 26 de febrero de 2024, sin una nube, y el relieve de Copernicus. El desembarco y los cuatro puntos que suben a la montaña son un esquema.
- **Dibujado:** la voz del hermano que sale del altavoz y se quiebra (`voz.html`), los cuatro que se van borrando hasta que queda él (`cuatro.html`) y la libreta de Suzuki con sus tres cosas
  («a Onoda, un panda y al hombre de las nieves», `lista.html`).
- **Sonido:** cuatro golpes (el altavoz que se acopla, el cerrojo del fusil y el cartucho que cae en la pausa, y la multitud de Japón, que se corta en seco con «En la isla, no»).
- **Tres silencios nuevos en la voz**, sin volver a generarla (`voz/pausas.py`, que ahora también alarga una pausa de dentro de una frase): 0,3 s antes de «Es una osa» y de «Ahora vende libros», las
  dos respuestas, y 0,5 s entre «Onoda descarga el fusil…» y «y llora», para que el cartucho se oiga caer. Con la pausa de antes (0,44 s) solo cabía a un volumen que no se oye.
- **29 planchas:** tres repetidas (la foto de la familia la sostenía un puño deforme: ahora está caída entre las hojas, con los sobres; junto al altavoz había otro hombre, y la cabeza del hermano
  caía bajo el subtítulo; y en la fogata, Onoda salió con sombrero de ala y fusil de asalto, que en Colombia es un guerrillero) y cinco retocadas (`recortes.py`): el fusil que flotaba junto al
  fuego y el que le sobraba en la mano izquierda, fuera; las banderas de delante, en sombra; los cuatro del monte, que salen de una sola plancha con uno menos cada vez; y los sombreros (más abajo).
- **La revisión, ya con ellas:** el mapa acababa en un «foco» gris (el mar del satélite no era el del mapa: ahora es transparente) y con las islas vecinas dibujadas a lo bruto (de cerca se
  desvanecen); la ficha de la respuesta tapaba las manos y la gorra del librero (`sube`, `fondo_zoom`, `fondo_origen` y `fondo_luz` en `comun/ficha.html`); y el guante de 1944 y la mano de 1974,
  encuadrados en el mismo punto (`cercas`), para que el corte los junte.
- **Lo que dice la voz se cuenta en la pantalla.** «Unos treinta vecinos» iba sobre cientos de sombreros de campesino: ahora son treinta (los de delante; los demás, arrozal hecho con el de al lado,
  `sombreros()` en `recortes.py`), que con unas muertes reales no se exagera. Y en «con tres soldados» se veían dos: el tercero acababa detrás del rótulo de Onoda. `maqueta.py --mueve` recalcula dónde cae cada punto sin volver a dibujar el plano
  (un segundo en vez de diez minutos).
- **Pruebas y render:** 0 de 4 efectos por encima de la voz, música a −17,5 LU, sin huecos y un solo aviso de contraste, falso (una línea a medio aparecer). 4 min 45 s de render con la CPU libre y
  1 min 28 s de entrega; −14,5 LUFS, pico real −1,8 dBTP y la transcripción a ciegas, 0,99 de parecido. La primera entrega dio **+0,4 dBTP**: no era la mezcla (loudnorm la dejaba a −2 clavado),
  sino el AAC de ffmpeg a 192 kb/s, que se inventó un pico en el canal izquierdo en la primera palabra. A 320 kb/s (`video/entregar.sh`, ya para todos) no pasa: el error medio baja de −28 a −36 dB
  por 1,3 MB más. El corto 30, entregado antes a 192, se comprobó aparte y no lo tiene.

### 16. Herramientas: `canales/revisar-corto.py`

- Lo que se hacía con guiones sueltos, que se perdían con cada sesión, en un solo comando sobre `montar.py`: las escenas con sus anclas, en qué segundo suena cada palabra, el ancho de los rótulos con
  su fuente (los 76 de los dos cortos, igual que la medida de antes), una hoja de fotogramas con imágenes provisionales (25 s), el `check` en unas líneas, los cortes del MP4 y los límites de la ficha.
- **Una provisional ya no puede acabar en el render:** `montar.py` las quita al volver a montar y `entregar-corto.sh` se para si queda alguna.
- La ficha del 31 tenía un título de 103 letras y la del Tic Tac, de 101 (YouTube admite 100): corregidas.

## Sesión 17 — 23 de diciembre de 2026

Cuatro cortos seguidos para supervivencia, con el mismo arranque: «A este hombre…» (32 a 35). Los cortos 30 (Timothy Treadwell) y 31 (Hiroo Onoda) los hizo
otra sesión a la vez, en su rama: esta trabajó en la suya, a partir de aquella, y al subir los suyos se juntaron aquí las dos.

### 1. El arranque «A este hombre…», medido antes de escribir

- **Pedido del usuario:** «he notado que los vídeos que empiezan como "A este hombre" tienen mejor recepción así que vamos a probar con estos 4».
- **Lo que dice el dataset de TikTok** (español, agosto y septiembre de 2026, orgánicos, de 7 a 31 días: 4.627.241 vídeos; el 3,92 % pasa de 100.000 vistas):
  con «a este hombre» escrito en pantalla solo hay 3, así que **ni lo confirma ni lo desmiente**. Sus parientes sí se pueden medir, y casi todos ganan:

| Empieza con | Vídeos | Pasan de 100.000 | Frente a la media |
| --- | --- | --- | --- |
| «la historia de…» | 290 | 9,3 % | ×2,3 |
| «este niño / este joven…» | 64 | 9,4 % | ×2,3 |
| «un hombre…» | 297 | 7,4 % | ×1,8 |
| «este hombre…» | 33 | 6,1 % | ×1,5 |
| «el hombre que…» | 196 | 5,1 % | ×1,3 |

- **Los temas**, con la misma medida: la Antártida, 12,0 % (×3,1); historias reales, 10,4 % (×2,7); «se operó» y apendicitis, 8,6 % (×2,2); volcanes, 4,8 % (×1,2) y muy compartidos;
  lobos, 3,8 % (×1,0), pero **5,67 veces compartidos por 1.000 vistas, frente a 2,35** del idioma; tiburones (×0,8) y paracaidismo (×0,7), por debajo.
- **Las cuatro elegidas** (de los que vuelven, tres; de los que no, una): el niño de los lobos (demanda: murió en agosto y salió en toda la prensa), el cirujano que se operó a sí mismo
  (demanda), el preso al que salvó su calabozo (hueco: en español, casi 0) y el padre de los globos (hueco, y muy conocido en Brasil). En reserva: William Rankin y Rodney Fox. Descartado,
  Roy Sullivan, el hombre de los siete rayos: se suicidó.
- **La clave de YouTube no estaba en este entorno** (403), así que no se pudo medir la demanda de cada historia allí.

### 2. Lo nuevo en el kit

- **El hombre de los globos, en 3D** (`video/maqueta/globos.c`): mil globos contados, con su hilo cada uno, sobre un mar de nubes con volumen; cinco luces (amanecer, día, gris, noche y ocaso).
- **Un volcán que estalla** (`video/maqueta/paisaje.c`, campos `boca*`, `pluma*`, `flujo`, `brasa`, `tizne` y `cenizal`): la columna de ceniza y la nube que baja pegada al terreno,
  sobre el relieve de verdad.
- **La ampliación, a trozos** (`imagen/ampliar.py`): EDSR por losas de 320 px con 40 de margen da **exactamente la misma imagen** (diferencia máxima, 0) con 340 MB de RAM en vez de 687, y los
  recortes de `cercas.py` ya se pueden hacer con el servidor de imágenes encendido.
- **Un latido que se oye en un móvil** (`audio/latido.py`): los de BigSoundBank son subgrave puro; este se sintetiza y deja solo el 36 % de la energía por debajo de 150 Hz.
- **Lobos de verdad**: los aullidos del 32 son de la fonoteca del Servicio de Parques Nacionales de EE. UU. (Yellowstone; dominio público, citando también a MSU Acoustic Atlas / Jennifer Jerrett).
- **Plantillas comunes** (`cortos/comun/`): el gancho en dos tamaños («A este hombre» en pequeño y el golpe en grande) con `<small>` en la cifra; en `foto.html`, `filtros` (la foto se apaga o pierde el color en una
  palabra), `niebla` (alguien desaparece en ella), el texto que se borra solo y el `color` de un rótulo (negro sobre una luna llena); en `papel.html`, `mezcla: screen` para escribir con tiza.
- **`fondo_fijo` en la ficha del secreto** (`cortos/comun/ficha.html`): cuando la escena de antes es la misma ficha, el fondo sigue donde estaba.
- **El `check`, al final de cada escena** (`canales/revisar-corto.py … check`, con 1/2 y 2/2 por mitades): en sus 9 momentos de serie no vio cuatro rótulos que se salían de la pantalla en los cortos 32 y 35. Los da
  como «info», así que ahora esos también se enseñan, con los píxeles que se salen.
- **FLUX y el 3D, de uno en uno.** A la vez, cada plancha pasó de 110 a 220–260 s. Con el servidor de imágenes en pausa (`kill -STOP` a su proceso y `kill -CONT` al acabar; el lote espera hasta una hora), lo que
  quedaba del volcán se calculó en 10 min y FLUX siguió por donde iba.

### 3. El corto 33: «Lo operaron en la Antártida» (Leonid Rógozov, 1961)

- 88 s, 36 escenas, voz M2. Datos de la BBC (con lo que cuenta su hijo), Wikipedia, All That's Interesting y BioBioChile; lo que cambia de una a otra, en su `PUBLICACION.md`.
- **El gancho, en dos tiempos:** unas manos de cirujano y, al alejarse, el paciente al que pertenecen. «El cirujano… era él mismo», en el segundo 3.
- **El hilo es una traición:** «lo traicionó lo que debía ayudarlo», tachado en el 5 y contestado al 58 %: el espejo. La pantalla entera se da la vuelta como un espejo, que es lo que le pasaba a él, y
  sigue al tacto. La pregunta del cierre pone al público en el sitio del compañero: «Y tú… ¿habrías sostenido el espejo?».
- **Ni sangre ni herida:** lo de dentro va en una lámina de medicina dibujada a línea (`escenas/cuerpo.html`), con el apéndice que late (`audio/latido.py`) y el corte equivocado.
- **El dato que engancha en Chile y en Colombia:** en Villa Las Estrellas, el pueblo chileno de la Antártida, a los que van a vivir una temporada larga se les pide no tener apéndice.
- **Lo que encontró la revisión:** cuatro planchas de 18 repetidas: un tractor de ahora en 1961, la mano en la espalda cuando duele el apéndice, una jeringa clavada en la lámpara y, en lo que él ve desde la
  camilla, su propia cara al pie. Y retocadas (`recortes.py`): FLUX lo puso moreno y era muy blanco, y le salieron puntos de LED a la lámpara.
- **Render y entrega:** 5 min de render y 5 min 9 s de entrega y revisión, con FLUX a la vez. MP4 de 1080 × 1920, h264, 30 fps, 2.642 fotogramas, 88,08 s y 54 MB; −14,5 LUFS, LRA 2,1, pico −1,6 dBTP, sin
  avisos; el bucle vuelve al mismo encuadre (2 de 255 de mediana). Transcritas a ciegas, las 39 frases, con un parecido medio de 0,99. La música se apaga en el último medio segundo (el lecho mide lo mismo que el
  corto; el del 32 ya va 2 s más largo): casi no se oye, pero si se vuelve a renderizar, alargarlo.

### 4. El corto 35: «Mil globos» (Adelir de Carli, 2008)

- 85 s, 31 escenas, voz M2. Datos de Tribuna do Paraná, Correio Braziliense, Diário do Nordeste, CBS News, The Irish Times y Wikipedia en portugués y en inglés; lo que cambia, en su `PUBLICACION.md`.
- **De los que se arriesgaron y no volvieron**, con el arranque nuevo: «Se lo llevaron mil globos. Era un cura. Y no volvió», en 4 segundos. **El hilo es lo último que pidió**, tachado en el 5 y leído al
  68 %, tras medio segundo de silencio: que alguien le enseñara a usar el GPS.
- **La burla, para quitarle el sitio:** «En internet se burlaron de él» llena la pantalla de «jajaja» sobre su silla, y corta a lo que casi nadie cuenta: había denunciado a los guardias que torturaban a la
  gente de la calle, y subió para que los camioneros tuvieran dónde descansar. La pregunta llega ahí: «¿Tú lo habrías dejado subir?».
- **Mil globos de verdad** (`video/maqueta/globos.c`): once planos con la misma maqueta, cada globo con su sitio y su hilo, de uno en uno en la tierra a un punto sobre un mar de nubes; el altímetro
  va con la voz, y el final vuelve sin corte al primer fotograma.
- **El GPS se queda en guiones** (`escenas/gps.html`): las cifras corren en la pantalla de la plancha y, en «dónde está», se paran. Qué ponía de verdad no lo cuenta nadie, así que no se inventa.
- **Lo que encontró la revisión:** la escena de la burla, sin animar (contaba un «él» de más); el fondo de la ficha, en negro (`fondo_ya: True`); siete rótulos que duraban menos de lo que se tarda en leerlos; los globos
  del mar, primero volando y luego entre hojas de otoño (el prompt decía «like wet leaves»); letras inventadas en el GPS, borradas con `recortes.py`; y, con el vídeo
  ya hecho, la franja oscura de detrás del subtítulo: sobre un mar de nubes blancas era una raya gris de lado a lado. Ahora es una sombra redonda, solo detrás del texto (`.suave` en `escenas/globos.html`),
  y se volvió a renderizar.
- **Render y entrega:** 5 min 26 s de render y 2 min 55 s de entrega y revisión, con FLUX y el volcán a la vez. MP4 de 1080 × 1920, h264, 30 fps, 2.561 fotogramas, 85,38 s y 77 MB; −14,5 LUFS, LRA 1,9, pico
  −1,7 dBTP, sin avisos; el bucle vuelve al mismo encuadre (2 de 255 de mediana). Transcritas a ciegas, las 39 frases, con un parecido medio de 0,99. Los once planos de los globos, a 1080 × 1920
  (1.113 cuadros): los siete primeros, en 71 min con la CPU que dejaba FLUX; los cuatro últimos, en 6 con la máquina entera.

### 5. El corto 34: «Lo salvó un calabozo» (Ludger Sylbaris, Martinica, 8 de mayo de 1902)

- 84 s, 33 escenas, voz M2. Datos de Wikipedia, Amusing Planet, Atlas Obscura, Slate, Historic Mysteries y la Universidad de Carleton; lo que cambia, en su `PUBLICACION.md`.
- **La ironía es el hilo:** «Y lo habían encerrado por algo que parece mentira», tachado en el segundo 5 y contestado al 80 %: se había escapado para irse de fiesta, y volvió solo. El cierre, «¿Suerte…
  o destino?», no juzga a nadie.
- **El volcán, el de verdad** (`pelee.py`, `recursos/pelee.json`): la Montagne Pelée y la bahía de Saint-Pierre con el relieve de Copernicus y el color de Sentinel-2, y encima la columna de ceniza y la nube que baja
  hasta la ciudad con el cronómetro («menos de 1 minuto»). La cúpula de la cima es de 1929; se dice en `PUBLICACION.md`.
- **Por qué se salvó, dibujado** (`escenas/celda.html`): la celda en corte, de piedra, medio enterrada y sin ventanas; la puerta, de espaldas al volcán; y el aire ardiendo que entra por la única rendija.
- **Los casi 30.000 muertos, sin enseñarlos:** la cifra, las ruinas vacías y, cuando grita y nadie contesta, la ciudad entera en silencio. De las quemaduras, una silueta.
- **Para la audiencia de Colombia:** es la historia de Armero antes de Armero, y el vídeo no lo nombra; cómo contestar si sale en los comentarios, en `PUBLICACION.md`.
- **Lo que encontró la revisión:** cuatro planchas con cosas que no podían ser: un cartel en la puerta del calabozo y una antena sobre el portón (borrados, y cerrada por detrás la camisa de quien vuelve:
  `recortes.py`), un caballo que miraba hacia el carro del que tiraba, y un circo de 1903 con altavoces colgados y un blanco con polo en el escenario (repetidas: ahora, lámparas de aceite y la silueta en la puerta de la
  copia). El primer plano del volcán no enseñaba la ciudad: ahora salen las dos cosas, unidas por una línea de puntos («a 7 km»). Y el rótulo de los muertos decía 30.000 a secas: «casi», como la voz. Con el vídeo ya hecho, dos retoques más y otro
  render: al «¿» de la pregunta final le cortaba la base la caja naranja (`interlinea: 0.99`), y la cámara, al acercarse, dejaba la ciudad debajo del subtítulo.
- **Render y entrega:** 3 min 26 s de render (con FLUX en pausa) y 1 min 43 s de entrega y revisión. MP4 de 1080 × 1920, h264, 30 fps, 2.525 fotogramas, 84,18 s y 71 MB; −14,5 LUFS, LRA 2,7, pico −1,9 dBTP, sin avisos; el bucle
  vuelve al mismo encuadre (3 de 255 de mediana). Transcritas a ciegas, las 40 frases, con un parecido medio de 1,00. Los cuatro planos del volcán (438 cuadros a 1080 × 1920), de 1 a 3 cuadros por segundo con la máquina
  entera.

### 6. El corto 32: «Lo criaron los lobos» (Marcos Rodríguez Pantoja, Sierra Morena, 1953–1965)

- 90 s, 44 escenas, voz M2. Datos del reportaje de Matthew Bremner, Ara, Euronews, VRT, Newsweek, Cordópolis y Wikipedia; lo que cambia, en su `PUBLICACION.md`. Murió el 15 de agosto de 2026: es la de más actualidad.
- **El hilo es una chaqueta:** «su padre le reclamó una sola cosa», tachado en el segundo 6 y contestado al 84 %: que había perdido la chaqueta. La lleva puesta, enorme, desde la primera vez que sale de niño: quien
  vuelve a ver el vídeo la encuentra.
- **Lo de los lobos es su relato, y así se cuenta:** «contaba él», «¿Suena a cuento?» y lo que hizo el antropólogo que lo interrogó seis meses. Los golpes solo se dicen.
- **Los lobos se oyen y se ven poco:** unos ojos que se abren en la cueva (`escenas/ojos.html`), y al final, 17 pares en el monte que contestan y se van apagando: «Olía a gente».
- **Sonido:** aullidos de lobos salvajes de Yellowstone, el gruñido de la loba (un gato de BigSoundBank, un 24 % más grave) y la radio contra el suelo (`sonidos.py`).
- **Lo que encontró la revisión:** seis planchas repetidas: el padre, con dos visitantes delante; el fuego, con dos niños; la siesta, con un niño de dos cabezas; una grabadora de 1975
  rodeada de vasos de café para llevar; el hombre amarrado, de frente (a las personas reales no se les inventa la cara), y unas monedas sobre una mano con un dedo partido en dos (ahora quedan en la mesa mientras un traje
  se lleva el fajo). Tres retocadas (`recortes.py`): el que aúlla llevaba camiseta, vaqueros y zapatillas (ahora es una silueta negra contra la luna, y la palabra «Hablar» se borra en negro sobre ella), la chaqueta
  perdida colgaba de una percha de tienda y al viejo le faltaban dedos y le sobraba un bastón. Y en el montaje, cinco rótulos que tapaban cabezas o manos y un subtítulo blanco sobre una camisa blanca
  (`suave` en `cortos/comun/papel.html`: una sombra redonda, solo detrás del texto).
- **Render y entrega:** 3 min 49 s de render y 1 min 1 s de entrega y revisión, con la máquina sola. MP4 de 1080 × 1920, h264, 30 fps, 2.689 fotogramas, 89,64 s y 83 MB; −14,5 LUFS, LRA 2,1, pico −1,8 dBTP, sin avisos;
  el bucle vuelve al mismo encuadre (2 de 255 de mediana) y la música llega pareja hasta el corte. Dos tramos muy oscuros, a propósito: los ojos en la cueva y el monte antes de que contesten. Transcritas a ciegas, las 46
  frases, con un parecido medio de 0,99.

**Tiempos de los cuatro:** 5 h 5 min desde el primer mensaje (05:45 UTC), instalación incluida, hasta el último MP4: el 33 a las 07:29, el 35 a las 08:18, el 34 a las 09:17 y el 32 a las 10:49, cada uno enviado en
cuanto pasó la revisión. Lo que más pesa es FLUX: 77 planchas buenas y 14 repetidas, de 96 a 125 s cada una con la máquina en calma y de 146 a 176 con otra cosa a la vez.

### 7. La segunda tanda: cortos 36 a 39

- **Pedido del usuario,** al ver la primera: «los vídeos quedaron muy bien, vamos con otros 4 y me los entregas terminados como esos». Mismo arranque, misma receta.
- **Cómo se eligieron:** primero el tema, medido en el dataset de TikTok (español, agosto y septiembre de 2026; el 3,92 % de los vídeos pasa de 100.000 vistas): Revolución mexicana, 9,1 % (×2,3); Segunda
  Guerra Mundial, 8,9 % (×2,3); ballenas, 3,4 % (×0,9), pero 4,8 compartidos por cada 1.000 vistas frente a 2,4; Niágara, 1,3 % (×0,3). Después, el hueco: de Packard, Moguel y Alkemade no salió ningún vídeo en
  español. Leach va por el gancho («Lo mató algo que quizá tienes en tu cocina»), sabiendo que el tema mide mal: así se separa lo que pesa la forma de lo que pesa el tema.
- **Lo nuevo en la forma: el tiempo real.** Un cronómetro que corre de verdad los treinta segundos dentro de la ballena (la voz está medida para que sean 30,03 s), una caída por la catarata de 3,2 s y un vídeo entero
  que dura lo que la caída que cuenta. Da un motivo para no deslizar y otro para volver a verlo.
- **En reserva,** en `CANAL.md`: William Rankin, Rodney Fox, John Colter, Douglas Mawson, John «Babbacombe» Lee y Gonzalo Guerrero. Descartado Vladímir Komarov: su frase más famosa es un mito.

### 8. Lo nuevo en el kit

- **`encima()`** (`canales/businessformen/kit/montar.py`): un dibujo que sigue en pantalla mientras debajo cambian las escenas (el cronómetro del 36, el altímetro del 38).
- **Un hombre que cae de un bombardero en llamas, en 3D** (`video/maqueta/globos.c`, campos `pose`, `avion`, `avx…avr` y `fuego`): es la maqueta de los globos con otra figura; a cero, el corto 35 sale igual que antes.
- **`cortos/comun/mapa.html`** (un mapa con cámara, capas, puntos y rutas, todo desde `montaje.py`) y **`cortos/comun/parpados.html`** (despertar: los ojos se abren sobre una plancha). En `comun/foto.html`,
  `pulso`: la cámara, en la mano.
- **`canales/geografia/kit/geo.py`:** `objeto='land'` da la tierra sin fronteras, para mapas de otra época (en el de 1944 no valen las de hoy), y `foco` deja el detalle solo donde acaba la cámara (Estados Unidos pasó de
  382 a 20 kB).
- **La fila del `check`, resuelta antes:** con las planchas a medias, `revisar-corto.py … mira` pone provisionales y el `check` ya corre. Así salió antes de renderizar que la ballena del 36 se veía dos segundos antes de que la
  voz dijera «boca» (la palabra sale antes en el guion y el ancla cogía esa).

### 9. El corto 36: «Se lo tragó una ballena» (Michael Packard, 11 de junio de 2021)

- 83 s, 39 escenas, voz M2. Datos del Boston Globe, NBC, GBH y Smithsonian, y de 24 Horas, CBS y La Nación para el de Chile; lo que cambia, en su `PUBLICACION.md`.
- **El hilo:** «Lo salvó algo del tamaño de tu puño», tachado en el segundo 6 y contestado al 76 %: la garganta de la ballena. La zona de dentro va con el cronómetro en tiempo real y a oscuras, y termina con la luz.
- **El dato para quien no lo cree:** cuatro años después, en Chile, un padre venezolano grabó cómo una ballena se tragaba y soltaba a su hijo. No se usa su vídeo: se dice «recreación» y se enlaza la noticia.
- **Lo que encontró la revisión:** FLUX dibujó un buzo con tres piernas (una, borrada con la bruma de al lado), otro con la cabeza debajo del subtítulo en el gancho y en la embestida (las planchas suben 150 y 130 px) y
  una plancha con dos franjas negras, como una película (`recortes.py`).
- **También:** el mismo hombre salió con mangas en la plancha del kayak y con los brazos al aire en la siguiente (se le tiñeron las mangas, `flota()` en `recortes.py`), y seis rótulos duraban menos de lo que se
  tarda en leerlos.
- **Render y entrega:** 3 min 17 s de render, con FLUX en pausa, y 56 s de entrega y revisión. MP4 de 1080 × 1920, h264, 30 fps, 2.477 fotogramas, 82,58 s y 64 MB; −14,8 LUFS, LRA 2,3, pico −1,8 dBTP, sin avisos; el bucle
  vuelve al mismo encuadre (2 de 255 de mediana). Lo muy oscuro (de 17,5 a 50 s, a ratos) es la boca de la ballena. Transcritas a ciegas, las 43 frases, con un parecido medio de 0,99.

### 10. El corto 37: «El Fusilado» (Wenceslao Moguel, Halachó, Yucatán, marzo de 1915)

- 82 s, 39 escenas, voz M2. Datos de Zócalo (el más detallado), Infobae, Mérida de Yucatán, México Desconocido y Wikipedia; casi nada coincide (el día, las balas, quién lo escondió) y está en su `PUBLICACION.md`.
- **El hilo:** «Esa noche lo escondieron debajo de algo sagrado», tachado en el segundo 6 y contestado al 66 %: el manto del santo del pueblo. Lo que no coincide se dice en voz alta: «Unos cuentan tres; otros, nueve».
- **Un fusilamiento sin sangre ni cuerpos:** los grupos son figuras que se apagan (`grupos.html`), la descarga es un corte a la pared con los impactos (`pared.html`), y después, sombreros en el suelo. Lo que ve al
  despertar se ve desde sus párpados.
- **La pregunta, sin burla:** «¿Milagro… o mala puntería?».
- **Lo que encontró la revisión:** en la plancha del pelotón FLUX puso a otro hombre de uniforme con un cañón en la nuca, y en la del coronel, un arma mitad revólver y mitad bayoneta: las dos, repetidas con el número de gente
  y el arma descritos («exactly four soldiers… in one horizontal row», «one small old revolver with a short thin barrel… ends above his knee»). Al del escenario le inventó una cara: en silueta (`recortes.py`). Los impactos de
  bala no se veían (un `radialGradient` de una plantilla no se aplicó en la composición): dibujados con formas llenas. Y las figuras que caían, giradas, parecían decapitadas: solo se apagan.
- **Aprovechado de la plancha:** el letrero de Broadway salió en blanco, como se pidió, y «Nueva York» se enciende en él con la palabra (`marquesina.html`).
- **Render y entrega:** 3 min 27 s de render y 54 s de entrega y revisión. 2.458 fotogramas, 81,94 s, 64 MB; −14,5 LUFS, LRA 2,1, pico −1,9 dBTP, sin avisos; el bucle, 2 de 255 de mediana. A ciegas, las 36 frases, con un
  parecido medio de 1,00.

### 11. El corto 38: «Saltó sin paracaídas» (Nicholas Alkemade, 24 de marzo de 1944)

- 88 s, 39 escenas, voz M2. Datos del Royal Air Force Museum, Smithsonian Air & Space, Control Towers y Wikipedia; lo que cambia, en su `PUBLICACION.md`.
- **El vídeo dura lo que la caída:** 88 segundos desde 5.486 metros, con la gravedad y el aire (más fino arriba) y una velocidad límite de 201 km/h a nivel del mar (`caida()` en `montaje.py`). Un altímetro baja en el
  borde todo el vídeo sin que nadie lo explique y, al 95 %, la voz lo dice: «lo mismo que este video». Es un cálculo propio, y así se avisa.
- **El hilo:** «una sola cosa probó que no mentía», tachado en el segundo 7 y contestado al 86 %: la argolla de su paracaídas, sin jalar, entre los restos del avión.
- **El dilema, partido en dos:** arriba, el fuego; abajo, el vacío. Y se elige.
- **Los cuatro que no volvieron:** siete siluetas en el avión y cuatro que se apagan, en silencio; sus nombres, en la descripción.
- **Lo que encontró la revisión:** el hombre de la caída en 3D iba de azul y gris, y en las planchas, de cuero marrón. Teñido de marrón y sin más detalle parecía desnudo: ahora lleva un traje de aviador modelado (arrugas,
  cuello de borrego, arnés y casco; `ropa` 3 en `video/maqueta/base.h`), y el bombardero, alas que se estrechan hacia la punta (`tramo2()`). FLUX dibujó unas piernas dobles en la nieve (repetidas en primera persona: «looks down
  at his own stretched out legs»), una argolla que parecía un mosquetón («a perfect circle») y un prisionero rubio que en el bosque era moreno (`recortes.py`). Y en el gancho el avión en llamas quedaba detrás del título: la
  plancha baja 105 px.
- **Render y entrega:** 3 min 31 s de render y 55 s de entrega y revisión. 2.648 fotogramas, 88,28 s, 62 MB; −14,5 LUFS, LRA 2,1, pico −1,8 dBTP, sin avisos; el bucle, 2 de 255 de mediana. A ciegas, las 44 frases, con un
  parecido medio de 0,99.

### 12. El corto 39: «No lo mató el Niágara» (Bobby Leach, 25 de julio de 1911)

- 87 s, 40 escenas, voz M2. Datos de Radio New Zealand, Niagara Falls Exchange, Niagara Falls Info, Cornish Bird y Wikipedia; lo que cambia, en su `PUBLICACION.md`.
- **El hilo:** «Lo mató algo que quizá tienes en tu cocina», tachado en el segundo 6 y contestado al 82 %: una cáscara de naranja. La catarata va en medio y se sale vivo de ella, así que la pregunta del principio crece.
- **La caída, en tiempo real** (`caida.py`): 51 metros en 3,2 s, con tres planchas que la cámara recorre siguiendo el barril.
- **El golpe que se oye:** el hombre del martillo da en el acero, silencio, y desde dentro contestan. Es el momento más callado del vídeo.
- **Lo que no cuadra se dice:** todas las fuentes cuentan la cáscara y la amputación, pero el certificado de defunción habla de una enfermedad de los huesos. El vídeo no nombra la causa médica.
- **El gancho, con el barril cayendo:** el segundo plano era una foto de la catarata vacía, y con la cámara desplazada dejaba una franja negra abajo. Ahora es un clip (`caida.py --borde`): de cerca, el barril llega
  flotando al borde y se va, con el agua corriendo (cada fila de la imagen viene de más arriba, en dos turnos que se funden).
- **El remolino:** al girar la plancha en anillos, el barril, que ocupa media pantalla, se partía. Se recorta (`barril_frente.png`) y gira entero sobre el agua, que por debajo se rellena con la misma agua girada un cuarto de
  vuelta (`remolino()`, `recortes.py`). Ese recorte es también el barril de la caída: el mismo en todo el vídeo.
- **Lo que encontró la revisión:** ocho planchas de 24 se repitieron. Un barril abierto por los dos lados, otro doble, un martillo con dos mangos, unas muletas que parecían un taburete, una calle de 1926 con coches de los años
  cuarenta y una cáscara de naranja que, naranja también por dentro, parecía un plástico (es la imagen que resuelve el vídeo: con la parte blanca se entiende en un segundo). Y en 1911 una mujer del público miraba un teléfono
  móvil: borrado (`publico()`, `recortes.py`). El cronómetro de la caída tapaba el barril: el borde baja 330 px.
- **Render y entrega:** 3 min 17 s de render y 49 s de entrega y revisión. 2.602 fotogramas, 86,74 s, 85 MB (el agua pesa); −14,5 LUFS, LRA 2,4, pico −1,9 dBTP, sin avisos; el bucle, 3 de 255 de mediana. A ciegas,
  las 36 frases, con un parecido medio de 1,00.
- **Un render repetido:** en el primero, el contador de la caída se quedaba en 50 m en su último fotograma (llega a 51 justo cuando empieza la escena siguiente). Ahora acaba en 51 y la cifra se queda 1,4 s sobre la
  espuma: «51 m, en 3,2 segundos».

**Tiempos de la segunda tanda:** 4 h 59 min desde el pedido (11:48 UTC) hasta el último MP4: el 36 a las 13:26, el 37 a las 14:28, el 38 a las 15:20 y el 39 a las 16:47, cada uno enviado en cuanto pasó la revisión. Lo que
manda es FLUX: 86 planchas (12 repetidas), a unos 95–120 s cada una con la máquina libre y al doble si se cruza con otra cosa pesada. Lo demás: EDSR, 8 s por plancha; un render, 3 min 15–31 s; entrega y revisión, 49–56 s.

### 13. La tercera tanda: cortos 42 a 45

- **Pedido del usuario:** «vamos con otros 4 como esos». Mismo arranque «A este hombre…», misma receta. (El 40 y el 41 son de la otra sesión.)
- **Cómo se eligieron:** el tema, medido en el dataset de TikTok (español; la media de vídeos que pasan de 100.000 vistas es el 3,92 %): la Antártida, ×3,4 (Mawson); el buzo sin aire, «último aliento», ×2,8 (Lemons);
  «por su padre», ×2,4, y la pandemia, ×2,2 (Ballestero); la Unión Soviética, ×2,0 (Krikaliov, con fecha: el 25 de diciembre hace 35 años que se arrió la bandera). Los cuatro vuelven, y cada uno trae un secreto tachado que
  le da la vuelta a lo que uno cree: podía bajar, lo salvó lo que lo mataba, debajo estaba el barco de su papá, «¿cuál de los tres eres?».
- **Lo nuevo en la forma: algo que cuenta encima todo el vídeo** (`encima()`): los días en órbita y el país que encoge (42), los 33 minutos en casillas, cinco de aire (43), los kilómetros que faltan hasta su papá (44) y las
  tres siluetas que se apagan (45).
- **En reserva,** en `CANAL.md`: Vasili Arjípov, Gonzalo Guerrero, Alcides Moreno, Shavarsh Karapetian, Hugh Glass, William Rankin, Anatoli Bugorski, Rodney Fox y John Colter.

### 14. Tres motores 3D nuevos, y uno más rápido

- **La Tierra entera** (`video/maqueta/orbita.c`): la NASA (Blue Marble), con el relieve de AWS Terrain Tiles y los países de Natural Earth, que se encienden y se apagan uno a uno, la estela de la estación y una ruta por mar.
  `cortos/42-krikaliov/tierra.py` prepara los datos (sirven para cualquier corto). 0,17–0,25 s por fotograma a 810 × 1440.
- **El mar en corte** (`video/maqueta/mar.c`): la superficie con olas y tormenta, un barco de 107 m o un velero de nueve, el fondo a 91 m, la campana, los cables, los buzos y un pesquero hundido. Vale para casi cualquier
  historia de mar.
- **Una grieta en el hielo** (`video/maqueta/grieta.c`): dos paredes azules, el puente de nieve que la tapa y que se rompe, y un hombre colgado de una cuerda que cae y trepa.
- **Lo que encontró la revisión en grande:** la mar gruesa se comía trozos de la vela (el punto donde la vista toca una ola se sacaba con cuatro iteraciones de Newton, que con olas altas y la cámara a ras no convergen;
  ahora el rayo avanza lo que deja la pendiente de la ola y, al cruzarla, parte el tramo en dos: `sobre_el_mar()`), y al final de la grieta asomaba una astilla blanca (el cielo, visto a lo largo: ahora es hielo que se pierde
  de vista). Las miniaturas a 0,06 no lo enseñaban: cada plano se mira a 0,35–0,75 antes de renderizarlo.
- **`previo()` y `salida()`** (`video/maqueta/base.h`): un rayo por cada 8 × 8 píxeles mira antes hasta dónde está libre el camino, y los demás empiezan ahí. En la grieta, un 30 % menos por fotograma.
- **`cortos/comun/clip.html`:** cualquier plano de una maqueta con sus rótulos, sitios, anillos, cotas y tachones, todo desde `montaje.py` (antes, una plantilla por corto).

### 15. El corto 42: «Le desapareció su país» (Serguéi Krikaliov, estación Mir, 1991–1992)

- 86 s, voz M2. Datos de Russian Space Web, Inverse, HistoryNet, The New European y Wikipedia; lo que cambia, en su `PUBLICACION.md`. Para publicar el 25 de diciembre: 35 años de la noche en que se arrió la bandera.
- **El hilo:** un secreto tachado a los 7 segundos («podía bajar cuando quisiera») y contestado al 74 %. Casi todos los vídeos lo cuentan como un «abandonado»; siempre tuvo una nave acoplada para volver. Lo que no había era relevo.
- **Las quince repúblicas,** encendidas sobre la Tierra de la NASA y apagadas una a una en su fecha, mientras en el rincón suben los días y el país encoge (`encima()`).
- **Lo que encontró la revisión:** una marca del auricular que parecía media esvástica y las letras inventadas de tres planchas (borradas, `recortes.py`); la silueta de la ventana, con un hueco en el hombro (a mano); la
  bandera, tan pequeña que no se entendía qué bajaba, y el titular del periódico, que la cuerda no tapaba.
- **Una pausa que hacía falta:** «no es para él» iba pegado a la frase siguiente. 0,8 s de silencio (`voz/pausas.py`) y se entiende.
- **Render y entrega:** 4 min 23 s de render, con FLUX en pausa, y 1 min 17 s de entrega y revisión, en una máquina la mitad de rápida que la de la segunda tanda. 2.575 fotogramas, 85,84 s, 80 MB; −14,5 LUFS, LRA 1,8,
  pico −1,8 dBTP, sin avisos; el bucle, 2 de 255 de mediana. A ciegas, las 39 frases, con un parecido medio de 1,00.
- **Vuelto a entregar el 24-dic** (02:30 UTC): la cámara del segundo 23 empezaba en 0,96 y dejaba un marco negro de 21 px durante 0,3 s. Comparado con el primero, fotograma a fotograma: solo cambian esa escena, los temblores y dos subtítulos que iban en dos renglones. 80 MB, −14,5 LUFS, sin avisos.

### 16. El corto 43: «Le quedaban cinco minutos de aire» (Chris Lemons, mar del Norte, 18 de septiembre de 2012)

- 87 s, 35 escenas, voz M2. Datos de BBC Future, el estudio médico de 2022 sobre su caso (PMC8956028), CBC y Undercurrent; lo que cambia, en su `PUBLICACION.md`.
- **El hilo:** «lo salvó justo lo que lo estaba matando», tachado en el segundo 5 y contestado al 83 %: el frío. El agua a tres grados lo mataba, y esa misma agua le bajó tanto el gasto que el aire le duró.
- **El mar, a escala y en 3D:** del barco en la tormenta al fondo, con una regla cada diez metros. El cable por el que le llega todo se ve en todos los planos hasta que revienta: ahí la imagen se va a negro, y el sonido.
- **33 minutos en casillas** (`encima()`): cinco azules, de aire, y 28 rojas, sin nada. Es la cuenta que el espectador lleva mientras espera a que vuelva el barco. En los minutos 22 y 25 lo canta ella: el rótulo grande que lo repetía sobraba.
- **Sin agonía:** el buzo, siempre con el casco puesto y el cristal a oscuras; los dos soplos, un dibujo de los pulmones que se encienden.
- **«Todavía mueve la mano» se ve** (`escenas/pantalla.html`): FLUX le puso tres brazos al buzo de la pantalla del robot, uno levantado. Se recorta ese, gira por el codo como una mano que saluda, y en el minuto 25 ya
  no está: el brazo, caído, y la imagen sin color y congelada. Un defecto de la plancha acabó siendo el mejor plano del corto.
- **«No respira» y «casi no gastaba oxígeno»,** y no «aguantó 28 minutos sin respirar»: el estudio calcula que el gas de emergencia pudo durarle casi hasta el final.
- **Lo que encontró la revisión.** El `check`: dos escenas sin animar (`temblores`, en `foto.html`, es una lista de anclas y nada más: `[['Cruje', 1]]`; con una fuerza detrás se cae la escena entera) y tres rótulos que
  duraban menos de lo que se tarda en leerlos. Y las planchas a tamaño real, ocho retoques de 1 s (`recortes.py`): guantes con siete y con seis dedos, guantes marrones donde los demás son negros, letras inventadas en
  el casco, media cara tras el cristal y **la superficie del mar, con olas y luz de día, en tres planchas que pasan a cien metros** (se borra el dibujo de las olas con un desenfoque muy ancho y se apaga: `sin_superficie()`).
- **Render y entrega:** 2.621 fotogramas en 3 min 45 s y 1 min más de entrega y comprobación. `lemons.mp4`, 87,38 s, 61 MB, −14,7 LUFS (LRA 2,1), pico −1,7 dBTP; 47 frases, parecido medio 0,99 en la transcripción a
  ciegas («Se tensa…» se oyó «setenza», y «Dave», «davie»). Sin avisos; los tramos muy oscuros (33–37 s, sin cable; 51 s, sin aire) son a propósito.

### 17. El corto 44: «Le cancelaron el vuelo» (Juan Manuel Ballestero, de Porto Santo a Mar del Plata, 2020)

- 79 s, 36 escenas, voz M2. Datos de The New York Times (en The Irish Times), su entrevista en Noticias (Perfil), Explorersweb, Cadena 3 y National Catholic Register; lo que cambia, en su `PUBLICACION.md`.
- **El hilo:** «en el fondo de esa ruta había algo de su papá», tachado en el segundo 7 y contestado al 58 %, antes que en los otros: el pesquero en el que su papá casi muere en 1977. Lo que viene después le da la vuelta:
  aquella vez volvió el papá a casa del hijo; esta vez vuelve el hijo. Y se ve: el niño de espaldas en el muelle y, en el corte siguiente, el hombre de espaldas en el velero.
- **El más tierno de los doce:** el peligro es la soledad (siete días sin viento) y la recompensa, un abrazo. Es la prueba de si el arranque sirve también para una historia tierna.
- **Encima, los kilómetros que faltan** (`bajada.html`): de 9.000 a cero, en línea recta y calculados con las coordenadas de cada sitio. En la calma y en la pregunta por el fondo se esconde: ahí no pasa nada, y se nota.
- **El 3D:** el velero en corte sobre el océano, la bajada hasta el fondo y el Atlántico entero desde el espacio con su ruta.
- **Lo que solo cuenta él** (que pasó dos veces por encima del naufragio), en la descripción se atribuye a su entrevista.
- **Lo que encontró la revisión, plancha a plancha** (`recortes.py`):
  - El pecio que pintó FLUX ganaba al del 3D: la bajada llega a oscuras y ahí se enciende él. Y estaba también detrás de la ficha tachada: se leía «su barco» 38 s antes de la respuesta. Ahora hay solo fondo vacío (`abismo()`).
  - **Siete planchas tenían el sujeto justo detrás del subtítulo** (la salida, el fuego, el bote, la ola, el puerto, la espera y el abrazo). Dos maneras de subirlo: `origen='50% 100%'` con un zoom de 1,35–1,45 si por abajo
    sobra suelo o agua, y `sube()` si no se puede cerrar el plano (la escena entera sube 100–150 px y el primer plano se estira, sin escalón).
  - La patrulla salió con los dos barcos en tierra: repetida diciendo dónde está cada casco («both boats float on the open sea…»).
  - Letras inventadas en dos cascos y un dron sobre un muelle de 1977: `borra()`. Un timón que eran dos trozos de madera sueltos: plano corto, sin manos.
  - «Murieron 1000» se leía como un año: «mil» a secas se queda en letra (`kit/subtitulos.py`, vale para todos los cortos).
- **Entregado:** render, 4 min 20 s (2.379 fotogramas); entrega y revisión, 80 s. 79,3 s, 70 MB, −14,4 LUFS, LRA 1,9, pico −1,9 dBTP, sin huecos; transcripción a ciegas, 1,00. Sin avisos.
- **Los retoques comunes, en un archivo** (`cortos/comun/retoques.py`): `borra()`, `sube()`, `funde()`, `a_contraluz()` y la copia de la plancha cruda. Hasta ahora cada corto llevaba los suyos.

### 18. El corto 45: «Se le cayeron las plantas de los pies» (Douglas Mawson, Antártida, 1912–1913)

- 80 s, 40 escenas, voz M2. Datos de su libro («The Home of the Blizzard», Gutenberg), la National Portrait Gallery de Australia, Smithsonian, la Australian Antarctic Division y Wikipedia; lo que cambia, en su `PUBLICACION.md`.
- **El hilo:** «una pregunta que lo dice todo», tachada en el segundo 9 y contestada al 95 %: «¿Cuál de los tres eres?».
- **Tres siluetas encima todo el vídeo** (`tres.html`): se apagan una a una y, con la pregunta, vuelven las tres en grande.
- **La grieta, en 3D y en azul:** el puente de nieve, la cuerda, el borde que se rompe y otra vez abajo. El color no es adorno: el hielo se come el rojo primero.
- **Los pies, dibujados a tinta** como en un cuaderno de campo (`pie.html`): se entiende qué pasó sin una gota de sangre. A Ninnis no se le ve caer (nadie lo vio) y de Mertz solo se ve la cruz.
- **«Quizá» los envenenó el hígado:** es la explicación más aceptada, no la única. La teoría de que se comió a Mertz queda fuera: no hay pruebas.
- **Lo que encontró la revisión, y se arregló antes de entregar:**
  - La cuerda en 3D parecía un palo liso que acababa en el aire: ahora va trenzada, con un nudo cada dos pies (como la suya), sale del borde del hueco y tira del arnés, no de las manos. Y los trozos de nieve parecían palomitas: son bloques que giran al caer (`grieta.c`).
  - FLUX dibujó siete hombres en vez de tres («exactly three people in the whole image: one man on the left, one in the center and one on the right», y salieron), un trineo que era dos postes, una grasa de lana hecha bolas de lana («smooth shiny pale yellow ointment like soft butter») y unas manoplas que parecían botas: esas cuatro y la del trineo bajo sus pies se repitieron.
  - «Y Ninnis ya no está» corta a la misma plancha sin él, sin los perros y sin su sombra (`ninnis_vacia`): el hueco se nota porque el sitio no cambia.
  - Dos botas de más, unas huellas por delante de quien va solo y una cuerda que se iba al horizonte, borradas con `quita()` (nueva, en `comun/retoques.py`): la luz del relleno sale del borde y la textura, de la nieve de al lado, y lo que toca (la pierna) no lo mancha.
  - El barco que «se aleja» venía de frente (en la voz ya se ha ido): otra vez, visto por la popa y con su estela. Unos pantalones vaqueros en 1913, teñidos de lana marrón. Y un pie apoyado en una estufa encendida, fuera de cuadro con el zoom.
  - La silueta que recibe la pregunta tenía al lado un carrito con ruedas de aluminio: borrado (`silueta()`, en su `recortes.py`). El cielo se rehace fila a fila entre el borde y el resplandor, y la bota que tapaba es la otra, en espejo.
  - La sombra redonda del subtítulo, sobre el papel y sobre el mapa blanco, parecía una mancha: el dibujo va ahora en una hoja de cuaderno sobre una mesa, y el hielo del mapa se oscurece hacia el interior.
  - **El fondo negro asomaba por los bordes** en los golpes y los temblores (de 4 a 11 px, 0,1 s), y pasaba en los once cortos de antes (32 a 44, medidos): la escena se movía sin margen. Ahora crece lo justo mientras tiembla (`tiembla()`, en `kit/ayuda.js`), la cámara
    en la mano no se pasa del borde de la plancha, `montar.py` avisa de una cámara que empieza por debajo de 1 y `revisar_entrega.py` lo busca en cada fotograma del MP4. Costó un segundo render del 45, y otro del 42: allí una cámara empezaba en 0,96 y dejaba un marco negro de 21 px durante 0,3 s (segundo 23).
  - «Queda colgado de una cuerda» no cabía en un renglón y tapaba al hombre: desde hoy, `montar.py` parte los subtítulos de más de 26 letras antes de la preposición.
- **Entregado:** render, 3 min 30 s (2.410 fotogramas); entrega y revisión, 66 s. 80,3 s, 76 MB, −14,6 LUFS, LRA 2,0, pico −1,8 dBTP, sin huecos; transcripción a ciegas, 0,99. Sin avisos. Los ocho planos de la grieta, 492 fotogramas en 11 min.

**Tiempos de la tercera tanda:** 6 h 34 min desde el pedido (19:44 UTC del 23) hasta el último MP4: el 42 a las 22:04, el 43 a las 23:20, el 44 a las 00:29 y el 45 a las 02:18, cada uno enviado en cuanto pasó la revisión; el 42, corregido, otra vez
al final. FLUX volvió a ser lo más lento (145–250 s por plancha, la máquina iba a medio gas) y los planos 3D, lo segundo. Lo que más ahorra es no repetir: una plancha con el sujeto en su sitio y lo que sobra borrado en 1 s con `retoques.py`.

## Sesión 16 (sigue) — 23 de diciembre de 2026, tarde

Dos cortos más para supervivencia, para confirmar el arranque: el 40, «A este hombre…», y el 41, «A esta gente…». Se partió de los cortos 32 a 35 del otro Claude, que ya están en esta rama. Se empezaron como 36 y 37; a mitad de
camino la otra sesión subió los suyos, del 36 al 39 (la ballena de Packard, Moguel, Alkemade y el Niágara de Leach), y estos pasaron al 40 y al 41.

### 1. La prueba, y cómo se eligieron las dos historias

- **Pedido del usuario:** «vamos a hacer otros 2 pero que empiecen con "A este hombre" o "A esta gente" ya que han tenido una mejor recepción y quiero confirmar».
- **Una frase cada uno, y todo lo demás igual** (voz, estilo, 88 s, secreto antes del segundo 10, pregunta al cierre), para que la diferencia sea la frase. Qué comparar y con qué, en `CANAL.md`.
- **Medido en YouTube** (la clave responde en este entorno; 21 búsquedas): Louis Slotin, 19,9 M, 8,8 M y 5,6 M en español, y 1,37 M en 18 días en un canal de 2.440 suscriptores (la demanda). El vuelo 243 de
  Aloha, 10,2 M, 3,7 M (en 22 días), 3,3 M y 3,24 M (en 12 días) en inglés, y 257.000 como mucho en español (el hueco). En reserva, el lago Peigneur, Bugorski y otras seis (`CANAL.md`).

### 2. Lo nuevo en el kit

- **Un experimento de mesa con luz de verdad** (`video/maqueta/nucleo.c`): el primer motor de la casa con caminos de luz (rebotes, metales con rugosidad, desenfoque de objetivo) y no solo sombras. Detrás, y reflejada
  en el metal, una plancha de FLUX desenfocada con un disco (`fondo.py` del corto 40). La bola, las dos tapas, las cuñas y el destornillador, a escala del informe de Los Álamos. El grano se quita dentro de cada
  cuadro (à trous, guiado por el color, la inclinación y la distancia, y por cuánto bailan esas guías en los bordes) y entre cuadros (`"filtro"` en el JSON: `atadenoise` baja el parpadeo de 3,3 a 0,9 de 255).
- **Un Boeing 737-200 con su cabina** (`video/maqueta/avion.c`), a escala de sus planos: se le quita el trozo de techo que dice la NTSB (5,5 m) y se ven las filas y la gente. En el aire, sobre las nubes de los globos (ahora
  en `cielo.h`, que usan los dos motores), o en la pista con el Haleakalā detrás, que es otra plancha de FLUX (`horizonte.py` del corto 41).
- **Efectos por capas** (`cortos/comun/mezclar_efecto.py`): un golpe hecho con dos o tres sonidos de BigSoundBank (el metal que se cierra y un arco eléctrico; la chapa que se rasga y el viento).
- **Retocar una plancha, en común** (`cortos/comun/retoque.py`): la original aparte, polígonos con decimales, grano y un relleno con los colores de alrededor (ecuación de Laplace).

### 3. El corto 40: «Se le resbaló un destornillador» (Louis Slotin, 1946)

- 87,8 s, 37 escenas, voz M2. Datos del informe LA-13638 de Los Álamos, The New Yorker, el Nuclear Museum, la Sociedad Histórica de Los Álamos y el blog de Alex Wellerstein; lo que cambia, en su `PUBLICACION.md`.
- **De los que no vuelven**, y va delante: «Nueve días después, estaba muerto», en el segundo 5. **El hilo es el error del hospital**, tachado en el 6 y leído al 88 %: lo pusieron en el cuarto donde había muerto Harry
  Daghlian nueve meses antes, y murió en la misma cama.
- **«Se debe entender» sin una clase de física:** «una bola de metal, del tamaño de una naranja» (y rueda una naranja a su lado), dos tapas, y «si se cierran del todo, la bola suelta una radiación que mata». La voz no dice
  «criticidad», ni «neutrones», ni «plutonio» (este, solo en un rótulo: 6,2 kg).
- **El golpe, en silencio:** la tapa se cierra 0,4 s después de «Y se le resbala», cuando la voz calla. Su cuerpo tapó a los demás: la sala, vista desde arriba, con los siete contados y su sombra encima de los que tenía detrás.
- **Lo que encontró la revisión:** el título tapaba el mango del destornillador, que es de lo que habla (la imagen, 23 px más abajo); con un lado de la sala, los dos hombres que miraban quedaban detrás del «7»; seis rótulos duraban menos de
  lo que se tarda en leerlos (`line_unread`: la fecha, «Una ola de calor», «Con la mano»…), y ahora salen un poco antes que la voz o se quedan hasta el final de la escena; y, al moverlos, un `w("Una", 1)` que era de otra frase dejó
  sin su «0,5» el medio segundo, sin ningún error (solo el aviso de consola del `check`). De FLUX, la bola a medio abrir salió con boquetes y con la tapa mal cortada: se rehicieron en 2 s (`recortes.py`).
  Con el primer plano definitivo, a tamaño real: el destornillador, al caer, **se hundía en la mesa** (en pequeño no se veía; ahora rebota y queda apoyado), y el cuadro del destello salía con manchas verdes y moradas, porque el
  filtro del grano mezclaba el antes con el después (`"corta"`, en el JSON de la maqueta: el filtro empieza otra vez ahí; y un tramo de menos de 9 cuadros va sin filtro, para que la tapa que sale volando no deje rastro).
- **Render y entrega:** 5 min 19 s de render y 1 min 24 s de entrega y revisión. MP4 de 1080 × 1920, h264, 30 fps, 2.634 fotogramas, 87,81 s y 52 MB; −14,4 LUFS, LRA 2,0, pico −1,9 dBTP, sin avisos; lo que se oye coincide con el guion (39 frases, parecido medio 1,00).

### 4. El corto 41: «Se le voló el techo» (el vuelo 243 de Aloha, 1988)

- 88,5 s, 34 escenas, voz M2. Datos del informe de la NTSB (AAR-89/03), la FAA, el Star-Advertiser, Hawaii News Now, The Independent y la grabación de la cabina; lo que cambia, en su `PUBLICACION.md`.
- **De los que vuelven, menos una.** «A esta gente se le voló el techo… del avión»: la segunda mitad llega con el avión entero visto desde fuera, a siete mil metros. **El hilo es lo que una pasajera vio al subir y no
  dijo**, tachado en el 6 y leído al 80 %: una grieta junto a la puerta. Sin su nombre: no se señala a nadie.
- **Clarabelle Lansing, la única que murió, tiene nombre, 37 años de vuelo y flores en el pelo.** Lo que le pasó se dice con una flor en el cielo («Ya no está»), y el corto acaba en el jardín que lleva su nombre.
- **La pregunta mete al espectador en el avión:** «Y tú, si ves la grieta… ¿avisas?». La grieta se abre, y al otro lado está el primer fotograma: el bucle.
- **Los dos golpes, en silencio:** el techo se arranca entre «Y el techo…» y «se va», y las ruedas tocan entre «Trece minutos después…» y «toca tierra». Primero se ve y se oye; luego lo dice la voz (`voz/pausas.py`, «respiro»).
- **Lo que encontró la revisión:** a tamaño grande, media docena de pasajeros sin media cabeza y los respaldos con el borde roto: para ir rápido, cada punto solo mira el asiento de su casilla, y el rayo se saltaba la de al lado; ahora no da un
  paso más largo que lo que le falta para salir de ella (`TOPE`, en `avion.c`). De FLUX: al fondo del pasillo sin techo, en la portada, un mástil y la cola del propio avión (`techo()`); la pasajera de la puerta, descalza (`puerta()`); los asientos que ve
  el piloto, vacíos con 94 personas a bordo (`vuelta()`: cabezas por encima de los respaldos); la cabina del viento, con el techo puesto (`viento()`: cielo con las nubes corriendo y el borde de la chapa rota), y la azafata que se
  arrastra, con cuatro dedos en una mano y la cara a medio ver (`arrastra()`: la otra mano en espejo, y la cara en sombra). Dos se pidieron otra vez: el cinturón (salió un arnés de carreras) y la azafata a la que agarran (dos manos, donde no
  debían; y con moño se confundía con Clarabelle: con la misma semilla y solo el peinado cambiado, la misma composición).
  Los golpes sonaban encima de la voz (+4 LU el techo, +12 las ruedas): se abrió una pausa para cada uno. Y el temblor de la pantalla, en el golpe del techo, enseñaba dos cuadros de franja negra en el borde: ahora la escena se acerca un
  poco mientras tiembla (también en las plantillas comunes, `comun/foto.html`).
- **Render y entrega:** 5 min 23 s de render (con el 3D del 40 a la vez) y 1 min 18 s de entrega y revisión. MP4 de 1080 × 1920, h264, 30 fps, 2.655 fotogramas, 88,51 s y 72 MB; −14,5 LUFS, LRA 2,0, pico −1,9 dBTP, sin avisos; lo que se oye coincide con el guion (parecido medio 0,99).
  Fue el segundo render: en el primero, cuadro a cuadro, la grieta del final desaparecía cinco cuadros antes de que el metal se abriera (se escondía por tiempo; ahora, cuando el hueco ya es tan ancho como ella).

**Tiempos:** las 29 planchas de FLUX, 1 h 45 min (de 2 a 2,8 min cada una, con tres repetidas aparte); ampliarlas, 5 min las del 41 y 11 las del 40, con un render a la vez. El 3D del 41 (siete planos, 597 cuadros, sombras), 13 min; el del 40 (doce
planos, 843 cuadros con caminos de luz, al 72 % del tamaño y 16 rayos por punto), 62 min: de 3,2 a 5,9 s por cuadro, los más lentos los primeros planos del metal. De principio a fin, los dos, unas cuatro horas y cuarto.

### 5. La segunda pareja: el 46 («A esta gente…») y el 47 («A este hombre…»)

- **Pedido del usuario:** «Vamos con otros 2». Uno de cada frase, otra vez, para que la palabra no dependa de una sola historia. Lo medido, en `CANAL.md`: el lago Peigneur, el hueco más grande encontrado hasta ahora (19,2 M en
  inglés, 43.000 en español), y Joe Burrus, la demanda (13,2 M en inglés; en español, 1,78 M en un vídeo de 7 segundos).
- **Los números:** se empezaron como 42 y 43. La otra sesión reservó del 42 al 45 en su rama once minutos después de mirarla, y estos pasaron a 46 y 47. Esta vez la reserva se subió en cuanto el primero estuvo listo.

**Lo nuevo en el kit:**

- **Planchas que se mueven** (`cortos/comun/corriente.py`): el agua de una imagen corre de verdad. Se le dice por dónde (una zona, hacia dónde y a qué velocidad) y cada punto se trae de más arriba, en tres copias que se turnan. La cascada del
  gancho, el río de barro, el remolino del agujero y la cascada del canal son planchas de FLUX con cuatro líneas de JSON y unos 15 s de cálculo cada una. En el montaje, `clip="x"` en las plantillas de siempre (`foto`, `gancho`).
- **Paladas de tierra sobre una plancha** (`cortos/comun/tierra.py`): caen desde el borde, se rompen en terrones y se quedan encima, con la textura de la tierra de la propia imagen.
- **Tres motores más de maquetas:** el lago (`lago.c`: la torre de 45 m con su barcaza, que se inclina y se hunde; el remolino, y las barcazas que vuelven a salir), la mina (`mina.c`: los túneles de 24 m, los apagones, el ascensor) y la
  fosa (`fosa.c`: la caja transparente vista desde dentro, con la tierra que la va tapando; las capas, con sus cotas; el derrumbe, el salto y los ochenta hombres).
- **Un mapa con el satélite de verdad** (`mapa.py` del corto 46): el lago y el canal, en una imagen de Sentinel-2 de un 20 de noviembre (el de 2024); encima, el agua que corre al revés.
- **Subtítulos:** «un treinta y uno de octubre» salía como **«32 de octubre»**: el que pasa los números a cifras (`kit/subtitulos.py`) le sumaba el «un» de delante. Arreglado y pasado por las 1.330 frases de todos los cortos y vídeos: solo
  cambia una más, la de la pizza de BusinessForMen (corto 06), donde la voz dice «un catorce por ciento» y salía «15 %». El vídeo entregado está bien:
  en ese tramo no lleva subtítulos y el rótulo dice +14,3 % (comprobado en su `proyecto/`).

### 6. El corto 46: «Se le vació un lago encima» (el lago Peigneur, Luisiana, 20 de noviembre de 1980)

- 90,4 s, 34 escenas, voz M2. En español todos lo cuentan desde el lago, mirando el remolino. Este lo cuenta **desde abajo**, por la gente de la mina: el electricista que apaga y enciende las luces tres veces (1, 2, 3, en la pausa
  de la voz, con su golpe), el capataz que se mete más adentro a buscar a los que no veían la señal y el único ascensor. Salieron todos, y se dice al 83 %.
- **El hilo es el tamaño del agujero**, tachado en el segundo 8 y leído al 86 %: como una pizza. La pregunta: «Y tú… ¿trabajarías debajo de un lago?».
- **Lo que encontró la revisión:** la franja roja de arriba del mapa era el mapa dibujado de debajo, que asomaba al alejarse la cámara (se calcula con los kilómetros de la ventana). En el primer MP4, cuadro a cuadro: ponía «1 horas»,
  «Llega la señal» salía antes que «Aquí no», y el bloque naranja cortaba el pie de la «¿». Y en el agua que se mueve: una roca del borde de la cascada **se deslizaba con la corriente** y, detrás de cada barril, viajaba una mancha
  oscura (el agua copiada de al lado traía otra luz). Ahora lo que no corre se dibuja como «quieto», con la orilla incluida, y el agua copiada toma el tono de la de su sitio. La gota del techo era una canica blanca: ahora se ve
  a través de ella.
- **Render y entrega:** dos renders de unos 4 min y medio; el segundo, con la entrega, 5 min 18 s. MP4 de 1080 × 1920, h264, 30 fps, 2.712 fotogramas, 90,41 s y 105 MB; −14,5 LUFS, LRA 2,2, pico −1,8 dBTP, sin avisos; lo que se oye
  coincide con el guion (44 frases, parecido medio 1,00).

### 7. El corto 47: «Lo enterraron vivo… y lo pidió él» (Joe Burrus, Fresno, California, 31 de octubre de 1990)

- 89,3 s, 42 escenas, voz M2. De los que se arriesgaron sin necesidad, y no vuelve; va delante, en el segundo 5. Por medio, **los tres avisos, numerados** en pantalla (la caja pegada, la niña que dice «se va a morir», la cadena).
- **El hilo es cómo probó la caja:** se subió encima y saltó. Y la cuenta que nadie hizo se ve: un hombre encima de la caja, y luego ochenta. Ni el cuerpo ni el rescate: el derrumbe, desde arriba y sin nadie dentro.
- **El año es 1990, no 1992**, como repiten muchos vídeos: la noticia de Associated Press es del 1 de noviembre de 1990.
- **Lo que encontró la revisión:** de FLUX, la caja «stands on green grass» salió de pie, como una cabina de ducha («lies flat… as long as a man and only knee high», un ataúd). De las maquetas: las palas parecían bastoncillos (hojas de pala
  de verdad); el cemento caía como una **columna de mármol** (gris como la capa, con grumos, y desde la canaleta del camión), y el patio de noche parecía de día. Al 25 % del tamaño, el hombre de dentro de la caja desaparecía: los borradores de
  algo fino, al 40 % como mínimo. La tierra del gancho, al posarse, parecían **galletas**: borde roto por un ruido fino, relieve, la textura en parches al azar (en espejo se repetía el dibujo) y cuatrocientos terrones sueltos encima. Los golpes
  desde dentro («toc, toc, toc») tenían el 95 % de su energía bajo 150 Hz: rehechos con madera y plástico por encima. De las planchas: la mano que
  golpeaba la tapa, vista por un hueco de la tierra, parecía **una mano cortada** (ahora se cuenta desde arriba: los que palean, quietos, y la tierra que salta con cada golpe); en la de Houdini había coches de ahora aparcados junto al río
  de 1912; una pareja caía justo debajo de «Se va a morir», y la caja de la que sale la mano parecía un organizador de cocina. De los rótulos: el subtítulo tapaba la cabeza del hijo pequeño, «¿Aguantaba?» rozaba el borde y cuatro duraban menos
  de lo que se tarda en leerlos (los cazó el `check`). La sombra del mago en la pared de la fosa **parecía un agujero** (más suave cuanto más lejos está quien la hace, `sombra()` de `fosa.c`). El suelo se hunde 0,36 s después de decirlo la voz:
  encima de ella, el golpe la tapaba. Y ya en el primer MP4, los terrones claros de los golpes, al caer en lo oscuro, parecían **florecitas**: ahora cada uno toma la luz del sitio donde cae (`golpea()`, `comun/tierra.py`).
- **Render y entrega:** dos renders de unos 4 min y medio (el segundo, por las «florecitas»); el segundo, con la entrega, 5 min 27 s. MP4 de 1080 × 1920, h264, 30 fps, 2.680 fotogramas, 89,34 s y 89 MB; −14,6 LUFS, LRA 2,2, pico −1,7 dBTP, sin
  avisos; el bucle, a 3,2 de 255 de media entre el último fotograma y el primero; lo que se oye coincide con el guion (50 frases, parecido medio 1,00, el peor 0,91).

**Tiempos:** las 19 planchas del 46, 63 min (con las pausas para el 3D), y las 26 del 47, 107 min con dos que se descartaron, las pausas y la ampliación (a 117 s cada una sin nada más en marcha). El 3D del 46 (doce planos), 7 min 20 s; el del 47 (ocho planos, 669 cuadros), 10 min.

### 8. La tercera pareja: el 48 («A esta gente…») y el 49 («A este hombre…»), con fecha

- **Pedido del usuario** (24-dic, 5:31 UTC): «Que buenas historias, vamos con otros 2». Las dos, de Navidad: la tregua de 1914, para publicar el 24 de diciembre, y el hombre que cayó del piso 47 y volvió a hablar el día de Navidad, para el 25.
  Lo medido, en `CANAL.md`: la tregua, demanda de temporada (21,4 M en inglés; 2,4 M en español), y Alcides Moreno, hueco (278.000 en inglés; en español, 10.500 como mucho) y ecuatoriano.
- **Los números, reservados antes de generar nada** (`375a863`), con las dos ramas ya juntas.

**Lo nuevo en el kit:**

- **La música, compuesta aquí** (`cortos/comun/sintesis.py`): una caja de música (parciales que se apagan, con su golpe de púa), cuerdas frotadas y un coro de hombres que tararea, en numpy, unos 40 s por pieza. Va cronometrada con la voz, con silencios de verdad en los
  golpes, y sin graves (0 % bajo 150 Hz). En el 48, «Noche de paz» y «Adeste fideles», que es la que cantaron los dos bandos a la vez según quien estuvo allí; en el 49, «Jingle Bells» cuando llega la Navidad. Las tres, de dominio público.
- **Dos motores de maquetas:** `trinchera.c` (las dos trincheras a escala, con su tierra de nadie, las velas que se encienden una a una y los soldados que salen) y `torre.c` (la torre, el andamio y los cables; la caída, **en tiempo real**: los
  5,9 s que tardaría con el aire, y la voz cuenta los segundos). Y `"espejo"` en `maqueta.py`: la voz dice «el izquierdo» y en pantalla caía el de la derecha.
- **Planchas que se mueven, dos más:** `vapor.py` (el humo del balde, el polvo del callejón) y `nieva.py` (la nieve detrás de la ventana del hospital y las luces del árbol), con sus líneas en `recursos/corrientes.json`, como el agua.
- **`copia()` en `comun/retoques.py`**, para lo que no se puede fundir (el marco de una ventana), y `funde()` convierte sola a 8 bits. En `papel.html`, `segun`: de quién es el dato («según la familia»).

### 9. El corto 48: «La mandaron a matarse. Y en Nochebuena…» (la tregua de Navidad, Flandes, 1914)

- 94 s, 39 escenas, voz M2. **El hilo es quién sintió vergüenza**, tachado en el segundo 7 y leído al 94 %: Adolf Hitler, cabo de veinticinco años. La pregunta: «¿Tú habrías salido sin el fusil?».
- **La canción se oye:** la voz calla y empieza «Noche de paz»; los ingleses contestan con el «Adeste fideles» y acaban los dos a la vez. Los tres disparos del capitán, la bandera, el «Gracias» y los dos del alemán vienen de quien estuvo allí.
  El fútbol, con «cuentan que»: los historiadores no se ponen de acuerdo.
- **Lo que encontró la revisión:** el `check`, que «Noche de paz» entraba 6 s antes (la primera «Noche» era «la noche del 24»), que el tercer disparo se veía 0,24 s y que «en todo el frente» no daba tiempo a leerse; el primer MP4, «CHRISTMAS» escrito
  por fuera de la sábana, los rótulos encima del revólver y del pelo del barbero, y unos soldados que cruzaban el primer plano en tres fotogramas (de ahí, `video/parpadeos.py`). Corregido y renderizado otra vez.
- **Render y entrega:** 4 min 31 s de render y 5 min 54 s con la entrega; 94,02 s, 98 MB, −14,7 LUFS, −1,9 dBTP, el bucle a 2,1 de 255, sin avisos. Transcrito a ciegas: 46 frases, acuerdo medio 1,00 y el peor 0,91.

### 10. El corto 49: «Se le cayó el andamio en el piso 47» (Alcides Moreno, Nueva York, 7 de diciembre de 2007)

- 96 s, 41 escenas, voz M2. **El hilo es lo primero que dijo**, tachado en el segundo 7 y leído al 89 %: «¿Y yo qué hice?». La pregunta: «¿Suerte o milagro?».
- **La caída va en tiempo real**, con los segundos, los pisos y su sitio en la torre. De su hermano se ven el hueco en el andamio y unas flores; de él, nunca la cara.
- **Lo que encontró la revisión:** el `check`, que «Él, del 47» tapaba la punta de la torre y el letrero del piso 47 (la cámara mira ahora 30 m más arriba y cabe entera) y que «el doble de la que tenemos» duraba 0,6 s (la pausa de después, 0,4 s más
  larga con `voz/pausas.py`, y la música, corrida lo mismo). En los fotogramas, «arreglado» escrito por fuera de la etiqueta. Y fotograma a fotograma, en el primer MP4, que Alcides pasaba de pie a agachado en uno solo: ahora se agachan los
  dos, en un cuarto de segundo. Corregido y renderizado otra vez.
- **Render y entrega:** 4 min 37 s de render y 5 min 56 s con la entrega; 96,11 s, 81 MB, −14,8 LUFS, −1,9 dBTP, el bucle a 2,8 de 255, sin avisos. Transcrito a ciegas: 52 frases, acuerdo medio 1,00 y el peor 0,93.

**Tiempos:** FLUX, de 117 a 203 s por plancha (las 22 del 49, con sus candidatas en medio, en 1 h 38 min); ampliarlas, 6 min 16 s; la torre en 3D, 8 min 28 s; cada música, unos 45 s; los clips de vapor y de nieve, un minuto entre todos.

## Siguiente paso

- **La prueba «A este hombre…» / «A esta gente…»** (supervivencia, cortos 32 a 49, 23 y 24-dic), entregados, cada uno con su `PUBLICACION.md`. Los cuatro primeros le gustaron («los vídeos quedaron muy bien») y el 46 y el 47 también
  («Que buenas historias»): Marcos Rodríguez Pantoja (`salidas/supervivencia/cortos/32-pantoja/entrega/pantoja.mp4`), Leonid Rógozov (`33-rogozov/entrega/rogozov.mp4`), Ludger Sylbaris (`34-sylbaris/entrega/sylbaris.mp4`) y el
  padre Adelir de Carli (`35-carli/entrega/carli.mp4`); los cuatro siguientes: Michael Packard (`36-packard/entrega/packard.mp4`), Wenceslao Moguel (`37-moguel/entrega/moguel.mp4`), Nicholas Alkemade
  (`38-alkemade/entrega/alkemade.mp4`) y Bobby Leach (`39-leach/entrega/leach.mp4`); los de la tercera tanda: Serguéi Krikaliov (`42-krikaliov/entrega/krikaliov.mp4`, para publicar el 25 de diciembre), Chris Lemons
  (`43-lemons/entrega/lemons.mp4`), Juan Manuel Ballestero (`44-ballestero/entrega/ballestero.mp4`) y Douglas Mawson (`45-mawson/entrega/mawson.mp4`); y, para confirmarlo, dos parejas: Louis Slotin
  (`40-slotin/entrega/slotin.mp4`, «A este hombre…») con el vuelo 243 de Aloha (`41-aloha/entrega/aloha.mp4`, «A esta gente…»), y el lago Peigneur (`46-peigneur/entrega/peigneur.mp4`, «A esta gente…») con Joe Burrus
  (`47-burrus/entrega/burrus.mp4`, «A este hombre…»); y la tercera, con fecha: la tregua de Navidad (`48-tregua/entrega/tregua.mp4`, «A esta gente…», **para el 24 de diciembre**) y Alcides Moreno
  (`49-moreno/entrega/moreno.mp4`, «A este hombre…», **para el 25**; el 42 también lleva esa fecha: separarlos unas horas). El usuario ve en sus estadísticas que se reciben mejor y quiere confirmarlo: que los publique y dé las cifras a las 48 h y a los 7 días de todos ellos, de los 24–31 y, entre
  sí, de «hombre» (40, 47 y 49) y «gente» (41, 46 y 48): qué mirar, en `CANAL.md`. En reserva, los de `CANAL.md`. **La clave de YouTube depende del entorno** (secretos de red, `www.googleapis.com`, cabecera `X-Goog-Api-Key`): la sesión
  de los 40, 41 y 46 a 49 la tenía, y la de los 32 a 39 y 42 a 45, no.
- **El repositorio sigue público** (23-dic): el usuario quiere ponerlo en privado; desde la sesión no se puede (403) y lo hace él, en Settings → General → Danger Zone → Change visibility.
- **Supervivencia, la línea nueva** (los que se arriesgaron y los que no volvieron): los cortos 24 a 29 (George Mallory, Chris McCandless, John Jones, Philippe Petit, Alex
  Honnold y John Allen Chau) le gustaron («Buen trabajo», «Exelente trabajo»); el 30, Timothy Treadwell (`salidas/supervivencia/cortos/30-treadwell/entrega/treadwell.mp4`), y el 31, Hiroo
  Onoda (`salidas/supervivencia/cortos/31-onoda/entrega/onoda.mp4`), entregados el 23-dic, cada uno con su `PUBLICACION.md`: que el usuario los vea, los publique y compare los comentarios
  por cada 1.000 vistas de los ocho con los de los de siempre, y los de los que no vuelven (24, 25, 26, 29 y 30) con los de los que vuelven (27, 28 y 31). De las medidas quedan Anatoli
  Bugorski (muchas vistas, pocos comentarios) y, con hueco, Dave Shaw; Louis Slotin ya es el corto 40. Se alternan con las de supervivencia: Ewa Wiśnierska, también medida.
- **Dos Claudes con lo mismo** (23-dic): los cortos 30, 31, 40, 41 y 46 a 49 los hizo la sesión de la rama `claude/serene-dirac-35vd10`; los 32 a 39 y los 42 a 45, la de `claude/epic-ramanujan-up1ow1`. Se separaron después del 35
  (`e2340b8`), se juntaron la tarde del 23, volvieron a ir cada una por su lado y **el 24-dic, a las 5:40 UTC, se juntaron otra vez en `claude/serene-dirac-35vd10`: es la que lo lleva todo**, hasta el corto 49. Chocaron los
  textos, dos líneas de `comun/foto.html` y un nombre: `tiembla()` es ahora de `ayuda.js`, y once plantillas que tenían la suya la llaman `sacude()`. `main` se quedó en el 29 de octubre, sin ningún canal.
- **Anuncio de producto** (fuera del repositorio, `salidas/anuncios/`): la versión final de 34 s está entregada. Siguen las
  versiones de 15 y 6 s, tres ganchos para probar y el 4:5; y, si el usuario las pasa, las fotos reales del contenido del pack.
0. **Incidentes:** que el usuario vea «No es un avión» (`salidas/incidentes/cortos/01-valentich/entrega/valentich.mp4`),
   y «El ovni Tic Tac» (`salidas/incidentes/cortos/02-tictac/entrega/tictac.mp4`), elija el nombre
   (`canales/incidentes/CANAL.md`) y los publique; los siguientes, uno con demanda probada (el Mary Celeste: 635.000 en
   español) y otro con hueco (las luces de Phoenix: 2,4 M en inglés y 18.000 en español).
   Canales nuevos: que el usuario vea los cortos (Chile en geografía; Juliane, Okene, Alvarenga, Lincoln Hall, los 33,
   Prosperi, Bågenholm, Simpson, los niños de la selva, el náufrago, la cueva de Tailandia, Apolo 13, Aron Ralston,
   Alexander Selkirk, los Andes, Yossi Ghinsberg, Poon Lim, Shackleton, Violet Jessop, el vuelo 5390, la familia Belón, Jan
   Baalsrud, Tsutomu Yamaguchi, George Mallory, Chris McCandless, John Jones, Philippe Petit, Alex Honnold,
   John Allen Chau, Timothy Treadwell, Hiroo Onoda, Marcos Rodríguez Pantoja, Leonid Rógozov, Ludger Sylbaris, Adelir de Carli,
   Louis Slotin, el vuelo 243 de Aloha, el lago Peigneur, Joe Burrus, la tregua de Navidad, Alcides Moreno, Michael Packard, Wenceslao Moguel, Nicholas Alkemade, Bobby
   Leach, Serguéi Krikaliov, Chris Lemons, Juan Manuel Ballestero y Douglas Mawson en supervivencia),
   elija los nombres y cree los dos canales de YouTube y las dos páginas de Facebook. Supervivencia: los dos colombianos no
   funcionaron (2-nov); seguir con la fórmula de los cortos 1–8 y 11–49 (historias conocidas en todo el mundo, una con hueco
   y otra con demanda probada en español, medidas en inglés y en español). **Antes de medir, la clave de YouTube en el
   entorno** (secretos de red, `www.googleapis.com`, cabecera `X-Goog-Api-Key`): en las sesiones 12 a 14 no
   estaba y en la 16 ya responde; el 17 y el 18 salieron de las candidatas ya medidas, y del 19 al 22, del dataset de
   TikTok por tema (el Titanic, «The Impossible», el tsunami: para una historia concreta, el dataset da 0 vídeos o casi). Quedan: Beck Weathers (770.000 con
   solo 7 Shorts; el Everest ya lo contó Lincoln Hall); Hugh Glass, solo contándolo como leyenda; Pedro Serrano, el
   náufrago español (383.000 vistas en un Short, 18× su canal), salió al medir a Selkirk. Medidas en la 16 y con poca
   demanda, o parecidas a una ya contada: Ada Blackjack (isla Wrangel, 1921–1923), Louis Zamperini (47 días
   en una balsa en el Pacífico, 1943; la película «Invencible») y Bethany Hamilton (el tiburón, 2003; «Soul Surfer»). Publicar y
   medir a las 48 h y a los 7 días (en YouTube, «visto frente a deslizado» y el porcentaje medio visto; las vistas,
   también con `rastreador/youtube.py canal`). Mientras, producir la semana con el mismo kit, y en cada corto
   `audio/revisar_mezcla.py` con 0 avisos antes de renderizar.
1. Rastreador: que el usuario guarde desde la app 3–5 de los vídeos del informe (o los que elija), los suba y
   desmontarlos; con eso, el vídeo 2 y cortos nuevos de 60–90 s para medir frente a los de 50 s. Repetir el mapa cada
   mes (`tiktok.py extraer` del mes nuevo) y los Shorts cada semana.
2. Que el usuario vea los cortos 7–9 de BFM (Ford, Coca-Cola y Kodak, en `salidas/businessformen/cortos/*/entrega/`)
   y el vídeo 1 completo, y diga qué cambiar o si se suben así. Al publicar, comparar su retención con la de los 4–6:
   misma receta, con la imagen a pantalla completa, menos efectos y la música más baja.
   **La nueva receta** (31-oct): la voz M2, sin música y solo efectos. La estrenó el Ford m2, que «se movió más»; la
   llevan las versiones m2 de Coca-Cola y Kodak y, de serie, los cortos 10–12 (McDonald's, Post-it y Blockbuster).
   Publicarlos y comparar su retención con la de los 7–9 m2; los siguientes, igual (`recursos/modelo-voz` y el sonido
   en su `montaje.py`).
3. El vídeo 2 del canal con el mismo kit: tema, guion con historias reales y datos contrastados, y producción de una
   vez, midiendo cuánto tarda de principio a fin.
4. Si se retoma Anticitera: revisar el III (ya montado) y del IV al VIII con las mismas reglas, y unir con `unir.sh`
   (en `renders/` solo están la apertura y los capítulos I y II nuevos; renderiza lo que falte).

## Primera idea de montaje (sustituida)

Antes del nuevo rumbo se pensó en montar con ffmpeg (movimiento lento sobre cada imagen, fundidos y
subtítulos). Se queda como referencia; el montaje se hará con HyperFrames. Propuesta original para un `montar.py`:

1. **Guion.** Claude lo escribe a partir del prompt, en un `guion.json` con el título y las escenas:
   `{"narracion": "...", "imagen": "prompt en inglés", "pausa": 0.8}`.
2. **Voz.** `narrar.py --guion` da `narracion.wav` y los tiempos; de ahí sale cuánto dura cada escena.
3. **Imágenes.** `generar.py --lote` a 768 × 432 (53 s cada una) o 1024 × 576. Un vídeo de 10 min con
   una imagen cada 15 s son 40 imágenes, unos 35 min. Para un borrador rápido, SDXS.
4. **Música y mezcla.** `musica.py --duracion` con la duración total y después `mezclar.py`.
5. **Montaje.** Cada imagen con un movimiento lento de cámara (zoom y paneo, el «efecto Ken Burns»),
   fundidos entre escenas, subtítulos sacados de los tiempos de la narración y un título al principio
   con `plantilla_titulo.html`.
6. **Velocidad.** Para vídeos largos, montar con filtros de ffmpeg en vez de pintar cada cuadro en el
   navegador: el render en canvas cuesta unos 3,6 s por segundo de vídeo a 720p30, demasiado para
   10 minutos.
7. **Opcional.** Escalar las imágenes a 1080p: FastSD trae `--upscale` (EDSR) y stable-diffusion.cpp, ESRGAN.

Antes de construirlo, preguntar al usuario: duración típica, formato (16:9 o 9:16), si lleva
subtítulos, estilo visual y voz.
