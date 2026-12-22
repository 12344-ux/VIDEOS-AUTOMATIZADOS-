#!/usr/bin/env bash
# Los planos en 3D del corto 28 (recursos/capitan.json: El Capitán), a salidas/. Unos 35 min con la CPU libre. Antes, sus datos: capitan.py.
#   canales/supervivencia/cortos/28-honnold/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(gancho torres noche baja altura sube cima final)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/capitan.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.75}" --muestras "${MUESTRAS:-2}" -o "$REPO/salidas/supervivencia/cortos/28-honnold/video"
