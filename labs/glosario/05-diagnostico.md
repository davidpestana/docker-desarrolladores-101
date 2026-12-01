# Glosario 5 — Pruebas, diagnóstico y apagado

[← Hoja anterior](04-compose.md) · [Índice del glosario](README.md) · [Siguiente hoja →](06-publicacion-seguridad.md)

Conceptos para probar y diagnosticar con contenedores: el procedimiento síntoma → hipótesis →
evidencia, las herramientas que responden a cada pregunta, las pruebas dentro de la imagen, la
diferencia entre iniciado y disponible, y cómo termina un contenedor (señales, PID 1 y códigos de
salida). Se presentan en M05 y vuelven en M06 (el pipeline lee códigos de salida) y M07 (probes).

---

<a id="mapa"></a>
## 1. El mapa de familias

✔ = lo usas en el curso · ○ = hermano que no usamos, para que sepas que existe y cuándo se elige.

```text
Mirar un contenedor
├── Desde fuera
│   ├── ✔ docker compose ps (-a) ........ ¿vive? ¿sano? ¿qué puertos?
│   ├── ✔ docker inspect ................ ¿con qué se creó? ¿en qué estado está?
│   ├── ✔ docker stats --no-stream ...... ¿le faltan recursos?
│   └── ✔ docker compose config ......... ¿qué pide el fichero?
├── Desde dentro
│   ├── ✔ docker compose logs ........... ¿qué dice el proceso?
│   └── ✔ docker compose exec ........... ¿cómo ve el mundo el proceso?
└── ○ Herramientas externas
    ├── ○ docker debug (shell de depuración para imágenes sin shell)
    └── ○ Prometheus + cAdvisor (métricas guardadas en el tiempo)

Proceso de inicio (PID 1)
├── ✔ La propia aplicación en forma exec, con manejador de SIGTERM ... M05-04
├── ✔ --init / init: true (docker-init, basado en tini) .............. M05-04
├── ○ dumb-init (lo mismo, instalado en la imagen)
└── ○ s6-overlay, supervisord (varios procesos en un contenedor; casi nunca hace falta)
```

<a id="comparacion-codigos"></a>
### Comparación: cómo terminó un contenedor

| | ✔ `0` | ✔ `1` (u otro pequeño) | ✔ `137` = 128 + 9 | ✔ `143` = 128 + 15 |
|--|--|--|--|--|
| **Qué significa** | Terminó bien | Error de la aplicación | Muerto por SIGKILL | Muerto por SIGTERM |
| **Situación típica** | Atendió SIGTERM y cerró limpio, o acabó su trabajo | Excepción no capturada, configuración inválida | `docker stop` agotó el plazo, `docker kill` o falta de memoria (`OOMKilled`) | Sin manejador, la acción por defecto lo terminó |
| **En el curso** | `m05-04-limpio`: `docker stop` en 1 s | `Exited (1)` de la API sin base de datos (M04-02); pytest con un fallo (M05-01) | Forma shell y PID 1 sin manejador: 10 s (M05-04) | `--init` sin manejador: parada inmediata (M05-04) |

---

## 2. Los conceptos

<a id="diagnostico-por-evidencias"></a>
### Diagnóstico por evidencias

**Qué es:** ir del síntoma a la causa con un orden fijo: síntoma → hipótesis (una cada vez) →
evidencia (un comando que la confirma o la descarta) → arreglo mínimo → verificación repitiendo el
síntoma. De lo barato a lo caro: `ps` → `logs` → `exec` → `inspect`.

**En el curso:** la demo de M05-00 y las cuatro averías de M05-02: puerto (`8052->5000`), nombre de
servicio (`getent hosts postgres`), credencial (`fe_sendauth: no password supplied`) y permisos
(`Permission denied` con el usuario `app`).

**Dónde se rompe:** arreglar a ciegas o con `restart` (el cambio no se aplica y se descarta una
hipótesis correcta); `user: root` hace desaparecer el síntoma y deja el problema de fondo.

**Lo usas en:** <!--usos:diagnostico-por-evidencias-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [síntoma](#sintoma), [hipótesis](#hipotesis), [`docker inspect`](#docker-inspect)

<a id="sintoma"></a>
### Síntoma

**Qué es:** lo que falla visto desde fuera, descrito con exactitud: la respuesta, el código, el
mensaje. Es el punto de partida y la prueba final del diagnóstico.

**En el curso:** `curl` a `/datos` devuelve `{"error":"base de datos no disponible"}` (M05); en M05-02
cada arreglo destapa el síntoma de la avería siguiente.

**Dónde se rompe:** un síntoma vago («no funciona») no distingue causas; no repetirlo tras el arreglo
deja averías escondidas.

**Lo usas en:** <!--usos:sintoma-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [diagnóstico por evidencias](#diagnostico-por-evidencias)

<a id="hipotesis"></a>
### Hipótesis

**Qué es:** una posible causa del síntoma, concreta y comprobable con un comando.

**En el curso:** «la API no encuentra el nombre `db`», que `docker compose exec api getent hosts db`
confirma o descarta (M05).

**Dónde se rompe:** varias hipótesis a la vez y varios cambios a la vez: si el síntoma desaparece, no
se sabe cuál era la causa.

**Lo usas en:** <!--usos:hipotesis-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [diagnóstico por evidencias](#diagnostico-por-evidencias)

<a id="docker-exec"></a>
### `docker exec` / `docker compose exec`

**Qué es:** ejecuta un comando dentro de un contenedor que ya está en marcha, para ver el mundo como
lo ve el proceso: variables (`env`), nombres (`getent hosts`), usuario (`id`), permisos (`ls -l`),
peticiones internas.

**En el curso:** `docker exec` en `m01-03-web` para escribir `nota.html` (M01-03); `exec api env`,
`getent hosts db`, `id` y `ls -ld` en M05-02.

**Dónde se rompe:** sobre un contenedor parado: `container <ID> is not running`; buscar herramientas
que la imagen no trae (`curl` y `ping` no están en slim; `getent` sí).

**Lo usas en:** <!--usos:docker-exec-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [`docker compose run`](04-compose.md#docker-compose-run), [`docker inspect`](#docker-inspect)

<a id="docker-inspect"></a>
### `docker inspect`

**Qué es:** muestra en JSON la configuración con la que se creó un contenedor (o una imagen) y su
estado actual. Con `--format` se extraen campos concretos: `.Config.Env`, `.State`, `.State.Health`,
`.NetworkSettings`, `.Config.User`.

**En el curso:** estado, PID e IP en M01-02; las variables de M01-04 y M03-05; `.State.Health` en
M05-03; la ausencia de `DB_PASSWORD` en M05-02.

**Dónde se rompe:** mirar el fichero en lugar del contenedor: lo que dice `compose.yaml` no es lo que
tiene el contenedor hasta que se recrea.

**Lo usas en:** <!--usos:docker-inspect-->[M01](../M01-fundamentos-contenedores/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md)<!--/usos-->

Relacionado: [`docker compose config`](04-compose.md#docker-compose-config), [secreto](03-datos-red-configuracion.md#secreto)

<a id="docker-stats"></a>
### `docker stats`

**Qué es:** muestra el consumo de CPU, memoria, red y procesos de los contenedores, leído de los
cgroups. `--no-stream` toma una sola medida en lugar de refrescar.

**En el curso:** `docker stats --no-stream` en M05-00, para descartar la falta de recursos antes de
cerrar el diagnóstico.

**Dónde se rompe:** es una foto del momento: un pico que ya pasó no aparece.

**Lo usas en:** <!--usos:docker-stats-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md)<!--/usos-->

Relacionado: [cgroups](01-contenedores.md#cgroups)

<a id="fixture"></a>
### Fixture (pytest)

**Qué es:** una pieza que pytest prepara antes de cada prueba que la pide (un cliente HTTP, una
conexión, una tabla vacía) y, si hace falta, limpia después.

**En el curso:** `bd_limpia` en M05-01, que vacía la tabla con `TRUNCATE` antes de cada prueba.

**Dónde se rompe:** sin ella, las pruebas dependen de la anterior: 1 fallo la primera vez, 2 la
segunda; con la base de datos parada, las que la piden dan `errors`, no `failed` (`2 passed, 2 errors`).

**Lo usas en:** <!--usos:fixture-->[01-lab](../M05-desarrollo-pruebas-diagnostico/01-lab-pruebas-en-contenedores.md)<!--/usos-->

Relacionado: [base de datos de usar y tirar](#bd-usar-y-tirar)

<a id="codigo-de-salida"></a>
### Código de salida

**Qué es:** el número con el que termina un proceso: `0` bien, distinto de `0` error, `128 + N` muerto
por la señal `N`. Es el veredicto que lee una máquina (un script, un pipeline, `docker ps -a`).

**En el curso:** pytest devuelve `0` si pasa, `1` si falla y `5` si no hay pruebas (M05-01); `137` y
`143` en M05-04; `--exit-code 1` de Trivy como puerta en M06-03.

**Cómo funciona por dentro:** SIGKILL es la señal 9 → 128 + 9 = `137`; SIGTERM es la 15 →
128 + 15 = `143`. Ver la [tabla de códigos](#comparacion-codigos).

**Dónde se rompe:** perderlo por el camino: un `| grep Total` antes de `echo $?` devuelve el código de
`grep` (M06-03); un script que acaba con `down` devuelve el de `down` (M05-01).

**Lo usas en:** <!--usos:codigo-de-salida-->[03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [01-lab](../M05-desarrollo-pruebas-diagnostico/01-lab-pruebas-en-contenedores.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md) · [04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md)<!--/usos-->

Relacionado: [señal](#senal), [puerta de escaneo](06-publicacion-seguridad.md#puerta-de-escaneo)

<a id="bd-usar-y-tirar"></a>
### Base de datos de usar y tirar

**Qué es:** una base de datos real creada para una ejecución de pruebas y destruida al terminar.
Nadie la comparte, así que el resultado no depende de lo que hubiera antes.

**En el curso:** el servicio `db` de M05-01, PostgreSQL 16 con los datos en `tmpfs` y `down -v` al
terminar.

**Dónde se rompe:** probar contra la base de datos que se usa para otra cosa: la nota «desde curl»
desaparece tras la suite (M05-01).

**Lo usas en:** <!--usos:bd-usar-y-tirar-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [01-lab](../M05-desarrollo-pruebas-diagnostico/01-lab-pruebas-en-contenedores.md)<!--/usos-->

Relacionado: [tmpfs](01-contenedores.md#tmpfs), [fixture](#fixture)

<a id="iniciado-disponible"></a>
### Iniciado frente a disponible

**Qué es:** iniciado: el proceso principal existe (`Up`, lo decide Docker). Disponible: el servicio
puede atender (`healthy`, lo decide el health check). Entre los dos puede pasar un buen rato, o no
llegar nunca.

**En el curso:** la API de M05-03 tarda 20 s en estar lista: `Up` mientras responde `503`; sin health
check, `.State.Health` es `null`.

**Dónde se rompe:** clientes que solo esperan a `Up` fallan en cada arranque; un health check que solo
mira que el proceso responde da `healthy` con la base de datos caída.

**Lo usas en:** <!--usos:iniciado-disponible-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md)<!--/usos-->

Relacionado: [health check](04-compose.md#health-check), [`unhealthy`](#unhealthy), [estados del contenedor](01-contenedores.md#estados-del-contenedor)

<a id="start-period"></a>
### `start_period`

**Qué es:** el margen de arranque durante el que los fallos del health check no cuentan para `retries`.
El contenedor está en `health: starting` hasta la primera comprobación buena.

**En el curso:** `start_period: 30s` para una API que tarda 20 s en arrancar (M05-03).

**Dónde se rompe:** un margen menor que el arranque real marca `unhealthy` a un servicio que solo era
lento.

**Lo usas en:** <!--usos:start-period-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md)<!--/usos-->

Relacionado: [health check](04-compose.md#health-check)

<a id="unhealthy"></a>
### `unhealthy`

**Qué es:** el estado tras `retries` comprobaciones fallidas seguidas. Docker y Compose lo marcan,
pero no actúan: no reinician el contenedor. Vuelve a `healthy` con una comprobación buena.

**En el curso:** a unos 15 s de parar la base de datos en M05-03, con `sin base de datos` en el `Log`
del health check y `reinicios=0`.

**Dónde se rompe:** esperar que Docker lo arregle; un comando de comprobación que no existe en la
imagen deja `unhealthy` para siempre aunque la API funcione.

**Lo usas en:** <!--usos:unhealthy-->[M05](../M05-desarrollo-pruebas-diagnostico/README.md)<!--/usos-->

Relacionado: [iniciado o disponible](#iniciado-disponible), [`readinessProbe`](07-orquestacion.md#readiness-probe)

<a id="senal"></a>
### Señal (SIGTERM, SIGKILL)

**Qué es:** el aviso del sistema a un proceso. SIGTERM (15) pide que pare y se puede atender con un
manejador; SIGKILL (9) lo mata sin opción. `docker stop` envía SIGTERM, espera el plazo y envía SIGKILL.

**En el curso:** el proceso de latidos de M05-04 con `signal.signal(signal.SIGTERM, parar)`: escribe
`Recibida SIGTERM` y `Apagado limpio` y sale con `0` en 1 s.

**Dónde se rompe:** la señal no llega a la aplicación (forma shell, `sh` como PID 1) o llega y se
ignora (PID 1 sin manejador): 10 s y `137`.

**Lo usas en:** <!--usos:senal-->[M02](../M02-construccion-de-imagenes/README.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md) · [04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md)<!--/usos-->

Relacionado: [PID 1](#pid-1), [plazo de parada](#plazo-de-parada), [forma exec y forma shell](02-imagenes.md#forma-exec-shell)

<a id="pid-1"></a>
### PID 1

**Qué es:** el primer proceso del contenedor, el del `CMD`/`ENTRYPOINT`. Es especial en Linux:
ignora las señales para las que no tiene manejador, y le toca recoger los procesos huérfanos.

**En el curso:** `docker top` enseña `/bin/sh -c …` como PID 1 en forma shell y `python servidor.py`
en forma exec (M05-04).

**Dónde se rompe:** forma exec y aun así 10 s y `137`: el Dockerfile parece correcto, pero Python
como PID 1 sin manejador ignora SIGTERM.

**Lo usas en:** <!--usos:pid-1-->[05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md)<!--/usos-->

Relacionado: [`--init`](#init), [señal](#senal), [namespaces](01-contenedores.md#namespaces)

<a id="init"></a>
### `--init`

**Qué es:** la opción que pone delante un proceso de inicio mínimo (`docker-init`, basado en tini)
como PID 1: reenvía las señales a la aplicación y recoge huérfanos. En Compose, `init: true`.

**En el curso:** `docker run -d --init --name m05-04-init senales:m05-04-exec` en M05-04: parada
inmediata con `143`.

**Dónde se rompe:** rápido pero sin cerrar el trabajo en curso si la aplicación no tiene manejador; es
el mínimo, no el sustituto de un apagado limpio.

**Lo usas en:** <!--usos:init-->[04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md)<!--/usos-->

Relacionado: [PID 1](#pid-1), [código de salida](#codigo-de-salida)

<a id="plazo-de-parada"></a>
### Plazo de parada

**Qué es:** lo que `docker stop` espera tras SIGTERM antes de enviar SIGKILL: 10 s por defecto.
Se cambia con `--stop-timeout` (o `-t` en `docker stop`) y en Compose con `stop_grace_period`.

**En el curso:** `m05-04-lento` con `LATIDO_SEGUNDOS=15` y `--stop-timeout 20` en M05-04 (en Compose,
`stop_grace_period: 20s`).

**Dónde se rompe:** un plazo menor que el trabajo: `Recibida SIGTERM` sin `Apagado limpio` y `137`; el
manejador no llega a terminar.

**Lo usas en:** <!--usos:plazo-de-parada-->[04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md)<!--/usos-->

Relacionado: [señal](#senal), [rollout](07-orquestacion.md#rollout)

<a id="politica-de-reinicio"></a>
### Política de reinicio

**Qué es:** la regla con la que Docker vuelve a arrancar un contenedor que termina: `no` (por
defecto), `on-failure[:N]`, `unless-stopped`, `always`. En Compose, `restart:`.

**En el curso:** `--restart on-failure:3` con `FALLAR_TRAS=2` en M05-04: `Exited (1)` y `reinicios=3`,
y después se queda parado.

**Dónde se rompe:** usarla para tapar un arranque desordenado (M04-02, 7 reinicios); y esperar que
reinicie un contenedor `unhealthy`: solo actúa cuando el proceso termina.

**Lo usas en:** <!--usos:politica-de-reinicio-->[02-lab](../M04-docker-compose/02-lab-dependencias-y-healthchecks.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [04-lab](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md)<!--/usos-->

Relacionado: [`depends_on`](04-compose.md#depends-on), [Deployment](07-orquestacion.md#deployment)
