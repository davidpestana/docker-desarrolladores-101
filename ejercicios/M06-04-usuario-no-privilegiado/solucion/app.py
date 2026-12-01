"""API que dice con qué usuario corre y deja un informe en /datos."""
import os
import pwd
from datetime import datetime, timezone

from flask import Flask, jsonify

app = Flask(__name__)
DATOS = "/datos"


def nombre_usuario(uid: int):
    # Un UID sin entrada en /etc/passwd (docker run --user 1234) no tiene nombre
    try:
        return pwd.getpwuid(uid).pw_name
    except KeyError:
        return None


@app.get("/")
def quien_soy():
    uid = os.getuid()
    return jsonify(usuario=nombre_usuario(uid), uid=uid, gid=os.getgid())


@app.post("/informe")
def informe():
    ruta = os.path.join(DATOS, "informe.txt")
    try:
        with open(ruta, "a", encoding="utf-8") as fichero:
            fichero.write(f"informe generado {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S} UTC\n")
    except PermissionError as error:
        return jsonify(error=str(error)), 500
    return jsonify(fichero=ruta)
