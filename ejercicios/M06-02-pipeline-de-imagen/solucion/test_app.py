"""Pruebas de la API: el pipeline no publica la imagen si alguna falla."""
from app import app, saludo


def test_saludo_capitaliza_el_nombre():
    assert saludo("  ana  ") == "Hola, Ana"


def test_inicio_responde_ok():
    respuesta = app.test_client().get("/")
    assert respuesta.status_code == 200
    assert respuesta.get_json()["estado"] == "ok"


def test_saludo_por_http():
    respuesta = app.test_client().get("/saludo/luis")
    assert respuesta.get_json() == {"mensaje": "Hola, Luis"}
