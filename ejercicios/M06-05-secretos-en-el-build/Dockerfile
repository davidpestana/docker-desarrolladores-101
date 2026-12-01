# Build que necesita un token (p. ej. para descargar paquetes privados) y cree que lo borra
FROM python:3.12-slim

WORKDIR /app

# Se copia el token para usarlo durante la construcción…
COPY token.txt /tmp/token.txt
RUN test -s /tmp/token.txt && echo "Descarga privada autorizada con un token de $(wc -c < /tmp/token.txt) bytes"

# …y se borra después, «para que no quede en la imagen»
RUN rm /tmp/token.txt

CMD ["python", "-c", "print('imagen lista')"]
