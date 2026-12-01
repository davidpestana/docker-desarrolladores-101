"""API mínima «saludos»: dos rutas que devuelven JSON."""
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def inicio():
    # Ruta raíz: identifica el servicio
    return jsonify(servicio="saludos", estado="ok")


@app.get("/saludo/<nombre>")
def saludo(nombre):
    # Saluda al nombre que llega en la URL
    return jsonify(mensaje=f"Hola, {nombre}")
