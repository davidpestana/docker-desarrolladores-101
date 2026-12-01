#!/usr/bin/env bash
# Solución del reto de M03-04: la MISMA imagen en dos contenedores con configuración distinta.
# Uso: cd ejercicios/M03-04-configuracion-externa/solucion && bash arrancar.sh
set -eu
docker build -t config-api:m03-04 .
docker run -d --name m03-config-dev -p 8034:8000 --env-file dev.env config-api:m03-04
docker run -d --name m03-config-prod -p 8134:8000 --env-file prod.env \
  -v "$PWD/ajustes.json":/config/ajustes.json:ro config-api:m03-04
