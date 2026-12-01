FROM python:3.12-slim
WORKDIR /app
# Dependencias primero: esta capa se reutiliza mientras no cambie requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8000
# gunicorn sirve la API; --access-logfile - escribe cada petición en los logs del contenedor
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app"]
