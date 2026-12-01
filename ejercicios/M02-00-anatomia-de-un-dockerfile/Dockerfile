# Imagen base: Python 3.12 sobre Debian reducido (trae sus propias capas)
FROM python:3.12-slim
# Añade una capa con un único fichero: el programa
COPY saludo.py /app/saludo.py
# No añade ficheros: solo deja escrito qué se ejecuta al arrancar
CMD ["python", "/app/saludo.py"]
