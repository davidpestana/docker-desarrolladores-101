# Lab — Elegir la imagen base

[← Página anterior](04-lab-build-multietapa.md) · [Siguiente página →](06-lab-etiquetas-y-versiones.md)

En este lab practicas la **elección de la [imagen base](../glosario/02-imagenes.md#imagen-base) y su reproducibilidad** con una API mínima en
Python (Flask + gunicorn) cuyo [Dockerfile](../glosario/02-imagenes.md#dockerfile) recibe la base como parámetro (`ARG BASE`). Construyes la
misma API sobre `python:3.12`, `python:3.12-slim` y `python:3.12-alpine`, comparas tamaño y
herramientas, y fijas la base con su versión exacta y su [digest](../glosario/02-imagenes.md#digest).

### Objetivo

Comprender qué aporta y qué cuesta cada imagen base y cómo se fija para que el build sea
reproducible: cómo funciona, cómo debe ser, cómo se detectan sus debilidades y cómo se mejora.

### Punto de partida

- Codespace del curso abierto, con una terminal (**Terminal → New Terminal**).
- Ejercicio: [`ejercicios/M02-05-imagen-base/`](../../ejercicios/M02-05-imagen-base/), con `app.py`,
  `requirements.txt`, un `.dockerignore` y un `Dockerfile` con `ARG BASE`. La versión terminada (base
  fijada y dependencias congeladas) está en `solucion/`.
- La imagen `python:3.12` ocupa más de 1 GB: la primera descarga tarda un poco.
- Puerto del lab: `8025`.

Si repites el lab, borra primero lo que creó la vez anterior:

```bash
# Borra el contenedor y las imágenes de este lab, si existen
docker rm -f m02-05-api
docker rmi saludos:m02-05-slim saludos:m02-05-completa saludos:m02-05-alpine saludos:m02-05-fijada saludos:m02-05-mezcla
```

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M02-05-imagen-base
```

### Qué está pasando

`FROM` es la decisión que más pesa en una imagen: trae el sistema operativo, el intérprete y todo lo
que su autor decidió incluir. Las imágenes oficiales de Python se publican en variantes:

| Variante | Sobre qué | Pensada para |
|----------|-----------|--------------|
| `python:3.12` | Debian completo con compiladores y herramientas | Compilar dependencias con extensiones en C, depurar |
| `python:3.12-slim` | Debian reducido | Ejecutar aplicaciones; la del curso |
| `python:3.12-alpine` | [Alpine](../glosario/02-imagenes.md#slim-alpine) Linux (musl en lugar de glibc, BusyBox) | Imágenes muy pequeñas, con matices |

Y la [etiqueta](../glosario/01-contenedores.md#etiqueta) `3.12` **se mueve**: cada vez que sale un parche de Python (3.12.15, 3.12.16…) o se
actualiza Debian, se publica una imagen nueva con la misma etiqueta. Dos builds del mismo Dockerfile
en fechas distintas pueden partir de bases distintas. El **digest** (`sha256:…`) identifica una
imagen concreta del [registro](../glosario/01-contenedores.md#registro) y no cambia nunca.

### 1 — Leer el Dockerfile parametrizado

```bash
# Abre el Dockerfile del ejercicio
code Dockerfile
```

```dockerfile
# API «saludos» con la imagen base como parámetro de construcción
# Se elige al construir: docker build --build-arg BASE=python:3.12-alpine ...
ARG BASE=python:3.12-slim
FROM ${BASE}

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

**Cómo se lee:** `ARG BASE=…` declara un parámetro con valor por defecto; `FROM ${BASE}` lo usa. Un
`ARG` antes del primer `FROM` solo sirve para los `FROM`. Con `--build-arg BASE=…` se cambia la base
sin tocar el fichero.

### 2 — Construir sobre slim

Construyes con el valor por defecto.

```bash
# Construye la API sobre python:3.12-slim (valor por defecto de BASE)
docker build -t saludos:m02-05-slim .
```

**Resultado esperado** (si ya construiste antes una imagen con estos mismos pasos, salen como
`CACHED`; si no, verás `pip install` trabajando unos segundos):

```text
[+] Building 0.1s (10/10) FINISHED                                                   docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 398B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/5] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 490B                                                              0.0s
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => CACHED [3/5] COPY requirements.txt .                                                       0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => CACHED [5/5] COPY app.py .                                                                 0.0s
 => exporting to image                                                                         0.0s
 => => exporting layers                                                                        0.0s
 => => writing image sha256:ef2ba9a77495890f7bd1662935fb0c4f314c9947f8865b170c386ae3cb3656c2   0.0s
 => => naming to docker.io/library/saludos:m02-05-slim                                         0.0s
```

**Cómo se lee:** aquí todo salió de la [caché](../glosario/02-imagenes.md#cache-de-construccion) porque estos pasos son idénticos a los de otro lab del
módulo; la imagen resultante tiene incluso el mismo `sha256` que aquella. Mismos pasos sobre la misma base dan la misma imagen.

### 3 — Construir sobre la imagen completa

```bash
# Construye la API sobre python:3.12 (Debian completo)
docker build --build-arg BASE=python:3.12 -t saludos:m02-05-completa .
```

**Resultado esperado** (los tiempos dependen de la red; si ya tenías `python:3.12`, no hay descargas):

```text
[+] Building 18.9s (11/11) FINISHED                                                  docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 398B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12                                 1.2s
 => [auth] library/python:pull token for registry-1.docker.io                                  0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/5] FROM docker.io/library/python:3.12@sha256:9dd21fafb95870b99f9faa703a947d08feeb6730  14.8s
...
 => => sha256:807982f6af4fc03f2d394347e6e9bcaab579df144f168742316271ff8f 237.38MB / 237.38MB  11.0s
...
 => [2/5] WORKDIR /app                                                                         0.4s
 => [3/5] COPY requirements.txt .                                                              0.0s
 => [4/5] RUN pip install --no-cache-dir -r requirements.txt                                   2.4s
 => [5/5] COPY app.py .                                                                        0.0s
 => exporting to image                                                                         0.1s
 => => exporting layers                                                                        0.1s
 => => writing image sha256:ae7642c993d5bf6dd436b11697d7e4085a820f35ee9ee837e88e96b76dcc60a9   0.0s
 => => naming to docker.io/library/saludos:m02-05-completa                                     0.0s
```

(Se omiten las líneas del resto de [capas](../glosario/02-imagenes.md#capa) descargadas.) **Cómo se lee:** casi 15 s solo en traer la
base; una de sus capas pesa 237 MB comprimida. `pip install` se rehace: la capa anterior es otra
(otra base), así que la caché de slim no sirve.

### 4 — Construir sobre alpine

```bash
# Construye la API sobre python:3.12-alpine
docker build --build-arg BASE=python:3.12-alpine -t saludos:m02-05-alpine .
```

**Resultado esperado:**

```text
[+] Building 5.0s (10/10) FINISHED                                                   docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 398B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-alpine                          0.7s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/5] FROM docker.io/library/python:3.12-alpine@sha256:c5ba3deef00c7758561a0f03c26f44f105  1.0s
...
 => => sha256:113b91713f05dfc8999a7dd895088c7afb068e656eb1c802fab15c92d3e5c 13.78MB / 13.78MB  0.6s
...
 => [2/5] WORKDIR /app                                                                         0.0s
 => [3/5] COPY requirements.txt .                                                              0.0s
 => [4/5] RUN pip install --no-cache-dir -r requirements.txt                                   3.1s
 => [5/5] COPY app.py .                                                                        0.0s
 => exporting to image                                                                         0.1s
 => => exporting layers                                                                        0.1s
 => => writing image sha256:2e8d3a99ba2aa6c14a11b89184d144eaa70451e13ee49f08ca69f023868a2e86   0.0s
 => => naming to docker.io/library/saludos:m02-05-alpine                                       0.0s
```

**Cómo se lee:** la base de alpine se descarga en 1 s: su capa mayor son 13,78 MB.

### 5 — Comparar tamaños

```bash
# Lista las imágenes de este lab
docker image ls --filter 'reference=saludos:m02-05-*'
```

**Resultado esperado** (los ID y las fechas cambian):

```text
REPOSITORY   TAG               IMAGE ID       CREATED          SIZE
saludos      m02-05-alpine     2e8d3a99ba2a   11 seconds ago   63.5MB
saludos      m02-05-completa   ae7642c993d5   17 seconds ago   1.12GB
saludos      m02-05-slim       ef2ba9a77495   6 minutes ago    134MB
```

**Cómo se lee:** la misma API, con el mismo código y las mismas dependencias, ocupa 1,12 GB, 134 MB
o 63,5 MB según la línea `FROM`. La diferencia es todo lo que trae la base.

### 6 — Ver qué trae cada base

Compruebas sobre qué sistema corre cada imagen y qué versión de Python lleva. Primero la completa:

```bash
# Sistema operativo y versión de Python de la imagen completa
docker run --rm saludos:m02-05-completa sh -c 'head -1 /etc/os-release; python --version'
```

**Resultado esperado:**

```text
PRETTY_NAME="Debian GNU/Linux 13 (trixie)"
Python 3.12.16
```

```bash
# Sistema operativo y versión de Python de la imagen slim
docker run --rm saludos:m02-05-slim sh -c 'head -1 /etc/os-release; python --version'
```

**Resultado esperado:**

```text
PRETTY_NAME="Debian GNU/Linux 13 (trixie)"
Python 3.12.16
```

```bash
# Sistema operativo y versión de Python de la imagen alpine
docker run --rm saludos:m02-05-alpine sh -c 'head -1 /etc/os-release; python --version'
```

**Resultado esperado:**

```text
NAME="Alpine Linux"
Python 3.12.16
```

Ahora, qué herramientas hay. El bucle busca seis programas y dice cuáles faltan:

```bash
# Herramientas disponibles en la imagen completa
docker run --rm saludos:m02-05-completa sh -c 'for h in bash curl git gcc apt-get apk; do command -v $h || echo "--- $h no está"; done'
```

**Resultado esperado:**

```text
/usr/bin/bash
/usr/bin/curl
/usr/bin/git
/usr/bin/gcc
/usr/bin/apt-get
--- apk no está
```

```bash
# Herramientas disponibles en la imagen slim
docker run --rm saludos:m02-05-slim sh -c 'for h in bash curl git gcc apt-get apk; do command -v $h || echo "--- $h no está"; done'
```

**Resultado esperado:**

```text
/usr/bin/bash
--- curl no está
--- git no está
--- gcc no está
/usr/bin/apt-get
--- apk no está
```

```bash
# Herramientas disponibles en la imagen alpine
docker run --rm saludos:m02-05-alpine sh -c 'for h in bash curl git gcc apt-get apk; do command -v $h || echo "--- $h no está"; done'
```

**Resultado esperado:**

```text
--- bash no está
--- curl no está
--- git no está
--- gcc no está
--- apt-get no está
/sbin/apk
```

**Cómo se lee:**

| | Completa | Slim | Alpine |
|--|----------|------|--------|
| Sistema | Debian 13 | Debian 13 | Alpine Linux |
| Python | 3.12.16 | 3.12.16 | 3.12.16 |
| `bash` · `curl` · `git` · `gcc` | Sí · Sí · Sí · Sí | Sí · No · No · No | No · No · No · No |
| Gestor de paquetes | `apt-get` | `apt-get` | `apk` |
| Imagen de la API | 1,12 GB | 134 MB | 63,5 MB |

La completa trae compiladores y utilidades que la API nunca usa. Alpine es la más pequeña, pero usa
**musl** en lugar de **glibc** como biblioteca de C: las dependencias de Python con partes compiladas
(numpy, psycopg, criptografía…) no siempre tienen paquete precompilado para musl y entonces pip intenta
compilarlas, con `gcc` que alpine no trae. Slim es el equilibrio que usa el curso.

### 7 — La API funciona sobre alpine

```bash
# Arranca la variante alpine publicada en el 8025
docker run -d --name m02-05-api -p 8025:8000 saludos:m02-05-alpine
```

```bash
# Llama a la API
curl -s localhost:8025/saludo/Ana
```

**Resultado esperado:**

```text
{"mensaje":"Hola, Ana"}
```

**Cómo se lee:** Flask y gunicorn son Python puro, así que funcionan igual sobre musl. Con
dependencias compiladas habría que comprobarlo una a una.

### 8 — Traer las bases con su nombre

Para [inspeccionar](../glosario/05-diagnostico.md#docker-inspect) las bases por su nombre, las descargas (el build las usa, pero no siempre las deja
en la lista de imágenes). Empieza por alpine:

```bash
# Descarga la base alpine con su nombre
docker pull python:3.12-alpine
```

**Resultado esperado** (el digest cambia cuando se publica una versión nueva; si el build ya trajo
las capas, salen como `Already exists`):

```text
3.12-alpine: Pulling from library/python
881fc932939e: Already exists
aa121b1b1cdb: Already exists
113b91713f05: Already exists
cc36311dc778: Already exists
Digest: sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89
Status: Downloaded newer image for python:3.12-alpine
docker.io/library/python:3.12-alpine
```

Haz lo mismo con las otras dos; la salida tiene la misma forma:

```bash
# Descarga la base slim con su nombre
docker pull python:3.12-slim
```

```bash
# Descarga la base completa con su nombre
docker pull python:3.12
```

```bash
# Lista las bases de Python 3.12
docker image ls 'python:3.12*'
```

**Resultado esperado** (los ID y las fechas cambian):

```text
REPOSITORY   TAG           IMAGE ID       CREATED       SIZE
python       3.12          49bd3aa85965   6 days ago    1.11GB
python       3.12-slim     d497f3e5689c   6 days ago    119MB
python       3.12-alpine   4076016aea54   3 weeks ago   48.9MB
```

**Cómo se lee:** las bases solas: 1,11 GB, 119 MB y 48,9 MB. La API añade en las tres unos 15 MB de dependencias.

### 9 — Averiguar la versión exacta y el digest

`3.12-slim` hoy es una versión concreta de Python. La imagen la declara en sus [variables de entorno](../glosario/01-contenedores.md#variable-de-entorno):

```bash
# Muestra la versión exacta de Python que hay detrás de la etiqueta 3.12-slim
docker run --rm python:3.12-slim python --version
```

**Resultado esperado** (la versión de parche depende del día en que descargas la imagen):

```text
Python 3.12.16
```

Y el digest, el identificador inmutable que el registro dio a esa imagen:

```bash
# Muestra el digest de registro de la imagen base
docker image inspect --format '{{index .RepoDigests 0}}' python:3.12-slim
```

**Resultado esperado** (el tuyo será distinto si se ha publicado una imagen nueva):

```text
python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
```

**Cómo se lee:** la etiqueta `3.12-slim` apunta **hoy** a esa imagen; mañana puede apuntar a otra. El
digest `sha256:5b5f…` siempre es esa misma imagen: si su contenido cambiase, cambiaría el digest. Es
el digest del índice multiplataforma, así que también vale para otras arquitecturas (arm64).

### 10 — Fijar la base

Fijas la base en el Dockerfile con la versión exacta **y** el digest. Cambia la línea `ARG BASE=…`
por esta, **con tu digest** del paso 9, y guarda:

```dockerfile
ARG BASE=python:3.12.16-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
```

```bash
# Construye con la base fijada
docker build -t saludos:m02-05-fijada .
```

**Resultado esperado:**

```text
[+] Building 0.0s (10/10) FINISHED                                                   docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 597B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12.16-slim@sha256:5b5fe805d367f8f  0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/5] FROM docker.io/library/python:3.12.16-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f  0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 63B                                                               0.0s
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => CACHED [3/5] COPY requirements.txt .                                                       0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => CACHED [5/5] COPY app.py .                                                                 0.0s
 => exporting to image                                                                         0.0s
 => => exporting layers                                                                        0.0s
 => => writing image sha256:ef2ba9a77495890f7bd1662935fb0c4f314c9947f8865b170c386ae3cb3656c2   0.0s
 => => naming to docker.io/library/saludos:m02-05-fijada                                       0.0s
```

```bash
# Compara la imagen fijada con la de slim
docker image ls --filter 'reference=saludos:m02-05-*'
```

**Resultado esperado:**

```text
REPOSITORY   TAG               IMAGE ID       CREATED              SIZE
saludos      m02-05-alpine     2e8d3a99ba2a   58 seconds ago       63.5MB
saludos      m02-05-completa   ae7642c993d5   About a minute ago   1.12GB
saludos      m02-05-fijada     ef2ba9a77495   6 minutes ago        134MB
saludos      m02-05-slim       ef2ba9a77495   6 minutes ago        134MB
```

**Cómo se lee:** `m02-05-fijada` y `m02-05-slim` tienen el **mismo ID**: hoy son la misma imagen.
La diferencia está en el futuro: cuando `3.12-slim` pase a apuntar a otra base, el build sin fijar
cambiará y el fijado seguirá dando exactamente esta.

| Cómo escribes la base | Qué fijas | Cuándo cambia |
|-----------------------|-----------|---------------|
| `python:3.12-slim` | La rama menor de Python | Cada parche de Python o de Debian |
| `python:3.12.16-slim` | La versión exacta de Python | Cuando se reconstruye la imagen con parches de Debian |
| `python:3.12.16-slim@sha256:…` | Una imagen concreta | Nunca; la etiqueta queda solo para que se lea |

## Comprueba tu entendimiento

**El digest no depende de quién lo pregunte**
Ejecuta `docker pull python:3.12.16-slim` y después `docker image inspect --format '{{index .RepoDigests 0}}' python:3.12.16-slim`.
→ El mismo `python@sha256:…` que el de `python:3.12-slim` del paso 9 (si no se ha publicado nada
entre medias): dos etiquetas distintas que hoy apuntan a la misma imagen.

## Experimenta

Con etiqueta **y** digest, ¿cuál manda? Vas a construir con la etiqueta de slim y el digest de alpine
(el del paso 8; usa el tuyo).

**Antes de ejecutar, predice:** ¿sobre qué sistema quedará la imagen, Debian o Alpine? ¿O fallará el build?

```bash
# Construye con la etiqueta de slim y el digest de alpine
docker build --build-arg BASE=python:3.12.16-slim@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89 -t saludos:m02-05-mezcla .
```

```text
[+] Building 0.0s (10/10) FINISHED                                                   docker:default
 => [internal] load metadata for docker.io/library/python:3.12.16-slim@sha256:c5ba3deef00c775  0.0s
 => [1/5] FROM docker.io/library/python:3.12.16-slim@sha256:c5ba3deef00c7758561a0f03c26f44f10  0.0s
...
 => => writing image sha256:2e8d3a99ba2aa6c14a11b89184d144eaa70451e13ee49f08ca69f023868a2e86   0.0s
```

```bash
# Mira sobre qué sistema ha quedado
docker run --rm saludos:m02-05-mezcla sh -c "head -1 /etc/os-release"
```

```text
NAME="Alpine Linux"
```

**Qué ha pasado:** el build no ha fallado y la imagen es **la de alpine** (el mismo `sha256:2e8d…` que
`m02-05-alpine`). Cuando hay digest, Docker ignora la etiqueta: solo es un comentario legible. Por eso
hay que copiar el digest con cuidado y revisar que corresponde a la etiqueta que se escribe; un digest
que no existe sí falla (`failed to resolve source metadata … not found`).

## Reto

### 1 — Fijar también las dependencias

**La situación:** con la base fijada, un compañero da el build por reproducible. Pero
`requirements.txt` solo fija Flask y gunicorn; pip elige el día del build las versiones de Werkzeug,
Jinja2, click… Si mañana sale un Werkzeug nuevo, el mismo Dockerfile dará otra imagen.

**Qué haces:** saca de la imagen `saludos:m02-05-slim` la lista exacta de lo que pip instaló y úsala
como `requirements.txt`. Reconstruye y comprueba que la API sigue funcionando.

**Pistas:** `pip freeze` lista los paquetes instalados con su versión exacta, y puedes ejecutarlo en un
contenedor de la imagen con `docker run --rm …`.

**Lo que buscas:** un `requirements.txt` con **todas** las dependencias, directas e indirectas, con `==`.

<details>
<summary>Ver solución</summary>

```bash
# Lista lo que hay instalado en la imagen, con versiones exactas
docker run --rm saludos:m02-05-slim pip freeze
```

```text
blinker==1.9.0
click==8.5.1
Flask==3.1.0
gunicorn==23.0.0
itsdangerous==2.2.0
Jinja2==3.1.6
MarkupSafe==3.0.4
packaging==26.4
Werkzeug==3.1.9
```

Copia esas líneas en `requirements.txt` (sustituyendo las dos que había), guarda y reconstruye:

```bash
# Reconstruye con las dependencias congeladas y la base fijada
docker build -t saludos:m02-05-fijada .
```

`pip install` se rehace porque `requirements.txt` ha cambiado; la API responde igual. Ahora el build
depende solo de lo que está escrito en el repositorio: la base por digest y cada paquete por versión
exacta. La solución completa (`solucion/Dockerfile` y `solucion/requirements.txt`) es exactamente esto.

Fijar tiene un coste: las correcciones de seguridad ya no llegan solas. Hay que actualizar a
propósito, con una herramienta que proponga los cambios (Dependabot, Renovate) y un [escaneo](../glosario/06-publicacion-seguridad.md#escaneo) que avise (M06).

**La regla:** un build es reproducible cuando todo lo que entra está fijado (la base por digest y las
dependencias, también las indirectas, por versión exacta) y se actualiza a propósito, no por casualidad.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `failed to resolve source metadata for docker.io/library/python:3.12.16-slim@sha256:0000…: not found` | Digest mal copiado o inexistente | Vuelve a sacarlo con `docker image inspect --format '{{index .RepoDigests 0}}' python:3.12-slim` |
| `Error response from daemon: No such image: python:3.12-alpine` en `docker image inspect` | El build usó la base pero no la dejó con nombre en la lista de imágenes | `docker pull python:3.12-alpine` (paso 8) |
| `template parsing error: … error calling index: reflect: slice index out of range` al pedir `RepoDigests` | La imagen se construyó en local y nunca vino de un registro: no tiene digest de registro | Pregunta por la base (`python:3.12-slim`), no por tu imagen |
| Una dependencia con partes compiladas falla al instalar en alpine y la salida de pip habla de compilar o de `gcc` | No hay paquete precompilado para musl y alpine no trae compilador | Usa slim o instala las herramientas de compilación en una etapa aparte (lab 04) |

```bash
# Saca el digest de la imagen base
docker image inspect --format '{{index .RepoDigests 0}}' python:3.12-slim
```

### Cierre

Para dejar el Codespace limpio (la imagen completa ocupa más de 1 GB):

```bash
# Borra el contenedor de este lab
docker rm -f m02-05-api
```

```bash
# Borra las imágenes de este lab
docker rmi saludos:m02-05-slim saludos:m02-05-completa saludos:m02-05-alpine saludos:m02-05-fijada saludos:m02-05-mezcla
```

```bash
# Borra las bases completa y alpine y la etiqueta exacta (slim la usan otros labs)
docker rmi python:3.12 python:3.12-alpine python:3.12.16-slim
```

## Conclusiones

### Qué es la imagen base y la reproducibilidad

La imagen base es todo lo que hay debajo de tu aplicación: sistema, intérprete y utilidades. Decide
la mayor parte del tamaño (1,12 GB, 134 MB o 63,5 MB para la misma API) y de la [superficie](../glosario/06-publicacion-seguridad.md#superficie-de-ataque) de la
imagen. La reproducibilidad es que el mismo Dockerfile dé la misma imagen hoy y dentro de seis meses,
y para eso todo lo que entra tiene que estar fijado.

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Base con lo justo para ejecutar | `python:3.12-slim` |
| Versión exacta legible | `python:3.12.16-slim` |
| Identidad inmutable | `@sha256:5b5fe805…` |
| Dependencias indirectas fijadas | `requirements.txt` desde `pip freeze` |
| Base cambiable sin editar | `ARG BASE` + `--build-arg` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Base completa para ejecutar | 1,12 GB con `gcc` y `git` dentro | Descargas lentas, más paquetes que parchear |
| Alpine sin comprobar | musl en lugar de glibc; ni `bash` ni `gcc` | Dependencias compiladas que no instalan o se comportan distinto |
| Etiqueta que se mueve | La etiqueta `3.12-slim` es una versión concreta solo hoy | Builds distintos según el día |
| Digest que no corresponde a la etiqueta | Experimenta: etiqueta slim, imagen alpine | Una base distinta de la que se lee |

### Cómo se perfecciona

Con una herramienta que proponga actualizar el digest y las dependencias cuando haya versiones nuevas
(Dependabot o Renovate), un escaneo de [vulnerabilidades](../glosario/06-publicacion-seguridad.md#cve) que diga cuándo hace falta (M06) y, para
dependencias compiladas, una etapa de construcción separada de la de ejecución (lab 04).

### En una frase

> 🔑 Elige la base más pequeña que ejecuta tu aplicación y fíjala por digest: la etiqueta dice lo que
> querías, el digest garantiza lo que obtienes.
