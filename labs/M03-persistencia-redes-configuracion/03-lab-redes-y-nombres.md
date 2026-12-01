# Lab — Redes y nombres

[← Página anterior](02-lab-bind-mount-para-desarrollar.md) · [Siguiente página →](04-lab-configuracion-externa.md)

En este lab practicas la **[red definida por el usuario](../glosario/03-datos-red-configuracion.md#red-definida-por-el-usuario)** y su **[DNS interno](../glosario/03-datos-red-configuracion.md#dns-interno)** con dos contenedores: una API Flask (`ejercicios/M03-03-redes-y-nombres/`) que lee de [variables de entorno](../glosario/01-contenedores.md#variable-de-entorno) dónde está su base de datos, y un PostgreSQL con una tabla de tareas. Primero los pones en la [red por defecto](../glosario/03-datos-red-configuracion.md#red-por-defecto) y la API no encuentra la base de datos; después en una red propia y la encuentra por nombre. Luego rompes el nombre a propósito y lo diagnosticas.

### Objetivo

Comprender qué es una red definida por el usuario y su DNS interno: cómo funciona, cómo debe montarse la comunicación entre una API y su base de datos, cómo se diagnostica que un contenedor no encuentra a otro y cómo se aísla la base de datos.

### Punto de partida

- Una terminal en el Codespace del curso (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M03-03-redes-y-nombres/`, con la API (`app.py`, `requirements.txt`, `Dockerfile`) y los datos de ejemplo (`datos.sql`).
- Base de datos de ejemplo: usuario `curso`, contraseña `curso`, base de datos `curso`. Su puerto **no** se publica.
- El lab [publica el puerto](../glosario/01-contenedores.md#publicacion-de-puertos) `8033` del Codespace (la API).

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M03-03-redes-y-nombres
```

Si repites el lab, borra antes lo que deja (los mensajes `No such container` y `not found` solo dicen que no había nada):

```bash
# Borra los contenedores y las redes del lab
docker rm -f m03-redes-db m03-redes-api
docker network rm m03-redes m03-redes-interna
```

### Qué está pasando

Una aplicación real casi nunca va sola: la API necesita su base de datos. En contenedores, cada uno tiene su IP, y esa IP cambia cada vez que se recrea. Configurar la API con una IP es configurarla para que falle mañana. Lo que necesita es un **nombre** estable, y eso lo da una red definida por el usuario: Docker resuelve el nombre de cada contenedor de la red a su IP actual con su DNS interno.

| Pieza | En este laboratorio |
|-------|---------------------|
| Servicio que consume | API `tareas-api:m03-03`, contenedor `m03-redes-api`, publicada en `8033` |
| Servicio consumido | PostgreSQL, contenedor `m03-redes-db`, puerto interno `5432` sin publicar |
| Cómo sabe la API dónde está la base de datos | Variables `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` |
| Red | Primero la `bridge` por defecto; después `m03-redes` |

### 1 — Leer cómo se conecta la API

Abre la API en el editor:

```bash
# Abre el código de la API
code app.py
```

La parte que importa en este lab:

```python
# La API no sabe dónde corre la base de datos: se lo dicen estas variables al arrancar
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "curso")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DB_NAME = os.environ.get("DB_NAME", "curso")


def conectar():
    """Abre una conexión nueva en cada petición (si la red cambia, la siguiente lo nota)."""
    return psycopg.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD,
                           dbname=DB_NAME, connect_timeout=3)
```

Y en `/tareas`, si no puede conectar, responde `503` y deja el motivo en su log:

```python
    except psycopg.OperationalError as e:
        # El motivo exacto queda en los logs del contenedor; al cliente, un 503 claro
        app.logger.error("Sin conexión con la base de datos en %s: %s", DB_HOST, e)
        return jsonify(error="sin conexión con la base de datos", db_host=DB_HOST), 503
```

### 2 — Construir la imagen de la API

```bash
# Construye la imagen de la API
docker build -t tareas-api:m03-03 .
```

**Resultado esperado** (extracto final; los hashes cambian):

```text
...
#10 writing image sha256:fc949f32a6ffb9001ccd78b8a15802ba5124cfbf62774b38985c978ef04b295f done
#10 naming to docker.io/library/tareas-api:m03-03 done
#10 DONE 0.1s
```

### 3 — Arrancar los dos en la red por defecto

Primero la base de datos, sin `--network`. Montas `datos.sql` en `/docker-entrypoint-initdb.d/` para que PostgreSQL cree la tabla al inicializarse.

```bash
# PostgreSQL en la red por defecto, con la tabla de ejemplo
docker run -d --name m03-redes-db -e POSTGRES_USER=curso -e POSTGRES_PASSWORD=curso -e POSTGRES_DB=curso -v "$PWD/datos.sql":/docker-entrypoint-initdb.d/datos.sql:ro postgres:16-alpine
```

Después la API, también sin `--network`, diciéndole que la base de datos se llama `m03-redes-db`:

```bash
# La API en la red por defecto, apuntando a la base de datos por su nombre
docker run -d --name m03-redes-api -p 8033:8000 -e DB_HOST=m03-redes-db -e DB_USER=curso -e DB_PASSWORD=curso -e DB_NAME=curso tareas-api:m03-03
```

Espera 5 s a que PostgreSQL se inicialice.

### 4 — Ver que la API no encuentra la base de datos

```bash
# Pide las tareas, mostrando también la cabecera HTTP
curl -s -i localhost:8033/tareas
```

**Resultado esperado** (la fecha cambia):

```text
HTTP/1.1 503 SERVICE UNAVAILABLE
Server: gunicorn
Date: Mon, 30 Nov 2026 21:21:31 GMT
Connection: close
Content-Type: application/json
Content-Length: 72

{"db_host":"m03-redes-db","error":"sin conexión con la base de datos"}
```

La API está viva (responde) pero no llega a la base de datos. El motivo exacto está en su log:

```bash
# Log de la API
docker logs m03-redes-api
```

**Resultado esperado** (fechas y PID cambian):

```text
[2026-11-30 21:21:26 +0000] [1] [INFO] Starting gunicorn 23.0.0
[2026-11-30 21:21:26 +0000] [1] [INFO] Listening at: http://0.0.0.0:8000 (1)
[2026-11-30 21:21:26 +0000] [1] [INFO] Using worker: sync
[2026-11-30 21:21:27 +0000] [7] [INFO] Booting worker with pid: 7
[2026-11-30 21:21:31,687] ERROR in app: Sin conexión con la base de datos en m03-redes-db: [Errno -2] Name or service not known
```

`Name or service not known`: no es que la base de datos no responda, es que el nombre `m03-redes-db` **no existe** para la API.

### 5 — Comprobar la resolución de nombres desde dentro

Preguntas al sistema de la API qué IP tiene ese nombre, con `getent hosts`, que usa la misma resolución que cualquier programa:

```bash
# ¿Resuelve la API el nombre de la base de datos?
docker exec m03-redes-api getent hosts m03-redes-db
echo $?
```

**Resultado esperado:**

```text
2
```

Ninguna línea de respuesta y [código de salida](../glosario/05-diagnostico.md#codigo-de-salida) `2`: nombre no encontrado. Y sin embargo la base de datos tiene IP en esa misma red:

```bash
# IP de la base de datos en la red bridge por defecto
docker inspect m03-redes-db --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'
```

**Resultado esperado** (la IP puede ser otra):

```text
172.17.0.3
```

La red `bridge` por defecto conecta los contenedores, pero no les da nombres. Se podría poner esa IP en `DB_HOST`, pero cambiaría al recrear el contenedor.

### 6 — Crear una red propia

```bash
# Crea una red definida por el usuario
docker network create m03-redes
```

**Resultado esperado** (el ID cambia):

```text
5f28d567bbc3d3c66caff61a0611bc4ba958c4f57bbc8c90f8aa7f2100a177a1
```

```bash
# Lista la red
docker network ls --filter name=m03-redes
```

**Resultado esperado:**

```text
NETWORK ID     NAME        DRIVER    SCOPE
5f28d567bbc3   m03-redes   bridge    local
```

Usa el mismo driver `bridge` que la red por defecto, pero al ser definida por el usuario lleva DNS interno.

### 7 — Recrear los dos contenedores en la red propia

La red de un contenedor se elige al crearlo con `--network`. Borras los dos y los creas igual que antes, añadiendo `--network m03-redes`:

```bash
# Borra los contenedores de la red por defecto
docker rm -f m03-redes-db m03-redes-api
```

```bash
# PostgreSQL en la red m03-redes
docker run -d --name m03-redes-db --network m03-redes -e POSTGRES_USER=curso -e POSTGRES_PASSWORD=curso -e POSTGRES_DB=curso -v "$PWD/datos.sql":/docker-entrypoint-initdb.d/datos.sql:ro postgres:16-alpine
```

```bash
# La API en la red m03-redes, con el mismo DB_HOST
docker run -d --name m03-redes-api --network m03-redes -p 8033:8000 -e DB_HOST=m03-redes-db -e DB_USER=curso -e DB_PASSWORD=curso -e DB_NAME=curso tareas-api:m03-03
```

Espera 5 s y pide las tareas:

```bash
# Pide las tareas
curl -s localhost:8033/tareas
```

**Resultado esperado:**

```text
[{"hecha":true,"id":1,"titulo":"Instalar Docker"},{"hecha":false,"id":2,"titulo":"Crear un volumen"},{"hecha":false,"id":3,"titulo":"Recrear el contenedor"}]
```

La misma imagen, las mismas variables: solo ha cambiado la red. Ahora el nombre resuelve:

```bash
# ¿Resuelve ahora la API el nombre de la base de datos?
docker exec m03-redes-api getent hosts m03-redes-db
```

**Resultado esperado** (la IP puede ser otra):

```text
172.22.0.2      m03-redes-db
```

### 8 — Romper el nombre a propósito

Un error típico de configuración: una letra cambiada en `DB_HOST`. Recreas la API con `m03-redes-bd` en lugar de `m03-redes-db`:

```bash
# La API con un DB_HOST mal escrito
docker rm -f m03-redes-api
docker run -d --name m03-redes-api --network m03-redes -p 8033:8000 -e DB_HOST=m03-redes-bd -e DB_USER=curso -e DB_PASSWORD=curso -e DB_NAME=curso tareas-api:m03-03
```

```bash
# Pide las tareas
curl -s localhost:8033/tareas
```

**Resultado esperado:**

```text
{"db_host":"m03-redes-bd","error":"sin conexión con la base de datos"}
```

### 9 — Diagnosticar con logs e inspección

Diagnosticas como lo harías sin saber qué has roto: primero el log de quien falla.

```bash
# Solo las líneas de error del log de la API
docker logs m03-redes-api 2>&1 | grep ERROR
```

**Resultado esperado** (la fecha cambia):

```text
[2026-11-30 21:21:48,580] ERROR in app: Sin conexión con la base de datos en m03-redes-bd: [Errno -3] Temporary failure in name resolution
```

El nombre no resuelve. La pregunta es: ¿qué nombres hay en esta red? Lo dice la ficha de la red:

```bash
# Ficha completa de la red
docker network inspect m03-redes
```

**Resultado esperado** (extracto; IDs, direcciones MAC e IP cambian):

```text
[
    {
        "Name": "m03-redes",
        ...
        "Driver": "bridge",
        ...
        "IPAM": {
            "Driver": "default",
            "Options": {},
            "Config": [
                {
                    "Subnet": "172.22.0.0/16",
                    "Gateway": "172.22.0.1"
                }
            ]
        },
        "Internal": false,
        ...
        "Containers": {
            "35cddc443e8833c615a69813065cbe1fe63cae7c4e44c521fbdd0bae63bb0fb2": {
                "Name": "m03-redes-api",
                ...
                "IPv4Address": "172.22.0.3/16",
                ...
            },
            "b6dc68313efeca4099646998dc7f8a45ff5e02b13bae8cf30771ed9ff483d446": {
                "Name": "m03-redes-db",
                ...
                "IPv4Address": "172.22.0.2/16",
                ...
            }
        },
        ...
    }
]
```

En `Containers` están los dos que comparten la red y sus nombres. Con un formato de salida se ve más rápido:

```bash
# Solo nombre e IP de cada contenedor de la red
docker network inspect m03-redes --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{println}}{{end}}'
```

```text
m03-redes-api 172.22.0.3/16
m03-redes-db 172.22.0.2/16

```

La base de datos se llama `m03-redes-db`. Ahora, ¿qué le has dicho a la API?

```bash
# Variables de entorno con las que se creó la API
docker inspect m03-redes-api --format '{{range .Config.Env}}{{println .}}{{end}}'
```

**Resultado esperado** (extracto; se omiten las variables de la imagen de Python):

```text
DB_HOST=m03-redes-bd
DB_USER=curso
DB_PASSWORD=curso
DB_NAME=curso
...
```

`DB_HOST=m03-redes-bd` frente a `m03-redes-db`: diagnóstico hecho. Arréglalo recreando la API con el nombre correcto:

```bash
# La API con el DB_HOST correcto
docker rm -f m03-redes-api
docker run -d --name m03-redes-api --network m03-redes -p 8033:8000 -e DB_HOST=m03-redes-db -e DB_USER=curso -e DB_PASSWORD=curso -e DB_NAME=curso tareas-api:m03-03
```

```bash
# Pide las tareas
curl -s localhost:8033/tareas
```

```text
[{"hecha":true,"id":1,"titulo":"Instalar Docker"},{"hecha":false,"id":2,"titulo":"Crear un volumen"},{"hecha":false,"id":3,"titulo":"Recrear el contenedor"}]
```

## Comprueba tu entendimiento

**Dos errores, dos mensajes**
Compara la línea `ERROR` del paso 4 con la del paso 9.
→ En la red por defecto, `Name or service not known`; en la red propia con el nombre mal escrito, `Temporary failure in name resolution`. Los dos dicen lo mismo: el nombre no resuelve. Cuando lo ves, mira la red y el `DB_HOST`, no la base de datos.

**La base de datos no publica puertos**
Ejecuta `docker ps --filter name=m03-redes --format "table {{.Names}}\t{{.Ports}}"`.
→ `m03-redes-api` muestra `0.0.0.0:8033->8000/tcp`; `m03-redes-db` solo `5432/tcp`, sin flecha: escucha dentro de la red, pero nada del anfitrión lleva a ella.

## Investiga

**¿Quién responde a las preguntas de nombres?** Mira el fichero de resolución de la API:

```bash
# Configuración DNS dentro de la API
docker exec m03-redes-api cat /etc/resolv.conf
```

```text
# Generated by Docker Engine.
# This file can be edited; Docker Engine will not make further changes once it
# has been modified.

nameserver 127.0.0.11
search .
options edns0 trust-ad ndots:0

# Based on host file: '/etc/resolv.conf' (internal resolver)
# ExtServers: [host(127.0.0.53)]
# Overrides: []
# Option ndots from: internal
```

`127.0.0.11` es el DNS interno de Docker: responde con los nombres de los contenedores de la red y pasa el resto de preguntas (por ejemplo `pypi.org`) a los servidores del anfitrión (`ExtServers`).

**¿`EXPOSE` publica algo?** La imagen de PostgreSQL declara un puerto:

```bash
# Puertos que declara la imagen de PostgreSQL
docker image inspect postgres:16-alpine --format '{{json .Config.ExposedPorts}}'
```

```text
{"5432/tcp":{}}
```

```bash
# Puertos publicados de cada contenedor
docker port m03-redes-api
docker port m03-redes-db
```

```text
8000/tcp -> 0.0.0.0:8033
8000/tcp -> [::]:8033
```

La API tiene una publicación (por IPv4 y, si el anfitrión la tiene, IPv6); la base de datos, ninguna, aunque su imagen declare el `5432`. `EXPOSE` documenta; publica `-p`.

## Experimenta

**¿Se ve la base de datos desde fuera de su red?** Predice qué responde `pg_isready` (la herramienta de PostgreSQL que pregunta si un servidor acepta conexiones) en tres casos: desde un contenedor en `m03-redes` por nombre, desde uno en la red por defecto por nombre y desde uno en la red por defecto **por IP**. Primero, la IP de la base de datos en `m03-redes`:

```bash
# IP de la base de datos en la red m03-redes
docker inspect m03-redes-db --format '{{(index .NetworkSettings.Networks "m03-redes").IPAddress}}'
```

```text
172.22.0.2
```

```bash
# Desde la misma red, por nombre
docker run --rm --network m03-redes postgres:16-alpine pg_isready -h m03-redes-db -t 3
```

```text
m03-redes-db:5432 - accepting connections
```

```bash
# Desde la red por defecto, por nombre
docker run --rm postgres:16-alpine pg_isready -h m03-redes-db -t 3
```

```text
m03-redes-db:5432 - no response
```

```bash
# Desde la red por defecto, por IP (usa la IP que te haya salido)
docker run --rm postgres:16-alpine pg_isready -h 172.22.0.2 -t 3
```

```text
172.22.0.2:5432 - no response
```

Ni siquiera por IP: Docker aísla las redes entre sí. Una red no es solo una agenda de nombres, también es una frontera. Por eso varios proyectos pueden convivir en el mismo anfitrión sin verse.

## Reto

### 1 — Una base de datos sin salida

**La situación:** la base de datos solo tiene que hablar con la API. Sin embargo, ahora mismo puede salir a internet, y si alguien la comprometiera podría descargar herramientas o sacar datos:

```bash
# ¿Puede la base de datos salir a internet?
docker exec m03-redes-db wget -q -T 3 -O /dev/null http://example.com && echo "sale a internet"
```

```text
sale a internet
```

Tu responsable de seguridad pide: la base de datos sin puerto publicado y en una red sin salida al exterior; la API, accesible en el `8033` como siempre.

**Qué haces:** crea una segunda red `m03-redes-interna` con la opción que la deja sin salida, pon la base de datos **solo** en ella y la API en las dos: en `m03-redes` (para publicar el puerto) y en `m03-redes-interna` (para llegar a la base de datos).

**Pistas:** `docker network create --internal`; `docker run` admite un solo `--network`, y `docker network connect <red> <contenedor>` añade otra a un contenedor que ya existe.

**Lo que buscas:** `curl -s localhost:8033/tareas` lista las tres tareas; el mismo `wget` desde la base de datos falla; `docker ps` muestra la base de datos solo en `m03-redes-interna`.

<details>
<summary>Ver solución</summary>

```bash
# Empieza de cero con los contenedores
docker rm -f m03-redes-db m03-redes-api
```

```bash
# Red interna: sin salida al exterior
docker network create --internal m03-redes-interna
```

```bash
# La base de datos solo en la red interna
docker run -d --name m03-redes-db --network m03-redes-interna -e POSTGRES_USER=curso -e POSTGRES_PASSWORD=curso -e POSTGRES_DB=curso -v "$PWD/datos.sql":/docker-entrypoint-initdb.d/datos.sql:ro postgres:16-alpine
```

```bash
# La API en m03-redes (con el puerto publicado) y conectada también a la interna
docker run -d --name m03-redes-api --network m03-redes -p 8033:8000 -e DB_HOST=m03-redes-db -e DB_USER=curso -e DB_PASSWORD=curso -e DB_NAME=curso tareas-api:m03-03
docker network connect m03-redes-interna m03-redes-api
```

Espera 5 s:

```bash
# Pide las tareas
curl -s localhost:8033/tareas
```

```text
[{"hecha":true,"id":1,"titulo":"Instalar Docker"},{"hecha":false,"id":2,"titulo":"Crear un volumen"},{"hecha":false,"id":3,"titulo":"Recrear el contenedor"}]
```

```bash
# La base de datos intenta salir a internet
docker exec m03-redes-db wget -q -T 3 -O /dev/null http://example.com && echo "sale a internet"
```

```text
wget: bad address 'example.com'
```

```bash
# Puertos y redes de cada contenedor
docker ps --filter name=m03-redes --format "table {{.Names}}\t{{.Ports}}\t{{.Networks}}"
```

```text
NAMES           PORTS                                         NETWORKS
m03-redes-api   0.0.0.0:8033->8000/tcp, [::]:8033->8000/tcp   m03-redes,m03-redes-interna
m03-redes-db                                                  m03-redes-interna
```

En una red `--internal` el DNS interno sigue funcionando para los nombres de la red (la API encuentra a `m03-redes-db`), pero no resuelve ni enruta hacia fuera. La API sigue saliendo a internet por `m03-redes`. Si pusieras la API solo en la [red interna](../glosario/03-datos-red-configuracion.md#red-interna), su `-p 8033:8000` no serviría: una red interna tampoco recibe tráfico del anfitrión. Es el esquema clásico de dos redes, una de entrada y otra de datos. El montaje completo está en `solucion/arrancar.sh`.

**La regla:** cada contenedor, en las redes que necesita y nada más; lo que no tiene que ser alcanzable desde fuera no publica puertos, y lo que no tiene que salir va en una red interna.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `Name or service not known` en el log de la API | Los contenedores están en la red `bridge` por defecto, sin DNS | Crea una red propia y arranca los dos con `--network` (pasos 6 y 7) |
| `Temporary failure in name resolution` | El nombre de `DB_HOST` no coincide con el `--name` de la base de datos, o no comparten red | Compara `docker network inspect` con el `DB_HOST` de `docker inspect` (paso 9) |
| `Connection refused` con el nombre correcto | La base de datos aún está inicializando, o `DB_HOST=localhost` (el propio contenedor de la API) | Espera 5 s y repite; usa el nombre del contenedor de la base de datos, nunca `localhost` |
| `curl` al `8033` no responde y `docker ps` no muestra el puerto | La API solo está en una red `--internal` | Conecta la API a una red normal y publica el puerto allí (reto) |
| En el Codespace, desde la terminal el `curl` a la API responde pero la API no llega a la base de datos (`timeout`) aunque los nombres resuelven | Reglas de red del Codespace que bloquean el tráfico entre contenedores de redes propias | Ejecuta el script de red del curso (abajo) y repite |
| `network m03-redes not found` o `has active endpoints` al borrar la red | No existe, o aún hay contenedores conectados | Borra antes los contenedores; después la red |

```bash
# Arregla la red de Docker en el Codespace (desde la raíz del repositorio)
cd /workspaces/docker-desarrolladores-101 && bash scripts/red-docker-codespace.sh
```

<details>
<summary>Qué hace por dentro (<code>scripts/red-docker-codespace.sh</code>)</summary>

```bash
# En algunos Codespaces conviven reglas de iptables-legacy y de nft. Las legacy dejan
# FORWARD en DROP y solo abren docker0, así que los contenedores de una red propia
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
```

El Codespace lo ejecuta al arrancar; lanzarlo otra vez no hace daño.

</details>

### Cierre

Deja limpio lo que ha creado este lab:

```bash
# Borra los contenedores, las redes y la imagen del lab
docker rm -f m03-redes-db m03-redes-api
docker network rm m03-redes m03-redes-interna
docker rmi tareas-api:m03-03
```

## Conclusiones

### Qué es una red definida por el usuario

Una red privada que creas con `docker network create`, a la que conectas los contenedores que tienen que hablar entre sí. Les da dos cosas que la red por defecto no da: **nombres** (el DNS interno en `127.0.0.11` resuelve cada `--name` a su IP actual) y **frontera** (los de otras redes no llegan, ni por IP).

```text
                anfitrión :8033
                     │  -p 8033:8000
 ┌── m03-redes ──────┼─────────────────────────────┐
 │   m03-redes-api :8000 ──"m03-redes-db:5432"──►  m03-redes-db :5432 (sin -p)
 └─────────────────────────────────────────────────┘
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Los servicios que hablan comparten una red propia | `--network m03-redes` en los dos |
| La API encuentra la base de datos por nombre, de una variable | `DB_HOST=m03-redes-db` |
| Solo se publica lo que se usa desde fuera | `-p 8033:8000` en la API; nada en la base de datos |
| Lo que no debe salir, en una red interna | Base de datos en `m03-redes-interna` (`--internal`) |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Red por defecto | `Name or service not known` en el log; `getent hosts` sin respuesta | La API no encuentra la base de datos |
| Nombre mal escrito | `Temporary failure in name resolution`; `docker network inspect` frente a `docker inspect` | Igual, aunque la red sea correcta |
| Contenedor en otra red | `pg_isready … no response`, también por IP | Servicios que deberían hablar y no pueden |
| API solo en una red interna | `curl` falla y `docker ps` no muestra el puerto | Servicio inaccesible desde fuera |

### Cómo se perfecciona

Declarando la red y quién está en ella en un [fichero de Compose](../glosario/04-compose.md#compose-yaml) (M04), que crea una red propia por proyecto y da a cada servicio su nombre; separando una red de entrada y otra de datos; no publicando nunca los puertos de las bases de datos salvo para una necesidad concreta y temporal (y entonces en `127.0.0.1:54XY`), y diagnosticando siempre en el mismo orden: log de quien falla, red, variables.

### En una frase

> 🔑 En una red propia los contenedores se encuentran por nombre y solo se ven entre ellos; publicar un puerto es para llegar desde fuera, no para que hablen dos contenedores.
