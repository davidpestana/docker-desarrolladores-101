#!/usr/bin/env bash
# Crea el clúster kind del curso (M07): un solo nodo, llamado curso-docker, con el
# NodePort 30080 publicado en 127.0.0.1:8071. Idempotente: si ya existe, no lo recrea.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CONFIG="$ROOT/infra/kind/cluster.yaml"
CLUSTER_NAME="curso-docker"

# Espera a que Docker y kind estén listos (el Codespace puede seguir preparándose).
esperar_herramientas() {
  local i
  for i in $(seq 1 60); do
    if command -v kind >/dev/null 2>&1 && command -v kubectl >/dev/null 2>&1 \
       && docker info >/dev/null 2>&1; then
      return 0
    fi
    echo "Esperando a Docker, kind y kubectl (el Codespace aún se está preparando)…"
    sleep 5
  done
  echo "ERROR: faltan kind o kubectl. Ejecuta: bash scripts/instalar-entorno.sh"
  exit 1
}

esperar_herramientas

# Red de Codespaces: prepara la red «kind» y el cortafuegos ANTES de crear el nodo.
bash "$ROOT/scripts/kind-net-fix.sh" || true

if kind get clusters 2>/dev/null | grep -qx "$CLUSTER_NAME"; then
  echo "El clúster $CLUSTER_NAME ya existe."
else
  echo "Creando el clúster $CLUSTER_NAME (un nodo)…"
  # Sin HTTP(S)_PROXY: kubeadm lo cogería y la creación se quedaría colgada.
  env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy \
    kind create cluster --name "$CLUSTER_NAME" --config "$CONFIG"
fi

# Red de Codespaces: DESPUÉS de crear el nodo, le pone el proxy de salida para bajar imágenes.
bash "$ROOT/scripts/kind-net-fix.sh" || true

# Si kind-net-fix ha reiniciado containerd, la API tarda un instante en volver.
for _ in $(seq 1 30); do
  if kubectl cluster-info --context "kind-${CLUSTER_NAME}" >/dev/null 2>&1; then
    break
  fi
  sleep 2
done
kubectl config use-context "kind-${CLUSTER_NAME}" >/dev/null

echo "Esperando a que el nodo esté Ready…"
kubectl wait --for=condition=Ready nodes --all --timeout=180s

echo
echo "Clúster listo. Contexto de kubectl: kind-${CLUSTER_NAME}"
kubectl get nodes
