"""API mínima «saludos» que informa de su versión."""
from flask import Flask, jsonify

# Versión de la aplicación: cámbiala al publicar una nueva
VERSION = "1.0.0"

app = Flask(__name__)


@app.get("/")
def inicio():
    # Ruta raíz: identifica el servicio y la versión que está corriendo
    return jsonify(servicio="saludos", version=VERSION)


@app.get("/saludo/<nombre>")
def saludo(nombre):
    # Saluda al nombre que llega en la URL
    return jsonify(mensaje=f"Hola, {nombre}")
