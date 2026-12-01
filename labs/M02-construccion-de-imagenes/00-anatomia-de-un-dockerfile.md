# Anatomía de un Dockerfile

[← Página anterior](README.md) · [Siguiente página →](01-lab-primer-dockerfile.md)

Esta demostración construye la imagen más pequeña que todavía enseña algo: un [Dockerfile](../glosario/02-imagenes.md#dockerfile) de tres
instrucciones (`FROM`, `COPY`, `CMD`) que empaqueta un programa Python de una línea. Después la
desmonta con `docker history` y `docker image inspect` para ver que una imagen no es un bloque, sino
una **pila de [capas](../glosario/02-imagenes.md#capa)**: las de la [imagen base](../glosario/02-imagenes.md#imagen-base), que se heredan tal cual, y encima las que añade cada
instrucción del Dockerfile.

## Punto de partida

- Codespace del curso abierto, con una terminal (**Terminal → New Terminal**).
- Ejercicio: [`ejercicios/M02-00-anatomia-de-un-dockerfile/`](../../ejercicios/M02-00-anatomia-de-un-dockerfile/),
  con un `Dockerfile` y el programa `saludo.py`.
- No hace falta nada construido antes. Para repetir la demostración desde cero, basta con borrar su imagen:

```bash
# Borra la imagen de la demostración si ya existía
docker rmi anatomia:m02-00
```

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M02-00-anatomia-de-un-dockerfile
```

## Recorrido

### 1 — El Dockerfile y lo que empaqueta

**Qué vamos a ver:** el programa es una sola línea de Python. Lo interesante es el Dockerfile: cada
línea es una instrucción, y el orden importa porque se ejecutan de arriba abajo.

```python
# Programa mínimo para la demostración: imprime un saludo y termina.
print("Hola desde una imagen de tres instrucciones")
```

```dockerfile
# Imagen base: Python 3.12 sobre Debian reducido (trae sus propias capas)
FROM python:3.12-slim
# Añade una capa con un único fichero: el programa
COPY saludo.py /app/saludo.py
# No añade ficheros: solo deja escrito qué se ejecuta al arrancar
CMD ["python", "/app/saludo.py"]
```

**Cómo se lee:**

| Instrucción | Qué hace | ¿Añade ficheros a la imagen? |
|-------------|----------|------------------------------|
| `FROM python:3.12-slim` | Parte de una imagen ya hecha: un Debian reducido con Python instalado | Hereda todas las capas de la base |
| `COPY saludo.py /app/saludo.py` | Copia un fichero de la carpeta del proyecto a la imagen | Sí: una capa nueva con ese fichero |
| `CMD ["python", "/app/saludo.py"]` | Deja escrito el comando por defecto del contenedor | No: solo cambia la configuración |

### 2 — Construir la imagen

**Qué vamos a ver:** `docker build` lee el Dockerfile de la carpeta actual (`.`), ejecuta sus
instrucciones y guarda el resultado con el nombre y la [etiqueta](../glosario/01-contenedores.md#etiqueta) que da `-t`.

```bash
# Construye la imagen a partir del Dockerfile de esta carpeta y la llama anatomia:m02-00
docker build -t anatomia:m02-00 .
```

**Resultado esperado** (los tiempos y el `sha256` cambian en cada ejecución; si es la primera vez
que este Docker usa `python:3.12-slim`, aparecen además las líneas de descarga de sus capas):

```text
[+] Building 0.2s (7/7) FINISHED                                                     docker:default
 => [internal] load build definition from Dockerfile                                           0.0s
 => => transferring dockerfile: 319B                                                           0.0s
 => [internal] load metadata for docker.io/library/python:3.12-slim                            0.0s
 => [internal] load .dockerignore                                                              0.0s
 => => transferring context: 2B                                                                0.0s
 => [internal] load build context                                                              0.0s
 => => transferring context: 160B                                                              0.0s
 => CACHED [1/2] FROM docker.io/library/python:3.12-slim                                       0.0s
 => [2/2] COPY saludo.py /app/saludo.py                                                        0.1s
 => exporting to image                                                                         0.0s
 => => exporting layers                                                                        0.0s
 => => writing image sha256:864d53e66c18e6eb11f218fb28959f09a2e7cd918e0063c49df5496971fac73f   0.0s
 => => naming to docker.io/library/anatomia:m02-00                                             0.0s
```

**Cómo se lee:**

| Línea | Qué significa |
|-------|---------------|
| `load build definition from Dockerfile` | Docker lee el Dockerfile |
| `load build context` · `transferring context: 160B` | Envía al [motor](../glosario/01-contenedores.md#motor) los ficheros de la carpeta: aquí solo dos ficheros pequeños |
| `[1/2] FROM …` | Primer paso: la imagen base. `CACHED` indica que ya estaba en este Docker |
| `[2/2] COPY …` | Segundo paso: la única instrucción que produce ficheros nuevos |
| `writing image sha256:…` | El identificador de la imagen resultante |
| `naming to …anatomia:m02-00` | El nombre legible que apunta a ese identificador |

`CMD` no aparece como paso numerado: no ejecuta nada al construir, solo deja escrita una configuración.

### 3 — Arrancar un contenedor de la imagen

**Qué vamos a ver:** sin argumentos, el contenedor ejecuta lo que dice `CMD`.

```bash
# Crea un contenedor de la imagen, ejecuta su comando por defecto y lo borra al terminar
docker run --rm anatomia:m02-00
```

**Resultado esperado:**

```text
Hola desde una imagen de tres instrucciones
```

**Cómo se lee:** el contenedor ha arrancado `python /app/saludo.py`, el programa ha impreso su línea y
ha terminado; al terminar el [proceso principal](../glosario/02-imagenes.md#cmd-entrypoint), termina el contenedor.

### 4 — La historia de la imagen, capa a capa

**Qué vamos a ver:** `docker history` lista, de la más reciente a la más antigua, cada instrucción que
ha dado forma a la imagen, con lo que ocupa.

```bash
# Muestra las instrucciones que han construido la imagen, de arriba (última) abajo (primera)
docker history anatomia:m02-00
```

**Resultado esperado** (las fechas y los tamaños de la base dependen de la versión publicada de `python:3.12-slim`):

```text
IMAGE          CREATED          CREATED BY                                      SIZE      COMMENT
864d53e66c18   17 seconds ago   CMD ["python" "/app/saludo.py"]                 0B        buildkit.dockerfile.v0
<missing>      17 seconds ago   COPY saludo.py /app/saludo.py # buildkit        124B      buildkit.dockerfile.v0
<missing>      6 days ago       CMD ["python3"]                                 0B        buildkit.dockerfile.v0
<missing>      6 days ago       RUN /bin/sh -c set -eux;  for src in idle3 p…   36B       buildkit.dockerfile.v0
<missing>      6 days ago       RUN /bin/sh -c set -eux;   savedAptMark="$(a…   36.8MB    buildkit.dockerfile.v0
<missing>      6 days ago       ENV PYTHON_SHA256=b5796915dc45ff745cfb4e990a…   0B        buildkit.dockerfile.v0
<missing>      6 days ago       ENV PYTHON_VERSION=3.12.16                      0B        buildkit.dockerfile.v0
<missing>      6 days ago       ENV GPG_KEY=7169605F62C751356D054A26A821E680…   0B        buildkit.dockerfile.v0
<missing>      6 days ago       RUN /bin/sh -c set -eux;  apt-get update;  a…   3.81MB    buildkit.dockerfile.v0
<missing>      6 days ago       ENV LANG=C.UTF-8                                0B        buildkit.dockerfile.v0
<missing>      6 days ago       ENV PATH=/usr/local/bin:/usr/local/sbin:/usr…   0B        buildkit.dockerfile.v0
<missing>      7 days ago       # debian.sh --arch 'amd64' out/ 'trixie' '@1…   78.8MB    debuerreotype 0.17
```

**Cómo se lee:**

- Las **dos primeras filas** son el Dockerfile de la demo: `CMD` (0 B) y `COPY` (124 B, el tamaño de `saludo.py`).
- **Todo lo de debajo** viene de `FROM python:3.12-slim`: es el Dockerfile de quien publicó la imagen
  base. Ahí se ve cómo se hizo: un Debian (`debuerreotype`, 78,8 MB), unos paquetes (`apt-get`), la
  compilación de Python 3.12.16 (36,8 MB) y su propio `CMD ["python3"]`, que el de la demo sustituye.
- Las filas de 0 B (`ENV`, `CMD`) cambian la configuración pero no añaden ficheros.
- `<missing>` no es un error: esas capas no tienen un identificador de imagen propio en este Docker,
  porque llegaron dentro de la imagen base.

### 5 — Las capas reales: lo que se guarda en disco

**Qué vamos a ver:** `docker image inspect` muestra la lista de capas de ficheros (`RootFS.Layers`), cada una
identificada por el `sha256` de su contenido. Para [inspeccionar](../glosario/05-diagnostico.md#docker-inspect) la imagen base, primero se registra
con su nombre en la lista local de imágenes (el build la usa, pero no siempre la deja con nombre):

```bash
# Descarga (o confirma) la imagen base con su nombre
docker pull python:3.12-slim
```

**Resultado esperado** (si el build ya había traído sus capas, en lugar de `Image is up to date`
aparecen líneas `Already exists` por cada capa y `Downloaded newer image`):

```text
3.12-slim: Pulling from library/python
Digest: sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
Status: Image is up to date for python:3.12-slim
docker.io/library/python:3.12-slim
```

Ahora, las capas de la imagen base:

```bash
# Lista las capas de ficheros de la imagen base
docker image inspect --format '{{range .RootFS.Layers}}{{println .}}{{end}}' python:3.12-slim
```

**Resultado esperado** (los `sha256` cambian cuando se publica una versión nueva de la base):

```text
sha256:54ae9782e24f4abba5eebc5cc388f983b590abb011b69f20e0e592240bb7a698
sha256:dc8af65e94dc68431087c659ec8fe872bd0554ddbfd8c82fdab7ce035d778857
sha256:e1beed03d15a898c7106b87ab2c37ddd392bd1f69b08600b6c886b5b80bc1ae6
sha256:7283aa26293991a17d79b1cdb1da7786e3242b5caa67439cec6964ee545ff2b8
```

Y las de la imagen de la demo:

```bash
# Lista las capas de ficheros de la imagen construida
docker image inspect --format '{{range .RootFS.Layers}}{{println .}}{{end}}' anatomia:m02-00
```

**Resultado esperado:**

```text
sha256:54ae9782e24f4abba5eebc5cc388f983b590abb011b69f20e0e592240bb7a698
sha256:dc8af65e94dc68431087c659ec8fe872bd0554ddbfd8c82fdab7ce035d778857
sha256:e1beed03d15a898c7106b87ab2c37ddd392bd1f69b08600b6c886b5b80bc1ae6
sha256:7283aa26293991a17d79b1cdb1da7786e3242b5caa67439cec6964ee545ff2b8
sha256:0f6891eb0c22422576f97dfdbd61e9e35577ea19f02a7c734f3dfe7f9478aa2f
```

**Cómo se lee:** las cuatro primeras capas son **idénticas** (mismo `sha256`) a las de la base: no se
han copiado, se comparten. La imagen de la demo solo añade **una** capa, la quinta, con `saludo.py`.
De las doce filas de `docker history`, solo cinco producen ficheros; el resto son configuración.

| Lo que muestra | `docker history` | `docker image inspect` (`RootFS.Layers`) |
|----------------|------------------|------------------------------------------|
| Una fila por… | instrucción del Dockerfile | capa de ficheros |
| Incluye `ENV`, `CMD`… | Sí (con 0 B) | No |
| Sirve para | saber **cómo** se hizo la imagen y qué instrucción pesa | saber **qué capas** comparte con otras imágenes |

### 6 — La configuración: dónde vive `CMD`

**Qué vamos a ver:** si `CMD` no es una capa, se guarda en la [configuración de la imagen](../glosario/02-imagenes.md#configuracion-de-la-imagen).

```bash
# Muestra el comando por defecto guardado en la configuración de la imagen
docker image inspect --format '{{json .Config.Cmd}}' anatomia:m02-00
```

**Resultado esperado:**

```text
["python","/app/saludo.py"]
```

**Cómo se lee:** una imagen son dos cosas: la **pila de capas** (los ficheros) y un **documento de
configuración** (comando por defecto, [variables de entorno](../glosario/01-contenedores.md#variable-de-entorno), puertos documentados, usuario…). El
`CMD ["python3"]` de la base ha quedado sustituido por el del Dockerfile de la demo.

## Qué queda visto

Un Dockerfile es una receta que se ejecuta de arriba abajo. `FROM` hereda las capas de una imagen
base sin copiarlas; cada instrucción que produce ficheros (`COPY`, `RUN`) añade una capa encima, y las
demás (`CMD`, `ENV`, `EXPOSE`) solo cambian la configuración. `docker history` cuenta cómo se hizo la
imagen; `docker image inspect` muestra las capas y la configuración que la componen.

Queda abierta la pregunta que se resuelve en el laboratorio: **una API real no es un fichero suelto:
necesita una carpeta de trabajo, sus dependencias instaladas y un puerto por el que escuchar. ¿Qué
instrucciones hacen falta para eso y en qué orden hay que ponerlas?**

El laboratorio [01 — Contenerizar una API](01-lab-primer-dockerfile.md) lo practica; se puede hacer
sin haber seguido esta demostración.

```bash
# Borra la imagen de la demostración
docker rmi anatomia:m02-00
```
