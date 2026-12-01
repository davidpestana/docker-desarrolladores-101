# Glosario 1 — Contenedores, imágenes y motor

[Índice del glosario](README.md) · [Siguiente hoja →](02-imagenes.md)

Las piezas con las que se trabaja todo el curso (contenedor, imagen, registro, motor y cliente), los
mecanismos del kernel que hay debajo y los parámetros que se fijan al crear un contenedor: puertos,
variables y logs. Se presentan en M01 y se usan en todos los módulos.

---

<a id="mapa"></a>
## 1. El mapa de familias

✔ = lo usas en el curso · ○ = hermano que no usamos, para que sepas que existe y cuándo se elige.

```text
Aislar y empaquetar una aplicación
├── Virtualizar el sistema operativo (contenedores)
│   ├── ✔ Docker (cliente docker + motor dockerd) ... M01 → M07
│   ├── ○ Podman (sin motor en segundo plano; mismos comandos)
│   └── ○ containerd + nerdctl (el motor que usa Kubernetes por debajo)
└── Virtualizar el hardware (máquinas virtuales)
    ├── ○ VirtualBox, VMware, KVM (un sistema completo con su kernel)
    └── ○ La VM ligera de Docker Desktop en Windows y macOS (contenedores dentro)
```

<a id="comparacion-contenedor-vm"></a>
### Comparación: contenedor o máquina virtual

| | ✔ Contenedor | ○ Máquina virtual |
|--|--|--|
| **Cómo funciona** | Un proceso del anfitrión aislado con namespaces y cgroups, sobre el sistema de ficheros de una imagen | Un sistema operativo completo, con su kernel, sobre un hipervisor |
| **Cuándo se elige** | Empaquetar y ejecutar aplicaciones; muchas por máquina | Aislar clientes o equipos, o ejecutar otro sistema operativo (Windows en Linux) |
| **Qué cuesta** | Comparte kernel: solo Linux sobre Linux; la frontera de aislamiento es el kernel | Gigabytes de disco y el arranque de un sistema completo |
| **En el curso** | `hello-world` en M01-01; `docker top` y `ps` enseñan el mismo PID `172831` en M01-00 | — (se combinan: en producción, contenedores dentro de VM) |

---

## 2. Los conceptos

<a id="contenedor"></a>
### Contenedor

**Qué es:** una ejecución de una imagen: un proceso normal del anfitrión aislado por el kernel, con
una capa escribible propia encima del sistema de ficheros de la imagen. No es un ordenador pequeño:
no arranca otro kernel.

**En el curso:** `m01-01-hola` (de `hello-world`), `m01-02-web` y `m01-03-web` (de
`nginx:1.27-alpine`), `m01-04-eco` (de `mendhak/http-https-echo:42`). Dos `docker run` de
`hello-world` dejan dos contenedores y una sola imagen.

**Dónde se rompe:** cuando se trata como si fuera la imagen: lo que se escribe dentro muere con
`docker rm` (M01-03), y un nombre ya usado da `Conflict. The container name "/m01-01-hola" is already in use`.

**Lo usas en:** <!--usos:contenedor-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-cic](../M01-fundamentos-contenedores/02-ciclo-de-vida-de-un-contenedor.md) · [03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md)<!--/usos-->

Relacionado: [imagen](#imagen), [capa escribible](#capa-escribible), [estados del contenedor](#estados-del-contenedor)

<a id="imagen"></a>
### Imagen

**Qué es:** la plantilla de solo lectura de la que se crean contenedores: una pila de capas de
ficheros más la configuración de arranque (comando, puertos, variables por defecto). Es lo que se
distribuye; el contenedor es su instancia con estado.

**En el curso:** en M01 son de otros (`nginx:1.27-alpine`, `hello-world`); desde M02 las construyes
tú (`saludos:m02-01`, 134 MB). La misma imagen es la que ejecuta Kubernetes en M07.

**Dónde se rompe:** «he cambiado un fichero en la imagen» suele ser un cambio en la capa escribible
de un contenedor; y Docker no deja borrar sin forzar una imagen que usa un contenedor existente.

**Lo usas en:** <!--usos:imagen-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-cic](../M01-fundamentos-contenedores/02-ciclo-de-vida-de-un-contenedor.md) · [03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md)<!--/usos-->

Relacionado: [contenedor](#contenedor), [Dockerfile](02-imagenes.md#dockerfile), [capa](02-imagenes.md#capa)

<a id="registro"></a>
### Registro

**Qué es:** un servidor HTTP que guarda imágenes (capas y manifiestos) y les asigna nombres y
etiquetas para descargarlas (`docker pull`) o subirlas (`docker push`). Es a las imágenes lo que
PyPI o npm a los paquetes.

**En el curso:** Docker Hub, del que bajan `nginx`, `postgres` y `python` desde M01; un registro
privado `registry:2` en `localhost:8061` en M06-01 y GHCR desde el pipeline de M06-02.

**Dónde se rompe:** Docker Hub limita las descargas anónimas (`toomanyrequests: You have reached your
pull rate limit`, M01-01); un nombre sin registro delante se publica en Docker Hub (M06-01).

**Lo usas en:** <!--usos:registro-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-cic](../M01-fundamentos-contenedores/02-ciclo-de-vida-de-un-contenedor.md) · [M02](../M02-construccion-de-imagenes/README.md) · [02-lab](../M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md) · [05-lab](../M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md)<!--/usos-->

Relacionado: [registros: mapa y comparación](06-publicacion-seguridad.md#mapa), [nombre completo](06-publicacion-seguridad.md#nombre-completo), [digest](02-imagenes.md#digest)

<a id="motor"></a>
### Motor (daemon, `dockerd`)

**Qué es:** el servicio que hace el trabajo: descarga imágenes del registro, crea los contenedores,
los arranca y los vigila. Atiende una API; nunca se le habla directamente, sino a través del cliente.

**En el curso:** el Docker del Codespace. `docker version` responde en dos partes, `Client` y
`Server`; la segunda es el motor (API 1.51 en M01-01).

**Dónde se rompe:** si no responde, solo sale la sección `Client` y aparece `Cannot connect to the
Docker daemon at unix:///var/run/docker.sock` (M01-01, con `DOCKER_HOST` apuntando a ningún sitio).

**Lo usas en:** <!--usos:motor-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-cic](../M01-fundamentos-contenedores/02-ciclo-de-vida-de-un-contenedor.md) · [03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [M02](../M02-construccion-de-imagenes/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [02-lab](../M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md)<!--/usos-->

Relacionado: [cliente Docker](#cliente-docker), [socket de Docker](#socket-de-docker)

<a id="cliente-docker"></a>
### Cliente Docker

**Qué es:** el comando `docker`. No arranca nada: traduce cada orden a peticiones HTTP a la API del
motor y muestra lo que le devuelve. Por eso cliente y motor pueden estar en máquinas distintas.

**En el curso:** `docker version` en M01-01 enseña las dos versiones; el mensaje de `hello-world`
cuenta el recorrido cliente → motor → registro → contenedor → motor → cliente.

**Dónde se rompe:** confundir sus errores con los del motor: el cliente responde aunque el motor esté
caído. Y `docker build` envía el contexto desde el cliente: con motor remoto, un contexto grande se
nota (M02-02).

**Lo usas en:** <!--usos:cliente-docker-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-lab](../M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md)<!--/usos-->

Relacionado: [motor](#motor), [contexto de construcción](02-imagenes.md#contexto-de-construccion)

<a id="socket-de-docker"></a>
### Socket de Docker

**Qué es:** el fichero `/var/run/docker.sock` por el que el cliente habla con la API del motor en la
misma máquina. Quien puede escribir en él controla el motor entero.

**En el curso:** sale en el error `Cannot connect to the Docker daemon at unix:///var/run/docker.sock`
(M01-01), y en M06-03 Trivy se ejecuta en un contenedor con `-v /var/run/docker.sock:/var/run/docker.sock`
para poder leer las imágenes locales.

**Dónde se rompe:** `permission denied while trying to connect to the Docker daemon socket` si tu
usuario no tiene permiso (terminal abierta antes de terminar la preparación del Codespace, M01-01).
Montarlo en un contenedor es darle acceso total al Docker del anfitrión.

**Lo usas en:** <!--usos:socket-de-docker-->[01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md)<!--/usos-->

Relacionado: [motor](#motor), [Trivy](06-publicacion-seguridad.md#trivy)

<a id="namespaces"></a>
### Namespaces

**Qué es:** el mecanismo del kernel que limita lo que **ve** un proceso: sus propios procesos (su
PID es 1), su red e IP, su nombre de máquina, sus usuarios y su `/`.

**En el curso:** en M01-00, `docker top m01-04-eco` y `ps -p 172831` enseñan el mismo proceso
`node ./index.js` con el mismo PID: dentro cree ser el único programa; fuera es uno más.

**Dónde se rompe:** el aislamiento es la frontera del kernel, no de hardware: un proceso root dentro
del contenedor es root en lo que se le monte (M06-04).

**Lo usas en:** <!--usos:namespaces-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md)<!--/usos-->

Relacionado: [cgroups](#cgroups), [PID 1](05-diagnostico.md#pid-1)

<a id="cgroups"></a>
### Cgroups

**Qué es:** el mecanismo del kernel que limita lo que **gasta** un proceso: CPU, memoria, número de
procesos y E/S. Si supera el límite de memoria, el kernel lo mata; si pide más CPU, espera.

**En el curso:** `docker stats --no-stream` en M05-00 lee estas cuentas (CPU, memoria, red y
procesos de cada contenedor) para descartar la falta de recursos.

**Dónde se rompe:** un contenedor muerto por falta de memoria termina con `137` y `OOMKilled` en
`docker inspect` (M05).

**Lo usas en:** <!--usos:cgroups-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md)<!--/usos-->

Relacionado: [namespaces](#namespaces), [`docker stats`](05-diagnostico.md#docker-stats), [código de salida](05-diagnostico.md#codigo-de-salida)

<a id="maquina-virtual"></a>
### Máquina virtual

**Qué es:** un ordenador emulado sobre un hipervisor, con su propio kernel y su sistema operativo
completo. Virtualiza el hardware; un contenedor virtualiza solo lo que ve el proceso.

**En el curso:** como contraste en M01-00. El Codespace es un Linux, así que los contenedores corren
sin capa extra; Docker Desktop en Windows y macOS sí arranca una VM Linux pequeña por debajo.

**Dónde se rompe:** esperar de un contenedor lo que da una VM: un contenedor Linux no ejecuta Windows
ni arranca otro kernel.

**Lo usas en:** <!--usos:maquina-virtual-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md)<!--/usos-->

Relacionado: [comparación contenedor o VM](#comparacion-contenedor-vm), [contenedor](#contenedor)

<a id="etiqueta"></a>
### Etiqueta (*tag*)

**Qué es:** la parte del nombre de una imagen tras `:` que nombra una versión (`1.27-alpine`, `42`,
`1.1.0`). Si no se escribe ninguna, Docker usa `latest`. Es un puntero que se puede mover a otra imagen.

**En el curso:** `nginx:1.27-alpine` y `mendhak/http-https-echo:42` en M01; `saludos-m02-06:1.0.0`,
`1.0`, `1` y `latest` en M02-06; `1.1.0` y `sha-f4a0dab` en el registro de M06-01.

**Dónde se rompe:** al moverse: en M02-06, `latest` y `1` pasaron de `cda7…` a `231a…` y dejaron dos
contenedores del mismo `docker run` con versiones distintas. No confundir con la
[etiqueta OCI](02-imagenes.md#etiqueta-oci), que es un metadato dentro de la imagen.

**Lo usas en:** <!--usos:etiqueta-->[00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-cic](../M01-fundamentos-contenedores/02-ciclo-de-vida-de-un-contenedor.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [M02](../M02-construccion-de-imagenes/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [03-lab](../M02-construccion-de-imagenes/03-lab-capas-y-cache.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [M06](../M06-publicacion-cicd-seguridad/README.md) · [00-de-](../M06-publicacion-cicd-seguridad/00-de-la-imagen-al-registro.md) · [01-lab](../M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md) · [02-lab](../M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md) · [03-lab](../M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md)<!--/usos-->

Relacionado: [etiqueta, ID y digest](02-imagenes.md#comparacion-identidad), [`latest`](02-imagenes.md#latest), [etiqueta inmutable o móvil](06-publicacion-seguridad.md#etiqueta-inmutable)

<a id="capa-escribible"></a>
### Capa escribible

**Qué es:** la capa vacía que el motor pone encima de la imagen al crear cada contenedor. Todo lo que
el contenedor añade (`A`), cambia (`C`) o borra (`D`) va ahí. Sobrevive a `docker stop` y desaparece
con `docker rm`.

**En el curso:** `nota.html` en `m01-03-web`: `docker diff` enseña `A /usr/share/nginx/html/nota.html`,
la nota sigue tras `stop` + `start` y se pierde al eliminar y recrear (M01-03).

**Dónde se rompe:** datos que importan guardados ahí (se pierden en el siguiente despliegue); y borrar
dentro no adelgaza la imagen: `D …/index.html` y la imagen sigue teniendo `index.html`.

**Lo usas en:** <!--usos:capa-escribible-->[M01](../M01-fundamentos-contenedores/README.md) · [00-con](../M01-fundamentos-contenedores/00-contenedores-e-imagenes.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [02-cic](../M01-fundamentos-contenedores/02-ciclo-de-vida-de-un-contenedor.md) · [03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [01-lab](../M03-persistencia-redes-configuracion/01-lab-volumenes.md)<!--/usos-->

Relacionado: [volumen con nombre](03-datos-red-configuracion.md#volumen), [tmpfs](#tmpfs), [`--read-only`](06-publicacion-seguridad.md#read-only)

<a id="estados-del-contenedor"></a>
### Estados del contenedor (ciclo de vida)

**Qué es:** el recorrido de un contenedor: `Created` (creado sin arrancar), `Up`/`running` (proceso
en marcha), `Exited` (proceso terminado, contenedor conservado) y eliminado. `docker run` hace
crear + arrancar de una vez.

**En el curso:** M01-02 sigue `m01-02-web` con `docker create`, `start`, `stop`, `start` y `rm`: el
ID se mantiene y el PID cambia en cada arranque. `hello-world` queda en `Exited (0)` al instante.

**Dónde se rompe:** `docker ps` solo lista los que están en marcha (usa `-a`); y `docker exec` sobre
uno parado da `container <ID> is not running` (M01-03).

**Lo usas en:** <!--usos:estados-del-contenedor-->[03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md)<!--/usos-->

Relacionado: [código de salida](05-diagnostico.md#codigo-de-salida), [iniciado o disponible](05-diagnostico.md#iniciado-disponible)

<a id="publicacion-de-puertos"></a>
### Publicación de puertos (`-p`)

**Qué es:** la regla `-p anfitrión:contenedor` que abre un puerto **del anfitrión** y lo lleva a un
puerto del contenedor. Se fija al crear el contenedor. Entre contenedores de la misma red no hace falta.

**En el curso:** `-p 8014:9000` con `HTTP_PORT=9000` en M01-04; `-p 8021:8000` en M02-01;
`-p 8033:8000` en la API de M03-03 y nada en la base de datos; `ports: ["8041:8000"]` en Compose (M04-01).

**Dónde se rompe:** el puerto de la derecha no es el que escucha el proceso → `curl: (56) Recv failure:
Connection reset by peer` con el contenedor `Up` (M01-04, y `8052->5000` en M05-02); otro contenedor
ya lo usa → `Bind for 0.0.0.0:8014 failed: port is already allocated`.

**Lo usas en:** <!--usos:publicacion-de-puertos-->[M01](../M01-fundamentos-contenedores/README.md) · [03-lab](../M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [M02](../M02-construccion-de-imagenes/README.md) · [01-lab](../M02-construccion-de-imagenes/01-lab-primer-dockerfile.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md) · [02-lab](../M03-persistencia-redes-configuracion/02-lab-bind-mount-para-desarrollar.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [00-de-](../M04-docker-compose/00-de-comandos-a-compose.md) · [01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [04-lab](../M04-docker-compose/04-lab-perfiles.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)<!--/usos-->

Relacionado: [`EXPOSE`](03-datos-red-configuracion.md#expose), [red definida por el usuario](03-datos-red-configuracion.md#red-definida-por-el-usuario), [NodePort](07-orquestacion.md#nodeport)

<a id="variable-de-entorno"></a>
### Variable de entorno

**Qué es:** un valor `CLAVE=valor` que recibe el proceso del contenedor. Se fija al crearlo con `-e`
(o `--env-file`, o `environment:` en Compose); la imagen puede traer valores por defecto con `ENV`.

**En el curso:** `HTTP_PORT`, `LOG_IGNORE_PATH` y `ECHO_BACK_TO_CLIENT` en `m01-04-eco`; `DB_HOST`
en M03-03; `APP_SALUDO` y `APP_ENTORNO` en M03-04; `DATABASE_URL` en Compose (M04).

**Dónde se rompe:** cambiarla con `docker restart`: `docker inspect` muestra las mismas variables
(hay que recrear el contenedor). Y no es sitio para contraseñas: la enseñan `docker inspect` y
`/proc/1/environ` (M03-05).

**Lo usas en:** <!--usos:variable-de-entorno-->[M01](../M01-fundamentos-contenedores/README.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md) · [M02](../M02-construccion-de-imagenes/README.md) · [00-ana](../M02-construccion-de-imagenes/00-anatomia-de-un-dockerfile.md) · [05-lab](../M02-construccion-de-imagenes/05-lab-imagen-base.md) · [06-lab](../M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md) · [M03](../M03-persistencia-redes-configuracion/README.md) · [03-lab](../M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md) · [04-lab](../M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md) · [05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [01-lab](../M04-docker-compose/01-lab-primer-compose.md) · [03-lab](../M04-docker-compose/03-lab-compose-para-desarrollo.md) · [04-lab](../M04-docker-compose/04-lab-perfiles.md) · [00-pro](../M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md) · [02-lab](../M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [precedencia de configuración](03-datos-red-configuracion.md#precedencia), [fichero de entorno](03-datos-red-configuracion.md#env-file), [secreto](03-datos-red-configuracion.md#secreto)

<a id="logs"></a>
### Logs del contenedor

**Qué es:** lo que el proceso principal escribe en su salida estándar y de error, que el motor guarda
y `docker logs` (o `docker compose logs`) enseña sin entrar en el contenedor. `-f` se queda siguiendo.

**En el curso:** la primera línea de `docker logs m01-04-eco` dice el puerto real (`Listening on
ports 9000`); en M05 los logs son el segundo paso del diagnóstico, tras `ps`.

**Dónde se rompe:** logs con ruido (cada `/salud` añadía un JSON completo en M01-04) o aplicaciones
que escriben en un fichero dentro del contenedor: `docker logs` no lo ve.

**Lo usas en:** <!--usos:logs-->[M01](../M01-fundamentos-contenedores/README.md) · [01-lab](../M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md) · [04-lab](../M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md)<!--/usos-->

Relacionado: [diagnóstico por evidencias](05-diagnostico.md#diagnostico-por-evidencias)

<a id="tmpfs"></a>
### tmpfs

**Qué es:** un sistema de ficheros en la memoria del anfitrión montado en una ruta del contenedor
(`--tmpfs /tmp`). Nunca se escribe en disco y desaparece al parar el contenedor.

**En el curso:** los temporales de nginx con `--read-only` en M01-03; los datos de PostgreSQL de
pruebas en `tmpfs` en M05-01; `/tmp` en la API de solo lectura de M06-04.

**Dónde se rompe:** `--read-only` sin un tmpfs para `/tmp`: `Exited (255)` y `No usable temporary
directory found` (M06-04). Y lo que va a tmpfs no sobrevive a nada: ni a un `docker stop`.

**Lo usas en:** <!--usos:tmpfs-->[M03](../M03-persistencia-redes-configuracion/README.md) · [00-dat](../M03-persistencia-redes-configuracion/00-datos-y-redes-en-docker.md)<!--/usos-->

Relacionado: [volumen, bind mount o tmpfs](03-datos-red-configuracion.md#comparacion-almacenamiento), [`--read-only`](06-publicacion-seguridad.md#read-only)
