FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# La API no se ejecuta como root: usuario propio sin privilegios
RUN useradd --uid 10001 app

# Directorio del registro, propiedad del usuario que va a escribir en él
RUN mkdir /app/registro && chown app:app /app/registro
USER app

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app"]
