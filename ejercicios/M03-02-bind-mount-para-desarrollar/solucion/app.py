"""API mínima para comparar la imagen empaquetada con el código montado desde el host."""
from flask import Flask, jsonify, request

app = Flask(__name__)
# Respuestas JSON con tildes legibles (sin \u00f3)
app.json.ensure_ascii = False

# Cambia este texto durante el lab para ver quién sirve el código: la imagen o tu carpeta
MENSAJE = "Hola desde la versión 3"


@app.get("/")
def inicio():
    # SERVER_SOFTWARE dice qué servidor atiende la petición (gunicorn o el de desarrollo de Flask)
    return jsonify(mensaje=MENSAJE, servidor=request.environ.get("SERVER_SOFTWARE"))
