#!/usr/bin/env bash
# Los planos en 3D del corto 48 (recursos/trinchera.json, video/maqueta/trinchera.c), a salidas/.
#   canales/supervivencia/cortos/48-tregua/maqueta.sh [plano…]     (ESCALA=0.25 para una prueba rápida; SALIDA=… para dejarla en otra carpeta)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
python3 "$AQUI/trinchera.py"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(metros luces oscuro lados mitad salen capitanes)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/trinchera.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.6}" --muestras "${MUESTRAS:-1}" -o "${SALIDA:-$REPO/salidas/supervivencia/cortos/48-tregua/video}"
