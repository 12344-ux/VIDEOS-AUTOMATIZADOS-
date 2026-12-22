# Relieve real en 3D

Vuelos de cámara sobre un sitio de verdad, dibujados en la CPU: el relieve sale de Copernicus DEM GLO-30 (30 m por punto, de todo
el mundo, gratis) y lo pinta un trazador de rayos propio en C, sin GPU ni programas de fuera. Se hizo para el corto 24 de
supervivencia (el Everest de George Mallory); vale para cualquier montaña, cañón o costa.

```bash
PY=~/herramientas-videos/fastsdcpu/env/bin/python       # numpy, scipy y Pillow
# 1. El terreno: baja las teselas, afina la zona cercana a 3 m y separa nieve y roca (unos 20 s)
$PY video/relieve/terreno.py <corto>/recursos/lugar.json -o salidas/…/relieve
# 2. Un cuadro de prueba, en pequeño (PNG)
$PY video/relieve/volar.py <corto>/recursos/vuelos.json salidas/…/relieve --foto nube 1.5 4 --escala 0.3
# 3. Los vuelos: un MP4 y un JSON por vuelo, con dónde cae cada punto en cada cuadro (siempre en píxeles de 1080 × 1920)
$PY video/relieve/volar.py <corto>/recursos/vuelos.json salidas/…/relieve --video acercarse nube --escala 0.75 -o salidas/…/video
```

- **Tiempo** (Xeon de 4 núcleos con AMX): unos 9 segundos de CPU por cuadro con `--escala 0.75` y dos muestras, unos 2,5 s de reloj con la
  máquina libre: 20 s de vuelo, 22 min. A tamaño entero, casi el doble, y al lado no se distinguen. La segunda muestra solo se
  calcula donde hay un borde.
- `lugar.json`: centro, tamaño de las dos mallas y la altura oficial de cada cima. GLO-30 redondea las cumbres (al Everest le
  quita decenas de metros): `corona()` las sube a su cota.
- `vuelos.json`: `ruta` y `puntos`, en metros desde la cima (x al este, y al norte), y los `vuelos` por claves: `o` (la
  cámara), `c` (adónde mira), `fov`, el sol (`az`, `el`, `fuerza`, `calor`), `expo`, `mar` (la altura del mar de nubes), `penacho`
  (la nieve que vuela de la cima), `ruta` (0–1, cuánto se ha dibujado), `noche` y `cierre` (0–1, las nubes que tapan la cámara).
- Los rótulos no van en el vuelo: los dibuja encima la escena de HyperFrames con el JSON, nítidos y con la letra del canal.
- Lo que hace creíble la montaña: el sol bajo (10–27° sobre el horizonte; a mediodía sale plana), la nieve en las repisas y la
  roca en los canales, según la pendiente, y mirar con teleobjetivo (20–30°) desde 3–10 km.
- **La cita es obligatoria** en la descripción de todo vídeo que lo use: «Relieve: Copernicus DEM GLO-30, © DLR e.V. 2010–2014 y
  © Airbus Defence and Space GmbH 2014–2018, cedido en COPERNICUS por la Unión Europea y la ESA».
