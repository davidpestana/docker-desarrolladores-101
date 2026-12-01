# Contenedores e imágenes

[← Página anterior](README.md) · [Siguiente página →](01-lab-preparar-el-entorno.md)

Cuando una aplicación «funciona en mi máquina» y no en la del compañero, casi siempre es porque las dos máquinas no son iguales: otra versión del lenguaje, una librería del sistema que falta, una variable que nadie apuntó. Docker resuelve eso empaquetando la aplicación con todo lo que necesita y ejecutándola aislada. Esta página explica qué es exactamente eso que se ejecuta, un **[contenedor](../glosario/01-contenedores.md#contenedor)**, en qué se diferencia de una [máquina virtual](../glosario/01-contenedores.md#maquina-virtual) y qué papel tienen las otras tres piezas con las que se trabaja todo el curso: la **[imagen](../glosario/01-contenedores.md#imagen)**, el **[registro](../glosario/01-contenedores.md#registro)** y el **[motor](../glosario/01-contenedores.md#motor)**.

## Un contenedor es un proceso aislado

Un contenedor no es un ordenador pequeño. Es un **proceso normal del sistema anfitrión** al que el kernel le pone dos tipos de límites:

| Mecanismo del kernel | Qué controla | Qué nota el proceso |
|----------------------|--------------|---------------------|
| **[Namespaces](../glosario/01-contenedores.md#namespaces)** | Qué **ve** el proceso: sus propios procesos, su red, su nombre de máquina, sus usuarios, su sistema de ficheros | Cree que es el único programa de la máquina: su `PID` es 1, tiene su IP y su `/` |
| **[Cgroups](../glosario/01-contenedores.md#cgroups)** | Cuánto **gasta** el proceso: CPU, memoria, procesos, E/S | Si supera el límite de memoria, el kernel lo mata; si pide más CPU de la asignada, espera |

Además, el contenedor arranca sobre el sistema de ficheros de una **imagen**, no sobre el del anfitrión. Por eso dentro de un contenedor de `python:3.12-slim` hay un Debian con Python 3.12 aunque el anfitrión sea Ubuntu sin Python.

Lo importante es lo que **no** hay: no arranca otro kernel ni otro sistema operativo. El proceso de un contenedor aparece en la lista de procesos del anfitrión como cualquier otro. Esta es la salida real de un servidor web en un contenedor visto desde dentro de Docker (`docker top`) y desde fuera (`ps`, con el PID del anfitrión):

```text
$ docker top m01-04-eco -o pid,uid,args
PID                 UID                 COMMAND
172831              1000                node ./index.js

$ ps -o pid,uid,args -p 172831
    PID   UID COMMAND
 172831  1000 node ./index.js
```

Es el mismo proceso, con el mismo PID. Docker no lo «contiene» en una caja aparte: le pide al kernel que lo aísle.

## Contenedor frente a máquina virtual

| | Máquina virtual | Contenedor |
|---|---|---|
| Qué se virtualiza | El hardware: CPU, disco, red | El sistema operativo: lo que el proceso ve |
| Qué arranca | Un sistema operativo completo, con su kernel | Uno o pocos procesos de la aplicación |
| Kernel | Uno propio por máquina | El del anfitrión, compartido por todos |
| Aislamiento | Hipervisor (fuerte, frontera de hardware virtual) | Namespaces + cgroups (más ligero, misma frontera de kernel) |
| Arranque | Lo que tarda un sistema en arrancar | Lo que tarda el proceso en arrancar |
| Tamaño típico | Gigabytes | Desde 10 kB (`hello-world`) a cientos de MB |
| Sistema operativo dentro | Cualquiera (Windows en un Linux, por ejemplo) | Linux sobre Linux: comparte kernel |

> [!NOTE]
> Docker Desktop en Windows y macOS arranca por debajo una máquina virtual Linux pequeña y ejecuta ahí los contenedores. No contradice la tabla: los contenedores siguen compartiendo un kernel, el de esa máquina virtual. En el curso trabajas en un Codespace, que es un Linux, así que no hay esa capa extra.

Las dos cosas se combinan: en producción es habitual ejecutar contenedores dentro de máquinas virtuales. La máquina virtual aísla clientes o equipos; el contenedor empaqueta y aísla cada aplicación.

## Las cuatro piezas: imagen, contenedor, registro y motor

| Pieza | Qué es | Dónde vive | Ejemplo en el curso |
|-------|--------|------------|---------------------|
| **Imagen** | Plantilla **de solo lectura**: un sistema de ficheros por capas más la [configuración de arranque](../glosario/02-imagenes.md#configuracion-de-la-imagen) (comando, puertos, variables por defecto) | En el almacén local del motor, tras descargarla o construirla | `nginx:1.27-alpine` |
| **Contenedor** | Una ejecución de una imagen: el proceso aislado más una **[capa escribible](../glosario/01-contenedores.md#capa-escribible)** propia encima de la imagen | En el motor, hasta que se elimina | `m01-02-web` |
| **Registro** | Servidor que guarda imágenes por nombre y [etiqueta](../glosario/01-contenedores.md#etiqueta) para descargarlas (`pull`) o subirlas (`push`) | En la red: [Docker Hub](../glosario/06-publicacion-seguridad.md#docker-hub), [GitHub Container Registry](../glosario/06-publicacion-seguridad.md#ghcr), uno de empresa | `docker.io/library/nginx` |
| **Motor** (`dockerd`) | Servicio que descarga imágenes, crea los contenedores, los arranca y los vigila | En la máquina donde se ejecutan los contenedores | El Docker del Codespace |

El nombre de una imagen dice de dónde viene:

| Nombre que escribes | [Nombre completo](../glosario/06-publicacion-seguridad.md#nombre-completo) | Qué es cada parte |
|---------------------|-----------------|-------------------|
| `nginx:1.27-alpine` | `docker.io/library/nginx:1.27-alpine` | Registro `docker.io`, imagen oficial (`library`), repositorio `nginx`, etiqueta `1.27-alpine` |
| `mendhak/http-https-echo:42` | `docker.io/mendhak/http-https-echo:42` | Registro `docker.io`, usuario `mendhak`, repositorio, etiqueta `42` |
| `hello-world` | `docker.io/library/hello-world:latest` | Sin etiqueta, Docker usa `latest` |

## Cómo se relacionan: cliente → API → motor → registro

Cuando escribes `docker run nginx:1.27-alpine`, el programa `docker` que ejecutas no arranca nada. Es un **[cliente](../glosario/01-contenedores.md#cliente-docker)**: traduce el comando a peticiones HTTP a la **API** del motor y muestra lo que le devuelve.

```text
 terminal                    motor (dockerd)                       registro
 ────────                    ───────────────                       ────────
 docker run ──── API ────►  ¿tengo nginx:1.27-alpine?
                             no ──────────── pull ───────────────► docker.io
                             ◄─────────────── capas ──────────────
                             crea el contenedor (capa escribible)
                             arranca el proceso (namespaces + cgroups)
 salida ◄──────── API ─────  reenvía la salida del proceso
```

Por eso `docker version` responde en dos partes, `Client` y `Server`, y por eso el cliente puede estar en un sitio y el motor en otro (en un servidor remoto, o dentro de la máquina virtual de Docker Desktop).

## La confusión típica: «la imagen se ejecuta»

Se dice a menudo «ejecuto la imagen de nginx», pero lo que se ejecuta es un **contenedor creado a partir de** esa imagen.

| Si piensas… | Lo que pasa de verdad |
|-------------|-----------------------|
| «He ejecutado la imagen dos veces» | Hay **dos contenedores**, cada uno con su ID, su estado y su capa escribible; la imagen es una sola |
| «He cambiado un fichero en la imagen» | Has cambiado un fichero en la capa escribible **de ese contenedor**; la imagen no cambia y los demás contenedores no lo ven |
| «He borrado el contenedor, he perdido la imagen» | La imagen sigue en el almacén local; se crea otro contenedor al momento |
| «He borrado la imagen, se paran los contenedores» | Docker no deja borrar (sin forzarlo) una imagen que usa un contenedor existente, esté en marcha o parado |

Es la misma relación que hay entre un ejecutable y sus procesos, o entre una clase y sus objetos: la imagen es la definición; el contenedor, la instancia con estado.

## Qué se ve en los laboratorios

| Idea de esta página | Dónde se comprueba |
|---------------------|--------------------|
| Cliente y motor son programas distintos | [01 — Preparar el entorno](01-lab-preparar-el-entorno.md): `docker version` y el cliente sin motor |
| Una imagen, varios contenedores | [01 — Preparar el entorno](01-lab-preparar-el-entorno.md): dos ejecuciones de `hello-world` |
| Un contenedor es un proceso con estados | [02 — Ciclo de vida de un contenedor](02-ciclo-de-vida-de-un-contenedor.md) |
| La capa escribible es del contenedor, no de la imagen | [03 — Qué se pierde al eliminar un contenedor](03-lab-ciclo-de-vida.md) |
| La configuración se fija al crear el contenedor | [04 — Puertos, variables y logs](04-lab-puertos-variables-y-logs.md) |
