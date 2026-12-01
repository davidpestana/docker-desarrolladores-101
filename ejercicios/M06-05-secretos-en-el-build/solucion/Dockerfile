# El token se monta solo durante el RUN que lo usa: no se copia a ninguna capa
FROM python:3.12-slim

WORKDIR /app

# docker build --secret id=token,src=token.txt …  →  /run/secrets/token, solo en este RUN
RUN --mount=type=secret,id=token,required=true \
    test -s /run/secrets/token && echo "Descarga privada autorizada con un token de $(wc -c < /run/secrets/token) bytes"

CMD ["python", "-c", "print('imagen lista')"]
