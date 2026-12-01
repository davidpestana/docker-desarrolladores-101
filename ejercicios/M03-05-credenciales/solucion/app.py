"""API de tareas: lista las filas de PostgreSQL con credenciales que llegan al arrancar.

GET /        -> estado, host de la base de datos y DE DÓNDE sale la contraseña (nunca su valor)
GET /tareas  -> filas de la tabla tareas (o 503 si no puede conectar)
"""
import os

import psycopg
from flask import Flask, jsonify

app = Flask(__name__)
app.json.ensure_ascii = False

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "curso")
DB_NAME = os.environ.get("DB_NAME", "curso")


def leer_password():
    """Contraseña de la base de datos y de dónde sale.

    Convención *_FILE: si DB_PASSWORD_FILE indica un fichero, se lee de ahí;
    si no, de la variable DB_PASSWORD.
    """
    ruta = os.environ.get("DB_PASSWORD_FILE")
    if ruta:
        with open(ruta, encoding="utf-8") as f:
            # strip(): el fichero suele terminar en salto de línea, que no es parte de la clave
            return f.read().strip(), f"fichero {ruta}"
    return os.environ.get("DB_PASSWORD", ""), "variable DB_PASSWORD"


def conectar():
    password, _ = leer_password()
    return psycopg.connect(host=DB_HOST, user=DB_USER, password=password,
                           dbname=DB_NAME, connect_timeout=3)


@app.get("/")
def inicio():
    _, origen = leer_password()
    return jsonify(servicio="tareas", db_host=DB_HOST, password_desde=origen)


@app.get("/tareas")
def tareas():
    try:
        with conectar() as con:
            filas = con.execute("SELECT id, titulo, hecha FROM tareas ORDER BY id").fetchall()
    except psycopg.OperationalError as e:
        app.logger.error("Sin conexión con la base de datos en %s: %s", DB_HOST, e)
        return jsonify(error="sin conexión con la base de datos", db_host=DB_HOST), 503
    return jsonify([{"id": i, "titulo": t, "hecha": h} for i, t, h in filas])
