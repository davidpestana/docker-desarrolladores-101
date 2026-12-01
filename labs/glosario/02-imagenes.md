# Glosario 2 — Construcción de imágenes

[← Hoja anterior](01-contenedores.md) · [Índice del glosario](README.md) · [Siguiente hoja →](03-datos-red-configuracion.md)

Conceptos para construir imágenes propias: el Dockerfile y sus instrucciones, el contexto, las capas
y la caché, los builds multietapa, la imagen base y cómo se identifica una imagen (etiqueta, ID y
digest). Se presentan en M02 y vuelven en M05 (pruebas en la imagen) y M06 (publicación y seguridad).

---

<a id="mapa"></a>
## 1. El mapa de familias

✔ = lo usas en el curso · ○ = hermano que no usamos, para que sepas que existe y cuándo se elige.

```text
Construir una imagen
├── Con un Dockerfile
│   ├── ✔ docker build (BuildKit) ............. M02 → M06
│   ├── ✔ Build multietapa ..................... M02-04, M05-01
│   └── ○ docker buildx bake (varios builds descritos en un fichero)
└── Sin Dockerfile
    ├── ○ Buildpacks (detectan el lenguaje y generan la imagen)
    ├── ○ Jib / ko (imágenes de Java / Go sin Docker)
    └── ○ Kaniko / Buildah (construir dentro de un contenedor o sin motor)

Imagen base (de más a menos contenido)
├── ✔ Completa: python:3.12 .................... M02-05
├── ✔ Slim: python:3.12-slim ................... M02-01 → M07
├── ✔ Alpine: python:3.12-alpine, golang:1.23-alpine ... M02-04, M02-05
├── ✔ Distroless: distroless/static-debian12:nonroot ... M02-04
└── ✔ scratch (vacía) .......................... M02-04 (mejora)

Identificar una imagen
├── ✔ Etiqueta (se mueve) ...................... M01, M02-06, M06
├── ✔ ID de imagen (en un Docker) .............. M02-06
└── ✔ Digest (en un registro y en cualquier copia) ... M02-05, M02-06, M06-01
```

<a id="comparacion-bases"></a>
### Comparación: qué imagen base elegir

| | ✔ Completa (`python:3.12`) | ✔ Slim (`python:3.12-slim`) | ✔ Alpine (`python:3.12-alpine`) | ✔ Distroless (`static-debian12`) |
|--|--|--|--|--|
| **Cómo funciona** | Debian completo con compiladores, `git`, `curl` | Debian reducido con `bash` y `apt-get` | Alpine Linux con musl y `apk` | Solo certificados, zona horaria y usuario `nonroot`; sin shell ni gestor de paquetes |
| **Cuándo se elige** | Compilar dependencias, en una etapa de build | Ejecutar la mayoría de aplicaciones Python | Imágenes mínimas, comprobando cada dependencia compilada | Binarios estáticos (Go) en la etapa final de un multietapa |
| **Qué cuesta** | Tamaño y paquetes que parchear | Poco: es la opción por defecto del curso | musl en lugar de glibc: dependencias compiladas que no instalan o se comportan distinto | No se puede entrar a depurar (`exec: "sh": executable file not found`) |
| **En el curso** | 1,12 GB para la API de M02-05 | 134 MB para la misma API | 63,5 MB para la misma API | Servicio Go de 327 MB → 9,57 MB en M02-04 |

<a id="comparacion-identidad"></a>
### Comparación: etiqueta, ID o digest

| | ✔ Etiqueta | ✔ ID de imagen | ✔ Digest |
|--|--|--|--|
| **Cómo funciona** | Nombre legible que apunta a una imagen | `sha256` de la configuración de la imagen en tu Docker | `sha256` del manifiesto en un registro |
| **Cuándo se elige** | Que las personas encuentren versiones | Saber qué imagen usa un contenedor en esta máquina | Fijar una base o desplegar exactamente lo probado |
| **Qué cuesta** | Se mueve: hoy apunta a una imagen y mañana a otra | Solo vale dentro de un Docker | Ilegible; hay que acompañarlo de la versión |
| **En el curso** | `latest` pasó de `cda7…` a `231a…` (M02-06) | `docker ps` enseña `cda7f27be798` en la columna `IMAGE` | `python@sha256:5b5fe805…` (M02-05), `saludos@sha256:538e…` (M06-01) |

---

## 2. Los conceptos

<a id="dockerfile"></a>
### Dockerfile

**Qué es:** el fichero de texto, versionado con el código, con las instrucciones que se ejecutan de
arriba abajo para construir una imagen. Unas actúan al construir y dejan capas (`FROM`, `COPY`,
`RUN`); otras solo escriben configuración para el arranque (`CMD`, `EXPOSE`, `ENV`, `USER`).

**En el curso:** el de M02-01, siete instrucciones (`FROM python:3.12-slim`, `WORKDIR /app`,
`COPY requirements.txt`, `RUN pip install --no-cache-dir`, `COPY app.py`, `EXPOSE 8000`, `CMD
["gunicorn", …]`) que dan una imagen de 134 MB.

**Dónde se rompe:** fichero con otro nombre o en otra carpeta: `failed to read dockerfile: open
Dockerfile: no such file or directory`; `RUN pip install` antes del `COPY requirements.txt`:
`Could not open requirements file` (M02-01).

**Lo usas en:** <!--usos:dockerfile-->[M01](../M01-fundamentos-contenedores/README.md) · [M02](../M02-construccion-de-imagenes/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [02-lab](../M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md) · [03-lab](../M02-construccion-de-imagenes/03-lab-capas-y-cache.md) · [04-lab](../M02-construccion-de-imagenes/04-lab-build-multietapa.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md) · [02-lab](../M03-persistencia-redes-configuracion/02-lab-bind-mount-para-desarrollar.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md) · [01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [capa](#capa), [CMD y ENTRYPOINT](#cmd-entrypoint), [contexto de construcción](#contexto-de-construccion)

<a id="capa"></a>
### Capa

**Qué es:** un conjunto de cambios de ficheros, de solo lectura, que añade una instrucción como `COPY`
o `RUN`. Una imagen es una pila de capas: las de la base, heredadas tal cual, y encima las tuyas.
Las comparten todos los contenedores e imágenes que las usan.

**En el curso:** `docker history` desmonta la imagen de tres instrucciones de M02-00 capa a capa; en
M02-04, la imagen distroless enseña arriba `ENTRYPOINT`, `EXPOSE` y `COPY /saludos /saludos` (7,46 MB).

**Dónde se rompe:** un fichero «borrado» en un `RUN` posterior sigue en la capa donde se creó: el
token de M06-05 se recupera de una capa de 30 B con `docker save` y `tar`.

**Lo usas en:** <!--usos:capa-->[M02](../M02-construccion-de-imagenes/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [02-lab](../M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md) · [03-lab](../M02-construccion-de-imagenes/03-lab-capas-y-cache.md) · [04-lab](../M02-construccion-de-imagenes/04-lab-build-multietapa.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md)<!--/usos-->

Relacionado: [caché de construcción](#cache-de-construccion), [capa escribible](01-contenedores.md#capa-escribible), [whiteout](06-publicacion-seguridad.md#whiteout)

<a id="configuracion-de-la-imagen"></a>
### Configuración de la imagen

**Qué es:** el documento que acompaña a las capas con lo que se usa al arrancar: `CMD`, `ENTRYPOINT`,
`ENV`, puertos de `EXPOSE`, `USER`, `WORKDIR` y etiquetas OCI. No ocupa capa de ficheros.

**En el curso:** se lee con `docker image inspect` (`.Config.Cmd`, `.Config.User`, `.Config.Labels`);
en M06-04, `.Config.User` pasa de vacío a `10001:10001`.

**Dónde se rompe:** lo que se escribe aquí viaja con la imagen: un `ENV` o un `ARG` con una
contraseña lo lee cualquiera con `docker history --no-trunc` (M06-05).

**Lo usas en:** <!--usos:configuracion-de-la-imagen-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md)<!--/usos-->

Relacionado: [etiqueta OCI](#etiqueta-oci), [`USER`](06-publicacion-seguridad.md#user)

<a id="contexto-de-construccion"></a>
### Contexto de construcción

**Qué es:** la carpeta que el cliente envía al motor en `docker build` (el `.` del final), menos lo
que excluya `.dockerignore`. Los `COPY` solo ven ese conjunto.

**En el curso:** en M02-02, `transferring context: 209.77MB` por una carpeta `datos/` de 200 MB y un
`.env` con un token; con `.dockerignore`, el contexto baja a dos ficheros y la imagen de 344 MB a 134 MB.

**Dónde se rompe:** `COPY . .` con un contexto sin filtrar mete secretos y basura en la imagen
(`cat /app/.env` devuelve el token).

**Lo usas en:** <!--usos:contexto-de-construccion-->[M02](../M02-construccion-de-imagenes/README.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [02-lab](../M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md) · [03-lab](../M02-construccion-de-imagenes/03-lab-capas-y-cache.md) · [04-lab](../M02-construccion-de-imagenes/04-lab-build-multietapa.md)<!--/usos-->

Relacionado: [.dockerignore](#dockerignore), [cliente Docker](01-contenedores.md#cliente-docker)

<a id="dockerignore"></a>
### `.dockerignore`

**Qué es:** la lista de patrones de ficheros que no se envían en el contexto de construcción. Va en
la raíz del contexto, junto al punto de `docker build .`. Admite excepciones con `!`.

**En el curso:** `.env*`, `datos/`, `__pycache__/` y `.git` en M02-02; `token.txt` en M06-05;
`compose*.yaml` en M04-03 para que el override no entre en la imagen.

**Dónde se rompe:** regla demasiado concreta (`.env` deja pasar `.env.produccion`); regla que excluye
algo que el Dockerfile copia (`"/requirements.txt": not found`); y confiar en `.gitignore`, que no
filtra nada del build.

**Lo usas en:** <!--usos:dockerignore-->[M02](../M02-construccion-de-imagenes/README.md)<!--/usos-->

Relacionado: [contexto de construcción](#contexto-de-construccion), [`.gitignore`](03-datos-red-configuracion.md#gitignore)

<a id="cache-de-construccion"></a>
### Caché de construcción

**Qué es:** la reutilización (`CACHED`) de la capa de una instrucción cuando son la misma instrucción,
sobre la misma capa anterior y con los mismos ficheros de entrada. En cuanto una cambia, se rehacen
ella y todas las de debajo.

**En el curso:** M02-03, una API con `numpy`: copiando el código antes de `pip install`, cambiar una
palabra rehace `[4/4] RUN pip install`; con el orden bueno, el mismo cambio cuesta 0,14 s.

**Cómo funciona por dentro:** la caché se rompe de arriba abajo. Con `COPY . .` antes de `RUN pip
install`, cambiar `app.py` invalida el `COPY` y arrastra la instalación: 5,45 s. Con
`COPY requirements.txt .` → `RUN pip install` → `COPY . .`, solo se rehace el último `COPY`: 0,14 s.

**Dónde se rompe:** `apt-get update` en un `RUN` separado queda en caché y desfasa los paquetes; un
secreto rotado no se usa si el paso sale `CACHED` (M06-05). Para rehacer todo, `--no-cache`.

**Lo usas en:** <!--usos:cache-de-construccion-->[01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [03-lab](../M02-construccion-de-imagenes/03-lab-capas-y-cache.md) · [04-lab](../M02-construccion-de-imagenes/04-lab-build-multietapa.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md)<!--/usos-->

Relacionado: [capa](#capa), [BuildKit](#buildkit)

<a id="forma-exec-shell"></a>
### Forma exec y forma shell

**Qué es:** las dos maneras de escribir `CMD`, `ENTRYPOINT` y `RUN`. Forma exec: `CMD ["prog", "arg"]`,
el programa se ejecuta directamente y es el PID 1. Forma shell: `CMD prog arg`, se envuelve en
`/bin/sh -c` y el PID 1 es `sh`.

**En el curso:** `CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]` en M02-01; en M05-04,
`senales:m05-04-shell` frente a `senales:m05-04-exec`.

**Dónde se rompe:** en forma shell, `sh` no reenvía SIGTERM: aviso `JSONArgsRecommended` al construir,
`/bin/sh -c` en `docker top` y `docker stop` de 10 s con `137` (M02-01, M05-04).

**Lo usas en:** <!--usos:forma-exec-shell-->[M02](../M02-construccion-de-imagenes/README.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md)<!--/usos-->

Relacionado: [CMD y ENTRYPOINT](#cmd-entrypoint), [PID 1](05-diagnostico.md#pid-1), [señal](05-diagnostico.md#senal)

<a id="cmd-entrypoint"></a>
### `CMD` y `ENTRYPOINT`

**Qué es:** las dos instrucciones que definen el proceso principal del contenedor. `ENTRYPOINT` es el
ejecutable fijo; `CMD` son los argumentos por defecto, o el comando entero si no hay `ENTRYPOINT`.
Lo que escribes tras el nombre de la imagen en `docker run` sustituye a `CMD`; para cambiar
`ENTRYPOINT` hace falta `--entrypoint`.

**En el curso:** `CMD ["gunicorn", …]` en la API de M02-01; `ENTRYPOINT ["/saludos"]` en la imagen
distroless de M02-04; `docker compose run --rm api pytest -q` sustituye el `CMD` en M05-01;
`docker run --rm --entrypoint htpasswd httpd:2.4-alpine …` en M06-01.

**Dónde se rompe:** escribirlos en forma shell (paradas de 10 s); y esperar que un comando en
`docker run` reemplace un `ENTRYPOINT`: solo se le añade como argumentos.

**Lo usas en:** <!--usos:cmd-entrypoint-->[M02](../M02-construccion-de-imagenes/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md)<!--/usos-->

Relacionado: [forma exec y forma shell](#forma-exec-shell), [configuración de la imagen](#configuracion-de-la-imagen)

<a id="build-multietapa"></a>
### Build multietapa

**Qué es:** un Dockerfile con varios `FROM`. Cada uno abre una etapa que empieza de cero; solo la
última es la imagen. `COPY --from=<etapa>` es la única puerta entre etapas, y `--target` construye
una etapa concreta.

**En el curso:** M02-04: `FROM golang:1.23-alpine AS compilacion` compila con `CGO_ENABLED=0` y
`COPY --from=compilacion /saludos /saludos` lleva el binario a distroless: 327 MB → 9,57 MB.
En M05-01, etapas `test` y `final` para que la imagen de entrega no lleve pytest.

**Dónde se rompe:** nombre de `--from` distinto del de `AS` (`pull access denied` para
`docker.io/library/compilado`); ruta del `COPY --from` distinta de la de `go build -o`; copiar un
secreto en una etapa intermedia (sigue en la caché, M06-05).

**Lo usas en:** <!--usos:build-multietapa-->[M02](../M02-construccion-de-imagenes/README.md) · [03-lab](../M02-construccion-de-imagenes/03-lab-capas-y-cache.md) · [04-lab](../M02-construccion-de-imagenes/04-lab-build-multietapa.md) · [01-lab](../M05-desarrollo-pruebas-diagnostico/01-lab-pruebas-en-contenedores.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md)<!--/usos-->

Relacionado: [distroless](#distroless), [imagen base](#imagen-base)

<a id="imagen-base"></a>
### Imagen base

**Qué es:** la imagen del `FROM`: sistema, intérprete y utilidades sobre los que se construye. Decide
la mayor parte del tamaño y de la superficie de la imagen, y casi todas sus vulnerabilidades.

**En el curso:** `python:3.12-slim` en casi todo el curso; M02-05 la recibe como parámetro
(`ARG BASE` + `--build-arg`) para comparar; M06-03 escanea una base de Debian 11 sin soporte.

**Dónde se rompe:** base completa para ejecutar (1,12 GB con `gcc` y `git`); base sin soporte (566
vulnerabilidades y `This OS version is no longer supported`, M06-03); base por etiqueta, que cambia
según el día.

**Lo usas en:** <!--usos:imagen-base-->[M02](../M02-construccion-de-imagenes/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [03-lab](../M02-construccion-de-imagenes/03-lab-capas-y-cache.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md) · [01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md)<!--/usos-->

Relacionado: [comparación de bases](#comparacion-bases), [digest](#digest), [superficie de ataque](06-publicacion-seguridad.md#superficie-de-ataque)

<a id="slim-alpine"></a>
### Slim y alpine

**Qué es:** variantes de las imágenes oficiales. `-slim`: Debian reducido (glibc, `bash`,
`apt-get`). `-alpine`: Alpine Linux, con musl en lugar de glibc y `apk` como gestor de paquetes.

**En el curso:** `python:3.12-slim` (134 MB para la API) y `python:3.12-alpine` (63,5 MB) en M02-05;
`nginx:1.27-alpine` en M01, `postgres:16-alpine` en M03, `golang:1.23-alpine` en M02-04.

**Dónde se rompe:** en alpine, una dependencia con partes compiladas sin paquete para musl intenta
compilar y falla porque no hay `gcc`; en slim faltan `curl` y `ping` para diagnosticar (M05-02).

**Lo usas en:** <!--usos:slim-alpine-->[M02](../M02-construccion-de-imagenes/README.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md)<!--/usos-->

Relacionado: [comparación de bases](#comparacion-bases), [distroless](#distroless)

<a id="distroless"></a>
### Distroless

**Qué es:** imágenes base sin shell ni gestor de paquetes, con lo mínimo para ejecutar: certificados,
zona horaria y un usuario `nonroot` (UID `65532`). Pensadas para la etapa final de un multietapa.

**En el curso:** `distroless/static-debian12:nonroot` en M02-04, para el binario estático de Go.

**Dónde se rompe:** no se puede entrar: `exec: "sh": executable file not found`. Se depura en la etapa
de compilación (`--target compilacion`) o con la variante `:debug`. Frente a `scratch`, que corre
como `root` y sin certificados.

**Lo usas en:** <!--usos:distroless-->[M02](../M02-construccion-de-imagenes/README.md) · [04-lab](../M02-construccion-de-imagenes/04-lab-build-multietapa.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md)<!--/usos-->

Relacionado: [build multietapa](#build-multietapa), [usuario no privilegiado](06-publicacion-seguridad.md#user)

<a id="id-de-imagen"></a>
### ID de imagen

**Qué es:** el `sha256` que identifica una imagen dentro de un Docker. No se mueve, pero solo tiene
sentido en esa máquina; el digest es el que vale entre registros.

**En el curso:** `cda7…` (1.0.0) y `231a…` (1.1.0) en M02-06; `docker ps` enseña `cda7f27be798` en la
columna `IMAGE` cuando la etiqueta del contenedor ya apunta a otra imagen.

**Dónde se rompe:** fiarse del nombre: `.Config.Image` dice `saludos-m02-06` en los dos contenedores,
pero el ID revela que corren versiones distintas.

**Lo usas en:** <!--usos:id-de-imagen-->[M02](../M02-construccion-de-imagenes/README.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md)<!--/usos-->

Relacionado: [comparación etiqueta, ID o digest](#comparacion-identidad), [digest](#digest)

<a id="digest"></a>
### Digest

**Qué es:** el hash SHA-256 del manifiesto de una imagen en un registro. Identifica un contenido
exacto e inmutable en cualquier máquina: si cambia un byte, cambia el digest. Se escribe
`nombre@sha256:…`.

**En el curso:** la base fijada `python:3.12.16-slim@sha256:5b5fe805…` en M02-05; `localhost:8061/saludos@sha256:538e…`
en M06-01, para desplegar exactamente lo que se probó.

**Cómo funciona por dentro:** el manifiesto lista el digest de la configuración y de cada capa; su
propio hash es el digest. Por eso una imagen construida en local no tiene digest de registro
(`--digests` muestra `<none>`) hasta que se sube.

**Dónde se rompe:** pedir el digest de una imagen local (`error calling index: reflect: slice index out
of range`); un digest que no corresponde a la etiqueta escrita al lado (M02-05, experimenta); reutilizar
una etiqueta: la `1.0.0` cambia de digest sin aviso (M06-01).

**Lo usas en:** <!--usos:digest-->[M02](../M02-construccion-de-imagenes/README.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md)<!--/usos-->

Relacionado: [manifiesto](06-publicacion-seguridad.md#manifiesto), [etiqueta](01-contenedores.md#etiqueta), [nombre completo](06-publicacion-seguridad.md#nombre-completo)

<a id="latest"></a>
### `latest`

**Qué es:** la etiqueta que Docker usa cuando no se escribe ninguna. No significa «la última versión»:
apunta a lo último que alguien etiquetó así.

**En el curso:** `hello-world` es `hello-world:latest`; en M02-06, `latest` se movió de la 1.0.0 a la
1.1.0 y dejó dos contenedores del mismo `docker run` en versiones distintas.

**Dónde se rompe:** desplegar con `latest`: no se sabe qué se ejecuta en cada sitio. Se despliega por
versión exacta (`saludos-m02-06:1.1.0`) o por digest.

**Lo usas en:** <!--usos:latest-->[M02](../M02-construccion-de-imagenes/README.md)<!--/usos-->

Relacionado: [etiqueta](01-contenedores.md#etiqueta), [etiqueta inmutable o móvil](06-publicacion-seguridad.md#etiqueta-inmutable)

<a id="etiqueta-oci"></a>
### Etiqueta OCI (*label*)

**Qué es:** un metadato estándar `org.opencontainers.image.*` guardado en la configuración de la
imagen: `revision` (commit), `source` (repositorio), `version`, `created`, `title`. Se pone con
`LABEL` o `docker build --label` y viaja dentro de la imagen.

**En el curso:** `org.opencontainers.image.version` con `--build-arg VERSION=…` en M02-06;
`revision` → `git log` en M06-01; generadas por `docker/metadata-action` en M06-02.

**Dónde se rompe:** confundirla con la etiqueta de imagen (`1.0.0`, `main`): se llaman igual en
español, pero una es un nombre en el registro y la otra un metadato dentro. Y la versión escrita en
varios sitios acaba mintiendo (reto de M02-06).

**Lo usas en:** <!--usos:etiqueta-oci-->[06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md)<!--/usos-->

Relacionado: [trazabilidad](06-publicacion-seguridad.md#trazabilidad), [configuración de la imagen](#configuracion-de-la-imagen)

<a id="buildkit"></a>
### BuildKit

**Qué es:** el motor de construcción de Docker. Es el que muestra los pasos `[n/m]`, los `CACHED` y
las etapas, construye en paralelo las etapas independientes y permite montajes durante un `RUN`
(`--mount=type=secret`, `type=ssh`, `type=cache`).

**En el curso:** la salida de cada `docker build` desde M02-00; los secretos de construcción de M06-05.

**Dónde se rompe:** leer su salida resumida sin ver qué se rehízo: `--progress=plain` la muestra
entera.

**Lo usas en:** <!--usos:buildkit-->[M06](../M06-publicacion-cicd-seguridad/README.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md)<!--/usos-->

Relacionado: [caché de construcción](#cache-de-construccion), [secreto de BuildKit](06-publicacion-seguridad.md#secreto-de-buildkit)
