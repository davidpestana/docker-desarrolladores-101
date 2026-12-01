#!/usr/bin/env bash
# Solución del reto de M03-01: PostgreSQL con volumen con nombre que carga datos.sql
# automáticamente, solo la primera vez (cuando el volumen está vacío).
# Uso: cd ejercicios/M03-01-volumenes/solucion && bash arrancar.sh
set -eu
docker volume create m03-volumenes-datos
docker run -d --name m03-volumenes-db \
  -e POSTGRES_USER=curso -e POSTGRES_PASSWORD=curso -e POSTGRES_DB=curso \
  -v m03-volumenes-datos:/var/lib/postgresql/data \
  -v "$PWD/datos.sql":/docker-entrypoint-initdb.d/datos.sql:ro \
  postgres:16-alpine
