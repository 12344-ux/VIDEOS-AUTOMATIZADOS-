#!/usr/bin/env bash
# Los planos en 3D del corto 30 (recursos/kaflia.json: la costa de Katmai y el lago de Kaflia), a salidas/. Unos 15 min con la CPU libre. Antes, sus datos: kaflia.py.
#   canales/supervivencia/cortos/30-treadwell/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(parque caminos)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/kaflia.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.75}" --muestras "${MUESTRAS:-2}" -o "$REPO/salidas/supervivencia/cortos/30-treadwell/video"
