"""API de tareas: lee de variables de entorno dónde está PostgreSQL y lista sus filas.

GET /        -> estado y a qué host de base de datos apunta
GET /tareas  -> filas de la tabla tareas (o 503 si no llega a la base de datos)
"""
import os

import psycopg
from flask import Flask, jsonify

app = Flask(__name__)
app.json.ensure_ascii = False

# La API no sabe dónde corre la base de datos: se lo dicen estas variables al arrancar
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "curso")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DB_NAME = os.environ.get("DB_NAME", "curso")


def conectar():
    """Abre una conexión nueva en cada petición (si la red cambia, la siguiente lo nota)."""
    return psycopg.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD,
                           dbname=DB_NAME, connect_timeout=3)


@app.get("/")
def inicio():
    return jsonify(servicio="tareas", db_host=DB_HOST)


@app.get("/tareas")
def tareas():
    try:
        with conectar() as con:
            filas = con.execute("SELECT id, titulo, hecha FROM tareas ORDER BY id").fetchall()
    except psycopg.OperationalError as e:
        # El motivo exacto queda en los logs del contenedor; al cliente, un 503 claro
        app.logger.error("Sin conexión con la base de datos en %s: %s", DB_HOST, e)
        return jsonify(error="sin conexión con la base de datos", db_host=DB_HOST), 503
    return jsonify([{"id": i, "titulo": t, "hecha": h} for i, t, h in filas])
