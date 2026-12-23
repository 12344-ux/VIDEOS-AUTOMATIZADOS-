#!/usr/bin/env bash
# Los planos en 3D del corto 31 (recursos/lubang.json: la isla de Lubang), a salidas/. Unos 15 min con la CPU libre. Antes, sus datos: lubang.py.
#   canales/supervivencia/cortos/31-onoda/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(toma vuelo)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/lubang.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.75}" --muestras "${MUESTRAS:-2}" -o "$REPO/salidas/supervivencia/cortos/31-onoda/video"
