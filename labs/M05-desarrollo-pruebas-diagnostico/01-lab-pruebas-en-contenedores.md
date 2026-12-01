# Lab — Pruebas en contenedores

[← Página anterior](00-procedimiento-de-diagnostico.md) · [Siguiente página →](02-lab-diagnosticar-incidencias.md)

En este lab practicas las **pruebas en un entorno reproducible** con una API de notas en Flask y
PostgreSQL y su suite de pytest (`ejercicios/M05-01-pruebas-en-contenedores/`). Ejecutas las
pruebas dentro de la imagen de la API, contra una base de datos real que se crea y se destruye con
cada ejecución, haces fallar una a propósito para leer el [código de salida](../glosario/05-diagnostico.md#codigo-de-salida) y separas las pruebas de
la imagen que se entrega.

### Objetivo

Comprender qué son las pruebas en un entorno reproducible: cómo funcionan, cómo deben ser, cómo se
detectan sus debilidades y cómo se mejoran.

### Punto de partida

- Codespace del curso abierto (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M05-01-pruebas-en-contenedores/`, con:
  - `app.py`: API con `/salud` (sin base de datos) y `/notas` (`POST` crea una nota, `GET` las lista, en PostgreSQL);
  - `tests/test_notas.py`: cuatro pruebas, dos sin base de datos y dos contra ella; `tests/conftest.py` con las piezas compartidas;
  - `requirements.txt` (lo que necesita la API) y `requirements-dev.txt` (pytest);
  - `Dockerfile`: una sola imagen con la API, pytest y las pruebas;
  - `compose.yaml`: `api` (puerto del host `8051`) y `db` (`postgres:16-alpine` con los datos en memoria).
- La solución completa está en `solucion/` (proyecto `m05-01-solucion`).

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M05-01-pruebas-en-contenedores
```

Si repites el lab, empieza limpio:

```bash
# Elimina contenedores (también el de pruebas, si existe) y la red de este proyecto
docker compose --profile pruebas down -v
```

### Qué está pasando

«En mi máquina pasan» es la versión de las pruebas de «en mi máquina funciona»: cada desarrollador
tiene su Python, sus librerías y su PostgreSQL (o ninguno), y la suite pasa o falla según quién la
ejecute. Ejecutarla **dentro del contenedor** de la aplicación hace que corra con las mismas versiones
que la API desplegada, y levantar la base de datos con [Compose](../glosario/04-compose.md#docker-compose) da a todo el equipo, y al [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) de
integración continua, la misma dependencia real, sin instalar nada.

| En un proyecto real | En este laboratorio |
|---------------------|---------------------|
| La suite de pruebas del servicio | `tests/test_notas.py` (4 pruebas con pytest) |
| Una base de datos de pruebas que nadie comparte | Servicio `db` con los datos en `tmpfs` (memoria): se borra con el contenedor |
| «Ejecuta las pruebas» en el pipeline | `docker compose run --rm api pytest -q` |
| El veredicto del pipeline | El código de salida del comando: `0` pasa, distinto de `0` falla |

Dos piezas de Compose hacen que funcione:

- `docker compose run --rm api <comando>` crea un contenedor **nuevo** del servicio `api` con otro comando (aquí, `pytest` en lugar de gunicorn), arranca antes sus dependencias (`depends_on`) y lo borra al terminar (`--rm`). No publica los puertos del servicio.
- `tmpfs: /var/lib/postgresql/data` en `db` pone los datos de PostgreSQL en memoria: al eliminar o parar el contenedor no queda nada.

### 1 — Ver las pruebas

Abre las pruebas en el editor:

```bash
# Abre el fichero de pruebas
code tests/test_notas.py
```

```python
"""Pruebas de la API de notas: dos sin base de datos y dos contra PostgreSQL."""


def test_salud_responde_ok(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.get_json() == {"estado": "ok"}


def test_nota_sin_texto_es_un_error(cliente):
    respuesta = cliente.post("/notas", json={"texto": "  "})
    assert respuesta.status_code == 400


def test_crear_nota_devuelve_201(cliente, bd_limpia):
    respuesta = cliente.post("/notas", json={"texto": "comprar pan"})
    assert respuesta.status_code == 201
    assert respuesta.get_json() == {"id": 1, "texto": "comprar pan"}


def test_la_nota_creada_aparece_en_la_lista(cliente, bd_limpia):
    cliente.post("/notas", json={"texto": "llamar a Marta"})
    respuesta = cliente.get("/notas")
    assert respuesta.get_json() == [{"id": 1, "texto": "llamar a Marta"}]
```

Los parámetros `cliente` y `bd_limpia` son **[fixtures](../glosario/05-diagnostico.md#fixture)** de pytest: piezas que pytest prepara antes
de cada prueba que las pide. Están en `tests/conftest.py`:

```python
@pytest.fixture
def cliente():
    # Cliente HTTP de Flask: llama a la API sin levantar gunicorn
    return app.test_client()


@pytest.fixture
def bd_limpia():
    # Deja la tabla vacía antes de cada prueba que la usa
    with conectar() as conn:
        crear_tabla(conn)
        conn.execute("TRUNCATE notas RESTART IDENTITY")
```

Las dos últimas pruebas piden `bd_limpia`, así que hablan con PostgreSQL de verdad: necesitan el
servicio `db` y las variables `DB_HOST`, `DB_PASSWORD`… que `compose.yaml` da al servicio `api`.

### 2 — Levantar la API y usarla

Construye la imagen y levanta los dos servicios, como harías para desarrollar:

```bash
# Construye la imagen de la API y arranca api y db
docker compose up -d --build
```

**Resultado esperado** (sin las líneas de la construcción):

```text
 m05-01-pruebas-en-contenedores-api  Built
 Network m05-01-pruebas-en-contenedores_default  Creating
 Network m05-01-pruebas-en-contenedores_default  Created
 Container m05-01-pruebas-en-contenedores-db-1  Creating
 Container m05-01-pruebas-en-contenedores-db-1  Created
 Container m05-01-pruebas-en-contenedores-api-1  Creating
 Container m05-01-pruebas-en-contenedores-api-1  Created
 Container m05-01-pruebas-en-contenedores-db-1  Starting
 Container m05-01-pruebas-en-contenedores-db-1  Started
 Container m05-01-pruebas-en-contenedores-db-1  Waiting
 Container m05-01-pruebas-en-contenedores-db-1  Healthy
 Container m05-01-pruebas-en-contenedores-api-1  Starting
 Container m05-01-pruebas-en-contenedores-api-1  Started
```

Espera un par de segundos a que gunicorn escuche y crea una nota:

```bash
# Crea una nota por la API publicada en el 8051
curl -s -X POST localhost:8051/notas -H 'Content-Type: application/json' -d '{"texto": "desde curl"}'
```

**Resultado esperado:**

```text
{"id":1,"texto":"desde curl"}
```

```bash
# Lista las notas
curl -s localhost:8051/notas
```

**Resultado esperado:**

```text
[{"id":1,"texto":"desde curl"}]
```

La API funciona y guarda en PostgreSQL. Ahora toca probarla.

### 3 — Ejecutar la suite dentro del contenedor

Lanza pytest en un contenedor nuevo del servicio `api`, que se borra al terminar:

```bash
# Ejecuta las pruebas dentro de la imagen de la API
docker compose run --rm api pytest -q
```

**Resultado esperado** (el tiempo cambia en cada ejecución):

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
....                                                                     [100%]
4 passed in 0.05s
```

**Cómo se lee:**

| Parte | Qué dice |
|-------|----------|
| `db-1  Running` | Compose ha comprobado la dependencia `db`: ya estaba en marcha y no la crea de nuevo |
| `....` | Un punto por prueba que pasa |
| `4 passed` | Las cuatro pruebas, también las dos que hablan con PostgreSQL |

Con `-v` ves el nombre de cada prueba y el entorno en el que corren:

```bash
# Ejecuta las pruebas en modo detallado
docker compose run --rm api pytest -v
```

**Resultado esperado:**

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-8.3.4, pluggy-1.7.0 -- /usr/local/bin/python3.12
cachedir: .pytest_cache
rootdir: /app
configfile: pytest.ini
testpaths: tests
collecting ... collected 4 items

tests/test_notas.py::test_salud_responde_ok PASSED                       [ 25%]
tests/test_notas.py::test_nota_sin_texto_es_un_error PASSED              [ 50%]
tests/test_notas.py::test_crear_nota_devuelve_201 PASSED                 [ 75%]
tests/test_notas.py::test_la_nota_creada_aparece_en_la_lista PASSED      [100%]

============================== 4 passed in 0.06s ===============================
```

`Python 3.12.16, pytest-8.3.4` y `rootdir: /app` son los del contenedor, no los de tu Codespace: el
mismo resultado lo obtiene cualquier compañero o el pipeline.

### 4 — Lo que las pruebas le han hecho a tu base de datos

Vuelve a listar las notas por la API:

```bash
# Lista las notas después de ejecutar las pruebas
curl -s localhost:8051/notas
```

**Resultado esperado:**

```text
[{"id":1,"texto":"llamar a Marta"}]
```

La nota «desde curl» ha desaparecido: la fixture `bd_limpia` vacía la tabla antes de cada prueba, y
las pruebas han usado la **misma** base de datos que la API en marcha. En este ejercicio no importa
porque los datos están en memoria y son [de usar y tirar](../glosario/05-diagnostico.md#bd-usar-y-tirar); en un proyecto real es la razón para que la
base de datos de las pruebas sea **otra**, que nadie use para nada más.

### 5 — Una prueba que falla a propósito

Las pruebas sirven para que un fallo pare el proceso. Añade al final de `tests/test_notas.py` una
prueba que no puede pasar:

```python


def test_falla_a_proposito(cliente):
    # Falla adrede: para ver qué devuelve pytest cuando una prueba no pasa
    respuesta = cliente.get("/salud")
    assert respuesta.get_json() == {"estado": "roto"}
```

Las pruebas están **copiadas dentro de la imagen** (`COPY . .` en el `Dockerfile`), así que hay que
reconstruirla para que vea el cambio:

```bash
# Reconstruye la imagen de la API con la prueba nueva
docker compose build api
```

**Resultado esperado** (últimas líneas):

```text
#12 resolving provenance for metadata file
#12 DONE 0.0s
 m05-01-pruebas-en-contenedores-api  Built
```

```bash
# Ejecuta la suite
docker compose run --rm api pytest -q
```

**Resultado esperado:**

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
....F                                                                    [100%]
=================================== FAILURES ===================================
____________________________ test_falla_a_proposito ____________________________

cliente = <FlaskClient <Flask 'app'>>

    def test_falla_a_proposito(cliente):
        # Falla adrede: para ver qué devuelve pytest cuando una prueba no pasa
        respuesta = cliente.get("/salud")
>       assert respuesta.get_json() == {"estado": "roto"}
E       AssertionError: assert {'estado': 'ok'} == {'estado': 'roto'}
E         
E         Differing items:
E         {'estado': 'ok'} != {'estado': 'roto'}
E         Use -v to get more diff

tests/test_notas.py:30: AssertionError
=========================== short test summary info ============================
FAILED tests/test_notas.py::test_falla_a_proposito - AssertionError: assert {...
1 failed, 4 passed in 0.06s
```

La `F` marca la prueba que falla; abajo, la línea exacta (`tests/test_notas.py:30`) y la diferencia
entre lo recibido (`'ok'`) y lo esperado (`'roto'`).

### 6 — El código de salida: el veredicto para una máquina

Una persona lee la `F`; un pipeline lee el **código de salida** del último comando, que en bash
guarda la variable `$?`. Justo después del comando anterior:

```bash
# Código de salida del último comando
echo $?
```

**Resultado esperado:**

```text
1
```

`docker compose run` devuelve el código del proceso que ejecutó dentro del contenedor: el de pytest.

| Código de pytest | Significa |
|------------------|-----------|
| `0` | Todas las pruebas han pasado |
| `1` | Alguna prueba ha fallado |
| `5` | No se ha ejecutado ninguna prueba (por ejemplo, un filtro `-k` que no coincide con nada) |

Quita la prueba `test_falla_a_proposito` del fichero, reconstruye y comprueba que el veredicto vuelve
a ser `0`:

```bash
# Reconstruye la imagen sin la prueba que falla
docker compose build api
```

```bash
# Ejecuta la suite
docker compose run --rm api pytest -q
```

```bash
# Código de salida
echo $?
```

**Resultado esperado:**

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
....                                                                     [100%]
4 passed in 0.05s
```

```text
0
```

## Comprueba tu entendimiento

**Sin base de datos, ¿qué pruebas pasan?**
Para la base de datos con `docker compose stop db` y ejecuta `docker compose run --rm --no-deps api pytest -q`
(`--no-deps` impide que Compose la vuelva a arrancar).
→ `..EE` y `2 passed, 2 errors`: las dos pruebas sin base de datos pasan; las dos que piden `bd_limpia`
dan **error** (fallan al prepararse, no en la comprobación) con `psycopg.OperationalError: [Errno -3] Temporary failure in name resolution`.
`echo $?` da `1`. Vuelve a arrancarla con `docker compose start db`.

```bash
# Arranca otra vez la base de datos
docker compose start db
```

## Investiga

**¿Qué pruebas hay sin ejecutarlas?** pytest puede solo recogerlas y listarlas:

```bash
# Lista las pruebas que encuentra pytest, sin ejecutarlas
docker compose run --rm api pytest --collect-only -q
```

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
tests/test_notas.py::test_salud_responde_ok
tests/test_notas.py::test_nota_sin_texto_es_un_error
tests/test_notas.py::test_crear_nota_devuelve_201
tests/test_notas.py::test_la_nota_creada_aparece_en_la_lista

4 tests collected in 0.01s
```

**¿Cómo ejecuto solo una?** Con `-k` y un trozo del nombre:

```bash
# Ejecuta solo las pruebas cuyo nombre contiene «lista»
docker compose run --rm api pytest -q -k lista
```

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
.                                                                        [100%]
1 passed, 3 deselected in 0.03s
```

Prueba con un filtro que no coincida con nada (`-k nada`) y mira `echo $?`: da `5`. Un pipeline que
solo comprobara «distinto de 1» daría por buena una ejecución sin pruebas.

## Experimenta

La fixture `bd_limpia` vacía la tabla antes de cada prueba. **Predice antes de ejecutar:** si la
quitas, ¿cuántas pruebas fallarán la primera vez, con la base de datos recién creada? ¿Y la segunda?

1. Empieza con una base de datos nueva:

   ```bash
   # Elimina contenedores y red: la base de datos en memoria desaparece
   docker compose down
   ```

2. En `tests/conftest.py`, comenta la línea del `TRUNCATE`:

   ```python
           # conn.execute("TRUNCATE notas RESTART IDENTITY")
   ```

3. Reconstruye y ejecuta dos veces:

   ```bash
   # Reconstruye la imagen con la fixture cambiada
   docker compose build api
   ```

   ```bash
   # Primera ejecución, con la base de datos vacía
   docker compose run --rm api pytest -q
   ```

   ```bash
   # Segunda ejecución, con lo que dejó la primera
   docker compose run --rm api pytest -q
   ```

**Resultado** (últimas líneas de cada ejecución):

```text
FAILED tests/test_notas.py::test_la_nota_creada_aparece_en_la_lista - Asserti...
1 failed, 3 passed in 0.09s
```

```text
FAILED tests/test_notas.py::test_crear_nota_devuelve_201 - AssertionError: as...
FAILED tests/test_notas.py::test_la_nota_creada_aparece_en_la_lista - Asserti...
2 failed, 2 passed in 0.06s
```

Ya la primera vez falla una: la prueba de la lista ve también la nota que creó la prueba anterior
(`Left contains one more item`). La segunda vez fallan dos: la nota nueva ya no tiene `id` 1. Las
pruebas han pasado a depender del **orden** y del **estado** que dejó la ejecución anterior. Vuelve a
dejar la línea del `TRUNCATE` sin comentar y reconstruye con `docker compose build api`.

## Mejora

La imagen de la API lleva pytest y las pruebas dentro: sobran en producción. Con un `Dockerfile`
**[multietapa](../glosario/02-imagenes.md#build-multietapa)** separas una etapa `test` (para ejecutar la suite) de la etapa `final` (la que se
entrega), y en Compose añades un servicio `pruebas` que construye la etapa `test`.

Abre el `Dockerfile` y sustitúyelo por este:

```bash
# Abre el Dockerfile
code Dockerfile
```

```dockerfile
# --- Etapa base: lo que necesita la API para servir, nada más ---
FROM python:3.12-slim AS base
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]

# --- Etapa test: la base más pytest y las pruebas ---
FROM base AS test
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY pytest.ini .
COPY tests/ tests/
CMD ["pytest", "-q"]

# --- Etapa final: la imagen que se despliega (sin pytest ni pruebas) ---
FROM base AS final
```

En `compose.yaml`, cambia el `build` de `api` para que construya la etapa `final` y añade el servicio
`pruebas` (entre `api` y `db`):

```bash
# Abre el fichero de Compose
code compose.yaml
```

```yaml
services:
  api:
    build:
      context: .
      target: final
    ports:
      - "8051:8000"
    environment:
      DB_HOST: db
      DB_NAME: curso
      DB_USER: curso
      DB_PASSWORD: curso
    depends_on:
      db:
        condition: service_healthy

  # Las pruebas, en su propio servicio: solo existe si se pide el perfil «pruebas»
  pruebas:
    build:
      context: .
      target: test
    profiles: ["pruebas"]
    environment:
      DB_HOST: db
      DB_NAME: curso
      DB_USER: curso
      DB_PASSWORD: curso
    depends_on:
      db:
        condition: service_healthy
```

(El servicio `db` queda igual.) Reconstruye y levanta la API:

```bash
# Reconstruye la API con la etapa final y la levanta
docker compose up -d --build
```

Ahora la imagen de la API ya no puede ejecutar las pruebas:

```bash
# Intenta ejecutar pytest en la imagen de entrega
docker compose run --rm api pytest -q
```

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "pytest": executable file not found in $PATH: unknown
```

Y el servicio `pruebas` sí (su comando por defecto ya es `pytest -q`; nombrarlo en `run` activa su
perfil):

```bash
# Ejecuta la suite con la imagen de la etapa test
docker compose run --rm pruebas
```

```text
 Container m05-01-pruebas-en-contenedores-db-1  Running
....                                                                     [100%]
4 passed in 0.06s
```

(La primera vez, antes de esas líneas, aparece la construcción de la imagen de pruebas.)

## Reto

### 1 — Un comando de pruebas para el pipeline

**La situación:** el equipo va a ejecutar la suite en integración continua. Un compañero propone el
comando `docker compose run --rm pruebas` tal cual. Pero ese comando deja la base de datos en marcha
al terminar, y en la siguiente ejecución del pipeline las pruebas se encontrarían su estado. Además,
el pipeline tiene que fallar si fallan las pruebas.

**Qué haces:** crea en la carpeta del ejercicio un script `pruebas.sh` que:

1. reconstruya y ejecute la suite con el servicio `pruebas`;
2. pase lo que pase, elimine contenedores y red del proyecto (también los del perfil `pruebas`);
3. termine con el **mismo código de salida** que pytest.

Pruébalo con la suite en verde y con `test_falla_a_proposito` añadida.

```bash
# Crea el script
code pruebas.sh
```

**Pistas:** guarda `$?` en una variable justo después de la ejecución, antes de limpiar (cualquier
comando posterior lo sobrescribe). `docker compose run` acepta `--build`. `down` solo elimina los
servicios de un perfil si se le pasa `--profile pruebas`. Termina con `exit` y la variable. Ejecútalo
con `bash pruebas.sh` y mira `echo $?`.

**Lo que buscas:** con la suite en verde, `echo $?` da `0`; con la prueba que falla, `1`. En los dos
casos, `docker compose ps -a` no muestra ningún contenedor.

<details>
<summary>Ver solución</summary>

```bash
#!/usr/bin/env bash
# Ejecuta la suite contra una BD nueva, lo deja todo limpio y devuelve el código de pytest.
set -u
cd "$(dirname "$0")"

docker compose run --rm --build pruebas
codigo=$?

# Pase lo que pase, se borra la BD de usar y tirar
docker compose --profile pruebas down -v

echo "Código de salida de las pruebas: $codigo"
exit $codigo
```

```bash
# Ejecuta el script con la suite en verde
bash pruebas.sh
```

Resultado (sin las líneas de construcción ni las líneas en blanco):

```text
 Network m05-01-pruebas-en-contenedores_default  Creating
 Network m05-01-pruebas-en-contenedores_default  Created
 Container m05-01-pruebas-en-contenedores-db-1  Creating
 Container m05-01-pruebas-en-contenedores-db-1  Created
 Container m05-01-pruebas-en-contenedores-db-1  Starting
 Container m05-01-pruebas-en-contenedores-db-1  Started
....                                                                     [100%]
4 passed in 0.06s
 Container m05-01-pruebas-en-contenedores-db-1  Stopping
 Container m05-01-pruebas-en-contenedores-db-1  Stopped
 Container m05-01-pruebas-en-contenedores-db-1  Removing
 Container m05-01-pruebas-en-contenedores-db-1  Removed
 Network m05-01-pruebas-en-contenedores_default  Removing
 Network m05-01-pruebas-en-contenedores_default  Removed
Código de salida de las pruebas: 0
```

`echo $?` da `0` y `docker compose ps -a` sale vacío:

```text
NAME      IMAGE     COMMAND   SERVICE   CREATED   STATUS    PORTS
```

Con `test_falla_a_proposito` añadida (extracto: se omite el detalle del fallo):

```text
....F                                                                    [100%]
=================================== FAILURES ===================================
...
=========================== short test summary info ============================
FAILED tests/test_notas.py::test_falla_a_proposito - AssertionError: assert {...
1 failed, 4 passed in 0.07s
 Container m05-01-pruebas-en-contenedores-db-1  Stopping
 Container m05-01-pruebas-en-contenedores-db-1  Stopped
 Container m05-01-pruebas-en-contenedores-db-1  Removing
 Container m05-01-pruebas-en-contenedores-db-1  Removed
 Network m05-01-pruebas-en-contenedores_default  Removing
 Network m05-01-pruebas-en-contenedores_default  Removed
Código de salida de las pruebas: 1
```

Y `echo $?` da `1`: el pipeline se pararía aquí, y la siguiente ejecución empezaría con una base de
datos nueva. Si el script terminara con el código de `down` (siempre `0`), el pipeline daría por
buenas pruebas que fallan. La solución completa (con el `Dockerfile` multietapa y el servicio
`pruebas`) está en `solucion/`:

```bash
# Ejecuta el script de la solución
bash solucion/pruebas.sh
```

**La regla:** las pruebas en contenedores valen para automatizar si cada ejecución empieza con
dependencias nuevas, limpia al terminar y conserva el código de salida de las pruebas.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| Has cambiado una prueba y pytest no ve el cambio | Las pruebas están copiadas en la imagen y no la has reconstruido | `docker compose build api` antes de `run`, o `docker compose run --rm --build api pytest -q` |
| `E   psycopg.OperationalError: [Errno -3] Temporary failure in name resolution` en las pruebas con base de datos | Has ejecutado con `--no-deps` o con `db` parado | `docker compose start db` (bloque de abajo) |
| `curl: (56) Recv failure: Connection reset by peer` justo después de `up -d` | gunicorn aún no escucha | Espera un par de segundos y repite |
| `exec: "pytest": executable file not found in $PATH` | Tras la Mejora, la imagen de `api` es la etapa `final` | Usa el servicio `pruebas`: `docker compose run --rm pruebas` |
| `Bind for 0.0.0.0:8051 failed: port is already allocated` | Sigue vivo otro proyecto con el `8051` (por ejemplo, la solución, proyecto `m05-01-solucion`) | `docker compose -p m05-01-solucion down -v` |
| Las pruebas sin base de datos pasan, pero las que la usan se quedan esperando y fallan por tiempo | Reglas de red de Docker del Codespace que bloquean las redes de Compose | `bash scripts/red-docker-codespace.sh` desde la raíz del repositorio (ver abajo) |

```bash
# Arranca la base de datos del proyecto
docker compose start db
```

```bash
# Ejecuta las pruebas reconstruyendo antes la imagen
docker compose run --rm --build api pytest -q
```

```bash
# Elimina el proyecto de la solución si ocupa el puerto
docker compose -p m05-01-solucion down -v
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

Para terminar, deja limpio el proyecto (contenedores, red e imágenes del lab):

```bash
# Elimina todo lo de este lab, incluido el servicio de pruebas y sus imágenes
docker compose --profile pruebas down -v --rmi local
```

## Conclusiones

### Qué son las pruebas en un entorno reproducible

Ejecutar la suite **dentro de la imagen** de la aplicación y contra **dependencias reales creadas
para la ocasión**. El resultado deja de depender de la máquina de quien las ejecuta: Python 3.12.16,
pytest 8.3.4 y PostgreSQL 16 son los mismos en tu Codespace, en el de un compañero y en el pipeline.

```text
docker compose run --rm api pytest -q
        │            │    │     └─ el comando que sustituye al de la imagen
        │            │    └─ el servicio: su imagen, variables y depends_on
        │            └─ borra el contenedor al terminar
        └─ arranca antes db (healthy) y devuelve el código de pytest
```

### Cómo deben ser

| Requisito | En el lab |
|-----------|-----------|
| Mismo entorno que la aplicación | La imagen de la API (o su etapa `test`) |
| Dependencias reales, no simuladas | PostgreSQL 16 en el servicio `db` |
| Datos de usar y tirar | `tmpfs` en `db` y `down -v` al terminar |
| Cada prueba independiente del orden y de la anterior | `bd_limpia` vacía la tabla antes de cada una |
| Un veredicto que lee una máquina | Código de salida: `0` pasa, `1` falla, `5` sin pruebas |
| La imagen que se entrega, sin herramientas de pruebas | Etapas `test` y `final` en el `Dockerfile` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Pruebas contra la base de datos que se usa para otra cosa | La nota «desde curl» desaparece tras la suite | Datos de desarrollo borrados |
| Pruebas que dependen del estado anterior | Sin `TRUNCATE`: 1 fallo la primera vez, 2 la segunda | Suite que pasa o falla según el orden y el historial |
| Imagen no reconstruida | La prueba nueva no aparece | Se prueba un código distinto del que tienes delante |
| Dependencia ausente | `--no-deps` con `db` parado: `2 errors` | Error en la preparación, no en la prueba |
| Script que pierde el código de salida | Terminar con el código de `down` | Pipeline en verde con pruebas en rojo |

### Cómo se perfecciona

Separando la etapa de pruebas de la de entrega en el `Dockerfile`, dando a las pruebas su propio
servicio (o su propio [proyecto Compose](../glosario/04-compose.md#proyecto-compose), con `-p`) para que nunca compartan base de datos con nada,
envolviendo la ejecución en un script que limpia y conserva el código de salida, y ejecutándolo igual
en local y en el pipeline (lo verás en M06).

### En una frase

> 🔑 Una suite es reproducible cuando corre en la imagen, contra dependencias nuevas en cada ejecución, y deja su veredicto en el código de salida.
