# Lab — Diagnosticar incidencias

[← Página anterior](01-lab-pruebas-en-contenedores.md) · [Siguiente página →](03-lab-iniciado-frente-a-disponible.md)

En este lab practicas un **procedimiento de diagnóstico** sobre un [proyecto Compose](../glosario/04-compose.md#proyecto-compose) con cuatro
averías preparadas (`ejercicios/M05-02-diagnosticar-incidencias/`): una API en Flask que consulta
PostgreSQL y apunta cada consulta en un fichero de registro. El puerto está mal publicado, la API
busca la base de datos con un nombre que no existe, le falta la contraseña y no puede escribir en su
directorio. Cada avería tapa la siguiente: las resuelves una a una con [síntoma](../glosario/05-diagnostico.md#sintoma), [hipótesis](../glosario/05-diagnostico.md#hipotesis), [evidencia](../glosario/05-diagnostico.md#diagnostico-por-evidencias)
y arreglo.

### Objetivo

Comprender qué es un procedimiento de diagnóstico: cómo funciona, cómo debe ser, cómo se detectan
sus debilidades y cómo se mejora.

### Punto de partida

- Codespace del curso abierto (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M05-02-diagnosticar-incidencias/`, con:
  - `app.py`: API con `/salud` (solo dice que el proceso responde) y `/datos` (consulta PostgreSQL y apunta la consulta en `/app/registro/consultas.log`). Al cliente solo le dice «no disponible» o «error interno»; el detalle va a los logs;
  - `Dockerfile`: imagen de la API, que se ejecuta con un [usuario sin privilegios](../glosario/06-publicacion-seguridad.md#user) (`app`);
  - `compose.yaml`: servicios `api` (puerto del host `8052`) y `db` (`postgres:16-alpine`, usuario, clave y base de datos `curso`).
- La versión arreglada, con un comentario en cada avería, está en `solucion/` (proyecto `m05-02-solucion`).

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M05-02-diagnosticar-incidencias
```

Si repites el lab, empieza limpio. Los arreglos que hiciste en los ficheros siguen ahí: para volver
a las averías, recupera los ficheros originales con Git.

```bash
# Elimina contenedores, red e imagen de este proyecto
docker compose down -v --rmi local
```

```bash
# Devuelve compose.yaml y Dockerfile a su estado original (con las averías)
git checkout -- compose.yaml Dockerfile
```

### Qué está pasando

«No funciona» es lo que llega casi siempre: la API no responde, o responde con un error genérico.
Debajo puede haber causas muy distintas, y cada una deja **huellas** distintas. Este lab entrena a
buscarlas con un orden fijo:

| Paso | Qué haces |
|------|-----------|
| **Síntoma** | Describes exactamente qué falla, visto desde fuera (`curl`) |
| **Hipótesis** | Una posible causa, la más barata de comprobar primero |
| **Evidencia** | El comando que la confirma o la descarta, con su salida |
| **Arreglo** | El cambio mínimo, en el fichero que corresponde |
| **Verificación** | Repites el síntoma: o ha desaparecido o aparece el siguiente |

Las cuatro averías son las más habituales al montar una aplicación en contenedores:

| Avería | Dónde se nota | Dónde está |
|--------|---------------|------------|
| Puerto | La conexión se corta antes de llegar a la API | `compose.yaml`, `ports` |
| Nombre (DNS) | La API no encuentra la base de datos | `compose.yaml`, `DB_HOST` |
| Configuración (credencial) | La base de datos rechaza a la API | `compose.yaml`, `environment` |
| Permisos | La API no puede escribir su fichero | `Dockerfile`, propietario del directorio |

### 1 — Levantar el proyecto

```bash
# Construye la imagen de la API y levanta los dos servicios
docker compose up -d --build
```

**Resultado esperado** (sin las líneas de la construcción):

```text
 m05-02-diagnosticar-incidencias-api  Built
 Network m05-02-diagnosticar-incidencias_default  Creating
 Network m05-02-diagnosticar-incidencias_default  Created
 Container m05-02-diagnosticar-incidencias-db-1  Creating
 Container m05-02-diagnosticar-incidencias-db-1  Created
 Container m05-02-diagnosticar-incidencias-api-1  Creating
 Container m05-02-diagnosticar-incidencias-api-1  Created
 Container m05-02-diagnosticar-incidencias-db-1  Starting
 Container m05-02-diagnosticar-incidencias-db-1  Started
 Container m05-02-diagnosticar-incidencias-db-1  Waiting
 Container m05-02-diagnosticar-incidencias-db-1  Healthy
 Container m05-02-diagnosticar-incidencias-api-1  Starting
 Container m05-02-diagnosticar-incidencias-api-1  Started
```

Ningún error: [Compose](../glosario/04-compose.md#docker-compose) ha hecho exactamente lo que pide el fichero. Las averías están en lo que pide.

### 2 — Avería 1: el síntoma

Pide la ruta más sencilla, la que no depende de nada:

```bash
# Pide /salud por el puerto publicado
curl -sS localhost:8052/salud
```

**Resultado esperado:**

```text
curl: (56) Recv failure: Connection reset by peer
```

No es un error de la API (no hay JSON): la conexión se corta antes. **Hipótesis:** el contenedor está
caído, o el [puerto publicado](../glosario/01-contenedores.md#publicacion-de-puertos) no llega a donde escucha la API.

### 3 — Avería 1: la evidencia

Primero, si está vivo y qué puertos publica:

```bash
# Estado y puertos de los servicios
docker compose ps
```

**Resultado esperado** (los tiempos cambian):

```text
NAME                                    IMAGE                                 COMMAND                  SERVICE   CREATED         STATUS                   PORTS
m05-02-diagnosticar-incidencias-api-1   m05-02-diagnosticar-incidencias-api   "gunicorn --bind 0.0…"   api       7 seconds ago   Up 4 seconds             8000/tcp, 0.0.0.0:8052->5000/tcp, [::]:8052->5000/tcp
m05-02-diagnosticar-incidencias-db-1    postgres:16-alpine                    "docker-entrypoint.s…"   db        7 seconds ago   Up 6 seconds (healthy)   5432/tcp
```

La API está `Up`. En `PORTS`, el `8052` del host va al **5000** del contenedor, y aparte figura
`8000/tcp` (el puerto que declara el `EXPOSE` de la imagen) sin publicar. Ahora, en qué puerto escucha
de verdad el proceso:

```bash
# Logs de la API
docker compose logs api
```

**Resultado esperado:**

```text
api-1  | [2026-11-30 21:21:59 +0000] [1] [INFO] Starting gunicorn 23.0.0
api-1  | [2026-11-30 21:21:59 +0000] [1] [INFO] Listening at: http://0.0.0.0:8000 (1)
api-1  | [2026-11-30 21:21:59 +0000] [1] [INFO] Using worker: sync
api-1  | [2026-11-30 21:21:59 +0000] [7] [INFO] Booting worker with pid: 7
```

`Listening at: http://0.0.0.0:8000`. La última prueba: pedir `/salud` **[desde dentro](../glosario/05-diagnostico.md#docker-exec)** del
contenedor, al 8000 (la imagen no trae `curl`; se hace con Python):

```bash
# Petición a /salud desde dentro del contenedor
docker compose exec api python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/salud').read().decode())"
```

**Resultado esperado:**

```text
{"estado":"ok"}
```

**Cómo se lee:** la API funciona y escucha en el 8000; Docker lleva el tráfico del 8052 al 5000, donde
no escucha nadie, y la conexión se corta. Hipótesis confirmada: puerto mal publicado.

### 4 — Avería 1: el arreglo

Abre `compose.yaml` y cambia el puerto del contenedor en `ports`:

```bash
# Abre el fichero de Compose
code compose.yaml
```

```yaml
    ports:
      - "8052:8000"
```

Aplica el cambio. `docker compose up -d` compara el fichero con lo que hay y recrea solo la API:

```bash
# Aplica el cambio de compose.yaml
docker compose up -d
```

**Resultado esperado:**

```text
 Container m05-02-diagnosticar-incidencias-db-1  Running
 Container m05-02-diagnosticar-incidencias-api-1  Recreate
 Container m05-02-diagnosticar-incidencias-api-1  Recreated
 Container m05-02-diagnosticar-incidencias-db-1  Waiting
 Container m05-02-diagnosticar-incidencias-db-1  Healthy
 Container m05-02-diagnosticar-incidencias-api-1  Starting
 Container m05-02-diagnosticar-incidencias-api-1  Started
```

Verifica, después de un par de segundos:

```bash
# Repite el síntoma
curl -sS localhost:8052/salud
```

**Resultado esperado:**

```text
{"estado":"ok"}
```

### 5 — Avería 2: el síntoma y los logs

`/salud` ya responde. Ahora la ruta que usa la base de datos:

```bash
# Pide datos a la API
curl -sS localhost:8052/datos
```

**Resultado esperado:**

```text
{"error":"base de datos no disponible"}
```

La API no dice más al cliente; el detalle está en sus logs. `--tail 3` muestra solo las últimas líneas:

```bash
# Últimas líneas de los logs de la API
docker compose logs api --tail 3
```

**Resultado esperado:**

```text
api-1  | 172.25.0.1 - - [30/Nov/2026:21:22:15 +0000] "GET /salud HTTP/1.1" 200 16 "-" "curl/8.18.0"
api-1  | ERROR No se pudo conectar a la base de datos: [Errno -3] Temporary failure in name resolution
api-1  | 172.25.0.1 - - [30/Nov/2026:21:22:15 +0000] "GET /datos HTTP/1.1" 503 40 "-" "curl/8.18.0"
```

`name resolution`: la API no consigue convertir el nombre del servidor de base de datos en una IP.
**Hipótesis:** la API busca un nombre que no existe en la red del proyecto.

### 6 — Avería 2: la evidencia

¿Qué nombre busca? Las [variables de entorno](../glosario/01-contenedores.md#variable-de-entorno), vistas desde dentro:

```bash
# Variables de entorno del proceso de la API
docker compose exec api env
```

**Resultado esperado** (el `HOSTNAME` cambia):

```text
PATH=/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
HOSTNAME=96f950b4bca6
DB_HOST=postgres
DB_NAME=curso
DB_USER=curso
LANG=C.UTF-8
GPG_KEY=7169605F62C751356D054A26A821E680E5FA6305
PYTHON_VERSION=3.12.16
PYTHON_SHA256=b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c
HOME=/home/app
```

`DB_HOST=postgres`. Pregunta al resolvedor del contenedor por ese nombre (la imagen no trae `ping`
ni `nslookup`; `getent` hace la misma consulta que la aplicación):

```bash
# ¿Resuelve el nombre «postgres»?
docker compose exec api getent hosts postgres
```

**Resultado esperado:** ninguna salida ([código de salida](../glosario/05-diagnostico.md#codigo-de-salida) `2`: nombre no encontrado).

```bash
# ¿Y el nombre del servicio de base de datos, «db»?
docker compose exec api getent hosts db
```

**Resultado esperado** (la IP cambia):

```text
172.25.0.2      db
```

**Cómo se lee:** en una red de Compose, cada servicio se encuentra por el **[nombre del servicio](../glosario/04-compose.md#servicio)**
(`db`), no por el de la imagen (`postgres`). Hipótesis confirmada.

### 7 — Avería 2: el arreglo, y una trampa

Cambia la variable en `compose.yaml`:

```yaml
    environment:
      DB_HOST: db
```

Antes de aplicarlo, **predice**: si reinicias la API con `docker compose restart api`, ¿verá el valor
nuevo?

```bash
# Reinicia el contenedor de la API
docker compose restart api
```

**Resultado esperado:**

```text
 Container m05-02-diagnosticar-incidencias-api-1  Restarting
 Container m05-02-diagnosticar-incidencias-api-1  Started
```

```bash
# ¿Qué valor tiene ahora DB_HOST dentro del contenedor?
docker compose exec api printenv DB_HOST
```

**Resultado esperado:**

```text
postgres
```

`restart` para y arranca **el mismo contenedor**, con la configuración con la que se creó. Las
variables, los puertos y las redes se fijan al crear el contenedor; para aplicar un cambio del
fichero hay que recrearlo:

```bash
# Recrea la API con la configuración nueva
docker compose up -d
```

```bash
# Comprueba el valor
docker compose exec api printenv DB_HOST
```

**Resultado esperado:**

```text
db
```

Es la trampa más cara del diagnóstico: el arreglo era correcto, pero sin recrear parecería que no.

### 8 — Avería 3: la credencial

```bash
# Repite el síntoma
curl -sS localhost:8052/datos
```

**Resultado esperado:**

```text
{"error":"base de datos no disponible"}
```

El mismo mensaje para el cliente, pero la causa ha cambiado:

```bash
# Últimas líneas de los logs de la API
docker compose logs api --tail 2
```

**Resultado esperado:**

```text
api-1  | ERROR No se pudo conectar a la base de datos: connection failed: connection to server at "172.25.0.2", port 5432 failed: fe_sendauth: no password supplied
api-1  | 172.25.0.1 - - [30/Nov/2026:21:22:28 +0000] "GET /datos HTTP/1.1" 503 40 "-" "curl/8.18.0"
```

Ahora sí llega a la base de datos (`172.25.0.2`, puerto `5432`), pero la conexión se rechaza:
`no password supplied`. **Hipótesis:** a la API no le llega la contraseña. Evidencia, con la
configuración con la que Docker creó el contenedor:

```bash
# Variables con las que se creó el contenedor de la API, una por línea
docker inspect --format '{{range .Config.Env}}{{println .}}{{end}}' m05-02-diagnosticar-incidencias-api-1
```

**Resultado esperado:**

```text
DB_USER=curso
DB_HOST=db
DB_NAME=curso
PATH=/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
LANG=C.UTF-8
GPG_KEY=7169605F62C751356D054A26A821E680E5FA6305
PYTHON_VERSION=3.12.16
PYTHON_SHA256=b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c
```

No hay `DB_PASSWORD`. (Lo mismo da `docker compose exec api printenv DB_PASSWORD`: sin salida y código `1`.)
Añádela en `compose.yaml`, con la misma clave que tiene `POSTGRES_PASSWORD` en el servicio `db`:

```yaml
    environment:
      DB_HOST: db
      DB_NAME: curso
      DB_USER: curso
      DB_PASSWORD: curso
```

```bash
# Recrea la API con la variable nueva
docker compose up -d
```

> [!NOTE]
> En este ejercicio la clave va escrita en `compose.yaml` para centrarse en el diagnóstico. En un
> proyecto real va en un fichero `.env` que no se versiona o en un gestor de [secretos](../glosario/03-datos-red-configuracion.md#secreto) (M03 y M06).

### 9 — Avería 4: los permisos

```bash
# Repite el síntoma
curl -sS localhost:8052/datos
```

**Resultado esperado:**

```text
{"error":"error interno"}
```

Un síntoma distinto: la base de datos ya responde y lo que falla es otra cosa.

```bash
# Últimas líneas de los logs de la API
docker compose logs api --tail 2
```

**Resultado esperado:**

```text
api-1  | ERROR No se pudo escribir el registro: [Errno 13] Permission denied: '/app/registro/consultas.log'
api-1  | 172.25.0.1 - - [30/Nov/2026:21:22:39 +0000] "GET /datos HTTP/1.1" 500 26 "-" "curl/8.18.0"
```

**Hipótesis:** el usuario con el que corre la API no puede escribir en `/app/registro`. La evidencia
son dos datos: quién es el proceso y de quién es el directorio.

```bash
# Usuario con el que se ejecuta la API
docker compose exec api id
```

**Resultado esperado:**

```text
uid=10001(app) gid=10001(app) groups=10001(app)
```

```bash
# Propietario y permisos del directorio del registro
docker compose exec api ls -ld /app/registro
```

**Resultado esperado:**

```text
drwxr-xr-x 2 root root 4096 Nov 30 21:21 /app/registro
```

**Cómo se lee:** el directorio es de `root` y solo `root` puede escribir (`rwx` para el dueño, `r-x`
para el resto). El proceso es `app`. Hipótesis confirmada. El origen está en el `Dockerfile`: el
directorio se crea con `RUN mkdir` mientras la construcción aún va como `root`, y después
`USER app` cambia el usuario solo para lo que viene detrás.

### 10 — Avería 4: el arreglo

Abre el `Dockerfile`:

```bash
# Abre el Dockerfile
code Dockerfile
```

Crea el directorio **después** del usuario y dáselo a él. Sustituye el contenido por este:

```dockerfile
FROM python:3.12-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# La API no se ejecuta como root: usuario propio sin privilegios
RUN useradd --uid 10001 app

# Directorio del registro, propiedad del usuario que va a escribir en él
RUN mkdir /app/registro && chown app:app /app/registro
USER app

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "app:app"]
```

Esta vez cambia la imagen, así que hay que reconstruir:

```bash
# Reconstruye la imagen y recrea la API
docker compose up -d --build
```

**Resultado esperado** (sin las líneas de la construcción):

```text
 m05-02-diagnosticar-incidencias-api  Built
 Container m05-02-diagnosticar-incidencias-db-1  Running
 Container m05-02-diagnosticar-incidencias-api-1  Recreate
 Container m05-02-diagnosticar-incidencias-api-1  Recreated
 Container m05-02-diagnosticar-incidencias-db-1  Waiting
 Container m05-02-diagnosticar-incidencias-db-1  Healthy
 Container m05-02-diagnosticar-incidencias-api-1  Starting
 Container m05-02-diagnosticar-incidencias-api-1  Started
```

### 11 — Verificación final

```bash
# El síntoma original
curl -sS localhost:8052/datos
```

**Resultado esperado:**

```text
{"bd":"PostgreSQL 16.16"}
```

```bash
# El directorio ahora es del usuario de la API
docker compose exec api ls -ld /app/registro
```

**Resultado esperado:**

```text
drwxr-xr-x 1 app app 4096 Nov 30 21:22 /app/registro
```

```bash
# Lo que ha apuntado la API (una línea por consulta; las horas cambian)
docker compose exec api cat /app/registro/consultas.log
```

**Resultado esperado** (tras dos peticiones a `/datos`):

```text
2026-11-30T21:22:50.154426 consulta servida
2026-11-30T21:22:50.169746 consulta servida
```

Tu `compose.yaml` y tu `Dockerfile` deberían coincidir con los de `solucion/` (salvo los comentarios
y el `name:` del proyecto).

## Comprueba tu entendimiento

**La huella de cada avería**
Sin mirar la página, di qué comando y qué salida te habría dado la evidencia de cada una.
→ Puerto: `docker compose ps` (`8052->5000`) frente a `logs` (`Listening at: http://0.0.0.0:8000`).
Nombre: `exec api getent hosts postgres` sin salida. Credencial: `fe_sendauth: no password supplied`
en los logs y `DB_PASSWORD` ausente en `inspect`. Permisos: `Permission denied` en los logs,
`id` (`app`) frente a `ls -ld` (`root`).

## Investiga

**¿Qué pide el fichero, ya resuelto?** `docker compose config` muestra la configuración completa tal
como la entiende Compose: con los valores por defecto y las rutas resueltas. Es la otra mitad de la
comparación «lo que pide el fichero / lo que tiene el contenedor» (`inspect`).

```bash
# Configuración resuelta del servicio api y de lo que necesita
docker compose config api
```

```text
name: m05-02-diagnosticar-incidencias
services:
  api:
    build:
      context: /workspaces/docker-desarrolladores-101/ejercicios/M05-02-diagnosticar-incidencias
      dockerfile: Dockerfile
    depends_on:
      db:
        condition: service_healthy
        required: true
    environment:
      DB_HOST: db
      DB_NAME: curso
      DB_PASSWORD: curso
      DB_USER: curso
    networks:
      default: null
    ports:
      - mode: ingress
        target: 8000
        published: "8052"
        protocol: tcp
...
```

(Se omite el servicio `db` y la red.) `target: 8000` y `published: "8052"` son la forma larga de
`"8052:8000"`: si el `target` no coincide con el puerto del `Listening at` de los logs, ya tienes la
avería 1.

**¿Le faltan recursos a algún servicio?** Ninguna de las cuatro averías era de recursos; la
comprobación es una línea:

```bash
# Consumo de los dos contenedores, una sola medida
docker stats --no-stream m05-02-diagnosticar-incidencias-api-1 m05-02-diagnosticar-incidencias-db-1
```

```text
CONTAINER ID   NAME                                    CPU %     MEM USAGE / LIMIT     MEM %     NET I/O           BLOCK I/O        PIDS
a6101e8bed10   m05-02-diagnosticar-incidencias-api-1   0.01%     39.32MiB / 31.12GiB   0.12%     13.2kB / 5.84kB   4.1kB / 4.1kB    2
dfcf318c4a6e   m05-02-diagnosticar-incidencias-db-1    2.03%     19.84MiB / 31.12GiB   0.06%     4.27kB / 1.6kB    864kB / 28.7kB   6
```

(Las cifras cambian en cada medida y el límite de memoria es el de la máquina.)

## Experimenta

Ante la avería de permisos, un compañero propone el arreglo rápido: añadir `user: root` al servicio
`api` en `compose.yaml` y dejar el `Dockerfile` como estaba. **Predice:** ¿funcionará `/datos`? ¿Qué
dirá `id`?

1. Vuelve a dejar el `Dockerfile` original:

   ```bash
   # Recupera el Dockerfile con la avería de permisos
   git checkout -- Dockerfile
   ```

2. En `compose.yaml`, debajo de `build: .` del servicio `api`, añade:

   ```yaml
       user: root
   ```

3. Reconstruye, espera un par de segundos y prueba:

   ```bash
   # Reconstruye y recrea la API
   docker compose up -d --build
   ```

   ```bash
   # El síntoma
   curl -sS localhost:8052/datos
   ```

   ```bash
   # ¿Con qué usuario corre?
   docker compose exec api id
   ```

**Resultado:**

```text
{"bd":"PostgreSQL 16.16"}
```

```text
uid=0(root) gid=0(root) groups=0(root)
```

Funciona, y por eso es peligroso: el síntoma desaparece, pero la API vuelve a correr como `root`,
justo lo que el `USER app` del `Dockerfile` quería evitar. Un fallo de la aplicación ahora tendría
todos los permisos dentro del contenedor. El arreglo correcto es el del paso 10: que el directorio sea
del usuario que escribe en él. Quita `user: root` y vuelve a poner tu `Dockerfile` arreglado (el de
`solucion/`):

```bash
# Copia el Dockerfile arreglado de la solución
cp solucion/Dockerfile Dockerfile
```

```bash
# Reconstruye y recrea la API
docker compose up -d --build
```

## Reto

### 1 — Mismo mensaje, otra causa

**La situación:** con todo arreglado, alguien para la base de datos para hacer una copia y se le
olvida arrancarla. Un usuario avisa de que `/datos` devuelve «base de datos no disponible» y en los
logs aparece **el mismo error** que en la avería 2: `Temporary failure in name resolution`. Un
compañero concluye que alguien ha vuelto a cambiar `DB_HOST`.

**Qué haces:** provoca la situación y diagnostícala con el procedimiento, sin mirar `compose.yaml`:

```bash
# Para la base de datos (lo que hizo «alguien»)
docker compose stop db
```

Repite el síntoma, mira los logs, comprueba el nombre desde dentro y busca la evidencia que
diferencia esta causa de la avería 2. Después arréglalo y verifica.

**Pistas:** `printenv DB_HOST` te dice qué nombre busca. El [DNS interno](../glosario/03-datos-red-configuracion.md#dns-interno) de Docker solo responde por
contenedores **en marcha**. `docker compose ps` sin `-a` no enseña los contenedores parados.

**Lo que buscas:** una evidencia que descarte la hipótesis del compañero y otra que confirme la causa
real; el arreglo con un solo comando; `/datos` respondiendo otra vez.

<details>
<summary>Ver solución</summary>

El síntoma y los logs, idénticos a la avería 2:

```bash
# Síntoma
curl -sS localhost:8052/datos
```

```text
{"error":"base de datos no disponible"}
```

```bash
# Logs
docker compose logs api --tail 2
```

```text
api-1  | ERROR No se pudo conectar a la base de datos: [Errno -3] Temporary failure in name resolution
api-1  | 172.25.0.1 - - [30/Nov/2026:21:22:57 +0000] "GET /datos HTTP/1.1" 503 40 "-" "curl/8.18.0"
```

`docker compose exec api printenv DB_HOST` da `db`: la hipótesis del compañero queda descartada. Aun
así, `db` no se resuelve:

```bash
# ¿Resuelve «db»?
docker compose exec api getent hosts db
```

Sin salida. La evidencia que lo explica está en el estado de los servicios, incluidos los parados:

```bash
# Todos los servicios del proyecto, también los parados
docker compose ps -a
```

```text
NAME                                    IMAGE                                 COMMAND                  SERVICE   CREATED              STATUS                              PORTS
m05-02-diagnosticar-incidencias-api-1   m05-02-diagnosticar-incidencias-api   "gunicorn --bind 0.0…"   api       12 seconds ago       Up 11 seconds                       0.0.0.0:8052->8000/tcp, [::]:8052->8000/tcp
m05-02-diagnosticar-incidencias-db-1    postgres:16-alpine                    "docker-entrypoint.s…"   db        About a minute ago   Exited (0) Less than a second ago   
```

`db` está `Exited (0)`: parado de forma ordenada, no caído por un error. Un contenedor parado
desaparece del DNS de la red, así que el síntoma es el mismo que con un nombre mal escrito. El arreglo:

```bash
# Arranca otra vez la base de datos
docker compose start db
```

```bash
# Verificación
curl -sS localhost:8052/datos
```

```text
{"bd":"PostgreSQL 16.16"}
```

En un entorno real, la API habría seguido `Up` todo el rato: nada en `ps` habría avisado de que no
servía datos. Eso es lo que resuelve un [health check](../glosario/04-compose.md#health-check) que pruebe la base de datos
([03 — Iniciado frente a disponible](03-lab-iniciado-frente-a-disponible.md)).

**La regla:** un mismo mensaje de error puede venir de causas distintas; la hipótesis se confirma con
una evidencia que la **distinga** de las demás, no con el mensaje.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| Has corregido `compose.yaml` y el error sigue igual | Has usado `docker compose restart`, que no aplica la configuración nueva | `docker compose up -d` |
| Has corregido el `Dockerfile` y el `Permission denied` sigue | No has reconstruido la imagen | `docker compose up -d --build` |
| `service "api" is not running` al hacer `exec` | La API no está en marcha (por ejemplo, tras un `down`) | `docker compose up -d` |
| `Bind for 0.0.0.0:8052 failed: port is already allocated` | Sigue vivo otro proyecto con el `8052` (por ejemplo, la solución, proyecto `m05-02-solucion`) | `docker compose -p m05-02-solucion down -v` |
| Con todo arreglado, la API sigue sin llegar a `db` (tiempo agotado en los logs), aunque `getent hosts db` devuelve una IP; desde la terminal, `curl` a la API sí responde | Reglas de red de Docker del Codespace que bloquean las redes de Compose | `bash scripts/red-docker-codespace.sh` desde la raíz del repositorio (ver abajo) |

```bash
# Aplica cambios de compose.yaml y de la imagen, recreando lo necesario
docker compose up -d --build
```

```bash
# Elimina el proyecto de la solución si ocupa el puerto
docker compose -p m05-02-solucion down -v
```

Para el problema de red del Codespace:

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

Para terminar, deja limpio el proyecto:

```bash
# Elimina contenedores, red e imagen de este lab
docker compose down -v --rmi local
```

## Conclusiones

### Qué es un procedimiento de diagnóstico

Una forma de ir del síntoma a la causa sin probar arreglos a ciegas: una hipótesis cada vez, un
comando que la confirma o la descarta, el arreglo mínimo y la verificación repitiendo el síntoma. En
este lab, cada arreglo destapaba la avería siguiente, y solo la verificación lo hacía visible.

```text
síntoma (curl) ──► hipótesis ──► evidencia (ps · logs · exec · inspect) ──► arreglo ──► verificación
     ▲                                                                                    │
     └──────────────────────── aparece el siguiente síntoma ─────────────────────────────┘
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Síntoma preciso, visto desde fuera | `curl` a `/salud` y a `/datos`, con el texto exacto |
| De lo barato a lo caro | `ps` → `logs` → `exec` → `inspect` |
| Mirar desde dentro del contenedor | `exec api env`, `getent hosts`, `id`, `ls -ld`, petición interna |
| Comparar lo que se pide con lo que hay | `docker compose config` frente a `docker inspect` |
| Aplicar el arreglo de forma que surta efecto | `up -d` (no `restart`); `up -d --build` si cambia la imagen |
| Verificar repitiendo el síntoma | `curl` tras cada arreglo |

### Dónde se rompe y cómo lo has detectado

| Avería | Evidencia | Arreglo |
|--------|-----------|---------|
| Puerto | `ps`: `8052->5000`; `logs`: `Listening at: …:8000` | `"8052:8000"` |
| Nombre de servicio | `getent hosts postgres` sin salida; `getent hosts db` con IP | `DB_HOST: db` |
| Credencial | `fe_sendauth: no password supplied`; sin `DB_PASSWORD` en `inspect` | Añadir `DB_PASSWORD` |
| Permisos | `Permission denied`; `id` = `app`, directorio de `root` | `chown app:app` en el `Dockerfile` |
| Dependencia parada (reto) | Mismo error que el nombre; `ps -a`: `db Exited (0)` | `docker compose start db` |

Y dos formas de engañarse: `restart` (el arreglo parece no funcionar) y `user: root` (el síntoma
desaparece y el problema de fondo queda).

### Cómo se perfecciona

Con aplicaciones que dejan en los logs un error **concreto** (aquí, cada `except` escribe la causa
real), con un health check que convierte «no llega a la base de datos» en un estado visible en `ps`
(lab 03), y con imágenes que traen las herramientas mínimas para mirar desde dentro (`getent` está;
`curl` y `ping` no) o, si no las traen, sabiendo hacer la misma pregunta con lo que hay.

### En una frase

> 🔑 Diagnosticar es elegir el comando que distingue una causa de las demás: el mensaje de error dice dónde mirar, la evidencia dice qué es.
