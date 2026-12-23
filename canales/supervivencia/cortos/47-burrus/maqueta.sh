#!/usr/bin/env bash
# Los planos en 3D del corto 47 (recursos/fosa.json: la fosa, el patio y los ochenta, video/maqueta/fosa.c), a salidas/.
#   canales/supervivencia/cortos/47-burrus/maqueta.sh [plano…]     (ESCALA=0.25 para una prueba rápida; SALIDA=… para dejarla en otra carpeta)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
python3 "$AQUI/fosa.py"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(peso baja dentro otra capas cae salta ochenta)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/fosa.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.6}" --muestras "${MUESTRAS:-1}" -o "${SALIDA:-$REPO/salidas/supervivencia/cortos/47-burrus/video}"
