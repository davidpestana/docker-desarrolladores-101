# API «saludos»: copia la carpeta del proyecto, salvo lo que excluye .dockerignore
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia lo que llega en el contexto (ya filtrado por .dockerignore)
COPY . .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
