#!/usr/bin/env bash
# Borra el clúster kind del curso (M07) y, si se queda vacía, la red «kind».
# Libera el puerto 8071 del Codespace.
set -euo pipefail

CLUSTER_NAME="curso-docker"

if kind get clusters 2>/dev/null | grep -qx "$CLUSTER_NAME"; then
  kind delete cluster --name "$CLUSTER_NAME"
  echo "Clúster $CLUSTER_NAME eliminado."
else
  echo "No existe el clúster $CLUSTER_NAME."
fi

# La red «kind» solo se borra si ningún otro clúster la usa.
if docker network inspect kind >/dev/null 2>&1; then
  n="$(docker network inspect kind -f '{{len .Containers}}' 2>/dev/null || echo 1)"
  if [ "${n}" = "0" ]; then
    docker network rm kind >/dev/null 2>&1 || true
  fi
fi
