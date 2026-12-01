#!/usr/bin/env bash
# Instala en el Codespace las herramientas del curso que no trae la imagen base:
# kind y kubectl (módulo M07), versiones fijadas, y un servidor SSH opcional (scripts/arrancar-ssh.sh).
# Se instala aquí y no con features del devcontainer: apt durante el build ha fallado en Codespaces.
set -euo pipefail

KIND_VERSION="v0.26.0"
KUBECTL_VERSION="v1.32.0"
ARCH="$(dpkg --print-architecture)"   # amd64 | arm64

instalar() {  # instalar <nombre> <url>
  local destino="/usr/local/bin/$1"
  if [ -x "$destino" ]; then echo "$1 ya instalado"; return; fi
  curl -fsSL -o "/tmp/$1" "$2"
  sudo install -m 0755 "/tmp/$1" "$destino"
  rm -f "/tmp/$1"
  echo "$1 instalado en $destino"
}

instalar kind    "https://kind.sigs.k8s.io/dl/${KIND_VERSION}/kind-linux-${ARCH}"
instalar kubectl "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${ARCH}/kubectl"

# SSH para abrir una terminal desde tu equipo (gh codespace ssh). Opcional: si falla, el curso sigue.
if ! command -v sshd >/dev/null; then
  for i in 1 2 3; do
    sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssh-server >/dev/null && break
    sleep 10
  done || true
fi

echo "Entorno listo: $(docker --version 2>/dev/null || echo 'Docker arrancando…')"
