# API «saludos» con las instrucciones ordenadas de lo que menos cambia a lo que más
FROM python:3.12-slim

WORKDIR /app

# 1) Solo la lista de dependencias: cambia poco
COPY requirements.txt .

# 2) Instalar dependencias: la capa cara, reutilizada mientras requirements.txt no cambie
RUN pip install --no-cache-dir -r requirements.txt

# 3) El código: cambia en cada edición, por eso va al final
COPY . .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
