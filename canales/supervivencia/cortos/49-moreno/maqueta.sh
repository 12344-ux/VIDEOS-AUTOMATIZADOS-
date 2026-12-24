#!/usr/bin/env bash
# Los planos en 3D del corto 49 (recursos/torre.json, video/maqueta/torre.c), a salidas/.
#   canales/supervivencia/cortos/49-moreno/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida; SALIDA=… para dejarla en otra carpeta)
# Con menos (0.6 y una muestra), las barandas blancas del andamio salían dentadas.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
python3 "$AQUI/torre.py"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(torre montan cables suelta1 cuelga suelta2 parado caida arriba pisos)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/torre.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.8}" --muestras "${MUESTRAS:-2}" -o "${SALIDA:-$REPO/salidas/supervivencia/cortos/49-moreno/video}"
