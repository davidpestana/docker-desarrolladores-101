"""API que tarda en estar lista: el proceso arranca enseguida, pero no sirve hasta pasado un tiempo.

ARRANQUE_SEGUNDOS simula lo que hace una API real al arrancar (cargar datos,
calentar cachés, aplicar migraciones). Mientras tanto, y si no llega a la base
de datos, /salud responde 503.
"""
import logging
import os
import time

import psycopg
from flask import Flask, jsonify

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("api")

app = Flask(__name__)

ARRANQUE_SEGUNDOS = float(os.environ.get("ARRANQUE_SEGUNDOS", "0"))
INICIO = time.monotonic()


def consultar(sql):
    with psycopg.connect(
        host=os.environ.get("DB_HOST", "db"),
        dbname=os.environ.get("DB_NAME", "curso"),
        user=os.environ.get("DB_USER", "curso"),
        password=os.environ.get("DB_PASSWORD"),
        connect_timeout=2,
    ) as conn:
        return conn.execute(sql).fetchone()[0]


def problema():
    """Devuelve por qué la API no está lista, o None si lo está."""
    faltan = ARRANQUE_SEGUNDOS - (time.monotonic() - INICIO)
    if faltan > 0:
        return f"arrancando (faltan {faltan:.0f} s)"
    try:
        consultar("SELECT 1")
    except psycopg.OperationalError as error:
        log.warning("Sin base de datos: %s", error)
        return "sin base de datos"
    return None


@app.get("/salud")
def salud():
    # Disponible = ha terminado de arrancar y llega a la base de datos
    motivo = problema()
    if motivo:
        return jsonify(estado=motivo), 503
    return jsonify(estado="lista")


@app.get("/datos")
def datos():
    motivo = problema()
    if motivo:
        return jsonify(error=motivo), 503
    return jsonify(bd=consultar("SELECT version()").split(" on ")[0])
