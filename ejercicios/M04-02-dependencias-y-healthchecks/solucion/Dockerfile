FROM python:3.12-slim
WORKDIR /app
# Dependencias primero: esta capa se reutiliza mientras no cambie requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8000
# --preload carga app.py antes de servir: si la base de datos no responde, gunicorn termina con error
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "--preload", "app:app"]
