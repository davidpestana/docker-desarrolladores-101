"""API mínima de notas: Flask + PostgreSQL.

Lo justo para tener algo que probar: una ruta sin base de datos (/salud)
y dos que leen y escriben en PostgreSQL (/notas).
"""
import os

import psycopg
from flask import Flask, jsonify, request

app = Flask(__name__)


def conectar():
    # Los datos de conexión llegan por variables de entorno (las define compose.yaml)
    return psycopg.connect(
        host=os.environ.get("DB_HOST", "db"),
        dbname=os.environ.get("DB_NAME", "curso"),
        user=os.environ.get("DB_USER", "curso"),
        password=os.environ.get("DB_PASSWORD", ""),
        connect_timeout=3,
    )


def crear_tabla(conn):
    conn.execute("CREATE TABLE IF NOT EXISTS notas (id SERIAL PRIMARY KEY, texto TEXT NOT NULL)")


@app.get("/salud")
def salud():
    # No toca la base de datos: solo dice que el proceso responde
    return jsonify(estado="ok")


@app.post("/notas")
def crear_nota():
    datos = request.get_json(silent=True) or {}
    texto = str(datos.get("texto", "")).strip()
    if not texto:
        return jsonify(error="el texto es obligatorio"), 400
    with conectar() as conn:
        crear_tabla(conn)
        fila = conn.execute(
            "INSERT INTO notas (texto) VALUES (%s) RETURNING id", (texto,)
        ).fetchone()
    return jsonify(id=fila[0], texto=texto), 201


@app.get("/notas")
def listar_notas():
    with conectar() as conn:
        crear_tabla(conn)
        filas = conn.execute("SELECT id, texto FROM notas ORDER BY id").fetchall()
    return jsonify([{"id": id_, "texto": texto} for id_, texto in filas])
