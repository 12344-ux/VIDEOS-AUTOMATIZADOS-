#!/usr/bin/env bash
# Los planos en 3D del corto 34 (recursos/pelee.json: la Montagne Pelée y Saint-Pierre), a salidas/. Unos 25 min con la CPU libre. Antes, sus datos: pelee.py.
#   canales/supervivencia/cortos/34-sylbaris/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(estalla anticipo humo llega)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/pelee.json" --video "${PLANOS[@]}" --escala "${ESCALA:-1}" --muestras "${MUESTRAS:-2}" -o "$REPO/salidas/supervivencia/cortos/34-sylbaris/video"
