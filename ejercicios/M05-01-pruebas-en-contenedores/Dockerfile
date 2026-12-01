FROM python:3.12-slim
WORKDIR /app

# Dependencias de la API y, en la misma imagen, las de las pruebas
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-dev.txt

# Código, configuración de pytest y pruebas
COPY . .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
