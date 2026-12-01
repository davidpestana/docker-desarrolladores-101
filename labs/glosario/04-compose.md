# Glosario 4 — Docker Compose

[← Hoja anterior](03-datos-red-configuracion.md) · [Índice del glosario](README.md) · [Siguiente hoja →](05-diagnostico.md)

Conceptos para describir una aplicación de varios servicios en un fichero: el proyecto, los
servicios, el estado deseado, el arranque ordenado por salud, la fusión de ficheros para desarrollo y
los perfiles. Se presentan en M04 y se usan en M05 (pruebas y diagnóstico) y M07 (el paso a Kubernetes).

---

<a id="mapa"></a>
## 1. El mapa de familias

✔ = lo usas en el curso · ○ = hermano que no usamos, para que sepas que existe y cuándo se elige.

```text
Levantar una aplicación de varios contenedores
├── En una máquina
│   ├── ✔ docker run sueltos (un comando por pieza) ...... M03, M04-00
│   ├── ✔ Docker Compose (un fichero, un proyecto) ....... M04, M05
│   └── ○ Dev Containers (el entorno de desarrollo descrito en .devcontainer/)
└── En un clúster (hoja 7)
    ├── ✔ Kubernetes ..................................... M07
    └── ○ Docker Swarm (usa el mismo formato de Compose)

Adaptar un compose.yaml sin copiarlo
├── ✔ compose.override.yaml (se fusiona solo) .......... M04-03
├── ✔ -f compose.yaml [-f otro.yaml] (explícito) ....... M04-03, M05
├── ✔ profiles: (servicios opcionales) ................. M04-04
├── ✔ Variables con valor por defecto ${PUERTO_API:-8041} ... M04-01
└── ○ include: / extends: (reutilizar trozos de otros ficheros)
```

<a id="comparacion-variantes"></a>
### Comparación: override, `-f` o perfiles

| | ✔ `compose.override.yaml` | ✔ `-f compose.yaml` | ✔ Perfiles |
|--|--|--|--|
| **Cómo funciona** | Compose lo fusiona encima del base solo con estar en la carpeta | Usa únicamente los ficheros que nombras, en orden | Un servicio con `profiles:` no arranca hasta que se activa su perfil |
| **Cuándo se elige** | Cambios de desarrollo: código montado, recarga, variables | Comprobar la versión de entrega o combinar ficheros por entorno (`compose.ci.yaml`) | Herramientas o tareas opcionales: Adminer, carga de datos |
| **Qué cuesta** | Se aplica sin que lo pidas: puedes creer que pruebas la entrega | Escribirlo en cada comando | Hay que pedirlo también al apagar (`--profile '*'`) |
| **En el curso** | `flask --debug` y `.:/app` en M04-03 | `docker compose -f compose.yaml up -d --build` en M04-03 | `adminer` en `herramientas`, `semilla` en `datos` (M04-04) |

---

## 2. Los conceptos

<a id="docker-compose"></a>
### Docker Compose

**Qué es:** la herramienta (`docker compose`) que crea y gestiona una aplicación de varios
contenedores a partir de un fichero YAML: servicios, imágenes o builds, puertos, variables, redes y
volúmenes en un solo sitio, versionado con el código.

**En el curso:** M04-00 convierte tres `docker run` largos de la API de mensajes y su PostgreSQL en un
`compose.yaml` de una página (`"8040:8000"`); desde ahí, todo M04 y M05.

**Dónde se rompe:** cree que «arrancado» es «listo» (`depends_on` sin condición) y aplica los cambios
solo cuando recrea: `docker compose restart` no los aplica, `up -d` sí (M05-02).

**Lo usas en:** <!--usos:docker-compose-->[01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [M04](../M04-docker-compose/README.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md) · [01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [02-lab](../M04-docker-compose/02-lab-dependencias-y-healthchecks.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [04-lab](../M04-docker-compose/04-lab-perfiles.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [01-lab](../M05-desarrollo-pruebas-diagnostico/01-lab-pruebas-en-contenedores.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md) · [04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md) · [M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [`compose.yaml`](#compose-yaml), [proyecto Compose](#proyecto-compose), [Compose o Kubernetes](07-orquestacion.md#comparacion-orquestadores)

<a id="compose-yaml"></a>
### `compose.yaml`

**Qué es:** el fichero que describe servicios, redes y volúmenes de una aplicación. Es el nombre por
defecto que busca `docker compose` en la carpeta actual.

**En el curso:** el de M04-01 escrito desde cero: `api` con `build: .` e `image: mensajes:m04-01`,
`db` con `postgres:16-alpine`, la red `interna` y el volumen `datos`.

**Dónde se rompe:** escribir lo de desarrollo en el fichero base: en el reto de M04-03, el `5432`
queda publicado también en entrega.

**Lo usas en:** <!--usos:compose-yaml-->[04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md) · [02-lab](../M03-persistencia-redes-configuracion/02-lab-bind-mount-para-desarrollar.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md)<!--/usos-->

Relacionado: [fusión de ficheros](#fusion-compose), [`docker compose config`](#docker-compose-config)

<a id="estado-deseado"></a>
### Estado deseado (definición declarativa)

**Qué es:** describir **qué** debe existir en lugar de los pasos para llegar. La herramienta compara
lo que hay con lo que pide el fichero y solo crea o recrea lo que ha cambiado; un orquestador,
además, lo vigila y lo corrige siempre.

**En el curso:** `docker compose up -d` solo recrea los servicios cuyo modelo cambió (M04); en M07,
`replicas: 3` y el Deployment crea un Pod nuevo cuando borras uno.

**Dónde se rompe:** cambiar el sistema a mano y no el fichero: tras `kubectl scale --replicas=5`, un
`kubectl apply` vuelve a las réplicas del fichero (M07-01).

**Lo usas en:** <!--usos:estado-deseado-->[M04](../M04-docker-compose/README.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md) · [M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [orquestador](07-orquestacion.md#orquestador), [Deployment](07-orquestacion.md#deployment)

<a id="servicio"></a>
### Servicio (Compose)

**Qué es:** cada entrada de `services:`: uno o varios contenedores iguales con su imagen o build,
puertos, variables y volúmenes. Su nombre es también su nombre DNS en la red del proyecto.

**En el curso:** `api` y `db` en todos los labs de M04 y M05; la API se conecta a `db:5432` por
`DATABASE_URL`, no a la IP.

**Dónde se rompe:** usar el nombre del contenedor (`m04-01-primer-compose-db-1`) o un nombre que no
existe (`DB_HOST: postgres` en M05-02) en lugar del nombre del servicio.

**Lo usas en:** <!--usos:servicio-->[M04](../M04-docker-compose/README.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md) · [01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [04-lab](../M04-docker-compose/04-lab-perfiles.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [DNS interno](03-datos-red-configuracion.md#dns-interno), [Service de Kubernetes](07-orquestacion.md#service)

<a id="proyecto-compose"></a>
### Proyecto Compose

**Qué es:** el conjunto de contenedores, redes y volúmenes que nacen de un fichero y comparten un
prefijo: el nombre de la carpeta en minúsculas, `name:` en el fichero o `-p`. Contenedores
`<proyecto>-<servicio>-<n>`, redes y volúmenes `<proyecto>_<nombre>`.

**En el curso:** `m04-01-primer-compose`, con `m04-01-primer-compose-api-1`,
`m04-01-primer-compose_interna` y `m04-01-primer-compose_datos` (M04-01).

**Dónde se rompe:** dos proyectos con el mismo puerto publicado: `port is already allocated` (reto de
M04-01); `docker compose ps` sin `-a` tras `stop` sale vacío aunque los contenedores existen.

**Lo usas en:** <!--usos:proyecto-compose-->[01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [01-lab](../M05-desarrollo-pruebas-diagnostico/01-lab-pruebas-en-contenedores.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [`docker compose down`](#docker-compose), [volumen con nombre](03-datos-red-configuracion.md#volumen)

<a id="depends-on"></a>
### `depends_on`

**Qué es:** el orden de arranque entre servicios. A secas equivale a `condition: service_started`:
espera a que el contenedor de la dependencia arranque, no a que esté listo.

**En el curso:** en M04-02 la base de datos carga datos durante unos 10 segundos; con `depends_on` a
secas la API termina con `Exited (1)` y `Connection refused`.

**Dónde se rompe:** «a veces funciona»: el segundo `up` arranca bien porque la base de datos ya existía,
y el fallo aparece en CI o en el entorno de otro. Usar `restart` como sustituto: 7 reinicios y logs
llenos de errores.

**Lo usas en:** <!--usos:depends-on-->[M04](../M04-docker-compose/README.md)<!--/usos-->

Relacionado: [`service_healthy`](#service-healthy), [health check](#health-check)

<a id="health-check"></a>
### Health check (comprobación de salud)

**Qué es:** un comando que Docker ejecuta dentro del contenedor cada `interval`; si termina con código
0, pasa. Con él el contenedor tiene estado de salud: `starting`, `healthy` o `unhealthy`. Se declara
con `healthcheck:` en Compose o `HEALTHCHECK` en el Dockerfile.

**En el curso:** `pg_isready -h localhost` cada 2 s en la `db` de M04-02; en M05-03,
`python comprobar_salud.py` contra `/salud`, que comprueba el arranque y la base de datos.

**Cómo funciona por dentro:** en M05-03, `interval: 5s` × `retries: 3` → `unhealthy` unos 15 s
después de caer la base de datos; `start_period: 30s` para una API que tarda 20 s en arrancar. En
M04-02, `interval: 2s` × `retries: 30` = 60 s de margen frente a unos 11 s reales.

**Dónde se rompe:** prueba algo distinto de lo que usa el consumidor (`pg_isready` por socket local
sale `healthy` antes de escuchar por TCP); comando que no existe en la imagen (`curl`: `unhealthy`
permanente); y esperar que Docker reinicie un `unhealthy`: solo lo marca.

**Lo usas en:** <!--usos:health-check-->[04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [M04](../M04-docker-compose/README.md) · [02-lab](../M04-docker-compose/02-lab-dependencias-y-healthchecks.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [04-lab](../M04-docker-compose/04-lab-perfiles.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md) · [M07](../M07-microservicios-kubernetes/README.md)<!--/usos-->

Relacionado: [iniciado o disponible](05-diagnostico.md#iniciado-disponible), [`readinessProbe`](07-orquestacion.md#readiness-probe), [`start_period`](05-diagnostico.md#start-period)

<a id="service-healthy"></a>
### `service_healthy`

**Qué es:** la condición de `depends_on` que espera a que el health check de la dependencia pase antes
de arrancar a quien depende de ella.

**En el curso:** `depends_on: db: condition: service_healthy` en la `api` de M04-02; en M05-03, el
servicio `informe` espera así a que la API esté `healthy`.

**Dónde se rompe:** sin health check en la dependencia no hay nada que esperar; con `depends_on`
simple, `informe` sale con `Exited (1)` y `HTTP Error 503` (M05-03). Ordena el arranque, pero no
protege de una caída posterior.

**Lo usas en:** <!--usos:service-healthy-->[02-lab](../M04-docker-compose/02-lab-dependencias-y-healthchecks.md)<!--/usos-->

Relacionado: [`depends_on`](#depends-on), [health check](#health-check)

<a id="pg-isready"></a>
### `pg_isready`

**Qué es:** la utilidad de PostgreSQL que dice si el servidor acepta conexiones (código 0) o no. Viene
en la imagen `postgres`, así que sirve como comando de health check.

**En el curso:** `pg_isready -h localhost` en M04-02; `pg_isready … no response` como evidencia de un
contenedor en otra red en M03-03.

**Dónde se rompe:** sin `-h localhost` comprueba el socket local (`/run/postgresql:5432`), que responde
antes que el puerto TCP que usa la API.

**Lo usas en:** [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md) · [M04](../M04-docker-compose/README.md) · [02-lab](../M04-docker-compose/02-lab-dependencias-y-healthchecks.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md)

Relacionado: [health check](#health-check)

<a id="fusion-compose"></a>
### Fusión de ficheros Compose (`compose.override.yaml`)

**Qué es:** la combinación de varios ficheros en un solo modelo, en orden: cada uno modifica el
anterior. Sin `-f`, Compose lee `compose.yaml` y, si existe, `compose.override.yaml` encima. Los
escalares se sustituyen, los mapas se mezclan por clave y las listas se suman.

**En el curso:** en M04-03 el override solo trae `command: flask --debug`, `APP_ENTORNO=desarrollo` y
el bind mount `.:/app`; el base sigue siendo la entrega con gunicorn.

**Dónde se rompe:** esperar que un override sustituya una lista: `8043` y `8143` publicados a la vez;
probar solo en modo desarrollo y entregar una imagen con código viejo.

**Lo usas en:** <!--usos:fusion-compose-->[M04](../M04-docker-compose/README.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md)<!--/usos-->

Relacionado: [comparación override, `-f` o perfiles](#comparacion-variantes), [`docker compose config`](#docker-compose-config), [bind mount](03-datos-red-configuracion.md#bind-mount)

<a id="perfil"></a>
### Perfil (`profiles`, `COMPOSE_PROFILES`)

**Qué es:** una etiqueta que deja un servicio fuera del arranque normal hasta que se activa con
`--profile nombre`, con la variable `COMPOSE_PROFILES` o nombrando el servicio en el comando.

**En el curso:** `adminer` (`adminer:5`) en el perfil `herramientas` y `semilla` en `datos` (M04-04);
`api` y `db`, sin perfil, arrancan siempre.

**Dónde se rompe:** `down` sin el perfil: `adminer` sigue `Up` y la red da `Resource is still in use`
(se apaga con `docker compose --profile '*' down -v`); `up adminer` arranca también `db` aunque no lo
esperes; una tarea no idempotente duplica filas en cada `run`.

**Lo usas en:** <!--usos:perfil-->[M04](../M04-docker-compose/README.md) · [04-lab](../M04-docker-compose/04-lab-perfiles.md)<!--/usos-->

Relacionado: [`docker compose run`](#docker-compose-run), [comparación override, `-f` o perfiles](#comparacion-variantes)

<a id="docker-compose-config"></a>
### `docker compose config`

**Qué es:** el comando que muestra el modelo final: ficheros fusionados, valores por defecto
rellenados, variables sustituidas y perfiles aplicados. Responde a «¿qué va a arrancar?».

**En el curso:** antes de cada `up` en M04; `docker compose config api` para revisar la fusión en
M04-03; en M05-02, comparado con `docker inspect` (lo que pide el fichero frente a lo que tiene el
contenedor).

**Dónde se rompe:** no mirarlo: un override o un perfil olvidado cambia lo que arranca sin que se vea
en el `compose.yaml`.

**Lo usas en:** <!--usos:docker-compose-config-->[M04](../M04-docker-compose/README.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md)<!--/usos-->

Relacionado: [fusión de ficheros](#fusion-compose), [`docker inspect`](05-diagnostico.md#docker-inspect)

<a id="docker-compose-run"></a>
### `docker compose run`

**Qué es:** crea un contenedor **nuevo** de un servicio con otro comando, arrancando antes sus
dependencias. Con `--rm` lo borra al terminar y devuelve el código de salida del comando. Sirve para
tareas puntuales y pruebas.

**En el curso:** `docker compose run --rm semilla` en M04-04; `docker compose run --rm api pytest -q`
en M05-01, con `db` arrancada antes y `echo $?` como veredicto.

**Dónde se rompe:** `--no-deps` con la dependencia parada: `2 errors` en pytest (M05-01); un script
que termina con el código de `down` y no el de las pruebas: pipeline en verde con pruebas en rojo.
No confundir con `exec`, que entra en un contenedor que ya está en marcha.

**Lo usas en:** <!--usos:docker-compose-run-->[04-lab](../M04-docker-compose/04-lab-perfiles.md)<!--/usos-->

Relacionado: [`docker compose exec`](05-diagnostico.md#docker-exec), [código de salida](05-diagnostico.md#codigo-de-salida)
