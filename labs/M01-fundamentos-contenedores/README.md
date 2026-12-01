# M01 — Fundamentos y puesta en marcha

[← Página anterior](../../README.md) · [Siguiente página →](00-contenedores-e-imagenes.md)

Antes de escribir un [Dockerfile](../glosario/02-imagenes.md#dockerfile) hay que saber qué es lo que Docker pone en marcha. Este módulo cuenta qué es un [contenedor](../glosario/01-contenedores.md#contenedor) y en qué se diferencia de una [máquina virtual](../glosario/01-contenedores.md#maquina-virtual), qué papel tienen la [imagen](../glosario/01-contenedores.md#imagen), el contenedor, el [registro](../glosario/01-contenedores.md#registro) y el [motor](../glosario/01-contenedores.md#motor), y cómo se maneja un servicio contenerizado de principio a fin: crearlo, arrancarlo, detenerlo, inspeccionarlo, eliminarlo, [publicar su puerto](../glosario/01-contenedores.md#publicacion-de-puertos), configurarlo con [variables de entorno](../glosario/01-contenedores.md#variable-de-entorno) y leer sus [logs](../glosario/01-contenedores.md#logs). Todo con imágenes que ya existen: construir las propias llega en el M02.

## Qué aprenderás

- Comprobar que el entorno Docker funciona y distinguir qué responde el [cliente](../glosario/01-contenedores.md#cliente-docker) y qué responde el motor.
- Seguir un contenedor por todos sus estados (`Created`, `Up`, `Exited`) y saber qué cambia y qué se conserva en cada uno.
- Predecir qué datos sobreviven a detener un contenedor y cuáles se pierden al eliminarlo.
- Arrancar un servicio web de una imagen pública, publicar su puerto y cambiar su comportamiento con variables de entorno sin reconstruir la imagen.
- Consultar los procesos, la configuración y los logs de un contenedor para saber qué está haciendo.

## Teoría

### Las cuatro piezas

| Pieza | Qué es | Analogía de desarrollador | Comando para verla |
|-------|--------|---------------------------|--------------------|
| **Imagen** | Plantilla de solo lectura: sistema de ficheros + [configuración de arranque](../glosario/02-imagenes.md#configuracion-de-la-imagen) | El binario compilado o el paquete que se distribuye | `docker images` |
| **Contenedor** | Una ejecución de una imagen: proceso aislado + [capa escribible](../glosario/01-contenedores.md#capa-escribible) propia | El proceso en marcha que lanzas a partir del binario | `docker ps -a` |
| **Registro** | Servidor del que se descargan y al que se suben imágenes ([Docker Hub](../glosario/06-publicacion-seguridad.md#docker-hub), [GHCR](../glosario/06-publicacion-seguridad.md#ghcr)) | El repositorio de paquetes (PyPI, npm, Maven Central) | `docker pull` / `docker push` |
| **Motor** (daemon `dockerd`) | Servicio que crea y vigila los contenedores; el cliente `docker` solo le habla por una API | El servidor; `docker` es su cliente de línea de comandos | `docker version` (sección `Server`) |

```text
 tú ──► cliente docker ──API──► motor (dockerd) ──► contenedores
                                   │
                                   └──pull/push──► registro (Docker Hub, GHCR…)
```

### Contenedor frente a máquina virtual

| | Máquina virtual | Contenedor |
|---|---|---|
| Qué arranca | Un sistema operativo completo, con su kernel | Un proceso (o unos pocos) del sistema anfitrión |
| Kernel | Propio | Compartido con el anfitrión |
| Aislamiento | Hipervisor | *[Namespaces](../glosario/01-contenedores.md#namespaces)* (qué ve el proceso) y *[cgroups](../glosario/01-contenedores.md#cgroups)* (cuánto puede gastar) |
| Arranque | Lo que tarda en arrancar un sistema | Lo que tarda en arrancar el proceso |
| Tamaño típico | Gigabytes | De kilobytes (`hello-world`) a cientos de megabytes |

> [!NOTE]
> «La imagen se ejecuta» es una forma de hablar que confunde. Lo que se ejecuta es un **contenedor**, que es una instancia de la imagen. De una imagen salen tantos contenedores como quieras, cada uno con su estado y sus ficheros; borrar un contenedor no toca la imagen, y la imagen no cambia por lo que hagan sus contenedores.

### Un contenedor se configura al crearlo

Los puertos publicados, las variables de entorno y el nombre se fijan cuando se crea el contenedor (`docker create` o `docker run`). Detenerlo y arrancarlo no los cambia: para cambiar un parámetro de ejecución se elimina el contenedor y se crea otro con los nuevos valores. La imagen no se toca, por eso no hace falta reconstruir nada.

## Páginas

<!-- gen:paginas -->
| # | Página | Qué hay |
|---|--------|---------|
| 00 | [Contenedores e imágenes](00-contenedores-e-imagenes.md) | Contenedor frente a máquina virtual; imagen, contenedor, registro y motor, y cómo se relacionan |
| 01 | [Lab — Preparar el entorno](01-lab-preparar-el-entorno.md) | Abres el Codespace, distingues cliente y motor Docker y ejecutas tu primer contenedor |
| 02 | [Ciclo de vida de un contenedor](02-ciclo-de-vida-de-un-contenedor.md) | Demostración: un servidor web creado, arrancado, detenido, [inspeccionado](../glosario/05-diagnostico.md#docker-inspect) y eliminado |
| 03 | [Lab — Qué se pierde al eliminar un contenedor](03-lab-ciclo-de-vida.md) | Escribes datos dentro de un contenedor, lo detienes, lo eliminas y compruebas qué sobrevive |
| 04 | [Lab — Puertos, variables y logs](04-lab-puertos-variables-y-logs.md) | Publicas un servicio web, cambias su comportamiento con variables sin reconstruir y sigues sus logs |

→ Empieza por **[00 — Contenedores e imágenes](00-contenedores-e-imagenes.md)**.
<!-- /gen:paginas -->

## Conclusiones del módulo

| Idea | Dónde la has visto |
|------|--------------------|
| El cliente `docker` y el motor son programas distintos que hablan por una API | 01: `docker version` responde con dos secciones; sin motor, solo responde el cliente |
| Un contenedor es una instancia de una imagen, con estado propio | 01: dos `docker run` de `hello-world` dejan dos contenedores y una sola imagen |
| Un contenedor pasa por `Created`, `Up` y `Exited`; al rearrancar es el mismo contenedor con un proceso nuevo | 02: mismo ID, PID distinto tras `stop` + `start` |
| Lo que se escribe dentro de un contenedor vive en su capa escribible y muere con él | 03: `docker diff` lo muestra, sobrevive a `stop`, desaparece con `rm` |
| Puertos y variables se fijan al crear; se cambian recreando, sin reconstruir | 04: el mismo servicio en otro puerto interno y con otros logs con solo cambiar `-e` y `-p` |

> 🔑 Una imagen es lo que se distribuye; un contenedor es una ejecución desechable de ella, configurada al crearla. Lo que deba sobrevivir al contenedor tiene que vivir fuera de él.
