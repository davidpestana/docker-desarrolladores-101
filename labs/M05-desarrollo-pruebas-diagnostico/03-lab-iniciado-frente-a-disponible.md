# Lab — Iniciado frente a disponible

[← Página anterior](02-lab-diagnosticar-incidencias.md) · [Siguiente página →](04-lab-codigos-de-salida-y-apagado.md)

En este lab practicas el **[health check](../glosario/04-compose.md#health-check)** con una API que tarda 20 segundos en estar lista y que
depende de PostgreSQL (`ejercicios/M05-03-iniciado-frente-a-disponible/`). Compruebas que `Up` solo
dice que el proceso existe, añades una comprobación de salud en [Compose](../glosario/04-compose.md#docker-compose), sigues los estados
`starting → healthy`, tiras la base de datos para ver `unhealthy` y la recuperas. Al final haces que
otro servicio espere a que la API esté disponible, no solo [iniciada](../glosario/05-diagnostico.md#iniciado-disponible).

### Objetivo

Comprender qué es un health check: cómo funciona, cómo debe ser, cómo se detectan sus debilidades y
cómo se mejora.

### Punto de partida

- Codespace del curso abierto (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M05-03-iniciado-frente-a-disponible/`, con:
  - `app.py`: API cuyo `/salud` responde `503` mientras no han pasado `ARRANQUE_SEGUNDOS` desde que arrancó o si no llega a la base de datos, y `200` cuando está lista;
  - `comprobar_salud.py`: script que pregunta a `/salud` y sale con `0` si responde `200` y con `1` si no;
  - `compose.yaml`: servicios `api` (puerto del host `8053`, `ARRANQUE_SEGUNDOS: "20"`, **sin** health check) y `db` (`postgres:16-alpine`, con health check).
- La solución completa está en `solucion/` (proyecto `m05-03-solucion`).

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M05-03-iniciado-frente-a-disponible
```

Si repites el lab, empieza limpio:

```bash
# Elimina contenedores, red e imagen de este proyecto
docker compose down -v --rmi local
```

### Qué está pasando

Una API real no está lista en cuanto arranca su proceso: carga configuración, calienta cachés,
aplica migraciones, abre conexiones. Durante ese tiempo el contenedor está `Up`, pero las peticiones
fallan. Y una API que ya estaba lista deja de estarlo si cae su base de datos, aunque el proceso siga
vivo. Para Docker, sin más información, todo eso es `Up`.

Un **health check** le da esa información: un comando que Docker ejecuta **dentro** del contenedor
cada cierto tiempo. Si termina con código `0`, la comprobación pasa; si no, falla.

| Parámetro | Qué controla | En este lab |
|-----------|--------------|-------------|
| `test` | El comando que se ejecuta | `python comprobar_salud.py` |
| `interval` | Cada cuánto se ejecuta | `5s` |
| `timeout` | Cuánto puede tardar antes de contar como fallo | `3s` |
| `retries` | Cuántos fallos **seguidos** hacen falta para `unhealthy` | `3` |
| `start_period` | [Margen de arranque](../glosario/05-diagnostico.md#start-period): los fallos dentro de él no cuentan | `30s` |

| En un proyecto real | En este laboratorio |
|---------------------|---------------------|
| Arranque lento (migraciones, caché) | `ARRANQUE_SEGUNDOS: "20"` |
| Endpoint de salud de la API | `/salud`: `503` arrancando o sin base de datos, `200` lista |
| Caída de una dependencia | `docker compose stop db` |
| Un cliente que necesita la API | Servicio `informe` del reto |

### 1 — Ver el endpoint de salud

Abre `app.py`:

```bash
# Abre la API
code app.py
```

La parte que decide si la API está disponible:

```python
def problema():
    """Devuelve por qué la API no está lista, o None si lo está."""
    faltan = ARRANQUE_SEGUNDOS - (time.monotonic() - INICIO)
    if faltan > 0:
        return f"arrancando (faltan {faltan:.0f} s)"
    try:
        consultar("SELECT 1")
    except psycopg.OperationalError as error:
        log.warning("Sin base de datos: %s", error)
        return "sin base de datos"
    return None


@app.get("/salud")
def salud():
    # Disponible = ha terminado de arrancar y llega a la base de datos
    motivo = problema()
    if motivo:
        return jsonify(estado=motivo), 503
    return jsonify(estado="lista")
```

«Disponible» aquí son dos condiciones: haber terminado de arrancar y poder hablar con la base de datos.

### 2 — Arrancar sin health check

```bash
# Construye la imagen y levanta api y db
docker compose up -d --build
```

```bash
# Estado de los servicios, justo después
docker compose ps
```

**Resultado esperado** (los tiempos cambian):

```text
NAME                                        IMAGE                                     COMMAND                  SERVICE   CREATED         STATUS                   PORTS
m05-03-iniciado-frente-a-disponible-api-1   m05-03-iniciado-frente-a-disponible-api   "gunicorn --bind 0.0…"   api       2 seconds ago   Up Less than a second    0.0.0.0:8053->8000/tcp, [::]:8053->8000/tcp
m05-03-iniciado-frente-a-disponible-db-1    postgres:16-alpine                        "docker-entrypoint.s…"   db        2 seconds ago   Up 2 seconds (healthy)   5432/tcp
```

La API está `Up`. Pregúntale a ella, con `-i` para ver también el código HTTP:

```bash
# Pide /salud mostrando la cabecera de la respuesta
curl -sS -i localhost:8053/salud
```

**Resultado esperado** (la fecha y los segundos que faltan cambian):

```text
HTTP/1.1 503 SERVICE UNAVAILABLE
Server: gunicorn
Date: Mon, 30 Nov 2026 21:24:55 GMT
Connection: close
Content-Type: application/json
Content-Length: 38

{"estado":"arrancando (faltan 18 s)"}
```

```bash
# Y la ruta que da servicio
curl -sS localhost:8053/datos
```

**Resultado esperado:**

```text
{"error":"arrancando (faltan 18 s)"}
```

**Iniciada, pero no disponible.** Espera unos 20 segundos y repite:

```bash
# Pide /salud otra vez
curl -sS -i localhost:8053/salud
```

**Resultado esperado:**

```text
HTTP/1.1 200 OK
Server: gunicorn
Date: Mon, 30 Nov 2026 21:25:15 GMT
Connection: close
Content-Type: application/json
Content-Length: 19

{"estado":"lista"}
```

```bash
# ¿Qué sabe Docker de la salud de la API?
docker inspect --format '{{json .State.Health}}' m05-03-iniciado-frente-a-disponible-api-1
```

**Resultado esperado:**

```text
null
```

Sin health check, Docker no tiene ningún dato de salud: solo sabe que el proceso existe.

### 3 — Tirar la base de datos sin health check

Para la base de datos y mira qué cambia:

```bash
# Para el servicio db
docker compose stop db
```

```bash
# La API, desde fuera
curl -sS localhost:8053/salud
```

**Resultado esperado:**

```text
{"estado":"sin base de datos"}
```

```bash
# Estado de todos los servicios
docker compose ps -a
```

**Resultado esperado:**

```text
NAME                                        IMAGE                                     COMMAND                  SERVICE   CREATED          STATUS                              PORTS
m05-03-iniciado-frente-a-disponible-api-1   m05-03-iniciado-frente-a-disponible-api   "gunicorn --bind 0.0…"   api       31 seconds ago   Up 29 seconds                       0.0.0.0:8053->8000/tcp, [::]:8053->8000/tcp
m05-03-iniciado-frente-a-disponible-db-1    postgres:16-alpine                        "docker-entrypoint.s…"   db        31 seconds ago   Exited (0) Less than a second ago   
```

La API no puede servir nada y sigue `Up 29 seconds`, sin ninguna marca. Vuelve a arrancar la base de
datos:

```bash
# Arranca otra vez db
docker compose start db
```

### 4 — Probar la comprobación a mano

Antes de dársela a Docker, ejecuta la comprobación tú mismo para ver qué hace. Abre el script:

```bash
# Abre el script de comprobación
code comprobar_salud.py
```

```python
try:
    with urllib.request.urlopen("http://localhost:8000/salud", timeout=2) as respuesta:
        print(respuesta.status, respuesta.read().decode().strip())
except urllib.error.HTTPError as error:
    # La API responde, pero con un código de error (503 mientras no está lista)
    print(error.code, error.read().decode().strip())
    sys.exit(1)
except OSError as error:
    # Ni siquiera responde (proceso caído, puerto equivocado, tiempo agotado)
    print("sin respuesta:", error)
    sys.exit(1)
```

La imagen `python:3.12-slim` no trae `curl`; la comprobación usa Python, que sí está. Ejecútala dentro
del contenedor, como lo hará Docker. Para verla fallar, recrea la API (vuelve a contar los 20 s) y
lánzala enseguida:

```bash
# Recrea la API: vuelve a arrancar desde cero
docker compose up -d --force-recreate api
```

```bash
# Ejecuta la comprobación dentro del contenedor
docker compose exec api python comprobar_salud.py
```

**Resultado esperado** (los segundos cambian):

```text
503 {"estado":"arrancando (faltan 17 s)"}
```

```bash
# Código de salida de la comprobación
echo $?
```

**Resultado esperado:**

```text
1
```

Ese `1` es lo único que Docker mira: `0` pasa, cualquier otro falla. Lo que imprime se guarda para
consultarlo después.

### 5 — Añadir el health check

Abre `compose.yaml` y añade el bloque `healthcheck` al servicio `api`, debajo de `environment`:

```bash
# Abre el fichero de Compose
code compose.yaml
```

```yaml
    healthcheck:
      test: ["CMD", "python", "comprobar_salud.py"]
      interval: 5s
      timeout: 3s
      retries: 3
      start_period: 30s
```

Aplica el cambio (recrea la API):

```bash
# Recrea la API con el health check
docker compose up -d
```

### 6 — Ver `starting → healthy`

Consulta el estado varias veces, cada pocos segundos. `--format` deja solo el nombre y el estado:

```bash
# Nombre y estado de la API
docker compose ps api --format '{{.Name}}  {{.Status}}'
```

**Resultado esperado** (consultas cada 4 s; los segundos varían ligeramente):

```text
m05-03-iniciado-frente-a-disponible-api-1  Up Less than a second (health: starting)
m05-03-iniciado-frente-a-disponible-api-1  Up 4 seconds (health: starting)
m05-03-iniciado-frente-a-disponible-api-1  Up 8 seconds (health: starting)
m05-03-iniciado-frente-a-disponible-api-1  Up 12 seconds (health: starting)
m05-03-iniciado-frente-a-disponible-api-1  Up 16 seconds (health: starting)
m05-03-iniciado-frente-a-disponible-api-1  Up 20 seconds (healthy)
m05-03-iniciado-frente-a-disponible-api-1  Up 24 seconds (healthy)
```

Mientras la API arranca, `health: starting`; en cuanto pasa la primera comprobación, `healthy`. El
detalle de cada comprobación está en `inspect`:

```bash
# Estado de salud completo de la API
docker inspect --format '{{json .State.Health}}' m05-03-iniciado-frente-a-disponible-api-1
```

**Resultado esperado** (las horas cambian):

```text
{"Status":"healthy","FailingStreak":0,"Log":[{"Start":"2026-11-30T22:26:25.973594846+01:00","End":"2026-11-30T22:26:26.071667125+01:00","ExitCode":1,"Output":"503 {\"estado\":\"arrancando (faltan 15 s)\"}\n"},{"Start":"2026-11-30T22:26:31.072391794+01:00","End":"2026-11-30T22:26:31.153857179+01:00","ExitCode":1,"Output":"503 {\"estado\":\"arrancando (faltan 10 s)\"}\n"},{"Start":"2026-11-30T22:26:36.155138019+01:00","End":"2026-11-30T22:26:36.253270426+01:00","ExitCode":1,"Output":"503 {\"estado\":\"arrancando (faltan 5 s)\"}\n"},{"Start":"2026-11-30T22:26:41.253829897+01:00","End":"2026-11-30T22:26:41.346612363+01:00","ExitCode":0,"Output":"200 {\"estado\":\"lista\"}\n"},{"Start":"2026-11-30T22:26:46.347143489+01:00","End":"2026-11-30T22:26:46.437442219+01:00","ExitCode":0,"Output":"200 {\"estado\":\"lista\"}\n"}]}
```

**Cómo se lee:**

| Campo | Qué dice |
|-------|----------|
| `Status` | Estado actual: `starting`, `healthy` o `unhealthy` |
| `FailingStreak` | Fallos seguidos ahora mismo (`0`: la última pasó) |
| `Log` | Las **cinco** últimas comprobaciones, con su `ExitCode` y lo que imprimió el comando |

Tres comprobaciones fallaron (`ExitCode 1`, «arrancando») y no por eso pasó a `unhealthy`: estaban
dentro del `start_period` de 30 s.

### 7 — Caída de la dependencia: `unhealthy`

Para la base de datos y sigue el estado de la API:

```bash
# Para el servicio db
docker compose stop db
```

```bash
# Estado de la API (repítelo cada 5 s)
docker compose ps api --format '{{.Name}}  {{.Status}}'
```

**Resultado esperado** (consultas cada 5 s):

```text
m05-03-iniciado-frente-a-disponible-api-1  Up 35 seconds (healthy)
m05-03-iniciado-frente-a-disponible-api-1  Up 40 seconds (healthy)
m05-03-iniciado-frente-a-disponible-api-1  Up 45 seconds (healthy)
m05-03-iniciado-frente-a-disponible-api-1  Up 50 seconds (unhealthy)
m05-03-iniciado-frente-a-disponible-api-1  Up 55 seconds (unhealthy)
```

Sigue `healthy` unos 15 segundos (tres fallos seguidos × 5 s) y pasa a `unhealthy`. Lo que vio cada
comprobación, en una línea por comprobación:

```bash
# Código de salida y salida de las últimas comprobaciones
docker inspect --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' m05-03-iniciado-frente-a-disponible-api-1
```

**Resultado esperado:**

```text
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
```

```bash
# ¿Ha hecho Docker algo con la API?
docker inspect --format 'reinicios={{.RestartCount}} estado={{.State.Status}}' m05-03-iniciado-frente-a-disponible-api-1
```

**Resultado esperado:**

```text
reinicios=0 estado=running
```

`unhealthy` es una **marca**, no una acción: Docker no reinicia ni para la API. Además, reiniciarla
no arreglaría nada, porque el problema está en la base de datos.

### 8 — Recuperación: `healthy` otra vez

```bash
# Arranca otra vez db
docker compose start db
```

```bash
# Estado de la API (repítelo cada 4 s)
docker compose ps api --format '{{.Name}}  {{.Status}}'
```

**Resultado esperado:**

```text
m05-03-iniciado-frente-a-disponible-api-1  Up About a minute (unhealthy)
m05-03-iniciado-frente-a-disponible-api-1  Up About a minute (unhealthy)
m05-03-iniciado-frente-a-disponible-api-1  Up About a minute (healthy)
```

```bash
# Las últimas comprobaciones
docker inspect --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' m05-03-iniciado-frente-a-disponible-api-1
```

**Resultado esperado:**

```text
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
0 200 {"estado":"lista"}
0 200 {"estado":"lista"}
```

Basta **una** comprobación buena para volver a `healthy`: `retries` solo se aplica a los fallos.

## Comprueba tu entendimiento

**Iniciado frente a disponible**
Con la API `healthy`, ejecuta `docker compose restart api` y, enseguida, `docker compose ps api` y
`curl -sS localhost:8053/salud`.
→ `ps` muestra `Up … (health: starting)` y `curl` devuelve `{"estado":"arrancando (faltan … s)"}`: el
contenedor está iniciado y Docker ya sabe que aún no está disponible. Unos 20 s después, `healthy`.

## Investiga

**¿Qué hay en los logs de la API cuando falla la comprobación?** Las comprobaciones son peticiones
HTTP de verdad: dejan rastro en el log de acceso, con el agente `Python-urllib`, y el aviso de la API
dice por qué no está lista:

```bash
# Últimas líneas de los logs de la API (con db parada)
docker compose logs api --tail 3
```

```text
api-1  | 127.0.0.1 - - [30/Nov/2026:21:27:11 +0000] "GET /salud HTTP/1.1" 503 31 "-" "Python-urllib/3.12"
api-1  | WARNING Sin base de datos: [Errno -3] Temporary failure in name resolution
api-1  | 127.0.0.1 - - [30/Nov/2026:21:27:16 +0000] "GET /salud HTTP/1.1" 503 31 "-" "Python-urllib/3.12"
```

La petición llega desde `127.0.0.1`: el comando se ejecuta dentro del mismo contenedor. Por eso la
comprobación usa `localhost:8000` (el puerto interno) y no el `8053` del host.

## Experimenta

Un compañero copia el health check de otro proyecto: `test: ["CMD", "curl", "-f", "http://localhost:8000/salud"]`.
**Predice antes de probar:** la API funciona y responde `200`; ¿qué estado tendrá?

1. En `compose.yaml`, cambia la línea `test` del health check de `api`:

   ```yaml
         test: ["CMD", "curl", "-f", "http://localhost:8000/salud"]
   ```

2. Aplica el cambio y espera unos 50 segundos (30 de margen de arranque y 3 fallos × 5 s):

   ```bash
   # Recrea la API con el health check nuevo
   docker compose up -d
   ```

3. Mira la API desde fuera y su estado:

   ```bash
   # La API, desde fuera
   curl -sS localhost:8053/salud
   ```

   ```bash
   # Su estado para Docker
   docker compose ps api --format '{{.Name}}  {{.Status}}'
   ```

**Resultado:**

```text
{"estado":"lista"}
```

```text
m05-03-iniciado-frente-a-disponible-api-1  Up 47 seconds (unhealthy)
```

```bash
# Por qué falla la comprobación
docker inspect --format '{{json .State.Health}}' m05-03-iniciado-frente-a-disponible-api-1
```

Extracto (las cinco entradas del `Log` son iguales; se muestran las dos primeras):

```text
{"Status":"unhealthy","FailingStreak":15,"Log":[{"Start":"2026-11-30T22:29:02.042937508+01:00","End":"2026-11-30T22:29:02.077116147+01:00","ExitCode":-1,"Output":"OCI runtime exec failed: exec failed: unable to start container process: exec: \"curl\": executable file not found in $PATH: unknown"},{"Start":"2026-11-30T22:29:07.077853247+01:00","End":"2026-11-30T22:29:07.109832388+01:00","ExitCode":-1,"Output":"OCI runtime exec failed: exec failed: unable to start container process: exec: \"curl\": executable file not found in $PATH: unknown"},
...
```

La API está perfectamente y Docker la marca `unhealthy`: el comando ni siquiera existe en la imagen
(`ExitCode -1`, `executable file not found`). Un health check prueba el **comando**, no la API; si el
comando está mal, el estado no dice nada de la aplicación. Vuelve a poner
`test: ["CMD", "python", "comprobar_salud.py"]` y aplica con `docker compose up -d`.

## Mejora

El health check está en `compose.yaml`, así que solo existe cuando la imagen se arranca con este
Compose. Con `HEALTHCHECK` en el `Dockerfile`, la comprobación **viaja con la imagen**: la tiene
cualquiera que la ejecute, con `docker run`, con otro Compose o en otro entorno.

Añade al `Dockerfile`, antes del `CMD`:

```bash
# Abre el Dockerfile
code Dockerfile
```

```dockerfile
# La comprobación de salud viaja con la imagen: vale para docker run y para Compose
# (si compose.yaml define la suya, manda la de Compose).
# La imagen no trae curl: la comprobación es un script de Python.
HEALTHCHECK --interval=5s --timeout=3s --retries=3 --start-period=30s \
  CMD ["python", "comprobar_salud.py"]
```

Construye la imagen con un nombre propio y mira la configuración que lleva dentro:

```bash
# Construye la imagen con el HEALTHCHECK
docker build -t salud:m05-03 .
```

```bash
# Health check guardado en la imagen
docker image inspect --format '{{json .Config.Healthcheck}}' salud:m05-03
```

**Resultado esperado:**

```text
{"Test":["CMD","python","comprobar_salud.py"],"Interval":5000000000,"Timeout":3000000000,"StartPeriod":30000000000,"Retries":3}
```

(Los tiempos van en nanosegundos: `5000000000` son 5 s.) Arráncala sin Compose y sin base de datos,
con un arranque corto:

```bash
# Arranca la imagen sola, sin base de datos
docker run -d --name m05-03-salud -e ARRANQUE_SEGUNDOS=5 salud:m05-03
```

```bash
# Estado a los 10 s y, otra vez, a los 50 s
docker ps --filter name=m05-03-salud --format '{{.Names}}  {{.Status}}'
```

**Resultado esperado:**

```text
m05-03-salud  Up 10 seconds (health: starting)
```

```text
m05-03-salud  Up 50 seconds (unhealthy)
```

```bash
# Por qué
docker inspect --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' m05-03-salud
```

```text
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
1 503 {"estado":"sin base de datos"}
```

Sin una línea de Compose, la imagen sabe decir que no está disponible y por qué. Borra el contenedor
de prueba:

```bash
# Elimina el contenedor de la mejora
docker rm -f m05-03-salud
```

## Reto

### 1 — Un cliente que espera a que la API esté disponible

**La situación:** el equipo añade un servicio `informe` que, al arrancar, pide `/datos` a la API una
vez, imprime el resultado y termina. Con `depends_on: - api` falla siempre en un Compose recién
levantado. Un compañero propone meter un `sleep 30` antes de la petición.

**Qué haces:** añade el servicio al final de `compose.yaml` (dentro de `services`) primero tal como lo
escribió el equipo, y comprueba que falla:

```yaml
  informe:
    image: python:3.12-slim
    command: ["python", "-c", "import urllib.request; print(urllib.request.urlopen('http://api:8000/datos').read().decode())"]
    depends_on:
      - api
```

```bash
# Empieza de cero y levanta todo
docker compose down
```

```bash
# Levanta los tres servicios
docker compose up -d
```

Mira cómo terminó `informe` (`docker compose ps -a informe` y `docker compose logs informe`). Después
cámbialo para que espere a que la API esté **disponible**, sin `sleep`, y repite `down` y `up -d`.

**Pistas:** `depends_on` admite la forma larga con `condition:`; ya la usa `api` con `db`. La
condición que necesitas se apoya en el health check de `api`.

**Lo que buscas:** `informe` termina con `Exited (0)` y en sus logs aparece `{"bd":"PostgreSQL 16.16"}`.

<details>
<summary>Ver solución</summary>

Con `depends_on` simple, `informe` arranca en cuanto el contenedor de la API ha arrancado:

```text
NAME                                            IMAGE              COMMAND                  SERVICE   CREATED         STATUS                     PORTS
m05-03-iniciado-frente-a-disponible-informe-1   python:3.12-slim   "python -c 'import u…"   informe   6 seconds ago   Exited (1) 2 seconds ago   
```

```text
informe-1  |   File "/usr/local/lib/python3.12/urllib/request.py", line 639, in http_error_default
informe-1  |     raise HTTPError(req.full_url, code, msg, hdrs, fp)
informe-1  | urllib.error.HTTPError: HTTP Error 503: SERVICE UNAVAILABLE
```

El cambio:

```yaml
  informe:
    image: python:3.12-slim
    command: ["python", "-c", "import urllib.request; print(urllib.request.urlopen('http://api:8000/datos').read().decode())"]
    depends_on:
      api:
        condition: service_healthy
```

Tras `docker compose down`, `docker compose up -d` se queda esperando a la API (en la prueba, 24 s en
total):

```text
 Container m05-03-iniciado-frente-a-disponible-api-1  Starting
 Container m05-03-iniciado-frente-a-disponible-api-1  Started
 Container m05-03-iniciado-frente-a-disponible-api-1  Waiting
 Container m05-03-iniciado-frente-a-disponible-api-1  Healthy
 Container m05-03-iniciado-frente-a-disponible-informe-1  Starting
 Container m05-03-iniciado-frente-a-disponible-informe-1  Started
```

(Se omiten las líneas de creación de la red y los contenedores.) Unos segundos después:

```text
NAME                                            IMAGE              COMMAND                  SERVICE   CREATED          STATUS                     PORTS
m05-03-iniciado-frente-a-disponible-informe-1   python:3.12-slim   "python -c 'import u…"   informe   29 seconds ago   Exited (0) 4 seconds ago   
```

```text
informe-1  | {"bd":"PostgreSQL 16.16"}
informe-1  | 
```

El `sleep 30` habría funcionado aquí y fallado el día que la API tarde 31 s, y habría hecho esperar
30 s también cuando tarda 2. `service_healthy` espera exactamente lo necesario, porque se apoya en lo
que la API dice de sí misma. La solución completa está en `solucion/`.

**La regla:** quien depende de un servicio espera a que esté **disponible** (`service_healthy`), no a
que esté iniciado; y para eso el servicio tiene que tener un health check que pruebe lo que de verdad
necesita.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `unhealthy` con la API respondiendo bien desde fuera | El comando del `test` no existe en la imagen (`curl`, `wget`) | Usa algo que esté en la imagen: `python comprobar_salud.py` |
| `healthy` aunque la base de datos esté caída | El endpoint de salud no comprueba la base de datos | Que `/salud` pruebe lo que la API necesita para atender |
| `unhealthy` nada más arrancar una API lenta | `start_period` más corto que el arranque | `start_period` mayor que el tiempo de arranque |
| `ps` sigue sin `(health: …)` tras editar `compose.yaml` | No se ha recreado el contenedor | `docker compose up -d` |
| `dependency failed to start: container … is unhealthy` al levantar | Un servicio con `condition: service_healthy` depende de uno `unhealthy` | Mira por qué con `docker inspect --format '{{json .State.Health}}' <contenedor>` |
| `Bind for 0.0.0.0:8053 failed: port is already allocated` | Sigue vivo otro proyecto con el `8053` (por ejemplo, la solución, proyecto `m05-03-solucion`) | `docker compose -p m05-03-solucion down -v` |
| La API se queda en `sin base de datos` con `db` en marcha y `healthy`; desde la terminal, `curl` a la API responde | Reglas de red de Docker del Codespace que bloquean las redes de Compose | `bash scripts/red-docker-codespace.sh` desde la raíz del repositorio (ver abajo) |

```bash
# Aplica los cambios de compose.yaml
docker compose up -d
```

```bash
# Elimina el proyecto de la solución si ocupa el puerto
docker compose -p m05-03-solucion down -v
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

Para terminar, deja limpio el proyecto y la imagen de la mejora:

```bash
# Elimina contenedores, red e imagen del proyecto
docker compose down -v --rmi local
```

```bash
# Elimina la imagen construida en la mejora
docker image rm salud:m05-03
```

## Conclusiones

### Qué es un health check

Un comando que Docker ejecuta dentro del contenedor cada `interval` para saber si el servicio está
**disponible**, no solo iniciado. Su [código de salida](../glosario/05-diagnostico.md#codigo-de-salida) decide el estado; su salida queda en el `Log`
para diagnosticar.

```text
arranque ──► starting ──(1 comprobación OK)──► healthy ──(retries fallos seguidos)──► unhealthy
              │  fallos dentro de start_period             ▲                              │
              │  no cuentan                                └──(1 comprobación OK)─────────┘
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Prueba lo que el servicio necesita para atender | `/salud` comprueba el arranque y la base de datos |
| Usa un comando que existe en la imagen | `python comprobar_salud.py` (la imagen no trae `curl`) |
| Margen de arranque mayor que el arranque real | `start_period: 30s` para 20 s de arranque |
| Detecta una caída en un tiempo razonable | `interval 5s` × `retries 3`: unos 15 s |
| Barato y rápido | Una petición local con `timeout 3s` |
| Viaja con la imagen | `HEALTHCHECK` en el `Dockerfile` (Mejora) |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Sin health check | `Up` con la API respondiendo `503`; `.State.Health` = `null` | Nadie sabe que la API no sirve |
| Comando inexistente | `unhealthy` con `curl` y `executable file not found` en el `Log` | Falso negativo permanente |
| Dependencia caída | `unhealthy` a los 15 s, `sin base de datos` en el `Log` | [Señal](../glosario/05-diagnostico.md#senal) correcta: la API no puede atender |
| Esperar con `depends_on` simple | `informe` sale con `Exited (1)` y `HTTP Error 503` | Clientes que fallan en cada arranque |
| Esperar que Docker lo arregle | `reinicios=0` estando `unhealthy` | Docker marca, no actúa |

### Cómo se perfecciona

Con un endpoint de salud que comprueba las dependencias críticas con tiempos cortos, un
`start_period` ajustado al arranque real, el `HEALTHCHECK` dentro de la imagen y los clientes
esperando con `condition: service_healthy`. En un [orquestador](../glosario/07-orquestacion.md#orquestador) como [Kubernetes](../glosario/07-orquestacion.md#kubernetes), la misma idea se separa
en dos [sondas](../glosario/07-orquestacion.md#readiness-probe): una para «¿lo reinicio?» y otra para «¿le mando tráfico?» (M07).

### En una frase

> 🔑 `Up` dice que el proceso existe; `healthy` dice que el servicio atiende. Solo lo segundo le importa a quien lo usa, y solo lo sabe Docker si el health check prueba lo que de verdad hace falta.
