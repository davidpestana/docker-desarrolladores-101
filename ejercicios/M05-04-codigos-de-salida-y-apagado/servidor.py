"""Proceso de larga duración: escribe un latido cada LATIDO_SEGUNDOS (2 por defecto).

No sabe qué hacer cuando le piden que pare: no maneja SIGTERM.
Con FALLAR_TRAS=N se cae a propósito después de N latidos.
"""
import os
import time

LATIDO_SEGUNDOS = float(os.environ.get("LATIDO_SEGUNDOS", "2"))
FALLAR_TRAS = int(os.environ.get("FALLAR_TRAS", "0"))

print(f"Servidor arrancado con PID {os.getpid()}", flush=True)

latidos = 0
while True:
    time.sleep(LATIDO_SEGUNDOS)  # el «trabajo» de cada vuelta
    latidos += 1
    print(f"latido {latidos}", flush=True)
    if FALLAR_TRAS and latidos >= FALLAR_TRAS:
        raise RuntimeError("fallo simulado: no se puede continuar")
