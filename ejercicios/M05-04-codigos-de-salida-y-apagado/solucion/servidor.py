"""Proceso de larga duración: escribe un latido cada LATIDO_SEGUNDOS (2 por defecto).

Maneja SIGTERM: termina el latido en curso y sale con código 0.
Con FALLAR_TRAS=N se cae a propósito después de N latidos.
"""
import os
import signal
import time

LATIDO_SEGUNDOS = float(os.environ.get("LATIDO_SEGUNDOS", "2"))
FALLAR_TRAS = int(os.environ.get("FALLAR_TRAS", "0"))

seguir = True


def parar(numero, _marco):
    # No sale en seco: marca que hay que parar y deja acabar el latido en curso
    global seguir
    print(f"Recibida {signal.Signals(numero).name}: termino el latido en curso y salgo", flush=True)
    seguir = False


signal.signal(signal.SIGTERM, parar)

print(f"Servidor arrancado con PID {os.getpid()}", flush=True)

latidos = 0
while seguir:
    time.sleep(LATIDO_SEGUNDOS)  # el «trabajo» de cada vuelta
    latidos += 1
    print(f"latido {latidos}", flush=True)
    if FALLAR_TRAS and latidos >= FALLAR_TRAS:
        raise RuntimeError("fallo simulado: no se puede continuar")

print("Apagado limpio", flush=True)
