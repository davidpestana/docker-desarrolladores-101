"""Piezas compartidas por las pruebas (fixtures de pytest)."""
import pytest

from app import app, conectar, crear_tabla


@pytest.fixture
def cliente():
    # Cliente HTTP de Flask: llama a la API sin levantar gunicorn
    return app.test_client()


@pytest.fixture
def bd_limpia():
    # Deja la tabla vacía antes de cada prueba que la usa
    with conectar() as conn:
        crear_tabla(conn)
        conn.execute("TRUNCATE notas RESTART IDENTITY")
