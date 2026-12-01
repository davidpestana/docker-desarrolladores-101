# Lab — Compose para desarrollo

[← Página anterior](02-lab-dependencias-y-healthchecks.md) · [Siguiente página →](04-lab-perfiles.md)

En este lab practicas la **[fusión](../glosario/04-compose.md#fusion-compose) de [ficheros Compose](../glosario/04-compose.md#compose-yaml)** con una API de mensajes y su PostgreSQL
(`ejercicios/M04-03-compose-para-desarrollo/`). El `compose.yaml` que encuentras es la versión de
entrega: la imagen tal cual se construye, servida con gunicorn. Tú escribes un `compose.override.yaml`
que, solo en tu máquina, monta el código, arranca el servidor de desarrollo de Flask con recarga y
cambia una [variable de entorno](../glosario/01-contenedores.md#variable-de-entorno), sin tocar una línea del fichero base.

### Objetivo

Comprender qué es la fusión de ficheros [Compose](../glosario/04-compose.md#docker-compose): cómo funciona, cómo debe ser, cómo se detectan sus
debilidades y cómo se mejora.

### Punto de partida

- Codespace del curso abierto (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M04-03-compose-para-desarrollo/`, con la API (`app.py`), su `Dockerfile` y un
  `compose.yaml` de entrega (API + base de datos con [health check](../glosario/04-compose.md#health-check)). **No** hay `compose.override.yaml`:
  lo escribes tú. La solución está en `solucion/`.
- Puerto del host: `8043`. Imagen: `mensajes:m04-03`.

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M04-03-compose-para-desarrollo
```

Si repites el lab, deja limpio lo de la vez anterior y quita el override si ya lo habías creado:

```bash
# Elimina contenedores, red y volumen de este proyecto
docker compose down -v
```

```bash
# Borra el override de una pasada anterior (no da error si no existe)
rm -f compose.override.yaml
```

### Qué está pasando

Lo que se entrega y lo que necesitas para programar no son lo mismo:

| | Entrega | Desarrollo |
|---|---------|------------|
| Código | Copiado dentro de la imagen al construir | Tu carpeta, montada con un [bind mount](../glosario/03-datos-red-configuracion.md#bind-mount): guardas y se ve |
| Servidor | gunicorn, sin recarga | `flask --debug`: recarga al guardar y muestra los errores |
| Configuración | `APP_ENTORNO=entrega` | `APP_ENTORNO=desarrollo` |

Copiar el `compose.yaml` en un `compose.dev.yaml` y mantener los dos a mano acaba con dos ficheros que
dicen cosas distintas. Compose resuelve esto **fusionando** ficheros: si en la carpeta hay un
`compose.override.yaml`, `docker compose up` lo aplica encima de `compose.yaml` automáticamente. El
fichero base sigue siendo la verdad de la entrega; el override solo dice lo que cambia al desarrollar.

La API devuelve en `GET /` el valor de `APP_ENTORNO`, así se ve en todo momento qué versión está respondiendo.

### 1 — Leer el fichero de entrega

Abre `compose.yaml` con `code compose.yaml`:

```yaml
# Versión de entrega: la imagen tal cual se construye, servida con gunicorn
services:
  api:
    build: .
    image: mensajes:m04-03
    ports:
      - "8043:8000"
    environment:
      DATABASE_URL: postgresql://curso:curso@db:5432/curso
      APP_ENTORNO: entrega
    depends_on:
      db:
        condition: service_healthy

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: curso
      POSTGRES_PASSWORD: curso
      POSTGRES_DB: curso
    volumes:
      - datos:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD", "pg_isready", "-h", "localhost", "-U", "curso", "-d", "curso"]
      interval: 2s
      timeout: 3s
      retries: 30

volumes:
  datos:
```

No hay `command:` en `api`: se usa el `CMD` del [Dockerfile](../glosario/02-imagenes.md#dockerfile), que arranca gunicorn. Tampoco hay ningún montaje del código.

### 2 — Construir y levantar la versión de entrega

```bash
# Construye la imagen de la API
docker compose build
```

```text
 mensajes:m04-03  Built
```

(Última línea de la salida.)

```bash
# Levanta la versión de entrega
docker compose up -d
```

**Resultado esperado:**

```text
 Network m04-03-compose-para-desarrollo_default  Creating
 Network m04-03-compose-para-desarrollo_default  Created
 Volume m04-03-compose-para-desarrollo_datos  Creating
 Volume m04-03-compose-para-desarrollo_datos  Created
 Container m04-03-compose-para-desarrollo-db-1  Creating
 Container m04-03-compose-para-desarrollo-db-1  Created
 Container m04-03-compose-para-desarrollo-api-1  Creating
 Container m04-03-compose-para-desarrollo-api-1  Created
 Container m04-03-compose-para-desarrollo-db-1  Starting
 Container m04-03-compose-para-desarrollo-db-1  Started
 Container m04-03-compose-para-desarrollo-db-1  Waiting
 Container m04-03-compose-para-desarrollo-db-1  Healthy
 Container m04-03-compose-para-desarrollo-api-1  Starting
 Container m04-03-compose-para-desarrollo-api-1  Started
```

### 3 — Ver qué versión responde

Espera un par de segundos a que gunicorn arranque y pregunta a la API:

```bash
# Estado de la API: dice en qué entorno corre
curl -sS localhost:8043/
```

```text
{"entorno":"entrega","servicio":"mensajes"}
```

```bash
# Los mensajes, desde PostgreSQL
curl -sS localhost:8043/mensajes
```

```text
[{"id":1,"texto":"Hola desde PostgreSQL"}]
```

```bash
# Qué proceso corre en cada contenedor
docker compose ps
```

```text
NAME                                   IMAGE                COMMAND                  SERVICE   CREATED         STATUS                   PORTS
m04-03-compose-para-desarrollo-api-1   mensajes:m04-03      "gunicorn --bind 0.0…"   api       6 seconds ago   Up 3 seconds             0.0.0.0:8043->8000/tcp, [::]:8043->8000/tcp
m04-03-compose-para-desarrollo-db-1    postgres:16-alpine   "docker-entrypoint.s…"   db        6 seconds ago   Up 6 seconds (healthy)   5432/tcp
```

**Cómo se lee:** `entorno: entrega` y `COMMAND "gunicorn …"`: es la imagen tal como se entregaría.

### 4 — Escribir el override de desarrollo

Describes solo lo que cambia al programar. Crea el fichero `compose.override.yaml`:

```bash
# Crea y abre el override en el editor
code compose.override.yaml
```

Pega este contenido y guarda:

```yaml
# Solo para desarrollo: Compose lo fusiona con compose.yaml al hacer "docker compose up"
services:
  api:
    # Servidor de desarrollo de Flask: recarga el código al guardar y muestra los errores
    command: ["flask", "--app", "app", "--debug", "run", "--host", "0.0.0.0", "--port", "8000"]
    environment:
      APP_ENTORNO: desarrollo
      PYTHONDONTWRITEBYTECODE: "1"   # que Python no deje __pycache__ en tu carpeta
    volumes:
      - .:/app                       # tu carpeta sustituye al código copiado en la imagen
```

| Clave | Qué hace al fusionarse |
|-------|------------------------|
| `command` | **Sustituye** al `CMD` del Dockerfile (gunicorn → `flask --debug`) |
| `environment` | Se **mezcla** por nombre: `APP_ENTORNO` cambia de valor, `DATABASE_URL` se queda como estaba |
| `volumes` | Se **añade**: la carpeta actual (`.`) se monta en `/app`, encima del código de la imagen |

No repites `build`, `image`, `ports` ni nada de `db`: lo que no aparece en el override se queda como en `compose.yaml`.

### 5 — Ver la fusión antes de aplicarla

`docker compose config` lee **los dos** ficheros y muestra el resultado:

```bash
# Servicios del modelo fusionado
docker compose config --services
```

```text
db
api
```

```bash
# Del servicio api, desde command hasta image
docker compose config api | sed -n '/command:/,/image:/p'
```

**Resultado esperado:**

```text
    command:
      - flask
      - --app
      - app
      - --debug
      - run
      - --host
      - 0.0.0.0
      - --port
      - "8000"
    depends_on:
      db:
        condition: service_healthy
        required: true
    environment:
      APP_ENTORNO: desarrollo
      DATABASE_URL: postgresql://curso:curso@db:5432/curso
      PYTHONDONTWRITEBYTECODE: "1"
    image: mensajes:m04-03
```

**Cómo se lee:** `command` viene del override, `depends_on` del fichero base, y `environment` tiene
variables de los dos: `DATABASE_URL` del base y `APP_ENTORNO: desarrollo` del override, que ha ganado
al `entrega` del base.

### 6 — Aplicar el override

```bash
# Aplica la configuración fusionada
docker compose up -d
```

**Resultado esperado:**

```text
 Container m04-03-compose-para-desarrollo-db-1  Running
 Container m04-03-compose-para-desarrollo-api-1  Recreate
 Container m04-03-compose-para-desarrollo-api-1  Recreated
 Container m04-03-compose-para-desarrollo-db-1  Waiting
 Container m04-03-compose-para-desarrollo-db-1  Healthy
 Container m04-03-compose-para-desarrollo-api-1  Starting
 Container m04-03-compose-para-desarrollo-api-1  Started
```

Solo se recrea `api`: es el único servicio cuya configuración ha cambiado.

```bash
# Espera un par de segundos y pregunta a la API
curl -sS localhost:8043/
```

```text
{
  "entorno": "desarrollo",
  "servicio": "mensajes"
}
```

En modo depuración, Flask devuelve el JSON con sangría. Los logs confirman el servidor de desarrollo:

```bash
# Logs de la API en desarrollo
docker compose logs api
```

**Resultado esperado** (el PIN y la dirección cambian; en la terminal, el aviso sale en color):

```text
api-1  |  * Serving Flask app 'app'
api-1  |  * Debug mode: on
api-1  | WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
api-1  |  * Running on all addresses (0.0.0.0)
api-1  |  * Running on http://127.0.0.1:8000
api-1  |  * Running on http://172.22.0.3:8000
api-1  | Press CTRL+C to quit
api-1  |  * Restarting with stat
api-1  |  * Debugger is active!
api-1  |  * Debugger PIN: 139-058-849
api-1  | 172.22.0.1 - - [30/Nov/2026 21:24:08] "GET / HTTP/1.1" 200 -
```

### 7 — Cambiar el código sin reconstruir

Este es el motivo de todo: editas `app.py` y la API responde con el cambio sin `build` ni `up`.
Abre `app.py` con `code app.py`, cambia la línea `return` de la función `estado` por esta y guarda:

```python
    return jsonify(servicio="mensajes", entorno=APP_ENTORNO, aviso="cambio sin reconstruir")
```

```bash
# Espera un par de segundos y pregunta otra vez
curl -sS localhost:8043/
```

**Resultado esperado:**

```text
{
  "aviso": "cambio sin reconstruir",
  "entorno": "desarrollo",
  "servicio": "mensajes"
}
```

```bash
# Las últimas líneas de los logs
docker compose logs api --tail 6
```

```text
api-1  | 172.22.0.1 - - [30/Nov/2026 21:23:10] "GET / HTTP/1.1" 200 -
api-1  |  * Detected change in '/app/app.py', reloading
api-1  |  * Restarting with stat
api-1  |  * Debugger is active!
api-1  |  * Debugger PIN: 205-672-124
api-1  | 172.22.0.1 - - [30/Nov/2026 21:23:19] "GET / HTTP/1.1" 200 -
```

**Cómo se lee:** Flask ha visto cambiar `/app/app.py`, que es tu fichero gracias al bind mount, y se
ha recargado solo.

### 8 — Levantar solo la versión de entrega

Con `-f` le dices a Compose qué ficheros usar; si nombras solo `compose.yaml`, el override no se aplica.
Así compruebas cómo se comportaría lo que entregas:

```bash
# Solo el fichero base: la versión de entrega
docker compose -f compose.yaml up -d
```

```text
 Container m04-03-compose-para-desarrollo-db-1  Running
 Container m04-03-compose-para-desarrollo-api-1  Recreate
 Container m04-03-compose-para-desarrollo-api-1  Recreated
 Container m04-03-compose-para-desarrollo-db-1  Waiting
 Container m04-03-compose-para-desarrollo-db-1  Healthy
 Container m04-03-compose-para-desarrollo-api-1  Starting
 Container m04-03-compose-para-desarrollo-api-1  Started
```

```bash
# Espera un par de segundos y pregunta a la versión de entrega
curl -sS localhost:8043/
```

```text
{"entorno":"entrega","servicio":"mensajes"}
```

**Cómo se lee:** vuelve gunicorn, `entorno: entrega`… y **no** está el `aviso`. La imagen se construyó
en el paso 2, antes de tu cambio: el código nuevo solo existía en tu carpeta montada.

### 9 — Reconstruir para entregar el cambio

```bash
# Reconstruye la imagen y levanta la versión de entrega
docker compose -f compose.yaml up -d --build
```

**Resultado esperado** (últimas líneas):

```text
 Container m04-03-compose-para-desarrollo-db-1  Waiting
 Container m04-03-compose-para-desarrollo-db-1  Healthy
 Container m04-03-compose-para-desarrollo-api-1  Starting
 Container m04-03-compose-para-desarrollo-api-1  Started
```

```bash
# La versión de entrega, ahora con el cambio
curl -sS localhost:8043/
```

```text
{"aviso":"cambio sin reconstruir","entorno":"entrega","servicio":"mensajes"}
```

Para volver al modo desarrollo, basta con `docker compose up -d` sin `-f`.

## Comprueba tu entendimiento

**Qué ficheros usa el proyecto**
Con el modo desarrollo levantado (`docker compose up -d`), ejecuta `docker compose ls --filter name=m04-03`.
→ En `CONFIG FILES` aparecen `compose.yaml` y `compose.override.yaml`, separados por una coma.

**La entrega no lleva nada de desarrollo**
Ejecuta `docker compose -f compose.yaml config api | grep -E 'APP_ENTORNO|command|bind'`.
→ Una sola línea: `APP_ENTORNO: entrega`. Sin `-f`, el mismo comando muestra `command:`, `APP_ENTORNO: desarrollo` y `type: bind`.

## Investiga

**¿Qué ve el contenedor en `/app`?** En desarrollo, tu carpeta entera; en la imagen, solo lo que copió el Dockerfile.

```bash
# /app en el contenedor de desarrollo (bind mount de tu carpeta)
docker compose exec api ls -A /app
```

```text
.dockerignore
Dockerfile
app.py
compose.override.yaml
compose.yaml
requirements.txt
solucion
```

```bash
# /app en un contenedor de usar y tirar con la imagen de entrega, sin arrancar db
docker compose -f compose.yaml run --rm --no-deps api ls -A /app
```

```text
app.py
requirements.txt
```

El bind mount **tapa** el `/app` de la imagen: dentro del contenedor de desarrollo, lo que hay en la imagen no se ve.

## Experimenta

Vas a añadir al override un segundo puerto para la API: `8143`. Antes de ejecutar, **predice**: ¿la
API quedará publicada solo en el `8143` (el override sustituye) o en el `8043` y en el `8143` (se suman)?

Añade al servicio `api` de `compose.override.yaml`, debajo de `volumes:`:

```yaml
    ports:
      - "8143:8000"
```

```bash
# Aplica el override con el puerto nuevo
docker compose up -d
```

```bash
# Puertos publicados de la API
docker compose ps api
```

**Resultado esperado:**

```text
NAME                                   IMAGE             COMMAND                  SERVICE   CREATED        STATUS                  PORTS
m04-03-compose-para-desarrollo-api-1   mensajes:m04-03   "flask --app app --d…"   api       1 second ago   Up Less than a second   0.0.0.0:8043->8000/tcp, 0.0.0.0:8143->8000/tcp, [::]:8043->8000/tcp, [::]:8143->8000/tcp
```

**Cómo se lee:** se suman. Las listas como `ports` y `volumes` se combinan; los valores simples, como
`command` o `image`, se sustituyen; y los mapas, como `environment`, se mezclan por clave. Un override
no puede **quitar** un puerto del fichero base. Borra esas dos líneas del override y vuelve a ejecutar
`docker compose up -d`.

## Reto

### 1 — La base de datos accesible solo en desarrollo

**La situación:** quieres consultar la base de datos con un cliente desde tu terminal mientras
programas. Un compañero propone publicar `5432` en `compose.yaml`, pero eso expondría la base de datos
también en la versión de entrega.

**Qué haces:** [publica el puerto](../glosario/01-contenedores.md#publicacion-de-puertos) de PostgreSQL en el `5443` del host **solo** en el override. Después
consulta la tabla `mensajes` desde la terminal con un `psql` de usar y tirar y comprueba que la
versión de entrega no publica ningún puerto de `db`.

**Pistas:** en el override se puede añadir otro servicio, `db:`, al mismo nivel que `api:`, con solo
lo que cambia. Para el cliente, sin instalar nada:
`docker run --rm --network host postgres:16-alpine psql postgresql://curso:curso@localhost:5443/curso -c '…'`.
Si la tabla aún no existe, pide antes `curl -sS localhost:8043/mensajes`: la API la crea en la primera consulta.

**Lo que buscas:** `0.0.0.0:5443->5432/tcp` en `docker compose ps db`, la fila «Hola desde PostgreSQL»
en `psql` y ninguna línea `published` en `docker compose -f compose.yaml config db`.

<details>
<summary>Ver solución</summary>

Al final de `compose.override.yaml`, al nivel de `api:`:

```yaml

  db:
    ports:
      - "5443:5432"                  # solo en desarrollo: la base de datos, accesible desde tu terminal
```

```bash
# Aplica el cambio: se recrea db
docker compose up -d
```

```bash
# El puerto de db, publicado
docker compose ps db
```

```text
NAME                                  IMAGE                COMMAND                  SERVICE   CREATED         STATUS                   PORTS
m04-03-compose-para-desarrollo-db-1   postgres:16-alpine   "docker-entrypoint.s…"   db        3 seconds ago   Up 2 seconds (healthy)   0.0.0.0:5443->5432/tcp, [::]:5443->5432/tcp
```

```bash
# Consulta desde la terminal, con un psql de usar y tirar
docker run --rm --network host postgres:16-alpine psql postgresql://curso:curso@localhost:5443/curso -c 'SELECT * FROM mensajes;'
```

```text
 id |         texto         
----+-----------------------
  1 | Hola desde PostgreSQL
(1 row)
```

```bash
# La versión de entrega no publica db (no imprime nada)
docker compose -f compose.yaml config db | grep published
```

Los datos siguen ahí porque recrear `db` no toca su [volumen](../glosario/03-datos-red-configuracion.md#volumen). Con la base de datos publicada, cualquier
proceso del Codespace llega a ella con usuario y clave; por eso se queda en el override, que no se entrega.

**La regla:** lo que solo sirve para desarrollar (puertos de depuración, código montado, servidores
con recarga) va en el override; el fichero base describe lo que se entrega, y `-f compose.yaml` lo
comprueba.

</details>

### Cierre

Deja limpio el ejercicio:

```bash
# Elimina contenedores, red y volumen de este proyecto
docker compose down -v
```

```bash
# Elimina la imagen construida en este lab
docker rmi mensajes:m04-03
```

Si quieres dejar la carpeta como la encontraste, deshaz el cambio de `app.py` con
`git checkout -- app.py` y borra `compose.override.yaml`.

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `GET /` sigue diciendo `entrega` | El override no se llama exactamente `compose.override.yaml`, o lanzaste `up` con `-f compose.yaml` | `ls` para comprobar el nombre y `docker compose ls` para ver qué ficheros usa el proyecto |
| Cambias `app.py` y la API no cambia | Estás en la versión de entrega (gunicorn, sin montaje) | `docker compose up -d` sin `-f`; en entrega hace falta `--build` |
| `curl: (56) Recv failure: Connection reset by peer` justo después de `up` | La API aún está arrancando | Espera un par de segundos y repite |
| `Bind for 0.0.0.0:8043 failed: port is already allocated` | Sigue vivo otro proyecto con el `8043` (por ejemplo, la solución, proyecto `m04-03-solucion`) | `docker compose ls` y `docker compose -p m04-03-solucion down -v` |
| Al quitar un puerto del override, el del fichero base sigue publicado | Las listas se suman: un override no quita entradas | Saca lo que varía a variables o mueve ese puerto al override |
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

### Qué es la fusión de ficheros Compose

Compose puede leer varios ficheros y combinarlos en un solo modelo, en orden: cada fichero modifica
el anterior. Sin `-f`, usa `compose.yaml` y, si existe, `compose.override.yaml` encima.

```text
compose.yaml (entrega)          compose.override.yaml (desarrollo)       modelo final
  api: CMD gunicorn        +      command: flask --debug           =      flask --debug
       APP_ENTORNO=entrega        APP_ENTORNO=desarrollo                  APP_ENTORNO=desarrollo, DATABASE_URL
       ports 8043                 volumes .:/app                          ports 8043, volumes .:/app
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| El fichero base describe lo que se entrega, sin nada de desarrollo | `compose.yaml` con gunicorn y sin montajes |
| El override solo contiene diferencias | `command`, `APP_ENTORNO` y el bind mount; nada de `build`, `ports` ni `db` |
| La fusión se revisa antes de aplicarla | `docker compose config api` |
| La versión de entrega se comprueba aparte | `docker compose -f compose.yaml up -d --build` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Probar solo en modo desarrollo | `-f compose.yaml` respondía sin el `aviso` | Entregar una imagen con código viejo |
| Esperar que un override sustituya una lista | `8043` y `8143` publicados a la vez | Puertos o montajes que no se pueden quitar |
| Meter lo de desarrollo en el fichero base | El reto: `5432` publicado también en entrega | Exponer la base de datos donde no toca |

### Cómo se perfecciona

- Que el override no entre en la imagen: aquí `.dockerignore` excluye `compose*.yaml`.
- Para varios entornos, ficheros con nombre (`compose.ci.yaml`, `compose.debug.yaml`) que se combinan
  con `-f compose.yaml -f compose.ci.yaml`.
- `docker compose watch` (sección `develop:`) sincroniza o reconstruye al guardar sin bind mount.
- Un [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) que construye y prueba siempre con `-f compose.yaml`, nunca con el override.

### En una frase

> 🔑 `compose.override.yaml` añade lo de desarrollo encima de un `compose.yaml` que describe la entrega: `docker compose config` enseña la fusión y `-f compose.yaml` te devuelve lo que de verdad entregas.
