# Lab — Contexto y .dockerignore

[← Página anterior](01-lab-primer-dockerfile.md) · [Siguiente página →](03-lab-capas-y-cache.md)

En este lab practicas el **[contexto de construcción](../glosario/02-imagenes.md#contexto-de-construccion)** con una API mínima en Python cuyo [Dockerfile](../glosario/02-imagenes.md#dockerfile)
copia la carpeta entera (`COPY . .`). En la carpeta hay también un `.env` con un token (falso) y una
carpeta `datos/` de 200 MB que generas tú. Ves cómo el build envía todo al [motor](../glosario/01-contenedores.md#motor), cómo el `.env`
acaba dentro de la imagen y lo arreglas con un `.dockerignore`.

### Objetivo

Comprender qué es el contexto de construcción y para qué sirve `.dockerignore`: cómo funciona, cómo
debe ser, cómo se detectan sus debilidades y cómo se mejora.

### Punto de partida

- Codespace del curso abierto, con una terminal (**Terminal → New Terminal**).
- Ejercicio: [`ejercicios/M02-02-contexto-y-dockerignore/`](../../ejercicios/M02-02-contexto-y-dockerignore/),
  con `app.py`, `requirements.txt`, un `Dockerfile` que hace `COPY . .`, un `.env` y un `.gitignore`.
  **No hay `.dockerignore`**: lo escribes tú. La versión terminada está en `solucion/`.
- Puerto del lab: `8022`.

Si repites el lab, borra primero lo que creó la vez anterior:

```bash
# Borra el contenedor, la imagen, el .dockerignore y los datos de este lab, si existen
docker rm -f m02-02-api
docker rmi saludos:m02-02
rm -rf /workspaces/docker-desarrolladores-101/ejercicios/M02-02-contexto-y-dockerignore/{.dockerignore,.env.produccion,datos}
```

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M02-02-contexto-y-dockerignore
```

### Qué está pasando

`docker build -t … .` no construye «en tu disco». El punto final (`.`) es el **contexto**: la carpeta
que el [cliente](../glosario/01-contenedores.md#cliente-docker) `docker` empaqueta y **envía al motor** de Docker antes de ejecutar ninguna
instrucción. `COPY` solo puede copiar lo que ha llegado en ese paquete, y `COPY . .` copia **todo** lo que llegó.

En una carpeta de proyecto real conviven cosas que no deben entrar en una imagen: el `.git` con toda
la historia, entornos virtuales, volcados de datos para pruebas y ficheros `.env` con credenciales de
desarrollo. Una imagen se publica en un [registro](../glosario/01-contenedores.md#registro) y la descarga cualquiera con acceso: lo que va dentro, se reparte.

| Pieza | En un proyecto real | En este lab |
|-------|---------------------|-------------|
| Credenciales locales | `.env` con claves de API o de base de datos | `.env` con `API_TOKEN=tok_falso_…` |
| Datos de trabajo | Volcados, exportaciones, modelos | `datos/volcado.bin` de 200 MB |
| Lista de exclusión del build | `.dockerignore` | El que vas a escribir |

> [!WARNING]
> `.gitignore` y `.dockerignore` son independientes. Que Git ignore una carpeta no impide que Docker
> la envíe y la copie. En este ejercicio, `datos/` está en `.gitignore` (no se sube a tu fork) y aun así entra en la imagen.

### 1 — Ver qué hay en la carpeta

Miras la carpeta como la verá Docker, incluidos los ficheros ocultos (los que empiezan por punto).

```bash
# Lista la carpeta del ejercicio, incluidos los ficheros ocultos
ls -la
```

**Resultado esperado** (las fechas y el usuario cambian):

```text
total 20
drwxrwxr-x 3 david david 160 Nov 30 22:20 .
drwxrwxr-x 5 david david 100 Nov 30 22:20 ..
-rw-rw-r-- 1 david david 124 Nov 30 22:20 .env
-rw-rw-r-- 1 david david  63 Nov 30 22:20 .gitignore
-rw-rw-r-- 1 david david 314 Nov 30 22:20 Dockerfile
-rw-rw-r-- 1 david david 380 Nov 30 22:20 app.py
-rw-rw-r-- 1 david david  30 Nov 30 22:20 requirements.txt
drwxrwxr-x 2 david david 160 Nov 30 22:20 solucion
```

Abre el `.env`:

```bash
# Muestra la configuración local de desarrollo
cat .env
```

**Resultado esperado:**

```text
# Configuración local de desarrollo. Token FALSO de ejemplo: no debe acabar en la imagen.
API_TOKEN=tok_falso_7f3a9c2e1b5d
```

Y el Dockerfile:

```bash
# Abre el Dockerfile del ejercicio
code Dockerfile
```

```dockerfile
# API «saludos»: copia TODA la carpeta del proyecto a la imagen
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo lo que llegue en el contexto de construcción
COPY . .

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

**Cómo se lee:** la API solo necesita `app.py` y `requirements.txt`, pero `COPY . .` copiará también
`.env`, `.gitignore`, el propio `Dockerfile` y la carpeta `solucion/`.

### 2 — Generar los datos de trabajo

Simulas el volcado de datos que suele acompañar a un proyecto en desarrollo: un fichero de 200 MB
con contenido aleatorio. Primero la carpeta:

```bash
# Crea la carpeta de datos
mkdir -p datos
```

```bash
# Genera un fichero de 200 MB de datos aleatorios
dd if=/dev/urandom of=datos/volcado.bin bs=1M count=200
```

**Resultado esperado** (la velocidad cambia):

```text
200+0 records in
200+0 records out
209715200 bytes (210 MB, 200 MiB) copied, 0.510341 s, 411 MB/s
```

```bash
# Mide cuánto ocupa la carpeta del proyecto
du -sh .
```

**Resultado esperado:**

```text
201M	.
```

**Cómo se lee:** la carpeta del proyecto pasa de unos pocos kB a 201 MB. El código sigue siendo el mismo.

### 3 — Construir sin .dockerignore

Construyes la imagen tal como está y miras qué se envía al motor.

```bash
# Construye la imagen enviando la carpeta entera como contexto
docker build -t saludos:m02-02 .
```

**Resultado esperado** (los tiempos y el `sha256` cambian; los pasos `[2/5]` a `[4/5]` pueden salir
sin `CACHED` si es la primera vez que construyes estas dependencias):

```text
[+] Building 1.3s (10/10) FINISHED                                                   docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 353B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 2B                                                                0.0s
 => [1/5] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.6s
 => => transferring context: 209.77MB                                                          0.6s
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => CACHED [3/5] COPY requirements.txt .                                                       0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => [5/5] COPY . .                                                                             0.2s
 => exporting to image                                                                         0.3s
 => => exporting layers                                                                        0.3s
 => => writing image sha256:481ccaa1e55f640686d4a2350d0a67bf41c9e54a23b79febce62102424cb16a0   0.0s
 => => naming to docker.io/library/saludos:m02-02                                              0.0s
```

**Cómo se lee:**

| Línea | Qué dice |
|-------|----------|
| `load .dockerignore` · `transferring context: 2B` | Docker busca un `.dockerignore`; no hay, así que no excluye nada |
| `load build context` · `transferring context: 209.77MB` | Se envían al motor **210 MB** para una API de 380 bytes |
| `[5/5] COPY . .` | Copia a la imagen todo lo que llegó |

En el Codespace el motor está en la misma máquina y el envío tarda menos de un segundo; con un motor
remoto (un builder en la nube, un servidor de CI) esos 210 MB viajan por la red en cada build.

### 4 — Ver lo que ha entrado en la imagen

Miras el tamaño de la imagen y lo que hay en `/app`.

```bash
# Muestra el tamaño de la imagen
docker image ls saludos:m02-02
```

**Resultado esperado:**

```text
REPOSITORY   TAG       IMAGE ID       CREATED                  SIZE
saludos      m02-02    481ccaa1e55f   Less than a second ago   344MB
```

```bash
# Lista la carpeta de la aplicación dentro de la imagen
docker run --rm saludos:m02-02 ls -la /app
```

**Resultado esperado:**

```text
total 36
drwxr-xr-x 1 root root 4096 Nov 30 21:20 .
drwxr-xr-x 1 root root 4096 Nov 30 21:20 ..
-rw-rw-r-- 1 root root  124 Nov 30 21:20 .env
-rw-rw-r-- 1 root root   63 Nov 30 21:20 .gitignore
-rw-rw-r-- 1 root root  314 Nov 30 21:20 Dockerfile
-rw-rw-r-- 1 root root  380 Nov 30 21:20 app.py
drwxrwxr-x 2 root root 4096 Nov 30 21:20 datos
-rw-rw-r-- 1 root root   30 Nov 30 21:20 requirements.txt
drwxrwxr-x 2 root root 4096 Nov 30 21:20 solucion
```

**Cómo se lee:** la imagen pesa 344 MB en lugar de 134 MB, y en `/app` está todo: los datos, la
solución del lab, el Dockerfile y el `.env`.

### 5 — Leer el secreto desde la imagen

Compruebas lo que podría hacer cualquiera que descargue la imagen: leer el token.

```bash
# Lee el .env desde un contenedor de la imagen
docker run --rm saludos:m02-02 cat /app/.env
```

**Resultado esperado:**

```text
# Configuración local de desarrollo. Token FALSO de ejemplo: no debe acabar en la imagen.
API_TOKEN=tok_falso_7f3a9c2e1b5d
```

**Cómo se lee:** el token forma parte de una [capa](../glosario/02-imagenes.md#capa) de la imagen. Si esta imagen se publicara, el
token estaría publicado: no hace falta ni arrancar la API para leerlo. Con un token real, lo único
seguro sería revocarlo.

### 6 — Escribir el .dockerignore

Escribes la lista de lo que **no** se envía al motor. Va en la raíz del contexto, junto al Dockerfile.

```bash
# Crea y abre el .dockerignore
code .dockerignore
```

Pega este contenido y guarda:

```text
# Lo que NO se envía al motor al construir (contexto de construcción)

# Secretos y configuración local
.env

# Datos de trabajo que la API no necesita
datos/

# Control de versiones y cachés
.git
.gitignore
__pycache__/

# Ficheros de construcción y la solución del lab
Dockerfile
.dockerignore
solucion/
```

**Cómo se lee:** una regla por línea, con la misma sintaxis de patrones que Go (`*`, `?`, `**`); las
líneas con `#` son comentarios. Excluir el `Dockerfile` y el `.dockerignore` no rompe nada: Docker
los lee aparte; solo evita que `COPY . .` los meta en la imagen.

### 7 — Construir con .dockerignore

Repites el build con la lista de exclusión en su sitio.

```bash
# Construye la imagen con el contexto filtrado
docker build -t saludos:m02-02 .
```

**Resultado esperado:**

```text
[+] Building 0.1s (10/10) FINISHED                                                   docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 353B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 354B                                                              0.0s
 => [1/5] FROM docker.io/library/python:3.12-slim                                              0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 63B                                                               0.0s
 => CACHED [2/5] WORKDIR /app                                                                  0.0s
 => CACHED [3/5] COPY requirements.txt .                                                       0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                            0.0s
 => [5/5] COPY . .                                                                             0.0s
 => exporting to image                                                                         0.0s
 => => exporting layers                                                                        0.0s
 => => writing image sha256:2ba65aeab1281c91d95e955d4aafbef397665786c6573068a7c2dd5f31eab620   0.0s
 => => naming to docker.io/library/saludos:m02-02                                              0.0s
```

**Cómo se lee:** ahora `load .dockerignore` transfiere 354 B (tu fichero) y el contexto baja de
209,77 MB a 63 B. El motor guarda lo que ya recibió en builds anteriores y solo pide lo que ha
cambiado: por eso la cifra es tan pequeña aunque `app.py` y `requirements.txt` sí formen parte del contexto.

### 8 — Comprobar la imagen

Miras otra vez el tamaño, el contenido y el `.env`.

```bash
# Muestra el tamaño de la imagen
docker image ls saludos:m02-02
```

**Resultado esperado:**

```text
REPOSITORY   TAG       IMAGE ID       CREATED                  SIZE
saludos      m02-02    2ba65aeab128   Less than a second ago   134MB
```

```bash
# Lista la carpeta de la aplicación dentro de la imagen
docker run --rm saludos:m02-02 ls -la /app
```

**Resultado esperado:**

```text
total 16
drwxr-xr-x 1 root root 4096 Nov 30 21:20 .
drwxr-xr-x 1 root root 4096 Nov 30 21:20 ..
-rw-rw-r-- 1 root root  380 Nov 30 21:20 app.py
-rw-rw-r-- 1 root root   30 Nov 30 21:20 requirements.txt
```

```bash
# Intenta leer el .env desde la imagen
docker run --rm saludos:m02-02 cat /app/.env
```

**Resultado esperado:**

```text
cat: /app/.env: No such file or directory
```

**Cómo se lee:** de 344 MB a 134 MB, y en `/app` solo lo que la API necesita. La API funciona igual:

```bash
# Arranca la API publicada en el 8022
docker run -d --name m02-02-api -p 8022:8000 saludos:m02-02
```

```bash
# Llama a la API
curl -s localhost:8022/saludo/Ana
```

**Resultado esperado:**

```text
{"mensaje":"Hola, Ana"}
```

## Comprueba tu entendimiento

**El contexto ya no lleva los datos**
Vuelve a ejecutar `docker build -t saludos:m02-02 .` y busca la línea `transferring context` de `load build context`.
→ Unos pocos bytes, no 209,77 MB, aunque `datos/volcado.bin` sigue en la carpeta (`du -sh .` sigue diciendo 201M).

**Git y Docker ignoran por separado**
Abre `.gitignore` con `code .gitignore`.
→ Solo contiene `datos/`. Sin el `.dockerignore`, esa carpeta entraba en la imagen (paso 4) aunque Git la ignorase.

## Experimenta

Un compañero crea un segundo fichero de configuración para probar contra otro entorno. Crea el
fichero `.env.produccion`:

```bash
# Crea y abre un segundo fichero de configuración
code .env.produccion
```

Pega este contenido y guarda:

```text
# Otro fichero de configuración local, también con un token FALSO
API_TOKEN=tok_falso_prod_92d1e4
```

**Antes de construir, predice:** tu `.dockerignore` tiene la regla `.env`. ¿Entrará `.env.produccion` en la imagen?

```bash
# Reconstruye la imagen
docker build -t saludos:m02-02 .
```

```bash
# Lista también los ficheros ocultos de /app
docker run --rm saludos:m02-02 ls -a /app
```

```text
.
..
.env.produccion
app.py
requirements.txt
```

**Qué ha pasado:** cada regla es un patrón **exacto**: `.env` solo excluye un fichero llamado `.env`.
Cambia la línea `.env` del `.dockerignore` por `.env*`, reconstruye y vuelve a listar:

```bash
# Reconstruye con la regla .env*
docker build -t saludos:m02-02 .
```

```bash
# Lista también los ficheros ocultos de /app
docker run --rm saludos:m02-02 ls -a /app
```

```text
.
..
app.py
requirements.txt
```

`.env*` cubre `.env`, `.env.produccion`, `.env.local`… Con [secretos](../glosario/03-datos-red-configuracion.md#secreto), la regla tiene que cubrir los nombres que **puedan** aparecer, no solo los que hay hoy.

## Reto

### 1 — Una lista de permitidos en lugar de una de prohibidos

**La situación:** tu `.dockerignore` enumera lo que no debe entrar. Mañana alguien deja en la carpeta
`notas-de-trabajo.txt` o un `clave.pem`, y como no está en la lista, `COPY . .` lo mete en la imagen.
Un compañero propone darle la vuelta: excluir **todo** y permitir solo lo que la imagen necesita.

**Qué haces:** reescribe el `.dockerignore` para que excluya todo y deje pasar solo `app.py` y
`requirements.txt`. Crea un fichero `notas-de-trabajo.txt` cualquiera, reconstruye y lista `/app`.

**Pistas:** `*` coincide con todo; una línea que empieza por `!` es una excepción a lo anterior. El orden de las líneas importa: gana la última que coincide.

**Lo que buscas:** que en `/app` solo estén `app.py` y `requirements.txt`, aunque en la carpeta
estén `.env`, `.env.produccion`, `datos/`, `solucion/` y el fichero nuevo, y sin tocar el Dockerfile.

<details>
<summary>Ver solución</summary>

El `.dockerignore`:

```text
# Se excluye todo...
*
# ...y se deja pasar solo lo que la imagen necesita
!app.py
!requirements.txt
```

```bash
# Reconstruye con la lista de permitidos
docker build -t saludos:m02-02 .
```

```bash
# Lista también los ficheros ocultos de /app
docker run --rm saludos:m02-02 ls -a /app
```

```text
.
..
app.py
requirements.txt
```

En el build, `load build context` transfiere `63B`: solo los dos ficheros permitidos. Cualquier
fichero nuevo queda fuera por defecto; si la aplicación necesita uno más (una carpeta `plantillas/`,
por ejemplo), hay que añadir su `!` y el build falla de forma visible hasta que se haga. La solución
del lab (`solucion/.dockerignore`) usa la lista de prohibidos del paso 6; las dos formas son válidas.

**La regla:** cuando la carpeta del proyecto cambia mucho o puede contener secretos, una lista de
permitidos falla de forma segura: lo que nadie ha pensado se queda fuera.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `transferring context` sigue siendo enorme | El fichero no se llama exactamente `.dockerignore` o no está en la raíz del contexto (junto al punto de `docker build .`) | `ls -a` en la carpeta del ejercicio; renómbralo o muévelo |
| `"/requirements.txt": not found` al calcular `COPY requirements.txt .` | El `.dockerignore` excluye un fichero que el Dockerfile copia | Quita esa regla o añade una excepción `!requirements.txt` |
| El `.env` sigue en la imagen tras añadir la regla | Estás mirando un contenedor o una imagen anterior | Reconstruye y usa `docker run --rm saludos:m02-02 …`, que crea un contenedor nuevo |
| `datos/` sigue en la carpeta aunque esté en `.dockerignore` | Es lo esperado: `.dockerignore` no borra nada, solo filtra lo que se envía | Para liberar espacio, bórrala (bloque de abajo) |

```bash
# Borra los datos generados en el lab
rm -rf datos
```

### Cierre

Para dejar el Codespace limpio:

```bash
# Borra el contenedor y la imagen de este lab
docker rm -f m02-02-api
docker rmi saludos:m02-02
```

```bash
# Borra los datos generados y la configuración de prueba
rm -rf datos .env.produccion
```

## Conclusiones

### Qué es el contexto de construcción

El conjunto de ficheros que el cliente `docker` envía al motor al ejecutar `docker build`: la carpeta
indicada (el `.`) menos lo que excluya `.dockerignore`. Las instrucciones `COPY` solo ven ese
conjunto. En este lab, el contexto pasó de 209,77 MB a dos ficheros.

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Un `.dockerignore` en la raíz del contexto | Junto al `Dockerfile` del ejercicio |
| Secretos excluidos con patrones amplios | `.env*` |
| Datos y artefactos fuera | `datos/`, `__pycache__/`, `.git` |
| `COPY . .` solo con un contexto filtrado; mejor aún, copiar lo concreto | `COPY requirements.txt .` antes, `COPY . .` con la lista |
| Comprobar lo que entra, no suponerlo | `docker run --rm … ls -la /app` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Sin `.dockerignore` | `transferring context: 209.77MB` | Builds lentos con motor remoto, imágenes de 344 MB |
| Secreto en el contexto | `cat /app/.env` devuelve el token | Credenciales publicadas con la imagen |
| Regla demasiado concreta | `.env.produccion` entra con la regla `.env` | Falsa sensación de protección |
| Confiar en `.gitignore` | `datos/` ignorada por Git pero dentro de la imagen | Lo que no subes a Git sí acaba en el registro |

### Cómo se perfecciona

Con una lista de permitidos (`*` + `!…`) en proyectos con mucho movimiento, copiando en el
Dockerfile rutas concretas en lugar de `COPY . .`, pasando las credenciales al contenedor al
arrancar y no al construir (M03), y escaneando las imágenes antes de publicarlas (M06).

### En una frase

> 🔑 Lo que está en la carpeta del build puede acabar en la imagen, y lo que está en la imagen lo
> tiene cualquiera que la descargue: el `.dockerignore` decide qué sale de tu máquina.
