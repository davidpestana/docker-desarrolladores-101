"""API de mensajes. La misma imagen sirve para desarrollo y para entrega.

GET /          -> estado de la API y entorno en el que corre
GET /mensajes  -> mensajes guardados en PostgreSQL
"""
import os

import psycopg
from flask import Flask, jsonify

DATABASE_URL = os.environ["DATABASE_URL"]
# Lo decide quien arranca el contenedor, no el código: "entrega" o "desarrollo"
APP_ENTORNO = os.environ.get("APP_ENTORNO", "entrega")

app = Flask(__name__)


def conectar():
    """Abre una conexión; crea la tabla y un mensaje de ejemplo si no existen."""
    con = psycopg.connect(DATABASE_URL, connect_timeout=3)
    con.execute("CREATE TABLE IF NOT EXISTS mensajes (id serial PRIMARY KEY, texto text NOT NULL)")
    con.execute("INSERT INTO mensajes (texto) SELECT 'Hola desde PostgreSQL' "
                "WHERE NOT EXISTS (SELECT 1 FROM mensajes)")
    return con


@app.get("/")
def estado():
    return jsonify(servicio="mensajes", entorno=APP_ENTORNO)


@app.get("/mensajes")
def listar():
    with conectar() as con:
        filas = con.execute("SELECT id, texto FROM mensajes ORDER BY id").fetchall()
    return jsonify([{"id": i, "texto": t} for i, t in filas])
