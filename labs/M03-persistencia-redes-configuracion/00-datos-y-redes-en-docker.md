# Datos y redes en Docker

[← Página anterior](README.md) · [Siguiente página →](01-lab-volumenes.md)

Un contenedor nace de una imagen de solo lectura y se tira cuando ya no hace falta. Para que una aplicación real funcione así, tres cosas tienen que vivir fuera de él: los **datos** que deben durar, el **camino** por el que un contenedor encuentra a otro y la **configuración** que cambia de un entorno a otro. Esta página explica las piezas que Docker ofrece para cada una; los labs de este módulo las practican de una en una.

## El sistema de archivos de un contenedor

Lo que un proceso ve dentro del contenedor es una pila: las capas de la imagen, que son de solo lectura y compartidas por todos los contenedores de esa imagen, y encima una **[capa escribible](../glosario/01-contenedores.md#capa-escribible)** propia de cada contenedor. Todo lo que el proceso crea o modifica va a esa capa.

```text
 contenedor A          contenedor B
┌────────────────┐    ┌────────────────┐
│ capa escribible│    │ capa escribible│   ← propia; muere con docker rm
├────────────────┴────┴────────────────┤
│      capas de la imagen (solo lectura, compartidas)
└──────────────────────────────────────┘
```

Esa capa sobrevive a `docker stop` y `docker start`, pero desaparece con `docker rm`. Además, está pensada para ficheros pequeños y temporales: escribir mucho en ella es más lento que en un [volumen](../glosario/03-datos-red-configuracion.md#volumen) y no se puede compartir con otro contenedor.

Para que un dato sobreviva hay que **montar** algo en una ruta del contenedor. Lo montado tapa lo que la imagen tuviera en esa ruta y las escrituras van al almacenamiento montado, no a la capa escribible.

## Volumen, bind mount y tmpfs

| Tipo | Cómo se escribe en `docker run` | Dónde están los datos | Quién lo gestiona | Cuándo usarlo |
|------|--------------------------------|-----------------------|-------------------|---------------|
| **Volumen con nombre** | `-v m03-volumenes-datos:/var/lib/postgresql/data` | En el [área de Docker](../glosario/03-datos-red-configuracion.md#mountpoint) (`/var/lib/docker/volumes/<nombre>/_data`) | Docker: `docker volume create`, `ls`, `inspect`, `rm` | Datos de la aplicación: bases de datos, ficheros subidos |
| **[Volumen anónimo](../glosario/03-datos-red-configuracion.md#volumen-anonimo)** | `-v /var/lib/postgresql/data` o un `VOLUME` del [Dockerfile](../glosario/02-imagenes.md#dockerfile) | Igual, con un nombre aleatorio de 64 caracteres | Docker; se borra con `docker rm -v` | Casi nunca a propósito; aparece solo si la imagen declara `VOLUME` |
| **[Bind mount](../glosario/03-datos-red-configuracion.md#bind-mount)** | `-v "$PWD":/app` o `-v "$PWD/ajustes.json":/config/ajustes.json:ro` | En una carpeta o fichero concreto del anfitrión | Tú: es tu sistema de ficheros | Código en desarrollo, ficheros de configuración, [secretos](../glosario/03-datos-red-configuracion.md#secreto) |
| **[tmpfs](../glosario/01-contenedores.md#tmpfs)** | `--tmpfs /tmp` | En la memoria del anfitrión | Docker; desaparece al parar el contenedor | Datos temporales o sensibles que no deben tocar el disco |

`--mount` es la forma larga y explícita de lo mismo (`--mount type=volume,source=datos,target=/ruta`). Hace lo mismo que `-v`, con una diferencia práctica: si el origen de un bind mount no existe, `--mount` falla, mientras que `-v` crea una carpeta vacía en su lugar.

> [!NOTE]
> El sufijo `:ro` monta en **solo lectura**: el contenedor puede leer, pero no escribir. Es lo normal para configuración y secretos: el proceso no tiene por qué cambiarlos.

### Desarrollo frente a ejecución empaquetada

La imagen que se despliega lleva el código copiado dentro (`COPY`) y lo ejecuta con un servidor de producción. Para desarrollar, eso obliga a reconstruir con cada cambio. Un bind mount de la carpeta del código sobre la ruta de la aplicación hace que el contenedor ejecute **lo que tienes en el editor**, y un servidor con recarga automática lo vuelve a cargar al guardar.

| | Ejecución empaquetada | Desarrollo con bind mount |
|---|---|---|
| Código que corre | El copiado en la imagen al construir | El de tu carpeta, en cada momento |
| Para ver un cambio | Reconstruir la imagen y recrear el contenedor | Guardar el fichero |
| Servidor típico | gunicorn, sin recarga | `flask --debug`, con recarga |
| Reproducible | Sí: la misma imagen en todas partes | No: depende de lo que haya en tu carpeta |

El montaje **tapa** lo que la imagen tenía en esa ruta. Si el Dockerfile dejó algo útil allí (dependencias instaladas, ficheros generados al construir), con el montaje desaparece de la vista del proceso.

## Redes

Docker crea una red privada en el anfitrión y conecta a ella cada contenedor. Cada contenedor tiene su propia IP en esa red, distinta en cada ejecución.

| Red | Cómo se usa | Resolución por nombre | Cuándo |
|-----|-------------|-----------------------|--------|
| **`bridge` por defecto** | Sin `--network` | No | Contenedores sueltos que no hablan entre sí |
| **[Red definida por el usuario](../glosario/03-datos-red-configuracion.md#red-definida-por-el-usuario)** | `docker network create m03-redes` y `--network m03-redes` | Sí, con el [DNS interno](../glosario/03-datos-red-configuracion.md#dns-interno) (`127.0.0.11`) | Siempre que dos contenedores tengan que hablar |
| **[Red interna](../glosario/03-datos-red-configuracion.md#red-interna)** | `docker network create --internal …` | Sí | Servicios que no deben salir a internet (una base de datos) |
| **`host`** | `--network host` | No aplica: usa la red del anfitrión | Casos especiales; sin aislamiento de red |

En una red definida por el usuario, el nombre del contenedor (`--name`) es su nombre DNS para los demás contenedores de esa red. [Compose](../glosario/04-compose.md#docker-compose) (M04) crea una de estas redes para cada proyecto, y por eso allí los servicios se encuentran por su nombre.

> [!WARNING]
> `localhost` dentro de un contenedor es **el propio contenedor**. Una API que se conecta a `localhost:5432` busca PostgreSQL dentro de su propio contenedor, no en el de al lado ni en el anfitrión.

### Puertos: publicar frente a exponer

| | Qué hace | Quién llega |
|---|---|---|
| `EXPOSE 8000` en el Dockerfile | Documenta en qué puerto escucha la aplicación | Nadie más que antes: no abre nada |
| `-p 8033:8000` en `docker run` | Abre el puerto `8033` del **anfitrión** y lo lleva al `8000` del contenedor | Cualquiera que llegue al anfitrión |
| Misma red | Un contenedor llama a otro por `nombre:puerto-interno` | Solo los contenedores de esa red |

El orden de `-p` es siempre `anfitrión:contenedor`. Una base de datos a la que solo accede la API no necesita `-p`: le basta compartir red con ella. Cada [puerto publicado](../glosario/01-contenedores.md#publicacion-de-puertos) es una puerta más abierta en el anfitrión.

## Configuración fuera de la imagen

La metodología de los **[doce factores](../glosario/03-datos-red-configuracion.md#doce-factores)** (*twelve-factor app*) pide guardar la configuración en el entorno, no en el código: la misma imagen, probada una vez, se despliega en todos los sitios y lo que cambia llega al arrancar.

| Mecanismo | Cómo | Bueno para | Cuidado con |
|-----------|------|------------|-------------|
| `ENV` en el Dockerfile | `ENV APP_ENTORNO=produccion` | Valores por defecto razonables | Queda grabado en la imagen: nada secreto |
| `-e` | `-e APP_SALUDO=Hola` | Un valor suelto | Visible en `docker inspect` |
| `--env-file` | `--env-file prod.env` | Un juego de valores por entorno | Sin comillas ni sustitución: el valor es literal |
| Fichero montado | `-v "$PWD/ajustes.json":/config/ajustes.json:ro` | Configuración estructurada (JSON, YAML) | Si la ruta del anfitrión no existe, `-v` crea una carpeta |
| Fichero de secreto | `-v …/db_password.txt:/run/secrets/db_password:ro` + `DB_PASSWORD_FILE` | Contraseñas y claves | Que el fichero no acabe en Git |

Si el mismo valor llega por varios caminos, gana el último en aplicarse: el `ENV` de la imagen lo sobrescribe `--env-file`, y a este lo sobrescribe `-e`. Entre una variable y un fichero de configuración decide la aplicación; lo habitual, y lo que hace la API del lab 04, es que la variable mande.

### Credenciales

Una contraseña pasada con `-e` queda guardada en la configuración del contenedor: la ve quien pueda ejecutar `docker inspect`, la heredan los procesos hijos y aparece en `/proc/<pid>/environ`. La alternativa es montar un fichero [en solo lectura](../glosario/03-datos-red-configuracion.md#solo-lectura), por convención bajo `/run/secrets/`, y decirle a la aplicación **dónde** está con una variable terminada en `_FILE`. La imagen oficial de PostgreSQL ya la entiende (`POSTGRES_PASSWORD_FILE`). Y el fichero local con la contraseña, igual que un `.env`, va en `.gitignore`.

## Dónde se practica

| Concepto | Lab |
|----------|-----|
| Volumen con nombre, volumen anónimo, `docker volume inspect` | [01 — Volúmenes](01-lab-volumenes.md) |
| Bind mount, recarga al guardar, montaje que tapa la imagen | [02 — Bind mount para desarrollar](02-lab-bind-mount-para-desarrollar.md) |
| [Red por defecto](../glosario/03-datos-red-configuracion.md#red-por-defecto) frente a red propia, DNS interno, red interna | [03 — Redes y nombres](03-lab-redes-y-nombres.md) |
| `-e`, `--env-file`, fichero montado y [precedencia](../glosario/03-datos-red-configuracion.md#precedencia) | [04 — Configuración externa](04-lab-configuracion-externa.md) |
| Contraseñas visibles, `*_FILE`, `.gitignore` | [05 — Credenciales](05-lab-credenciales.md) |
