"""API mínima para diagnosticar: consulta PostgreSQL y apunta cada consulta en un registro.

Cuando algo falla, al cliente solo le dice «no disponible» o «error interno»;
el detalle queda en los logs del contenedor, como en una API real.
"""
import logging
import os
from datetime import datetime
from pathlib import Path

import psycopg
from flask import Flask, jsonify

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("api")

app = Flask(__name__)

# Fichero donde la API apunta cada consulta servida
REGISTRO = Path("/app/registro/consultas.log")


@app.get("/salud")
def salud():
    # Solo dice que el proceso responde; no toca la base de datos ni el disco
    return jsonify(estado="ok")


@app.get("/datos")
def datos():
    # 1. Consultar la base de datos con la configuración que llega por variables de entorno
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

    # 2. Apuntar la consulta en el registro
    try:
        with REGISTRO.open("a") as fichero:
            fichero.write(f"{datetime.now().isoformat()} consulta servida\n")
    except OSError as error:
        log.error("No se pudo escribir el registro: %s", error)
        return jsonify(error="error interno"), 500

    return jsonify(bd=version.split(" on ")[0])
