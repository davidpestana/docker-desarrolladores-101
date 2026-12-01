# Lab — Escaneo de vulnerabilidades

[← Página anterior](02-lab-pipeline-de-imagen.md) · [Siguiente página →](04-lab-usuario-no-privilegiado.md)

En este lab practicas el **[escaneo de vulnerabilidades](../glosario/06-publicacion-seguridad.md#escaneo)** de una imagen con [Trivy](../glosario/06-publicacion-seguridad.md#trivy): analizas una API
mínima que funciona perfectamente pero está construida sobre una base de Debian 11 y con
dependencias de Python de hace años, lees el informe, conviertes el escaneo en una [puerta](../glosario/06-publicacion-seguridad.md#puerta-de-escaneo) que deja
pasar o no la imagen, actualizas base y dependencias y vuelves a escanear. El ejercicio está en
`ejercicios/M06-03-escaneo-de-vulnerabilidades/`.

### Objetivo

Comprender qué es el escaneo de [vulnerabilidades](../glosario/06-publicacion-seguridad.md#cve) de una imagen: cómo funciona, cómo debe usarse para
decidir si una imagen se publica, cómo se detectan sus límites (ruido, vulnerabilidades sin arreglo,
recuentos que cambian) y cómo se mejora una imagen a partir del informe.

### Punto de partida

- Codespace del curso abierto, con una terminal.
- Ejercicio: `ejercicios/M06-03-escaneo-de-vulnerabilidades/` con una API Flask (`app.py`),
  `requirements.txt` con versiones antiguas y un `Dockerfile` con `FROM python:3.9-slim-bullseye`.
- Trivy no se instala: se usa la imagen `aquasec/trivy:0.58.1`, con el [socket](../glosario/01-contenedores.md#socket-de-docker) de Docker montado para
  que pueda leer tus imágenes locales y su base de datos guardada en el [volumen](../glosario/03-datos-red-configuracion.md#volumen) `m06-trivy-cache`.
- Puerto: `8063`.

Entra en la carpeta del ejercicio:

```bash
# Carpeta del ejercicio
cd /workspaces/docker-desarrolladores-101/ejercicios/M06-03-escaneo-de-vulnerabilidades
```

Si repites el lab, borra antes lo que dejó la vez anterior:

```bash
# Contenedor e imágenes de este lab
docker rm -f m06-escaneo
docker rmi m06-escaneo:antigua m06-escaneo:actual
```

> [!IMPORTANT]
> Los recuentos de vulnerabilidades de este lab **no saldrán iguales en tu Codespace**: dependen de
> la base de datos de Trivy (se actualiza varias veces al día) y de la versión de la [imagen base](../glosario/02-imagenes.md#imagen-base) que
> descargues. Lo que tiene que coincidir es el orden de magnitud y lo que cada número significa.

### Qué está pasando

Una vulnerabilidad conocida tiene un identificador público (CVE-2024-1135, GHSA-…), afecta a un
paquete en unas versiones concretas y suele tener una versión que la corrige. Un escáner como Trivy
hace inventario de la imagen (paquetes del sistema operativo y librerías de cada lenguaje) y cruza
cada paquete y versión con una base de datos de vulnerabilidades.

| En la realidad | En este laboratorio |
|----------------|---------------------|
| Un servicio que «funciona» y nadie toca desde hace años | API Flask sobre `python:3.9-slim-bullseye` con `flask==2.0.1` |
| Escáner integrado en el [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) o en el [registro](../glosario/01-contenedores.md#registro) | `aquasec/trivy:0.58.1 image …` en un contenedor |
| Política de la empresa («nada crítico corregible en producción») | `--severity` + `--ignore-unfixed` + `--exit-code 1` |
| Parche | Cambiar la base a `python:3.12-slim` y subir dependencias |

Que la API funcione no dice nada de su seguridad: el código de `app.py` es correcto; el riesgo está
en todo lo que hay alrededor.

### 1 — Construir y arrancar la imagen antigua

```bash
# Imagen con base Debian 11 y dependencias antiguas
docker build -t m06-escaneo:antigua .
```

**Resultado esperado** (final):

```text
...
#10 exporting to image
#10 exporting layers done
#10 writing image sha256:d50238bef6c0b65d9ccc0cda09602bdd57455e6cf11290715285fd408b8ea6f6 done
#10 naming to docker.io/library/m06-escaneo:antigua done
#10 DONE 0.0s
```

```bash
# La API en el puerto 8063
docker run -d --name m06-escaneo -p 8063:8000 m06-escaneo:antigua
```

```bash
# Llama a la API
curl -s http://localhost:8063/
```

**Resultado esperado:**

```text
{"estado":"ok","servicio":"inventario"}
```

Funciona. Ahora, mira qué lleva dentro.

### 2 — Primer escaneo completo

Lanza Trivy sobre la imagen. La primera vez descarga su base de datos de vulnerabilidades (unos
140 MB) en el volumen `m06-trivy-cache`; las siguientes la reutilizan:

```bash
# Escaneo completo de la imagen (sistema operativo y librerías)
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image m06-escaneo:antigua
```

**Resultado esperado** (principio; se omiten la barra de descarga y las más de 2000 líneas de las tablas):

```text
2026-11-30T21:23:25Z	INFO	[vulndb] Need to update DB
2026-11-30T21:23:25Z	INFO	[vulndb] Downloading vulnerability DB...
2026-11-30T21:23:25Z	INFO	[vulndb] Downloading artifact...	repo="mirror.gcr.io/aquasec/trivy-db:2"
...
2026-11-30T21:23:33Z	INFO	[vulndb] Artifact successfully downloaded	repo="mirror.gcr.io/aquasec/trivy-db:2"
2026-11-30T21:23:33Z	INFO	[vuln] Vulnerability scanning is enabled
2026-11-30T21:23:33Z	INFO	[secret] Secret scanning is enabled
...
2026-11-30T21:23:34Z	INFO	Detected OS	family="debian" version="11.11"
2026-11-30T21:23:34Z	INFO	[debian] Detecting vulnerabilities...	os_version="11" pkg_num=104
2026-11-30T21:23:34Z	INFO	Number of language-specific files	num=1
2026-11-30T21:23:34Z	INFO	[python-pkg] Detecting vulnerabilities...
2026-11-30T21:23:34Z	WARN	Using severities from other vendors for some vulnerabilities. Read https://aquasecurity.github.io/trivy/v0.58/docs/scanner/vulnerability#severity-selection for details.
2026-11-30T21:23:34Z	WARN	This OS version is no longer supported by the distribution	family="debian" version="11.11"
2026-11-30T21:23:34Z	WARN	The vulnerability detection may be insufficient because security updates are not provided

m06-escaneo:antigua (debian 11.11)
==================================
Total: 566 (UNKNOWN: 20, LOW: 163, MEDIUM: 212, HIGH: 164, CRITICAL: 7)
...
```

**Cómo se lee:**

| Línea | Qué dice |
|-------|----------|
| `Detected OS family="debian" version="11.11"` | Trivy reconoce la distribución de la base y lee la lista de sus 104 paquetes |
| `This OS version is no longer supported` | Debian 11 ya no recibe parches de seguridad normales: lo que se descubra no se arreglará |
| `Number of language-specific files num=1` | Ha encontrado un conjunto de librerías de Python además del sistema |
| `Total: 566 (… HIGH: 164, CRITICAL: 7)` | Vulnerabilidades conocidas en los paquetes del sistema, por [severidad](../glosario/06-publicacion-seguridad.md#severidad) |

Las tablas son anchas: si la terminal las parte en varias líneas, ensánchala o reduce la letra con
<kbd>Ctrl</kbd>+<kbd>-</kbd>.

### 3 — Ver solo el resumen

El informe en crudo es demasiado largo para tomar decisiones. Con `grep` te quedas con las líneas
`Total` de cada sección (`2>/dev/null` oculta los mensajes `INFO` y `WARN`):

```bash
# Una línea Total por sección: sistema operativo y librerías de Python
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image m06-escaneo:antigua 2>/dev/null | grep Total
```

**Resultado esperado:**

```text
Total: 566 (UNKNOWN: 20, LOW: 163, MEDIUM: 212, HIGH: 164, CRITICAL: 7)
Total: 27 (UNKNOWN: 0, LOW: 4, MEDIUM: 14, HIGH: 9, CRITICAL: 0)
```

La primera línea es Debian; la segunda, las librerías de Python (`Python (python-pkg)` en el informe).

### 4 — Leer el informe de las dependencias

Las dependencias de Python son las que tú eliges en `requirements.txt`. Filtra el informe a las
librerías (`--pkg-types library`) y a lo grave (`--severity HIGH,CRITICAL`):

```bash
# Solo librerías de lenguaje, solo severidad alta o crítica
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --pkg-types library --severity HIGH,CRITICAL m06-escaneo:antigua
```

**Resultado esperado** (se omiten los mensajes `INFO` y las filas de `setuptools` y `wheel`):

```text
Python (python-pkg)
===================
Total: 9 (HIGH: 9, CRITICAL: 0)

┌───────────────────────┬────────────────┬──────────┬────────┬───────────────────┬───────────────┬─────────────────────────────────────────────────────────────┐
│        Library        │ Vulnerability  │ Severity │ Status │ Installed Version │ Fixed Version │                            Title                            │
├───────────────────────┼────────────────┼──────────┼────────┼───────────────────┼───────────────┼─────────────────────────────────────────────────────────────┤
│ Flask (METADATA)      │ CVE-2023-30861 │ HIGH     │ fixed  │ 2.0.1             │ 2.3.2, 2.2.5  │ flask: Possible disclosure of permanent session cookie due  │
│                       │                │          │        │                   │               │ to missing Vary: Cookie...                                  │
│                       │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2023-30861                  │
├───────────────────────┼────────────────┤          │        │                   ├───────────────┼─────────────────────────────────────────────────────────────┤
│ Werkzeug (METADATA)   │ CVE-2023-25577 │          │        │                   │ 2.2.3         │ python-werkzeug: high resource usage when parsing multipart │
│                       │                │          │        │                   │               │ form data with many fields...                               │
│                       │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2023-25577                  │
│                       ├────────────────┤          │        │                   ├───────────────┼─────────────────────────────────────────────────────────────┤
│                       │ CVE-2024-34069 │          │        │                   │ 3.0.3         │ python-werkzeug: user may execute code on a developer's     │
│                       │                │          │        │                   │               │ machine                                                     │
│                       │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2024-34069                  │
├───────────────────────┼────────────────┤          │        ├───────────────────┼───────────────┼─────────────────────────────────────────────────────────────┤
│ gunicorn (METADATA)   │ CVE-2024-1135  │          │        │ 20.0.4            │ 22.0.0        │ python-gunicorn: HTTP Request Smuggling due to improper     │
│                       │                │          │        │                   │               │ validation of Transfer-Encoding headers                     │
│                       │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2024-1135                   │
│                       ├────────────────┤          │        │                   │               ├─────────────────────────────────────────────────────────────┤
│                       │ CVE-2024-6827  │          │        │                   │               │ gunicorn: HTTP Request Smuggling in benoitc/gunicorn        │
│                       │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2024-6827                   │
├───────────────────────┼────────────────┤          │        ├───────────────────┼───────────────┼─────────────────────────────────────────────────────────────┤
...
└───────────────────────┴────────────────┴──────────┴────────┴───────────────────┴───────────────┴─────────────────────────────────────────────────────────────┘
```

**Cómo se lee:** cada fila es una vulnerabilidad de un paquete instalado.

| Columna | Qué es | Ejemplo |
|---------|--------|---------|
| Library | Paquete afectado (y de dónde lo ha leído Trivy) | `gunicorn (METADATA)` |
| Vulnerability | Identificador público, con su ficha en la URL de la última columna | `CVE-2024-1135` |
| Severity | Gravedad: `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` (o `UNKNOWN`) | `HIGH` |
| Status | `fixed`: existe [versión corregida](../glosario/06-publicacion-seguridad.md#ignore-unfixed); `affected`, `will_not_fix`…: no la hay | `fixed` |
| Installed Version | La versión que lleva tu imagen | `20.0.4` |
| Fixed Version | La primera versión que la corrige (una por rama si hay varias) | `22.0.0` |

Hay celdas vacías porque Trivy no repite el valor de la fila de arriba: las dos filas de gunicorn
son de la `20.0.4` y se corrigen en la `22.0.0`. En las filas omitidas, `setuptools` y `wheel`
aparecen aunque no estén en tu `requirements.txt`: vienen con la imagen base.

### 5 — Convertir el escaneo en una puerta

Un informe que nadie mira no protege. En un pipeline, el escaneo se usa como **puerta**:
`--exit-code 1` hace que Trivy termine con error si encuentra algo de la severidad pedida, y el
pipeline se para. Pruébalo con alta y crítica:

```bash
# Falla (código 1) si hay alguna vulnerabilidad HIGH o CRITICAL
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --severity HIGH,CRITICAL --exit-code 1 m06-escaneo:antigua > /dev/null 2>&1; echo "código de salida: $?"
```

**Resultado esperado:**

```text
código de salida: 1
```

Esta imagen no pasaría la puerta.

### 6 — Actualizar la base y las dependencias

Cambias lo que el informe señala: una base mantenida y versiones actuales. Abre el `Dockerfile`:

```bash
# Dockerfile del ejercicio
code Dockerfile
```

Cambia la línea `FROM` por:

```dockerfile
FROM python:3.12-slim
```

Abre `requirements.txt`:

```bash
# Dependencias del ejercicio
code requirements.txt
```

Sustituye su contenido por este (Werkzeug ya no se fija: lo trae Flask en una versión compatible):

```text
# Versiones actuales, fijadas; se revisan cuando el escáner avisa
flask==3.1.0
gunicorn==23.0.0
```

Construye la nueva imagen con otra [etiqueta](../glosario/01-contenedores.md#etiqueta), para poder compararlas:

```bash
# Imagen actualizada
docker build -t m06-escaneo:actual .
```

Sustituye el contenedor y comprueba que la API sigue funcionando:

```bash
# Quita el contenedor de la imagen antigua
docker rm -f m06-escaneo
```

```bash
# La API actualizada en el mismo puerto
docker run -d --name m06-escaneo -p 8063:8000 m06-escaneo:actual
```

```bash
# Llama a la API
curl -s http://localhost:8063/
```

**Resultado esperado:**

```text
{"estado":"ok","servicio":"inventario"}
```

### 7 — Volver a escanear

```bash
# Resumen de la imagen actualizada
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image m06-escaneo:actual 2>/dev/null | grep Total
```

**Resultado esperado:**

```text
Total: 229 (UNKNOWN: 15, LOW: 81, MEDIUM: 79, HIGH: 54, CRITICAL: 0)
Total: 8 (UNKNOWN: 0, LOW: 3, MEDIUM: 5, HIGH: 0, CRITICAL: 0)
```

**Cómo se lee:** de 566 a 229 en el sistema y de 27 a 8 en Python; ninguna crítica y ninguna alta
en las librerías. Pero siguen quedando 54 altas en Debian. Pasa la puerta del paso 5:

```bash
# La misma puerta, con la imagen actualizada
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --severity HIGH,CRITICAL --exit-code 1 m06-escaneo:actual > /dev/null 2>&1; echo "código de salida: $?"
```

**Resultado esperado:**

```text
código de salida: 1
```

Sigue sin pasar. Ninguna imagen real tiene cero vulnerabilidades: hace falta una puerta que bloquee
lo que **se puede arreglar**.

### 8 — Quedarte con lo que tiene arreglo

`--ignore-unfixed` descarta las vulnerabilidades sin versión corregida (`affected`, `will_not_fix`):
no puedes hacer nada con ellas salvo cambiar de base o aceptar el riesgo. Mira qué queda:

```bash
# Solo HIGH y CRITICAL que ya tienen versión corregida
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --severity HIGH,CRITICAL --ignore-unfixed m06-escaneo:actual 2>/dev/null
```

**Resultado esperado** (puede que a ti te salga `Total: 0` si tu `python:3.12-slim` es más reciente):

```text
m06-escaneo:actual (debian 13.8)
================================
Total: 1 (HIGH: 1, CRITICAL: 0)

┌──────────┬─────────────────┬──────────┬────────┬───────────────────┬──────────────────────┬──────────────────────────────────────────────────────────┐
│ Library  │  Vulnerability  │ Severity │ Status │ Installed Version │    Fixed Version     │                          Title                           │
├──────────┼─────────────────┼──────────┼────────┼───────────────────┼──────────────────────┼──────────────────────────────────────────────────────────┤
│ libzstd1 │ CVE-2026-124851 │ HIGH     │ fixed  │ 1.5.7+dfsg-1      │ 1.5.7+dfsg-1+deb13u1 │ zstd: Zstandard Information Disclosure via Uninitialized │
│          │                 │          │        │                   │                      │ Buffer                                                   │
│          │                 │          │        │                   │                      │ https://avd.aquasec.com/nvd/cve-2026-124851              │
└──────────┴─────────────────┴──────────┴────────┴───────────────────┴──────────────────────┴──────────────────────────────────────────────────────────┘
```

**Cómo se lee:** de 54 altas, solo una tiene arreglo: Debian ya ha publicado `libzstd1`
`1.5.7+dfsg-1+deb13u1`, pero la imagen `python:3.12-slim` que tienes se construyó antes. Esa es la
puerta razonable: `--severity HIGH,CRITICAL --ignore-unfixed --exit-code 1`. Con ella, la imagen aún
no pasaría; lo arreglas en «Mejora».

## Comprueba tu entendimiento

**La puerta deja pasar o no**
Lanza la puerta del paso 8 con `--exit-code 1` sobre las dos imágenes, terminando el comando con `> /dev/null 2>&1; echo "código de salida: $?"`.
→ `m06-escaneo:antigua`: `código de salida: 1`. `m06-escaneo:actual`: `1` si te sale la fila de
`libzstd1` (o cualquier otra con arreglo), `0` si tu base ya la trae corregida.

**Distinguir lo tuyo de lo de la base**
Escanea `m06-escaneo:actual` con `--pkg-types library --severity HIGH,CRITICAL`.
→ No sale nada (ni siquiera la sección `Python`, que Trivy omite cuando está vacía): las dependencias
que eliges tú están limpias de altas y críticas; lo que queda es del sistema operativo de la base.

## Investiga

**¿Cuánto mejora `--ignore-unfixed` la imagen antigua?** Compara los totales con y sin la opción:

```bash
# Resumen de la imagen antigua contando solo lo que tiene arreglo
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --ignore-unfixed m06-escaneo:antigua 2>/dev/null | grep Total
```

```text
Total: 94 (UNKNOWN: 4, LOW: 24, MEDIUM: 34, HIGH: 30, CRITICAL: 2)
Total: 27 (UNKNOWN: 0, LOW: 4, MEDIUM: 14, HIGH: 9, CRITICAL: 0)
```

En Debian 11 quedan 94 con arreglo de las 566: todas se resolverían reconstruyendo con una base al
día. En Python no cambia nada: las 27 tienen versión corregida, solo había que subir versiones.

**¿Qué dice una ficha de CVE?** Abre en el navegador la URL de la fila de gunicorn,
`https://avd.aquasec.com/nvd/cve-2024-1135`. Busca la descripción (qué permite un atacante), la
puntuación CVSS (de dónde sale `HIGH`) y las referencias al parche. Ahí decides si una vulnerabilidad
te afecta de verdad (¿tu API usa esa función?, ¿está expuesta a Internet?).

## Mejora

**Aplicar los parches de la distribución sin esperar a la nueva base.** La fila de `libzstd1` dice
que Debian ya tiene la versión corregida. Puedes instalar los parches en tu propia imagen. En el
`Dockerfile`, justo debajo de `FROM`, añade:

```dockerfile
# Parches de seguridad publicados después de construir la imagen base
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*
```

```bash
# Reconstruye la imagen actualizada
docker build -t m06-escaneo:actual .
```

En la salida del build verás qué paquetes se actualizan (extracto):

```text
#6 3.936 The following packages will be upgraded:
#6 3.936   libzstd1 login.defs passwd
#6 3.978 3 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.
```

Pasa otra vez la puerta:

```bash
# Puerta: HIGH y CRITICAL con arreglo
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 m06-escaneo:actual 2>/dev/null; echo "código de salida: $?"
```

**Resultado esperado:**

```text
m06-escaneo:actual (debian 13.8)
================================
Total: 0 (HIGH: 0, CRITICAL: 0)
código de salida: 0
```

La imagen pasa. `rm -rf /var/lib/apt/lists/*` en el mismo `RUN` borra los índices de paquetes
descargados para que no ocupen espacio en la [capa](../glosario/02-imagenes.md#capa). La solución completa está en `solucion/`.

## Reto

### 1 — Una dependencia vieja que se cuela

**La situación:** un compañero necesita hacer peticiones HTTP desde la API y añade a
`requirements.txt` la línea `urllib3==1.26.4`, copiada de un proyecto antiguo. Dice que «es una
librería muy usada, seguro que está bien».

**Qué haces:** añade esa línea, reconstruye `m06-escaneo:actual` y pásale una puerta **solo de
librerías** (`--pkg-types library --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1`). Después,
corrige la versión con lo que diga el informe hasta que la puerta pase.

**Pistas:** mira la columna **Fixed Version** de todas las filas de urllib3, no solo de la primera.
Cada fila puede pedir una versión distinta.

**Lo que buscas:** la puerta con `código de salida: 1` y urllib3 en el informe; después, con la
versión corregida, `código de salida: 0`.

<details>
<summary>Ver solución</summary>

Con `urllib3==1.26.4` la puerta falla (extracto del informe: solo la primera línea de cada fila):

```text
Python (python-pkg)
===================
Total: 8 (HIGH: 8, CRITICAL: 0)

│ urllib3 (METADATA) │ CVE-2021-33503 │ HIGH     │ fixed  │ 1.26.4            │ 1.26.5         │ python-urllib3: ReDoS in the parsing of authority part of   │
│                    │ CVE-2023-43804 │          │        │                   │ 2.0.6, 1.26.17 │ python-urllib3: Cookie request header isn't stripped during │
│                    │ CVE-2025-66418 │          │        │                   │ 2.6.0          │ urllib3: urllib3: Unbounded decompression chain leads to    │
│                    │ CVE-2026-21441 │          │        │                   │ 2.6.3          │ urllib3: urllib3 vulnerable to decompression-bomb safeguard │
│                    │ CVE-2026-44431 │          │        │                   │ 2.7.0          │ urllib3: urllib3: Information disclosure via cross-origin   │
│                    │ CVE-2026-97687 │          │        │                   │ 2.8.0          │ urllib3: urllib3: Traffic interception via HTTPS proxy TLS  │
...
código de salida: 1
```

Subir a la primera versión corregida, `1.26.5`, solo arregla la primera fila:

```text
Total: 7 (HIGH: 7, CRITICAL: 0)
```

La versión que corrige todas es la **mayor** de la columna, `2.8.0`. En `requirements.txt`:

```text
urllib3==2.8.0
```

```bash
# Reconstruye con la versión corregida
docker build -q -t m06-escaneo:actual .
```

```bash
# Puerta solo de librerías
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v m06-trivy-cache:/root/.cache aquasec/trivy:0.58.1 image --pkg-types library --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 m06-escaneo:actual 2>/dev/null; echo "código de salida: $?"
```

```text
código de salida: 0
```

Pasar de 1.x a 2.x es un cambio de versión mayor: en un proyecto real habría que ejecutar las pruebas
antes de darlo por bueno. Quita la línea de urllib3 al terminar: la API no la usa.

**La regla:** la versión que hay que fijar es la mayor de las corregidas que pide el informe, y la
puerta del pipeline es la que impide que una dependencia vieja llegue al registro aunque nadie
revise el `requirements.txt` a mano.

</details>

### Cierre del lab

```bash
# Contenedor e imágenes del lab
docker rm -f m06-escaneo
docker rmi m06-escaneo:antigua m06-escaneo:actual
```

```bash
# Base de datos de Trivy (unos 140 MB; se vuelve a descargar si la necesitas)
docker volume rm m06-trivy-cache
```

## Errores frecuentes

| Síntoma | Causa probable | Cómo arreglarlo |
|---------|----------------|-----------------|
| `unable to find the specified image "m06-escaneo:antigua"` con `docker error: … No such image` | No has construido la imagen o el nombre no coincide | Construye la imagen del paso 1 (bloque de abajo) |
| `unable to find the specified image` con `docker error: … Cannot connect to the Docker daemon at unix:///var/run/docker.sock` | Falta `-v /var/run/docker.sock:/var/run/docker.sock`: Trivy no ve tus imágenes y acaba buscándolas en [Docker Hub](../glosario/06-publicacion-seguridad.md#docker-hub) | Copia el comando completo del paso 2 |
| Cada escaneo vuelve a descargar 140 MB | Falta `-v m06-trivy-cache:/root/.cache` | Añade el volumen de caché |
| `FATAL … failed to download vulnerability DB` | Sin acceso a `mirror.gcr.io` (red o proxy) | Comprueba la red del Codespace; vuelve a lanzar el comando |
| Tus recuentos no coinciden con los del lab | La base de datos y las imágenes base cambian cada día | Es lo esperado: compara órdenes de magnitud y qué severidades aparecen |
| `echo $?` da `0` aunque Trivy encontró vulnerabilidades | Pusiste `| grep Total` antes de `echo $?`: el código es el de `grep` | Para la puerta, redirige a `/dev/null` en lugar de filtrar con `grep` |

```bash
# Imagen antigua del ejercicio
docker build -t m06-escaneo:antigua .
```

## Conclusiones

### Qué es el escaneo de vulnerabilidades

Un inventario de todo lo que lleva la imagen (paquetes del sistema y librerías de cada lenguaje) cruzado
con una base de datos pública de vulnerabilidades. No mira tu código ni prueba la aplicación: dice qué
versiones conocidas como vulnerables llevas y a cuál tendrías que subir.

```text
imagen ─► inventario (debian: 104 paquetes; python: flask 2.0.1, gunicorn 20.0.4…)
                │
                ▼
     base de datos de CVE ─► informe: paquete · CVE · severidad · estado · versión corregida
                                         │
                                         ▼
                     puerta: --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1
```

### Cómo debe ser

| Requisito | En el lab |
|-----------|-----------|
| Automático, antes de publicar | La misma orden que en el pipeline del lab anterior |
| Una puerta, no solo un informe | `--exit-code 1` → `código de salida: 1` |
| Bloquear lo que se puede arreglar | `--ignore-unfixed`: de 54 altas a 1 |
| Separar lo tuyo de lo de la base | `--pkg-types library` |
| Repetirse con el tiempo, no solo al construir | La misma imagen tiene más CVE cada mes |

### Dónde se rompe y cómo lo has detectado

| Fallo | Cómo lo has visto | Qué provoca |
|-------|-------------------|-------------|
| Base sin soporte | `This OS version is no longer supported`, 566 vulnerabilidades | Nada de lo nuevo se parchea |
| Dependencias fijadas y olvidadas | Flask 2.0.1, gunicorn 20.0.4 con `HIGH` corregidas hace años | Riesgo conocido y evitable |
| Puerta demasiado estricta | `HIGH,CRITICAL` sin `--ignore-unfixed` bloquea también la imagen actualizada | El equipo la desactiva y se queda sin puerta |
| Base desfasada respecto a sus parches | `libzstd1` con `Fixed Version` publicada | Imagen vulnerable aunque la base sea «la última» |
| Corregir a medias | `urllib3==1.26.5` deja 7 de 8 | Falsa sensación de arreglo |

### Cómo se perfecciona

Escaneando también las imágenes ya publicadas (el registro o un job programado), no solo al construir;
renovando la base con regularidad y automatizando la subida de dependencias (Dependabot, Renovate);
reduciendo lo que lleva la imagen ([multietapa](../glosario/02-imagenes.md#build-multietapa), `slim`, [distroless](../glosario/02-imagenes.md#distroless)) para que haya menos que escanear;
documentando las excepciones aceptadas en un `.trivyignore` con su motivo, y guardando el informe en
formato `--format sarif` o `json` para verlo en la pestaña de seguridad del repositorio.

### En una frase

> 🔑 Escanear es cruzar lo que llevas con lo que se sabe que está roto: útil solo si una puerta
> bloquea lo que tiene arreglo y si se repite, porque la misma imagen envejece aunque nadie la toque.
