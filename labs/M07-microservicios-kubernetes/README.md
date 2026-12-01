# M07 — Arquitectura de microservicios e introducción a Kubernetes

[← Página anterior](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md) · [Siguiente página →](00-de-compose-a-orquestacion.md)

Hasta aquí la imagen de una API se ha construido, probado, publicado y levantado con sus dependencias en [Docker Compose](../glosario/04-compose.md#docker-compose), todo en una máquina. Este módulo da el último paso del recorrido: mira la aplicación como un conjunto de servicios con responsabilidades y [contratos](../glosario/07-orquestacion.md#contrato), separa lo que es configuración de lo que es estado, y sitúa dónde se queda corto Compose cuando el entorno es compartido y tiene que seguir funcionando aunque falle un contenedor. Ahí entra un [orquestador](../glosario/07-orquestacion.md#orquestador): la misma imagen, desplegada en un [Kubernetes](../glosario/07-orquestacion.md#kubernetes) local con réplicas, un punto de entrada estable y sustitución automática de lo que se cae.

## Qué aprenderás

- Repartir una aplicación en servicios que se hablan por un contrato HTTP y saber qué servicio es [dueño](../glosario/07-orquestacion.md#dueno-de-los-datos) de cada dato.
- Distinguir qué vive en la imagen, qué en la configuración de ejecución y qué en el estado (base de datos o [volumen](../glosario/03-datos-red-configuracion.md#volumen)), y por qué eso hace [sustituibles](../glosario/07-orquestacion.md#contenedor-sustituible) a los contenedores.
- Explicar qué resuelve Compose y qué le falta en un entorno compartido: varias máquinas, réplicas, autorreparación, despliegues sin corte y descubrimiento de servicios.
- Desplegar tu imagen en un Kubernetes local ([kind](../glosario/07-orquestacion.md#kind)) con un [Deployment](../glosario/07-orquestacion.md#deployment) de tres réplicas y un [Service](../glosario/07-orquestacion.md#service), y ver cómo se reparte el tráfico, cómo se sustituye un [Pod](../glosario/07-orquestacion.md#pod) y cómo se escala.
- Traducir lo que ya sabes de Compose a Kubernetes: servicio, puertos, `restart` y `healthcheck`.

## Teoría

### De una máquina a un entorno compartido

| | Docker Compose | Orquestador (Kubernetes) |
|---|----------------|--------------------------|
| Dónde corre | Una máquina, la tuya o la de CI | Un clúster de varias máquinas ([nodos](../glosario/07-orquestacion.md#nodo)) |
| Cómo se arranca | `docker compose up` cuando tú lo lanzas | Declaras un [estado deseado](../glosario/04-compose.md#estado-deseado) y unos controladores lo mantienen siempre |
| Si un contenedor muere | `restart:` lo rearranca en la misma máquina | Se crea otro Pod, en el nodo que tenga hueco |
| Réplicas | Posibles, pero sin reparto de tráfico propio | `replicas: 3` y un Service que reparte entre ellas |
| Actualizar la versión | Para y vuelve a crear | Sustituye los Pods poco a poco, sin dejar de atender |
| Para qué | Desarrollo, pruebas, demos | Entornos compartidos: preproducción, producción |

### Las tres piezas de Kubernetes que usa el lab

| Pieza | Qué es | Equivale en Docker a… |
|-------|--------|------------------------|
| **Pod** | La unidad que se ejecuta: uno (o pocos) contenedores con una IP propia | Un contenedor de `docker run` |
| **Deployment** | Cuántos Pods iguales quieres y con qué plantilla; los recrea si faltan | Un servicio de `compose.yaml` con `restart` y `deploy.replicas` |
| **Service** | Un nombre y un puerto estables delante de los Pods que llevan una etiqueta | Los `ports:` y el nombre del servicio en la red de Compose |

> [!NOTE]
> **La imagen no cambia.** La que construyes con `docker build` es la misma que ejecuta Kubernetes.
> Lo que cambia es quién la arranca y cómo: en Docker, tus comandos o tu `compose.yaml`; en
> Kubernetes, un [manifiesto](../glosario/07-orquestacion.md#manifiesto-k8s) YAML que describe el estado deseado.

> [!IMPORTANT]
> Este módulo usa Kubernetes como desarrollador: desplegar tu imagen y entender las piezas. La
> administración del clúster (instalación, almacenamiento, ingress, permisos, Helm) queda fuera del
> alcance del curso.

## Páginas

<!-- gen:paginas -->
| # | Página | Qué hay |
|---|--------|---------|
| 00 | [De Compose a la orquestación](00-de-compose-a-orquestacion.md) | Servicios con contrato, estado fuera del contenedor y qué resuelve un orquestador que Compose no |
| 01 | [Lab — La imagen en Kubernetes](01-lab-primer-deployment.md) | Cargas la imagen de la API en kind, la despliegas con réplicas, la expones y ves cómo se sustituye un Pod |

→ Empieza por **[00 — De Compose a la orquestación](00-de-compose-a-orquestacion.md)**.
<!-- /gen:paginas -->

## Conclusiones del módulo

### Qué es la orquestación

Un sistema que recibe el **estado deseado** de tu aplicación (qué imagen, cuántas réplicas, cómo se comprueba que está lista, por dónde se accede) y lo mantiene solo: si un Pod desaparece, crea otro; si pides cinco réplicas, arranca dos más; si cambias la configuración, sustituye los Pods de uno en uno.

### Cómo debe ser una aplicación para orquestarla

| Requisito | Por qué |
|-----------|---------|
| Servicios con un contrato HTTP claro y versionado | Se despliegan y se sustituyen por separado sin romper a quien los llama |
| Cada dato con un único servicio dueño | Nadie depende de las tablas de otro servicio |
| Estado fuera del contenedor (base de datos, volumen) | Un Pod se puede borrar en cualquier momento sin perder nada |
| Configuración por variables, no dentro de la imagen | La misma imagen sirve para todos los entornos |
| Una ruta de salud que diga si atiende | El orquestador solo manda tráfico a lo que está listo |

### Dónde se queda corto cada uno

Compose no reparte entre máquinas ni sustituye lo que se cae en otra máquina; Kubernetes no arregla una imagen mal hecha ni un servicio que guarda estado en su propio disco. Lo que has construido en los módulos anteriores (imágenes pequeñas, configuración externa, [comprobación de salud](../glosario/04-compose.md#health-check), [usuario sin privilegios](../glosario/06-publicacion-seguridad.md#user)) es justo lo que un orquestador da por hecho.

### En una frase

> 🔑 La imagen es la misma en Docker y en Kubernetes; lo que añade el orquestador es mantener, solo y en varias máquinas, el estado que tú declaras.
