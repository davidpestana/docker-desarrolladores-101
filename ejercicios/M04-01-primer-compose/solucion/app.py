"""API de mensajes: guarda y lee mensajes en PostgreSQL.

GET  /          -> estado de la API
GET  /mensajes  -> lista de mensajes guardados
POST /mensajes  -> guarda un mensaje ({"texto": "..."})
"""
import os

import psycopg
from flask import Flask, jsonify, request

# La conexión llega por variable de entorno: la API no sabe dónde corre la base de datos
DATABASE_URL = os.environ["DATABASE_URL"]

app = Flask(__name__)


def conectar():
    """Abre una conexión y crea la tabla si todavía no existe."""
    con = psycopg.connect(DATABASE_URL, connect_timeout=3)
    con.execute("CREATE TABLE IF NOT EXISTS mensajes (id serial PRIMARY KEY, texto text NOT NULL)")
    return con


@app.get("/")
def estado():
    return jsonify(servicio="mensajes", estado="ok")


@app.get("/mensajes")
def listar():
    with conectar() as con:
        filas = con.execute("SELECT id, texto FROM mensajes ORDER BY id").fetchall()
    return jsonify([{"id": i, "texto": t} for i, t in filas])


@app.post("/mensajes")
def guardar():
    texto = request.get_json()["texto"]
    with conectar() as con:
        (nuevo_id,) = con.execute(
            "INSERT INTO mensajes (texto) VALUES (%s) RETURNING id", (texto,)
        ).fetchone()
    return jsonify(id=nuevo_id, texto=texto), 201
