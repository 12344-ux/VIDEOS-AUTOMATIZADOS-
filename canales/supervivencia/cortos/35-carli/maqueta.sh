#!/usr/bin/env bash
# Los planos en 3D del corto 35 (recursos/globos.json: mil globos y un hombre en una silla), a salidas/. Unos 45 min.
#   canales/supervivencia/cortos/35-carli/maqueta.sh [plano…]     (ESCALA=0.25 MUESTRAS=1 para una prueba rápida)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$AQUI/../../../.." && pwd)"
PLANOS=("$@"); [ $# -gt 0 ] || PLANOS=(gancho final frio trepa noche corte llama racimo prueba nubes sube)
python3 "$REPO/video/maqueta/maqueta.py" "$AQUI/recursos/globos.json" --video "${PLANOS[@]}" --escala "${ESCALA:-1}" --muestras "${MUESTRAS:-2}" -o "$REPO/salidas/supervivencia/cortos/35-carli/video"
