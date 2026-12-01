# API «saludos» con la imagen base como parámetro de construcción
# Se elige al construir: docker build --build-arg BASE=python:3.12-alpine ...
ARG BASE=python:3.12-slim
FROM ${BASE}

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
