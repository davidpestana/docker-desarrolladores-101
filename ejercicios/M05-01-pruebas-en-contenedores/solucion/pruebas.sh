#!/usr/bin/env bash
# Ejecuta la suite contra una BD nueva, lo deja todo limpio y devuelve el código de pytest.
set -u
cd "$(dirname "$0")"

docker compose run --rm --build pruebas
codigo=$?

# Pase lo que pase, se borra la BD de usar y tirar
docker compose --profile pruebas down -v

echo "Código de salida de las pruebas: $codigo"
exit $codigo
