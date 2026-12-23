#!/usr/bin/env bash
# Los planos en 3D del corto 41 (recursos/avion.json: el Boeing 737 sin techo), a salidas/.
#   canales/supervivencia/cortos/41-aloha/maqueta.sh [plano…]     (ESCALA=0.25 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
python3 "$AQUI/avion.py"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(arranca hueco dobla gente aterriza saca viejo)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/avion.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.6}" --muestras "${MUESTRAS:-1}" -o "$REPO/salidas/supervivencia/cortos/41-aloha/video"
