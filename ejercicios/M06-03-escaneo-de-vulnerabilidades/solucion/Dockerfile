# Misma API sobre una base mantenida y dependencias actualizadas
FROM python:3.12-slim

# Parches de seguridad publicados después de construir la imagen base
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
