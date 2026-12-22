#!/usr/bin/env bash
# Los planos en 3D del corto 29 (recursos/isla.json: Sentinel del Norte), a salidas/. Unos 25 min con la CPU libre. Antes, sus datos: isla.py.
#   canales/supervivencia/cortos/29-chau/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(gancho intentos vuelo circulo final)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/isla.json" --video "${PLANOS[@]}" --escala "${ESCALA:-0.75}" --muestras "${MUESTRAS:-2}" -o "$REPO/salidas/supervivencia/cortos/29-chau/video"
