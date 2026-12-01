# Servicio Go en UNA etapa: la imagen final lleva el compilador y todo el SDK de Go
FROM golang:1.23-alpine

WORKDIR /src

# Código fuente y definición del módulo
COPY go.mod main.go ./

# Compila el binario dentro de la imagen
RUN go build -o /usr/local/bin/saludos .

EXPOSE 8000
CMD ["/usr/local/bin/saludos"]
