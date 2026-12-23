#!/usr/bin/env bash
# Ejecuta un comando con el servidor de imágenes en pausa y lo reanuda al acabar, pase lo que pase:
#   imagen/en-pausa.sh python3 canales/revisar-corto.py supervivencia cortos/36-packard check 1/2
# A la vez, los dos se estorban: un check de 30 s tarda 2 min y cada plancha de FLUX, el doble. En pausa, el lote solo pierde ese rato (espera hasta
# una hora) y sigue por donde iba. Sin servidor en marcha, ejecuta el comando sin más.
P=$(ps -eo pid,args | awk '/[i]magen\/servidor\.py/ && !/bash/ {print $1; exit}')
trap '[ -z "$P" ] || kill -CONT "$P"' EXIT
[ -z "$P" ] || kill -STOP "$P"
"$@"
