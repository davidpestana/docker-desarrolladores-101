FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py comprobar_salud.py ./
EXPOSE 8000

# La comprobación de salud viaja con la imagen: vale para docker run y para Compose
# (si compose.yaml define la suya, manda la de Compose).
# La imagen no trae curl: la comprobación es un script de Python.
HEALTHCHECK --interval=5s --timeout=3s --retries=3 --start-period=30s \
  CMD ["python", "comprobar_salud.py"]

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app"]
