# API «saludos» con la versión como dato de construcción: se escribe una sola vez
# Construir: docker build --build-arg VERSION=1.2.0 -t saludos-m02-06:1.2.0 .
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# La versión entra aquí, al final, para no invalidar la caché de las capas de arriba
ARG VERSION=desarrollo
# Etiqueta OCI estándar: la ven docker inspect y los registros
LABEL org.opencontainers.image.title="saludos" \
      org.opencontainers.image.version="${VERSION}"
# Variable de entorno: la lee la aplicación en tiempo de ejecución
ENV APP_VERSION="${VERSION}"

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
