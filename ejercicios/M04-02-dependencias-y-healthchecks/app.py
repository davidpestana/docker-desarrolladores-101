"""API de mensajes que necesita la base de datos desde el primer segundo.

Al arrancar comprueba la conexión con PostgreSQL. Si no responde, termina con
error: no tiene sentido servir peticiones sin datos.

GET /          -> estado de la API
GET /mensajes  -> mensajes guardados en la base de datos
"""
import os
import sys

import psycopg
from flask import Flask, jsonify

DATABASE_URL = os.environ["DATABASE_URL"]


def comprobar_bd():
    """Conecta una vez al arrancar; si falla, la API se detiene con código 1."""
    try:
        with psycopg.connect(DATABASE_URL, connect_timeout=3) as con:
            (total,) = con.execute("SELECT count(*) FROM mensajes").fetchone()
    except psycopg.Error as error:
        print(f"ERROR: la base de datos no está lista: {error}", flush=True)
        sys.exit(1)
    print(f"Base de datos lista: {total} mensajes", flush=True)


comprobar_bd()
app = Flask(__name__)


@app.get("/")
def estado():
    return jsonify(servicio="mensajes", estado="ok")


@app.get("/mensajes")
def listar():
    with psycopg.connect(DATABASE_URL, connect_timeout=3) as con:
        filas = con.execute("SELECT id, texto FROM mensajes ORDER BY id").fetchall()
    return jsonify([{"id": i, "texto": t} for i, t in filas])
