# M04 — Aplicaciones de varios servicios con Docker Compose

[← Página anterior](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [Siguiente página →](00-de-comandos-a-compose.md)

Una API casi nunca va sola: necesita su base de datos y, a menudo, alguna herramienta alrededor. Con
`docker run` eso son varios comandos largos que hay que lanzar en orden, con la misma red, los mismos
nombres y las mismas variables, y que cada compañero acaba escribiendo a su manera. Este módulo
describe esa aplicación en un fichero **[Compose](../glosario/04-compose.md#docker-compose)** que se versiona con el código: servicios, imágenes,
builds, redes y [volúmenes](../glosario/03-datos-red-configuracion.md#volumen) en un solo sitio, un arranque que espera a que la base de datos esté sana,
una configuración de desarrollo separada de la de entrega y servicios auxiliares que solo arrancan
cuando alguien los pide.

## Qué aprenderás

- Traducir los `docker run` de tu aplicación a un `compose.yaml` y leer el [modelo completo](../glosario/04-compose.md#docker-compose-config) que Compose saca de él.
- Levantar, consultar, parar y destruir el conjunto con un comando por acción, sabiendo qué datos sobreviven a cada uno.
- Hacer que la API espere a una base de datos **lista**, no solo arrancada, con un [health check](../glosario/04-compose.md#health-check) que pruebe lo que de verdad usa la API.
- Separar lo que se entrega de lo que solo necesitas al programar (código montado, recarga, variables de desarrollo) sin duplicar el fichero.
- Dejar fuera del arranque normal las herramientas opcionales y activarlas con un [perfil](../glosario/04-compose.md#perfil).

## Teoría

### Del comando al fichero

`docker compose` lee un fichero YAML (por defecto `compose.yaml` en la carpeta actual) y crea con él
un **proyecto**: un conjunto de contenedores, redes y volúmenes con el mismo prefijo. El fichero no
describe pasos, describe el **[estado deseado](../glosario/04-compose.md#estado-deseado)**; Compose compara lo que hay con lo que pide el fichero
y solo crea o recrea lo que ha cambiado.

| Con `docker run` | En `compose.yaml` |
|------------------|-------------------|
| `docker build -t mensajes:v1 .` | `build: .` + `image: mensajes:v1` |
| `docker run --name api … mensajes:v1` | un servicio `api:` con `image:` |
| `-p 8041:8000` | `ports: ["8041:8000"]` |
| `-e DATABASE_URL=…` | `environment:` |
| `docker network create red` + `--network red` | `networks:` (o la red `default` que Compose crea sola) |
| `docker volume create datos` + `-v datos:/ruta` | `volumes:` arriba del todo y en el servicio |
| Lanzar primero la base de datos | `depends_on:` |

### Nombres de lo que crea Compose

| Pieza | Nombre | Ejemplo (carpeta `M04-01-primer-compose`) |
|-------|--------|-------------------------------------------|
| Proyecto | nombre de la carpeta, en minúsculas (o `name:` / `-p`) | `m04-01-primer-compose` |
| Contenedor | `<proyecto>-<servicio>-<n>` | `m04-01-primer-compose-db-1` |
| Red | `<proyecto>_<red>` | `m04-01-primer-compose_default` |
| Volumen | `<proyecto>_<volumen>` | `m04-01-primer-compose_datos` |

Dentro de la red del proyecto, cada servicio se encuentra por el **[nombre del servicio](../glosario/04-compose.md#servicio)** (`db`), no por
el del contenedor.

### Ciclo de vida del conjunto

| Comando | Contenedores | Red | Volúmenes con nombre |
|---------|--------------|-----|----------------------|
| `docker compose up -d` | crea o recrea lo que ha cambiado y arranca | crea | crea |
| `docker compose stop` / `start` | para / arranca los mismos | se queda | se quedan |
| `docker compose down` | elimina | elimina | **se quedan** |
| `docker compose down -v` | elimina | elimina | **elimina** (se pierden los datos) |

> [!IMPORTANT]
> **Arrancado no es lo mismo que listo.** `depends_on` a secas solo espera a que el contenedor de la
> base de datos haya arrancado, no a que acepte conexiones. Para esperar a que esté lista hace falta un
> `healthcheck` en la base de datos y `condition: service_healthy` en quien depende de ella.

### Varios ficheros y perfiles

| Mecanismo | Para qué | Cómo se activa |
|-----------|----------|----------------|
| `compose.override.yaml` | Cambios de desarrollo encima del fichero base (código montado, recarga, variables) | Solo con estar en la carpeta: `docker compose up` lo [fusiona](../glosario/04-compose.md#fusion-compose) |
| `-f compose.yaml` | Usar solo los ficheros que nombras (por ejemplo, la versión de entrega) | Explícito en cada comando |
| `profiles: [nombre]` | Servicios opcionales que no arrancan por defecto | `--profile nombre`, `COMPOSE_PROFILES=nombre` o nombrar el servicio |

> [!NOTE]
> `docker compose config` muestra el resultado final de todo esto: el modelo completo, con los
> ficheros fusionados, los valores por defecto rellenados y los perfiles aplicados. Ante la duda de
> «qué va a arrancar», es lo primero que se mira.

## Páginas

<!-- gen:paginas -->
| # | Página | Qué hay |
|---|--------|---------|
| 00 | [De comandos a Compose](00-de-comandos-a-compose.md) | Demostración: tres docker run largos convertidos en un compose.yaml de una página |
| 01 | [Lab — Primer compose.yaml](01-lab-primer-compose.md) | API y base de datos con build, red y volumen; up, ps, logs, down y down -v |
| 02 | [Lab — Dependencias y health checks](02-lab-dependencias-y-healthchecks.md) | La API arranca antes que la base de datos y falla; lo resuelves con healthcheck y [depends_on](../glosario/04-compose.md#depends-on) |
| 03 | [Lab — Compose para desarrollo](03-lab-compose-para-desarrollo.md) | Un compose.override.yaml añade código montado y recarga sin tocar el fichero base |
| 04 | [Lab — Servicios opcionales con perfiles](04-lab-perfiles.md) | API, base de datos y un servicio auxiliar que solo arranca cuando pides su perfil |

→ Empieza por **[00 — De comandos a Compose](00-de-comandos-a-compose.md)**.
<!-- /gen:paginas -->

## Conclusiones del módulo

### Qué es Compose

Un fichero que describe una aplicación de varios servicios (qué imagen o build, qué puertos, qué
variables, qué red, qué volúmenes, en qué orden) y una herramienta que lleva el Docker real a ese
estado. Sustituye la lista de comandos que cada uno recordaba a su manera por algo que se versiona y
se revisa como el código.

### Cómo debe ser

| Requisito | Dónde lo has visto |
|-----------|--------------------|
| Un solo fichero base con todo lo que necesita la aplicación | [01](01-lab-primer-compose.md): API, base de datos, red y volumen con nombre |
| Arranque que espera a que las dependencias estén **listas** | [02](02-lab-dependencias-y-healthchecks.md): `healthcheck` con `pg_isready -h localhost` + `service_healthy` |
| Lo de desarrollo, aparte y sin tocar la versión de entrega | [03](03-lab-compose-para-desarrollo.md): `compose.override.yaml` con [bind mount](../glosario/03-datos-red-configuracion.md#bind-mount) y `flask --debug` |
| Las herramientas opcionales fuera del arranque normal | [04](04-lab-perfiles.md): Adminer en el perfil `herramientas` |

### Dónde se rompe

| Fallo | Qué provoca |
|-------|-------------|
| `down -v` sin pensarlo | Se borran los volúmenes del proyecto y con ellos los datos |
| `depends_on` sin condición | La API arranca contra una base de datos que aún no acepta conexiones y termina con error |
| Health check que no prueba lo que usa la API | La base de datos sale `healthy` antes de escuchar por la red |
| Editar el código con el override activo y entregar sin reconstruir | La imagen de entrega sigue con el código viejo |
| `down` sin el perfil | Los servicios del perfil siguen vivos y la red no se puede borrar |

### En una frase

> 🔑 Compose convierte «los comandos que hay que saberse» en un fichero que describe la aplicación entera; lo difícil no es escribirlo, sino que diga **cuándo** está lista cada pieza y **qué** se entrega frente a qué es solo para desarrollar.
