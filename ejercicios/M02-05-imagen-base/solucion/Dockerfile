# API «saludos» con la imagen base fijada: versión exacta de Python y digest de la imagen
# El digest manda: aunque alguien vuelva a publicar la etiqueta, se usa siempre esta imagen.
# Para cambiar de base: docker build --build-arg BASE=... (p. ej. python:3.12-alpine)
ARG BASE=python:3.12.16-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
FROM ${BASE}

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
