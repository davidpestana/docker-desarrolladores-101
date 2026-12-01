# Lab — Dependencias y health checks

[← Página anterior](01-lab-primer-compose.md) · [Siguiente página →](03-lab-compose-para-desarrollo.md)

En este lab practicas **`depends_on` con [condición de salud](../glosario/04-compose.md#service-healthy)** con una API que comprueba la base de
datos al arrancar y termina con error si no responde (`ejercicios/M04-02-dependencias-y-healthchecks/`).
La base de datos carga unos datos de ejemplo que tardan 10 segundos, así que con `depends_on` a secas la
API falla siempre. Lo arreglas con un `healthcheck` en PostgreSQL y `condition: service_healthy` en la API.

### Objetivo

Comprender qué es `depends_on` con condición de salud: cómo funciona, cómo debe ser, cómo se detectan
sus debilidades y cómo se mejora.

### Punto de partida

- Codespace del curso abierto (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M04-02-dependencias-y-healthchecks/`, con:
  - `app.py`: API que al arrancar cuenta los mensajes de la base de datos y, si no puede conectar, termina con código 1;
  - `initdb/01-datos-ejemplo.sql`: crea la tabla, mete tres mensajes y simula una carga lenta con `pg_sleep(10)`;
  - `compose.yaml`: API y base de datos con `depends_on` simple (el que vas a arreglar).
- Puerto del host: `8042`. Imagen: `mensajes:m04-02`. La solución está en `solucion/`.

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M04-02-dependencias-y-healthchecks
```

Si repites el lab, empieza limpio. Aquí es imprescindible: la carga lenta solo ocurre con la base de
datos vacía, y `-v` borra los datos de la pasada anterior.

```bash
# Elimina contenedores, red y volúmenes de este proyecto
docker compose down -v
```

### Qué está pasando

Muchas aplicaciones necesitan su base de datos desde el primer segundo: ejecutan migraciones, cargan
una caché o, como aquí, comprueban que pueden trabajar. Si arrancan antes de que la base de datos
acepte conexiones, terminan con error. En tu portátil puede no pasar nunca porque la base de datos ya
estaba creada; en el entorno de un compañero recién clonado, o en el [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) de CI, pasa siempre.

[Compose](../glosario/04-compose.md#docker-compose) ofrece dos niveles de espera:

| `depends_on` | Espera a que… | En este lab |
|--------------|---------------|-------------|
| `- db` (equivale a `condition: service_started`) | el contenedor `db` **haya arrancado** | La API arranca mientras PostgreSQL aún carga los datos |
| `condition: service_healthy` | el `healthcheck` de `db` **pase** | La API arranca cuando PostgreSQL acepta conexiones por la red |

Un **[health check](../glosario/04-compose.md#health-check)** es un comando que Docker ejecuta dentro del contenedor cada pocos segundos; si
termina con código 0, el contenedor está `healthy`. Para PostgreSQL, el comando natural es
`pg_isready`.

### 1 — Ver el script lento y el fichero de partida

Abre el script de inicialización con `code initdb/01-datos-ejemplo.sql`:

```sql
-- Se ejecuta solo la primera vez que arranca PostgreSQL con el directorio de datos vacío.
CREATE TABLE mensajes (id serial PRIMARY KEY, texto text NOT NULL);
INSERT INTO mensajes (texto) VALUES
  ('Primer mensaje de ejemplo'),
  ('Segundo mensaje de ejemplo'),
  ('Tercer mensaje de ejemplo');

-- Simula una carga de datos grande: la inicialización tarda 10 segundos más
SELECT pg_sleep(10);
```

Y `compose.yaml` con `code compose.yaml`. La carpeta `initdb` se monta en
`/docker-entrypoint-initdb.d`, donde la imagen de PostgreSQL busca scripts al inicializar:

```yaml
# API de mensajes + PostgreSQL con datos de ejemplo que tardan en cargarse
services:
  api:
    build: .
    image: mensajes:m04-02
    ports:
      - "8042:8000"
    environment:
      DATABASE_URL: postgresql://curso:curso@db:5432/curso
    depends_on:
      - db                        # solo espera a que el contenedor db haya arrancado

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: curso
      POSTGRES_PASSWORD: curso
      POSTGRES_DB: curso
    volumes:
      # Los .sql de esta carpeta se ejecutan al inicializar una base de datos vacía
      - ./initdb:/docker-entrypoint-initdb.d:ro
```

### 2 — Construir la imagen de la API

```bash
# Construye la imagen del servicio api
docker compose build
```

**Resultado esperado** (última línea):

```text
 mensajes:m04-02  Built
```

### 3 — Arrancar con `depends_on` simple

Levantas el proyecto tal como está. Compose arranca `db` y, en cuanto el contenedor está en marcha, `api`.

```bash
# Crea y arranca el proyecto
docker compose up -d
```

**Resultado esperado:**

```text
 Network m04-02-dependencias-y-healthchecks_default  Creating
 Network m04-02-dependencias-y-healthchecks_default  Created
 Container m04-02-dependencias-y-healthchecks-db-1  Creating
 Container m04-02-dependencias-y-healthchecks-db-1  Created
 Container m04-02-dependencias-y-healthchecks-api-1  Creating
 Container m04-02-dependencias-y-healthchecks-api-1  Created
 Container m04-02-dependencias-y-healthchecks-db-1  Starting
 Container m04-02-dependencias-y-healthchecks-db-1  Started
 Container m04-02-dependencias-y-healthchecks-api-1  Starting
 Container m04-02-dependencias-y-healthchecks-api-1  Started
```

Todo dice `Started`. Parece que ha ido bien.

### 4 — Ver que la API ha caído

Espera un par de segundos y mira el estado de todos los contenedores del proyecto, también los parados:

```bash
# Estado de los contenedores, incluidos los terminados
docker compose ps -a
```

**Resultado esperado** (los tiempos cambian):

```text
NAME                                       IMAGE                COMMAND                  SERVICE   CREATED         STATUS                     PORTS
m04-02-dependencias-y-healthchecks-api-1   mensajes:m04-02      "gunicorn --bind 0.0…"   api       4 seconds ago   Exited (1) 2 seconds ago   
m04-02-dependencias-y-healthchecks-db-1    postgres:16-alpine   "docker-entrypoint.s…"   db        4 seconds ago   Up 3 seconds               5432/tcp
```

La API ha terminado con código 1. Desde fuera, simplemente no hay nadie en el puerto:

```bash
# Pide los mensajes
curl -sS localhost:8042/mensajes
```

```text
curl: (7) Failed to connect to localhost port 8042 after 0 ms: Could not connect to server
```

### 5 — Leer por qué

```bash
# Logs de la API
docker compose logs api
```

**Resultado esperado** (la dirección IP puede cambiar):

```text
api-1  | ERROR: la base de datos no está lista: connection failed: connection to server at "172.22.0.2", port 5432 failed: Connection refused
api-1  | 	Is the server running on that host and accepting TCP/IP connections?
```

`Connection refused`: el contenedor `db` existía y resolvía por nombre, pero nadie escuchaba en el
puerto 5432. Los logs de PostgreSQL explican por qué:

```bash
# Líneas clave del arranque de PostgreSQL
docker compose logs db | grep -E 'listening|ready to accept|initdb.d|shut'
```

**Resultado esperado** (fechas y números de proceso cambian):

```text
db-1  | 2026-11-30 21:20:06.796 UTC [41] LOG:  listening on Unix socket "/run/postgresql/.s.PGSQL.5432"
db-1  | 2026-11-30 21:20:06.799 UTC [44] LOG:  database system was shut down at 2026-11-30 21:20:06 UTC
db-1  | 2026-11-30 21:20:06.803 UTC [41] LOG:  database system is ready to accept connections
db-1  | /usr/local/bin/docker-entrypoint.sh: running /docker-entrypoint-initdb.d/01-datos-ejemplo.sql
db-1  | waiting for server to shut down....2026-11-30 21:20:16.935 UTC [41] LOG:  received fast shutdown request
db-1  | 2026-11-30 21:20:16.937 UTC [42] LOG:  shutting down
db-1  | 2026-11-30 21:20:16.938 UTC [42] LOG:  checkpoint starting: shutdown immediate
db-1  | 2026-11-30 21:20:16.964 UTC [41] LOG:  database system is shut down
db-1  | 2026-11-30 21:20:17.049 UTC [1] LOG:  listening on IPv4 address "0.0.0.0", port 5432
db-1  | 2026-11-30 21:20:17.049 UTC [1] LOG:  listening on IPv6 address "::", port 5432
db-1  | 2026-11-30 21:20:17.050 UTC [1] LOG:  listening on Unix socket "/run/postgresql/.s.PGSQL.5432"
db-1  | 2026-11-30 21:20:17.052 UTC [59] LOG:  database system was shut down at 2026-11-30 21:20:16 UTC
db-1  | 2026-11-30 21:20:17.055 UTC [1] LOG:  database system is ready to accept connections
```

| Momento | Qué hace PostgreSQL | ¿Acepta la conexión de la API? |
|---------|---------------------|-------------------------------|
| `21:20:06` | Arranca un servidor **temporal** que solo escucha en el socket local (`Unix socket`) | No: no escucha por la red |
| `21:20:06` → `21:20:16` | Ejecuta `01-datos-ejemplo.sql` (los 10 s de `pg_sleep`) | No |
| `21:20:16` | Apaga el servidor temporal | No |
| `21:20:17` | Arranca el servidor definitivo en `0.0.0.0` | Sí, pero la API terminó once segundos antes |

Fíjate en que `ready to accept connections` aparece **dos** veces: la primera es la del servidor temporal.

### 6 — «A veces funciona»

Ahora que PostgreSQL ya está inicializado, vuelve a levantar el proyecto sin cambiar nada:

```bash
# Compose arranca de nuevo lo que no está en marcha
docker compose up -d
```

```text
 Container m04-02-dependencias-y-healthchecks-db-1  Running
 Container m04-02-dependencias-y-healthchecks-api-1  Starting
 Container m04-02-dependencias-y-healthchecks-api-1  Started
```

```bash
# Logs de la API: el intento fallido y el bueno
docker compose logs api
```

```text
api-1  | ERROR: la base de datos no está lista: connection failed: connection to server at "172.22.0.2", port 5432 failed: Connection refused
api-1  | 	Is the server running on that host and accepting TCP/IP connections?
api-1  | Base de datos lista: 3 mensajes
api-1  | [2026-11-30 21:20:27 +0000] [1] [INFO] Starting gunicorn 23.0.0
api-1  | [2026-11-30 21:20:27 +0000] [1] [INFO] Listening at: http://0.0.0.0:8000 (1)
api-1  | [2026-11-30 21:20:27 +0000] [1] [INFO] Using worker: sync
api-1  | [2026-11-30 21:20:27 +0000] [7] [INFO] Booting worker with pid: 7
```

```bash
# Ahora sí responde
curl -sS localhost:8042/mensajes
```

```text
[{"id":1,"texto":"Primer mensaje de ejemplo"},{"id":2,"texto":"Segundo mensaje de ejemplo"},{"id":3,"texto":"Tercer mensaje de ejemplo"}]
```

**Cómo se lee:** es el fallo más engañoso. Con la base de datos ya creada funciona; con una base de
datos nueva (un compañero que clona el repositorio, el pipeline de CI, un `down -v`) falla. Que el
segundo `up` funcione no arregla nada.

Destruye el proyecto con sus datos para poder reproducir el arranque desde cero:

```bash
# Elimina contenedores, red y volúmenes
docker compose down -v
```

### 7 — Añadir el health check a la base de datos

Le dices a Docker cómo saber si PostgreSQL está listo. En `compose.yaml`, añade `healthcheck:` al
servicio `db`, debajo de `volumes:`. El servicio queda así:

```yaml
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: curso
      POSTGRES_PASSWORD: curso
      POSTGRES_DB: curso
    volumes:
      - ./initdb:/docker-entrypoint-initdb.d:ro
    healthcheck:
      # -h localhost: pregunta por TCP, como lo hará la API (no por el socket local)
      test: ["CMD", "pg_isready", "-h", "localhost", "-U", "curso", "-d", "curso"]
      interval: 2s
      timeout: 3s
      retries: 30
```

| Clave | Valor | Qué significa |
|-------|-------|---------------|
| `test` | `pg_isready -h localhost …` | El comando; código 0 = sano. `-h localhost` obliga a usar TCP |
| `interval` | `2s` | Cada cuánto se ejecuta |
| `timeout` | `3s` | Cuánto puede tardar una comprobación antes de contar como fallo |
| `retries` | `30` | Fallos seguidos antes de declarar el contenedor `unhealthy` (aquí, 60 s de margen) |

### 8 — Hacer que la API espere a la salud

Cambia el `depends_on` del servicio `api` por la forma larga, con condición:

```yaml
    depends_on:
      db:
        condition: service_healthy   # espera a que el healthcheck de db pase
```

Comprueba que Compose lo ha entendido:

```bash
# depends_on tal como lo ve Compose
docker compose config api | sed -n '/depends_on/,/required/p'
```

```text
    depends_on:
      db:
        condition: service_healthy
        required: true
```

### 9 — Arrancar otra vez desde cero

Levantas el proyecto con la base de datos vacía, igual que en el paso 3. Esta vez `up` tarda unos
segundos más: está esperando.

```bash
# Crea y arranca el proyecto; espera a la salud de db antes de arrancar api
docker compose up -d
```

**Resultado esperado:**

```text
 Network m04-02-dependencias-y-healthchecks_default  Creating
 Network m04-02-dependencias-y-healthchecks_default  Created
 Container m04-02-dependencias-y-healthchecks-db-1  Creating
 Container m04-02-dependencias-y-healthchecks-db-1  Created
 Container m04-02-dependencias-y-healthchecks-api-1  Creating
 Container m04-02-dependencias-y-healthchecks-api-1  Created
 Container m04-02-dependencias-y-healthchecks-db-1  Starting
 Container m04-02-dependencias-y-healthchecks-db-1  Started
 Container m04-02-dependencias-y-healthchecks-db-1  Waiting
 Container m04-02-dependencias-y-healthchecks-db-1  Healthy
 Container m04-02-dependencias-y-healthchecks-api-1  Starting
 Container m04-02-dependencias-y-healthchecks-api-1  Started
```

Si durante la espera ejecutas `docker compose ps` en otra terminal (**Terminal → New Terminal**,
misma carpeta), ves a `db` en `health: starting` y a `api` todavía sin arrancar:

```text
NAME                                      IMAGE                COMMAND                  SERVICE   CREATED         STATUS                            PORTS
m04-02-dependencias-y-healthchecks-db-1   postgres:16-alpine   "docker-entrypoint.s…"   db        4 seconds ago   Up 3 seconds (health: starting)   5432/tcp
```

**Cómo se lee:** las líneas nuevas son `Waiting` y `Healthy`: Compose no ha arrancado `api` hasta que
el health check de `db` ha pasado.

### 10 — Comprobar que la API ha arrancado bien

```bash
# Estado: db sana y api en marcha
docker compose ps
```

```text
NAME                                       IMAGE                COMMAND                  SERVICE   CREATED          STATUS                    PORTS
m04-02-dependencias-y-healthchecks-api-1   mensajes:m04-02      "gunicorn --bind 0.0…"   api       13 seconds ago   Up Less than a second     0.0.0.0:8042->8000/tcp, [::]:8042->8000/tcp
m04-02-dependencias-y-healthchecks-db-1    postgres:16-alpine   "docker-entrypoint.s…"   db        13 seconds ago   Up 12 seconds (healthy)   5432/tcp
```

```bash
# Logs de la API: ni un error
docker compose logs api
```

```text
api-1  | Base de datos lista: 3 mensajes
api-1  | [2026-11-30 21:20:48 +0000] [1] [INFO] Starting gunicorn 23.0.0
api-1  | [2026-11-30 21:20:48 +0000] [1] [INFO] Listening at: http://0.0.0.0:8000 (1)
api-1  | [2026-11-30 21:20:48 +0000] [1] [INFO] Using worker: sync
api-1  | [2026-11-30 21:20:48 +0000] [7] [INFO] Booting worker with pid: 7
```

```bash
# Los tres mensajes de ejemplo
curl -sS localhost:8042/mensajes
```

```text
[{"id":1,"texto":"Primer mensaje de ejemplo"},{"id":2,"texto":"Segundo mensaje de ejemplo"},{"id":3,"texto":"Tercer mensaje de ejemplo"}]
```

### 11 — Ver el historial del health check

Docker guarda las últimas comprobaciones de salud en el estado del contenedor:

```bash
# Estado de salud de db, en JSON legible
docker inspect --format '{{json .State.Health}}' m04-02-dependencias-y-healthchecks-db-1 | python3 -m json.tool
```

**Resultado esperado** (extracto; las fechas cambian y aparecen en la zona horaria del sistema):

```text
{
    "Status": "healthy",
    "FailingStreak": 0,
    "Log": [
        {
            "Start": "2026-11-30T22:20:39.811098212+01:00",
            "End": "2026-11-30T22:20:39.840302119+01:00",
            "ExitCode": 2,
            "Output": "localhost:5432 - no response\n"
        },
...
        {
            "Start": "2026-11-30T22:20:52.019564486+01:00",
            "End": "2026-11-30T22:20:52.057806513+01:00",
            "ExitCode": 0,
            "Output": "localhost:5432 - accepting connections\n"
        }
    ]
}
```

(Omitidas las comprobaciones intermedias.) Durante la carga, `pg_isready` respondía `no response` con
código 2; desde que arrancó el servidor definitivo, `accepting connections` con código 0.

## Comprueba tu entendimiento

**La espera es real**
Ejecuta `docker compose down -v` y después `docker compose up -d`.
→ El comando se detiene en `db-1  Waiting` unos 10 segundos antes de `Healthy`, y `docker compose ps` termina con `api` en `Up`.

**Arrancado frente a sano**
Mientras espera, ejecuta `docker compose ps` en otra terminal.
→ `db` aparece como `Up N seconds (health: starting)`: el contenedor ha arrancado, pero todavía no está sano.

## Investiga

**¿Qué significa `depends_on` a secas?** Con el fichero de partida (o el de `solucion/`, cambiando
la condición), `docker compose config api` muestra la forma larga que Compose rellena:

```text
    depends_on:
      db:
        condition: service_started
        required: true
```

`service_started` es exactamente «el contenedor ha arrancado». Hay una tercera condición,
`service_completed_successfully`, para servicios que hacen una tarea y terminan (una migración, por ejemplo).

**¿Qué dice `pg_isready` por sí mismo?** Puedes ejecutar el mismo comando que el health check:

```bash
# El comando del health check, a mano
docker compose exec db pg_isready -h localhost -U curso -d curso
```

```text
localhost:5432 - accepting connections
```

## Experimenta

Vas a quitar `-h localhost` del health check. Sin `-h`, `pg_isready` pregunta por el socket local del
contenedor. Antes de ejecutar, **predice**: con la base de datos vacía, ¿la API arrancará bien o
volverá a fallar? Pista: repasa en el paso 5 dónde escuchaba el servidor temporal.

Deja la línea así:

```yaml
      test: ["CMD", "pg_isready", "-U", "curso", "-d", "curso"]
```

```bash
# Desde cero, con el health check cambiado
docker compose down -v
```

```bash
# Arranca y espera a la salud de db
docker compose up -d
```

```text
...
 Container m04-02-dependencias-y-healthchecks-db-1  Waiting
 Container m04-02-dependencias-y-healthchecks-db-1  Healthy
 Container m04-02-dependencias-y-healthchecks-api-1  Starting
 Container m04-02-dependencias-y-healthchecks-api-1  Started
```

```bash
# Estado tras un par de segundos
docker compose ps -a
```

```text
NAME                                       IMAGE                COMMAND                  SERVICE   CREATED         STATUS                    PORTS
m04-02-dependencias-y-healthchecks-api-1   mensajes:m04-02      "gunicorn --bind 0.0…"   api       5 seconds ago   Exited (1) 1 second ago   
m04-02-dependencias-y-healthchecks-db-1    postgres:16-alpine   "docker-entrypoint.s…"   db        5 seconds ago   Up 4 seconds (healthy)    5432/tcp
```

```bash
# Qué respondía el health check
docker inspect --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' m04-02-dependencias-y-healthchecks-db-1
```

```text
0 /run/postgresql:5432 - accepting connections
0 /run/postgresql:5432 - accepting connections
```

**Cómo se lee:** `db` está `healthy` y aun así la API cae con `Connection refused`. El health check
preguntaba al **servidor temporal** por el socket local (`/run/postgresql`), que sí respondía, mientras
la API necesitaba el puerto TCP, que aún no existía. Un health check tiene que comprobar lo que usa
quien depende de él. Vuelve a poner `-h", "localhost",` y haz `docker compose down -v`.

## Reto

### 1 — ¿Y si la API simplemente se reinicia?

**La situación:** un compañero propone no tocar la base de datos: «deja `depends_on` simple y pon
`restart: on-failure` en la API; si falla, Docker la vuelve a arrancar hasta que funcione».

**Qué haces:** recupera el `compose.yaml` original, sin health check, con
`git checkout -- compose.yaml` (o quita a mano lo que añadiste en los pasos 7 y 8). Añade `restart: on-failure` al
servicio `api`, levanta desde cero con `docker compose down -v` y `docker compose up -d`, espera unos
30 segundos y comprueba si la API responde y cuántas veces se ha reiniciado.

**Pistas:** el número de reinicios está en `docker inspect --format '{{.RestartCount}}' <contenedor>`.
Los intentos fallidos se ven en `docker compose logs api`.

**Lo que buscas:** saber si funciona, a qué precio, y por qué el health check es mejor solución.

<details>
<summary>Ver solución</summary>

El servicio `api` con la [política de reinicio](../glosario/05-diagnostico.md#politica-de-reinicio):

```yaml
  api:
    build: .
    image: mensajes:m04-02
    restart: on-failure
    ports:
      - "8042:8000"
    environment:
      DATABASE_URL: postgresql://curso:curso@db:5432/curso
    depends_on:
      - db                        # solo espera a que el contenedor db haya arrancado
```

```bash
# Intentos de la API (recortados a 80 caracteres)
docker compose logs api | grep -E 'ERROR|lista' | cut -c1-80
```

```text
api-1  | ERROR: la base de datos no está lista: connection failed: connection to
api-1  | ERROR: la base de datos no está lista: connection failed: connection to
api-1  | ERROR: la base de datos no está lista: connection failed: connection to
api-1  | ERROR: la base de datos no está lista: connection failed: connection to
api-1  | ERROR: la base de datos no está lista: connection failed: connection to
api-1  | ERROR: la base de datos no está lista: connection failed: connection to
api-1  | ERROR: la base de datos no está lista: connection failed: connection to
api-1  | Base de datos lista: 3 mensajes
```

```bash
# Reinicios de la API
docker inspect --format '{{.RestartCount}}' m04-02-dependencias-y-healthchecks-api-1
```

```text
7
```

```bash
# La API responde
curl -sS localhost:8042/mensajes
```

```text
[{"id":1,"texto":"Primer mensaje de ejemplo"},{"id":2,"texto":"Segundo mensaje de ejemplo"},{"id":3,"texto":"Tercer mensaje de ejemplo"}]
```

Funciona, pero tras siete arranques fallidos que llenan los logs de errores falsos. Docker espera cada
vez más entre reinicios, así que la API tarda en responder más de lo necesario, y si la base de datos
tuviera un problema real, la API se reiniciaría sin fin sin que nada lo distinguiera de «aún no está
lista». A los 16 s la API seguía sin responder; a los 30 s ya lo hacía.

**La regla:** `restart` sirve para recuperarse de caídas durante la vida del servicio; el orden de
arranque se resuelve diciendo **cuándo está lista** la dependencia (`healthcheck` +
`service_healthy`). Las dos cosas se complementan, no se sustituyen.

</details>

### Cierre

Deja limpio el ejercicio:

```bash
# Elimina contenedores, red y volúmenes de este proyecto
docker compose down -v
```

```bash
# Elimina la imagen construida en este lab
docker rmi mensajes:m04-02
```

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| La API arranca bien con `depends_on` simple y crees que no hay problema | PostgreSQL ya estaba inicializado de una pasada anterior | `docker compose down -v` y vuelve a levantar: el fallo aparece con la base de datos vacía |
| `db` sale `healthy` pero la API cae con `Connection refused` | Health check sin `-h localhost`: comprueba el socket local del servidor temporal | `pg_isready -h localhost -U curso -d curso` en `test` |
| `dependency failed to start: container m04-02-…-db-1 is unhealthy` | El health check ha fallado `retries` veces seguidas: margen corto para la carga lenta (con `retries: 3` pasa aquí) o la base de datos no llega a arrancar | `docker inspect --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' <contenedor>` y sube `retries` o revisa `docker compose logs db` |
| `up -d` se queda en `Waiting` mucho tiempo | La carga de datos es lenta (aquí, 10 s a propósito) o el health check nunca pasa | Espera; si supera `interval` × `retries`, revisa el health check |
| `yaml: line 13: mapping values are not allowed in this context` | `condition` puesto debajo de la forma corta (`- db`) | Usa la forma larga: `db:` y debajo `condition: service_healthy` |
| `Bind for 0.0.0.0:8042 failed: port is already allocated` | Sigue vivo otro proyecto con el `8042` (por ejemplo, la solución, proyecto `m04-02-solucion`) | `docker compose ls` y `docker compose -p m04-02-solucion down -v` |
| Desde la terminal la API responde, pero desde ella no se llega a `db` (timeout en los logs) | Reglas de red de Docker del Codespace que bloquean las redes de Compose | `bash scripts/red-docker-codespace.sh` desde la raíz del repositorio (ver abajo) |

Para el último caso:

```bash
# Desde la raíz del repositorio: abre el tráfico entre contenedores de redes de Compose
cd /workspaces/docker-desarrolladores-101 && bash scripts/red-docker-codespace.sh
```

<details>
<summary>Qué hace por dentro (scripts/red-docker-codespace.sh)</summary>

```bash
# En algunos Codespaces conviven reglas de iptables-legacy y de nft. Las legacy dejan
# FORWARD en DROP y solo abren docker0, así que los contenedores de una red de Compose
# (interfaces br-*) no se alcanzan entre sí. Este script abre br-* en esas reglas.
if ! sudo iptables-legacy -S FORWARD 2>/dev/null | grep -q -- '-P FORWARD DROP'; then
  echo "FORWARD legacy no descarta tráfico: no hace falta nada."
  exit 0
fi
for sentido in -i -o; do
  if ! sudo iptables-legacy -C FORWARD "$sentido" br-+ -j ACCEPT 2>/dev/null; then
    sudo iptables-legacy -I FORWARD "$sentido" br-+ -j ACCEPT
  fi
done
echo "Redes de Compose abiertas: los contenedores ya se ven entre sí."
```

</details>

## Conclusiones

### Qué es `depends_on` con condición de salud

Una regla de arranque: «no arranques este servicio hasta que aquel esté **sano**». Se apoya en dos piezas:

```text
db:  healthcheck ──(cada 2 s: pg_isready -h localhost)──► starting → healthy
api: depends_on: db: condition: service_healthy ──► espera a "healthy" y arranca
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| La dependencia declara cuándo está lista | `healthcheck` con `pg_isready` en `db` |
| El health check prueba lo que usa el consumidor | `-h localhost`: TCP, como la API |
| Quien depende espera a la salud, no al arranque | `condition: service_healthy` en `api` |
| Margen suficiente para el arranque más lento | `interval: 2s` × `retries: 30` = 60 s frente a ~11 s reales |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| `depends_on` simple | `Exited (1)` y `Connection refused` en los logs | La API no arranca con una base de datos nueva |
| «A veces funciona» | El segundo `up` arranca bien | Un fallo que solo aparece en CI o en el entorno de otro |
| Health check por socket local | `healthy` con `/run/postgresql:5432` y la API caída | Falsa sensación de seguridad |
| `restart` como sustituto | 7 reinicios y logs llenos de errores | Arranque lento y ruidoso; los fallos reales se camuflan |

### Cómo se perfecciona

- Health checks que comprueban lo que de verdad necesita el consumidor (puerto, credenciales, base de datos concreta).
- `start_period` para que los fallos del arranque no cuenten en `retries` en servicios lentos.
- La API también puede reintentar unos segundos al conectar: la salud ordena el arranque, pero la
  base de datos puede caer después.
- La propia API puede tener su health check para que otros esperen por ella; es el tema de
  [Iniciado frente a disponible](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md).

### En una frase

> 🔑 `depends_on` a secas espera a que el contenedor arranque; para esperar a que la dependencia esté lista hace falta un `healthcheck` que pruebe lo mismo que usará quien depende de ella y `condition: service_healthy`.
