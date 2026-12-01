"""Comprobación de salud: pregunta a /salud y sale con 0 si responde 200, con 1 si no.

Es lo que ejecuta Docker en cada comprobación. Lo que imprime queda en
.State.Health.Log del contenedor (docker inspect).
"""
import sys
import urllib.error
import urllib.request

try:
    with urllib.request.urlopen("http://localhost:8000/salud", timeout=2) as respuesta:
        print(respuesta.status, respuesta.read().decode().strip())
except urllib.error.HTTPError as error:
    # La API responde, pero con un código de error (503 mientras no está lista)
    print(error.code, error.read().decode().strip())
    sys.exit(1)
except OSError as error:
    # Ni siquiera responde (proceso caído, puerto equivocado, tiempo agotado)
    print("sin respuesta:", error)
    sys.exit(1)
