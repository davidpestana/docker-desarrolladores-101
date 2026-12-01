# --- Etapa base: lo que necesita la API para servir, nada más ---
FROM python:3.12-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]

# --- Etapa test: la base más pytest y las pruebas ---
FROM base AS test
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY pytest.ini .
COPY tests/ tests/
CMD ["pytest", "-q"]

# --- Etapa final: la imagen que se despliega (sin pytest ni pruebas) ---
FROM base AS final
