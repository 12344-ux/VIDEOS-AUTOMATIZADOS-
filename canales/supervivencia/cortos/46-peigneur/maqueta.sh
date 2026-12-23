#!/usr/bin/env bash
# Los planos en 3D del corto 46, a salidas/: el lago (recursos/lago.json, video/maqueta/lago.c) y la mina en corte (recursos/mina.json, video/maqueta/mina.c).
#   canales/supervivencia/cortos/46-peigneur/maqueta.sh [plano…]     (ESCALA=0.25 para una prueba rápida; SALIDA=… para dejarla en otra carpeta)
# El horizonte del lago es una plancha («aparte» en recursos/imagenes.json), en salidas/…/lago/horizonte.ppm.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
python3 "$AQUI/lago.py"; python3 "$AQUI/mina.py"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(sube escala siete broca ladea hunde luces hondo busca remolino vacia corchos)
for motor in lago mina; do
  L=(); for p in "${PLANOS[@]}"; do if python3 -c "import json, sys; sys.exit(sys.argv[2] not in json.load(open(sys.argv[1]))['planos'])" "$AQUI/recursos/$motor.json" "$p"; then L+=("$p"); fi; done
  [ ${#L[@]} -eq 0 ] || python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/$motor.json" --video "${L[@]}" --escala "${ESCALA:-0.6}" --muestras "${MUESTRAS:-1}" -o "${SALIDA:-$REPO/salidas/supervivencia/cortos/46-peigneur/video}"
done
