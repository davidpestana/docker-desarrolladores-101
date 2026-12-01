#!/usr/bin/env bash
# Arranca un servidor SSH en el puerto 2222 para poder abrir una terminal del Codespace desde tu equipo
# (gh codespace ssh). En el navegador no hace falta. Se instala en scripts/instalar-entorno.sh.
# Se hace aquí y no con la feature "sshd" del devcontainer porque esa feature usa apt durante la
# construcción de la imagen, y esa red ha fallado en Codespaces.
command -v sshd >/dev/null || exit 0
sudo sed -i -E 's/^#?Port .*/Port 2222/; s/^#?PasswordAuthentication .*/PasswordAuthentication no/' /etc/ssh/sshd_config
grep -q '^Port 2222' /etc/ssh/sshd_config || echo 'Port 2222' | sudo tee -a /etc/ssh/sshd_config >/dev/null
sudo mkdir -p /run/sshd
pgrep -x sshd >/dev/null || sudo /usr/sbin/sshd
