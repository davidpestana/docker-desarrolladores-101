# Imagen de la API: lista para ejecutarse empaquetada, sin nada del host
FROM python:3.12-slim

# Sin ficheros .pyc (no ensucian la carpeta del host al montarla) y salida sin búfer (logs al momento)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencias en su propia capa
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# El código queda copiado DENTRO de la imagen
COPY app.py .

EXPOSE 8000

# Ejecución empaquetada: servidor de producción, sin recarga
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
