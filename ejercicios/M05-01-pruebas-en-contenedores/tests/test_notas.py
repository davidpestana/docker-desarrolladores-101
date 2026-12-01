"""Pruebas de la API de notas: dos sin base de datos y dos contra PostgreSQL."""


def test_salud_responde_ok(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.get_json() == {"estado": "ok"}


def test_nota_sin_texto_es_un_error(cliente):
    respuesta = cliente.post("/notas", json={"texto": "  "})
    assert respuesta.status_code == 400


def test_crear_nota_devuelve_201(cliente, bd_limpia):
    respuesta = cliente.post("/notas", json={"texto": "comprar pan"})
    assert respuesta.status_code == 201
    assert respuesta.get_json() == {"id": 1, "texto": "comprar pan"}


def test_la_nota_creada_aparece_en_la_lista(cliente, bd_limpia):
    cliente.post("/notas", json={"texto": "llamar a Marta"})
    respuesta = cliente.get("/notas")
    assert respuesta.get_json() == [{"id": 1, "texto": "llamar a Marta"}]
