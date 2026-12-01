"""API mínima «saludos» que informa de su versión."""
import os

from flask import Flask, jsonify

# La versión llega desde la imagen (ENV APP_VERSION, que se fija al construir con --build-arg VERSION=...)
VERSION = os.environ.get("APP_VERSION", "desarrollo")

app = Flask(__name__)


@app.get("/")
def inicio():
    # Ruta raíz: identifica el servicio y la versión que está corriendo
    return jsonify(servicio="saludos", version=VERSION)


@app.get("/saludo/<nombre>")
def saludo(nombre):
    # Saluda al nombre que llega en la URL
    return jsonify(mensaje=f"Hola, {nombre}")
