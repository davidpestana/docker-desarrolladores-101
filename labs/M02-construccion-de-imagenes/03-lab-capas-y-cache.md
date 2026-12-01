# Lab — Capas y caché

[← Página anterior](02-lab-contexto-y-dockerignore.md) · [Siguiente página →](04-lab-build-multietapa.md)

En este lab practicas la **[caché](../glosario/02-imagenes.md#cache-de-construccion) de [capas](../glosario/02-imagenes.md#capa)** con una API mínima en Python que depende de `numpy`, una
dependencia grande como las que tiene cualquier proyecto real. Su [Dockerfile](../glosario/02-imagenes.md#dockerfile) copia el código antes de
instalar las dependencias: cambias una línea de `app.py` y el build lo reinstala todo. Reordenas el
Dockerfile, mides la diferencia con `time` y aprendes a leer los mensajes `CACHED`.

### Objetivo

Comprender cómo funciona la caché de capas de `docker build` y por qué importa el orden de las
instrucciones: cómo funciona, cómo debe ser, cómo se detectan sus debilidades y cómo se mejora.

### Punto de partida

- Codespace del curso abierto, con una terminal (**Terminal → New Terminal**).
- Ejercicio: [`ejercicios/M02-03-capas-y-cache/`](../../ejercicios/M02-03-capas-y-cache/), con `app.py`,
  `requirements.txt` (Flask, gunicorn y `numpy==2.1.3`), un `.dockerignore` y un `Dockerfile` mal
  ordenado. La versión terminada está en `solucion/`.
- Puerto del lab: `8023`.

Si repites el lab, borra primero el contenedor y la imagen (la caché de construcción se conserva; el
paso 2 te dice qué cambia):

```bash
# Borra el contenedor y la imagen de este lab, si existen
docker rm -f m02-03-api
docker rmi saludos:m02-03
```

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M02-03-capas-y-cache
```

### Qué está pasando

Cada instrucción del Dockerfile produce una capa. Al reconstruir, Docker recorre las instrucciones
de arriba abajo y, para cada una, comprueba si ya tiene una capa hecha **con la misma instrucción,
sobre la misma capa anterior y con los mismos ficheros de entrada**. Si la tiene, la reutiliza
(`CACHED`) sin ejecutar nada. En cuanto una instrucción cambia, esa capa **y todas las de debajo** se
vuelven a hacer.

| Instrucción | Qué compara Docker para reutilizar la capa |
|-------------|-------------------------------------------|
| `FROM` | La [imagen base](../glosario/02-imagenes.md#imagen-base) (su identificador) |
| `RUN …` | El texto del comando y la capa anterior; **no** mira qué descargaría |
| `COPY …` | El contenido (suma de comprobación) de los ficheros copiados y la capa anterior |

En un equipo, el código cambia decenas de veces al día y las dependencias, unas pocas veces al mes.
Si cada cambio de código obliga a reinstalar dependencias, cada build tarda lo que tarda `pip install`.

### 1 — Leer el Dockerfile mal ordenado

Abres el Dockerfile para ver el orden de partida.

```bash
# Abre el Dockerfile del ejercicio
code Dockerfile
```

```dockerfile
# API «saludos» con un orden de instrucciones que desaprovecha la caché
FROM python:3.12-slim

WORKDIR /app

# Copia todo el proyecto de una vez: código y lista de dependencias juntos
COPY . .

# Instala las dependencias después de copiar el código
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

**Cómo se lee:** `COPY . .` mete en la misma capa `app.py` y `requirements.txt`. La capa de `pip
install` va debajo, así que depende de **todo** lo que se copió.

### 2 — Construir y medir

Construyes la imagen y mides cuánto tarda con `time`, que se antepone a cualquier comando.

```bash
# Construye la imagen y mide el tiempo total
time docker build -t saludos:m02-03 .
```

**Resultado esperado** (los tiempos dependen de la máquina y de la red, y cambian en cada
ejecución; si ya hiciste este lab, el paso `[4/4]` puede salir `CACHED`):

```text
[+] Building 5.8s (9/9) FINISHED                                                     docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 412B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/4] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 1.16kB                                                            0.0s
 => CACHED [2/4] WORKDIR /app                                                                  0.0s
 => [3/4] COPY . .                                                                             0.0s
 => [4/4] RUN pip install --no-cache-dir -r requirements.txt                                   5.3s
 => exporting to image                                                                         0.4s
 => => exporting layers                                                                        0.4s
 => => writing image sha256:0fe9b6ae9dc3e41ded4d52543dfbd2faf9d34d964a8117ac58720d8c532eec7a   0.0s
 => => naming to docker.io/library/saludos:m02-03                                              0.0s

real    0m5.946s
user    0m0.094s
sys     0m0.055s
```

**Cómo se lee:** `real` es el tiempo de reloj: unos 6 s, de los que 5,3 s son `pip install`
descargando e instalando numpy y Flask. Es la referencia para comparar.

### 3 — Reconstruir sin cambios

Repites el build sin tocar nada.

```bash
# Reconstruye sin haber cambiado nada
time docker build -t saludos:m02-03 .
```

**Resultado esperado:**

```text
[+] Building 0.0s (9/9) FINISHED                                                     docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 412B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/4] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 125B                                                              0.0s
 => CACHED [2/4] WORKDIR /app                                                                  0.0s
 => CACHED [3/4] COPY . .                                                                      0.0s
 => CACHED [4/4] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => exporting to image                                                                         0.0s
 => => exporting layers                                                                        0.0s
 => => writing image sha256:0fe9b6ae9dc3e41ded4d52543dfbd2faf9d34d964a8117ac58720d8c532eec7a   0.0s
 => => naming to docker.io/library/saludos:m02-03                                              0.0s

real    0m0.130s
user    0m0.065s
sys     0m0.036s
```

**Cómo se lee:** todo `CACHED`, 0,13 s y **el mismo `sha256`**: sin cambios, Docker devuelve la misma imagen.

### 4 — Cambiar una línea de código y reconstruir

Haces el cambio más pequeño posible en el código. En `app.py`, cambia `Hola` por `Buenas` en la
línea del saludo y guarda:

```bash
# Abre el código de la API
code app.py
```

```python
    return jsonify(mensaje=f"Buenas, {nombre}")
```

```bash
# Reconstruye tras cambiar una línea de app.py
time docker build -t saludos:m02-03 .
```

**Resultado esperado:**

```text
[+] Building 5.4s (9/9) FINISHED                                                     docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 412B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/4] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 624B                                                              0.0s
 => CACHED [2/4] WORKDIR /app                                                                  0.0s
 => [3/4] COPY . .                                                                             0.0s
 => [4/4] RUN pip install --no-cache-dir -r requirements.txt                                   5.0s
 => exporting to image                                                                         0.4s
 => => exporting layers                                                                        0.3s
 => => writing image sha256:d775927d610602e510e1119807c41f0c0bb15ca5c0acdafcc4e7c2d56e9b85ca   0.0s
 => => naming to docker.io/library/saludos:m02-03                                              0.0s

real    0m5.453s
user    0m0.084s
sys     0m0.032s
```

**Cómo se lee:** ha cambiado `app.py`, así que `[3/4] COPY . .` ya no coincide con su caché. La capa
de `pip install` está debajo y **también** se rehace, aunque `requirements.txt` no ha cambiado: 5 s
reinstalando lo mismo por cambiar una palabra.

### 5 — Ver dónde está el peso

Miras qué capa pesa más con `docker history`.

```bash
# Muestra las capas más recientes de la imagen
docker history saludos:m02-03 | head -6
```

**Resultado esperado** (las fechas cambian):

```text
IMAGE          CREATED                  CREATED BY                                      SIZE      COMMENT
d775927d6106   Less than a second ago   CMD ["gunicorn" "--bind" "0.0.0.0:8000" "app…   0B        buildkit.dockerfile.v0
<missing>      Less than a second ago   EXPOSE [8000/tcp]                               0B        buildkit.dockerfile.v0
<missing>      Less than a second ago   RUN /bin/sh -c pip install --no-cache-dir -r…   81MB      buildkit.dockerfile.v0
<missing>      5 seconds ago            COPY . . # buildkit                             994B      buildkit.dockerfile.v0
<missing>      3 minutes ago            WORKDIR /app                                    0B        buildkit.dockerfile.v0
```

**Cómo se lee:** la capa de dependencias pesa 81 MB y la del código, 994 B. La capa barata está
encima de la cara: cada vez que cambia la barata, se tira la cara.

### 6 — Reordenar el Dockerfile

Ordenas las instrucciones de lo que menos cambia a lo que más: primero solo `requirements.txt`,
después la instalación y al final el código. Sustituye el contenido del `Dockerfile` por este y guarda:

```dockerfile
# API «saludos» con las instrucciones ordenadas de lo que menos cambia a lo que más
FROM python:3.12-slim

WORKDIR /app

# 1) Solo la lista de dependencias: cambia poco
COPY requirements.txt .

# 2) Instalar dependencias: la capa cara, reutilizada mientras requirements.txt no cambie
RUN pip install --no-cache-dir -r requirements.txt

# 3) El código: cambia en cada edición, por eso va al final
COPY . .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

Construye una vez con el orden nuevo. Esta vez sí instala, porque la capa de `pip install` tiene una
capa anterior distinta (`COPY requirements.txt .` en lugar de `COPY . .`):

```bash
# Primera construcción con el orden nuevo
time docker build -t saludos:m02-03 .
```

**Resultado esperado:**

```text
[+] Building 4.8s (10/10) FINISHED                                                   docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 516B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/5] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 613B                                                              0.0s
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => [3/5] COPY requirements.txt .                                                              0.0s
 => [4/5] RUN pip install --no-cache-dir -r requirements.txt                                   4.5s
 => [5/5] COPY . .                                                                             0.0s
 => exporting to image                                                                         0.4s
 => => exporting layers                                                                        0.3s
 => => writing image sha256:a595976d41c1805b4f98bcc663080a8d4d545960d4bfbc1d177ad8a6f9d0d40f   0.0s
 => => naming to docker.io/library/saludos:m02-03                                              0.0s

real    0m4.892s
user    0m0.067s
sys     0m0.046s
```

**Cómo se lee:** cinco pasos en lugar de cuatro. Este build cuesta lo mismo que el primero: es el
precio de entrada del orden nuevo, que se paga una sola vez.

### 7 — Cambiar código con el orden bueno

Repites el experimento del paso 4. En `app.py`, cambia `Buenas` por `Hola de nuevo`, guarda y reconstruye:

```python
    return jsonify(mensaje=f"Hola de nuevo, {nombre}")
```

```bash
# Reconstruye tras cambiar una línea de app.py, con el orden bueno
time docker build -t saludos:m02-03 .
```

**Resultado esperado:**

```text
[+] Building 0.1s (10/10) FINISHED                                                   docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 516B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 130B                                                              0.0s
 => [1/5] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 631B                                                              0.0s
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => CACHED [3/5] COPY requirements.txt .                                                       0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => [5/5] COPY . .                                                                             0.0s
 => exporting to image                                                                         0.0s
 => => exporting layers                                                                        0.0s
 => => writing image sha256:0d0eb3f6232e95ec3d0a258b10ffb1b3e7e5dbfec1f551a63c73f189f6385172   0.0s
 => => naming to docker.io/library/saludos:m02-03                                              0.0s

real    0m0.137s
user    0m0.067s
sys     0m0.029s
```

**Cómo se lee:**

| Cambio en `app.py` | Paso de `pip install` | Tiempo (`real`) |
|--------------------|-----------------------|-----------------|
| Orden malo (paso 4) | Se rehace | 5,45 s |
| Orden bueno (paso 7) | `CACHED` | 0,14 s |

El mismo cambio, unas cuarenta veces más rápido. Solo se rehace `[5/5] COPY . .`.

### 8 — Probar la imagen

Compruebas que la imagen construida con caché tiene el código nuevo.

```bash
# Arranca la API publicada en el 8023
docker run -d --name m02-03-api -p 8023:8000 saludos:m02-03
```

```bash
# Llama a la API
curl -s localhost:8023/saludo/Ana
```

**Resultado esperado:**

```text
{"mensaje":"Hola de nuevo, Ana"}
```

**Cómo se lee:** la caché no ha reutilizado código viejo: ha reutilizado solo las capas cuyas entradas no habían cambiado.

## Comprueba tu entendimiento

**Cambiar una dependencia sí invalida la instalación**
Añade al final de `requirements.txt` la línea `requests==2.32.3`, guarda y ejecuta `time docker build -t saludos:m02-03 .`.
→ `[3/5] COPY requirements.txt .` y `[4/5] RUN pip install …` se rehacen (unos 5 s) y `[2/5]` sale `CACHED`.
Es lo correcto: las dependencias han cambiado. Después, quita esa línea.

## Investiga

**¿Qué hace `pip` mientras el build está en `[4/5]`?** La salida normal resume cada paso en una línea.
Con `--progress=plain` ves la salida completa de cada `RUN`; con `--no-cache` obligas a rehacerlo todo:

```bash
# Reconstruye sin caché y con la salida completa de cada paso
docker build --no-cache --progress=plain -t saludos:m02-03 .
```

```text
#8 [4/5] RUN pip install --no-cache-dir -r requirements.txt
#8 1.414 Collecting flask==3.1.0 (from -r requirements.txt (line 1))
#8 1.474   Downloading flask-3.1.0-py3-none-any.whl.metadata (2.7 kB)
...
#8 1.874 Collecting Werkzeug>=3.1 (from flask==3.1.0->-r requirements.txt (line 1))
#8 1.894   Downloading werkzeug-3.1.9-py3-none-any.whl.metadata (4.1 kB)
...
#8 2.200 Downloading numpy-2.1.3-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl (16.0 MB)
#8 2.602    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 16.0/16.0 MB 40.3 MB/s eta 0:00:00
...
#8 2.747 Installing collected packages: packaging, numpy, MarkupSafe, itsdangerous, click, blinker, Werkzeug, Jinja2, gunicorn, flask
#8 5.137 Successfully installed Jinja2-3.1.6 MarkupSafe-3.0.4 Werkzeug-3.1.9 blinker-1.9.0 click-8.5.1 flask-3.1.0 gunicorn-23.0.0 itsdangerous-2.2.0 numpy-2.1.3 packaging-26.4
...
#8 DONE 5.3s
```

(Se omiten las líneas del resto de pasos y el detalle de las descargas.) Fíjate en dos cosas: numpy
son 16 MB de descarga y la mayor parte del tiempo es **instalar**, no descargar; y pip instala
`Werkzeug 3.1.9`, `click 8.5.1`… versiones que **no** están en `requirements.txt`. La caché de Docker
compara el texto del `RUN`, no lo que pip resolvería hoy: mientras la capa esté en caché, esas
versiones no cambian; con `--no-cache` o en otra máquina, podrían. Lo trabaja el lab
[05 — Elegir la imagen base](05-lab-imagen-base.md).

## Experimenta

Docker decide si reutiliza un `COPY` por el contenido de los ficheros. `touch` cambia la fecha de
modificación de un fichero sin cambiar su contenido.

**Antes de ejecutar, predice:** después de `touch app.py`, ¿se rehará `[5/5] COPY . .`?

```bash
# Cambia la fecha de app.py sin tocar su contenido
touch app.py
```

```bash
# Reconstruye
time docker build -t saludos:m02-03 .
```

```text
[+] Building 0.0s (10/10) FINISHED                                                   docker:default
...
 => [1/5] FROM docker.io/library/python:3.12-slim                                              0.0s
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => CACHED [3/5] COPY requirements.txt .                                                       0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => CACHED [5/5] COPY . .                                                                      0.0s
...
real    0m0.128s
```

**Qué ha pasado:** todo `CACHED`. Docker calcula una suma de comprobación del **contenido** de lo que
copia; la fecha no cuenta. Un `git checkout` que deja los ficheros iguales no invalida la caché; un
espacio añadido al final de una línea, sí.

## Reto

### 1 — Paquetes del sistema en su sitio

**La situación:** para comprobar la API desde dentro del contenedor necesitas `curl`, que
`python:3.12-slim` no trae. Un compañero añade la instalación justo después de `COPY . .`, «al final,
que es donde se añaden las cosas»:

```dockerfile
# Herramienta para comprobar la API desde dentro del contenedor
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
```

**Qué haces:** añade esa instrucción después de `COPY . .` en tu Dockerfile (el bueno, el del paso 6),
construye, cambia una línea de `app.py` y vuelve a construir con `time`. Después muévela al sitio que
creas correcto y repite la medida.

**Pistas:** ordena por frecuencia de cambio: ¿qué cambia menos, los paquetes del sistema, las
dependencias de Python o el código? `docker exec m02-03-api curl -s localhost:8000/saludo/Ana` comprueba que `curl` funciona dentro.

**Lo que buscas:** que un cambio en `app.py` solo rehaga `COPY . .`, con `curl` disponible en la imagen.

<details>
<summary>Ver solución</summary>

Con `apt-get` después de `COPY . .`, cada cambio en `app.py` lo repite:

```text
[+] Building 4.0s (11/11) FINISHED                                                   docker:default
...
 => CACHED [4/6] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => [5/6] COPY . .                                                                             0.0s
 => [6/6] RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /va  3.9s
...
real    0m4.098s
```

Los paquetes del sistema cambian todavía menos que las dependencias de Python: van justo después de `FROM`.

```dockerfile
# API «saludos»: paquetes del sistema, dependencias y código, de lo que menos cambia a lo que más
FROM python:3.12-slim

# 0) Paquetes del sistema: casi nunca cambian
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1) Solo la lista de dependencias: cambia poco
COPY requirements.txt .

# 2) Instalar dependencias: la capa cara, reutilizada mientras requirements.txt no cambie
RUN pip install --no-cache-dir -r requirements.txt

# 3) El código: cambia en cada edición, por eso va al final
COPY . .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

El primer build con el orden nuevo rehace todo (`apt-get` 3,8 s y `pip` 4,4 s); a partir de ahí, un
cambio en `app.py`:

```text
[+] Building 0.1s (11/11) FINISHED                                                   docker:default
...
 => [1/6] FROM docker.io/library/python:3.12-slim                                              0.0s
 => CACHED [2/6] RUN apt-get update && apt-get install -y --no-install-recommends curl && rm   0.0s
 => CACHED [3/6] WORKDIR /app                                                                  0.0s
 => CACHED [4/6] COPY requirements.txt .                                                       0.0s
 => CACHED [5/6] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => [6/6] COPY . .                                                                             0.0s
...
real    0m0.147s
```

```bash
# Comprueba curl desde dentro del contenedor (recréalo antes con la imagen nueva)
docker exec m02-03-api curl -s localhost:8000/saludo/Ana
```

```text
{"mensaje":"Hola, Ana"}
```

`apt-get update`, la instalación y el `rm` de las listas van en **un solo** `RUN`: si fueran tres,
la capa de `update` quedaría en caché y una instalación futura usaría listas de paquetes antiguas, y
las listas borradas en otra capa seguirían ocupando espacio en la imagen. El Dockerfile completo está
en `solucion/Dockerfile.reto`.

**La regla:** ordena las instrucciones de la que menos cambia a la que más (sistema → dependencias →
código); lo que se añade «al final» del Dockerfile se ejecuta en cada cambio de código.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `pip install` se ejecuta en cada build | Hay un `COPY` del código (o `COPY . .`) antes del `RUN pip install` | Copia solo `requirements.txt` antes de instalar y el resto después |
| Todo se rehace aunque solo cambias código | Un fichero que cambia siempre (logs, `__pycache__`, `.git`) entra en un `COPY` temprano | Exclúyelo con `.dockerignore` |
| Una dependencia nueva no aparece en la imagen | La añadiste en otro fichero o el build reutilizó una imagen anterior por un error de [etiqueta](../glosario/01-contenedores.md#etiqueta) | Comprueba `requirements.txt` y que el build termina con `naming to …saludos:m02-03` |
| Los paquetes del sistema están desfasados | `RUN apt-get update` en un `RUN` separado y en caché | `update` e `install` en el mismo `RUN` |
| Necesitas rehacer todo a propósito | La caché reutiliza capas de un `RUN` que descarga «lo último» | `docker build --no-cache` (bloque de abajo) |

```bash
# Reconstruye sin usar la caché
docker build --no-cache -t saludos:m02-03 .
```

### Cierre

Para dejar el Codespace limpio:

```bash
# Borra el contenedor y la imagen de este lab
docker rm -f m02-03-api
docker rmi saludos:m02-03
```

## Conclusiones

### Qué es la caché de capas

Al construir, Docker reutiliza la capa de una instrucción si ya la hizo antes con la misma
instrucción, la misma capa anterior y los mismos ficheros de entrada. En cuanto una instrucción
cambia, se rehacen ella y todas las de debajo. El orden del Dockerfile decide, por tanto, cuánto se
rehace en cada cambio.

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Lo que menos cambia, arriba | `FROM` → paquetes del sistema → `requirements.txt` → `pip install` → código |
| La capa cara solo depende de lo que la define | `RUN pip install` solo tiene encima `COPY requirements.txt .` |
| El código, al final | `COPY . .` como última capa de ficheros |
| [Contexto](../glosario/02-imagenes.md#contexto-de-construccion) sin ficheros que cambian solos | `.dockerignore` con `__pycache__/` |
| `update` e `install` juntos | Un único `RUN apt-get update && apt-get install …` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Código copiado antes de instalar | Paso 4: `[4/4] RUN pip install` sin `CACHED` tras cambiar una palabra | 5,45 s en lugar de 0,14 s en cada cambio |
| Instrucción añadida «al final» | Reto: `apt-get` en cada cambio de código | Builds lentos que nadie entiende |
| Dependencias indirectas sin fijar | Investiga: Werkzeug 3.1.9 sin estar en `requirements.txt` | La imagen depende de cuándo y dónde se construyó sin caché |

### Cómo se perfecciona

Con builds [multietapa](../glosario/02-imagenes.md#build-multietapa) que separan instalar dependencias de ejecutar (lab 04), fijando también las
dependencias indirectas (lab 05) y, en CI, reutilizando la caché entre ejecuciones del [pipeline](../glosario/06-publicacion-seguridad.md#pipeline)
(`--cache-from`, M06), donde cada build empieza sin la caché local.

### En una frase

> 🔑 La caché se rompe de arriba abajo: pon arriba lo caro y estable y abajo lo barato que cambia, y
> un cambio de código costará lo que cuesta copiar un fichero.
