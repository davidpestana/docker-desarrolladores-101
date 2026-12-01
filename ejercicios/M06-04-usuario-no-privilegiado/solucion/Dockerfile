# API «quién soy» con un usuario propio sin privilegios
FROM python:3.12-slim

# Usuario y grupo de sistema, con UID/GID fijos y sin shell de inicio de sesión
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# El código es de root: el usuario app lo lee y lo ejecuta, pero no lo puede cambiar
COPY app.py .

# Lo único que app necesita escribir es /datos
RUN mkdir /datos && chown app:app /datos

# A partir de aquí, y al ejecutar el contenedor, todo corre como app (numérico: lo entiende cualquier orquestador)
USER 10001:10001

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
