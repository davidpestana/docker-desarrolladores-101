# Lab — Usuario no privilegiado

[← Página anterior](03-lab-escaneo-de-vulnerabilidades.md) · [Siguiente página →](05-lab-secretos-en-el-build.md)

En este lab practicas el **[mínimo privilegio](../glosario/06-publicacion-seguridad.md#minimo-privilegio) en la imagen**: una API mínima que dice con qué usuario
corre y escribe un informe en `/datos` se ejecuta primero como root, compruebas lo que eso permite
dentro del contenedor y en tu carpeta, y la cambias para que corra con un usuario propio sin
privilegios. Después reduces aún más lo que puede hacer con un [sistema de ficheros de solo lectura](../glosario/06-publicacion-seguridad.md#read-only).
El ejercicio está en `ejercicios/M06-04-usuario-no-privilegiado/`.

### Objetivo

Comprender qué significa ejecutar un contenedor con el mínimo privilegio: cómo funciona el usuario
de una imagen, cómo debe declararse, cómo se detecta que una imagen corre como root y qué se rompe
al quitarle privilegios, y cómo se mejora reduciendo lo que el proceso puede tocar.

### Punto de partida

- Codespace del curso abierto, con una terminal.
- Ejercicio: `ejercicios/M06-04-usuario-no-privilegiado/` con la API (`app.py`), su `requirements.txt`
  y un `Dockerfile` sin instrucción `USER`.
- La API tiene dos rutas: `GET /` devuelve usuario, UID y GID del proceso; `POST /informe` añade una
  línea a `/datos/informe.txt`.
- Puerto: `8064`.

Entra en la carpeta del ejercicio:

```bash
# Carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M06-04-usuario-no-privilegiado
```

Si repites el lab, borra antes lo que dejó la vez anterior:

```bash
# Contenedor, imágenes y volumen de este lab
docker rm -f m06-usuario
docker rmi m06-usuario:root m06-usuario:app m06-usuario:chown
docker volume rm m06-usuario-datos
```

```bash
# Carpeta de salida del bind mount (puede tener ficheros de root: se borran porque la carpeta es tuya)
rm -rf salida
```

### Qué está pasando

Si un [Dockerfile](../glosario/02-imagenes.md#dockerfile) no dice `USER`, el proceso del contenedor corre como **root** (UID 0). El contenedor
lo aísla, pero ese root sigue pudiendo cambiar cualquier fichero de la imagen, instalar paquetes y
escribir como root en todo lo que se le monte. Si alguien explota un fallo de la aplicación, hereda
esos permisos; y si además hay un fallo en el aislamiento, se los lleva al host.

| En la realidad | En este laboratorio |
|----------------|---------------------|
| Servicio web expuesto | API Flask con gunicorn en `8064` |
| Atacante que consigue ejecutar comandos en el contenedor | `docker exec m06-usuario …` |
| Carpeta compartida con el host o [volumen](../glosario/03-datos-red-configuracion.md#volumen) de datos | [Bind mount](../glosario/03-datos-red-configuracion.md#bind-mount) `salida/` → `/datos` y volumen `m06-usuario-datos` |
| Usuario de servicio sin privilegios | `app`, UID/GID `10001` |
| Política del clúster («no se admiten contenedores root») | El reto: un script que rechaza imágenes sin `USER` |

### 1 — Construir y arrancar la API tal cual

```bash
# Imagen sin USER
docker build -t m06-usuario:root .
```

Crea tú la carpeta que vas a montar (así es tuya y no de root):

```bash
# Carpeta del host donde la API dejará su informe
mkdir -p salida
```

```bash
# API con la carpeta salida montada en /datos
docker run -d --name m06-usuario -p 8064:8000 -v "$PWD/salida:/datos" m06-usuario:root
```

### 2 — Preguntar a la API con qué usuario corre

```bash
# Usuario, UID y GID del proceso de la API
curl -s http://localhost:8064/
```

**Resultado esperado:**

```text
{"gid":0,"uid":0,"usuario":"root"}
```

### 3 — Ver la identidad desde dentro

`docker exec` sin `--user` entra con el mismo usuario que el contenedor:

```bash
# Identidad de un comando lanzado dentro del contenedor
docker exec m06-usuario id
```

**Resultado esperado:**

```text
uid=0(root) gid=0(root) groups=0(root)
```

### 4 — Hacer lo que haría un intruso

Con root dentro del contenedor se puede, por ejemplo, añadir un usuario con UID 0 a `/etc/passwd`:

```bash
# Añade una cuenta «intruso» con privilegios de root
docker exec m06-usuario sh -c "echo intruso:x:0:0::/root:/bin/sh >> /etc/passwd"
```

```bash
# Las dos últimas líneas de /etc/passwd
docker exec m06-usuario tail -n 2 /etc/passwd
```

**Resultado esperado:**

```text
nobody:x:65534:65534:nobody:/nonexistent:/usr/sbin/nologin
intruso:x:0:0::/root:/bin/sh
```

**Cómo se lee:** sin error y sin pedir nada. Del mismo modo se podría cambiar `app.py`, instalar
herramientas con `apt-get` o leer cualquier fichero del contenedor.

### 5 — Ver lo que root deja en tu carpeta

Pide a la API que escriba su informe en `/datos`, que es tu carpeta `salida`:

```bash
# La API escribe /datos/informe.txt
curl -s -X POST http://localhost:8064/informe
```

**Resultado esperado:**

```text
{"fichero":"/datos/informe.txt"}
```

```bash
# Dueño del fichero en tu carpeta
ls -l salida
```

**Resultado esperado** (la fecha cambia):

```text
total 4
-rw-r--r-- 1 root root 41 Nov 30 22:25 informe.txt
```

Intenta añadirle una línea desde tu terminal:

```bash
# Escribe en el fichero como tu usuario
echo "nota mía" >> salida/informe.txt
```

**Resultado esperado:**

```text
bash: salida/informe.txt: Permission denied
```

**Cómo se lee:** el UID 0 del contenedor es el UID 0 del host. Un contenedor root deja en las carpetas
montadas ficheros que tu usuario no puede modificar (y, si la carpeta la hubiera creado Docker, ni
borrar sin `sudo`).

### 6 — Ver qué usuario declara la imagen

```bash
# Usuario configurado en la imagen (vacío = root)
docker inspect --format '{{.Config.User}}' m06-usuario:root
```

**Resultado esperado** (una línea vacía):

```text

```

### 7 — Crear un usuario propio en el Dockerfile

Abre el `Dockerfile`:

```bash
# Dockerfile del ejercicio
code Dockerfile
```

Haz tres cambios. Justo debajo de `FROM`, crea el grupo y el usuario `app` con UID/GID fijos, sin
directorio personal ni shell de inicio de sesión:

```dockerfile
# Usuario y grupo de sistema, con UID/GID fijos y sin shell de inicio de sesión
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app
```

Cambia `RUN mkdir /datos` para que `/datos` sea de `app` (es lo único que necesita escribir):

```dockerfile
# Lo único que app necesita escribir es /datos
RUN mkdir /datos && chown app:app /datos
```

Y antes de `EXPOSE`, cambia de usuario. En número, para que cualquier [orquestador](../glosario/07-orquestacion.md#orquestador) pueda comprobar que
no es root sin leer el `/etc/passwd` de la imagen:

```dockerfile
# A partir de aquí, y al ejecutar el contenedor, todo corre como app
USER 10001:10001
```

`COPY app.py .` se queda como está: el código sigue siendo de root, así que `app` puede leerlo y
ejecutarlo pero no cambiarlo. El `Dockerfile` completo está en `solucion/Dockerfile`.

```bash
# Imagen con usuario propio
docker build -t m06-usuario:app .
```

### 8 — Arrancar la API con el usuario nuevo

Sustituye el contenedor y borra el informe de root:

```bash
# Quita el contenedor anterior
docker rm -f m06-usuario
```

```bash
# Borra el informe que dejó root (se puede: la carpeta salida es tuya)
rm -f salida/informe.txt
```

```bash
# Misma API, misma carpeta, imagen nueva
docker run -d --name m06-usuario -p 8064:8000 -v "$PWD/salida:/datos" m06-usuario:app
```

```bash
# ¿Con quién corre ahora?
curl -s http://localhost:8064/
```

**Resultado esperado:**

```text
{"gid":10001,"uid":10001,"usuario":"app"}
```

### 9 — Repetir lo que hizo el intruso

```bash
# Identidad dentro del contenedor
docker exec m06-usuario id
```

**Resultado esperado:**

```text
uid=10001(app) gid=10001(app) groups=10001(app)
```

```bash
# Intenta añadir la cuenta de root
docker exec m06-usuario sh -c "echo intruso:x:0:0::/root:/bin/sh >> /etc/passwd"
```

**Resultado esperado:**

```text
sh: 1: cannot create /etc/passwd: Permission denied
```

```bash
# Intenta cambiar el código de la API
docker exec m06-usuario sh -c "echo print >> /app/app.py"
```

**Resultado esperado:**

```text
sh: 1: cannot create /app/app.py: Permission denied
```

```bash
# Usuario declarado en la imagen nueva
docker inspect --format '{{.Config.User}}' m06-usuario:app
```

**Resultado esperado:**

```text
10001:10001
```

### 10 — Ver qué se rompe: la carpeta montada

Pide el informe otra vez:

```bash
# La API intenta escribir en /datos, que es tu carpeta salida
curl -s -X POST http://localhost:8064/informe
```

**Resultado esperado:**

```text
{"error":"[Errno 13] Permission denied: '/datos/informe.txt'"}
```

**Cómo se lee:** el `chown app:app /datos` del Dockerfile no sirve aquí: el bind mount tapa ese
directorio con tu carpeta `salida`, que es de tu usuario (UID 1000 en el Codespace) y en la que el
UID 10001 no puede escribir. Es el primer fallo que aparece al dejar de ser root, y la tentación es
volver a root. Hay dos arreglos mejores.

### 11 — Arreglo para desarrollo: correr con tu UID

En desarrollo, con un bind mount, lo práctico es que el contenedor corra con **tu** UID y GID:

```bash
# Quita el contenedor
docker rm -f m06-usuario
```

```bash
# --user: sustituye al USER de la imagen por tu UID:GID
docker run -d --name m06-usuario -p 8064:8000 -v "$PWD/salida:/datos" --user "$(id -u):$(id -g)" m06-usuario:app
```

```bash
# ¿Con quién corre ahora?
curl -s http://localhost:8064/
```

**Resultado esperado:**

```text
{"gid":1000,"uid":1000,"usuario":null}
```

```bash
# Escribe el informe
curl -s -X POST http://localhost:8064/informe
```

**Resultado esperado:**

```text
{"fichero":"/datos/informe.txt"}
```

```bash
# Dueño del fichero (verás tu usuario; en el Codespace, codespace)
ls -l salida
```

**Resultado esperado:**

```text
total 4
-rw-r--r-- 1 vscode   vscode    41 Nov 30 22:26 informe.txt
```

**Cómo se lee:** el fichero es tuyo y puedes editarlo. `usuario` es `null` porque el UID 1000 no
existe en el `/etc/passwd` de la imagen: el proceso funciona igual (Linux solo usa números), solo
que no tiene nombre. La API lo tiene previsto; muchos programas no.

### 12 — Arreglo para ejecución: un volumen con nombre

Fuera de desarrollo, los datos van en un volumen. Un volumen nuevo se crea con el contenido y los
permisos del directorio de la imagen, así que `/datos` llega ya como `app:app`:

```bash
# Quita el contenedor
docker rm -f m06-usuario
```

```bash
# Volumen con nombre en /datos y el USER de la imagen
docker run -d --name m06-usuario -p 8064:8000 -v m06-usuario-datos:/datos m06-usuario:app
```

```bash
# Escribe el informe
curl -s -X POST http://localhost:8064/informe
```

**Resultado esperado:**

```text
{"fichero":"/datos/informe.txt"}
```

```bash
# Dueño numérico del fichero dentro del volumen
docker exec m06-usuario ls -ln /datos
```

**Resultado esperado** (la fecha cambia):

```text
total 4
-rw-r--r-- 1 10001 10001 41 Nov 30 21:26 informe.txt
```

## Comprueba tu entendimiento

**`--user` manda sobre `USER`**
Ejecuta `docker run --rm --user 0 m06-usuario:app id`.
→ `uid=0(root) gid=0(root) groups=0(root)`: quien lanza el contenedor puede volver a root. `USER` fija
el valor por defecto; impedir que se cambie es tarea del orquestador (en [Kubernetes](../glosario/07-orquestacion.md#kubernetes),
`runAsNonRoot: true`).

**El código no es del usuario de la API**
Ejecuta `docker run --rm m06-usuario:app ls -l /app`.
→ `app.py` y `requirements.txt` aparecen como `root root`: `app` los lee, pero no puede cambiarlos.

## Investiga

**¿Y si copias el código con `--chown`?** Es habitual ver `COPY --chown=app:app . .` en los
Dockerfiles. Cambia en el tuyo `COPY app.py .` por `COPY --chown=app:app app.py .` y construye otra
[etiqueta](../glosario/01-contenedores.md#etiqueta):

```bash
# Variante con el código del usuario app
docker build -q -t m06-usuario:chown .
```

```bash
# Dueño de los ficheros de /app
docker run --rm m06-usuario:chown ls -l /app
```

```text
total 8
-rw-rw-r-- 1 app  app  908 Nov 30 21:25 app.py
-rw-rw-r-- 1 root root  30 Nov 30 21:25 requirements.txt
```

```bash
# El usuario de la API intenta cambiar su propio código
docker run --rm m06-usuario:chown sh -c "echo \"# cambiado desde dentro\" >> /app/app.py && tail -n 1 /app/app.py"
```

```text
# cambiado desde dentro
```

Ahora el proceso de la API puede reescribir su propio código. `--chown` es para lo que la aplicación
**tiene** que escribir (una carpeta de datos, de subidas, de caché), no para el código. Vuelve a dejar
`COPY app.py .` y vuelve a construir `m06-usuario:app` con el bloque del paso 7.

**¿Qué herramientas le quedan a un intruso?** Mira qué hay en la imagen:

```bash
# Busca algunas herramientas en el PATH de la imagen
docker run --rm m06-usuario:app sh -c 'for p in apt-get pip python curl wget gcc; do command -v $p || echo "$p: no está"; done'
```

```text
/usr/bin/apt-get
/usr/local/bin/pip
/usr/local/bin/python
curl: no está
wget: no está
gcc: no está
```

La base `slim` ya deja fuera descargadores y compiladores. Quedan `sh`, `apt-get` y `pip`: sin root,
`apt-get` no puede instalar nada, pero `pip install --user` sí podría descargar paquetes. Una base
[distroless](../glosario/02-imagenes.md#distroless) (sin shell ni gestor de paquetes) quita también eso.

## Experimenta

**¿Arranca la API con el sistema de ficheros de solo lectura?** `--read-only` monta la imagen sin
escritura: nada de lo que hay en ella se puede cambiar, ni siquiera con un fallo de la aplicación. Los
volúmenes siguen siendo de escritura. Antes de lanzarlo, predice: ¿la API arranca?, ¿podrá escribir
su informe en el volumen?

```bash
# Quita el contenedor
docker rm -f m06-usuario
```

```bash
# Imagen en solo lectura, con el volumen de datos
docker run -d --name m06-usuario -p 8064:8000 -v m06-usuario-datos:/datos --read-only m06-usuario:app
```

Espera 3 s y mira su estado:

```bash
# Estado del contenedor
docker ps -a --filter name=m06-usuario --format "{{.Status}}"
```

```text
Exited (255) 2 seconds ago
```

```bash
# Últimas líneas del log
docker logs m06-usuario 2>&1 | tail -n 5
```

```text
    tempdir = _get_default_tempdir()
              ^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/tempfile.py", line 224, in _get_default_tempdir
    raise FileNotFoundError(_errno.ENOENT,
FileNotFoundError: [Errno 2] No usable temporary directory found in ['/tmp', '/var/tmp', '/usr/tmp', '/app']
```

No arranca: gunicorn necesita un directorio temporal escribible para sus trabajadores. La solución
no es quitar `--read-only`, sino darle un `/tmp` en memoria:

```bash
# Quita el contenedor parado
docker rm -f m06-usuario
```

```bash
# Solo lectura + /tmp en memoria (tmpfs)
docker run -d --name m06-usuario -p 8064:8000 -v m06-usuario-datos:/datos --read-only --tmpfs /tmp m06-usuario:app
```

```bash
# El informe va al volumen
curl -s -X POST http://localhost:8064/informe
```

```text
{"fichero":"/datos/informe.txt"}
```

```bash
# Escribir en la imagen
docker exec m06-usuario sh -c "echo hola > /app/prueba"
```

```text
sh: 1: cannot create /app/prueba: Read-only file system
```

El proceso solo puede escribir donde tú has decidido: el volumen de datos y un `/tmp` que desaparece
al parar el contenedor.

## Reto

### 1 — Rechazar imágenes que corren como root

**La situación:** el equipo de plataforma quiere que el [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) rechace cualquier imagen que vaya a
ejecutarse como root, antes de publicarla. Un compañero propone «mirar el Dockerfile», pero no todas
las imágenes salen de un Dockerfile que se tenga a mano.

**Qué haces:** escribe una comprobación de una línea en bash que, para `m06-usuario:root` y
`m06-usuario:app`, lea el usuario declarado en la imagen y escriba `RECHAZADA` o `ACEPTADA`.

**Pistas:** el dato está en `docker inspect --format '{{.Config.User}}'`. Una imagen corre como root
si ese valor está vacío, es `root` o empieza por `0` (`0`, `0:0`). En bash, `${usuario%%:*}` se queda
con lo que hay antes de los dos puntos.

**Lo que buscas:** `RECHAZADA` para `m06-usuario:root` y `ACEPTADA` con `10001:10001` para `m06-usuario:app`.

<details>
<summary>Ver solución</summary>

```bash
# Comprueba el usuario declarado en cada imagen
for imagen in m06-usuario:root m06-usuario:app; do usuario=$(docker inspect --format "{{.Config.User}}" $imagen); if [ -z "$usuario" ] || [ "$usuario" = "root" ] || [ "${usuario%%:*}" = "0" ]; then echo "RECHAZADA $imagen: corre como root"; else echo "ACEPTADA  $imagen: corre como $usuario"; fi; done
```

```text
RECHAZADA m06-usuario:root: corre como root
ACEPTADA  m06-usuario:app: corre como 10001:10001
```

La comprobación mira la imagen, no el Dockerfile: vale para cualquier imagen, también las de
terceros. Su límite es que un `USER app` (con nombre) pasaría aunque `app` tuviera UID 0 en el
`/etc/passwd` de la imagen; por eso conviene declarar `USER` con números. En un pipeline, el `echo
RECHAZADA` iría con un `exit 1` para parar la publicación.

**La regla:** el usuario es parte del contrato de la imagen: se declara en número con `USER`, se
comprueba antes de publicar y el orquestador lo hace cumplir al ejecutar.

</details>

### Cierre del lab

```bash
# Contenedor, imágenes y volumen del lab
docker rm -f m06-usuario
docker rmi m06-usuario:root m06-usuario:app m06-usuario:chown
docker volume rm m06-usuario-datos
```

```bash
# Carpeta del bind mount
rm -rf salida
```

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `{"error":"[Errno 13] Permission denied: '/datos/informe.txt'"}` | El UID del contenedor no puede escribir en la carpeta montada | En desarrollo, `--user "$(id -u):$(id -g)"` (paso 11); fuera, un volumen con nombre (paso 12) |
| `bash: salida/informe.txt: Permission denied` desde tu terminal | El fichero lo creó root desde un contenedor | Bórralo (la carpeta es tuya) y usa la imagen con `USER` o `--user` |
| `rm: cannot remove 'salida/…': Permission denied` | La carpeta `salida` la creó Docker (como root) al no existir | Crea siempre la carpeta antes con `mkdir -p salida`; para borrarla, el bloque de abajo |
| `useradd: group 'app' does not exist` al construir | Has puesto el `useradd` sin el `groupadd` antes | Copia el bloque del paso 7 completo |
| El contenedor sale con `No usable temporary directory found` | `--read-only` sin un `/tmp` escribible | Añade `--tmpfs /tmp` |
| `"usuario":null` en la respuesta | El UID de `--user` no existe en el `/etc/passwd` de la imagen | Es normal con `--user`; el proceso funciona |

```bash
# Borra una carpeta creada por root usando un contenedor (también root) que la monta
docker run --rm -v "$PWD:/trabajo" python:3.12-slim rm -rf /trabajo/salida
```

## Conclusiones

### Qué es el mínimo privilegio en una imagen

Que el proceso de la aplicación tenga solo los permisos que necesita: un usuario propio que no es
root, que puede leer su código pero no cambiarlo, que escribe solo en las carpetas de datos y que,
si es posible, ve el resto del sistema de ficheros [en solo lectura](../glosario/03-datos-red-configuracion.md#solo-lectura).

```text
           root (sin USER)                         app (USER 10001:10001, --read-only)
/etc/passwd   escribible   ── intruso:x:0:0 ──►    Permission denied
/app/app.py   escribible                           Permission denied / Read-only file system
/datos        escribible, ficheros de root         escribible (volumen app:app o --user tuyo)
/tmp          escribible                           tmpfs en memoria
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Usuario propio con UID/GID fijos | `groupadd`/`useradd` con `10001` |
| `USER` en número | `USER 10001:10001` → `.Config.User` = `10001:10001` |
| Código de root, datos del usuario | `COPY app.py .` sin `--chown`; `chown app:app /datos` |
| Datos en volumen | `m06-usuario-datos`, ficheros `10001 10001` |
| Sistema de ficheros de solo lectura | `--read-only --tmpfs /tmp` |
| Base mínima | `slim`: sin `curl`, `wget` ni `gcc` |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Imagen sin `USER` | `uid=0(root)`, `.Config.User` vacío | Un intruso puede cambiarlo todo en el contenedor |
| Root escribe en una carpeta del host | `informe.txt` de `root root`, `Permission denied` al editarlo | Ficheros que el desarrollador no puede tocar |
| Usuario nuevo y bind mount | `[Errno 13] Permission denied` | La tentación de volver a root |
| `COPY --chown` del código | `# cambiado desde dentro` en `app.py` | La aplicación puede modificarse a sí misma |
| `--read-only` sin `/tmp` | `Exited (255)`, `No usable temporary directory found` | El servicio no arranca |

### Cómo se perfecciona

Con bases sin shell ni gestor de paquetes (distroless, que ya trae el usuario `nonroot`) o
[multietapa](../glosario/02-imagenes.md#build-multietapa) que copie solo lo necesario; quitando capacidades del kernel con `--cap-drop ALL` y
evitando escaladas con `--security-opt no-new-privileges`; haciendo cumplir `runAsNonRoot`,
`readOnlyRootFilesystem` y `allowPrivilegeEscalation: false` en Kubernetes, y comprobando el
usuario en el pipeline como en el reto.

### En una frase

> 🔑 Si la imagen no dice `USER`, el contenedor corre como root: declara un usuario propio en
> número, dale solo las carpetas que necesita escribir y deja el resto en solo lectura.
