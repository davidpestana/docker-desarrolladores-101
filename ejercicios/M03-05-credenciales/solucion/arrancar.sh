#!/usr/bin/env bash
# Solución de M03-05: la contraseña llega a PostgreSQL y a la API como fichero montado
# en /run/secrets (solo lectura), nunca como variable de entorno.
# Uso: cd ejercicios/M03-05-credenciales/solucion && bash arrancar.sh
set -eu
# El secreto se genera aquí y no se versiona (secretos/ está en .gitignore)
if [ ! -f secretos/db_password.txt ]; then
  mkdir -p secretos
  echo "s3cr3to-m03" > secretos/db_password.txt
fi
docker build -t credenciales-api:m03-05 .
docker network create m03-credenciales
docker run -d --name m03-cred-db --network m03-credenciales \
  -e POSTGRES_USER=curso -e POSTGRES_DB=curso \
  -e POSTGRES_PASSWORD_FILE=/run/secrets/db_password \
  -v "$PWD/secretos/db_password.txt":/run/secrets/db_password:ro \
  -v "$PWD/datos.sql":/docker-entrypoint-initdb.d/datos.sql:ro \
  postgres:16-alpine
docker run -d --name m03-cred-api --network m03-credenciales -p 8035:8000 \
  -e DB_HOST=m03-cred-db -e DB_USER=curso -e DB_NAME=curso \
  -e DB_PASSWORD_FILE=/run/secrets/db_password \
  -v "$PWD/secretos/db_password.txt":/run/secrets/db_password:ro \
  credenciales-api:m03-05
