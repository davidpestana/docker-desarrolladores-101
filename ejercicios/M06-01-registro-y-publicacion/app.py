"""API mínima para publicar en un registro: dice qué versión de la imagen está corriendo."""
import os

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def inicio():
    # VERSION se fija al construir la imagen (ARG → ENV en el Dockerfile)
    return jsonify(servicio="saludos", version=os.environ.get("VERSION", "dev"))
 
