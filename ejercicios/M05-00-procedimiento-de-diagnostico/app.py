"""API mínima para la demostración de diagnóstico: consulta PostgreSQL.

Al cliente solo le dice «no disponible»; el detalle del fallo va a los logs.
"""
import logging
import os

import psycopg
from flask import Flask, jsonify

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("api")

app = Flask(__name__)


@app.get("/salud")
def salud():
    # Solo dice que el proceso responde; no toca la base de datos
    return jsonify(estado="ok")


@app.get("/datos")
def datos():
    try:
        with psycopg.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            dbname=os.environ.get("DB_NAME", "curso"),
            user=os.environ.get("DB_USER", "curso"),
            password=os.environ.get("DB_PASSWORD"),
            connect_timeout=3,
        ) as conn:
            version = conn.execute("SELECT version()").fetchone()[0]
    except psycopg.OperationalError as error:
        log.error("No se pudo conectar a la base de datos: %s", error)
        return jsonify(error="base de datos no disponible"), 503
    return jsonify(bd=version.split(" on ")[0])
