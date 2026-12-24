# Kit de montaje de BusinessForMen

Un vídeo del canal es una lista de escenas ancladas a las palabras de la voz. Cada escena es una subcomposición de
HyperFrames escrita a mano (una plantilla HTML con GSAP) con la marca Consejo compartida. `montar.py` lo junta todo
en un proyecto que se revisa y se renderiza con `video/hf.sh`.

```bash
canales/businessformen/videos/<vídeo>/preparar.sh          # voz, música e imágenes, en salidas/businessformen/<vídeo>/
python3 canales/businessformen/kit/montar.py <vídeo>        # escribe videos/<vídeo>/proyecto/ y copia los recursos
cd canales/businessformen/videos/<vídeo>/proyecto && ../../../../../video/hf.sh check --json
../../../../../video/hf.sh render -o salida.mp4 --quality high --crf 20 --quiet
```

## Las piezas

- `videos/<vídeo>/montaje.py`: las escenas (`escena(id, plantilla, desde, **parámetros)`), la música (`musica(...)`)
  y los efectos (`sonido(...)`), con los tiempos sacados de la voz: `w("palabra", n)`. La cabecera de `montar.py`
  explica la API.
- `videos/<vídeo>/escenas/*.html`: una plantilla por escena. Dentro, `{{ID}}`, `{{DUR}}`, `/*MARCA*/` (el CSS común,
  `marca.css`) y `/*AYUDA*/` (el JS común, `ayuda.js`): `w()`, `f()` y `serie()` dan los tiempos de las palabras en el
  tiempo de la escena; `sube()`, `entra()`, `aparece()`, `cuenta()`, `traza()`, `trocea()`, `cortina()`, `tiembla()` (la escena se sacude sin enseñar el fondo por los bordes) y `alBuscar()`
  son las animaciones de la marca. Si un `w("palabra", n)` cae fuera de su escena (casi siempre, porque coge otra aparición de
  la palabra), lo avisa en la consola del navegador y el `check` lo enseña como `console_warning`: con un tiempo negativo, GSAP corre todas
  las animaciones de la escena y no se ve nada de lo que lleva encima.
- `/*INCLUYE:x.js*/` mete un trozo común (`escenas/x.js` o `cortos/comun/x.js`). `comun/maqueta.js` (supervivencia) es lo que va encima de un
  plano en 3D de `video/maqueta/`: rótulos, reglas y puntos que siguen a la maqueta con las posiciones que da `maqueta.py`.
- Un vídeo dentro de una escena tiene que durar, como mínimo, lo que la escena: `montar.py` avisa si se queda corto (los últimos fotogramas
  saldrían en negro) o si todavía se está renderizando.
- `marca.css` y `ayuda.js`: lo que comparten todas las escenas.

## Cortos verticales, transiciones y 2.5D (sesión 4)

- `formato(1080, 1920, voz0=0.1, cola=…)`, `subtitulos()` y `sin_subtitulos(desde, hasta)` en `montaje.py`: el lienzo
  vertical y los subtítulos quemados (ver `../cortos/README.md`). `/*CORTO*/` mete `corto.css` en una plantilla.
- `escena(…, entrada="cortina" | "barrido" | "subida" | {"tipo": "iris", "x": …, "y": …})`: la escena entra sobre la
  anterior, que sigue debajo mientras dura la transición (0,4–0,5 s; el anfitrión de la anterior se alarga). Cada escena
  va encima de la anterior (`z-index`) y en pistas alternas del Studio; los subtítulos y el grano, por encima de todas, sean las que sean. La entrada es un `clip-path` sobre la raíz de la
  escena, así que no choca con los temblores (que mueven la raíz con `x`/`y`, y con un poco de `scale`, para que no asome una franja negra en el borde: 1 + 2 × píxeles / 1.080, y algo más).
- `profundidad(t0, d, {f1, s1, sx, sy, …})` en `ayuda.js`: el 2.5D por capas. La plantilla pone dos capas
  (`.fondo25` con `<n>_fondo.jpg` y `.frente25` con `<n>_frente.png`, de `imagen/capas25d.py`) y el frente se mueve más
  que el fondo. Lo que tiene que moverse con una capa (un precio en una pantalla de la foto) va dentro de esa capa.
  **Solo sirve si el corte sigue el contorno de algo sobre un fondo liso** (el auditorio y su público, el perrito y el
  vaso sobre negro): en una superficie que se aleja poco a poco (una mesa vista en picado, un pasillo, una pizza en su
  caja) cualquier corte la cruza y deja una franja borrosa que se ve aunque el paralaje sea pequeño. Ahí, acercamiento
  sin capas. Si el corte automático parte el objeto, `"umbral"` en `imagenes.json` (ver `../cortos/preparar.sh`), y
  mirar el resultado a tamaño real al principio y al final del movimiento: el hueco rellenado asoma donde no se espera
  (el interior de un vaso, que está más lejos que su borde).
- `aparece(sel, 0, d)` deja el elemento invisible en el fotograma 0 (el `fromTo` empieza en opacidad 0): lo que tiene
  que estar en la miniatura no se anima, se deja puesto.
- Una plantilla que no está en `escenas/` se busca en `../comun/` (el golpe rojo de los cortos).
- `encima(id, plantilla, desde, hasta, **parámetros)` (sesión 17): un dibujo que sigue en pantalla mientras debajo cambian las escenas: el cronómetro
  que corre los treinta segundos dentro de la ballena (corto 36) o el altímetro que baja todo el vídeo (corto 38). Va sobre las escenas y bajo los
  subtítulos. Su contenedor lleva la clase `encima`, no `esc` (que pinta el fondo): `#{{ID}}.encima { position: absolute; inset: 0; color: #f2ede4; }`.
  Los rótulos de las escenas de debajo tienen que dejarle su sitio: mirarlo en varios momentos, que él se mueve.

## Vídeo dentro de una escena (sesión 16)

- `montar.py` copia los MP4 de `salidas/…/<corto>/video/` a `assets/video/`. En la plantilla van con
  `<video id="…" class="clip" muted playsinline data-start="0" data-duration="{{DUR}}" data-track-index="1" src="assets/video/x.mp4">`:
  HyperFrames los sincroniza con la escena, cuadro a cuadro. El clip tiene que durar algo más que la escena.
- **Una plancha que se mueve** (corto 46): `{{FOTO}}` en la plantilla es la imagen de la escena, o su vídeo si se pasa `clip="x"` en el `montaje.py`, con la misma
  cámara y los mismos rótulos. Lo llevan `comun/foto.html` y `comun/gancho.html`. Los clips salen de `comun/corriente.py` (el agua, el barro o el humo de la plancha corren
  de verdad: `recursos/corrientes.json`) y de `comun/tierra.py` (le caen paladas de tierra encima, o el suelo salta con golpes desde debajo: `recursos/tierra.json`). Con `"primero": "gancho_0"` dejan además su primer cuadro
  como imagen, para que el bucle acabe justo donde empieza el vídeo.
- Así entran los vuelos en 3D de `video/relieve/` (ver su README): cada MP4 trae un JSON con dónde cae cada punto del mapa en
  cada cuadro, y la escena dibuja encima los rótulos, nítidos y pegados al terreno (`everest.html`, en el corto 24 de
  supervivencia). En `montaje.py`, `TRABAJO` es la carpeta de `salidas/` del corto, para leer ese JSON.
- `/*INCLUYE:x.js*/` mete en la plantilla el `x.js` de `escenas/` o de `../comun/`: un trozo que usan varias (la ventisca de
  `cortos/comun/ventisca.js`).

## Lo que hay que saber (medido o roto al hacer el vídeo 1)

- HyperFrames encierra el CSS de cada subcomposición bajo `[data-composition-id="…"]`: la raíz de la plantilla no
  puede llevar estilos. Por eso cada plantilla tiene una raíz sin clase y, dentro, `<div id="{{ID}}" class="esc">`.
- Las tildes de las mayúsculas (Á, É, Ú) asoman por encima de la máscara de una palabra que va a subir: `sube()`
  parte del 140 % de su alto.
- `trocea()` respeta los `<br>`; sin eso, dos renglones se pegan («cajao sin financiación»).
- Un contenedor con `position: absolute` y un subrayado absoluto dentro de un elemento en línea no se ve: hace falta
  `inline-block`.
- Las cifras se escriben con punto de miles y el signo menos tipográfico (`fmt()`); `toLocaleString("es-ES")` no
  agrupa los números de cuatro cifras.
- Los efectos largos de la biblioteca (el `riser` dura 10 s) se recortan con `dur` para que no pasen del final.
- Un ambiente con el volumen por tramos: `sonido(nombre, t, …, puntos=[(t, v), …])`, con los tiempos del vídeo y los
  volúmenes absolutos (la curva va en `data-automation` y `data-volume` queda en 1: HyperFrames multiplica los dos y
  `revisar_mezcla.py` lee la curva). Dos efectos que se solapan van en pistas distintas (si no, el lint avisa con
  `duplicate_audio_track`).
- Otra versión del mismo montaje: `montar.py cortos/07-el-sueldo --variante m2` toma la voz de `voz-m2/`, escribe
  `proyecto-m2/` y deja `VARIANTE = "m2"` en `montaje.py` (para cambiar el sonido o el punto de corte). La voz de la
  variante la hace `cortos/preparar.sh` desde `recursos/variantes.json`.
- Un trazo con remate redondo o cuadrado deja un punto en su extremo antes de dibujarse (el guion de largo cero):
  `traza()` lo oculta hasta que empieza.
- Los años no llevan punto de miles: `cuenta(…, { crudo: true })`.
- Un `tl.set(…, 0)` no se pinta en el primer fotograma de la escena: lo que nace oculto, con CSS o con `fromTo`.
- El JS de la plantilla comparte ámbito con `ayuda.js`: no declarar `W`, `L`, `T0`, `DUR`, `RAIZ`, `tl`, `f`, `w`, `traza`…
- Con `.num` (cifras tabulares) un año grande deja un hueco junto al 1 («201 8»). Las cifras de Inter Tight son
  proporcionales si no se pide otra cosa; para un cuentakilómetros, cada columna va a su sitio con el avance medido de
  cada cifra (`videos/01-flujo-de-caja/escenas/salto.html`).
- `check` da por solapados los textos que se tapan a propósito (una carta bajo un velo, las columnas de cifras que se
  rozan): `data-layout-allow-overlap` en ese bloque; si una capa opaca tapa del todo el texto de debajo, mejor ocultarlo.
- Plantillas de la segunda parte del vídeo 1 que se pueden reutilizar: el mapa que se enciende y se apaga (`mapa`,
  `apagon`, con `mapa.py`), el depósito con agujero (`deposito`), la tabla de 13 semanas (`regla2`), el ciclo que
  encoge (`regla3`), el cuadrado a escala (`liquidacion`) y la carta recreada (`carta`).
