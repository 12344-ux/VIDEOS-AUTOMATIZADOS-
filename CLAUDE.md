# Contexto para Claude

Proyecto: **vídeos largos a partir de un prompt**, generados en local en la CPU de la sesión (voz,
imágenes, música y montaje), sin GPU ni servicios externos. El estado de cada pieza está en el
README; lo hecho, lo decidido y lo pendiente, en `docs/bitacora.md`.

## Rumbo actual

**El primer canal es BusinessForMen**, en español: negocios (gestión empresarial, administración de recursos,
organización interna, branding, marketing digital, negociación, éxito empresarial) para un público sobre todo
masculino que quiere hacerse un caballero profesional con mentalidad de negocios. La marca tiene que sentirse
**premium**: un rojo propio (no un rojo típico) y negro. No es un documental, salvo que el tema lo pida, y los vídeos
no llevan capítulos: un solo hilo, la esencia. Tono: rigor, elegancia y ética, nunca el discurso «alfa».
**Regla del canal: SE DEBE ENTENDER. Si no se entiende, no comunica.** Edición **«HIPER PRO»** (término del usuario:
de estudio, de agencia, de élite): si hablamos de éxito, predicamos con el ejemplo. Anticitera (`videos/anticitera/`)
quedó en pausa; su motor y su kit se reutilizan. Además de los vídeos largos, el canal tiene **cortos verticales** para
Reels, TikTok y Facebook (`canales/businessformen/cortos/`, con sus reglas en su README): el mismo archivo para las tres
apps, sin logos de ninguna ni «sígueme», gancho en el fotograma 0 y final en bucle. Mismo método de trabajo y mismas licencias hasta que el usuario
avise de que se monetiza (entonces, música e imágenes con licencia comercial).

**Edición de nivel agencia, no «imagen + voz».** Lo que pasa en pantalla (cuándo, dónde, cómo, efectos,
gráficos, ritmo, sonido) tiene que ser de agencia de branding: cada plano enseña lo que dice la voz, en la palabra que
lo dice. Las imágenes generadas son material de apoyo. Motor: HyperFrames + GSAP (ver `docs/investigacion-edicion.md`),
ya instalado y medido. El estilo A, editorial cinematográfico (`estilos/estilo-a`, `docs/estilo.md`), fue el de
Anticitera; el de BusinessForMen sale de las pruebas de marca de `canales/businessformen/marca/`.
Para trabajar con HyperFrames, leer antes sus guías en
`~/herramientas-videos/hyperframes/node_modules/hyperframes/dist/skills/` (`hyperframes/SKILL.md` y
`references/`: motion, sound, look, review, format, runtimes) y `estilos/README.md`.

**Rastreador de nichos** (`rastreador/`, con su README): antes de elegir un tema, medirlo. El mapa de TikTok en español
sale de un dataset público de 5.600 M de vídeos (CC BY-NC, solo uso no comercial); los Shorts atípicos, de la API de
YouTube (la clave la pone el proxy del entorno); y el porqué de un vídeo, de `desmontar.py` sobre un archivo que sube el
usuario. Los informes, en `rastreador/informes/`.

**Dos canales de prueba** (desde el 31-oct-2026, una semana): **geografía** con mapas animados (`canales/geografia/`,
voz F4) e **historias reales de supervivencia** (`canales/supervivencia/`, voz M2), cada uno con su canal de Shorts y su
página de Reels de Facebook. Los eligió el usuario con el informe del rastreador. Cortos de 60–90 s, guiones sencillos
pero intrigantes y la retención de `canales/RETENCION.md`; se montan con el kit de BusinessForMen y la marca de cada
canal (`montar.py --canal`, `canales/preparar-corto.sh`). Las historias reales, con los datos contrastados y sin
inventar lo que las fuentes no dicen. **La audiencia de supervivencia** (1-nov): más del 50 % de Colombia y de 50–60 años.
Los dos cortos colombianos (9 y 10) **no funcionaron** (2-nov): se vuelve a la fórmula de los cortos 1–8, historias conocidas
en todo el mundo medidas en inglés y en español, una con hueco y otra con demanda probada (ver `canales/supervivencia/CANAL.md`).
**Línea nueva** (22-dic, la pidió el usuario): además de los que sobreviven, los que se arriesgaron sin necesidad y los que no
volvieron. Medido: en español dan más del doble de comentarios (0,57 por 1.000 vistas frente a 0,26). Mismo estilo; nunca el
cuerpo ni burla, y se cierra con una pregunta («¿Valió la pena?»). Hechos: George Mallory (corto 24, el hueco), Chris
McCandless (corto 25, la demanda probada), John Jones en la cueva Nutty Putty (corto 26), John Allen Chau en Sentinel del Norte (corto 29), Timothy Treadwell entre
osos (corto 30) y, de los que volvieron, Philippe Petit entre las Torres Gemelas (corto 27), Alex Honnold en El Capitán (corto 28) y Hiroo Onoda, el soldado que siguió
en guerra 29 años (corto 31); reglas y candidatas, en su `CANAL.md`.
**En prueba, el arranque «A este hombre…»** (23-dic, el usuario vio que se recibe mejor): cortos 32 a 39, con su plantilla y lo medido en `CANAL.md`; los
cuatro primeros le gustaron («quedaron muy bien») y pidió otros cuatro (36 a 39) y cuatro más (42 a 45). Y, para confirmarlo, el 40 («A este hombre…», Louis Slotin y el núcleo del demonio) y el 41 («A esta gente…», el vuelo 243 de Aloha); después,
otra pareja: el 46 («A esta gente…», el lago Peigneur, contado desde la mina) y el 47 («A este hombre…», el mago Joe Burrus), que también le gustó («Que buenas historias»), y la tercera, con fecha: el 48 («A esta gente…», la tregua de Navidad de 1914, para el 24 de diciembre) y el 49 («A este hombre…», Alcides Moreno, que cayó del piso 47, para el 25). Al publicarlos, compararlos con los
24–31, y «hombre» con «gente», antes de seguir por ahí. **Con dos sesiones a la vez, antes de numerar un corto se mira la otra rama** (`git fetch origin`) y se vuelve a mirar antes de generar nada: los 40 y 41 se
empezaron como 36 y 37, y los 46 y 47, como 42 y 43 (la otra sesión reservó del 42 al 45 once minutos después de mirar). La que tenga permiso para subir, que reserve los suyos con un commit en `CANAL.md`, como hizo ella.

**Tercer canal, de incidentes sin resolver** (3-nov, `canales/incidentes/`, voz M5): lo pidió el usuario para «atraer a más
población»: casos reales y extraños que nadie ha explicado (un avistamiento, una desaparición), como expedientes numerados.
Mismas reglas de retención y de sonido; las hipótesis se cuentan como preguntas, sin afirmar lo que no se sabe (ver su
`CANAL.md`). El primero, Frederick Valentich («No es un avión»).

## Al empezar una sesión

1. Lee `README.md` y `docs/bitacora.md`.
2. Ejecuta `./instalar.sh comprobar`. Si falta algo, lanza `./instalar.sh` en segundo plano
   (5–10 min en una máquina nueva) y avanza mientras con lo que no dependa de él. Si ya está todo (la
   sesión se ha reanudado), lanza `./instalar.sh precargar` en segundo plano (6–16 min): la primera
   lectura de cada archivo va a 10–40 MB/s y, sin precargar, FLUX tardó 11 min en cargar. Mientras precarga, el disco
   va tan lento que la voz tarda 10 veces más y hasta la API de YouTube se agota: medir y generar al terminar.
3. Retoma por «Siguiente paso» de la bitácora, salvo que el usuario pida otra cosa. Si abre un chat
   nuevo para seguir, confirma en pocas líneas dónde lo dejamos antes de empezar.
4. Al terminar algo importante, añádelo a la bitácora: fecha, qué se hizo, qué se midió, qué se decidió.

## Preferencias del usuario

- Escribe en español. Prefiere resultados probados a listas de opciones: prueba, mide y enseña.
- Lo que se crea se queda en la sesión salvo que diga otra cosa: no publicar artefactos ni subir
  nada a otros sitios. Commits y push, solo a este repositorio y cuando lo pida.
- **Este repositorio es público.** Nada de otros proyectos suyos ni datos personales aquí.
- Uso no comercial, de momento. Si cambia, preferir modelos Apache 2.0 (FLUX.2 klein 4B).
- Imágenes: busca «representaciones bastante asemejadas a lo real y que se entienda lo que son»;
  no hace falta fotorrealismo.
- Quiere edición «de élite»: aplicar el oficio de `docs/investigacion-edicion.md` (curvas según el papel,
  títulos quietos al aterrizar, transiciones con causa, tiempos de lectura) y revisar como un director exigente.
- Voz: **Supertonic-3 M1** (masculina, español neutro), la predeterminada de `voz/narrar.py` y la de los vídeos largos de
  BusinessForMen. **Los cortos de BFM, desde el 10, van con la M2** de supervivencia, sin música y solo con efectos (la
  «nueva receta»: el Ford m2 «se movió más» y el usuario la pidió para los cortos nuevos; ver la regla 12 del README de
  los cortos). Segunda
  voz: Piper `es_AR-daniela-high` (femenina, acento argentino). Más adelante quiere varios canales de
  nichos distintos, cada uno con su voz: el sistema debe dejar elegir la voz por canal.
- **Todo vídeo con voz de Supertonic avisa de que está generada por máquina** (descripción o rótulo):
  lo exige su licencia Open RAIL-M. MusicGen, además, solo vale para uso no comercial. **Para anuncios y todo lo que se
  monetice, la música sale de ACE-Step 1.5** (MIT, `./instalar.sh musica`; el usuario lo autorizó el 13-nov-2026).
- Le gustó descubrir herramientas investigando repositorios públicos de GitHub y Hugging Face.
  Ante un problema nuevo, buscar primero qué existe y qué está al día.

## El entorno (comprobado el 29-oct-2026)

- 4 núcleos, 15 GB de RAM, unos 30 GB de disco, sin GPU. **La CPU cambia entre sesiones**: en la 1, un
  Xeon a 2,1 GHz con AMX; en la 2, un Cascade Lake a 2,8 GHz sin AMX, con FLUX 2,4 veces más lento
  (328 s por imagen a 1280 × 720). Mira `lscpu` al empezar y no compares tiempos entre máquinas distintas.
- **OpenVINO aprovecha esta CPU**: el mismo FLUX.2 klein fue 8 veces más rápido con FastSD CPU
  (OpenVINO) que con stable-diffusion.cpp. Para imágenes, FastSD CPU.
- Red: Hugging Face (y su CDN `*.hf.co`), PyPI, download.pytorch.org, storage.openvinotoolkit.org,
  `raw.githubusercontent.com`, git de GitHub, npm/jsDelivr y los paquetes de Ubuntu (`apt-get`). La web de github.com devuelve 403:
  los README se leen con `curl` a `raw.githubusercontent.com`. WebFetch no llega a sitios fuera de
  la lista permitida; WebSearch sí funciona. En la sesión 5 llegaban también YouTube (web, RSS y la API, con clave),
  TikTok, Instagram, la Graph API de Meta y el RSS de Google Trends; Reddit daba 403 y la API de GitHub está cerrada
  para la sesión (la fecha del último commit de un repositorio, con `git clone --filter=blob:none --no-checkout`).
- Instalado de serie: python3.11 (lo necesita FastSD), python3.13, uv, gcc y cmake, ffmpeg, Node 22,
  Playwright con Chromium y fuentes Inter.
- El control de seguridad bloquea descargar y ejecutar código de terceros que el usuario no haya
  pedido explícitamente. Autorizó FastSD CPU, stable-diffusion.cpp y Piper, y para las pruebas de estilo
  «instalar lo que necesites»: HyperFrames y los modelos de apoyo, que es lo que instala `instalar.sh`.
  Para cualquier herramienta nueva, pedirle permiso antes. El mismo control para un `rm` con la ruta hecha de variables
  (`"$I/$n.jpg"`): se escribe `"${I:?}/${n:?}.jpg"` o la ruta entera.
- Sonido: BigSoundBank (CC0) llega; Freesound y Pixabay dan 403, la API de Wikimedia 429 y la búsqueda
  de Openverse no responde. Node no usa el proxy por su cuenta: `NODE_USE_ENV_PROXY=1` (lo pone `video/hf.sh`).
- Cada sesión es una máquina nueva: lo que no esté en este repositorio se pierde.
- **La red depende del entorno en que arranca la sesión.** La 12 (6-nov) empezó en «Default», sin dominios: Hugging Face
  daba 403 y no se instalaba nada. Se creó el entorno personal «VIDEOS-AUTOMATIZADOS-» con la lista exacta de dominios
  (`docs/entorno.md`). Si `./instalar.sh` se para con «No llego a huggingface.co», mirar el entorno antes que nada. La clave
  de YouTube no se puede guardar desde el formulario de credenciales (solo `Authorization: Bearer`, que Google rechaza): la
  pone el usuario en los secretos de red del entorno, cabecera `X-Goog-Api-Key`.

## Trampas conocidas

- La API propia de FastSD devuelve JPEG con pérdida. Por eso existe `imagen/servidor.py`, que guarda PNG.
- Nada de disfrazar peticiones con un User-Agent de navegador: el control de seguridad lo para («Bot Check
  Circumvention»). Para datos de plataformas, fuentes públicas u oficiales (RSS, APIs con clave, datasets).
- Bajar vídeos de YouTube o TikTok desde aquí no funciona: YouTube pide «Sign in to confirm you're not a bot» y da 403
  al vídeo; TikTok rechaza la petición. No se esquiva (cookies, proxys): el usuario guarda el vídeo y lo sube.
- La API de YouTube con `order=viewCount` no hace caso de `relevanceLanguage` (devuelve lo más visto del mundo): buscar
  por relevancia y filtrar por el idioma declarado. La clave va como secreto del entorno en la cabecera
  `X-Goog-Api-Key`; como `Authorization: Bearer` Google responde 401. Además de las 10.000 unidades, corta las búsquedas
  por número al día (429 «Search Queries per day»; el 3-nov, tras unas 25 en una tarde más las del rastreador): las
  búsquedas, lo primero. Leer vídeos, canales y comentarios (1 unidad) sigue funcionando; se renueva a medianoche de
  California (las 8:00 UTC).
- DuckDB baja sus extensiones por http sin proxy y falla: `instalar.sh rastreador` baja httpfs por https. DuckDB 2.0
  pide `lambda x: …` en vez de `x -> …`, y `con.execute(…).fetchone()` (las relaciones ya no tienen `fetchone`).
- El dataset de TikTok mide cada mes en otro momento (agosto, más tarde y con menos vídeos recientes): no comparar
  cifras absolutas entre meses, solo cuotas y aciertos relativos.
- El servidor de imágenes escucha en `127.0.0.1:8124` y ocupa 5–12 GB de RAM con el modelo cargado (12 GB con FLUX.3 en la CPU sin AMX).
  `python3 imagen/generar.py --parar` lo apaga.
- Cambiar de modelo en el servidor obliga a cargarlo otra vez (8–95 s).
- SDXS solo da buen resultado a 512 × 512. FLUX acepta cualquier múltiplo de 16.
- FLUX toma los prompts al pie de la letra: «small gold rings» llenó un bolso de anillas. Y la época hay que describirla
  prenda a prenda: «early 1700s uniforms» dio soldados de la Primera Guerra Mundial; «black tricorn hats, long blue coats»,
  los de 1705. Tampoco cuenta bien ni conoce los modelos: «four bright lights» salieron seis en dos columnas, y «Cessna 182»,
  un biplano o un ala baja (hay que decir «exactly four… in one horizontal row» y «high-wing, the wing on top of the cabin»).
  Un avión concreto se dibuja en SVG a escala de sus planos, encima del cielo (el B-29 del corto 23, `escenas/avion.html`).
  «Exactly four… in single file» volvió a dar cinco o seis; en una fila horizontal, cuatro. Y no hace caso del «without»:
  «turboprop airliner without wings» dibujó las alas y las hélices bajo el rótulo «Sin alas». Se describe lo que se ve («a
  bare smooth tube with only short jagged stubs where the wings were torn off»).
  «Seen from behind» no basta con una mujer sentada con un bebé en brazos (la sacó de cara dos veces de dos): de lejos y en
  silueta. Un barco que se hunde no lo dibuja («listing and sinking», ni «its bow already under the water»: navega o evacúa).
  Y «buff funnels» dio las chimeneas rojas de la Cunard: «pale buff yellow funnels with black tops».
  A un hombre tumbado en una camilla, un trineo o una cama le pone cara aunque el prompt la tape («completely wrapped in furs
  with his head covered», tres veces de tres): desde lo alto y de lejos, o la escena vacía (la cama con muletas). Y lo que
  pinta del cuerpo puede contradecir la historia: los pies vendados de quien se cortó nueve dedos salieron con los diez.
  Para que cuente bien a la gente, el total y uno a uno: «one woman and three small children» dio cuatro niños; «exactly four
  people standing in one horizontal row: one tall woman, two little girls and one very small boy», los tres.
  Un funámbulo casi nunca le sale (falló en cinco planchas de seis): pone dos hombres, uno flotando, lo cuelga de unas cuerdas o le pasa el cable por encima del zapato. Con el
  resto de la plancha bien, se retoca en 1 s (`recortes.py` del corto 27): lo que sobra se borra con el cielo o los árboles de al lado, y el cable y la vara se dibujan.
  La gente lejana, con su tamaño puesto: «tiny silhouettes… very far away» salió de 36 px de 1.920 (en un móvil no se ve); «each one about one sixth of the picture height», bien. A
  quien escala sin nada le cuelga un arnés, anillas o cordinos: se describe el cuerpo («stretched like a star… both feet and both legs clearly visible») y lo que sobre se borra.
  Y en una escena antigua cuela cosas de ahora (en 1880, una lancha a motor, dos bolas de radar y niños en pantalón corto): se mira a tamaño real, esquina a esquina, antes de ampliar.
  Una mano que sostiene algo plano (una foto) salió como un puño bajo la manga: el objeto, en el suelo o en la mesa. Una silueta «with a field cap and a long rifle» salió con sombrero de ala y fusil de asalto
  (en Colombia, un guerrillero): la prenda, descrita entera («a field cap with cloth neck flaps that hang down to his shoulders»). Y mirar qué parece cada cosa: la antena de un teléfono por satélite era el cañón de un
  rifle a la espalda de quien iba sin armas. Lo que sobra delante de niebla o de un cielo en degradado se tapa con lo de al lado **fundido por gradientes** (`funde()`, `recortes.py` del corto 31); copiado a secas, el parche se nota.
  La misma descripción no da siempre a la misma persona («short blond hair»: nueve con el pelo revuelto y uno casi rapado): juntar en una hoja todas las planchas del protagonista antes de ampliar.
  Duplica a quien acompaña (el padre salió con dos hijos delante y el pastor, con dos niños): «exactly two people in the whole image: one old man and one single small boy», y el sitio de cada uno. El animal
  que tira de un carro que se aleja sale mirando a la cámara (que tire una persona), y un circo de 1903 llevaba altavoces, focos y un hombre con polo: «lit only by many hanging oil lanterns» y la silueta a contraluz.
  Una comparación también la dibuja: «lie flat on the water like wet leaves» llenó el mar de hojas de otoño. Y unos globos «on the water» salieron volando: «shrunken wrinkled deflated… half submerged».
  Las manos, a tamaño real: una palma abierta con monedas salió con un dedo partido en dos y una mano alzada, con tres (mejor las monedas en la mesa); dos guantes que se buscan bajo el agua, con siete y seis dedos (lo que sobra, por el agua de al lado: `agua()`, `recortes.py` del corto 43). A contraluz también viste: el que aullaba a la luna llevaba camiseta,
  vaqueros y zapatillas («descalzo», decía la voz), y se dejó en silueta negra (`silueta()`, `recortes.py` del corto 32). Y si tiene cara, se la inventa: «his head thrown back» giró hacia la cámara a quien iba de espaldas.
  Una caja transparente que «stands on green grass» salió de pie, como una ducha: «lies flat on short green grass… only knee high». Y un puño visto por un hueco de la tierra, como una mano cortada: los golpes desde dentro se cuentan
  desde fuera (los de arriba, quietos con las palas, y la tierra que salta).
  Un barril de acero «like a small boiler» salió abierto, como un tubo: «like a small sealed boiler, both ends closed by flat round riveted steel lids». Una cáscara de naranja, de naranja por los dos lados, como un plástico: «its outer side bright orange with small pores, its inner side pale white and spongy».
  Un martillo solo, deforme y con dos mangos: descrito pieza a pieza («a plain square iron head and a long straight wooden handle») y con el sitio de la mano. Y en 1911 una mujer salió mirando un teléfono móvil (`recortes.py` del corto 39). Unos pies «seen straight from above», con cuatro piernas: en primera persona
  («first person view of a man who sits on deep snow and looks down at his own stretched out legs»), bien. Una argolla, un mosquetón: «one single plain thick shiny steel ring, a perfect circle».
  También salió un buzo con tres piernas, el mismo hombre con mangas en una plancha y sin ellas en la siguiente, y una plancha con dos franjas negras, como una película: los tres se arreglan en 1 s (`recortes.py`
  del corto 36), sin volver a generar.
  Bajo el agua asoma la superficie, con olas y luz de día, aunque la escena esté a cien metros (cinco de 19 planchas del corto 43): se apaga en 1 s (`sin_superficie()`, y `a_oscuras()` si por arriba baja un
  cable, `recortes.py` de ese corto). Y antes de borrar un brazo de más, mirar si sirve: el tercero del buzo de la pantalla se recortó y se mueve justo cuando la voz dice que mueve la mano (`escenas/pantalla.html`).
  Las letras que inventa en un aparato (la marca, la fecha) se borran en 1 s con `borra_letras()` (`recortes.py` del corto 35), y la pantalla en blanco se rellena en la plantilla.
  Un objeto a medio abrir lo rompe: «a metal ball made of two halves that do not touch» salió con boquetes en cuatro de seis; mejor «cut exactly in two equal halves by one straight clean horizontal cut, like an open clam», y lo
  que falte se rehace en segundos (`rellena()` de `cortos/comun/retoque.py`: el hueco, con los colores de su borde; ver `gancho()` y `manos()`, `recortes.py` del corto 40). Un avión sin techo, visto desde dentro, sacó un mástil y su propia cola al final del pasillo, y otra vez, el techo puesto: el cielo se pinta después (`techo()` y
  `viento()`, `recortes.py` del corto 41). Un cinturón de avión sale como un arnés de carreras: «one single wide grey belt runs straight across the hips in one horizontal line from the left edge to the right edge». Si alguien sujeta a otro,
  se dice por dónde («firmly holds her forearm»; con «by the back of her uniform» las manos cayeron donde no deben). Y **la misma semilla con solo un detalle del texto cambiado** (el peinado) repite la composición.
- **En vertical, el sujeto de la plancha va por encima del subtítulo** (que ocupa del 61 al 69 % del alto): en el corto 25, cinco de 18 lo
  tenían justo detrás (el autobús, el arroz, las cabezas). FLUX hace caso de «all of them in the upper half of the frame … the whole lower half
  of the frame is only empty dark wooden planks». Si la plancha ya está hecha: un plano cercano (bloque «cercas»), estirar el suelo por abajo
  (`recortes.py` del corto 25) o subirla entera y seguir el suelo en espejo (`esposado()`, corto 27). Y si lleva texto escrito encima, pedir el papel en blanco, de frente y grande.
  **Eso vale para objetos vistos desde arriba, no para paisajes**: «in the upper half of the frame, the lower third is only snow» sacó tres planchas de 17
  partidas en dos escenas (la familia arriba y otro amanecer debajo; una mujer con la banda de abajo en otro tono; una losa con montañas al pie). Con
  un paisaje se pide una composición natural: «full body in the middle distance… a wide empty foreground of wet cobblestones, one single scene».
  Y lo que se tapa no se nombra: «closes a small hole» dibujó el agujero en la losa.
  **Aun así pasa** (siete de 19 planchas del corto 44): se arregla sin volver a generar, con `origen='50% 100%'` y un zoom de 1,35–1,45 en `foto.html` si por abajo sobra suelo o agua, o con `sube()` de
  `canales/supervivencia/cortos/comun/retoques.py`, que sube la escena 100–150 px y estira el primer plano. Ahí están también `borra()` (letras inventadas, cosas pequeñas), `quita()` (una pieza grande: la luz sale del borde y la textura, de al lado; lo que toca, en `ajeno`, para que no manche), `funde()` y `a_contraluz()`.
- **Más de FLUX, de los cortos 48 y 49:** quien lleva la gorra «en la mano» sale con ella y con otra puesta; sobre una mesa de 1914 puso un teléfono de teclas y un bolígrafo; un balón «alto en el aire» salió ovalado y, pedido
  «perfectly round like a globe», del tamaño de un coche: se recorta, se pinta el cielo de detrás y vuela de verdad (`balon()` y `escenas/balon.html`, corto 48). El humo o el fuego de un disparo ya están en la plancha antes de que suene:
  se pinta el «antes» a partir de la misma imagen en 1 s (`canones()`, a la luz de la luna) y se corta a la buena con el golpe. «Exactly one person» en un andamio dio dos: se dice qué hay en el resto («the rest of the platform is an
  empty clean metal floor»). Una cama con «a high white blanket», una sábana en pie, como un fantasma: el que duerme en el hospital se cuenta con el gotero delante de la ventana. «A white plaster on his hand», una escayola deforme: «a plain
  white paper hospital band around his bare wrist». Y lo que explica la escena siguiente (que ella se pasa la mano de él por la cara) se comprueba en la plancha: la primera era muy bonita y no se veía.
- **La plancha de la revelación, nunca detrás de la ficha tachada**: en el corto 44 se veía el barco 38 s antes de contarlo. Ahí va el mismo sitio, vacío.
- Mover un entorno virtual rompe sus ejecutables (las rutas van escritas dentro); usar `env/bin/python -m ...`.
- La CPU tiene 4 núcleos: no medir tiempos mientras corre otra cosa pesada.
- Cada comando va en su grupo de planificación (`sched_autogroup`): `nice` no le quita prioridad frente a otro comando, y una prueba
  suelta se come la mitad de la CPU de FLUX. Para que un render largo use solo lo que sobra, `echo 19 > /proc/self/autogroup` al
  empezar su comando: con FLUX en marcha, un vuelo del Everest siguió avanzando con 1 núcleo de los 4.
  Y al revés: con otra cosa pesada a prioridad normal, FLUX pierde mucho más que su parte (de 110 a 220–250 s por plancha). Lo pesado, de uno en uno. Ni con autogroup 19: ampliando
  con EDSR de fondo, cada plancha pasó de 115 a 165 s (sus hilos van clavados uno por núcleo y se esperan entre sí). A veces la máquina va así de lenta sin nada más en marcha.
  Para parar FLUX un rato sin perder el lote: `imagen/en-pausa.sh <comando>` (lo para, ejecuta el comando y lo reanuda; el lote espera hasta una hora).
  No lanzar otro lote mientras está parado: `generar.py` cree que no hay servidor, intenta arrancar otro y acaba en segundos sin una sola imagen.
  Al cortar un lote (las 2 h de plazo), el servidor acaba y guarda la plancha que tenía a medias: esperar a su PNG antes de relanzarlo, o se hace dos veces.
- Para esperar a procesos largos, usar tareas en segundo plano y Monitor, no `sleep`. Una tarea en segundo plano sin
  plazo se corta a los 30 min (cortó un lote de FLUX en la sesión 11): para lotes y renders largos, plazo de 2 h.
- No cargar otro modelo (BiRefNet, MusicGen, dos pasadas seguidas de EDSR) con el servidor de imágenes encendido: se acaba
  la RAM y el sistema lo mata, con el lote a medias. Apagarlo antes. Tampoco dos `check` de HyperFrames a la vez (cada uno abre su Chromium): en la sesión 17 el sistema mató el servidor.
- FLUX escribe letras inventadas si el prompt habla de «espacio para un título»: describir solo la zona
  vacía y añadir «no text».
- HyperFrames: el desenfoque de movimiento se sale de las máscaras (`overflow: hidden`); `check` da falsos
  avisos de contraste con fondos escalados o recortados y con la palabra resaltada del subtítulo a medio pasar a la
  siguiente, pero no siempre es falso: en el gancho del Tic Tac el subtítulo blanco caía sobre espuma blanca (mirar
  siempre el fotograma); `media-treatment --apply` añade `data-hf-id` a todo
  el HTML. Detalles en `estilos/README.md`.
- Piper no da el mismo audio dos veces (tiene ruido aleatorio): los tiempos varían hasta 50 ms entre
  ejecuciones. Generar la narración una vez y cronometrar la composición sobre ese archivo.
- Un render en segundo plano se lanza con el binario de HyperFrames directamente; con `nohup` a través de
  `video/hf.sh` se canceló (`render_cancelled_parent_exited`).
- El WebGL del render va por software: cada muestra de textura cuesta. El shader de las planchas tomaba
  16 muestras por píxel también sin desenfoque y el render tardaba el doble.
- `video/hf.sh` usa llvmpipe de Mesa para el WebGL (si está el EGL de Mesa, que pone `./instalar.sh
  edicion`) y deja el texto y la composición en la CPU con `video/chrome-llvmpipe.sh`: con todo en llvmpipe
  (`--browser-gpu` a secas) el texto va un 45 % más lento. El grano sale con otro dibujo que con
  SwiftShader; `HF_SWIFTSHADER=1` vuelve a SwiftShader.
- La calibración automática de HyperFrames elige a veces 1 Chromium (mide un primer cuadro lento):
  `hf.sh` pone 2 por cada 4 núcleos; con 3 o 4 no mejora.
- No recomprimir lo renderizado: render con `--quality high --crf 20` (preset fast, la misma calidad que
  medium y un 10 % más rápido) y `video/entregar.sh … copiar`. Recomprimir 9 min con preset slow eran
  unos 40 min, y con peor calidad.
- Una narración larga se alinea frase a frase (`voz/alinear.py --frases`, lo hace `narrar.py`): entera,
  la atención de wav2vec2 no cabe en la RAM.
- MusicGen rinde más en lote: varias piezas en una sola llamada (4 a la vez, 1,7 veces más rápido). Con
  pistas de 30 s es mucho más lento que extrapolando desde 10 s: 2 a la vez tardaron 573 s.
- Para esperar a que acabe un proceso, no usar `pgrep -f` con un texto que también aparece en el propio
  bucle de espera: se encuentra a sí mismo y no termina nunca.
- Cargar cada modelo una vez por trabajo: voz y música antes que FLUX, o después de todo el lote de planchas.
- Para mirar otra rama, `git fetch origin <rama>` a secas: con `--depth 1`, el historial local se queda recortado (`git log` pasó de 93 a 10 commits; vuelve con
  `git fetch --unshallow origin <tu rama>`).
- No editar un guion de bash mientras se ejecuta: bash lo lee sobre la marcha y falla (pasó con
  `preparar-apertura.sh`). Esperar a que acabe, o escribir el nuevo aparte y ponerlo con `mv` (el que corre sigue con el viejo).
- Supertonic da ya siempre la misma voz (semilla por frase en `voz/supertonic_frases.py`). Para encajar una toma
  nueva en una composición ya cronometrada, `voz/ajustar.py` (anclas en palabras; tramos de menos de un 5 %).
- Kit de vídeos largos (`videos/anticitera/kit/`): los montajes se anclan a palabras con `w("palabra", n)`; si la
  palabra sale más de una vez, `montar.py` lo avisa y hay que elegir la aparición. El de los cortos (`canales/businessformen/kit/montar.py`) también,
  desde el 1-nov, y con frases: `w('Su familia')` cogía «una despedida a su familia» y la escena entraba 13 s antes
  (`n=1` explícito calla el aviso). También avisa de las anclas de los rótulos (`["palabra", n, …]`) que caen fuera de
  su escena: «Años después» cogía «29 años» y se montaba encima de otro rótulo. De los `w()` escritos dentro de una plantilla no
  avisaba nadie: con una palabra repetida, la escena entera sale a destiempo (`tres_km.html`, corto 23). Y si cae **antes** de la escena, el tiempo es
  negativo y GSAP corre todas las animaciones ya puestas: no se ve ninguna (el «6» del corto 26). Desde el 22-dic, `ayuda.js` lo avisa y el
  `check` lo enseña (`console_warning`), pero solo el primero de todo el vídeo: arreglado uno, se pasa otra vez (en el 45 había tres). Al rehacer la voz con otra frase, las apariciones cambian de número: la ballena del corto 36 se veía dos
  segundos antes de «boca», y lo cazó el `check` con las planchas provisionales, antes de renderizar. Las etiquetas en versalitas
  ocupan unos 46 px por letra: junto a un dibujo, de 16 letras como mucho.
- HyperFrames toma cada HTML con `data-composition-id` de la raíz de un proyecto por otra composición
  (`multiple_root_compositions`): las plantillas, fuera (ver `canales/businessformen/marca/plantillas/`).
- En una subcomposición de HyperFrames el CSS queda encerrado bajo `[data-composition-id="…"]`: la raíz de la
  plantilla no puede llevar estilos (`subcomposition_root_styled_by_class`); va un contenedor interior. Ver
  `canales/businessformen/kit/README.md`.
- MusicGen ignora «no sub bass»: «pulse», «driving electronic» y las cuerdas punteadas salieron con el 71–99 % de la
  energía bajo 150 Hz. Funcionaron las cuerdas frotadas en ostinato con marimba (sesión 3; en la 7, la misma idea dio el
  98 %) y, dos veces de dos en la sesión 7, «solo piano and high strings» (6 y 7 %). Pedir varias candidatas y medir.
- Los golpes `impact-bass` de HyperFrames son subgrave puro y, a volumen 0,3–0,4, suben 5 LU por encima de la voz:
  entregar con `GRAVES=-20 PICO=-2 video/entregar.sh … -15 copiar` (comprime bajo 120 Hz sin recodificar el vídeo).
- Medir los graves de cada pieza de MusicGen antes de usarla (`audio/graves.py`): dos salieron con el 65–98 % de la
  energía bajo 150 Hz, que en un móvil no suena (ver la bitácora, sesión 3). La misma descripción con otra semilla
  puede salir con el 0 % o con el 85 %. Y mirar su energía por tramos: algunas se apagan a los 15–25 s.
- ACE-Step 1.5 (`~/herramientas-videos/acestep.cpp`): `ace-lm` acepta una sola petición (`--request` con varias falla sin
  decir por qué); `ace-synth` sí acepta varias, pero en lote no gana tiempo (3 piezas de 34 s en 656 s). Con `lm_model` o
  `synth_model` puestos por nombre no encuentra el modelo: dejarlos vacíos (coge el único que hay). Instrumental:
  `"lyrics": "[Instrumental]"` con bpm, duración, tonalidad y compás puestos (así el LM no rellena nada). Salen bucles de
  frases de 8 s sin estructura propia y con el 65–85 % de la energía bajo 150 Hz: ecualizar, y la estructura (entrada,
  golpe, final) se hace en la edición, cuadrando un primer tiempo de compás con el corte.
- `mix-blend-mode: destination-out` no existe en CSS (el sello salía rosado): el desgaste de un sello va con
  `mask-image: url(desgaste.png)`.
- La etapa `musica` de `canales/preparar-corto.sh` empieza apagando el servidor de imágenes (para que quepa MusicGen): no
  lanzarla mientras otro proceso genera imágenes (en la sesión 7 cortó el lote de FLUX). Para rehacer solo un lecho,
  `audio/lecho.py` directamente. La etapa `imagenes` se salta las planchas que ya tienen PNG (retoma un lote cortado): para
  rehacer una, borrar su `.png`, su `_1920.png` y su `.jpg`. El servidor atiende de una en una: unas candidatas sueltas
  (`generar.py --lote`) se pueden pedir mientras corre un lote y se intercalan.
- La unidad en minúscula dentro de un rótulo (`8.849 m`) va en `<i class="m">`: un `span` dentro del `span` del rótulo
  hereda su caja y su filete naranja, y la «m» sale en una cajita aparte.
- Una imagen que falta sale en negro en el render: la avisa `montar.py` («faltan imágenes», desde la sesión 7) y, en la
  sesión 8, también el `check` (`missing_local_asset`), que entonces se salta todas las pruebas del navegador: para revisar
  antes de tener todas las planchas, `canales/revisar-corto.py … mira 3.2,8.5 hoja.png` pone las provisionales (en `proyecto/`, nunca en `salidas/`:
  taparían la ampliación de la buena); `montar.py` las quita y `entregar-corto.sh` no renderiza si queda alguna. En esta máquina no hay `/usr/bin/time`: medir con `$SECONDS`. Y un círculo SVG que nace sin radio, o con uno calculado negativo antes de su escena, da
  avisos del navegador en el render: radio inicial 0 y el tiempo de la escena, como mínimo, 0.
  Las provisionales tapan el aviso de `montar.py`: borrar los `.jpg` de `proyecto/assets/img/` y volver a montar antes del render final. Merece la pena pasar así el `check` cuanto antes: en el
  corto 35 sacó una escena sin animar (una palabra contada de más) y siete rótulos que duraban menos de lo que se tarda en leerlos (`line_unread`).
- El `check` de serie mira 9 momentos del vídeo: en los cortos 32 y 35 (44 y 31 escenas) no vio cuatro rótulos que se salían de la pantalla. `canales/revisar-corto.py … check` lo pasa al final de cada escena.
- El 2.5D por capas (`imagen/capas25d.py`) solo vale si el corte sigue el contorno de un objeto sobre un fondo liso: en
  una mesa, un pasillo o una pizza en su caja deja una franja borrosa. Mirarlo a tamaño real en el MP4, no en la hoja.
- En vertical, las mayúsculas de Inter Tight 800 ocupan unos 0,6 em por letra: calcular el ancho de cada línea
  (cabe en unos 880 px) o el titular parte en un renglón más y pisa lo de debajo.
- **El fondo negro asoma por los bordes** (de 4 a 21 px, unas décimas: ni el `check` ni la hoja lo enseñan) si una escena tiembla sin margen, si la cámara de `foto.html` empieza por debajo de 1 (`camara=[0.96, …]`) o si lleva `pulso` con el origen en un
  borde. Para temblar, `tiembla(t, [[x, y]…])` de `ayuda.js`, que crece lo justo; `montar.py` avisa de la cámara y `video/revisar_entrega.py` lo mide en el MP4, fotograma a fotograma (desde el 24-dic: los cortos 32 a 39, 43 y 44 aún lo llevan, unos píxeles).
- En las plantillas de escena, el `w()` de JavaScript solo acepta **una palabra** (`w("Por")`, no `w("Por eso")`): con dos
  da un error y la escena entera se queda sin animar (invisible). El de `montaje.py` sí acepta varias.
- Dentro de una escena, los tiempos de `w()` son desde que empieza la escena: si la escena entra después de la palabra,
  sale negativo. Un tween que empieza antes y acaba después ya va por la mitad en el primer fotograma (el contador de días
  empezaba en el 4); uno que **acaba** antes de que empiece la escena **no se aplica** (la 2.ª escena del hielo, en el
  corto 7, salía con el hielo entero y sin ella): lo que deba seguir hecho en una escena repetida va en `alBuscar`.
- `tl.fromTo` pinta su origen al crearse (`immediateRender`): un segundo `fromTo` sobre el mismo elemento, o uno que
  empieza visible, lo enseña antes de tiempo. `immediateRender: false` o empezar oculto con CSS.
- `sale()` de `ayuda.js` esconde con `autoAlpha` (la opacidad y la visibilidad): lo que deba volver, con `autoAlpha: 1`; con `opacity: 1` sigue sin verse.
- Un `radialGradient` con `url(#id)` dentro de una plantilla no se aplicó en la composición (los impactos de bala del corto 37, invisibles): formas llenas.
- El lint de GSAP de HyperFrames rechaza animar `left`/`top` (`gsap_non_transform_motion`): mover con `x`/`y`.
- **Un trazo que «se dibuja» en un mapa con `vector-effect: non-scaling-stroke`**: Chrome mide `stroke-dasharray` y
  `stroke-dashoffset` en píxeles de pantalla, no en las unidades del dibujo. Con el largo de `getTotalLength()` tal cual, en
  cuanto la cámara acerca el mapa el trazo sale a trozos y empieza por el otro extremo (en el corto 17 iba por delante del
  barco). Multiplicar el largo por la escala de la cámara en cada fotograma: `trazo(x, k)` en los mapas de los cortos 17 y 18.
  Los mapas anteriores (Andes, Ghinsberg…) usan el largo sin escalar: revisarlos si se rehacen.
- En el JS de una plantilla no se puede llamar `f` a nada (`const f = $(".fecha")`): `f()` es de `ayuda.js`, la escena entera
  deja de funcionar y el `check` lo da como `invalid_inline_script_syntax`. Lo mismo que `L`, `traza`, `W`, `tl`, `aparece`,
  `entra`, `sale`, `sube`, `cuenta`, `paso`, `fin`… (todo lo que declara `ayuda.js`: mirarlo antes de nombrar una función).
- Un temblor que mueve la escena entera enseña una franja negra en el borde durante uno o dos cuadros (en el golpe del techo, corto 41): la raíz se mueve **y se acerca a la vez** (`scale` 1 + 2 × píxeles / 1.080 y algo más), y vuelve a 1.
- En una plantilla, un comentario `//` en medio de una línea larga apaga todo lo que sigue en ella, sin ningún error: el temblor del salto del corto 47 llevaba así tres montajes.
- En los parámetros de una plantilla, una lista `[texto, número]` la toma `revisar-corto.py` por un ancla (`["palabra", n]`) y dice que la palabra no está: `[número, texto]`.
- Los parámetros de `escena()` no pueden llamarse como los suyos: un camino del mapa llamado `entrada` se tomó por la
  transición de entrada (`KeyError` en `montar.py`), y `desde` es el segundo en que entra.
- `fondo_ya` de `cortos/comun/ficha.html` es un número (la escala con la que acabó la imagen de la escena de antes): con `True`, el fondo sale negro. Si la escena de antes es la misma ficha, `fondo_fijo: 1.0`.
- Los estilos por selector de una plantilla no entran en un `<use>` de SVG: clonar el dibujo con `cloneNode`.
- HyperFrames avisa (`composition_file_too_large`) de las composiciones de más de 300 líneas sin contar los estilos: con
  `ayuda.js` dentro, una plantilla de mapa con cinco modos llegó a 305. Comentarios cortos y líneas juntas.
- En un `<g>` de SVG, `transformOrigin: "0px 0px"` de GSAP cuenta desde la esquina de **su dibujo**, no desde el origen del
  SVG: con Australia entera (que llega a x −5.300) la cámara del mapa se desplazaba cientos de píxeles. Para una cámara
  sobre un mapa, `svgOrigin: "0 0"`. Y `vector-effect: non-scaling-stroke` en los trazos, si el zoom es grande.
  `svgOrigin` cuenta en el espacio del **padre** del elemento: un grupo colocado con `x`/`y` y escalado desde `"0 0"` entra
  volando desde la esquina del lienzo (el punto de Violet, corto 19); se le da su posición (`svgOrigin: "654 459"`).
- En las escenas dibujadas, nada de clases que ya use la marca del canal: `.prota` es de los mapas de `marca.css` de
  supervivencia (`stroke-width: 3`) y dejó al capitán del corto 20, dibujado con trazos de 46 px, como un palito. Y `.fuente`, de sus créditos: el rótulo «Según la familia» del corto 49 salía gris y apagado (ahora es `.segun`, en `comun/papel.html`).
- En SVG, el CSS de la plantilla pisa los atributos `fill` y `stroke`: `setAttribute('fill', …)` o un tween de `attr: { stroke }`
  no cambian nada si una regla CSS ya los fija (la barra de CO₂ del corto 12 seguía verde). Usar `el.style.fill` o tweens de
  `fill`/`stroke` como propiedades CSS.
- El halo oscuro de un rótulo SVG sobre un mapa (`paint-order: stroke`) pide un relleno opaco: con uno semitransparente el
  trazo se ve por dentro de la letra y el rótulo sale perfilado.
- La franja oscura de detrás del subtítulo, de lado a lado, se ve como una raya gris sobre un fondo claro (nubes, nieve, niebla): ahí, una sombra redonda solo detrás del texto
  (`.suave` de `escenas/globos.html`, corto 35), y fuera cuando no hay subtítulo.
- Texto blanco sobre el naranja `#FF5E1A` da 2,6:1 y no se lee: texto oscuro (`#0b0a09`). Con amarillos y naranjas,
  medir el contraste antes de elegir el color del texto.
- **Los efectos de sonido se miden antes de renderizar** (`python3 audio/revisar_mezcla.py <proyecto>`, 0 avisos): en
  Juliane sonaban +1,4 LU por encima de la voz (el trueno y los golpes graves, hasta 15 LU) y la revisión por fotogramas
  no lo enseña. El `ebur128` de ffmpeg solo escribe la sonoridad de cada ventana con `-v verbose`.
- Una proyección azimutal centrada lejos de los continentes (el Pacífico) dibuja el que rodea el antípoda (África) como
  un anillo que tapa todo el mapa: dibujar solo la tierra a menos de unos 100° del centro.
- Callar la música del todo en un golpe deja silencios en las pausas de la voz (en el corto 7, dos de 0,3 s): bajarla
  (0,025), no callarla. `revisar_mezcla.py` avisa de los huecos de la mezcla antes de renderizar.
- `pkill -f` con un texto que también aparece en el propio comando mata la propia shell (salida 144) y deja el render a
  medias: matar por PID (`ps -eo pid,args`).
- `revisar_mezcla.py` mide en ventanas de 400 ms: un efecto a menos de 0,4 s de una palabra cuenta como «con voz» (8 LU
  bajo ella). Para que el whoosh de una transición caiga en la pausa, el corte va unos 0,38 s antes de la frase. Y **un golpe que tiene que oírse entero, 0,4 s después de la palabra**, con la pausa abierta por `voz/pausas.py`:
  se ve, se oye y luego lo dice la voz («Y el techo… [golpe] se va», corto 41; «Y se le resbala. [golpe] Un destello azul», corto 40). Encima de la voz, los mismos golpes sonaban de 4 a 12 LU por encima.
- Un ambiente rítmico (una máquina) muy bajo deja huecos entre golpe y golpe: bajo una pausa que no debe quedar en
  silencio, uno continuo (el viento desde dentro, BigSoundBank 1714).
- `video/entregar.sh` normaliza con loudnorm, que por el pico pasa a su modo dinámico: en un corto en bucle el final
  salía 5–6 dB más alto que el principio (el bucle saltaba) y el gancho, 2–4 dB más bajo que el resto. Los cortos se
  entregan con `BUCLE=1` (trata el sonido tres veces seguido y se queda el del medio). Un limitador con ganancia fija
  arreglaba el bucle, pero tenía que recortar unos 5 dB de los picos de la voz y el AAC acababa a −0,4 dBTP.
- **Un corto se renderiza y se entrega con `canales/entregar-corto.sh <canal> cortos/<corto> <nombre>`**, que pone siempre `BUCLE=1 GRAVES=-20
  PICO=-2`, comprueba el MP4 y transcribe lo que se oye. A mano, en el corto 24 se olvidaron dos de los tres.
- **Las maquetas en 3D** (`video/maqueta/`): un plano de noche visto de lejos no se lee en un móvil aunque en la prueba suelta se vea bien (los
  degradados de la plantilla lo oscurecen más). Mirarlo ya montado, en pequeño, y medirlo: con 30 de 255 de brillo medio no se veía el túnel del corto 26;
  «revelado», en el JSON de la maqueta, aclara solo la luminancia. Y en el plano que cierra el bucle, la última clave de la cámara va antes del final de
  **la escena**, no del clip (se quedó a 36 px del primer encuadre; ahora lo mide `video/revisar_entrega.py`).
  Quien sale en ella va vestido como en las planchas, y con detalle: el que caía en el 38 iba de azul en vez de cuero y, teñido de un solo marrón, parecía desnudo (`ropa` 3 de `base.h`: arrugas, correas, cuello y casco).
- **Lo fino y claro (las barandas blancas de un andamio) sale dentado a escala 0,6 con una muestra**: a 0,8 con dos, limpio, y tarda 2,4 veces más (812 fotogramas: de 3 min y medio a 8 y medio, sin FLUX en marcha, corto 49). Y **una postura no salta de un
  número a otro**: de pie a agachado en un fotograma se nota; se mezclan las dos (`ante_los_mandos()`, `torre.c`). Lo encuentran `video/parpadeos.py` y mirar los planos fotograma a fotograma, no la hoja.
- **Un borrador de maqueta, a escala 0,4 como mínimo si hay algo fino o metido en otra cosa**: a 0,25, el hombre de dentro de la caja transparente del corto 47 desaparecía (la tolerancia del rayo crece con el tamaño del píxel), y a 0,6 estaba.
  Y lo que se sostiene con la mano necesita su forma: unas palas hechas con un palo y un óvalo parecían bastoncillos de algodón (`hoja_pala()` de `fosa.c`: la hoja curva, con su filo).
- **Una sombra negra y con el borde duro parece un agujero** (la del mago en la pared de la fosa, corto 47): más suave cuanto más lejos está quien la hace (`sombra()` de `fosa.c`). Y sobre el cemento claro, igual: tapaba lo que había que ver.
- **Una plancha que se mueve** (cortos 46 y 47): `cortos/comun/corriente.py` hace correr el agua, el barro o el humo de una imagen de FLUX (unas líneas de `recursos/corrientes.json`: por dónde baja, con qué ancho y a qué velocidad), y
  `cortos/comun/tierra.py` le echa paladas de tierra encima, o hace saltar el suelo con golpes desde debajo. En el mismo JSON, «vapor» (`vapor.py`: el humo que sube de un balde; el que ya pintó FLUX no se arrastra, porque se llevaría
  los edificios de detrás: ondula en su sitio y por encima suben volutas nuevas de su color) y «nieva» (`nieva.py`: la nieve detrás de una ventana y las luces del árbol; antes quita los copos congelados con una mediana), del corto 49. En el montaje, `clip="x"` en `foto` o `gancho`. Unos quince segundos de cálculo por clip y parece un vídeo: gasta mejor el tiempo que otra plancha.
  Lo que no corre (la orilla, el metal de una canaleta) va en «quietos», y su «con», más corto que el ancho de la corriente: con 110 px en una canaleta de 90 copió la otra orilla dentro del cemento.
- **Una cámara sobre una imagen de satélite no puede enseñar más de lo que hay**: al alejarse, arriba asomaba el mapa dibujado de debajo, como una franja roja. Se calcula con los kilómetros de la ventana (`canal.html`, corto 46).
- **Un lugar real en 3D** (`video/maqueta/paisaje.c`; El Capitán, Sentinel del Norte, la costa de Katmai y la isla de Lubang, cortos 28 a 31): el relieve, del láser del USGS (1 m por punto, solo EE. UU.) o de Copernicus
  (30 m, todo el mundo), y el color, de Sentinel-2 (10 m). La malla gruesa, siempre unos metros por debajo de la fina: si asoma, sale una segunda pared. Una plancha pegada en la roca
  trae su propia luz: de noche, fuera (`pega: 0`). Si se queda corta, no se alarga en espejo (al alejarse la cámara hace un caleidoscopio): con la roca del otro lado y el borde irregular
  (`sigue()`, `capitan.py` del corto 28). Y cada punto que use la plantilla se pasa en el montaje: con uno que falte se cae el dibujo entero (`maqueta.js` ya dice cuál).
  Con mar hasta el horizonte, la imagen del satélite se elige de un día sin nubes ni nieve, y el agua de fuera del recorte sigue con el color de su esquina (lo hace solo desde el 23-dic).
  `maqueta.py --mueve` cambia un punto de sitio sin volver a dibujar el plano.
- **Un objeto de metal, de cerca, pide caminos de luz** (`video/maqueta/nucleo.c`, corto 40) y algo que reflejar: sin nada alrededor parece plástico gris; con una plancha de FLUX desenfocada detrás (`fondo.py`), una foto. El grano que queda
  «hierve» de un cuadro a otro: lo quita `"filtro"` (`atadenoise`) en el JSON; con un destello, `"corta"` en ese segundo, o mezcla el antes con el después y salen manchas de color. Lo que cae se mira a tamaño real donde se queda quieto (el destornillador se hundía en la mesa). Y un fondo lejano se pinta mejor que se modela: la montaña de detrás de la pista, hecha con ruido, parecía una cortina; con una plancha en el horizonte (`horizonte.py`, corto 41), Hawái.
- **La Tierra entera, el mar en corte y una grieta en el hielo** (`orbita.c`, `mar.c` y `grieta.c`, cortos 42 a 45). Un polígono que cruza los 180° (Rusia) se dibuja tres veces, a −360, 0 y +360. `powf` de un negativo da NaN: rayas negras
  (`fmaxf(0, …)`). La luz del agua o de la niebla, calculada con el rayo entero: con la posición del último paso salen anillos. En un `Cuerpo` no se toca `fre` después de `ajusta()` (el torso se retuerce). Una escena que se mira a lo largo
  (una grieta, un fondo) va un 30 % más rápida con `previo()` y `salida()` de `base.h`. Un plano nuevo se prueba con cuatro o cinco fotogramas a escala 0,3: varias cámaras nacían metidas en la pared.
- **Derecha e izquierda, vistas desde fuera:** el cable «izquierdo» de una fachada era el derecho de la pantalla; `"espejo": true` en el JSON de la maqueta le da la vuelta a la imagen y a los puntos (corto 49). Un parapeto o una
  tabla finos se los salta un paso del rayo de más de 0,13 m, la escarcha con dibujo pequeño parece ropa de camuflaje de lejos, y las velas que la voz aún no ha nombrado, apagadas (`trinchera.c`, corto 48).
- **Un gentío que cruza treinta metros en tres fotogramas parece un parpadeo** (los soldados que salían, corto 48): los que quedan fuera del primer encuadre ya están, y la cámara los descubre; los de dentro andan solo los últimos pasos.
  Eso, y todo lo que aparece y desaparece en 1 a 6 fotogramas, lo busca `python3 video/parpadeos.py entrega.mp4` en 20 s: la hoja de fotogramas no lo enseña. Y lo que se escribe a mano sobre una tela o un papel se mide contra sus
  palos y sus bordes: «CHRISTMAS» se salía de la sábana.
- **Si la voz dice un número, contarlo en el fotograma**: con «tres soldados» se veían dos (el otro, detrás de un rótulo), y «unos treinta vecinos» iba sobre cientos de sombreros (corto 31). Más aún si son muertes.
- **El sonido de la entrega, en AAC a 320 kb/s** (`video/entregar.sh`, desde el 23-dic): a 192, el codificador de ffmpeg se inventó un pico de +0,5 dBTP en un solo canal, con la mezcla a −2 clavado.
- **Un silencio dentro de una frase** (antes de una revelación, o para que se oiga un efecto): `python3 voz/pausas.py recursos/voz.json …/voz.wav "el fusil"+0.5` alarga la pausa que la
  voz ya hace detrás de esas palabras, en 1 s y sin volver a generarla, y lo deja escrito en el guion (`"respiro"`). La pausa de un punto dura unos 0,3 s y la de unos puntos suspensivos, 0,45.
- **Una revelación, en tres tiempos:** la pausa (`voz/pausas.py «Se llamaba»+0.3`), el golpe con lo que se destapa 0,36 s después de la última palabra, y luego la voz. Antes de esos 0,36 s el golpe todavía cuenta como «con voz» y hay que bajarlo a la mitad (cortos 48 y 49).
- **La música, a la medida** (`canales/supervivencia/cortos/comun/sintesis.py`, cortos 48 y 49): sin MusicGen, con 0 % de graves y una nota en cada cosa que pasa. Una canción que se cuenta (un villancico) se busca antes: cuál se
  cantó, de quién es (dominio público) y sus notas; si no se pueden comprobar las notas, otra. Unos disparos sin eco dejan huecos de silencio absoluto entre uno y otro: el eco, en el propio efecto (`sonidos.py` del 48).
- **El lecho de música, 2 s más largo que el corto** (`lecho.duracion` en `musica.json`): si acaba a la vez, se apaga en el último segundo y el bucle da un bajón (cortos 30 y 31).
- **La voz se transcribe a ciegas antes de generar las imágenes** (`voz/oir.py`): «Caza. Lee.» se oía «casa» y «ley» (corto 25). Dos palabras
  sueltas que en Colombia suenan igual, en una frase con contexto.

## Cómo decidir

- Antes de recomendar una herramienta o un modelo, probarlo aquí y medir tiempo y RAM. En la primera
  sesión las estimaciones fallaron en los dos sentidos.
- El banco de pruebas está en `imagen/pruebas/`: `comparar.py`, `sdcpp.py` y `hoja.py`.
- En los prompts de imagen, pedir también la composición (dónde va el sujeto y dónde queda espacio para
  el texto), con el mismo sufijo de dirección de arte en todo el vídeo.
