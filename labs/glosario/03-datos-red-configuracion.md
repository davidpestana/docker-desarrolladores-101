# Glosario 3 — Datos, redes y configuración

[← Hoja anterior](02-imagenes.md) · [Índice del glosario](README.md) · [Siguiente hoja →](04-compose.md)

Lo que vive fuera del contenedor: los datos (volúmenes, bind mounts, tmpfs), el camino entre
contenedores (redes, DNS interno, puertos) y la configuración y las credenciales que la imagen
recibe al arrancar. Se presentan en M03 y se escriben en Compose desde M04.

---

<a id="mapa"></a>
## 1. El mapa de familias

✔ = lo usas en el curso · ○ = hermano que no usamos, para que sepas que existe y cuándo se elige.

```text
Dónde guardar un dato
├── ✔ Capa escribible (muere con docker rm) ........ M01-03
├── ✔ Volumen con nombre (lo gestiona Docker) ...... M03-01, M04, M06-04
├── ✔ Volumen anónimo (nombre aleatorio) ........... M03-01
├── ✔ Bind mount (tu carpeta o fichero) ............ M03-02, M03-04, M03-05, M04-03
├── ✔ tmpfs (memoria) .............................. M01-03, M05-01, M06-04
└── ○ Volumen con driver (NFS, almacenamiento en nube; datos compartidos entre máquinas)

Cómo se encuentran los contenedores
├── ✔ Red bridge por defecto (sin nombres) ......... M03-03
├── ✔ Red definida por el usuario (DNS interno) .... M03-03, M04 (red del proyecto)
├── ✔ Red interna (--internal, sin salida) ......... M03-03
├── ○ host (la red del anfitrión, sin aislamiento)
└── ○ overlay (una red entre varias máquinas, en Swarm)

Cómo llega la configuración
├── ✔ ENV en el Dockerfile (valor por defecto) ..... M03-04
├── ✔ -e / environment: ............................ M01-04, M03-04, M04
├── ✔ --env-file / env_file: ....................... M03-04
├── ✔ Fichero montado en solo lectura .............. M03-04
└── ✔ Fichero de secreto + *_FILE .................. M03-05
```

<a id="comparacion-almacenamiento"></a>
### Comparación: volumen, bind mount o tmpfs

| | ✔ Volumen con nombre | ✔ Bind mount | ✔ tmpfs |
|--|--|--|--|
| **Cómo funciona** | Docker guarda los datos en `/var/lib/docker/volumes/<nombre>/_data` y los monta en una ruta | Una carpeta o fichero del anfitrión montado tal cual | Memoria del anfitrión montada en una ruta |
| **Cuándo se elige** | Datos de la aplicación: bases de datos, ficheros subidos | Código en desarrollo, ficheros de configuración y secretos | Temporales o datos sensibles que no deben tocar el disco |
| **Qué cuesta** | Hay que borrarlo aparte (`docker volume rm`, `down -v`) | Depende de tu máquina; permisos y usuarios del anfitrión; tapa lo que la imagen tenía en esa ruta | No sobrevive ni a un `docker stop` |
| **En el curso** | `m03-volumenes-datos`: tres filas tras borrar y recrear PostgreSQL (M03-01) | `-v "$PWD":/app` y la API recarga al guardar (M03-02) | Datos de PostgreSQL de pruebas en M05-01; `/tmp` con `--read-only` en M06-04 |

<a id="comparacion-redes"></a>
### Comparación: en qué red poner un contenedor

| | ✔ `bridge` por defecto | ✔ Red definida por el usuario | ✔ Red interna | ○ `host` |
|--|--|--|--|--|
| **Cómo funciona** | Todo contenedor sin `--network` | `docker network create` + `--network` | `docker network create --internal` | El contenedor usa la red del anfitrión |
| **Cuándo se elige** | Contenedores sueltos que no hablan entre sí | Siempre que dos contenedores tengan que hablar | Servicios que no deben salir a internet (una base de datos) | Casos especiales de rendimiento o diagnóstico |
| **Qué cuesta** | Sin nombres: solo por IP | Crearla y conectar a cada uno | Ni salida ni entrada desde el anfitrión | Sin aislamiento de red; `-p` no aplica |
| **En el curso** | `Name or service not known` en M03-03 | `m03-redes`, API llega a `m03-redes-db:5432` | `m03-redes-interna` en M03-03 | — |

---

## 2. Los conceptos

<a id="volumen"></a>
### Volumen con nombre

**Qué es:** almacenamiento que gestiona Docker, con vida propia, que se monta en una ruta del
contenedor (`-v nombre:/ruta`). Lo que el proceso escribe ahí va al volumen, no a la capa escribible,
y sobrevive a `docker rm` hasta que alguien lo borra con `docker volume rm`.

**En el curso:** `m03-volumenes-datos` en `/var/lib/postgresql/data` (M03-01); el volumen `datos` del
proyecto Compose (`m04-01-primer-compose_datos`); `m06-usuario-datos` en M06-04.

**Dónde se rompe:** sin volumen, `relation "tareas" does not exist` tras recrear (M03-01); `docker
compose down -v` lo borra con los datos (M04-01); los scripts de `/docker-entrypoint-initdb.d/` no
vuelven a correr sobre un volumen con datos (`Skipping initialization`).

**Lo usas en:** <!--usos:volumen-->[01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-cic](../M01-fundamentos-contenedores/02-ciclo-de-vida-de-un-contenedor.md) · [03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md) · [M02](../M02-construccion-de-imagenes/README.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md) · [02-lab](../M03-persistencia-redes-configuracion/02-lab-bind-mount-para-desarrollar.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [M04](../M04-docker-compose/README.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md) · [01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [04-lab](../M04-docker-compose/04-lab-perfiles.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md) · [M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)<!--/usos-->

Relacionado: [comparación de almacenamiento](#comparacion-almacenamiento), [volumen anónimo](#volumen-anonimo), [mountpoint](#mountpoint)

<a id="volumen-anonimo"></a>
### Volumen anónimo

**Qué es:** un volumen con un nombre aleatorio de 64 caracteres que Docker crea para un `VOLUME` de la
imagen o un `-v /ruta` sin nombre. Se borra con `docker rm -v`; si no, se queda huérfano.

**En el curso:** el de PostgreSQL sin `-v` en M03-01: `docker volume ls --filter name=$VOL` lo
encuentra tras un `docker rm` sin `-v`.

**Dónde se rompe:** ocupan disco con datos que nadie va a usar y que nadie sabe de quién son.

**Lo usas en:** <!--usos:volumen-anonimo-->[00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md) · [02-lab](../M03-persistencia-redes-configuracion/02-lab-bind-mount-para-desarrollar.md)<!--/usos-->

Relacionado: [`VOLUME`](#instruccion-volume), [volumen con nombre](#volumen)

<a id="mountpoint"></a>
### Mountpoint

**Qué es:** la carpeta del anfitrión Docker donde un volumen guarda sus ficheros:
`/var/lib/docker/volumes/<nombre>/_data`. Lo dice `docker volume inspect`.

**En el curso:** `/var/lib/docker/volumes/m03-volumenes-datos/_data` en M03-01.

**Dónde se rompe:** copiar ficheros de ahí en caliente para hacer copias de una base de datos; para
eso está la herramienta del servicio (`pg_dump`).

**Lo usas en:** <!--usos:mountpoint-->[00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md)<!--/usos-->

Relacionado: [volumen con nombre](#volumen)

<a id="instruccion-volume"></a>
### `VOLUME` (instrucción)

**Qué es:** la instrucción del Dockerfile que declara una ruta de datos. Si al arrancar no se monta
nada en ella, Docker monta un volumen anónimo.

**En el curso:** la imagen de PostgreSQL declara `VOLUME /var/lib/postgresql/data`; por eso en M03-01
aparece un volumen anónimo aunque no hayas pedido ninguno.

**Dónde se rompe:** contenedores que se recrean sin volumen con nombre dejan un volumen anónimo cada
vez.

**Lo usas en:** [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md)

Relacionado: [volumen anónimo](#volumen-anonimo)

<a id="bind-mount"></a>
### Bind mount

**Qué es:** el montaje de una carpeta o fichero del anfitrión, tal cual, en una ruta del contenedor
(`-v "$PWD":/app`, con ruta en lugar de nombre). Tapa lo que la imagen tenía en esa ruta.

**En el curso:** el código de la API en `/app` con `flask --debug` en M03-02 y en el
`compose.override.yaml` de M04-03; `ajustes.json` en `/config` (M03-04) y el fichero de contraseña en
`/run/secrets/` (M03-05).

**Dónde se rompe:** el montaje tapa lo instalado en la imagen (`exec: "flask": executable file not
found` con el entorno virtual en `/app/.venv`); ruta del anfitrión inexistente: `-v` crea una carpeta
de `root` (`IsADirectoryError`, M03-04); el contenedor root escribe ficheros que tu usuario no puede
editar (M03-02, M06-04).

**Lo usas en:** <!--usos:bind-mount-->[M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [02-lab](../M03-persistencia-redes-configuracion/02-lab-bind-mount-para-desarrollar.md) · [M04](../M04-docker-compose/README.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md)<!--/usos-->

Relacionado: [comparación de almacenamiento](#comparacion-almacenamiento), [montaje en solo lectura](#solo-lectura), [desarrollo con Compose](04-compose.md#fusion-compose)

<a id="solo-lectura"></a>
### Montaje en solo lectura (`:ro`)

**Qué es:** el sufijo de montaje que deja leer pero no escribir lo montado. Lo normal para
configuración y secretos: el proceso no tiene por qué cambiarlos.

**En el curso:** `ajustes.json:ro` en M03-04 (`"RW":false` en `docker inspect`); `db_password.txt`
en `/run/secrets/db_password:ro` en M03-05.

**Dónde se rompe:** `Read-only file system` al intentar escribir: es la protección funcionando. No
confundir con `--read-only`, que pone en solo lectura todo el sistema de ficheros del contenedor.

**Lo usas en:** <!--usos:solo-lectura-->[03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md)<!--/usos-->

Relacionado: [`--read-only`](06-publicacion-seguridad.md#read-only), [bind mount](#bind-mount)

<a id="red-definida-por-el-usuario"></a>
### Red definida por el usuario

**Qué es:** una red bridge creada con `docker network create`. Da dos cosas que la red por defecto no
da: **nombres** (cada `--name` es un nombre DNS) y **frontera** (los contenedores de otras redes no
llegan, ni por IP).

**En el curso:** `m03-redes` en M03-03, con `m03-redes-api` y `m03-redes-db`; Compose crea una por
proyecto (`m04-01-primer-compose_default` o la `interna` del lab).

**Dónde se rompe:** contenedor en otra red: `pg_isready … no response`, también por IP (M03-03);
servicio fuera de la red de la base de datos (M05).

**Lo usas en:** <!--usos:red-definida-por-el-usuario-->[M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md)<!--/usos-->

Relacionado: [DNS interno](#dns-interno), [comparación de redes](#comparacion-redes), [red interna](#red-interna)

<a id="red-por-defecto"></a>
### Red `bridge` por defecto

**Qué es:** la red a la que va todo contenedor creado sin `--network`. No resuelve nombres: solo se
llega por IP, y la IP cambia en cada ejecución.

**En el curso:** el primer intento de M03-03: la API no encuentra `m03-redes-db` y el log dice `Name or
service not known`.

**Dónde se rompe:** cualquier configuración que dependa de nombres entre contenedores.

**Lo usas en:** <!--usos:red-por-defecto-->[M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md)<!--/usos-->

Relacionado: [red definida por el usuario](#red-definida-por-el-usuario)

<a id="dns-interno"></a>
### DNS interno de Docker

**Qué es:** el resolutor en `127.0.0.11` que, en una red definida por el usuario, traduce el nombre de
cada contenedor (o de cada servicio, en Compose) a su IP actual.

**En el curso:** `DB_HOST=m03-redes-db` en M03-03; en Compose, `db` resuelve a `172.22.0.2` (M04-01);
`getent hosts db` dentro del contenedor en M05-02.

**Dónde se rompe:** nombre mal escrito: `Temporary failure in name resolution` (M03-03); nombre de
servicio que no existe: `getent hosts postgres` sin salida (M05-02). Y `localhost` dentro de un
contenedor es el propio contenedor, no el de al lado.

**Lo usas en:** <!--usos:dns-interno-->[M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [red definida por el usuario](#red-definida-por-el-usuario), [servicio de Compose](04-compose.md#servicio)

<a id="red-interna"></a>
### Red interna (`--internal`)

**Qué es:** una red sin salida al exterior ni entrada desde el anfitrión. Los contenedores de la red
se ven entre sí, pero nada más.

**En el curso:** `m03-redes-interna` para la base de datos en M03-03.

**Dónde se rompe:** poner en ella **solo** la API: `curl` falla y `docker ps` no muestra el puerto.
La API va en las dos redes; la base de datos, solo en la interna.

**Lo usas en:** <!--usos:red-interna-->[00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md)<!--/usos-->

Relacionado: [comparación de redes](#comparacion-redes)

<a id="expose"></a>
### `EXPOSE`

**Qué es:** la instrucción del Dockerfile que documenta en qué puerto escucha la aplicación. No
publica nada: eso lo hace `-p` (o `ports:`) al crear el contenedor.

**En el curso:** `EXPOSE 8000` en M02-01; nginx enseña `80/tcp` en `PORTS` sin estar publicado (M01-02).

**Dónde se rompe:** confiar en él para llegar desde fuera: `curl: (7) Failed to connect` sin `-p`.

**Lo usas en:** <!--usos:expose-->[01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md)<!--/usos-->

Relacionado: [publicación de puertos](01-contenedores.md#publicacion-de-puertos)

<a id="doce-factores"></a>
### Doce factores (*twelve-factor app*)

**Qué es:** una metodología para aplicaciones desplegables. Su factor III pide guardar la
configuración en el entorno, no en el código: la misma imagen, probada una vez, va a todos los
entornos.

**En el curso:** `config-api:m03-04`, una imagen con el mismo `sha256` en `m03-config-dev` y
`m03-config-prod` (M03-04); en M07, la configuración por variables es requisito para orquestar.

**Dónde se rompe:** valores de entorno dentro de la imagen: hay que reconstruir para cada sitio.

**Lo usas en:** <!--usos:doce-factores-->[M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md)<!--/usos-->

Relacionado: [precedencia de configuración](#precedencia), [variable de entorno](01-contenedores.md#variable-de-entorno)

<a id="env-file"></a>
### Fichero de entorno (`--env-file`)

**Qué es:** un fichero `CLAVE=valor` por línea que `docker run --env-file` (o `env_file:` en Compose)
convierte en variables de entorno. No interpreta comillas ni hace sustituciones: el valor es literal.

**En el curso:** `dev.env` y `prod.env` en M03-04, sin secretos.

**Dónde se rompe:** comillas en el fichero: el saludo llega con `\"` en el JSON (M03-04). Y un `.env`
con secretos que se cuela en Git o en el contexto de construcción.

**Lo usas en:** <!--usos:env-file-->[M03](../M03-persistencia-redes-configuracion/README.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md)<!--/usos-->

Relacionado: [precedencia de configuración](#precedencia), [`.gitignore`](#gitignore)

<a id="precedencia"></a>
### Precedencia de configuración

**Qué es:** el orden en que una fuente pisa a otra cuando el mismo valor llega por varios caminos:
`ENV` de la imagen < `--env-file` < `-e`. Entre una variable y un fichero de configuración decide la
aplicación.

**En el curso:** la API de M03-04 dice de dónde sale cada valor: código < fichero montado < variable;
`-e` gana a `--env-file`.

**Dónde se rompe:** cambiar la configuración sin recrear (la API sigue con el valor antiguo); dudar de
qué ha recibido el contenedor: `docker inspect` lo dice siempre, aunque muestre la variable dos veces.

**Lo usas en:** <!--usos:precedencia-->[M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md)<!--/usos-->

Relacionado: [variable de entorno](01-contenedores.md#variable-de-entorno), [fichero de entorno](#env-file)

<a id="secreto"></a>
### Secreto

**Qué es:** un dato sensible (contraseña, clave, token) que no debe ir en la imagen, en Git ni en
variables visibles. Llega al contenedor al crearlo, y la forma de pasarlo decide quién lo puede ver.

**En el curso:** la contraseña de PostgreSQL de M03-05: con `-e` la enseñan `docker inspect` y
`/proc/1/environ`; como fichero montado, `docker inspect … | grep -c s3cr3to-m03` da `0`.

**Dónde se rompe:** en una variable de entorno o en un `.env` versionado; en la imagen al construir
(M06-05); y quien controla Docker lee cualquier secreto (`docker exec … cat /run/secrets/db_password`).

**Lo usas en:** <!--usos:secreto-->[04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [M02](../M02-construccion-de-imagenes/README.md) · [02-lab](../M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)<!--/usos-->

Relacionado: [convención `*_FILE`](#convencion-file), [secreto de construcción](06-publicacion-seguridad.md#secreto-de-construccion)

<a id="convencion-file"></a>
### Convención `*_FILE` y `/run/secrets`

**Qué es:** una variable terminada en `_FILE` que dice la **ruta** del fichero con el secreto en lugar
del secreto. El fichero se monta en solo lectura, por convención bajo `/run/secrets/`. La imagen
oficial de PostgreSQL ya la entiende (`POSTGRES_PASSWORD_FILE`).

**En el curso:** `secretos/db_password.txt` (fuera de Git, `chmod 600`) montado en
`/run/secrets/db_password` para `m03-cred-db` y `m03-cred-api`, con `DB_PASSWORD_FILE` leído por
`leer_password` (M03-05).

**Dónde se rompe:** el salto de línea del fichero (`od -c` muestra `\n`): `password authentication
failed` sin `.strip()`; fichero no montado: `FileNotFoundError` y la API responde 500.

**Lo usas en:** <!--usos:convencion-file-->[M03](../M03-persistencia-redes-configuracion/README.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md)<!--/usos-->

Relacionado: [secreto](#secreto), [montaje en solo lectura](#solo-lectura)

<a id="gitignore"></a>
### `.gitignore`

**Qué es:** el fichero que dice a Git qué rutas no versionar. Protege el repositorio, no la imagen:
no excluye nada del build.

**En el curso:** `secretos/` y `.env` en M03-05, comprobado con `git check-ignore -v`; en M02-02,
`datos/` ignorada por Git pero dentro de la imagen.

**Dónde se rompe:** confiar en él para el build (lo hace `.dockerignore`); y un secreto que ya llegó
a un commit hay que cambiarlo: ignorarlo después no lo borra del historial.

**Lo usas en:** <!--usos:gitignore-->[M03](../M03-persistencia-redes-configuracion/README.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md)<!--/usos-->

Relacionado: [`.dockerignore`](02-imagenes.md#dockerignore), [secreto](#secreto)
