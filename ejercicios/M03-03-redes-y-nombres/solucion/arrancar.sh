#!/usr/bin/env bash
# Solución de M03-03 con la ampliación: la base de datos solo en una red interna,
# sin puerto publicado; la API en las dos redes y publicada en el 8033.
# Uso: cd ejercicios/M03-03-redes-y-nombres/solucion && bash arrancar.sh
set -eu
docker build -t tareas-api:m03-03 .
docker network create m03-redes
docker network create --internal m03-redes-interna
docker run -d --name m03-redes-db --network m03-redes-interna \
  -e POSTGRES_USER=curso -e POSTGRES_PASSWORD=curso -e POSTGRES_DB=curso \
  -v "$PWD/datos.sql":/docker-entrypoint-initdb.d/datos.sql:ro \
  postgres:16-alpine
docker run -d --name m03-redes-api --network m03-redes -p 8033:8000 \
  -e DB_HOST=m03-redes-db -e DB_USER=curso -e DB_PASSWORD=curso -e DB_NAME=curso \
  tareas-api:m03-03
docker network connect m03-redes-interna m03-redes-api
