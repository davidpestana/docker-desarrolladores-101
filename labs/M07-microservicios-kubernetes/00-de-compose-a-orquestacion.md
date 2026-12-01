# De Compose a la orquestación

[← Página anterior](README.md) · [Siguiente página →](01-lab-primer-deployment.md)

Una aplicación de varios servicios funciona en [Compose](../glosario/04-compose.md#docker-compose) en cuanto cada contenedor sabe a quién llamar y dónde guardar sus datos. Llevarla a un entorno que comparte un equipo, o a producción, exige algo más: que los servicios se puedan desplegar por separado, que un contenedor se pueda tirar sin perder nada y que alguien vigile que todo sigue en marcha aunque falle una máquina. Esta página ordena esas tres ideas ([contratos](../glosario/07-orquestacion.md#contrato), estado y [orquestación](../glosario/07-orquestacion.md#orquestador)) y termina con la traducción de lo que ya conoces de Compose a las piezas de [Kubernetes](../glosario/07-orquestacion.md#kubernetes).

## Servicios con responsabilidades y contratos

Partir una aplicación en servicios solo tiene sentido si cada uno tiene **una responsabilidad** clara y los demás le hablan a través de **un contrato**, no de sus detalles internos.

| Idea | Qué significa | Ejemplo |
|------|---------------|---------|
| **Responsabilidad** | Cada servicio resuelve una parte del negocio y puede cambiarse sin tocar el resto | `pedidos` gestiona pedidos; `catalogo` gestiona productos y precios |
| **Contrato** | Lo que un servicio promete a quien le llama: rutas, campos, códigos de respuesta | `GET /v1/productos/42` devuelve `{"id": 42, "precio": 9.95}` o `404` |
| **Versión del contrato** | Un cambio incompatible va en una versión nueva; la antigua sigue mientras alguien la use | `/v1/productos` y `/v2/productos` conviven unos meses |
| **[Dueño](../glosario/07-orquestacion.md#dueno-de-los-datos) de los datos** | Cada dato tiene un único servicio dueño, con su propia base de datos; los demás lo piden por la API | `pedidos` no lee la tabla de precios de `catalogo`: le llama |

La comunicación más habitual entre servicios es **síncrona por HTTP** (un servicio llama y espera la respuesta), como la API y la base de datos de los módulos anteriores. Cuando no hace falta esperar (enviar un correo, recalcular un informe) se usa una **cola de mensajes**; queda fuera de este curso, pero la regla del contrato es la misma: el mensaje tiene un formato acordado y versionado.

> [!WARNING]
> **Compartir la base de datos no es un contrato.** Si dos servicios leen y escriben las mismas
> tablas, cualquier cambio de esquema rompe a los dos a la vez: ya no se pueden desplegar por
> separado y, en la práctica, vuelven a ser uno solo.

## Configuración y estado

En una aplicación de varios servicios conviene separar tres cosas que en un servidor tradicional estaban mezcladas:

| Qué | Dónde vive | Cambia… | En los módulos anteriores |
|-----|-----------|---------|---------------------------|
| **Código y dependencias** | La imagen | Con cada versión que se construye | `docker build`, etiquetas, registro |
| **Configuración** | [Variables de entorno](../glosario/01-contenedores.md#variable-de-entorno), ficheros montados, [secretos](../glosario/03-datos-red-configuracion.md#secreto) | Con cada entorno (desarrollo, pruebas, producción) | `-e`, `env_file`, `environment:` en Compose |
| **Estado** (datos) | Base de datos o [volumen](../glosario/03-datos-red-configuracion.md#volumen), fuera del contenedor | Con cada petición que llega | Volumen de PostgreSQL |

Cuando el estado está fuera, **el contenedor es [sustituible](../glosario/07-orquestacion.md#contenedor-sustituible)**: se puede borrar y crear otro igual en cualquier momento, en la misma máquina o en otra, sin perder nada. Esa propiedad es la que necesita un orquestador para mover, replicar y actualizar contenedores sin pedir permiso.

> [!NOTE]
> **Un contenedor sin estado no significa una aplicación sin estado.** La aplicación guarda sus datos;
> lo que no los guarda es el contenedor de la API, que los delega en la base de datos. La base de
> datos sí tiene estado, y por eso en un entorno real se trata aparte (servicio gestionado o
> almacenamiento persistente).

## Qué resuelve Compose y qué le falta

Compose describe la aplicación entera en un fichero y la levanta con un `docker compose up`: servicios, redes, volúmenes, orden de arranque por salud. Para desarrollar y para probar en CI es justo lo que hace falta. Pero todo ocurre **en una máquina** y **cuando alguien lo lanza**.

Un entorno compartido (el de preproducción de un equipo, o producción) pide cosas que Compose no da:

| Necesidad | Con Compose | Con un orquestador |
|-----------|-------------|---------------------|
| **Varias máquinas** | Una sola; si se apaga, se apaga todo | Un clúster de [nodos](../glosario/07-orquestacion.md#nodo); el trabajo se reparte entre ellos |
| **Réplicas con reparto** | Se pueden arrancar varias copias, pero el reparto de tráfico lo montas tú | Varias réplicas y un punto de entrada que reparte entre las que están listas |
| **Autorreparación** | `restart:` rearranca el contenedor en la misma máquina | Si falta un [Pod](../glosario/07-orquestacion.md#pod) (o un nodo entero), se crea otro donde haya hueco |
| **Despliegues sin corte** | Al cambiar la imagen, se para y se vuelve a crear | [Sustitución gradual](../glosario/07-orquestacion.md#rollout): los nuevos entran cuando están listos y los viejos salen después |
| **Descubrimiento** | Nombre del servicio en la red de Compose, en esa máquina | Nombre estable para todo el clúster, aunque los Pods cambien de IP |

Un **orquestador** es el sistema que cubre esa tabla. Se le entrega el **[estado deseado](../glosario/04-compose.md#estado-deseado)** («tres copias de esta imagen, accesibles en este puerto, listas cuando `/salud` responda») y sus controladores comparan continuamente lo que hay con lo que se ha pedido, y corrigen la diferencia.

```text
  Tú declaras            El orquestador compara             y corrige
  ──────────────         ───────────────────────            ──────────────────
  replicas: 3      ─▶    hay 2 Pods listos (uno ha muerto) ─▶  crea 1 Pod nuevo
```

Kubernetes es el orquestador de referencia; existen otros (Docker Swarm, Nomad, servicios gestionados de cada nube), pero los conceptos son los mismos.

## De Compose a Kubernetes

Las piezas de Kubernetes que usa un desarrollador tienen su equivalente en lo que ya escribes en un `compose.yaml`:

| En `compose.yaml` | En Kubernetes | Qué cambia |
|-------------------|---------------|------------|
| Un servicio (`services: api:`) | **[Deployment](../glosario/07-orquestacion.md#deployment)** (cuántas copias y con qué plantilla) + **[Service](../glosario/07-orquestacion.md#service)** (cómo se llega a ellas) | Lo que Compose junta en un bloque, Kubernetes lo separa en dos objetos |
| Un contenedor en marcha | **Pod** | El Pod tiene su propia IP y un nombre que cambia cada vez que se recrea |
| `image:` | `image:` en la plantilla del Pod | Igual: la misma imagen |
| `environment:` | `env:` en la plantilla del Pod | Igual: configuración de ejecución, fuera de la imagen |
| `ports: ["8071:8000"]` | **Service** (`port`, `targetPort`, `nodePort`) | El puerto se publica una vez para todas las réplicas, no para cada contenedor |
| `restart: unless-stopped` | El controlador del Deployment | No rearranca «el mismo» contenedor: crea otro Pod si falta |
| `healthcheck:` | **[Probes](../glosario/07-orquestacion.md#readiness-probe)** (`readinessProbe`, `livenessProbe`) | La de *readiness* decide si el Pod recibe tráfico |
| `deploy: replicas: 3` | `replicas: 3` | Además, un Service reparte entre ellas |
| Nombre del servicio en la red | Nombre del Service en el clúster | Estable aunque los Pods cambien |

> [!TIP]
> Leer la tabla de derecha a izquierda ayuda al principio: un **Deployment** es «el servicio de
> Compose con su `restart` y sus réplicas», y un **Service** es «el nombre y los `ports` de ese
> servicio».

### Las tres piezas, en una imagen

```text
                         Service «saludos»  (nombre y puerto estables)
                         selector: app=saludos
                         ┌──────────┼──────────┐
                         ▼          ▼          ▼
                       Pod        Pod        Pod      ← los crea y vigila el Deployment
                     app=saludos app=saludos app=saludos   (replicas: 3, image: saludos:m07)
```

- El **Deployment** guarda la plantilla del Pod (imagen, variables, probes) y el número de réplicas; si hay menos Pods de los pedidos, crea los que faltan.
- Cada **Pod** lleva una **etiqueta** (`app=saludos`).
- El **Service** no conoce los Pods por su nombre: reparte entre todos los que llevan su etiqueta y están listos. Por eso un Pod puede desaparecer y otro ocupar su sitio sin que quien llama note nada.

### Qué se queda fuera

Este curso usa Kubernetes como desarrollador: desplegar una imagen propia y entender las piezas. La administración del clúster (instalarlo, almacenamiento persistente, ingress, usuarios y permisos, Helm) queda fuera de su alcance. El clúster del lab es **[kind](../glosario/07-orquestacion.md#kind)**: Kubernetes dentro de un contenedor Docker, de un solo nodo, pensado para desarrollar y probar en local.
