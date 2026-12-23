#!/usr/bin/env bash
# Render, entrega y comprobación de un corto ya montado y revisado (`hf.sh check` sin errores y `revisar_mezcla.py` con 0 avisos):
#   canales/entregar-corto.sh supervivencia cortos/25-mccandless mccandless
# Deja salidas/<canal>/<corto>/entrega/<nombre>.mp4 y, en render/, el render y la hoja de fotogramas para mirarlo entero.
# La entrega va siempre con los ajustes de los cortos (en bucle, −14 LUFS, el subgrave comprimido y el pico a −2): a mano, en el corto 24
# de supervivencia se olvidaron dos y el AAC acabó en −0,9 dBTP. Al final, lo que se oye en el MP4, transcrito a ciegas (voz/oir.py).
# RENDER=0 no vuelve a renderizar (para repetir solo la entrega). Tarda unos 5–8 min: en segundo plano.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
CANAL="$1"; CORTO="$2"; NOMBRE="$3"
P="$REPO/canales/$CANAL/$CORTO/proyecto"
T="$REPO/salidas/$CANAL/$CORTO"
CRUDO="$T/render/$NOMBRE.mp4"
MP4="$T/entrega/$NOMBRE.mp4"
PYF="${HERRAMIENTAS:-$HOME/herramientas-videos}/fastsdcpu/env/bin/python"
mkdir -p "$T"/{render,entrega}
[ ! -s "$P/provisionales.txt" ] || { echo "Hay imágenes provisionales en el proyecto: genera las que faltan y vuelve a montar."; exit 1; }
paso() { printf '\n== %s: %s (%s)\n' "$CANAL/$CORTO" "$*" "$(date +%H:%M:%S)"; }

SECONDS=0
if [ "${RENDER:-1}" != 0 ]; then
  paso "Render"
  (cd "$P" && "$REPO/video/hf.sh" render -o "$CRUDO" --quality high --crf 20 --quiet)
  echo "render en $((SECONDS / 60)) min $((SECONDS % 60)) s"
fi
paso "Entrega"
BUCLE=1 GRAVES=-20 PICO=-2 "$REPO/video/entregar.sh" "$CRUDO" "$MP4" -14 copiar
paso "Comprobación"
python3 "$REPO/video/revisar_entrega.py" "$MP4" --hoja "$T/render/$NOMBRE-hoja.jpg"
# Cuándo empieza la voz en el vídeo (voz0 en montaje.py), leído del proyecto montado.
DESFASE=$(python3 -c "import re; print(re.search(r'id=\"voz\"[^>]*data-start=\"([\d.]+)\"', open('$P/index.html').read()).group(1))")
"$PYF" "$REPO/voz/oir.py" "$T/voz" --sonido "$MP4" --desfase "$DESFASE"
printf '\nListo en %d min %d s: %s\n' $((SECONDS / 60)) $((SECONDS % 60)) "$MP4"
