"""API mínima con pruebas: la pieza que el pipeline prueba, construye y publica."""
from flask import Flask, jsonify

app = Flask(__name__)


def saludo(nombre: str) -> str:
    """Regla de negocio que cubren las pruebas."""
    return f"Hola, {nombre.strip().title()}"


@app.get("/")
def inicio():
    return jsonify(servicio="saludos-ci", estado="ok")


@app.get("/saludo/<nombre>")
def saludar(nombre):
    return jsonify(mensaje=saludo(nombre))
