# Lab — Registro y publicación

[← Página anterior](00-de-la-imagen-al-registro.md) · [Siguiente página →](02-lab-pipeline-de-imagen.md)

En este lab practicas el **[registro](../glosario/01-contenedores.md#registro) de imágenes**: levantas un [registro privado](../glosario/06-publicacion-seguridad.md#registro-privado) propio (`registry:2`)
con usuario y contraseña, publicas en él la imagen de una API mínima (`saludos`), la borras de tu
máquina, la descargas desde el registro y la rastreas hasta el commit de Git del que salió. El
ejercicio está en `ejercicios/M06-01-registro-y-publicacion/`.

### Objetivo

Comprender qué es un registro de imágenes: cómo funciona la publicación con autenticación, cómo debe
nombrarse y etiquetarse una imagen para que sea [trazable](../glosario/06-publicacion-seguridad.md#trazabilidad), cómo se detectan sus debilidades (una
[etiqueta](../glosario/01-contenedores.md#etiqueta) que cambia de contenido, credenciales en claro) y cómo se mejora.

### Punto de partida

- Codespace del curso abierto, con una terminal (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M06-01-registro-y-publicacion/`, con una API Flask (`app.py`), su
  `requirements.txt` y un `Dockerfile` que recibe la versión al construir.
- Puertos: el registro escucha en `8061` y la API descargada, en `8161`.
- Usuario y contraseña del registro (de ejemplo, solo para este lab): `alumno` / `curso-m06`.

Entra en la carpeta del ejercicio:

```bash
# Carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M06-01-registro-y-publicacion
```

Si repites el lab, borra antes lo que dejó la vez anterior (los errores «No such container» o «no
such volume» son normales si no existe):

```bash
# Contenedores, volumen y sesión de este lab
docker rm -f m06-registro m06-saludos
docker volume rm m06-registro-datos
docker logout localhost:8061
```

### Qué está pasando

Una imagen construida en tu máquina solo existe en tu máquina. Para que la use un compañero, un
servidor de pruebas o un clúster, hay que **publicarla** en un registro: un servidor HTTP que guarda
[capas](../glosario/02-imagenes.md#capa) y [manifiestos](../glosario/06-publicacion-seguridad.md#manifiesto) y los sirve a quien tenga permiso. [Docker Hub](../glosario/06-publicacion-seguridad.md#docker-hub) es el registro público por
defecto; en una empresa se usa un registro privado ([GitHub Container Registry](../glosario/06-publicacion-seguridad.md#ghcr), GitLab, Harbor, ECR,
ACR…) en el que hay que [iniciar sesión](../glosario/06-publicacion-seguridad.md#docker-login).

| En la realidad | En este laboratorio |
|----------------|---------------------|
| Registro privado de la empresa (`ghcr.io`, `harbor.empresa.com`) | `registry:2` en `localhost:8061`, con autenticación básica |
| Cuenta del desarrollador o token del [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) | Usuario `alumno` en un fichero `htpasswd` |
| `docker login` del desarrollador | `docker login localhost:8061` |
| Imagen versionada de un servicio | `localhost:8061/saludos:1.0.0` |
| Saber qué código lleva una imagen desplegada | [Etiqueta OCI](../glosario/02-imagenes.md#etiqueta-oci) `org.opencontainers.image.revision` con el commit |

El [nombre completo](../glosario/06-publicacion-seguridad.md#nombre-completo) de una imagen dice **dónde** está y **qué** es:
`localhost:8061/saludos:1.0.0` = registro `localhost:8061`, repositorio `saludos`, etiqueta `1.0.0`.
Sin registro delante, Docker entiende `docker.io` (Docker Hub). Docker Hub no se usa en el lab para
no necesitar cuentas, pero los comandos son los mismos cambiando el registro.

### 1 — Ver la imagen que vas a publicar

La API devuelve la versión con la que se construyó su imagen. Ábrela en el editor:

```bash
# Abre el Dockerfile del ejercicio
code Dockerfile
```

```dockerfile
# La versión se decide al construir: docker build --build-arg VERSION=1.0.0 …
ARG VERSION=dev
ENV VERSION=${VERSION}
```

`ARG` recibe un valor al construir y `ENV` lo deja dentro de la imagen para que `app.py` lo lea.
Así, la misma receta produce la `1.0.0`, la `1.1.0`, etc.

### 2 — Crear el fichero de usuarios del registro

El registro va a pedir usuario y contraseña. Los lee de un fichero `htpasswd`, con la contraseña
cifrada con bcrypt. No hace falta instalar nada: la herramienta `htpasswd` viene en la imagen de
Apache y la usas desde un contenedor de un solo uso.

Crea la carpeta `auth` (está en el `.gitignore` del ejercicio: no se sube a Git):

```bash
# Carpeta para el fichero de usuarios
mkdir -p auth
```

Genera el usuario `alumno` con la contraseña `curso-m06`:

```bash
# -B: bcrypt; -b: contraseña en la línea de comandos; -n: escribir el resultado por la salida estándar
docker run --rm --entrypoint htpasswd httpd:2.4-alpine -Bbn alumno curso-m06 > auth/htpasswd
```

Míralo:

```bash
# Usuario y contraseña cifrada
cat auth/htpasswd
```

**Resultado esperado** (el cifrado cambia en cada ejecución):

```text
alumno:$2y$05$vPlT96SGGwtZVMnAnHktweBxu/tj33c41U6.yQtzWLmKAHpC53.aO
```

**Cómo se lee:** `alumno` es el usuario; `$2y$05$…` es el hash bcrypt de la contraseña. El registro
no guarda la contraseña, solo puede comprobar si la que le envían coincide.

### 3 — Arrancar el registro con autenticación

Arrancas `registry:2` publicando su puerto `5000` en el `8061` de tu Codespace, con el fichero de
usuarios montado [en solo lectura](../glosario/03-datos-red-configuracion.md#solo-lectura) y las imágenes en un [volumen con nombre](../glosario/03-datos-red-configuracion.md#volumen):

```bash
# Registro privado: auth básica con htpasswd y datos en el volumen m06-registro-datos
docker run -d --name m06-registro -p 8061:5000 -v "$PWD/auth:/auth:ro" -v m06-registro-datos:/var/lib/registry \
  -e REGISTRY_AUTH=htpasswd -e REGISTRY_AUTH_HTPASSWD_REALM="Registro M06" -e REGISTRY_AUTH_HTPASSWD_PATH=/auth/htpasswd \
  registry:2
```

Comprueba que está en marcha:

```bash
# Estado y puertos del registro
docker ps --filter name=m06-registro --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
```

**Resultado esperado:**

```text
NAMES          IMAGE        STATUS         PORTS
m06-registro   registry:2   Up 2 seconds   0.0.0.0:8061->5000/tcp, [::]:8061->5000/tcp
```

### 4 — Comprobar que el registro pide credenciales

Un registro es una API HTTP. Su punto de entrada es `/v2/`. Llámalo sin credenciales:

```bash
# -i: muestra también las cabeceras de la respuesta
curl -s -i http://localhost:8061/v2/
```

**Resultado esperado** (la fecha cambia):

```text
HTTP/1.1 401 Unauthorized
Content-Type: application/json; charset=utf-8
Docker-Distribution-Api-Version: registry/2.0
Www-Authenticate: Basic realm="Registro M06"
X-Content-Type-Options: nosniff
Date: Mon, 30 Nov 2026 21:18:57 GMT
Content-Length: 87

{"errors":[{"code":"UNAUTHORIZED","message":"authentication required","detail":null}]}
```

Ahora con usuario y contraseña:

```bash
# -u usuario:contraseña: autenticación básica
curl -s -i -u alumno:curso-m06 http://localhost:8061/v2/
```

**Resultado esperado:**

```text
HTTP/1.1 200 OK
Content-Length: 2
Content-Type: application/json; charset=utf-8
Docker-Distribution-Api-Version: registry/2.0
X-Content-Type-Options: nosniff
Date: Mon, 30 Nov 2026 21:18:57 GMT

{}
```

**Cómo se lee:**

| Cabecera o código | Qué dice |
|-------------------|----------|
| `401 Unauthorized` | Sin credenciales no hay acceso, ni para leer ni para escribir |
| `Www-Authenticate: Basic realm="Registro M06"` | Qué tipo de autenticación espera; `docker login` lo lee para saber qué enviar |
| `Docker-Distribution-Api-Version: registry/2.0` | Habla la API de registros que entienden Docker y todos los clientes OCI |
| `200 OK` con `{}` | Credenciales aceptadas |

### 5 — Construir la imagen con versión y commit

Una imagen publicada tiene que poder rastrearse hasta el código del que salió. Para eso se le añaden
**etiquetas OCI** (metadatos dentro de la imagen) con la versión y el commit. Primero, mira qué
commit tiene tu fork:

```bash
# Commit actual del repositorio (40 caracteres)
git rev-parse HEAD
```

**Resultado esperado** (el tuyo será otro):

```text
f4a0dab684ad72a3e21c195d56bb2a906481b466
```

Construye la imagen con la versión `1.0.0` y esas etiquetas:

```bash
# --build-arg: valor del ARG VERSION; --label: metadatos OCI con la versión y el commit
docker build -t saludos:m06-01 --build-arg VERSION=1.0.0 \
  --label org.opencontainers.image.version=1.0.0 \
  --label org.opencontainers.image.revision=$(git rev-parse HEAD) .
```

**Resultado esperado** (final; antes aparece la descarga de dependencias y los ID cambian):

```text
...
#10 exporting to image
#10 exporting layers 0.0s done
#10 writing image sha256:257569cfa9a521fb40742f23880abab104e32cf92f40d339f9a9108dad970647 done
#10 naming to docker.io/library/saludos:m06-01 done
#10 DONE 0.0s
```

Fíjate en la última línea: el nombre corto `saludos:m06-01` es, completo, `docker.io/library/saludos:m06-01`.

### 6 — Darle el nombre del registro

`docker push` publica en el registro que diga el nombre de la imagen. Para publicar en el tuyo,
añades un segundo nombre que empiece por `localhost:8061/`:

```bash
# Nuevo nombre para la misma imagen: registro/repositorio:etiqueta
docker tag saludos:m06-01 localhost:8061/saludos:1.0.0
```

```bash
# Las imágenes del lab
docker images --filter reference="saludos:m06-01" --filter reference="localhost:8061/saludos"
```

**Resultado esperado:**

```text
REPOSITORY               TAG       IMAGE ID       CREATED                  SIZE
saludos                  m06-01    257569cfa9a5   Less than a second ago   134MB
localhost:8061/saludos   1.0.0     257569cfa9a5   Less than a second ago   134MB
```

**Cómo se lee:** el mismo `IMAGE ID` con dos nombres. `docker tag` no copia nada: añade una etiqueta
que apunta a la misma imagen.

### 7 — Intentar publicar sin sesión

```bash
# Publica la imagen en el registro que dice su nombre
docker push localhost:8061/saludos:1.0.0
```

**Resultado esperado:**

```text
The push refers to repository [localhost:8061/saludos]
8721fc56405a: Preparing
01227ea60268: Preparing
...
54ae9782e24f: Waiting
no basic auth credentials
```

**Cómo se lee:** Docker prepara las capas, el registro le pide autenticación y el cliente no tiene
credenciales guardadas para `localhost:8061`. Es lo mismo que verías en GHCR o en Harbor sin
`docker login`.

### 8 — Iniciar sesión

Inicia sesión pasando la contraseña por la entrada estándar (así no queda en el historial de
la terminal ni en la lista de procesos):

```bash
# --password-stdin: lee la contraseña de la tubería, no de un argumento
echo curso-m06 | docker login localhost:8061 -u alumno --password-stdin
```

**Resultado esperado:**

```text
WARNING! Your credentials are stored unencrypted in '/home/vscode/.docker/config.json'.
Configure a credential helper to remove this warning. See
https://docs.docker.com/go/credential-store/

Login Succeeded
```

El aviso dice dónde se guardan las credenciales. Mira ese fichero:

```bash
# Configuración del cliente Docker: credenciales por registro
cat ~/.docker/config.json
```

**Resultado esperado:**

```text
{
	"auths": {
		"localhost:8061": {
			"auth": "YWx1bW5vOmN1cnNvLW0wNg=="
		}
	}
}
```

Ese `auth` no está cifrado, solo codificado en Base64. Compruébalo:

```bash
# Decodifica el valor guardado
echo YWx1bW5vOmN1cnNvLW0wNg== | base64 -d
```

**Resultado esperado:**

```text
alumno:curso-m06
```

**Cómo se lee:** cualquiera que lea tu `~/.docker/config.json` tiene tu usuario y tu contraseña del
registro. En un puesto real se configura un *[credential helper](../glosario/06-publicacion-seguridad.md#credential-helper)* (el llavero del sistema) y en un
pipeline se usa un [token de corta duración](../glosario/06-publicacion-seguridad.md#github-token), nunca la contraseña personal.

### 9 — Publicar

Repite la publicación, ahora con sesión:

```bash
# Publica la imagen
docker push localhost:8061/saludos:1.0.0
```

**Resultado esperado** (los identificadores de capa y el [digest](../glosario/02-imagenes.md#digest) cambian):

```text
The push refers to repository [localhost:8061/saludos]
8721fc56405a: Preparing
...
90d01e3eed8a: Pushed
a9a7ce5adf3e: Pushed
8721fc56405a: Pushed
7283aa262939: Pushed
dc8af65e94dc: Pushed
01227ea60268: Pushed
e1beed03d15a: Pushed
54ae9782e24f: Pushed
1.0.0: digest: sha256:538ec612628dfcee27d5abd87e48560584911171fa581019ba85a80b0efebae5 size: 1990
```

**Cómo se lee:** cada línea `Pushed` es una capa que sube al registro. La última línea es el
**digest**: el hash SHA-256 del manifiesto de la imagen. La etiqueta `1.0.0` es un nombre que se puede
mover; el digest identifica **este** contenido exacto y no cambia nunca.

### 10 — Consultar el registro

El registro guarda un catálogo de repositorios y la lista de etiquetas de cada uno:

```bash
# Repositorios del registro
curl -s -u alumno:curso-m06 http://localhost:8061/v2/_catalog
```

**Resultado esperado:**

```text
{"repositories":["saludos"]}
```

```bash
# Etiquetas del repositorio saludos
curl -s -u alumno:curso-m06 http://localhost:8061/v2/saludos/tags/list
```

**Resultado esperado:**

```text
{"name":"saludos","tags":["1.0.0"]}
```

### 11 — Borrar la copia local y descargarla del registro

Para comprobar que la imagen publicada se basta sola, borras los dos nombres locales:

```bash
# Quita las dos etiquetas locales; con la última, se borra la imagen
docker rmi localhost:8061/saludos:1.0.0 saludos:m06-01
```

**Resultado esperado:**

```text
Untagged: localhost:8061/saludos:1.0.0
Untagged: localhost:8061/saludos@sha256:538ec612628dfcee27d5abd87e48560584911171fa581019ba85a80b0efebae5
Untagged: saludos:m06-01
Deleted: sha256:257569cfa9a521fb40742f23880abab104e32cf92f40d339f9a9108dad970647
```

Descárgala del registro:

```bash
# Descarga la imagen publicada
docker pull localhost:8061/saludos:1.0.0
```

**Resultado esperado:**

```text
1.0.0: Pulling from saludos
83a14706aa6d: Already exists
30cf67d7101c: Already exists
...
cacb9e5b922d: Already exists
Digest: sha256:538ec612628dfcee27d5abd87e48560584911171fa581019ba85a80b0efebae5
Status: Downloaded newer image for localhost:8061/saludos:1.0.0
localhost:8061/saludos:1.0.0
```

**Cómo se lee:** `Already exists` significa que tu Docker ya tenía esa capa (de `python:3.12-slim` y
de la caché de construcción), así que el registro solo envía el manifiesto. En otra máquina
verías `Pull complete` en cada capa. El `Digest` es el mismo que devolvió el `push`: es exactamente
la imagen que publicaste.

### 12 — Ejecutar la imagen descargada

```bash
# La API publicada, en el puerto 8161
docker run -d --name m06-saludos -p 8161:8000 localhost:8061/saludos:1.0.0
```

```bash
# Llama a la API
curl -s http://localhost:8161/
```

**Resultado esperado:**

```text
{"servicio":"saludos","version":"1.0.0"}
```

### 13 — Rastrear la imagen hasta su commit

Alguien te dice «en pruebas está la `1.0.0` y falla». ¿Qué código lleva? La respuesta está dentro de
la imagen. Mira sus etiquetas OCI:

```bash
# Metadatos de la imagen descargada
docker inspect --format '{{json .Config.Labels}}' localhost:8061/saludos:1.0.0
```

**Resultado esperado** (el commit será el tuyo):

```text
{"org.opencontainers.image.revision":"f4a0dab684ad72a3e21c195d56bb2a906481b466","org.opencontainers.image.version":"1.0.0"}
```

Con ese commit, Git te lleva al código exacto (cambia el hash por el tuyo):

```bash
# El commit del que salió la imagen
git log -1 --format="%h %an %s" f4a0dab684ad72a3e21c195d56bb2a906481b466
```

**Resultado esperado** (autor y mensaje serán los de tu commit):

```text
f4a0dab Alumno Ejercicios del curso
```

### 14 — Ver el digest de la imagen local

```bash
# Etiqueta y digest de cada imagen del repositorio
docker images --digests localhost:8061/saludos
```

**Resultado esperado:**

```text
REPOSITORY               TAG       DIGEST                                                                    IMAGE ID       CREATED          SIZE
localhost:8061/saludos   1.0.0     sha256:538ec612628dfcee27d5abd87e48560584911171fa581019ba85a80b0efebae5   257569cfa9a5   12 seconds ago   134MB
```

**Cómo se lee:** `IMAGE ID` es el identificador local (el hash de la [configuración de la imagen](../glosario/02-imagenes.md#configuracion-de-la-imagen));
`DIGEST` es el del manifiesto en el registro, y es el que se usa para fijar una imagen:
`localhost:8061/saludos@sha256:538e…` descarga siempre esto, se mueva o no la etiqueta.

## Comprueba tu entendimiento

**Sin sesión no hay descarga**
Cierra la sesión con `docker logout localhost:8061` y ejecuta `docker pull localhost:8061/saludos:1.0.0`.
→ `Error response from daemon: Head "http://localhost:8061/v2/saludos/manifests/1.0.0": no basic auth credentials`.
En `~/.docker/config.json` ha quedado `"auths": {}`. Vuelve a iniciar sesión con el bloque del paso 8.

**El nombre decide el destino**
Ejecuta `docker push saludos:m06-01` (si la borraste, vuelve a etiquetarla desde `localhost:8061/saludos:1.0.0`).
→ `The push refers to repository [docker.io/library/saludos]` y, tras preparar las capas,
`denied: requested access to the resource is denied`: sin registro en el nombre, Docker publica en
Docker Hub, donde no tienes sesión ni permiso sobre `library/`.

## Investiga

**¿Dónde guarda el registro lo publicado?** El registro es un contenedor con un volumen. Mira sus
etiquetas en disco:

```bash
# Las etiquetas del repositorio saludos, como directorios
docker exec m06-registro ls /var/lib/registry/docker/registry/v2/repositories/saludos/_manifests/tags
```

```text
1.0.0
```

```bash
# A qué digest apunta la etiqueta 1.0.0
docker exec m06-registro cat /var/lib/registry/docker/registry/v2/repositories/saludos/_manifests/tags/1.0.0/current/link
```

El resultado es el digest que te devolvió el `push` del paso 9 (este bloque y el siguiente salen de
otra ejecución, por eso el valor no coincide con el de arriba):

```text
sha256:c4608a0bdeb3642a5eb2556117f12b537a1d679e3b3fff63fa9126d3ac9e31bd
```

Una etiqueta es un fichero que contiene un digest. Moverla es reescribir ese fichero: lo comprobarás
en «Experimenta».

**¿Qué devuelve el registro al pedir una etiqueta?** La cabecera `Docker-Content-Digest` de la
respuesta es el digest al que apunta:

```bash
# Solo cabeceras (-I) del manifiesto de la etiqueta 1.0.0
curl -s -I -u alumno:curso-m06 -H 'Accept: application/vnd.docker.distribution.manifest.v2+json' http://localhost:8061/v2/saludos/manifests/1.0.0 | grep -i docker-content-digest
```

```text
Docker-Content-Digest: sha256:c4608a0bdeb3642a5eb2556117f12b537a1d679e3b3fff63fa9126d3ac9e31bd
```

## Experimenta

**¿Qué pasa si publicas otra vez la `1.0.0` con código distinto?** Antes de hacerlo, predice: ¿el
registro lo rechaza?, ¿cambia el digest?, ¿se pierde la imagen anterior?

Cambia la respuesta de la API en `app.py` (abre con `code app.py`) añadiendo un campo:

```python
    return jsonify(servicio="saludos", version=os.environ.get("VERSION", "dev"), mensaje="hola")
```

Construye directamente con el nombre del registro y la misma versión:

```bash
# -q: solo muestra el ID de la imagen resultante
docker build -q -t localhost:8061/saludos:1.0.0 --build-arg VERSION=1.0.0 .
```

```bash
# Publica otra vez la 1.0.0
docker push localhost:8061/saludos:1.0.0
```

**Resultado esperado** (extracto):

```text
90d01e3eed8a: Layer already exists
...
6985aef3f07f: Pushed
1.0.0: digest: sha256:f84b0da35599c439e18e0a8be8dc167626fc7f5ac98b74e733e0680b91bf90ff size: 1990
```

El registro lo acepta sin avisar: solo sube la capa nueva (la de `app.py`) y **mueve** la etiqueta
`1.0.0` a un digest distinto. Quien despliegue «la 1.0.0» mañana recibirá otro código. La imagen
anterior sigue en el registro y se alcanza por su digest. Para probarlo, sustituye el contenedor
del paso 12 por uno con el digest antiguo (el tuyo será otro: cópialo del paso 9):

```bash
# Quita el contenedor anterior de la API
docker rm -f m06-saludos
```

```bash
# Ejecuta la imagen por digest, no por etiqueta
docker run -d --name m06-saludos -p 8161:8000 localhost:8061/saludos@sha256:538ec612628dfcee27d5abd87e48560584911171fa581019ba85a80b0efebae5
```

```bash
# Llama a la API
curl -s http://localhost:8161/
```

```text
{"servicio":"saludos","version":"1.0.0"}
```

Sin `mensaje`: es la imagen original. Deja `app.py` como estaba (quita `, mensaje="hola"`).

## Reto

### 1 — Una versión, varios nombres, un solo contenido

**La situación:** vas a publicar la `1.1.0` de `saludos`. El equipo de operaciones quiere poder
desplegar «la última 1.1» sin cambiar su configuración en cada parche, y el de desarrollo quiere
saber de qué commit sale cada imagen sin abrirla. Un compañero propone publicar solo `latest`.

**Qué haces:**

1. Construye la imagen con el [Dockerfile](../glosario/02-imagenes.md#dockerfile) de `solucion/`, que ya lleva las etiquetas OCI (`version`,
   `revision`, `source`) dentro de la receta y recibe `VERSION` y `REVISION` como `--build-arg`.
2. Dale tres etiquetas: `1.1.0`, `1.1` y `sha-<commit corto>`.
3. Publícalas y comprueba en el registro que las tres apuntan al **mismo digest**.

**Pistas:** `docker build … solucion` usa esa carpeta como contexto; `git rev-parse --short HEAD`
da el commit corto; `docker push --all-tags localhost:8061/saludos` publica todas las etiquetas
locales del repositorio; el bloque de la cabecera `Docker-Content-Digest` de «Investiga» sirve para
cada etiqueta.

**Lo que buscas:** `tags/list` con `1.1.0`, `1.1` y `sha-…`, y el mismo `Docker-Content-Digest`
para las tres; `docker inspect` muestra la versión y el commit sin haberlos pasado con `--label`.

<details>
<summary>Ver solución</summary>

```bash
# Construye la 1.1.0 con la receta trazable de la solución
docker build -q -t localhost:8061/saludos:1.1.0 --build-arg VERSION=1.1.0 --build-arg REVISION=$(git rev-parse HEAD) solucion
```

```bash
# Dos nombres más para la misma imagen
docker tag localhost:8061/saludos:1.1.0 localhost:8061/saludos:1.1
docker tag localhost:8061/saludos:1.1.0 localhost:8061/saludos:sha-$(git rev-parse --short HEAD)
```

```bash
# Publica todas las etiquetas locales del repositorio
docker push --all-tags localhost:8061/saludos
```

```text
...
1.1: digest: sha256:52ff70a15997540ca61a57a84e53ede3641eb6defd23237511470e9f397300f8 size: 1990
...
1.1.0: digest: sha256:52ff70a15997540ca61a57a84e53ede3641eb6defd23237511470e9f397300f8 size: 1990
...
sha-f4a0dab: digest: sha256:52ff70a15997540ca61a57a84e53ede3641eb6defd23237511470e9f397300f8 size: 1990
```

```bash
# Etiquetas del repositorio
curl -s -u alumno:curso-m06 http://localhost:8061/v2/saludos/tags/list
```

```text
{"name":"saludos","tags":["sha-f4a0dab","1.1","1.1.0","1.0.0"]}
```

```bash
# Metadatos que lleva la imagen
docker inspect --format '{{json .Config.Labels}}' localhost:8061/saludos:1.1
```

```text
{"org.opencontainers.image.revision":"f4a0dab684ad72a3e21c195d56bb2a906481b466","org.opencontainers.image.source":"https://github.com/my-it-labs/docker-desarrolladores-101","org.opencontainers.image.title":"saludos","org.opencontainers.image.version":"1.1.0"}
```

Las tres etiquetas apuntan a `sha256:52ff…`: subir tres nombres no cuesta espacio, todas las capas
dicen `Layer already exists`. Cuando salga la `1.1.1`, `1.1` se moverá a ella (operaciones recibe el
parche) y `1.1.0` y `sha-…` seguirán apuntando a esta. Con solo `latest`, nadie sabría qué versión
ni qué commit tiene desplegado. `--all-tags` también ha vuelto a publicar la `1.0.0` local, que es la
de «Experimenta».

**La regla:** publica cada imagen con una [etiqueta inmutable](../glosario/06-publicacion-seguridad.md#etiqueta-inmutable) (versión completa y commit) y, si hace
falta, otras móviles (`1.1`, `main`) que apunten al mismo digest; despliega por versión o por digest,
nunca por `latest`.

</details>

### Cierre del lab

Para dejarlo limpio:

```bash
# Contenedores y volumen del registro
docker rm -f m06-registro m06-saludos
docker volume rm m06-registro-datos
```

```bash
# Imágenes del lab
docker rmi saludos:m06-01 localhost:8061/saludos:1.0.0 localhost:8061/saludos:1.1.0 localhost:8061/saludos:1.1 localhost:8061/saludos:sha-$(git rev-parse --short HEAD)
```

```bash
# Credenciales guardadas y fichero de usuarios
docker logout localhost:8061
rm -rf auth
```

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `no basic auth credentials` en `push` o `pull` | No has iniciado sesión en ese registro (o hiciste `logout`) | Inicia sesión: bloque de abajo |
| `login attempt to http://localhost:8061/v2/ failed with status: 401 Unauthorized` | Usuario o contraseña distintos de los del `htpasswd` | Regenera `auth/htpasswd` (paso 2) y reinicia el registro con `docker restart m06-registro` |
| `denied: requested access to the resource is denied` | La imagen no lleva el registro en el nombre y va a Docker Hub | Etiquétala como `localhost:8061/saludos:…` (paso 6) |
| `Bind for 0.0.0.0:8061 failed: port is already allocated` | Sigue vivo el registro de un intento anterior | Borra lo del lab con el bloque del «Punto de partida» |
| `curl: (7) Failed to connect to localhost port 8061` | El registro no ha arrancado o se ha parado | `docker logs m06-registro` muestra el motivo (p. ej. no encuentra `/auth/htpasswd`) |
| `http: server gave HTTP response to HTTPS client` | Usas un nombre distinto de `localhost` (una IP, un nombre de host) | Docker solo permite HTTP sin TLS con `localhost`; usa `localhost:8061` |

```bash
# Inicia sesión en el registro del lab
echo curso-m06 | docker login localhost:8061 -u alumno --password-stdin
```

## Conclusiones

### Qué es un registro de imágenes

Un servidor HTTP que guarda **capas** (ficheros comprimidos) y **manifiestos** (la lista de capas y
la configuración de una imagen) y que asocia **etiquetas** a manifiestos. `docker push` sube lo que
falta y crea o mueve la etiqueta; `docker pull` pide el manifiesto de una etiqueta o de un digest y
descarga las capas que no tienes.

```text
localhost:8061 / saludos : 1.1.0  ──►  sha256:52ff… (manifiesto)  ──►  8 capas
   registro     repositorio etiqueta        digest
localhost:8061 / saludos : 1.1    ──┘
localhost:8061 / saludos : sha-f4a0dab ─┘
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Acceso autenticado, también para leer | `401` sin credenciales, `200` con `-u alumno:…` |
| Credenciales fuera de la línea de comandos | `docker login --password-stdin` |
| Nombre completo con registro | `localhost:8061/saludos:1.0.0` |
| Etiqueta inmutable por versión y por commit | `1.1.0` y `sha-f4a0dab` |
| Trazabilidad dentro de la imagen | `org.opencontainers.image.revision` → `git log` |
| Despliegue reproducible | Por digest: `saludos@sha256:538e…` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Publicar sin sesión | `no basic auth credentials` | El pipeline falla al final, con la imagen ya construida |
| Credenciales en claro | `base64 -d` del `config.json` devuelve `alumno:curso-m06` | Quien lea el fichero suplanta al usuario |
| Reutilizar una etiqueta | La `1.0.0` cambia de digest sin aviso | Dos despliegues «de la misma versión» con código distinto |
| Nombre sin registro | `docker push saludos:m06-01` va a Docker Hub | Publicar donde no se quería (o un rechazo) |

### Cómo se perfecciona

Con un *credential helper* en los puestos y tokens de corta duración en los pipelines; con
etiquetas inmutables activadas en el registro (Harbor, ECR y GHCR lo permiten) para que nadie
pueda reescribir una versión; con las etiquetas OCI escritas en el Dockerfile o generadas por el
pipeline, no a mano; y desplegando por digest. El lab siguiente hace todo esto desde [GitHub Actions](../glosario/06-publicacion-seguridad.md#github-actions).

### En una frase

> 🔑 Un registro guarda contenidos por digest y les pone nombres que se pueden mover: publica con
> nombres que digan versión y commit, y despliega lo que el digest garantiza.
