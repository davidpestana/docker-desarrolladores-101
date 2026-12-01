# Imagen base: Python 3.12 sobre Debian reducido
FROM python:3.12-slim

# Carpeta de trabajo dentro de la imagen; las rutas relativas parten de aquí
WORKDIR /app

# Primero solo la lista de dependencias, para instalarlas en su propia capa
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Después el código de la aplicación
COPY app.py .

# Documenta el puerto en el que escucha la API (no lo publica)
EXPOSE 8000

# Proceso principal del contenedor, en forma exec (sin shell intermedio)
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
