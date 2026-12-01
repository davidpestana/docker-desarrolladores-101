# Lab — Preparar el entorno

[← Página anterior](00-contenedores-e-imagenes.md) · [Siguiente página →](02-ciclo-de-vida-de-un-contenedor.md)

En este lab practicas la separación entre el **[cliente](../glosario/01-contenedores.md#cliente-docker)** `docker` y el **[motor](../glosario/01-contenedores.md#motor)** que ejecuta los contenedores. El ejercicio es el mínimo posible: comprobar que tu Codespace tiene Docker, preguntar a cada parte qué versión tiene y ejecutar la [imagen](../glosario/01-contenedores.md#imagen) `hello-world`, que cuenta en su propia salida los pasos que han dado cliente, motor y [registro](../glosario/01-contenedores.md#registro) para mostrarla.

### Objetivo

Comprender qué son el cliente y el motor Docker: cómo se reparten el trabajo, cómo debe estar el entorno para que respondan los dos, cómo se detecta que falla uno de ellos y cómo se comprueba el entorno antes de empezar a trabajar.

### Punto de partida

- Un Codespace abierto sobre **tu fork** del curso. Si aún no lo tienes, sigue [«Antes de empezar» del README](../../README.md#antes-de-empezar): fork del repositorio y **Code → Codespaces → Create codespace on main**.
- Una terminal en el Codespace: menú **Terminal → New Terminal**.
- No hace falta ninguna carpeta de ejercicio: el lab solo usa la imagen pública `hello-world`.

Si repites el lab, elimina antes los contenedores que deja:

```bash
# Borra los contenedores de este lab, si existen (si no existen, avisa y no pasa nada)
docker rm -f m01-01-hola m01-01-hola-2
```

### Qué está pasando

En tu portátil, «tener Docker» suele significar haber instalado Docker Desktop. En el curso no instalas nada: el Codespace es una máquina Linux en la nube con Docker ya instalado por la configuración del repositorio (`.devcontainer/devcontainer.json`). Lo que sí tienes que saber es comprobar que funciona, y para eso hay que entender que Docker son dos programas:

| Pieza | Qué es | En este laboratorio |
|-------|--------|---------------------|
| **Cliente** | El comando `docker` que escribes en la terminal. No ejecuta contenedores: envía peticiones a una API | `docker version`, `docker run`… |
| **Motor** (daemon `dockerd`) | El servicio que descarga imágenes, crea contenedores y los arranca | Corre dentro del Codespace, en segundo plano |
| **Registro** | Servidor del que el motor descarga las imágenes | [Docker Hub](../glosario/06-publicacion-seguridad.md#docker-hub) (`docker.io`) |

Si el cliente funciona y el motor no, los comandos fallan de una manera muy concreta. Saber leer esa diferencia ahorra mucho tiempo cuando algo «no va».

### 1 — Situarte en la carpeta del curso

Todas las terminales del Codespace se abren en la raíz del repositorio. Asegúrate de estar ahí para que las rutas de los labs coincidan.

```bash
# Ve a la raíz del repositorio del curso
cd /workspaces/docker-desarrolladores-101
```

No devuelve nada: el indicador de la terminal pasa a mostrar `/workspaces/docker-desarrolladores-101`.

### 2 — Preguntar al cliente y al motor qué versión tienen

La primera comprobación de cualquier entorno Docker es pedir la versión. El cliente responde por sí mismo y después pregunta al motor por la API.

```bash
# Muestra la versión del cliente y la del motor
docker version
```

**Resultado esperado** (las versiones y fechas pueden ser otras en tu Codespace; lo que importa es que aparecen las dos secciones):

```text
Client: Docker Engine - Community
 Version:           28.5.1
 API version:       1.51
 Go version:        go1.24.8
 Git commit:        e180ab8
 Built:             Wed Oct  8 12:17:26 2025
 OS/Arch:           linux/amd64
 Context:           default

Server: Docker Engine - Community
 Engine:
  Version:          28.5.1
  API version:      1.51 (minimum version 1.24)
  Go version:       go1.24.8
  Git commit:       f8215cc
  Built:            Wed Oct  8 12:17:26 2025
  OS/Arch:          linux/amd64
  Experimental:     false
 containerd:
  Version:          v1.7.28
  GitCommit:        b98a3aace656320842a23f4a392a33f46af97866
 runc:
  Version:          1.3.0
  GitCommit:        v1.3.0-0-g4ca628d1
 docker-init:
  Version:          0.19.0
  GitCommit:        de40ad0
```

**Cómo se lee:**

| Parte | Qué dice |
|-------|----------|
| `Client` | El programa `docker` que acabas de ejecutar, con la versión de API que habla (`1.51`) |
| `Server` → `Engine` | El motor `dockerd` que le ha respondido, y la API mínima que acepta (`1.24`): un cliente más antiguo también le serviría |
| `containerd`, `runc` | Las piezas a las que el motor delega: `containerd` gestiona los contenedores y `runc` es quien pide al kernel los [namespaces](../glosario/01-contenedores.md#namespaces) y [cgroups](../glosario/01-contenedores.md#cgroups) |
| `Context: default` | A qué motor apunta el cliente; `default` es el motor local |

Si aparece la sección `Server`, cliente y motor se hablan: el entorno funciona.

### 3 — Ver el estado del motor

`docker info` pregunta al motor por su configuración y por lo que tiene guardado. La salida es larga; aquí interesan unas pocas líneas.

```bash
# Muestra la configuración y el inventario del motor
docker info
```

**Resultado esperado** (extracto; los números de contenedores e imágenes, la memoria, las CPU y el sistema operativo dependen de la máquina; se han omitido líneas de plugins, seguridad y registros):

```text
Client: Docker Engine - Community
 Version:    28.5.1
 Context:    default
 Debug Mode: false
 Plugins:
  buildx: Docker Buildx (Docker Inc.)
    Version:  v0.29.1
    Path:     /usr/libexec/docker/cli-plugins/docker-buildx
  compose: Docker Compose (Docker Inc.)
    Version:  v2.40.0
    Path:     /usr/libexec/docker/cli-plugins/docker-compose

Server:
 Containers: 3
  Running: 2
  Paused: 0
  Stopped: 1
 Images: 38
 Server Version: 28.5.1
 Storage Driver: overlay2
...
 Cgroup Driver: systemd
 Cgroup Version: 2
...
 Kernel Version: 7.0.0-43-generic
 Operating System: Ubuntu 26.04.1 LTS
 OSType: linux
 Architecture: x86_64
 CPUs: 8
 Total Memory: 31.12GiB
...
 Docker Root Dir: /var/lib/docker
...
```

**Cómo se lee:**

| Línea | Qué te dice |
|-------|-------------|
| `Plugins: buildx, compose` | El cliente trae Buildx (construcción de imágenes, M02) y [Compose](../glosario/04-compose.md#docker-compose) (M04) |
| `Containers` / `Images` | El inventario del motor: cuántos contenedores existen (en marcha y parados) y cuántas imágenes tiene guardadas |
| `Storage Driver: overlay2` | Cómo se apilan las capas de las imágenes y la [capa escribible](../glosario/01-contenedores.md#capa-escribible) de cada [contenedor](../glosario/01-contenedores.md#contenedor) |
| `Cgroup Version: 2` | El mecanismo del kernel que limita CPU y memoria de los contenedores |
| `Kernel Version` | El kernel del anfitrión, que comparten todos los contenedores |
| `Docker Root Dir` | Dónde guarda el motor imágenes, contenedores y [volúmenes](../glosario/03-datos-red-configuracion.md#volumen) |

### 4 — Mirar qué imágenes tienes

Antes de ejecutar nada, comprueba si el motor ya tiene la imagen `hello-world`.

```bash
# Lista las imágenes locales llamadas hello-world
docker images hello-world
```

**Resultado esperado** (en un Codespace recién creado):

```text
REPOSITORY   TAG       IMAGE ID   CREATED   SIZE
```

Solo la cabecera: la imagen no está en local.

### 5 — Ejecutar tu primer contenedor

Ahora ejecutas un contenedor de `hello-world`. Le das un nombre propio, `m01-01-hola`, para encontrarlo después entre otros contenedores.

```bash
# Crea y arranca un contenedor de la imagen hello-world
docker run --name m01-01-hola hello-world
```

**Resultado esperado** (el resumen `Digest` y el identificador de capa pueden cambiar si se publica una versión nueva de la imagen):

```text
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
4f55086f7dd0: Pulling fs layer
4f55086f7dd0: Verifying Checksum
4f55086f7dd0: Download complete
4f55086f7dd0: Pull complete
Digest: sha256:1e4c05b897a751332ce85c7e9449da2d93514ea2dea6dbb0e2753c9e949b2bfa
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.

To generate this message, Docker took the following steps:
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
    (amd64)
 3. The Docker daemon created a new container from that image which runs the
    executable that produces the output you are currently reading.
 4. The Docker daemon streamed that output to the Docker client, which sent it
    to your terminal.

To try something more ambitious, you can run an Ubuntu container with:
 $ docker run -it ubuntu bash

Share images, automate workflows, and more with a free Docker ID:
 https://hub.docker.com/

For more examples and ideas, visit:
 https://docs.docker.com/get-started/
```

**Cómo se lee:** las primeras líneas son del motor, antes de crear el contenedor; el resto lo escribe el programa del contenedor. Los cuatro pasos que cuenta son el recorrido de la página de teoría:

| Paso del mensaje | Quién actúa | Qué has visto |
|------------------|-------------|---------------|
| 1. *The Docker client contacted the Docker daemon* | Cliente → motor | Tu `docker run` convertido en peticiones a la API |
| 2. *The Docker daemon pulled the "hello-world" image* | Motor → registro | `Unable to find image… locally` y `Pulling from library/hello-world`: la descarga de una capa |
| 3. *created a new container from that image* | Motor | El contenedor `m01-01-hola`, que ejecuta el programa `/hello` de la imagen |
| 4. *streamed that output to the Docker client* | Motor → cliente | El texto que estás leyendo: lo escribe el contenedor y lo reenvía el motor |

### 6 — Ver la imagen descargada

La descarga del paso anterior ha dejado la imagen en el almacén local del motor.

```bash
# Vuelve a listar las imágenes hello-world
docker images hello-world
```

**Resultado esperado** (`CREATED` es la fecha de publicación de la imagen, no la de tu descarga):

```text
REPOSITORY    TAG       IMAGE ID       CREATED        SIZE
hello-world   latest    e2ac70e7319a   8 months ago   10.1kB
```

`latest` es la [etiqueta](../glosario/01-contenedores.md#etiqueta) que Docker ha supuesto porque no has escrito ninguna. La imagen ocupa 10 kB: un programa y nada más, sin sistema operativo dentro.

### 7 — Buscar el contenedor

El contenedor ha escrito su mensaje y ha terminado. Primero lo buscas entre los contenedores en marcha.

```bash
# Lista los contenedores en marcha cuyo nombre empieza por m01-01
docker ps --filter name=m01-01
```

**Resultado esperado:**

```text
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

No aparece: `docker ps` solo enseña los que están en marcha. Pide también los que han terminado:

```bash
# Lista todos los contenedores del lab, también los terminados
docker ps -a --filter name=m01-01
```

**Resultado esperado** (el ID y los tiempos cambian en cada ejecución):

```text
CONTAINER ID   IMAGE         COMMAND    CREATED                  STATUS                              PORTS     NAMES
b1df6e9cce1d   hello-world   "/hello"   Less than a second ago   Exited (0) Less than a second ago             m01-01-hola
```

**Cómo se lee:** el contenedor sigue existiendo aunque su proceso haya terminado. `Exited (0)` dice que el programa `/hello` acabó con código 0, es decir, bien. `COMMAND` es el programa que la imagen ejecuta al arrancar.

## Comprueba tu entendimiento

**Una imagen, dos contenedores**
Ejecuta otro contenedor de la misma imagen con otro nombre y lista los contenedores del lab.

```bash
# Segundo contenedor de la misma imagen
docker run --name m01-01-hola-2 hello-world
```

```bash
# Lista los contenedores del lab
docker ps -a --filter name=m01-01
```

→ Esta vez no aparecen las líneas `Unable to find image` ni `Pulling`: la imagen ya estaba en local. La lista tiene dos contenedores con IDs distintos y la misma imagen:

```text
CONTAINER ID   IMAGE         COMMAND    CREATED                  STATUS                              PORTS     NAMES
d2ef004e93a0   hello-world   "/hello"   Less than a second ago   Exited (0) Less than a second ago             m01-01-hola-2
b1df6e9cce1d   hello-world   "/hello"   Less than a second ago   Exited (0) Less than a second ago             m01-01-hola
```

El paso 2 del mensaje sigue diciendo *pulled the "hello-world" image*: es un texto fijo dentro del programa. La prueba de que no ha descargado nada es la ausencia de las líneas de descarga del motor.

## Investiga

**¿Qué pasa si el cliente no encuentra el motor?** El cliente busca al motor en un *[socket](../glosario/01-contenedores.md#socket-de-docker)* (un fichero especial por el que se habla la API, por defecto `/var/run/docker.sock`). La variable `DOCKER_HOST` le dice que lo busque en otro sitio. Apúntalo, solo para este comando, a un socket que no existe:

```bash
# Ejecuta docker version apuntando a un motor inexistente
DOCKER_HOST=unix:///tmp/no-existe.sock docker version
```

```text
Client: Docker Engine - Community
 Version:           28.5.1
 API version:       1.51
 Go version:        go1.24.8
 Git commit:        e180ab8
 Built:             Wed Oct  8 12:17:26 2025
 OS/Arch:           linux/amd64
 Context:           default
Cannot connect to the Docker daemon at unix:///tmp/no-existe.sock. Is the docker daemon running?
```

La sección `Client` sale entera, porque el cliente no necesita a nadie para decir su versión; la sección `Server` se sustituye por `Cannot connect to the Docker daemon`. Ese mensaje significa siempre lo mismo: **el cliente funciona y el motor no responde** (está parado, arrancando o en otra ruta). Cualquier otro comando (`docker ps`, `docker run`) fallará igual.

**¿Puedo sacar solo los datos que me interesan?** Casi todos los comandos de consulta aceptan `--format` con una plantilla. Con ella se extraen campos concretos de la misma información que has leído en crudo en el paso 2:

```bash
# Versión del cliente y del motor en una sola línea
docker version --format 'Cliente {{.Client.Version}} (API {{.Client.APIVersion}}) -> Servidor {{.Server.Version}} (API {{.Server.APIVersion}})'
```

```text
Cliente 28.5.1 (API 1.51) -> Servidor 28.5.1 (API 1.51)
```

## Experimenta

Un contenedor terminado no está borrado. **Antes de ejecutar**, predice: si arrancas otra vez `m01-01-hola`, ¿se crea un contenedor nuevo?, ¿cambia su ID?, ¿vuelve a salir el mensaje?

```bash
# Vuelve a arrancar el contenedor terminado y muestra su salida en la terminal
docker start -a m01-01-hola
```

```bash
# Lista otra vez los contenedores del lab
docker ps -a --filter name=m01-01
```

```text
CONTAINER ID   IMAGE         COMMAND    CREATED                  STATUS                              PORTS     NAMES
d2ef004e93a0   hello-world   "/hello"   Less than a second ago   Exited (0) Less than a second ago             m01-01-hola-2
b1df6e9cce1d   hello-world   "/hello"   Less than a second ago   Exited (0) Less than a second ago             m01-01-hola
```

El mensaje vuelve a salir (`-a` conecta la salida del contenedor a tu terminal) y sigue habiendo dos contenedores, con los mismos IDs: `docker start` reutiliza el contenedor existente, `docker run` siempre crea uno nuevo.

## Reto

### 1 — Probar el entorno sin dejar basura

**La situación:** un compañero ha metido `docker run hello-world` en el script con el que el equipo comprueba sus entornos. Funciona, pero cada vez que alguien lo lanza queda un contenedor terminado más en su máquina, y al cabo de unas semanas `docker ps -a` tiene decenas de contenedores `hello-world` que nadie usa.

**Qué haces:** busca la opción de `docker run` que elimina el contenedor en cuanto termina, ejecuta `hello-world` con ella (sin `--name`) y comprueba que la lista de contenedores del lab no ha crecido.

**Pistas:** `docker run --help` lista las opciones; busca la que habla de *remove*. Para ver todos los contenedores de `hello-world`, sean del lab o no, filtra por imagen: `--filter ancestor=hello-world`.

**Lo que buscas:** el mensaje `Hello from Docker!` en la terminal y, después, los mismos dos contenedores de antes en `docker ps -a --filter name=m01-01`, ni uno más.

<details>
<summary>Ver solución</summary>

```bash
# Ejecuta hello-world y borra el contenedor al terminar
docker run --rm hello-world
```

```text

Hello from Docker!
This message shows that your installation appears to be working correctly.
...
```

(Se omite el resto del mensaje, igual que en el paso 5.)

```bash
# Comprueba que no ha quedado ningún contenedor nuevo
docker ps -a --filter name=m01-01
```

```text
CONTAINER ID   IMAGE         COMMAND    CREATED                  STATUS                              PORTS     NAMES
d2ef004e93a0   hello-world   "/hello"   Less than a second ago   Exited (0) Less than a second ago             m01-01-hola-2
b1df6e9cce1d   hello-world   "/hello"   Less than a second ago   Exited (0) Less than a second ago             m01-01-hola
```

Con `--rm` el contenedor existe mientras se ejecuta y el motor lo elimina en cuanto el proceso termina. Es lo adecuado para comandos de una sola vez (una comprobación, una migración, unas pruebas); no lo es para un servicio cuyo estado o [logs](../glosario/01-contenedores.md#logs) quieras consultar después de que se pare.

**La regla:** un contenedor terminado sigue ocupando sitio y apareciendo en `docker ps -a` hasta que alguien lo borra; los contenedores de usar y tirar se lanzan con `--rm`.

</details>

## Deja limpio el entorno

Deja limpio lo que ha creado este lab. La imagen puedes conservarla: ocupa 10 kB.

```bash
# Elimina los dos contenedores del lab
docker rm m01-01-hola m01-01-hola-2
```

```text
m01-01-hola
m01-01-hola-2
```

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?` | El motor del Codespace aún está arrancando (justo tras crearlo o reanudarlo) o se ha parado | Espera unos segundos y repite `docker version` (bloque de abajo); si sigue, recarga la ventana del navegador para reanudar el Codespace |
| `permission denied while trying to connect to the Docker daemon socket` | Tu usuario no tiene permiso sobre el socket; pasa si la terminal se abrió antes de terminar la preparación del Codespace | Cierra la terminal y abre otra con **Terminal → New Terminal** |
| `Conflict. The container name "/m01-01-hola" is already in use` | Ya existe un contenedor con ese nombre, de una vez anterior | Bórralo con el bloque de «Punto de partida» y repite |
| `docker ps` no enseña el contenedor | `docker ps` solo lista los que están en marcha y `hello-world` termina al instante | Usa `docker ps -a` |
| `toomanyrequests: You have reached your pull rate limit` | Docker Hub limita las descargas anónimas por IP | Espera y vuelve a intentarlo; las imágenes ya descargadas no cuentan |

```bash
# Comprueba que cliente y motor responden
docker version
```

## Conclusiones

### Qué son el cliente y el motor

Docker son dos programas: el **cliente** `docker`, que traduce tus comandos a llamadas a una API, y el **motor** `dockerd`, que descarga imágenes del registro, crea contenedores y los ejecuta. El mensaje de `hello-world` cuenta exactamente ese recorrido: cliente → motor → registro → contenedor → motor → cliente.

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Cliente y motor responden y hablan la misma API | `docker version` con `Client` y `Server`, API 1.51 |
| El motor descarga imágenes del registro | `Pulling from library/hello-world` la primera vez |
| Las imágenes se reutilizan | La segunda ejecución no descarga nada |
| Los contenedores se identifican | Nombres propios del lab (`m01-01-hola`) en lugar de nombres aleatorios |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| El motor no responde | `Cannot connect to the Docker daemon` con `DOCKER_HOST` apuntando a ningún sitio; la sección `Client` sí sale | Ningún comando que necesite el motor funciona |
| Contenedores terminados que se acumulan | Dos contenedores `Exited (0)` tras dos `docker run` | `docker ps -a` se llena y ocupan disco |
| Leer el texto del programa como si fuera del motor | El paso 2 dice *pulled* aunque no haya descarga | Conclusiones equivocadas: la prueba está en las líneas del motor |

### Cómo se perfecciona

Comprobando el entorno con `docker version` antes de culpar a la aplicación, dando nombre a los contenedores que quieres volver a encontrar, lanzando con `--rm` los que son de usar y tirar y extrayendo con `--format` solo los campos que un script necesita.

### En una frase

> 🔑 `docker` es solo el cliente: si `docker version` enseña la sección `Server`, el motor te escucha y el entorno está listo.
