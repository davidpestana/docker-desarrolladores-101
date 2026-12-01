# Lab — Qué se pierde al eliminar un contenedor

[← Página anterior](02-ciclo-de-vida-de-un-contenedor.md) · [Siguiente página →](04-lab-puertos-variables-y-logs.md)

En este lab practicas la **[capa escribible](../glosario/01-contenedores.md#capa-escribible)** del [contenedor](../glosario/01-contenedores.md#contenedor): el espacio donde va todo lo que un contenedor escribe en su sistema de ficheros. El ejercicio es un servidor web `nginx:1.27-alpine` en el que creas a mano una página, `nota.html`, y la sigues por el [ciclo de vida](../glosario/01-contenedores.md#estados-del-contenedor) del contenedor: la ves con `docker diff`, detienes y arrancas el contenedor, lo eliminas y lo creas otra vez.

### Objetivo

Comprender qué es la capa escribible de un contenedor: cómo funciona sobre la [imagen](../glosario/01-contenedores.md#imagen), cómo debe tratarse en un proyecto real, cómo se detecta que una aplicación guarda datos donde no debe y cómo se evita.

### Punto de partida

- Una terminal en el Codespace del curso (**Terminal → New Terminal**), en `/workspaces/docker-desarrolladores-101`.
- No hace falta carpeta de ejercicio: solo se usa la imagen pública `nginx:1.27-alpine` (se descarga sola la primera vez).
- El lab [publica el puerto](../glosario/01-contenedores.md#publicacion-de-puertos) `8013` del Codespace.

Si repites el lab, elimina antes los contenedores que deja:

```bash
# Borra los contenedores de este lab, si existen
docker rm -f m01-03-web m01-03-ro
```

### Qué está pasando

Una imagen es de solo lectura. Cuando un contenedor arranca, el [motor](../glosario/01-contenedores.md#motor) pone encima de las capas de la imagen una capa vacía que pertenece solo a ese contenedor: la **capa escribible**. Cada fichero que el contenedor crea, modifica o borra queda registrado en ella; la imagen no se toca.

```text
   contenedor m01-03-web
 ┌──────────────────────────────┐
 │ capa escribible (del contenedor)  ← nota.html, pid de nginx, cachés…
 ├──────────────────────────────┤
 │ capas de nginx:1.27-alpine   │  ← solo lectura, compartidas por todos
 │ (index.html, nginx, Alpine…) │     los contenedores de esa imagen
 └──────────────────────────────┘
```

En un proyecto real esto pasa con cualquier cosa que la aplicación escriba en disco: los ficheros que suben los usuarios, una base de datos SQLite, los datos de PostgreSQL, un log en fichero. La pregunta de este lab es práctica: ¿cuándo sobreviven esos datos y cuándo se pierden?

| En un proyecto real | En este laboratorio |
|---------------------|---------------------|
| Ficheros que sube un usuario o datos de una base de datos | `nota.html`, escrita dentro del contenedor |
| Reiniciar el servicio | `docker stop` + `docker start` |
| Desplegar una versión nueva (se sustituye el contenedor) | `docker rm` + `docker run` con la misma imagen |

### 1 — Arrancar el servidor web

Arrancas un contenedor de nginx en segundo plano (`-d`) y publicas su puerto 80 en el puerto `8013` del Codespace, para poder pedirle páginas con `curl`.

```bash
# Crea y arranca el servidor web, publicado en el puerto 8013
docker run -d --name m01-03-web -p 8013:80 nginx:1.27-alpine
```

**Resultado esperado** (el ID cambia en cada ejecución; si es la primera vez, antes salen las líneas de descarga de la imagen):

```text
9202093020c089dba8f2d66321d90360100d624ecb3a421323757ba9235a75e8
```

Comprueba que la página que vas a crear todavía no existe:

```bash
# Pide la página nota.html
curl -s http://localhost:8013/nota.html
```

**Resultado esperado:**

```text
<html>
<head><title>404 Not Found</title></head>
<body>
<center><h1>404 Not Found</h1></center>
<hr><center>nginx/1.27.5</center>
</body>
</html>
```

### 2 — Ver la capa escribible antes de tocar nada

`docker diff` lista lo que hay en la capa escribible del contenedor: lo que ha cambiado respecto a la imagen. El contenedor acaba de arrancar y tú no has escrito nada, así que cabría esperar una lista vacía.

```bash
# Cambios del contenedor respecto a su imagen
docker diff m01-03-web
```

**Resultado esperado** (el orden de las líneas puede variar):

```text
C /etc
C /etc/nginx
C /etc/nginx/conf.d
C /etc/nginx/conf.d/default.conf
C /run
A /run/nginx.pid
C /var
C /var/cache
C /var/cache/nginx
A /var/cache/nginx/uwsgi_temp
A /var/cache/nginx/client_temp
A /var/cache/nginx/fastcgi_temp
A /var/cache/nginx/proxy_temp
A /var/cache/nginx/scgi_temp
```

**Cómo se lee:**

| Letra | Significado | Ejemplo |
|-------|-------------|---------|
| `A` | *Added*: fichero o carpeta nuevo | `/run/nginx.pid`, el fichero con el PID de nginx |
| `C` | *Changed*: modificado, o carpeta con algo cambiado dentro | `/etc/nginx/conf.d/default.conf` |
| `D` | *Deleted*: existía en la imagen y se ha borrado | (aún ninguno) |

No está vacía: nginx ya ha escrito al arrancar. Su script de entrada ha modificado `default.conf` y nginx ha creado sus carpetas temporales y su fichero de PID. Toda aplicación escribe algo; la cuestión es si es algo que te importa conservar.

### 3 — Escribir una página dentro del contenedor

Creas `nota.html` dentro del contenedor, en la carpeta de la que nginx sirve las páginas. `docker exec` ejecuta un comando dentro de un contenedor en marcha; aquí, una línea de `sh` que escribe el fichero.

```bash
# Escribe nota.html dentro del contenedor
docker exec m01-03-web sh -c 'echo "<h1>Nota escrita dentro del contenedor</h1>" > /usr/share/nginx/html/nota.html'
```

No devuelve nada. Pide la página:

```bash
# Pide la página nota.html
curl -s http://localhost:8013/nota.html
```

**Resultado esperado:**

```text
<h1>Nota escrita dentro del contenedor</h1>
```

### 4 — Ver la nota en la capa escribible

```bash
# Cambios del contenedor respecto a su imagen
docker diff m01-03-web
```

**Resultado esperado** (extracto: las líneas nuevas; las del paso 2 siguen ahí):

```text
C /usr
C /usr/share
C /usr/share/nginx
C /usr/share/nginx/html
A /usr/share/nginx/html/nota.html
...
```

`A /usr/share/nginx/html/nota.html`: el fichero está en la capa escribible de `m01-03-web`. La imagen `nginx:1.27-alpine` no lo tiene.

### 5 — Detener el contenedor

Detienes el contenedor, como pasaría al reiniciar la máquina o al parar el servicio.

```bash
# Detiene el contenedor
docker stop m01-03-web
```

```bash
# Estado del contenedor
docker ps -a --filter name=m01-03-web
```

**Resultado esperado:**

```text
CONTAINER ID   IMAGE               COMMAND                  CREATED         STATUS                              PORTS     NAMES
9202093020c0   nginx:1.27-alpine   "/docker-entrypoint.…"   2 seconds ago   Exited (0) Less than a second ago             m01-03-web
```

Con el contenedor detenido no hay nadie escuchando en el puerto `8013`:

```bash
# Pide la página con el contenedor detenido (-S muestra el error)
curl -sS http://localhost:8013/nota.html
```

**Resultado esperado** (la redacción final del error cambia según la versión de `curl`; lo que cuenta es el código `7`, no se puede conectar):

```text
curl: (7) Failed to connect to localhost port 8013 after 0 ms: Could not connect to server
```

### 6 — Arrancarlo otra vez

```bash
# Arranca el mismo contenedor
docker start m01-03-web
```

```bash
# Pide la página nota.html
curl -s http://localhost:8013/nota.html
```

**Resultado esperado:**

```text
<h1>Nota escrita dentro del contenedor</h1>
```

> [!TIP]
> Si `curl` no devuelve nada justo después de `docker start`, nginx aún no ha terminado de arrancar. Espera un segundo y repite.

**Cómo se lee:** la nota ha sobrevivido. Detener un contenedor termina su proceso, pero la capa escribible es del contenedor y el contenedor sigue existiendo.

### 7 — Eliminar el contenedor y crear otro igual

Ahora haces lo que ocurre en cada despliegue: el contenedor viejo se elimina y se crea uno nuevo con la misma imagen y los mismos parámetros. `-f` lo detiene y lo elimina en un solo paso.

```bash
# Detiene y elimina el contenedor
docker rm -f m01-03-web
```

```text
m01-03-web
```

```bash
# Crea uno nuevo, con el mismo nombre, imagen y puerto
docker run -d --name m01-03-web -p 8013:80 nginx:1.27-alpine
```

```bash
# Pide la página nota.html al contenedor nuevo
curl -s http://localhost:8013/nota.html
```

**Resultado esperado:**

```text
<html>
<head><title>404 Not Found</title></head>
<body>
<center><h1>404 Not Found</h1></center>
<hr><center>nginx/1.27.5</center>
</body>
</html>
```

```bash
# Ficheros que hay en la carpeta de páginas del contenedor nuevo
docker exec m01-03-web ls /usr/share/nginx/html
```

```text
50x.html
index.html
```

**Cómo se lee:** mismo nombre, misma imagen, mismo puerto, pero es **otro contenedor** con una capa escribible nueva y vacía. La nota se fue con la capa del contenedor eliminado. Solo quedan los dos ficheros que trae la imagen.

## Comprueba tu entendimiento

**Lo que hay en la imagen no cambia**
Lanza un contenedor de usar y tirar de la misma imagen y lista la carpeta de páginas.

```bash
# Contenedor temporal: lista la carpeta y se elimina al terminar
docker run --rm nginx:1.27-alpine ls /usr/share/nginx/html
```

→ Salen solo `50x.html` e `index.html`. Lo que escribiste en el paso 3 nunca llegó a la imagen.

## Experimenta

Hasta ahora has **añadido** un fichero. ¿Qué pasa si **borras** uno que viene en la imagen? **Antes de ejecutar**, predice tres cosas: qué letra pondrá `docker diff`, qué devolverá nginx al pedir la página de inicio y si la imagen pierde el fichero.

```bash
# Borra la página de inicio dentro del contenedor
docker exec m01-03-web rm /usr/share/nginx/html/index.html
```

```bash
# Cambios en la carpeta de páginas (grep filtra esas líneas)
docker diff m01-03-web | grep usr
```

```text
C /usr
C /usr/share
C /usr/share/nginx
C /usr/share/nginx/html
D /usr/share/nginx/html/index.html
```

```bash
# Código HTTP de la página de inicio
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8013/
```

```text
403
```

```bash
# La imagen, vista desde un contenedor nuevo
docker run --rm nginx:1.27-alpine ls /usr/share/nginx/html
```

```text
50x.html
index.html
```

**Cómo se lee:** borrar un fichero de la imagen no lo borra de la imagen, que es de solo lectura. La capa escribible guarda una marca de borrado (`D`) que lo oculta **solo en este contenedor**. nginx responde `403` porque ya no hay página de inicio y no lista carpetas. Por eso borrar ficheros en un contenedor no reduce el tamaño de la imagen, algo que importa al construir imágenes en el M02.

## Mejora

Si la aplicación no debe guardar nada dentro del contenedor, puedes hacer que el sistema de ficheros del contenedor sea de solo lectura con `--read-only`. Así, un intento de escribir donde no toca falla en el momento en lugar de perder datos más tarde. Elimina el contenedor del lab y prueba:

```bash
# Elimina el contenedor del lab
docker rm -f m01-03-web
```

```bash
# nginx con el sistema de ficheros en solo lectura
docker run -d --name m01-03-ro -p 8013:80 --read-only nginx:1.27-alpine
```

```bash
# Estado del contenedor
docker ps -a --filter name=m01-03-ro
```

```text
CONTAINER ID   IMAGE               COMMAND                  CREATED        STATUS                    PORTS     NAMES
b3a351e6c80c   nginx:1.27-alpine   "/docker-entrypoint.…"   1 second ago   Exited (1) 1 second ago             m01-03-ro
```

```bash
# Últimas líneas del log del contenedor
docker logs --tail 3 m01-03-ro
```

```text
/docker-entrypoint.sh: Configuration complete; ready for start up
2026/11/30 21:17:58 [emerg] 1#1: mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)
nginx: [emerg] mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)
```

nginx no arranca: necesita escribir sus temporales (lo viste en el paso 2, con las `A` de `/var/cache/nginx`). La solución es dar a esas rutas concretas un espacio en memoria (`--tmpfs`) que desaparece con el contenedor, y dejar el resto [en solo lectura](../glosario/03-datos-red-configuracion.md#solo-lectura):

```bash
# Elimina el intento fallido
docker rm -f m01-03-ro
```

```bash
# Solo lectura, salvo las rutas temporales que nginx necesita
docker run -d --name m01-03-ro -p 8013:80 --read-only --tmpfs /var/cache/nginx --tmpfs /run --tmpfs /tmp nginx:1.27-alpine
```

```bash
# Código HTTP de la página de inicio
curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8013/
```

```text
200
```

```bash
# Intenta escribir la nota como en el paso 3
docker exec m01-03-ro sh -c 'echo "<h1>Nota</h1>" > /usr/share/nginx/html/nota.html'
```

```text
sh: can't create /usr/share/nginx/html/nota.html: Read-only file system
```

El servidor funciona y el intento de guardar datos dentro del contenedor falla en el acto, con un mensaje claro. Así se descubre, en desarrollo, qué rutas escribe de verdad una aplicación.

## Reto

### 1 — Rescatar un fichero antes de eliminar el contenedor

**La situación:** alguien ha preparado a mano, dentro de un contenedor en marcha, una página que hay que conservar. Hay que sustituir ese contenedor por uno nuevo y, como acabas de comprobar, `docker rm` se llevaría la página. Un compañero propone «entrar con `docker exec` y copiar el texto a mano».

**Qué haces:** prepara la situación con los dos bloques de abajo. Después, sin escribir el contenido a mano, saca `nota.html` del contenedor a la carpeta en la que estás, elimina el contenedor, crea uno nuevo con el mismo nombre y puerto y vuelve a meter el fichero.

```bash
# Contenedor del reto (elimina antes el de «Mejora» si lo tienes)
docker rm -f m01-03-ro m01-03-web
```

```bash
# Arranca el servidor del reto
docker run -d --name m01-03-web -p 8013:80 nginx:1.27-alpine
```

```bash
# La página que hay que conservar
docker exec m01-03-web sh -c 'echo "<h1>Nota que quiero conservar</h1>" > /usr/share/nginx/html/nota.html'
```

**Pistas:** `docker cp` copia ficheros entre el contenedor y el Codespace en los dos sentidos; la ruta del contenedor se escribe `nombre:/ruta`. Funciona aunque el contenedor esté detenido.

**Lo que buscas:** `curl -s http://localhost:8013/nota.html` devuelve `<h1>Nota que quiero conservar</h1>` desde el contenedor **nuevo**, y su `docker diff` muestra `A /usr/share/nginx/html/nota.html`.

<details>
<summary>Ver solución</summary>

```bash
# Copia el fichero del contenedor a la carpeta actual
docker cp m01-03-web:/usr/share/nginx/html/nota.html ./nota.html
```

```bash
# Elimina el contenedor viejo
docker rm -f m01-03-web
```

```bash
# Crea el nuevo
docker run -d --name m01-03-web -p 8013:80 nginx:1.27-alpine
```

```bash
# Copia el fichero al contenedor nuevo
docker cp ./nota.html m01-03-web:/usr/share/nginx/html/nota.html
```

```bash
# Comprueba que el contenedor nuevo sirve la página
curl -s http://localhost:8013/nota.html
```

```text
<h1>Nota que quiero conservar</h1>
```

```bash
# Dónde está ahora la nota
docker diff m01-03-web | grep usr
```

```text
C /usr
C /usr/share
C /usr/share/nginx
C /usr/share/nginx/html
A /usr/share/nginx/html/nota.html
```

Funciona, pero fíjate en el `A`: la nota vuelve a estar en la capa escribible del contenedor nuevo, así que el siguiente `docker rm` se la llevará otra vez. `docker cp` sirve para rescatar algo una vez; no es una forma de guardar datos. Para eso los datos tienen que vivir **fuera** del contenedor, en un [volumen](../glosario/03-datos-red-configuracion.md#volumen) o en una carpeta del anfitrión montada en él, que es lo que se trabaja en [M03 — Volúmenes](../M03-persistencia-redes-configuracion/01-lab-volumenes.md).

Borra la copia local, que no forma parte del repositorio:

```bash
# Borra la copia de la nota en el Codespace
rm nota.html
```

**La regla:** la capa escribible vive y muere con el contenedor; lo que tenga que sobrevivir a un `docker rm` no puede estar en ella.

</details>

## Deja limpio el entorno

```bash
# Elimina los contenedores del lab
docker rm -f m01-03-web m01-03-ro
```

Si alguno no existe, Docker avisa con `Error response from daemon: No such container: …` y elimina el resto.

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `Bind for 0.0.0.0:8013 failed: port is already allocated` al crear o arrancar un contenedor | Otro contenedor (de una vez anterior, o el de «Mejora») ya publica el `8013` | Elimina los contenedores del lab con el bloque de «Punto de partida» |
| `curl: (7) Failed to connect to localhost port 8013` con el contenedor en marcha | nginx aún está arrancando, o el contenedor ha terminado con error | Espera un segundo; si sigue, mira `docker ps -a --filter name=m01-03` y `docker logs m01-03-web` |
| `Error response from daemon: container <ID> is not running` al hacer `docker exec` | `docker exec` solo funciona con el contenedor en marcha | Arráncalo con `docker start m01-03-web` |
| `docker diff` no enseña `nota.html` | Has escrito en otra ruta o en otro contenedor | Repite el paso 3 con la ruta exacta `/usr/share/nginx/html/nota.html` |
| `sh: can't create …: Read-only file system` | Estás en el contenedor `m01-03-ro`, lanzado con `--read-only` | Es lo esperado en «Mejora»; usa `m01-03-web` para los pasos guiados |

```bash
# Estado de los contenedores del lab
docker ps -a --filter name=m01-03
```

```bash
# Log del contenedor del lab
docker logs m01-03-web
```

```bash
# Arranca el contenedor si está detenido
docker start m01-03-web
```

## Conclusiones

### Qué es la capa escribible

Una capa vacía que el motor pone encima de la imagen al crear cada contenedor. Todo lo que el contenedor añade (`A`), cambia (`C`) o borra (`D`) va ahí, y `docker diff` la enseña. La imagen, debajo, es de solo lectura y compartida.

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Los datos que importan no viven en la capa escribible | `nota.html` se perdió con `docker rm` |
| La capa escribible solo contiene temporales que se pueden perder | Los temporales de nginx en `/var/cache/nginx` y su `nginx.pid` |
| Se sabe qué rutas escribe la aplicación | `docker diff` y el fallo con `--read-only` las han señalado |
| Sustituir el contenedor no cambia el resultado | Con `--read-only`, el contenedor nuevo es idéntico al anterior |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Datos guardados dentro del contenedor | `A /usr/share/nginx/html/nota.html` en `docker diff` | Se pierden en el siguiente despliegue (`docker rm` + `docker run`) |
| Creer que parar es perder | La nota sobrevive a `docker stop` + `docker start` | Confusión entre detener y eliminar |
| Creer que borrar dentro reduce la imagen | `D …/index.html`, y la imagen sigue teniendo `index.html` | Imágenes que no adelgazan (M02) |
| Aplicación que escribe donde no se esperaba | nginx con `--read-only` termina con `Read-only file system` | Fallo al arrancar hasta declarar sus rutas temporales |

### Cómo se perfecciona

Tratando los contenedores como desechables: los datos que deben sobrevivir van a volúmenes o carpetas montadas (M03), los temporales a `--tmpfs`, y el resto del sistema de ficheros puede ir en `--read-only` para que cualquier escritura inesperada salte en desarrollo y no en producción.

### En una frase

> 🔑 Detener un contenedor conserva su capa escribible; eliminarlo la destruye. Lo que tenga que sobrevivir a un despliegue tiene que vivir fuera del contenedor.
