# De la imagen al registro

[← Página anterior](README.md) · [Siguiente página →](01-lab-registro-y-publicacion.md)

Una imagen que solo existe en el portátil de quien la construyó no sirve a nadie más. Para que la
despliegue un servidor, la use un compañero o la ejecute un clúster, tiene que estar en un
**[registro](../glosario/01-contenedores.md#registro)**, con un nombre que diga qué es y de dónde sale. Esta página recorre la **cadena de
suministro de una imagen**: dónde se publica, cómo se autentica quien publica, cómo se nombra y qué
pasos hay entre un commit y una imagen desplegada que se pueda rastrear hasta ese commit.

## Registros públicos y privados

Un registro es un servidor HTTP que habla la API de distribución de OCI: guarda [capas](../glosario/02-imagenes.md#capa) y [manifiestos](../glosario/06-publicacion-seguridad.md#manifiesto),
y asocia nombres ([etiquetas](../glosario/01-contenedores.md#etiqueta)) a esos manifiestos. Todos se usan con los mismos comandos
(`docker login`, `docker push`, `docker pull`); cambia quién puede leer y escribir, y qué servicios
añaden alrededor.

| Registro | Tipo | Dónde se usa | Nombre de ejemplo |
|----------|------|--------------|-------------------|
| [Docker Hub](../glosario/06-publicacion-seguridad.md#docker-hub) | Público (admite también repositorios privados) | Imágenes oficiales (`python`, `postgres`, `nginx`) y proyectos abiertos | `docker.io/library/python:3.12-slim` |
| [GitHub Container Registry](../glosario/06-publicacion-seguridad.md#ghcr) (GHCR) | Público o privado, ligado a GitHub | Proyectos alojados en GitHub; se publica desde [GitHub Actions](../glosario/06-publicacion-seguridad.md#github-actions) | `ghcr.io/mi-org/saludos:1.0.0` |
| GitLab Container Registry | Privado por proyecto | Proyectos en GitLab y su CI | `registry.gitlab.com/grupo/proyecto/api:1.0.0` |
| Harbor | Privado, instalado por la empresa | Registro corporativo con [escaneo](../glosario/06-publicacion-seguridad.md#escaneo), firmas y replicación | `harbor.empresa.com/equipo/api:1.0.0` |
| Amazon ECR, Azure ACR, Google Artifact Registry | Privado, del proveedor de nube | Despliegues en esa nube | `123456789012.dkr.ecr.eu-west-1.amazonaws.com/api:1.0.0` |
| `registry:2` | Privado, un contenedor | Pruebas, laboratorios, redes aisladas | `localhost:8061/saludos:1.0.0` |

> [!NOTE]
> Docker Hub es el registro **por defecto**: si un nombre no lleva registro delante, Docker entiende
> `docker.io`, y si tampoco lleva espacio, `library/`. `python:3.12-slim` es en realidad
> `docker.io/library/python:3.12-slim`. Por eso un `docker push mi-api:1.0` sin registro intenta
> publicar en Docker Hub.

Docker Hub limita además el número de descargas anónimas por hora. En una empresa es habitual tener
un registro propio que hace de caché (*mirror* o *proxy cache*) de Docker Hub y donde se publican las
imágenes internas.

## Autenticación

Para leer de un [registro privado](../glosario/06-publicacion-seguridad.md#registro-privado) o escribir en cualquiera hace falta identificarse. El cliente de
Docker lo hace con `docker login <registro>`, que comprueba las credenciales contra el registro y las
guarda para los siguientes `push` y `pull`.

| Pieza | Qué es | Dónde se ve en el curso |
|-------|--------|-------------------------|
| `docker login <registro>` | [Inicia sesión](../glosario/06-publicacion-seguridad.md#docker-login) en un registro concreto; sin registro, en Docker Hub | Lab 01, con `localhost:8061` |
| `--password-stdin` | Lee la contraseña o el token de la entrada estándar: no queda en el historial ni en la lista de procesos | Lab 01 |
| `~/.docker/config.json` | Fichero donde el cliente guarda, por registro, las credenciales (en Base64, que **no** es cifrado) | Lab 01 |
| *[Credential helper](../glosario/06-publicacion-seguridad.md#credential-helper)* | Programa que guarda las credenciales en el llavero del sistema en lugar de en `config.json` | Mencionado en el lab 01 |
| Token de acceso | Credencial con permisos y caducidad acotados (token personal de Docker Hub, `GITHUB_TOKEN`, token de un robot de Harbor) | Lab 02, con `GITHUB_TOKEN` |

> [!WARNING]
> En un [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) no se usa nunca la contraseña personal de nadie. Se usa un token de la propia
> plataforma (en GitHub Actions, `GITHUB_TOKEN`, que caduca al terminar la ejecución) o una cuenta de
> servicio con permiso solo para el repositorio de imágenes que publica.

## El nombre completo de una imagen

```text
ghcr.io / mi-org / saludos : 1.0.0 @ sha256:52ff70a1…
   │        │        │        │            │
registro  espacio  repositorio etiqueta   digest
```

| Parte | Qué es | Si se omite |
|-------|--------|-------------|
| Registro | Servidor donde está la imagen (`ghcr.io`, `localhost:8061`) | `docker.io` |
| Espacio | Usuario, organización o proyecto dueño del repositorio | `library` en Docker Hub |
| Repositorio | La imagen de un servicio, con todas sus versiones | Obligatorio |
| Etiqueta (*tag*) | Nombre legible de una versión: `1.0.0`, `1.0`, `main`, `sha-f4a0dab` | `latest` |
| [Digest](../glosario/02-imagenes.md#digest) | Hash SHA-256 del manifiesto: identifica un contenido exacto | Se resuelve a partir de la etiqueta |

La diferencia entre etiqueta y digest es la idea central del módulo:

| | Etiqueta | Digest |
|---|----------|--------|
| Ejemplo | `saludos:1.0.0` | `saludos@sha256:538ec612…` |
| Se puede mover a otro contenido | Sí, con un nuevo `push` del mismo nombre | No: si cambia un byte, cambia el digest |
| Para qué sirve | Que las personas encuentren versiones | Desplegar exactamente lo que se probó |

> [!NOTE]
> `latest` no significa «la más reciente»: es solo la etiqueta que se usa cuando no se escribe
> ninguna. Apunta a lo último que alguien publicó **con ese nombre**, que puede ser cualquier cosa.

### Estrategias de etiquetado

Una misma imagen suele publicarse con varias etiquetas a la vez, cada una para un uso:

| Etiqueta | Se mueve | Uso |
|----------|----------|-----|
| `sha-f4a0dab` | No | Saber qué commit hay desplegado; volver atrás con precisión |
| `1.4.2` | No (si el registro tiene [etiquetas inmutables](../glosario/06-publicacion-seguridad.md#etiqueta-inmutable)) | Versión publicada; lo que se despliega en producción |
| `1.4`, `1` | Sí, al publicar un parche | Recibir correcciones sin cambiar la configuración |
| `main`, `develop` | Sí, con cada commit de la rama | Entornos de desarrollo y pruebas |
| `estable`, `latest` | Sí, cuando se decide | Comodidad; nunca como referencia de un despliegue |

## De un commit a un despliegue

En un equipo, las imágenes que se despliegan no se construyen a mano: las produce un pipeline de
integración continua a partir de un commit, siempre con los mismos pasos.

```text
commit ─► pruebas ─► build ─► escaneo ─► etiquetado ─► publicación ─► despliegue
  │          │          │         │            │              │              │
 git       pytest    docker    Trivy     sha-…, 1.4.2     registro     por versión
 push   en contenedor build                + etiquetas OCI               o por digest
```

| Eslabón | Qué garantiza | Si falla | Página |
|---------|---------------|----------|--------|
| Pruebas | El código hace lo que debe | No se construye ni se publica nada | [Lab 02](02-lab-pipeline-de-imagen.md) |
| Build | La imagen sale del commit, en una máquina limpia | No se publica | [Lab 02](02-lab-pipeline-de-imagen.md) |
| Escaneo | No lleva [vulnerabilidades](../glosario/06-publicacion-seguridad.md#cve) conocidas graves con arreglo | No se publica | [Lab 03](03-lab-escaneo-de-vulnerabilidades.md) |
| Imagen segura | Corre sin root y sin [secretos](../glosario/03-datos-red-configuracion.md#secreto) dentro | (Revisión del [Dockerfile](../glosario/02-imagenes.md#dockerfile) y comprobaciones) | [Lab 04](04-lab-usuario-no-privilegiado.md), [Lab 05](05-lab-secretos-en-el-build.md) |
| Etiquetado y publicación | Nombre por versión y por commit, en un registro con acceso controlado | — | [Lab 01](01-lab-registro-y-publicacion.md), [Lab 02](02-lab-pipeline-de-imagen.md) |
| Despliegue | Se ejecuta exactamente lo que pasó los controles | — | M07 |

Cada eslabón termina con un [código de salida](../glosario/05-diagnostico.md#codigo-de-salida): 0 deja pasar al siguiente; cualquier otro para la
cadena. Por eso un pipeline bien ordenado **no puede** publicar una imagen cuyas pruebas o cuyo
escaneo han fallado.

## Trazabilidad: etiquetas OCI

Para saber qué lleva una imagen sin depender de su nombre, se le añaden metadatos dentro, las
**[etiquetas OCI](../glosario/02-imagenes.md#etiqueta-oci)** (*annotations* o *labels*), con nombres estándar:

| Etiqueta | Qué guarda | Ejemplo |
|----------|------------|---------|
| `org.opencontainers.image.revision` | Commit del que se construyó | `f4a0dab684ad72a3e21c195d56bb2a906481b466` |
| `org.opencontainers.image.source` | Repositorio del código | `https://github.com/mi-org/saludos` |
| `org.opencontainers.image.version` | Versión de lo empaquetado | `1.4.2` |
| `org.opencontainers.image.created` | Fecha de construcción | `2026-11-30T21:18:57Z` |
| `org.opencontainers.image.title` | Nombre legible | `saludos` |

Se ponen con `LABEL` en el Dockerfile o con `docker build --label …`, y se leen con
`docker inspect --format '{{json .Config.Labels}}' <imagen>`. En GitHub Actions las genera
`docker/metadata-action` a partir del evento de Git. GHCR, además, usa `source` para enlazar el
paquete con su repositorio.

> [!TIP]
> «¿Qué hay en producción?» tiene respuesta en dos pasos: el digest de la imagen que corre dice qué
> contenido exacto es, y su `org.opencontainers.image.revision` dice de qué commit salió.

## Lo que viene en el módulo

| Página | Qué se practica |
|--------|-----------------|
| [01 — Registro y publicación](01-lab-registro-y-publicacion.md) | Registro privado con autenticación, `login`, `push`, `pull`, digest y [trazabilidad](../glosario/06-publicacion-seguridad.md#trazabilidad) |
| [02 — Pipeline de imagen](02-lab-pipeline-de-imagen.md) | GitHub Actions que prueba, construye, escanea y publica en GHCR |
| [03 — Escaneo de vulnerabilidades](03-lab-escaneo-de-vulnerabilidades.md) | [Trivy](../glosario/06-publicacion-seguridad.md#trivy), lectura del informe y el escaneo como [puerta](../glosario/06-publicacion-seguridad.md#puerta-de-escaneo) |
| [04 — Usuario no privilegiado](04-lab-usuario-no-privilegiado.md) | `USER`, permisos en [volúmenes](../glosario/03-datos-red-configuracion.md#volumen) y solo lectura |
| [05 — Secretos en el build](05-lab-secretos-en-el-build.md) | Por qué un secreto «borrado» sigue en la imagen y cómo evitarlo |
