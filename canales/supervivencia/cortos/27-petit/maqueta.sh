#!/usr/bin/env bash
# Los planos en 3D del corto 27 (recursos/torres.json: las Torres Gemelas en 1974), a salidas/. Unos 20 min con la CPU libre.
#   canales/supervivencia/cortos/27-petit/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(gancho abismo noche vacio flecha amanece cruza arrodilla acuesta baila azoteas ausencia final)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/torres.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.75}" --muestras "${MUESTRAS:-2}" -o "$REPO/salidas/supervivencia/cortos/27-petit/video"
