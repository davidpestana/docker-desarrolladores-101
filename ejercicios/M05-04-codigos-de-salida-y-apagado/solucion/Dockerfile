FROM python:3.12-slim
WORKDIR /app
COPY servidor.py .
# Forma exec: Python es el PID 1 y recibe directamente las señales de docker stop
CMD ["python", "servidor.py"]
