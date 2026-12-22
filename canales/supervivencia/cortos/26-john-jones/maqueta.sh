#!/usr/bin/env bash
# Los planos en 3D del corto 26 (recursos/cueva.json) y el hueco de 46 × 25 cm de las dos hojas, a salidas/. Unos 20 min con la CPU libre.
#   canales/supervivencia/cortos/26-john-jones/maqueta.sh [plano…]     (ESCALA=0.3 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
T="$REPO/salidas/supervivencia/cortos/26-john-jones"; M="$REPO/video/maqueta/maqueta.py"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(gancho sala entra hondo seis sube rompe cae final)
[ -s "$T/img/hueco.jpg" ] || { python3 "$M" "$AQUI/recursos/cueva.json" --foto hueco 0 --muestras 4 -o "$T/video"; ffmpeg -v error -y -i "$T/video/hueco_0000.png" -q:v 2 "$T/img/hueco.jpg"; }
python3 "$M" "$AQUI/recursos/cueva.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.75}" --muestras "${MUESTRAS:-2}" -o "$T/video"
