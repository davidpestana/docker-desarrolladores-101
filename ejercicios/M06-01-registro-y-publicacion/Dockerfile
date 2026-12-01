# Imagen de la API «saludos» que se publica en el registro del lab
FROM python:3.12-slim

WORKDIR /app

# Dependencias primero: se reaprovecha la caché si solo cambia el código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# La versión se decide al construir: docker build --build-arg VERSION=1.0.0 …
ARG VERSION=dev
ENV VERSION=${VERSION}

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
