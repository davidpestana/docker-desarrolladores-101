# Imagen de la API del lab M07-01: la misma sirve para docker run y para Kubernetes.
FROM python:3.12-slim

WORKDIR /app

# Dependencias primero: se reaprovecha la caché si solo cambia el código.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Usuario sin privilegios (lo que se espera de una imagen que se despliega).
RUN useradd --uid 10001 --no-create-home appuser
USER 10001

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "app:app"]
