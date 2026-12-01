"""API mínima del lab M07-01: dice qué contenedor (Pod) ha atendido la petición."""
import os
import socket

from flask import Flask, jsonify

app = Flask(__name__)

# El mensaje es configuración de ejecución: llega por variable de entorno, no está en la imagen.
MENSAJE = os.environ.get("MENSAJE", "Hola desde un contenedor")


@app.get("/")
def saludo():
    # socket.gethostname() es el nombre del contenedor: en Docker, su ID corto;
    # en Kubernetes, el nombre del Pod.
    return jsonify(mensaje=MENSAJE, pod=socket.gethostname())


@app.get("/salud")
def salud():
    # Ruta que consulta la readinessProbe: si responde 200, el Pod recibe tráfico.
    return jsonify(estado="ok")
