# Procedimiento de diagnóstico

[← Página anterior](README.md) · [Siguiente página →](01-lab-pruebas-en-contenedores.md)

Esta demostración recorre el **[diagnóstico por evidencias](../glosario/05-diagnostico.md#diagnostico-por-evidencias)** con una aplicación [Compose](../glosario/04-compose.md#docker-compose) que «no
funciona»: una API en Flask que consulta PostgreSQL (`ejercicios/M05-00-procedimiento-de-diagnostico/`).
Los dos contenedores están en marcha y la base de datos está sana, pero la ruta que consulta datos
devuelve un error. El recorrido va del [síntoma](../glosario/05-diagnostico.md#sintoma) a la causa con `docker compose ps`, `logs`, `exec`,
`docker inspect` y `docker stats`, planteando una [hipótesis](../glosario/05-diagnostico.md#hipotesis) cada vez y buscando el comando que la
confirma o la descarta.

## Punto de partida

- Codespace del curso abierto (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M05-00-procedimiento-de-diagnostico/`, con:
  - `app.py`: API con dos rutas, `/salud` (no toca la base de datos) y `/datos` (consulta la versión de PostgreSQL). Si la consulta falla, al cliente solo le dice «base de datos no disponible» y el detalle va a los logs;
  - `compose.yaml`: servicios `api` (puerto del host `8050`) y `db` (`postgres:16-alpine`, con [health check](../glosario/04-compose.md#health-check)), cada uno en una red: `frontal` y `datos`.
- La versión arreglada está en `solucion/` (proyecto `m05-00-solucion`).

```bash
# Carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M05-00-procedimiento-de-diagnostico
```

```bash
# Si se repite la demostración: elimina contenedores y redes de este proyecto
docker compose down -v
```

```bash
# Construye la imagen de la API y levanta los dos servicios
docker compose up -d --build
```

Resultado (sin las líneas de construcción):

```text
 m05-00-procedimiento-de-diagnostico-api  Built
 Network m05-00-procedimiento-de-diagnostico_frontal  Creating
 Network m05-00-procedimiento-de-diagnostico_frontal  Created
 Network m05-00-procedimiento-de-diagnostico_datos  Creating
 Network m05-00-procedimiento-de-diagnostico_datos  Created
 Container m05-00-procedimiento-de-diagnostico-db-1  Creating
 Container m05-00-procedimiento-de-diagnostico-db-1  Created
 Container m05-00-procedimiento-de-diagnostico-api-1  Creating
 Container m05-00-procedimiento-de-diagnostico-api-1  Created
 Container m05-00-procedimiento-de-diagnostico-db-1  Starting
 Container m05-00-procedimiento-de-diagnostico-db-1  Started
 Container m05-00-procedimiento-de-diagnostico-db-1  Waiting
 Container m05-00-procedimiento-de-diagnostico-db-1  Healthy
 Container m05-00-procedimiento-de-diagnostico-api-1  Starting
 Container m05-00-procedimiento-de-diagnostico-api-1  Started
```

Todo arranca sin un solo error: ese es precisamente el problema que se va a diagnosticar.

## Recorrido

### 1 — El síntoma, visto desde fuera

Lo primero es describir el fallo con precisión, desde donde lo ve un usuario. La ruta `/datos`
devuelve un error:

```bash
# Pide datos a la API por el puerto publicado
curl -sS localhost:8050/datos
```

```text
{"error":"base de datos no disponible"}
```

Y la ruta `/salud`, que no toca la base de datos, responde bien:

```bash
# Pide la ruta que no depende de la base de datos
curl -sS localhost:8050/salud
```

```text
{"estado":"ok"}
```

Estas dos respuestas ya descartan mucho: el puerto está bien publicado y el proceso de la API
atiende peticiones. El fallo está entre la API y la base de datos.

### 2 — ¿Están vivos los servicios?

La primera hipótesis siempre es la más barata de comprobar: «la base de datos no está en marcha».

```bash
# Estado de los servicios del proyecto
docker compose ps
```

Los tiempos cambian en cada ejecución:

```text
NAME                                        IMAGE                                     COMMAND                  SERVICE   CREATED         STATUS                   PORTS
m05-00-procedimiento-de-diagnostico-api-1   m05-00-procedimiento-de-diagnostico-api   "gunicorn --bind 0.0…"   api       7 seconds ago   Up 4 seconds             0.0.0.0:8050->8000/tcp, [::]:8050->8000/tcp
m05-00-procedimiento-de-diagnostico-db-1    postgres:16-alpine                        "docker-entrypoint.s…"   db        7 seconds ago   Up 6 seconds (healthy)   5432/tcp
```

| Columna | Qué dice aquí |
|---------|---------------|
| `STATUS` de `db` | `Up … (healthy)`: está en marcha y su health check (`pg_isready`) pasa |
| `STATUS` de `api` | `Up`: el proceso existe (no tiene health check) |
| `PORTS` de `api` | `8050->8000`: el puerto del host llega al 8000 del contenedor |

Hipótesis descartada: los dos están vivos y la base de datos acepta conexiones. Hay que preguntar a
la API qué le pasa.

### 3 — Lo que dice el proceso: los logs

```bash
# Logs de la API desde que arrancó
docker compose logs api
```

```text
api-1  | [2026-11-30 21:23:44 +0000] [1] [INFO] Starting gunicorn 23.0.0
api-1  | [2026-11-30 21:23:44 +0000] [1] [INFO] Listening at: http://0.0.0.0:8000 (1)
api-1  | [2026-11-30 21:23:44 +0000] [1] [INFO] Using worker: sync
api-1  | [2026-11-30 21:23:44 +0000] [7] [INFO] Booting worker with pid: 7
api-1  | ERROR No se pudo conectar a la base de datos: [Errno -3] Temporary failure in name resolution
api-1  | 172.23.0.1 - - [30/Nov/2026:21:23:48 +0000] "GET /datos HTTP/1.1" 503 40 "-" "curl/8.18.0"
api-1  | 172.23.0.1 - - [30/Nov/2026:21:23:48 +0000] "GET /salud HTTP/1.1" 200 16 "-" "curl/8.18.0"
```

La línea `ERROR` es la pista: `Temporary failure in name resolution`. La API no consigue traducir el
nombre del servidor de base de datos a una IP. Las dos líneas de acceso confirman el síntoma: `/datos`
con `503` y `/salud` con `200`.

Esto abre dos hipótesis: «la API busca un nombre equivocado» o «el nombre es correcto, pero la API no
lo puede resolver».

### 4 — Desde dentro: la configuración y el nombre

`docker compose exec` ejecuta un comando dentro del contenedor ya en marcha: así se ve el mundo como
lo ve la API. Primero, a qué servidor intenta conectar:

```bash
# Variable con el nombre del servidor de base de datos, vista desde dentro
docker compose exec api printenv DB_HOST
```

```text
db
```

`db` es exactamente el [nombre del servicio](../glosario/04-compose.md#servicio) en `compose.yaml`. Primera hipótesis descartada. La
segunda se comprueba pidiendo al resolvedor del contenedor ese nombre. La imagen `python:3.12-slim`
no trae `ping` ni `nslookup`, pero sí `getent`, que pregunta lo mismo que preguntaría la aplicación:

```bash
# ¿Qué IP tiene el nombre «db» desde dentro de la API?
docker compose exec api getent hosts db
```

```text
```

Sin salida (y con [código de salida](../glosario/05-diagnostico.md#codigo-de-salida) 2): desde la API, el nombre `db` **no existe**. Para separar «la
red no funciona» de «el contenedor está roto», una petición interna a la propia API:

```bash
# Petición a /salud desde dentro del contenedor (la imagen no trae curl: se usa Python)
docker compose exec api python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/salud').read().decode())"
```

```text
{"estado":"ok"}
```

El contenedor funciona por dentro. Lo que falla es que no ve a `db`.

### 5 — La configuración aplicada: `docker inspect`

`docker inspect` devuelve todo lo que Docker sabe de un contenedor: con qué configuración se creó y
en qué estado está. Con `--format` se extrae solo la parte que interesa. Las [variables de entorno](../glosario/01-contenedores.md#variable-de-entorno) que
recibió la API:

```bash
# Variables con las que se creó el contenedor de la API
docker inspect --format '{{json .Config.Env}}' m05-00-procedimiento-de-diagnostico-api-1
```

```text
["DB_NAME=curso","DB_USER=curso","DB_PASSWORD=curso","DB_HOST=db","PATH=/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin","LANG=C.UTF-8","GPG_KEY=7169605F62C751356D054A26A821E680E5FA6305","PYTHON_VERSION=3.12.16","PYTHON_SHA256=b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c"]
```

Configuración completa: nombre, usuario, contraseña y base de datos. El estado de los dos
contenedores:

```bash
# Estado, salud y reinicios de la base de datos
docker inspect --format '{{.State.Status}} {{.State.Health.Status}} reinicios={{.RestartCount}}' m05-00-procedimiento-de-diagnostico-db-1
```

```text
running healthy reinicios=0
```

```bash
# Estado, hora de arranque y reinicios de la API
docker inspect --format '{{.State.Status}} inicio={{.State.StartedAt}} reinicios={{.RestartCount}}' m05-00-procedimiento-de-diagnostico-api-1
```

```text
running inicio=2026-11-30T21:23:44.493999457Z reinicios=0
```

Ninguno se ha reiniciado: no es un contenedor que se cae y vuelve. Queda la red. Las redes a las que
está conectado cada contenedor y su IP en cada una (las IP cambian entre máquinas):

```bash
# Redes de la API
docker inspect --format '{{range $red, $cfg := .NetworkSettings.Networks}}{{println $red $cfg.IPAddress}}{{end}}' m05-00-procedimiento-de-diagnostico-api-1
```

```text
m05-00-procedimiento-de-diagnostico_frontal 172.23.0.2
```

```bash
# Redes de la base de datos
docker inspect --format '{{range $red, $cfg := .NetworkSettings.Networks}}{{println $red $cfg.IPAddress}}{{end}}' m05-00-procedimiento-de-diagnostico-db-1
```

```text
m05-00-procedimiento-de-diagnostico_datos 172.24.0.2
```

Aquí está la causa: la API está solo en la red `frontal` y la base de datos solo en `datos`. El DNS
interno de Docker solo resuelve los nombres de los contenedores que comparten red; para la API, `db`
no existe.

### 6 — Descartar recursos: `docker stats`

Antes de cerrar el diagnóstico, una comprobación que descarta la otra gran familia de fallos, la
falta de memoria o de CPU. `--no-stream` toma una sola medida en lugar de quedarse refrescando:

```bash
# Consumo de CPU, memoria, red y procesos de los dos contenedores, una sola vez
docker stats --no-stream m05-00-procedimiento-de-diagnostico-api-1 m05-00-procedimiento-de-diagnostico-db-1
```

Las cifras cambian en cada medida y el límite de memoria es el de la máquina:

```text
CONTAINER ID   NAME                                        CPU %     MEM USAGE / LIMIT     MEM %     NET I/O           BLOCK I/O       PIDS
d5c58cc45192   m05-00-procedimiento-de-diagnostico-api-1   0.01%     39.07MiB / 31.12GiB   0.12%     8.09kB / 1.21kB   131kB / 881kB   2
ba49c8f91d5d   m05-00-procedimiento-de-diagnostico-db-1    2.47%     22.07MiB / 31.12GiB   0.07%     8.46kB / 126B     0B / 64.7MB     6
```

Consumo mínimo en los dos. No es un problema de recursos.

### 7 — Arreglo y verificación

La evidencia señala una línea de `compose.yaml`: la API tiene que estar también en la red `datos`.
El cambio, tal como queda en `solucion/compose.yaml`:

```yaml
    networks:
      - frontal
      - datos      # la API tiene que estar también en la red de la base de datos
```

Con el fichero corregido, `docker compose up -d` recrea solo la API, que es lo que ha cambiado:

```bash
# Aplica el cambio de compose.yaml
docker compose up -d
```

```text
 Container m05-00-procedimiento-de-diagnostico-db-1  Running
 Container m05-00-procedimiento-de-diagnostico-api-1  Recreate
 Container m05-00-procedimiento-de-diagnostico-api-1  Recreated
 Container m05-00-procedimiento-de-diagnostico-db-1  Waiting
 Container m05-00-procedimiento-de-diagnostico-db-1  Healthy
 Container m05-00-procedimiento-de-diagnostico-api-1  Starting
 Container m05-00-procedimiento-de-diagnostico-api-1  Started
```

La verificación repite la evidencia y el síntoma:

```bash
# El nombre ya se resuelve desde la API
docker compose exec api getent hosts db
```

```text
172.24.0.2      db
```

```bash
# Y el síntoma ha desaparecido
curl -sS localhost:8050/datos
```

```text
{"bd":"PostgreSQL 16.16"}
```

```bash
# Ahora la API está en las dos redes
docker inspect --format '{{range $red, $cfg := .NetworkSettings.Networks}}{{println $red $cfg.IPAddress}}{{end}}' m05-00-procedimiento-de-diagnostico-api-1
```

```text
m05-00-procedimiento-de-diagnostico_datos 172.24.0.3
m05-00-procedimiento-de-diagnostico_frontal 172.23.0.2
```

```bash
# Deja limpio el proyecto
docker compose down -v
```

### El recorrido, resumido

| Paso | Hipótesis | Comando de evidencia | Resultado |
|------|-----------|----------------------|-----------|
| 1 | ¿Falla todo o una parte? | `curl /datos` y `curl /salud` | Solo lo que usa la base de datos |
| 2 | La base de datos no está en marcha | `docker compose ps` | Descartada: `healthy` |
| 3 | ¿Qué dice la API? | `docker compose logs api` | `name resolution`: no resuelve el nombre |
| 4 | El nombre es incorrecto | `exec … printenv DB_HOST` | Descartada: es `db` |
| 4 | El nombre no se resuelve desde la API | `exec … getent hosts db` | Confirmada: sin respuesta |
| 5 | Están en redes distintas | `inspect … .NetworkSettings.Networks` | Confirmada: `frontal` frente a `datos` |
| 6 | Faltan recursos | `docker stats --no-stream` | Descartada |

## Qué queda visto

Un procedimiento que va de fuera hacia dentro: qué falla desde fuera, si los servicios están vivos,
qué dice el proceso, cómo ve el mundo [desde dentro](../glosario/05-diagnostico.md#docker-exec), con qué configuración se creó el contenedor y si
le faltan recursos. Cada paso descarta o confirma una hipótesis con un comando, y el arreglo solo
llega cuando la evidencia señala una línea concreta.

Aquí el síntoma era «la API no llega a la base de datos». Pero ese mismo síntoma puede tener causas
muy distintas: un puerto mal publicado, un nombre de servicio mal escrito, una credencial que falta o
un directorio en el que la aplicación no puede escribir. **¿Qué comando separa cada una de esas
causas de las demás, si todas empiezan con un «no funciona»?** Es lo que practica el laboratorio
[02 — Diagnosticar incidencias](02-lab-diagnosticar-incidencias.md), que se puede hacer sin haber
seguido esta demostración.
