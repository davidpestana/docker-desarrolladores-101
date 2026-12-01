# Glosario

[← Volver al inicio](../../README.md)

Conceptos del curso, una ficha por término: qué es, cómo aparece en los labs (con sus ficheros,
puertos y comandos), dónde se rompe y en qué páginas lo usas. Cada hoja abre con un mapa de familias
(✔ lo que se usa en el curso, ○ los hermanos que no) y tablas para comparar alternativas. Desde las
páginas de los labs, la primera aparición de cada término enlaza a su ficha.

## Hojas

- [Glosario 1 — Contenedores, imágenes y motor](01-contenedores.md) (M01)
- [Glosario 2 — Construcción de imágenes](02-imagenes.md) (M02)
- [Glosario 3 — Datos, redes y configuración](03-datos-red-configuracion.md) (M03)
- [Glosario 4 — Docker Compose](04-compose.md) (M04)
- [Glosario 5 — Pruebas, diagnóstico y apagado](05-diagnostico.md) (M05)
- [Glosario 6 — Publicación, CI/CD y seguridad](06-publicacion-seguridad.md) (M06)
- [Glosario 7 — Microservicios y orquestación](07-orquestacion.md) (M07)

## Comparaciones

- [Contenedor o máquina virtual](01-contenedores.md#comparacion-contenedor-vm)
- [Qué imagen base elegir: completa, slim, alpine o distroless](02-imagenes.md#comparacion-bases)
- [Etiqueta, ID o digest](02-imagenes.md#comparacion-identidad)
- [Volumen, bind mount o tmpfs](03-datos-red-configuracion.md#comparacion-almacenamiento)
- [En qué red poner un contenedor](03-datos-red-configuracion.md#comparacion-redes)
- [Override, `-f` o perfiles en Compose](04-compose.md#comparacion-variantes)
- [Cómo terminó un contenedor: códigos 0, 1, 137 y 143](05-diagnostico.md#comparacion-codigos)
- [En qué registro publicar](06-publicacion-seguridad.md#comparacion-registros)
- [Qué escáner usar: Trivy, Grype o Docker Scout](06-publicacion-seguridad.md#comparacion-escaneres)
- [Compose o un orquestador: Kubernetes, Swarm o Nomad](07-orquestacion.md#comparacion-orquestadores)

## Índice alfabético

**B**

- [Base de datos de usar y tirar](05-diagnostico.md#bd-usar-y-tirar)
- [Bind mount](03-datos-red-configuracion.md#bind-mount)
- [Build multietapa](02-imagenes.md#build-multietapa)
- [BuildKit](02-imagenes.md#buildkit)

**C**

- [Caché de construcción](02-imagenes.md#cache-de-construccion)
- [Capa](02-imagenes.md#capa)
- [Capa escribible](01-contenedores.md#capa-escribible)
- [Cgroups](01-contenedores.md#cgroups)
- [Cliente Docker](01-contenedores.md#cliente-docker)
- [`CMD` y `ENTRYPOINT`](02-imagenes.md#cmd-entrypoint)
- [Código de salida](05-diagnostico.md#codigo-de-salida)
- [`compose.yaml`](04-compose.md#compose-yaml)
- [Configuración de la imagen](02-imagenes.md#configuracion-de-la-imagen)
- [Contenedor](01-contenedores.md#contenedor)
- [Contenedor sustituible](07-orquestacion.md#contenedor-sustituible)
- [Contexto de construcción](02-imagenes.md#contexto-de-construccion)
- [Contrato (de API)](07-orquestacion.md#contrato)
- [Convención `*_FILE` y `/run/secrets`](03-datos-red-configuracion.md#convencion-file)
- [Credential helper](06-publicacion-seguridad.md#credential-helper)

**D**

- [`depends_on`](04-compose.md#depends-on)
- [Deployment](07-orquestacion.md#deployment)
- [Diagnóstico por evidencias](05-diagnostico.md#diagnostico-por-evidencias)
- [Digest](02-imagenes.md#digest)
- [Distroless](02-imagenes.md#distroless)
- [DNS interno de Docker](03-datos-red-configuracion.md#dns-interno)
- [Doce factores (*twelve-factor app*)](03-datos-red-configuracion.md#doce-factores)
- [Docker Compose](04-compose.md#docker-compose)
- [`docker compose config`](04-compose.md#docker-compose-config)
- [`docker compose run`](04-compose.md#docker-compose-run)
- [`docker exec` / `docker compose exec`](05-diagnostico.md#docker-exec)
- [Docker Hub](06-publicacion-seguridad.md#docker-hub)
- [`docker inspect`](05-diagnostico.md#docker-inspect)
- [`docker login` y `~/.docker/config.json`](06-publicacion-seguridad.md#docker-login)
- [`docker save`](06-publicacion-seguridad.md#docker-save)
- [`docker stats`](05-diagnostico.md#docker-stats)
- [Dockerfile](02-imagenes.md#dockerfile)
- [`.dockerignore`](02-imagenes.md#dockerignore)
- [Dueño de los datos](07-orquestacion.md#dueno-de-los-datos)

**E**

- [Escaneo de vulnerabilidades](06-publicacion-seguridad.md#escaneo)
- [Estado deseado (definición declarativa)](04-compose.md#estado-deseado)
- [Estados del contenedor (ciclo de vida)](01-contenedores.md#estados-del-contenedor)
- [Etiqueta (*tag*)](01-contenedores.md#etiqueta)
- [Etiqueta inmutable o móvil](06-publicacion-seguridad.md#etiqueta-inmutable)
- [Etiqueta OCI (*label*)](02-imagenes.md#etiqueta-oci)
- [Etiqueta y selector (Kubernetes)](07-orquestacion.md#etiqueta-selector)
- [`EXPOSE`](03-datos-red-configuracion.md#expose)

**F**

- [Fichero de entorno (`--env-file`)](03-datos-red-configuracion.md#env-file)
- [Filtro `paths`](06-publicacion-seguridad.md#filtro-paths)
- [Fixture (pytest)](05-diagnostico.md#fixture)
- [Forma exec y forma shell](02-imagenes.md#forma-exec-shell)
- [Fusión de ficheros Compose (`compose.override.yaml`)](04-compose.md#fusion-compose)

**G**

- [GHCR (GitHub Container Registry)](06-publicacion-seguridad.md#ghcr)
- [GitHub Actions y workflow](06-publicacion-seguridad.md#github-actions)
- [`GITHUB_TOKEN`](06-publicacion-seguridad.md#github-token)
- [`.gitignore`](03-datos-red-configuracion.md#gitignore)

**H**

- [Health check (comprobación de salud)](04-compose.md#health-check)
- [Hipótesis](05-diagnostico.md#hipotesis)

**I**

- [ID de imagen](02-imagenes.md#id-de-imagen)
- [`--ignore-unfixed`](06-publicacion-seguridad.md#ignore-unfixed)
- [Imagen](01-contenedores.md#imagen)
- [Imagen base](02-imagenes.md#imagen-base)
- [Iniciado frente a disponible](05-diagnostico.md#iniciado-disponible)
- [`--init`](05-diagnostico.md#init)

**K**

- [kind](07-orquestacion.md#kind)
- [kubectl](07-orquestacion.md#kubectl)
- [Kubernetes](07-orquestacion.md#kubernetes)

**L**

- [`latest`](02-imagenes.md#latest)
- [Logs del contenedor](01-contenedores.md#logs)

**M**

- [Manifiesto (de imagen)](06-publicacion-seguridad.md#manifiesto)
- [Manifiesto (de Kubernetes)](07-orquestacion.md#manifiesto-k8s)
- [Máquina virtual](01-contenedores.md#maquina-virtual)
- [Mínimo privilegio](06-publicacion-seguridad.md#minimo-privilegio)
- [Montaje en solo lectura (`:ro`)](03-datos-red-configuracion.md#solo-lectura)
- [Motor (daemon, `dockerd`)](01-contenedores.md#motor)
- [Mountpoint](03-datos-red-configuracion.md#mountpoint)

**N**

- [Namespaces](01-contenedores.md#namespaces)
- [NodePort](07-orquestacion.md#nodeport)
- [Nodo](07-orquestacion.md#nodo)
- [Nombre completo de una imagen](06-publicacion-seguridad.md#nombre-completo)

**O**

- [Orquestador](07-orquestacion.md#orquestador)

**P**

- [Perfil (`profiles`, `COMPOSE_PROFILES`)](04-compose.md#perfil)
- [`pg_isready`](04-compose.md#pg-isready)
- [PID 1](05-diagnostico.md#pid-1)
- [Pipeline de imagen (CI)](06-publicacion-seguridad.md#pipeline)
- [Plazo de parada](05-diagnostico.md#plazo-de-parada)
- [Pod](07-orquestacion.md#pod)
- [Política de reinicio](05-diagnostico.md#politica-de-reinicio)
- [Precedencia de configuración](03-datos-red-configuracion.md#precedencia)
- [Proyecto Compose](04-compose.md#proyecto-compose)
- [Publicación de puertos (`-p`)](01-contenedores.md#publicacion-de-puertos)
- [Puerta de escaneo](06-publicacion-seguridad.md#puerta-de-escaneo)

**R**

- [`--read-only`](06-publicacion-seguridad.md#read-only)
- [`readinessProbe`](07-orquestacion.md#readiness-probe)
- [Red `bridge` por defecto](03-datos-red-configuracion.md#red-por-defecto)
- [Red definida por el usuario](03-datos-red-configuracion.md#red-definida-por-el-usuario)
- [Red interna (`--internal`)](03-datos-red-configuracion.md#red-interna)
- [Registro](01-contenedores.md#registro)
- [Registro privado](06-publicacion-seguridad.md#registro-privado)
- [ReplicaSet](07-orquestacion.md#replicaset)
- [Rollout (despliegue gradual)](07-orquestacion.md#rollout)

**S**

- [Secreto](03-datos-red-configuracion.md#secreto)
- [Secreto de BuildKit](06-publicacion-seguridad.md#secreto-de-buildkit)
- [Secreto de construcción](06-publicacion-seguridad.md#secreto-de-construccion)
- [Señal (SIGTERM, SIGKILL)](05-diagnostico.md#senal)
- [Service](07-orquestacion.md#service)
- [`service_healthy`](04-compose.md#service-healthy)
- [Servicio (Compose)](04-compose.md#servicio)
- [Severidad](06-publicacion-seguridad.md#severidad)
- [Síntoma](05-diagnostico.md#sintoma)
- [Slim y alpine](02-imagenes.md#slim-alpine)
- [Socket de Docker](01-contenedores.md#socket-de-docker)
- [`start_period`](05-diagnostico.md#start-period)
- [Superficie de ataque](06-publicacion-seguridad.md#superficie-de-ataque)

**T**

- [tmpfs](01-contenedores.md#tmpfs)
- [Trazabilidad](06-publicacion-seguridad.md#trazabilidad)
- [Trivy](06-publicacion-seguridad.md#trivy)

**U**

- [`unhealthy`](05-diagnostico.md#unhealthy)
- [`USER` (usuario no privilegiado)](06-publicacion-seguridad.md#user)

**V**

- [Variable de entorno](01-contenedores.md#variable-de-entorno)
- [`VOLUME` (instrucción)](03-datos-red-configuracion.md#instruccion-volume)
- [Volumen anónimo](03-datos-red-configuracion.md#volumen-anonimo)
- [Volumen con nombre](03-datos-red-configuracion.md#volumen)
- [Vulnerabilidad (CVE)](06-publicacion-seguridad.md#cve)

**W**

- [Whiteout (`.wh.`)](06-publicacion-seguridad.md#whiteout)

## Preguntas frecuentes

**¿Volumen o bind mount?** Volumen con nombre para los datos de la aplicación (una base de datos): lo
gestiona Docker y sobrevive a `docker rm`. Bind mount para lo que tiene que venir de tu carpeta: el
código mientras desarrollas, un fichero de configuración, un secreto. Docker los distingue por lo que
va antes de los dos puntos: un nombre es un volumen; una ruta, un bind mount. Ver
[la comparación](03-datos-red-configuracion.md#comparacion-almacenamiento).

**¿Etiqueta o digest?** La etiqueta (`1.1.0`, `latest`) es un nombre para las personas y se puede
mover; el digest (`@sha256:…`) identifica un contenido exacto y no cambia. Se publica con etiquetas
que digan versión y commit, y se fija la base o se despliega por digest. Ver
[etiqueta, ID o digest](02-imagenes.md#comparacion-identidad).

**¿`latest` es la última versión?** No: es la etiqueta que se usa cuando no se escribe ninguna, y
apunta a lo último que alguien etiquetó así. Ver [`latest`](02-imagenes.md#latest).

**¿Compose o Kubernetes?** Compose para desarrollar, probar y CI: una máquina, un fichero, un
`docker compose up`. Kubernetes para entornos compartidos: varias máquinas, réplicas con reparto,
sustitución de lo que se cae y despliegues sin corte. La imagen es la misma en los dos. Ver
[la comparación](07-orquestacion.md#comparacion-orquestadores).

**¿`CMD` o `ENTRYPOINT`?** `ENTRYPOINT` fija el ejecutable; `CMD` da los argumentos por defecto (o el
comando entero si no hay `ENTRYPOINT`) y se sustituye con lo que escribes tras la imagen en
`docker run`. Los dos, en forma exec. Ver [CMD y ENTRYPOINT](02-imagenes.md#cmd-entrypoint) y
[forma exec y forma shell](02-imagenes.md#forma-exec-shell).

**¿`EXPOSE` o `-p`?** `EXPOSE` solo documenta el puerto en el Dockerfile; `-p anfitrión:contenedor`
lo publica al crear el contenedor. Entre contenedores de la misma red no hace falta ninguno de los
dos. Ver [publicación de puertos](01-contenedores.md#publicacion-de-puertos).

**¿Slim, alpine o distroless?** Slim para la mayoría de aplicaciones Python; alpine si cada
dependencia compilada funciona con musl; distroless para la etapa final de un multietapa con un
binario estático. Ver [la comparación de bases](02-imagenes.md#comparacion-bases).

**¿Contraseña en una variable o en un fichero?** En un fichero montado en solo lectura y una
variable `*_FILE` con su ruta: una variable la enseñan `docker inspect` y `/proc/1/environ`. Ver
[convención `*_FILE`](03-datos-red-configuracion.md#convencion-file). Y en el build, nunca `COPY`,
`ARG` ni `ENV`: [secreto de BuildKit](06-publicacion-seguridad.md#secreto-de-buildkit).

**¿`docker compose restart` o `up -d`?** `restart` reinicia el mismo contenedor con su configuración
antigua; `up -d` lo recrea con lo que dice el fichero (y `up -d --build` si cambió la imagen). Ver
[diagnóstico por evidencias](05-diagnostico.md#diagnostico-por-evidencias).

**¿`depends_on` o health check?** Los dos: `depends_on` a secas solo espera a que la dependencia
arranque; con un `healthcheck` en ella y `condition: service_healthy`, espera a que esté lista. Ver
[`depends_on`](04-compose.md#depends-on) y [health check](04-compose.md#health-check).

**¿Por qué `docker stop` tarda 10 segundos?** Porque SIGTERM no llega a la aplicación (forma shell) o
el PID 1 lo ignora (sin manejador), y Docker espera el plazo antes de enviar SIGKILL: termina con
`137`. Ver [PID 1](05-diagnostico.md#pid-1) y [la tabla de códigos](05-diagnostico.md#comparacion-codigos).

**¿Docker Hub, GHCR o un registro propio?** Docker Hub para imágenes públicas; GHCR si el código está
en GitHub y se publica desde Actions; uno propio (Harbor, el de tu nube) para el control de la
empresa. Ver [en qué registro publicar](06-publicacion-seguridad.md#comparacion-registros).

**¿Un contenedor aislado ya es seguro?** No: sin `USER`, el proceso es root dentro y escribe como root
en lo que se le monte. Ver [mínimo privilegio](06-publicacion-seguridad.md#minimo-privilegio).
