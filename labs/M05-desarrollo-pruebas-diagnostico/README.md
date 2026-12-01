# M05 — Desarrollo, pruebas y diagnóstico

[← Página anterior](../M04-docker-compose/04-lab-perfiles.md) · [Siguiente página →](00-procedimiento-de-diagnostico.md)

Con la aplicación ya empaquetada y descrita en [Compose](../glosario/04-compose.md#docker-compose), el trabajo diario pasa a ser otro: ejecutar
las pruebas en el mismo entorno en el que corre la aplicación, y entender qué pasa cuando algo «no
funciona». Este módulo trata los contenedores como algo que se **prueba** y se **diagnostica**: la
suite de pytest dentro de la imagen y contra una base de datos real [de usar y tirar](../glosario/05-diagnostico.md#bd-usar-y-tirar); un procedimiento
para ir del [síntoma](../glosario/05-diagnostico.md#sintoma) a la causa con logs, `exec`, `inspect` y [métricas](../glosario/05-diagnostico.md#docker-stats); la diferencia entre un proceso
**[iniciado](../glosario/05-diagnostico.md#iniciado-disponible)** y un servicio **disponible**; y qué ocurre de verdad cuando un contenedor termina o
alguien lo para.

## Qué aprenderás

- Ejecutar la suite de pruebas de una API dentro de su imagen, contra una base de datos que se crea y se destruye con cada ejecución, y leer su [código de salida](../glosario/05-diagnostico.md#codigo-de-salida) como lo leería un [pipeline](../glosario/06-publicacion-seguridad.md#pipeline).
- Ir de «no funciona» a la causa con un orden fijo: síntoma, [hipótesis](../glosario/05-diagnostico.md#hipotesis), [evidencia](../glosario/05-diagnostico.md#diagnostico-por-evidencias) con un comando, arreglo y comprobación.
- Distinguir por sus huellas un puerto mal publicado, un [nombre de servicio](../glosario/04-compose.md#servicio) que no existe, una credencial que falta y un problema de permisos.
- Escribir un [health check](../glosario/04-compose.md#health-check) que diga si la API está **disponible** y seguir sus estados (`starting`, `healthy`, `unhealthy`) cuando cae una dependencia.
- Explicar por qué un `docker stop` tarda 10 segundos, conseguir un apagado limpio y leer los códigos de salida 0, 1, 137 y 143.

## Teoría

### Diagnosticar es reunir evidencias, no probar arreglos

Ante un fallo, la tentación es cambiar algo y volver a probar. Funciona a veces y no enseña nada. El
procedimiento de este módulo separa cada paso:

| Paso | Pregunta | Ejemplo |
|------|----------|---------|
| **Síntoma** | ¿Qué falla exactamente, visto desde fuera? | `curl` devuelve `{"error":"base de datos no disponible"}` |
| **Hipótesis** | ¿Qué podría explicarlo? (una cada vez) | «La API no encuentra el nombre `db`» |
| **Evidencia** | ¿Qué comando lo confirma o lo descarta? | `docker compose exec api getent hosts db` no devuelve nada |
| **Arreglo** | ¿Qué cambio, y dónde? | Añadir la API a la red de la base de datos en `compose.yaml` |
| **Verificación** | ¿Ha desaparecido el síntoma? | `curl` devuelve los datos |

Cada herramienta responde a una pregunta distinta:

| Herramienta | Qué responde | Mira… |
|-------------|--------------|-------|
| `docker compose ps` (`-a`) | ¿Está vivo cada servicio? ¿Sano? ¿Qué puertos publica? | Columna `STATUS` y `PORTS` |
| `docker compose logs` | ¿Qué dice el proceso? | Errores, en qué puerto escucha, peticiones recibidas |
| `docker compose exec` | ¿Cómo se ve el mundo **[desde dentro](../glosario/05-diagnostico.md#docker-exec)** del contenedor? | Variables (`env`), nombres (`getent hosts`), peticiones internas, permisos (`id`, `ls -l`) |
| `docker inspect` | ¿Con qué configuración se creó y en qué estado está? | `Config.Env`, `State`, `State.Health`, `NetworkSettings` |
| `docker stats --no-stream` | ¿Le faltan recursos? | CPU, memoria, procesos |
| `docker compose config` | ¿Qué **pide** el fichero, ya resuelto? | Comparar con lo que tiene el contenedor |

> [!IMPORTANT]
> **Lo que dice el fichero no es lo que tiene el contenedor.** La configuración (variables, puertos,
> redes) se fija al **crear** el contenedor. `docker compose restart` reinicia el mismo contenedor con
> la configuración antigua; para aplicar un cambio de `compose.yaml` hace falta `docker compose up -d`,
> que lo recrea.

### Iniciado no es lo mismo que disponible

| Estado | Quién lo decide | Qué significa |
|--------|-----------------|---------------|
| `Up` (running) | Docker | El proceso principal existe |
| `health: starting` | Health check | Aún dentro del [margen de arranque](../glosario/05-diagnostico.md#start-period) (`start_period`) sin haber pasado ninguna comprobación |
| `healthy` | Health check | La última comprobación ha pasado |
| `unhealthy` | Health check | Han fallado `retries` comprobaciones seguidas |

Un **health check** es un comando que Docker ejecuta dentro del contenedor cada `interval`; si
termina con código 0, pasa. Lo que el comando pruebe es lo que significará «sano»: si solo mira que
el proceso responde, una API sin base de datos saldrá `healthy`.

> [!NOTE]
> Docker y Compose **no reinician** un contenedor `unhealthy`: solo lo marcan. Sirve para que otros
> esperen (`depends_on: condition: service_healthy`) y para verlo en `ps`. Los [orquestadores](../glosario/07-orquestacion.md#orquestador), como
> [Kubernetes](../glosario/07-orquestacion.md#kubernetes), sí actúan sobre esa [señal](../glosario/05-diagnostico.md#senal).

### Señales, PID 1 y códigos de salida

`docker stop` envía **SIGTERM** al proceso principal (el [PID 1](../glosario/05-diagnostico.md#pid-1) del contenedor), espera 10 segundos y,
si sigue vivo, envía **SIGKILL**. El código de salida que queda en `docker ps -a` cuenta cómo terminó:

| Código | Significa | Situación típica |
|--------|-----------|------------------|
| `0` | Terminó bien | El proceso atendió SIGTERM y cerró limpio, o acabó su trabajo |
| `1` (u otro pequeño) | Error de la aplicación | Excepción no capturada, configuración inválida |
| `137` = 128 + 9 | Muerto por SIGKILL | `docker stop` agotó la espera, `docker kill`, o falta de memoria (`OOMKilled`) |
| `143` = 128 + 15 | Muerto por SIGTERM | El proceso no tenía manejador y la acción por defecto lo terminó |

> [!WARNING]
> El PID 1 es especial en Linux: **ignora las señales para las que no tiene manejador**. Un `CMD` en
> [forma shell](../glosario/02-imagenes.md#forma-exec-shell) (`CMD python app.py`) pone un `sh` como PID 1, que no reenvía la señal; uno en forma exec
> (`CMD ["python", "app.py"]`) pone a Python como PID 1, que la ignora si no la maneja. En los dos casos,
> `docker stop` acaba matando a los 10 segundos.

## Páginas

<!-- gen:paginas -->
| # | Página | Qué hay |
|---|--------|---------|
| 00 | [Procedimiento de diagnóstico](00-procedimiento-de-diagnostico.md) | Demostración: de «no funciona» a la causa con ps, logs, exec, inspect y stats |
| 01 | [Lab — Pruebas en contenedores](01-lab-pruebas-en-contenedores.md) | Ejecutas la suite de pytest dentro de la imagen y contra una base de datos real de usar y tirar |
| 02 | [Lab — Diagnosticar incidencias](02-lab-diagnosticar-incidencias.md) | Un proyecto con cuatro averías: puerto, nombre de servicio, credencial y permisos; hipótesis, evidencia y arreglo |
| 03 | [Lab — Iniciado frente a disponible](03-lab-iniciado-frente-a-disponible.md) | Una API que tarda en estar lista: healthcheck, estados starting/healthy/[unhealthy](../glosario/05-diagnostico.md#unhealthy) y caída de una dependencia |
| 04 | [Lab — Códigos de salida y apagado](04-lab-codigos-de-salida-y-apagado.md) | Por qué docker stop tarda 10 s: PID 1, SIGTERM, forma exec y [políticas de reinicio](../glosario/05-diagnostico.md#politica-de-reinicio) |

→ Empieza por **[00 — Procedimiento de diagnóstico](00-procedimiento-de-diagnostico.md)**.
<!-- /gen:paginas -->

## Conclusiones del módulo

### Qué es desarrollar, probar y diagnosticar con contenedores

Usar el contenedor no solo para entregar, sino como el sitio donde se ejecutan las pruebas y donde se
buscan las causas de los fallos. Las pruebas corren con las mismas versiones que la aplicación y
contra dependencias reales; el diagnóstico se hace mirando el contenedor por fuera (`ps`, `inspect`,
`stats`) y por dentro (`logs`, `exec`), con una hipótesis cada vez.

### Cómo debe ser

| Requisito | Dónde lo has visto |
|-----------|--------------------|
| Pruebas dentro de la imagen, contra una base de datos de usar y tirar, con el código de salida como veredicto | [01](01-lab-pruebas-en-contenedores.md): `docker compose run --rm api pytest -q` y `echo $?` |
| Un procedimiento fijo: síntoma → hipótesis → evidencia → arreglo → verificación | [00](00-procedimiento-de-diagnostico.md) y [02](02-lab-diagnosticar-incidencias.md): cuatro averías, cada una con su comando de evidencia |
| Un health check que prueba lo que el servicio necesita para atender | [03](03-lab-iniciado-frente-a-disponible.md): `/salud` comprueba el arranque y la base de datos |
| Un proceso principal que atiende SIGTERM y sale con 0 | [04](04-lab-codigos-de-salida-y-apagado.md): forma exec + manejador, `docker stop` en 1 s |

### Dónde se rompe

| Fallo | Qué provoca |
|-------|-------------|
| Pruebas que dependen de los datos de la anterior | Verde la primera vez, rojo la segunda |
| Arreglar a ciegas o con `restart` | El cambio no se aplica y se descarta una hipótesis correcta |
| Health check que solo mira que el proceso responde | `healthy` con la base de datos caída |
| Comando de health check que no existe en la imagen | `unhealthy` permanente aunque la API funcione |
| `CMD` en forma shell o PID 1 sin manejador | Cada parada tarda 10 s y termina con 137: se pierde el trabajo en curso |

### En una frase

> 🔑 Un contenedor se diagnostica con evidencias, no con intuiciones: lo que pide el fichero, lo que tiene el contenedor, lo que dice el proceso y cómo terminó son cuatro preguntas distintas, y cada una tiene su comando.
