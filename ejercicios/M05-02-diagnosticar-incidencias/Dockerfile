FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Directorio donde la API guarda su registro de consultas
RUN mkdir /app/registro

COPY app.py .

# La API no se ejecuta como root: usuario propio sin privilegios
RUN useradd --uid 10001 app
USER app

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app"]
