# Lab — Códigos de salida y apagado

[← Página anterior](03-lab-iniciado-frente-a-disponible.md) · [Siguiente página →](../M06-publicacion-cicd-seguridad/README.md)

En este lab practicas las **[señales](../glosario/05-diagnostico.md#senal) y los [códigos de salida](../glosario/05-diagnostico.md#codigo-de-salida)** con un proceso Python mínimo que
escribe un latido cada 2 segundos (`ejercicios/M05-04-codigos-de-salida-y-apagado/`). Averiguas por
qué `docker stop` tarda 10 segundos, pruebas la [forma shell](../glosario/02-imagenes.md#forma-exec-shell) y la forma exec del `CMD`, añades un
manejador de SIGTERM para conseguir un apagado limpio, y lees los códigos 0, 1, 137 y 143 que deja
cada forma de terminar, también con una [política de reinicio](../glosario/05-diagnostico.md#politica-de-reinicio).

### Objetivo

Comprender qué son las señales y los códigos de salida de un contenedor: cómo funcionan, cómo deben
ser, cómo se detectan sus debilidades y cómo se mejoran.

### Punto de partida

- Codespace del curso abierto (**Terminal → New Terminal**).
- Ejercicio: `ejercicios/M05-04-codigos-de-salida-y-apagado/`, con:
  - `servidor.py`: bucle que escribe `latido N` cada `LATIDO_SEGUNDOS` (2 por defecto); con `FALLAR_TRAS=N` se cae a propósito tras N latidos. No maneja SIGTERM;
  - `Dockerfile`: `CMD python servidor.py` (forma shell).
- Sin [Compose](../glosario/04-compose.md#docker-compose) ni puertos: todo con `docker run`. Contenedores `m05-04-…` e imágenes `senales:m05-04-…`.
- La solución (forma exec y manejador de SIGTERM) está en `solucion/`.

```bash
# Entra en la carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M05-04-codigos-de-salida-y-apagado
```

Si repites el lab, empieza limpio (los errores `No such container` son normales si no existen) y
recupera los ficheros originales:

```bash
# Elimina los contenedores de este lab
docker rm -f m05-04-shell m05-04-exec m05-04-init m05-04-limpio m05-04-falla m05-04-lento
```

```bash
# Devuelve servidor.py y Dockerfile a su estado original
git checkout -- servidor.py Dockerfile
```

### Qué está pasando

Cada despliegue, cada `docker compose down` y cada reinicio de un servidor **paran** contenedores. Si
el proceso no sabe pararse, cada parada tarda lo máximo que Docker está dispuesto a esperar y termina
matándolo a la fuerza, a medias de lo que estuviera haciendo: una petición, una escritura, un mensaje
de una cola.

`docker stop` hace siempre lo mismo:

```text
docker stop ──► SIGTERM al PID 1 del contenedor ──► espera (10 s por defecto) ──► SIGKILL si sigue vivo
```

Lo que pase depende de **quién** es el [PID 1](../glosario/05-diagnostico.md#pid-1) y de si atiende SIGTERM. Y la forma en que termina queda
en el **código de salida**:

| Código | Significa |
|--------|-----------|
| `0` | Terminó él solo y bien |
| `1` | Terminó por un error de la aplicación |
| `137` = 128 + 9 | Lo mató SIGKILL |
| `143` = 128 + 15 | Lo mató SIGTERM (sin manejador, la acción por defecto es terminar) |

### 1 — Ver el proceso y el Dockerfile

Abre los dos ficheros:

```bash
# Abre el proceso
code servidor.py
```

```python
LATIDO_SEGUNDOS = float(os.environ.get("LATIDO_SEGUNDOS", "2"))
FALLAR_TRAS = int(os.environ.get("FALLAR_TRAS", "0"))

print(f"Servidor arrancado con PID {os.getpid()}", flush=True)

latidos = 0
while True:
    time.sleep(LATIDO_SEGUNDOS)  # el «trabajo» de cada vuelta
    latidos += 1
    print(f"latido {latidos}", flush=True)
    if FALLAR_TRAS and latidos >= FALLAR_TRAS:
        raise RuntimeError("fallo simulado: no se puede continuar")
```

```bash
# Abre el Dockerfile
code Dockerfile
```

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY servidor.py .
# Forma shell: Docker lo ejecuta como  /bin/sh -c "python servidor.py"
CMD python servidor.py
```

### 2 — Construir y arrancar con la forma shell

```bash
# Construye la imagen con CMD en forma shell
docker build -t senales:m05-04-shell .
```

**Resultado esperado** (últimas líneas):

```text
 1 warning found (use docker --debug to expand):
 - JSONArgsRecommended: JSON arguments recommended for CMD to prevent unintended behavior related to OS signals (line 5)
```

El propio `docker build` avisa: la forma shell tiene «comportamiento no deseado relacionado con las
señales». Arranca el contenedor:

```bash
# Arranca el contenedor en segundo plano
docker run -d --name m05-04-shell senales:m05-04-shell
```

¿Qué procesos hay dentro? `docker top` los lista vistos desde el anfitrión (la imagen no trae `ps`):

```bash
# Procesos del contenedor
docker top m05-04-shell
```

**Resultado esperado** (los PID y las horas cambian):

```text
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                484422              484400              0                   00:32               ?                   00:00:00            /bin/sh -c python servidor.py
root                484458              484422              0                   00:32               ?                   00:00:00            python servidor.py
```

```bash
# Lo que ha escrito el proceso
docker logs m05-04-shell
```

**Resultado esperado:**

```text
Servidor arrancado con PID 7
latido 1
latido 2
```

**Cómo se lee:** el primer proceso del contenedor (su PID 1) es `/bin/sh -c python servidor.py`; Python
es su hijo y, dentro del contenedor, tiene el PID 7. Las señales de `docker stop` van al PID 1: al shell.

### 3 — Parar y cronometrar

`time` delante de un comando mide cuánto tarda:

```bash
# Para el contenedor y mide el tiempo
time docker stop m05-04-shell
```

**Resultado esperado** (los tiempos varían ligeramente en cada ejecución):

```text
m05-04-shell

real	0m10.123s
user	0m0.004s
sys	0m0.009s
```

Diez segundos: el [plazo](../glosario/05-diagnostico.md#plazo-de-parada) completo. ¿Cómo terminó?

```bash
# Estado del contenedor parado
docker ps -a --filter name=m05-04-shell
```

**Resultado esperado:**

```text
CONTAINER ID   IMAGE                  COMMAND                  CREATED          STATUS                                PORTS     NAMES
c307ad305eed   senales:m05-04-shell   "/bin/sh -c 'python …"   16 seconds ago   Exited (137) Less than a second ago             m05-04-shell
```

```bash
# Código de salida, si fue por falta de memoria y cuándo terminó
docker inspect --format 'código={{.State.ExitCode}} OOMKilled={{.State.OOMKilled}} terminó={{.State.FinishedAt}}' m05-04-shell
```

**Resultado esperado:**

```text
código=137 OOMKilled=false terminó=2026-11-30T23:32:19.942925469Z
```

**Cómo se lee:** `137` = 128 + 9, muerto por SIGKILL. `OOMKilled=false` descarta la otra causa típica
de 137 (falta de memoria): lo mató `docker stop` al agotar la espera. El shell recibió SIGTERM, es PID 1
y no tiene manejador, así que la ignoró; y no se la pasó a Python.

### 4 — Forma exec: Python como PID 1

Cambia el `CMD` a la forma exec (un array JSON): Docker ejecuta Python directamente, sin shell.
Sustituye el contenido del `Dockerfile` por este:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY servidor.py .
# Forma exec: Docker ejecuta python directamente, sin shell intermedio
CMD ["python", "servidor.py"]
```

```bash
# Construye la imagen con CMD en forma exec
docker build -t senales:m05-04-exec .
```

```bash
# Arranca el contenedor
docker run -d --name m05-04-exec senales:m05-04-exec
```

```bash
# Procesos del contenedor
docker top m05-04-exec
```

**Resultado esperado:**

```text
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                485895              485873              0                   00:32               ?                   00:00:00            python servidor.py
```

```bash
# Lo que ha escrito el proceso
docker logs m05-04-exec
```

**Resultado esperado:**

```text
Servidor arrancado con PID 1
latido 1
```

Ahora Python es el PID 1 y recibirá SIGTERM directamente. **Predice** cuánto tardará la parada.

```bash
# Para el contenedor y mide el tiempo
time docker stop m05-04-exec
```

**Resultado esperado:**

```text
m05-04-exec

real	0m10.101s
user	0m0.004s
sys	0m0.008s
```

```bash
# ¿Cómo terminó?
docker ps -a --filter name=m05-04-exec --format '{{.Names}}  {{.Status}}'
```

**Resultado esperado:**

```text
m05-04-exec  Exited (137) Less than a second ago
```

**Otra vez 10 s y 137.** La forma exec es necesaria pero no basta: el PID 1 es especial en Linux y el
kernel **no le aplica la acción por defecto** de una señal (terminar). Si no tiene manejador, la
señal se ignora. Fuera de un contenedor, el mismo `python servidor.py` moriría con SIGTERM; como PID 1,
no.

### 5 — `--init`: un PID 1 que reenvía señales

`docker run --init` pone delante un [proceso de inicio](../glosario/05-diagnostico.md#init) mínimo (`docker-init`, basado en tini) como PID
1. Su trabajo es reenviar las señales a su hijo y recoger procesos huérfanos. Prueba con la misma
imagen exec, sin tocar el código:

```bash
# Arranca la imagen exec con un proceso de inicio delante
docker run -d --init --name m05-04-init senales:m05-04-exec
```

```bash
# Procesos del contenedor
docker top m05-04-init
```

**Resultado esperado:**

```text
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                486634              486611              0                   00:32               ?                   00:00:00            /sbin/docker-init -- python servidor.py
root                486667              486634              0                   00:32               ?                   00:00:00            python servidor.py
```

```bash
# Para el contenedor y mide el tiempo
time docker stop m05-04-init
```

**Resultado esperado:**

```text
m05-04-init

real	0m0.092s
user	0m0.006s
sys	0m0.007s
```

```bash
# ¿Cómo terminó?
docker ps -a --filter name=m05-04-init --format '{{.Names}}  {{.Status}}'
```

**Resultado esperado:**

```text
m05-04-init  Exited (143) Less than a second ago
```

**Cómo se lee:** instantáneo, y con `143` = 128 + 15: Python ya no es PID 1, recibe el SIGTERM
reenviado y la acción por defecto lo termina. Rápido, pero no limpio: muere en mitad de lo que
estuviera haciendo.

### 6 — Un manejador de SIGTERM: apagado limpio

Lo correcto es que el proceso **sepa** pararse. Sustituye el contenido de `servidor.py` por este:

```python
"""Proceso de larga duración: escribe un latido cada LATIDO_SEGUNDOS (2 por defecto).

Maneja SIGTERM: termina el latido en curso y sale con código 0.
Con FALLAR_TRAS=N se cae a propósito después de N latidos.
"""
import os
import signal
import time

LATIDO_SEGUNDOS = float(os.environ.get("LATIDO_SEGUNDOS", "2"))
FALLAR_TRAS = int(os.environ.get("FALLAR_TRAS", "0"))

seguir = True


def parar(numero, _marco):
    # No sale en seco: marca que hay que parar y deja acabar el latido en curso
    global seguir
    print(f"Recibida {signal.Signals(numero).name}: termino el latido en curso y salgo", flush=True)
    seguir = False


signal.signal(signal.SIGTERM, parar)

print(f"Servidor arrancado con PID {os.getpid()}", flush=True)

latidos = 0
while seguir:
    time.sleep(LATIDO_SEGUNDOS)  # el «trabajo» de cada vuelta
    latidos += 1
    print(f"latido {latidos}", flush=True)
    if FALLAR_TRAS and latidos >= FALLAR_TRAS:
        raise RuntimeError("fallo simulado: no se puede continuar")

print("Apagado limpio", flush=True)
```

El manejador no sale de golpe: marca `seguir = False` y el bucle termina al acabar la vuelta en curso.
El `Dockerfile` se queda en forma exec. Construye y arranca:

```bash
# Construye la imagen con el manejador
docker build -t senales:m05-04-limpio .
```

```bash
# Arranca el contenedor
docker run -d --name m05-04-limpio senales:m05-04-limpio
```

Espera unos segundos y páralo:

```bash
# Para el contenedor y mide el tiempo
time docker stop m05-04-limpio
```

**Resultado esperado:**

```text
m05-04-limpio

real	0m1.099s
user	0m0.012s
sys	0m0.017s
```

```bash
# Lo que ha escrito el proceso
docker logs m05-04-limpio
```

**Resultado esperado:**

```text
Servidor arrancado con PID 1
latido 1
latido 2
Recibida SIGTERM: termino el latido en curso y salgo
latido 3
Apagado limpio
```

```bash
# ¿Cómo terminó?
docker ps -a --filter name=m05-04-limpio --format '{{.Names}}  {{.Status}}'
```

**Resultado esperado:**

```text
m05-04-limpio  Exited (0) Less than a second ago
```

**Cómo se lee:** la parada tarda lo que faltaba del latido en curso (aquí, 1 s; entre 0 y 2 s según el
momento), el proceso termina su trabajo, escribe `Apagado limpio` y sale con `0`.

### 7 — Un proceso que falla y `--restart on-failure`

Ahora el otro lado: un proceso que termina por un error. Con `FALLAR_TRAS=2` se cae tras dos latidos.
La política `--restart on-failure:3` le dice a Docker que lo vuelva a arrancar si termina con un
código distinto de 0, como máximo 3 veces:

```bash
# Arranca un contenedor que falla, con reinicio automático en caso de error
docker run -d --name m05-04-falla --restart on-failure:3 -e FALLAR_TRAS=2 senales:m05-04-limpio
```

```bash
# Estado a los pocos segundos
docker ps -a --filter name=m05-04-falla --format '{{.Names}}  {{.Status}}'
```

**Resultado esperado:**

```text
m05-04-falla  Up 4 seconds
```

Espera unos 25 segundos (cuatro ejecuciones de 4 s, con una pausa creciente entre reinicios) y repite:

```bash
# Estado cuando ha agotado los reintentos
docker ps -a --filter name=m05-04-falla --format '{{.Names}}  {{.Status}}'
```

**Resultado esperado:**

```text
m05-04-falla  Exited (1) 11 seconds ago
```

```bash
# Código, número de reinicios y política
docker inspect --format 'código={{.State.ExitCode}} reinicios={{.RestartCount}} política={{.HostConfig.RestartPolicy.Name}}:{{.HostConfig.RestartPolicy.MaximumRetryCount}}' m05-04-falla
```

**Resultado esperado:**

```text
código=1 reinicios=3 política=on-failure:3
```

```bash
# Logs de todas las ejecuciones
docker logs m05-04-falla
```

**Resultado esperado** (extracto: la primera ejecución y el comienzo de la segunda; las otras se
repiten igual, con las líneas a veces entremezcladas porque la traza va por la salida de error):

```text
Servidor arrancado con PID 1
latido 1
latido 2
Traceback (most recent call last):
  File "/app/servidor.py", line 33, in <module>
    raise RuntimeError("fallo simulado: no se puede continuar")
RuntimeError: fallo simulado: no se puede continuar
Servidor arrancado con PID 1
...
```

**Cómo se lee:** la excepción no capturada termina Python con código `1`; Docker lo arranca otra vez
(el mismo contenedor: los logs se acumulan) hasta tres veces y después lo deja `Exited (1)`.
`on-failure` solo actúa con códigos distintos de 0: un apagado limpio no provoca reinicios.

### 8 — Todos los finales, juntos

```bash
# Nombre y estado de todos los contenedores del lab
docker ps -a --filter name=m05-04 --format 'table {{.Names}}\t{{.Status}}'
```

**Resultado esperado** (los tiempos cambian):

```text
NAMES           STATUS
m05-04-falla    Exited (1) 11 seconds ago
m05-04-limpio   Exited (0) 29 seconds ago
m05-04-init     Exited (143) 42 seconds ago
m05-04-exec     Exited (137) 45 seconds ago
m05-04-shell    Exited (137) About a minute ago
```

| Contenedor | PID 1 | Al recibir SIGTERM | Código |
|------------|-------|--------------------|--------|
| `m05-04-shell` | `sh` | La ignora y no la reenvía; SIGKILL a los 10 s | `137` |
| `m05-04-exec` | `python` sin manejador | La ignora (es PID 1); SIGKILL a los 10 s | `137` |
| `m05-04-init` | `docker-init` | La reenvía; Python muere por SIGTERM | `143` |
| `m05-04-limpio` | `python` con manejador | Termina el latido y sale | `0` |
| `m05-04-falla` | `python` | (no se para: falla solo) | `1` |

## Comprueba tu entendimiento

**`docker kill` no pregunta**
Borra `m05-04-limpio` (`docker rm m05-04-limpio`), arráncalo otra vez con la misma imagen y, a los
pocos segundos, ejecuta `docker kill m05-04-limpio`.
→ Para al instante, `docker logs` termina en `latido 1` sin `Recibida SIGTERM` ni `Apagado limpio`, y
`docker ps -a` muestra `Exited (137)`. `docker kill` envía SIGKILL directamente: ningún manejador
puede atraparla.

## Experimenta

El plazo de 10 s es configurable con `docker stop -t`. **Predice:** con la imagen exec sin manejador y
`-t 3`, ¿cuánto tarda la parada y con qué código termina?

```bash
# Borra el contenedor exec anterior
docker rm m05-04-exec
```

```bash
# Arráncalo otra vez
docker run -d --name m05-04-exec senales:m05-04-exec
```

```bash
# Páralo con un plazo de 3 s y mide el tiempo
time docker stop -t 3 m05-04-exec
```

```text
m05-04-exec

real	0m3.125s
user	0m0.008s
sys	0m0.015s
```

```bash
# ¿Cómo terminó?
docker ps -a --filter name=m05-04-exec --format '{{.Names}}  {{.Status}}'
```

```text
m05-04-exec  Exited (137) Less than a second ago
```

3 s y `137`: el plazo solo cambia **cuánto** se espera antes del SIGKILL, no si el proceso se para
bien. Acortarlo acelera el despliegue a costa de matar antes; la solución es el manejador.

## Reto

### 1 — Un trabajo que tarda más que el plazo

**La situación:** el servicio cambia y ahora cada vuelta del bucle es un trabajo de 15 segundos (por
ejemplo, procesar un lote). Tiene el manejador de SIGTERM del paso 6, pero en cada despliegue los
registros muestran que el trabajo en curso se pierde. Un compañero dice que el manejador «no funciona».

**Qué haces:** simula el trabajo largo con la imagen limpia y `LATIDO_SEGUNDOS=15`, para el contenedor
a los 2 segundos de arrancarlo y mira cuánto tarda, qué escribe y cómo termina:

```bash
# Arranca el servicio con trabajos de 15 s
docker run -d --name m05-04-lento -e LATIDO_SEGUNDOS=15 senales:m05-04-limpio
```

```bash
# Páralo y mide el tiempo
time docker stop m05-04-lento
```

Después cambia **cómo se arranca** el contenedor (no el código) para que el apagado sea limpio.

**Pistas:** mira `docker logs`: ¿llega SIGTERM? ¿Llega `Apagado limpio`? `docker run --help` tiene una
opción que fija el plazo de parada del contenedor; en Compose existe `stop_grace_period`.

**Lo que buscas:** `docker logs` termina en `Apagado limpio` y el contenedor queda `Exited (0)`.

<details>
<summary>Ver solución</summary>

Con el plazo por defecto:

```text
m05-04-lento

real	0m10.112s
user	0m0.010s
sys	0m0.009s
```

```text
Servidor arrancado con PID 1
Recibida SIGTERM: termino el latido en curso y salgo
```

```text
m05-04-lento  Exited (137) Less than a second ago
```

El manejador funciona (`Recibida SIGTERM`), pero el trabajo en curso necesitaba 13 s más y Docker
solo espera 10: SIGKILL a mitad del trabajo. El arreglo es dar más plazo, al arrancar:

```bash
# Borra el contenedor anterior
docker rm m05-04-lento
```

```bash
# Arranca con un plazo de parada de 20 s
docker run -d --name m05-04-lento --stop-timeout 20 -e LATIDO_SEGUNDOS=15 senales:m05-04-limpio
```

```bash
# Páralo a los 2 s y mide el tiempo
time docker stop m05-04-lento
```

```text
m05-04-lento

real	0m13.116s
user	0m0.006s
sys	0m0.007s
```

```text
Servidor arrancado con PID 1
Recibida SIGTERM: termino el latido en curso y salgo
latido 1
Apagado limpio
```

```text
m05-04-lento  Exited (0) Less than a second ago
```

El plazo queda guardado en el contenedor (`docker inspect --format '{{.Config.StopTimeout}}' m05-04-lento`
da `20`), así que cualquier `docker stop` lo respeta. En Compose, lo mismo es `stop_grace_period: 20s`
en el servicio; y `init: true` equivale a `--init`.

**La regla:** el plazo de parada tiene que ser mayor que el trabajo más largo que el proceso termina
al recibir SIGTERM; el manejador decide **qué** se hace al parar, el plazo decide **si da tiempo**.

</details>

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `docker stop` tarda siempre 10 s y deja `Exited (137)` | `CMD` en forma shell, o proceso PID 1 sin manejador de SIGTERM | Forma exec **y** manejador (paso 6); o `--init` como mínimo |
| `Conflict. The container name "/m05-04-exec" is already in use` | Ya existe un contenedor con ese nombre (parado) | `docker rm m05-04-exec` y vuelve a arrancarlo |
| El manejador no se ejecuta: no aparece `Recibida SIGTERM` | Has cambiado `servidor.py` pero arrancas una imagen construida antes | `docker build -t senales:m05-04-limpio .` |
| `Exited (137)` con `OOMKilled=true` | El contenedor superó su límite de memoria | Revisa el consumo con `docker stats` y el límite (`--memory`) |
| `on-failure` no reinicia un contenedor que has parado tú | Las políticas no actúan tras un `docker stop` manual ni con código 0 | Es lo esperado: `on-failure` es para errores |

```bash
# Reconstruye la imagen con el servidor.py actual
docker build -t senales:m05-04-limpio .
```

Para terminar, deja limpio lo de este lab:

```bash
# Elimina los contenedores del lab
docker rm -f m05-04-shell m05-04-exec m05-04-init m05-04-limpio m05-04-falla m05-04-lento
```

```bash
# Elimina las imágenes del lab
docker image rm senales:m05-04-shell senales:m05-04-exec senales:m05-04-limpio
```

## Conclusiones

### Qué son las señales y los códigos de salida

Las señales son la forma en que Docker le pide algo al proceso principal del contenedor: SIGTERM es
«para, por favor»; SIGKILL, «se acabó», sin posibilidad de respuesta. El código de salida es lo que
queda después para saber cómo terminó: por sí mismo (`0` o `1`) o muerto por una señal (128 + número).

```text
docker stop ─► SIGTERM ─► PID 1 ─┬─ sh (forma shell) ........... ignora ──► 10 s ─► SIGKILL ─► 137
                                 ├─ python sin manejador ........ ignora ──► 10 s ─► SIGKILL ─► 137
                                 ├─ docker-init (--init) ─► python muere ───────────────────► 143
                                 └─ python con manejador ─► termina el trabajo ─► sale ───────►   0
```

### Cómo deben ser

| Requisito | En el lab |
|-----------|-----------|
| `CMD` en forma exec | `CMD ["python", "servidor.py"]`; `docker build` avisa si no |
| El proceso principal maneja SIGTERM y termina lo que tiene a medias | `signal.signal(signal.SIGTERM, parar)` y `seguir = False` |
| Apagado en menos que el plazo | 1 s frente a 10 s; `--stop-timeout` para trabajos largos |
| Código de salida significativo | `0` al parar bien, `1` ante un error |
| Reinicio solo ante errores, con límite | `--restart on-failure:3` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Forma shell | `docker top`: `/bin/sh -c …` como PID 1; 10 s y `137` | Cada parada tarda el máximo y mata a medias |
| PID 1 sin manejador | Forma exec y aun así 10 s y `137` | Lo mismo, aunque el `Dockerfile` parezca correcto |
| `--init` sin manejador | Parada inmediata con `143` | Rápido pero sin cerrar el trabajo en curso |
| Plazo menor que el trabajo | `Recibida SIGTERM` sin `Apagado limpio`; `137` | El manejador no llega a terminar |
| Proceso que falla | `Exited (1)`, `reinicios=3` | Bucle de reinicios acotado; después, parado |

### Cómo se perfecciona

Con la forma exec siempre, un manejador de SIGTERM en el proceso principal que cierre lo que tenga a
medias (los servidores como gunicorn ya lo traen), `--init` (o `init: true`) cuando el proceso lanza
hijos o no se puede tocar su código, un `stop_grace_period` medido para el trabajo más largo, y
mirando el código de salida (`docker ps -a`, `inspect`) cada vez que un contenedor se para solo.

### En una frase

> 🔑 Un contenedor se para bien cuando su PID 1 entiende SIGTERM y termina antes del plazo; el código de salida (0, 1, 137, 143) te dice, después, cuál de las dos cosas falló.
