# Imagen de la API «saludos» con su trazabilidad dentro (etiquetas OCI)
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Se decide al construir:
#   docker build --build-arg VERSION=1.1.0 --build-arg REVISION=$(git rev-parse HEAD) …
ARG VERSION=dev
ARG REVISION=desconocida
ENV VERSION=${VERSION}

# Etiquetas OCI: de qué versión, de qué commit y de qué repositorio sale la imagen
LABEL org.opencontainers.image.title="saludos" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${REVISION}" \
      org.opencontainers.image.source="https://github.com/my-it-labs/docker-desarrolladores-101"

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
