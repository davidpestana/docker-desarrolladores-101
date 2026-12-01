# De comandos a Compose

[← Página anterior](README.md) · [Siguiente página →](01-lab-primer-compose.md)

Esta demostración levanta la misma aplicación dos veces: una API de mensajes con su PostgreSQL,
primero con comandos `docker` sueltos y después con un `compose.yaml`. Se ve cómo cada opción de los
comandos tiene su sitio en el fichero y cómo `docker compose config` enseña el [modelo completo](../glosario/04-compose.md#docker-compose-config) que
[Compose](../glosario/04-compose.md#docker-compose) construye a partir de él, con lo que no se escribió (la red, el orden, los nombres) ya
resuelto. Es la **definición [declarativa](../glosario/04-compose.md#estado-deseado)**: el fichero dice cómo debe quedar la aplicación, no qué
pasos dar.

## Punto de partida

- Codespace del curso abierto, terminal en la raíz del repositorio.
- Carpeta de la demostración: `ejercicios/M04-00-de-comandos-a-compose/`, con:
  - `app.py`: API Flask con `GET /mensajes` (lista) y `POST /mensajes` (guarda), sobre PostgreSQL;
  - `Dockerfile` y `requirements.txt` de la API;
  - `compose.yaml`: la traducción de los comandos, comentada línea a línea.
- Puerto del host: `8040`. Nombres de la parte manual: `m04-00-red`, `m04-00-datos`, `m04-00-db`, `m04-00-api`, imagen `mensajes:m04-00`.

Si se repite la demostración, este bloque deja limpio lo de una pasada anterior:

```bash
# Limpieza de una pasada anterior (no da error si no hay nada)
docker rm -f m04-00-api m04-00-db; docker network rm m04-00-red; docker volume rm m04-00-datos
```

```bash
# Carpeta de la demostración
cd /workspaces/docker-desarrolladores-101/ejercicios/M04-00-de-comandos-a-compose
```

## Recorrido

### 1 — La aplicación con comandos sueltos

Primero se construye la imagen de la API, como en cualquier proyecto con [Dockerfile](../glosario/02-imagenes.md#dockerfile):

```bash
# Construye la imagen de la API
docker build -t mensajes:m04-00 .
```

**Resultado esperado** (final de la salida; el identificador cambia):

```text
#10 writing image sha256:027ba63ca2253bd3c2460c38100857cbdfe513131bb9b59cda32d6be9ad0cc7a done
#10 naming to docker.io/library/mensajes:m04-00 done
#10 DONE 0.0s
```

Para que la API encuentre la base de datos por nombre hace falta una [red propia](../glosario/03-datos-red-configuracion.md#red-definida-por-el-usuario), y para que los datos
sobrevivan al contenedor, un [volumen](../glosario/03-datos-red-configuracion.md#volumen):

```bash
# Red para que los dos contenedores se vean por nombre
docker network create m04-00-red
```

```bash
# Volumen para los datos de PostgreSQL
docker volume create m04-00-datos
```

```text
c4d39692e8161f59431878ee1f80e99208b01f3b8da6fd9a32f0afd0a73f91ec
m04-00-datos
```

La base de datos lleva red, volumen y tres variables:

```bash
# PostgreSQL con su volumen, en la red, con usuario, clave y base de datos de ejemplo
docker run -d --name m04-00-db --network m04-00-red -v m04-00-datos:/var/lib/postgresql/data -e POSTGRES_USER=curso -e POSTGRES_PASSWORD=curso -e POSTGRES_DB=curso postgres:16-alpine
```

La API, en la misma red, con el [puerto publicado](../glosario/01-contenedores.md#publicacion-de-puertos) y la cadena de conexión, que apunta al **nombre del
contenedor** `m04-00-db`:

```bash
# La API, publicada en el 8040 del host
docker run -d --name m04-00-api --network m04-00-red -p 8040:8000 -e DATABASE_URL=postgresql://curso:curso@m04-00-db:5432/curso mensajes:m04-00
```

**Resultado esperado** (los identificadores cambian):

```text
4ba34cecb76e2500e0bf623947c70008fefeab63518f008e5d05e31c6206b3f9
922f00443efa1411f4f7a47b9ff599ffb043772f17dafa6000039420209e646a
```

La aplicación responde y guarda un mensaje:

```bash
# Guarda un mensaje a través de la API
curl -sS -X POST localhost:8040/mensajes -H 'Content-Type: application/json' -d '{"texto": "Con docker run"}'
```

```text
{"id":1,"texto":"Con docker run"}
```

Funciona, pero han hecho falta cinco comandos largos, en un orden concreto, con nombres que deben
coincidir entre sí (`m04-00-red` en dos sitios, `m04-00-db` en la cadena de conexión). Para quitarlo
todo, otros tres:

```bash
# Elimina los dos contenedores
docker rm -f m04-00-api m04-00-db
```

```bash
# Elimina la red
docker network rm m04-00-red
```

```bash
# Elimina el volumen (y con él los datos)
docker volume rm m04-00-datos
```

### 2 — Los mismos comandos, en un fichero

El fichero `compose.yaml` de la carpeta recoge lo mismo. Cada comentario dice de qué opción viene:

```yaml
# Los mismos contenedores que los comandos docker run de la demostración, en un solo fichero
services:
  api:                                  # docker run --name ... mensajes:m04-00
    build: .                            # docker build -t mensajes:m04-00 .
    image: mensajes:m04-00
    ports:
      - "8040:8000"                     # -p 8040:8000
    environment:                        # -e DATABASE_URL=...
      DATABASE_URL: postgresql://curso:curso@db:5432/curso
    depends_on:
      - db                              # el orden en que lanzabas los comandos

  db:                                   # docker run --name ... postgres:16-alpine
    image: postgres:16-alpine
    environment:                        # -e POSTGRES_USER=... (x3)
      POSTGRES_USER: curso
      POSTGRES_PASSWORD: curso
      POSTGRES_DB: curso
    volumes:
      - datos:/var/lib/postgresql/data  # -v m04-00-datos:/var/lib/postgresql/data

volumes:
  datos:                                # docker volume create
# La red no aparece: Compose crea una por proyecto (docker network create)
```

| Comando | Dónde queda en el fichero |
|---------|---------------------------|
| `docker build -t mensajes:m04-00 .` | `build: .` + `image: mensajes:m04-00` |
| `docker network create m04-00-red` | No se escribe: Compose crea la red `default` del proyecto |
| `docker volume create m04-00-datos` | `volumes: datos:` al final |
| `docker run … postgres:16-alpine` | Servicio `db` |
| `docker run … mensajes:m04-00` | Servicio `api` |
| Lanzar la base de datos antes que la API | `depends_on: - db` |

Hay un cambio fino en la cadena de conexión: en el fichero apunta a `db`, el **[nombre del servicio](../glosario/04-compose.md#servicio)**,
no al de un contenedor.

### 3 — El modelo que Compose construye

`docker compose config` lee el fichero, lo valida y muestra el modelo completo con todo lo que
Compose añade por su cuenta:

```bash
# Muestra el modelo resultante, sin arrancar nada
docker compose config
```

**Resultado esperado:**

```text
name: m04-00-de-comandos-a-compose
services:
  api:
    build:
      context: /workspaces/docker-desarrolladores-101/ejercicios/M04-00-de-comandos-a-compose
      dockerfile: Dockerfile
    depends_on:
      db:
        condition: service_started
        required: true
    environment:
      DATABASE_URL: postgresql://curso:curso@db:5432/curso
    image: mensajes:m04-00
    networks:
      default: null
    ports:
      - mode: ingress
        target: 8000
        published: "8040"
        protocol: tcp
  db:
    environment:
      POSTGRES_DB: curso
      POSTGRES_PASSWORD: curso
      POSTGRES_USER: curso
    image: postgres:16-alpine
    networks:
      default: null
    volumes:
      - type: volume
        source: datos
        target: /var/lib/postgresql/data
        volume: {}
networks:
  default:
    name: m04-00-de-comandos-a-compose_default
volumes:
  datos:
    name: m04-00-de-comandos-a-compose_datos
```

| Línea | Qué ha completado Compose |
|-------|---------------------------|
| `name: m04-00-de-comandos-a-compose` | El nombre del proyecto, sacado de la carpeta |
| `context: /workspaces/…` y `dockerfile: Dockerfile` | `build: .` convertido en ruta absoluta y Dockerfile por defecto |
| `condition: service_started` | Lo que significa `depends_on` sin más: esperar a que **arranque**, no a que esté lista |
| `networks: default` en cada servicio | La red que no se escribió, con nombre `<proyecto>_default` |
| `name: m04-00-de-comandos-a-compose_datos` | El volumen, con el prefijo del proyecto |

### 4 — Arrancar y comprobar

Un solo comando crea la red, el volumen y los dos contenedores, en orden:

```bash
# Crea y arranca todo el proyecto en segundo plano
docker compose up -d
```

**Resultado esperado:**

```text
 Network m04-00-de-comandos-a-compose_default  Creating
 Network m04-00-de-comandos-a-compose_default  Created
 Volume m04-00-de-comandos-a-compose_datos  Creating
 Volume m04-00-de-comandos-a-compose_datos  Created
 Container m04-00-de-comandos-a-compose-db-1  Creating
 Container m04-00-de-comandos-a-compose-db-1  Created
 Container m04-00-de-comandos-a-compose-api-1  Creating
 Container m04-00-de-comandos-a-compose-api-1  Created
 Container m04-00-de-comandos-a-compose-db-1  Starting
 Container m04-00-de-comandos-a-compose-db-1  Started
 Container m04-00-de-comandos-a-compose-api-1  Starting
 Container m04-00-de-comandos-a-compose-api-1  Started
```

La imagen `mensajes:m04-00` ya existía del paso 1, así que no se construye otra vez. La aplicación
responde igual que antes:

```bash
# Guarda un mensaje a través de la API levantada con Compose
curl -sS -X POST localhost:8040/mensajes -H 'Content-Type: application/json' -d '{"texto": "Con Compose"}'
```

```text
{"id":1,"texto":"Con Compose"}
```

```bash
# Contenedores del proyecto, con su imagen y sus puertos
docker compose ps --format 'table {{.Name}}\t{{.Image}}\t{{.Ports}}'
```

```text
NAME                                 IMAGE                PORTS
m04-00-de-comandos-a-compose-api-1   mensajes:m04-00      0.0.0.0:8040->8000/tcp, [::]:8040->8000/tcp
m04-00-de-comandos-a-compose-db-1    postgres:16-alpine   5432/tcp
```

`docker compose ps` solo enseña los contenedores de **este** proyecto, aunque haya otros en marcha.

### 5 — Quitarlo todo

Lo que con comandos sueltos eran tres pasos es uno. Con `-v` se eliminan también los volúmenes:

```bash
# Elimina contenedores, red y volumen del proyecto
docker compose down -v
```

```text
 Container m04-00-de-comandos-a-compose-api-1  Stopping
 Container m04-00-de-comandos-a-compose-api-1  Stopped
 Container m04-00-de-comandos-a-compose-api-1  Removing
 Container m04-00-de-comandos-a-compose-api-1  Removed
 Container m04-00-de-comandos-a-compose-db-1  Stopping
 Container m04-00-de-comandos-a-compose-db-1  Stopped
 Container m04-00-de-comandos-a-compose-db-1  Removing
 Container m04-00-de-comandos-a-compose-db-1  Removed
 Volume m04-00-de-comandos-a-compose_datos  Removing
 Network m04-00-de-comandos-a-compose_default  Removing
 Volume m04-00-de-comandos-a-compose_datos  Removed
 Network m04-00-de-comandos-a-compose_default  Removed
```

## Qué queda visto

Cinco comandos con nombres que debían coincidir se han convertido en un fichero de una página que se
lee de arriba abajo y se versiona con el código. `docker compose config` enseña lo que Compose
entiende de ese fichero, incluida una pista importante: `depends_on` a secas es
`condition: service_started`.

En [01 — Lab: Primer compose.yaml](01-lab-primer-compose.md) se escribe un fichero así desde cero y se
recorre el ciclo de vida completo del conjunto, incluido qué pasa con los datos en `down` y en
`down -v`. Se puede hacer sin haber seguido esta demostración.

La pregunta que queda abierta: si `depends_on` solo espera a que el contenedor de la base de datos
**arranque**, ¿qué le pasa a una API que necesita conectarse a ella en el primer segundo?
