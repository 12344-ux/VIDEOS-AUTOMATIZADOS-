#!/usr/bin/env bash
# Los planos en 3D del corto 40 (recursos/nucleo.json: la bola, las dos tapas y el destornillador), a salidas/.
#   canales/supervivencia/cortos/40-slotin/maqueta.sh [plano…]     (ESCALA=0.25 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
python3 "$AQUI/nucleo.py"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(cierra resbala tira quieta destor gira cunas tapa naranja bola tibia misma)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/nucleo.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.72}" --muestras "${MUESTRAS:-1}" -o "$REPO/salidas/supervivencia/cortos/40-slotin/video"
