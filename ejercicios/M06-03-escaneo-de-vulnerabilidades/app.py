"""API mínima para escanear: el código es correcto; el riesgo está en lo que la rodea."""
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def inicio():
    return jsonify(servicio="inventario", estado="ok")
