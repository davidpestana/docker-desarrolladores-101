# M03 — Persistencia, redes y configuración

[← Página anterior](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [Siguiente página →](00-datos-y-redes-en-docker.md)

Un contenedor es desechable: se borra y se crea otro igual en un segundo. Eso es una ventaja hasta que dentro había una base de datos, hasta que la API tiene que encontrar a esa base de datos o hasta que la misma imagen tiene que comportarse de una forma en tu portátil y de otra en producción. Este módulo trata lo que vive **fuera** del contenedor: los datos ([volúmenes](../glosario/03-datos-red-configuracion.md#volumen) y [bind mounts](../glosario/03-datos-red-configuracion.md#bind-mount)), el camino entre contenedores (redes, nombres y puertos) y la configuración y las credenciales que la imagen recibe al arrancar. Todo con `docker run`, pieza a pieza; juntarlas en un fichero es el trabajo de [Compose](../glosario/04-compose.md#docker-compose) en el M04.

## Qué aprenderás

- Guardar los datos de una base de datos en un volumen con nombre y comprobar que sobreviven a borrar y recrear su contenedor.
- Montar tu carpeta de código en un contenedor para que la API cambie al guardar, y saber qué diferencia ese modo de desarrollo de la imagen empaquetada que se despliega.
- Hacer que una API encuentre su base de datos por nombre en una [red propia](../glosario/03-datos-red-configuracion.md#red-definida-por-el-usuario), y diagnosticar con logs e [inspección](../glosario/05-diagnostico.md#docker-inspect) por qué no la encuentra.
- Cambiar el comportamiento de una misma imagen con variables, [ficheros de entorno](../glosario/03-datos-red-configuracion.md#env-file) y un fichero de configuración montado, y saber qué valor gana.
- Pasar una contraseña a un contenedor sin que aparezca en `docker inspect`, y dejar las credenciales locales [fuera de Git](../glosario/03-datos-red-configuracion.md#gitignore).

## Teoría

### Dónde puede vivir un dato

| Dónde | Qué es | Sobrevive a `docker rm` | Típico para |
|-------|--------|-------------------------|-------------|
| **[Capa escribible](../glosario/01-contenedores.md#capa-escribible)** | La capa propia de cada contenedor, encima de la imagen | No | Ficheros temporales que no importan |
| **Volumen con nombre** | Almacenamiento que gestiona Docker (`docker volume create`) | Sí | Datos de una base de datos, ficheros subidos |
| **Bind mount** | Una carpeta o fichero del anfitrión, montado tal cual | Sí (es tu carpeta) | Código en desarrollo, ficheros de configuración |
| **[tmpfs](../glosario/01-contenedores.md#tmpfs)** | Memoria del anfitrión, nunca toca el disco | No (ni a un reinicio) | Datos sensibles o temporales que no deben escribirse |

> [!NOTE]
> «Volumen» se usa a veces para cualquier `-v`. No es lo mismo: `-v datos:/ruta` (un **nombre**) es un volumen que gestiona Docker; `-v "$PWD":/ruta` (una **ruta** del anfitrión) es un bind mount. Docker los distingue por lo que va antes de los dos puntos: un nombre es un volumen; una ruta (`/…` o `./…`) es un bind mount.

### Cómo se encuentran los contenedores

| | Red `bridge` por defecto | Red definida por el usuario (`docker network create`) |
|---|---|---|
| Quién está | Todo contenedor creado sin `--network` | Solo los que se conectan a ella |
| Resolución por nombre | No: solo por IP | Sí: [DNS interno](../glosario/03-datos-red-configuracion.md#dns-interno) de Docker (`127.0.0.11`) |
| Aislamiento | Todos los contenedores «sueltos» se ven entre sí | Solo se ven los de la misma red |

Dentro de una red, un contenedor llega a otro por **nombre y puerto interno** (`m03-redes-db:5432`). `-p 8033:8000` es otra cosa: abre un puerto **del anfitrión** para llegar desde fuera. `EXPOSE` en un [Dockerfile](../glosario/02-imagenes.md#dockerfile) solo documenta el puerto: no publica nada.

### La configuración, fuera de la imagen

Una imagen se construye una vez y se despliega en varios sitios. Lo que cambia entre ellos (dónde está la base de datos, el nivel de detalle de los logs, las contraseñas) no va dentro: llega al crear el contenedor, con `-e`, `--env-file` o un fichero montado. Es el factor III de la metodología de los [doce factores](../glosario/03-datos-red-configuracion.md#doce-factores): *configuración en el entorno*.

> [!WARNING]
> Una [variable de entorno](../glosario/01-contenedores.md#variable-de-entorno) no es un sitio seguro para una contraseña: la muestran `docker inspect` y el `/proc` del contenedor. Para credenciales, un fichero montado [en solo lectura](../glosario/03-datos-red-configuracion.md#solo-lectura) y la [convención](../glosario/03-datos-red-configuracion.md#convencion-file) `*_FILE` (lab 05).

## Páginas

<!-- gen:paginas -->
| # | Página | Qué hay |
|---|--------|---------|
| 00 | [Datos y redes en Docker](00-datos-y-redes-en-docker.md) | Capa escribible, volumen y bind mount; redes bridge, DNS interno y [puertos publicados](../glosario/01-contenedores.md#publicacion-de-puertos) |
| 01 | [Lab — Volúmenes](01-lab-volumenes.md) | Una base de datos PostgreSQL que sobrevive a su contenedor gracias a un volumen con nombre |
| 02 | [Lab — Bind mount para desarrollar](02-lab-bind-mount-para-desarrollar.md) | Editas el código en el editor y la API del contenedor cambia sin reconstruir la imagen |
| 03 | [Lab — Redes y nombres](03-lab-redes-y-nombres.md) | Una API encuentra su base de datos por nombre en una red propia; rompes el nombre y lo diagnosticas |
| 04 | [Lab — Configuración externa](04-lab-configuracion-externa.md) | La misma imagen se comporta distinto con variables, --env-file y un fichero montado |
| 05 | [Lab — Credenciales](05-lab-credenciales.md) | Ves dónde queda visible una contraseña pasada por variable y la sustituyes por un fichero de [secreto](../glosario/03-datos-red-configuracion.md#secreto) |

→ Empieza por **[00 — Datos y redes en Docker](00-datos-y-redes-en-docker.md)**.
<!-- /gen:paginas -->

## Conclusiones del módulo

| Idea | Dónde la has visto |
|------|--------------------|
| Los datos que importan viven en un volumen, no en el contenedor | 01: borras y recreas el contenedor de PostgreSQL y las tres filas siguen; sin volumen, `relation "tareas" does not exist` |
| Un bind mount pone tu carpeta dentro del contenedor y tapa lo que la imagen tenía en esa ruta | 02: la API recarga al guardar; con el entorno virtual en `/app/.venv`, el contenedor ni arranca |
| En la [red por defecto](../glosario/03-datos-red-configuracion.md#red-por-defecto) no hay nombres; en una red propia, sí | 03: `Name or service not known` en la red por defecto; la misma API lista las filas en `m03-redes` |
| Un puerto publicado es para llegar desde fuera; entre contenedores basta la red | 03: la base de datos nunca publica el 5432 y la API la alcanza igual; en una red `--internal` ni siquiera sale a internet |
| Una imagen, muchos comportamientos, con una [precedencia](../glosario/03-datos-red-configuracion.md#precedencia) clara | 04: valor del código < fichero montado < variable de entorno; `-e` gana a `--env-file` |
| Una contraseña en una variable queda a la vista | 05: `docker inspect` y `/proc/1/environ` la muestran; con `*_FILE` solo aparece la ruta del fichero |

> 🔑 El contenedor se tira y se recrea; lo que tiene que durar o cambiar entre entornos (datos, red, configuración y secretos) se declara fuera de él, al crearlo.
