"""API mínima «saludos» con una dependencia pesada (numpy) para notar la caché."""
import numpy as np
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def inicio():
    # numpy hace aquí de dependencia grande, como pandas o scikit-learn en un proyecto real
    return jsonify(servicio="saludos", numpy=np.__version__)


@app.get("/saludo/<nombre>")
def saludo(nombre):
    # Saluda al nombre que llega en la URL
    return jsonify(mensaje=f"Hola, {nombre}")
