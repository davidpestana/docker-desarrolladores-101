# API «saludos» con un orden de instrucciones que desaprovecha la caché
FROM python:3.12-slim

WORKDIR /app

# Copia todo el proyecto de una vez: código y lista de dependencias juntos
COPY . .

# Instala las dependencias después de copiar el código
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
