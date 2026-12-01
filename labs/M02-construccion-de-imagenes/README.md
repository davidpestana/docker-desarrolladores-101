# M02 — Construcción de imágenes para aplicaciones

[← Página anterior](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [Siguiente página →](00-anatomia-de-un-dockerfile.md)

Hasta aquí las imágenes eran de otros. Este módulo es el paso a **construir las tuyas**: escribir el
[Dockerfile](../glosario/02-imagenes.md#dockerfile) de una API, decidir qué entra en la imagen y qué no, ordenar las instrucciones para que
reconstruir sea cuestión de segundos, separar lo que hace falta para compilar de lo que hace falta
para ejecutar, elegir y fijar la [imagen base](../glosario/02-imagenes.md#imagen-base) y ponerle a cada versión un nombre que no engañe. Es
la «construcción de imágenes para aplicaciones» del temario: lo que convierte el repositorio de un
desarrollador en algo que se ejecuta igual en cualquier máquina.

## Qué aprenderás

- Escribir el Dockerfile de una API en Python y explicar qué hace cada instrucción, cuándo actúa y si deja [capa](../glosario/02-imagenes.md#capa).
- Controlar qué se envía al [motor](../glosario/01-contenedores.md#motor) y qué acaba en la imagen, y evitar que un `.env` viaje dentro.
- Leer los `CACHED` de un build y ordenar el Dockerfile para que un cambio de código no reinstale dependencias.
- Separar compilación y ejecución con un build [multietapa](../glosario/02-imagenes.md#build-multietapa) y medir lo que se gana.
- Elegir entre una base completa, [slim](../glosario/02-imagenes.md#slim-alpine), alpine o [distroless](../glosario/02-imagenes.md#distroless), y fijarla por versión exacta y [digest](../glosario/02-imagenes.md#digest).
- Etiquetar versiones de forma que se sepa qué se ejecuta, y distinguir [etiqueta](../glosario/01-contenedores.md#etiqueta), ID y digest.

## Teoría

### Del Dockerfile al contenedor

```text
Dockerfile + contexto ──docker build──▶ imagen (capas + configuración) ──docker run──▶ contenedor
```

Un **Dockerfile** es una lista de instrucciones que se ejecutan de arriba abajo. El **[contexto](../glosario/02-imagenes.md#contexto-de-construccion)** es la
carpeta que se envía al motor para construir (el `.` de `docker build -t … .`), filtrada por
`.dockerignore`. El resultado es una **imagen**: una pila de capas de ficheros de solo lectura más un
documento de configuración (comando, variables, puertos, usuario, metadatos).

### Instrucciones habituales

| Instrucción | Cuándo actúa | ¿Capa de ficheros? | Para qué |
|-------------|--------------|--------------------|----------|
| `FROM` | Al construir | Hereda las de la base | Imagen de partida; varios `FROM` = varias etapas |
| `WORKDIR` | Al construir y al arrancar | Crea la carpeta | Carpeta de trabajo |
| `COPY` | Al construir | Sí | Copiar ficheros del contexto (o de otra etapa con `--from`) |
| `RUN` | Al construir | Sí | Ejecutar un comando: instalar, compilar |
| `ARG` | Al construir | No | Parámetro del build (`--build-arg`) |
| `ENV` | Al construir y al arrancar | No | [Variable de entorno](../glosario/01-contenedores.md#variable-de-entorno) de la imagen |
| `LABEL` | — | No | Metadatos (`org.opencontainers.image.*`) |
| `EXPOSE` | — | No | Documenta un puerto; **no** lo publica |
| `USER` | Al construir y al arrancar | No | Usuario con el que corren `RUN` y el contenedor |
| `CMD` / `ENTRYPOINT` | Al arrancar | No | Proceso principal del contenedor |

> [!NOTE]
> `RUN` se ejecuta al **construir** y su resultado queda en la imagen; `CMD` se ejecuta cada vez que
> **arranca** un contenedor. Y `CMD` en [forma exec](../glosario/02-imagenes.md#forma-exec-shell) (`["gunicorn", "…"]`) hace que la aplicación
> reciba las [señales](../glosario/05-diagnostico.md#senal) de parada; en forma shell (`CMD gunicorn …`) las recibe `/bin/sh`.

### La caché de capas

Al reconstruir, Docker reutiliza (`CACHED`) la capa de una instrucción si es la misma instrucción,
sobre la misma capa anterior y con los mismos ficheros. Si una cambia, se rehacen ella y todas las de
debajo. De ahí la regla de orden: **lo que menos cambia, arriba** (paquetes del sistema →
dependencias → código).

### Qué base elegir

| Base | Tamaño aproximado | Trae | Cuándo |
|------|-------------------|------|--------|
| `python:3.12` | 1,1 GB | Debian completo, compiladores, `git`, `curl` | Compilar dependencias (en una etapa de build) |
| `python:3.12-slim` | 120 MB | Debian reducido, `bash`, `apt-get` | Ejecutar la mayoría de aplicaciones Python |
| `python:3.12-alpine` | 50 MB | Alpine (musl), `apk` | Imágenes mínimas, comprobando cada dependencia compilada |
| `distroless/static` | 2 MB | Certificados, zona horaria, usuario `nonroot`; sin shell | Binarios estáticos (Go) en un build multietapa |

### Etiqueta, ID y digest

| | Qué identifica | ¿Se mueve? | Ejemplo |
|--|----------------|------------|---------|
| Etiqueta | Un nombre legible que apunta a una imagen | Sí | `saludos:1.1.0`, `latest` |
| [ID de imagen](../glosario/02-imagenes.md#id-de-imagen) | La imagen dentro de un Docker | No | `sha256:231a4cc0…` |
| Digest | La imagen en un [registro](../glosario/01-contenedores.md#registro) y en cualquier copia | No | `python@sha256:5b5fe805…` |

> [!WARNING]
> Tres confusiones típicas: `.gitignore` no excluye nada del build (lo hace `.dockerignore`);
> `EXPOSE` no [publica puertos](../glosario/01-contenedores.md#publicacion-de-puertos) (lo hace `-p` al arrancar); y `latest` no significa «la última
> versión», sino «lo último que alguien etiquetó como `latest`».

## Páginas

<!-- gen:paginas -->
| # | Página | Qué hay |
|---|--------|---------|
| 00 | [Anatomía de un Dockerfile](00-anatomia-de-un-dockerfile.md) | Demostración: una imagen de tres instrucciones construida y desmontada capa a capa con docker history |
| 01 | [Lab — Contenerizar una API](01-lab-primer-dockerfile.md) | Escribes el Dockerfile de una API en Python, la construyes y la llamas desde el navegador |
| 02 | [Lab — Contexto y .dockerignore](02-lab-contexto-y-dockerignore.md) | Un build lento que mete un .env en la imagen; lo arreglas con [.dockerignore](../glosario/02-imagenes.md#dockerignore) |
| 03 | [Lab — Capas y caché](03-lab-capas-y-cache.md) | Cambias una línea de código y reinstala todo; reordenas el Dockerfile y mides la diferencia |
| 04 | [Lab — Build multietapa](04-lab-build-multietapa.md) | Compilas un servicio en una etapa y lo copias a una imagen mínima; comparas tamaños |
| 05 | [Lab — Elegir la imagen base](05-lab-imagen-base.md) | La misma API sobre python, slim y alpine: tamaño, contenido y fijar la versión |
| 06 | [Lab — Etiquetas y versiones](06-lab-etiquetas-y-versiones.md) | Etiquetas semánticas, [latest](../glosario/02-imagenes.md#latest) que se mueve y el digest como identidad inmutable |

→ Empieza por **[00 — Anatomía de un Dockerfile](00-anatomia-de-un-dockerfile.md)**.
<!-- /gen:paginas -->

## Conclusiones del módulo

### Qué es una buena imagen de aplicación

Una imagen que se construye igual hoy y dentro de seis meses, que contiene solo lo que la aplicación
necesita para ejecutarse y que dice qué versión es. En este módulo, la misma API ha ido de 344 MB con
un token dentro a 134 MB limpia, y un servicio Go de 327 MB a 9,57 MB.

### Cómo debe ser un Dockerfile

| Requisito | Dónde se ha visto |
|-----------|-------------------|
| Instrucciones justas, [proceso principal](../glosario/02-imagenes.md#cmd-entrypoint) en forma exec | [01](01-lab-primer-dockerfile.md): `docker stop` en 0,2 s frente a 10 s |
| Contexto filtrado, sin [secretos](../glosario/03-datos-red-configuracion.md#secreto) | [02](02-lab-contexto-y-dockerignore.md): de 209,77 MB a dos ficheros; `.env*` fuera |
| Orden de lo estable a lo cambiante | [03](03-lab-capas-y-cache.md): un cambio de código en 0,14 s en lugar de 5,45 s |
| Compilar en una etapa, ejecutar en otra | [04](04-lab-build-multietapa.md): 327 MB → 9,57 MB, sin shell ni compilador |
| Base mínima, fijada por digest; dependencias congeladas | [05](05-lab-imagen-base.md): slim por `@sha256`, `pip freeze` |
| Versión exacta, metadatos OCI, nunca desplegar `latest` | [06](06-lab-etiquetas-y-versiones.md): `latest` se movió y dejó dos versiones en marcha |

### Dónde se rompe

En lo que no se ve al construir: un `.env` que entra con `COPY . .`, una instrucción añadida «al final»
que se repite en cada cambio, una etiqueta que hoy apunta a una imagen y mañana a otra, un digest que no
corresponde a la etiqueta escrita a su lado. Todos se detectan mirando la imagen (`docker history`,
`docker image inspect`, `docker run --rm … ls`) en lugar de suponer.

### Lo que viene

Con la imagen hecha, M03 la configura desde fuera (variables, ficheros, [volúmenes](../glosario/03-datos-red-configuracion.md#volumen), redes) sin
reconstruirla, y M06 la publica en un registro, la [escanea](../glosario/06-publicacion-seguridad.md#escaneo) y la ejecuta con un [usuario sin privilegios](../glosario/06-publicacion-seguridad.md#user).

> 🔑 Una imagen es la receta ya cocinada: lo que entra, en qué orden, sobre qué base y con qué nombre
> se decide en el Dockerfile, y cada decisión se puede comprobar en la propia imagen.
