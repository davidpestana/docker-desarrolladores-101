"""API que enseña la configuración que ha recibido y de dónde sale cada valor.

Precedencia, de menos a más:
  1. valor por defecto escrito en el código
  2. fichero de configuración JSON (APP_CONFIG_FILE, por defecto /config/ajustes.json)
  3. variable de entorno APP_<CLAVE> (APP_SALUDO, APP_ENTORNO…)
La configuración se lee UNA vez, al arrancar: para cambiarla hay que recrear el contenedor.
"""
import json
import os

from flask import Flask, jsonify

app = Flask(__name__)
app.json.ensure_ascii = False
app.json.compact = False  # JSON con sangría, fácil de leer en la terminal

POR_DEFECTO = {"entorno": "local", "saludo": "Hola", "depuracion": "false", "max_tareas": "10"}
FICHERO = os.environ.get("APP_CONFIG_FILE", "/config/ajustes.json")


def cargar_configuracion():
    config = dict(POR_DEFECTO)
    origen = {clave: "código" for clave in config}
    # 2. El fichero, si alguien lo ha montado
    if os.path.exists(FICHERO):
        with open(FICHERO, encoding="utf-8") as f:
            for clave, valor in json.load(f).items():
                if clave in config:
                    config[clave], origen[clave] = str(valor), f"fichero {FICHERO}"
    # 3. Las variables de entorno mandan sobre todo lo anterior
    for clave in config:
        variable = f"APP_{clave.upper()}"
        if variable in os.environ:
            config[clave], origen[clave] = os.environ[variable], f"variable {variable}"
    return config, origen


CONFIG, ORIGEN = cargar_configuracion()


@app.get("/")
def inicio():
    return jsonify(config=CONFIG, origen=ORIGEN)
