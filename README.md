# Docker para desarrolladores

[Siguiente página →](labs/M01-fundamentos-contenedores/00-contenedores-e-imagenes.md)

## Objetivo general

Al finalizar el curso, el alumno desarrolla, prueba, diagnostica y distribuye aplicaciones con Docker: escribe Dockerfiles reproducibles, levanta su aplicación con sus dependencias en Docker Compose, encuentra la causa de un fallo con evidencias y publica una imagen trazable y escaneada desde un pipeline.

## Enfoque

Docker visto desde el puesto del desarrollador: cada concepto aparece cuando resuelve un problema del día a día («en mi máquina funciona», un build que tarda, una API que no encuentra su base de datos, un contenedor que no se para). El recorrido va del contenedor suelto a la imagen propia, de ahí a la aplicación de varios servicios con Compose, a su diagnóstico y pruebas, a su publicación segura y, por último, a su despliegue en Kubernetes.

Cada laboratorio es un ejercicio pequeño e independiente, con su carpeta en `ejercicios/` y su solución: se puede hacer sin haber hecho el anterior. Primero se ejecuta y se entiende; después se investiga, se cambia un parámetro prediciendo el resultado y se rompe a propósito para aprender a reconocer el fallo. Los retos de cada lab dan recorrido a quien ya conoce Docker sin dejar atrás a quien empieza.

## Dirigido a

Desarrolladores que quieren usar Docker en su trabajo diario: empaquetar sus servicios, montar un entorno de desarrollo reproducible para todo el equipo, ejecutar pruebas contra dependencias reales y entregar imágenes listas para desplegar. Sirve tanto a quien no ha usado nunca Docker como a quien lo usa sin haber entrado en cómo funciona por dentro.

## Conocimientos previos

- Se da por sabido programar en algún lenguaje y moverse por una terminal de Linux (`cd`, `ls`, editar un fichero).
- Basta con haber usado Git (clonar, hacer commit y push) y haber llamado a una API HTTP.
- Docker, Compose, registros, CI/CD de imágenes y Kubernetes se estudian en el curso desde cero.
- No hace falta instalar nada: todo se hace en GitHub Codespaces desde el navegador, con una cuenta de GitHub. Las aplicaciones de ejemplo están en Python y no hace falta saber Python para seguirlas.

## Objetivos específicos

- Manejar el ciclo de vida de un contenedor y sus parámetros de ejecución: puertos, variables y logs.
- Construir imágenes propias con Dockerfiles que aprovechan la caché, excluyen lo innecesario y separan compilación y ejecución.
- Conservar datos con volúmenes, desarrollar con bind mounts, comunicar contenedores por nombre y configurar una imagen sin meter credenciales en ella.
- Describir una aplicación de API, base de datos y servicio auxiliar en Docker Compose, con arranque ordenado por salud y configuración de desarrollo.
- Ejecutar pruebas dentro de contenedores y diagnosticar fallos de puertos, nombres, configuración, permisos y dependencias.
- Publicar imágenes etiquetadas y trazables desde un pipeline que prueba, construye y escanea, con usuario no privilegiado y sin secretos dentro.
- Desplegar la imagen de una API en un Kubernetes local y explicar qué aporta la orquestación frente a Compose.

## Temario

<!-- gen:temario -->
- **[M01 — Fundamentos y puesta en marcha](labs/M01-fundamentos-contenedores/README.md)**
  - [Qué es un contenedor y en qué se diferencia de una máquina virtual](labs/M01-fundamentos-contenedores/00-contenedores-e-imagenes.md)
  - [Imágenes, contenedores, registros y motor Docker](labs/M01-fundamentos-contenedores/00-contenedores-e-imagenes.md)
  - [Instalación o acceso al entorno y comprobación de su funcionamiento](labs/M01-fundamentos-contenedores/01-lab-preparar-el-entorno.md)
  - [Ciclo de vida del contenedor: crear, arrancar, detener, eliminar e inspeccionar](labs/M01-fundamentos-contenedores/03-lab-ciclo-de-vida.md)
  - [Puertos, variables de entorno y consulta de logs](labs/M01-fundamentos-contenedores/04-lab-puertos-variables-y-logs.md)
- **[M02 — Construcción de imágenes para aplicaciones](labs/M02-construccion-de-imagenes/README.md)**
  - [Estructura de un Dockerfile e instrucciones habituales](labs/M02-construccion-de-imagenes/01-lab-primer-dockerfile.md)
  - [Contexto de construcción y uso de .dockerignore](labs/M02-construccion-de-imagenes/02-lab-contexto-y-dockerignore.md)
  - [Capas, caché y orden de instrucciones](labs/M02-construccion-de-imagenes/03-lab-capas-y-cache.md)
  - [Instalación de dependencias y builds multietapa](labs/M02-construccion-de-imagenes/04-lab-build-multietapa.md)
  - [Selección de la imagen base, tamaño y reproducibilidad](labs/M02-construccion-de-imagenes/05-lab-imagen-base.md)
  - [Etiquetado y versionado de imágenes](labs/M02-construccion-de-imagenes/06-lab-etiquetas-y-versiones.md)
- **[M03 — Persistencia, redes y configuración](labs/M03-persistencia-redes-configuracion/README.md)**
  - [Sistema de archivos del contenedor, bind mounts y volúmenes](labs/M03-persistencia-redes-configuracion/01-lab-volumenes.md)
  - [Persistencia de datos y diferencias entre desarrollo y ejecución empaquetada](labs/M03-persistencia-redes-configuracion/02-lab-bind-mount-para-desarrollar.md)
  - [Redes Docker, resolución de nombres entre servicios y publicación de puertos](labs/M03-persistencia-redes-configuracion/03-lab-redes-y-nombres.md)
  - [Variables de entorno y configuración externa](labs/M03-persistencia-redes-configuracion/04-lab-configuracion-externa.md)
  - [Tratamiento básico de credenciales y datos sensibles](labs/M03-persistencia-redes-configuracion/05-lab-credenciales.md)
- **[M04 — Aplicaciones de varios servicios con Docker Compose](labs/M04-docker-compose/README.md)**
  - [Estructura del archivo Compose: servicios, imágenes, builds, redes y volúmenes](labs/M04-docker-compose/01-lab-primer-compose.md)
  - [Configuración y ciclo de vida del conjunto](labs/M04-docker-compose/01-lab-primer-compose.md)
  - [Dependencias entre servicios y health checks](labs/M04-docker-compose/02-lab-dependencias-y-healthchecks.md)
  - [Configuración de desarrollo y perfiles para servicios opcionales](labs/M04-docker-compose/03-lab-compose-para-desarrollo.md)
  - [Configuración de desarrollo y perfiles para servicios opcionales](labs/M04-docker-compose/04-lab-perfiles.md)
  - [Organización de una aplicación con API, base de datos y servicio auxiliar](labs/M04-docker-compose/04-lab-perfiles.md)
- **[M05 — Desarrollo, pruebas y diagnóstico](labs/M05-desarrollo-pruebas-diagnostico/README.md)**
  - [Ejecución de comandos y pruebas dentro de contenedores](labs/M05-desarrollo-pruebas-diagnostico/01-lab-pruebas-en-contenedores.md)
  - [Logs, docker exec, docker inspect y métricas básicas](labs/M05-desarrollo-pruebas-diagnostico/00-procedimiento-de-diagnostico.md)
  - [Fallos de puertos, DNS, configuración, permisos y dependencias](labs/M05-desarrollo-pruebas-diagnostico/02-lab-diagnosticar-incidencias.md)
  - [Health checks y diferencias entre proceso iniciado y servicio disponible](labs/M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md)
  - [Gestión de errores, códigos de salida y apagado de procesos](labs/M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md)
- **[M06 — Publicación, CI/CD y seguridad](labs/M06-publicacion-cicd-seguridad/README.md)**
  - [Docker Hub y registros privados; autenticación y publicación](labs/M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md)
  - [Etiquetas, versiones y trazabilidad de imágenes](labs/M06-publicacion-cicd-seguridad/01-lab-registro-y-publicacion.md)
  - [Construcción y pruebas automatizadas en CI/CD](labs/M06-publicacion-cicd-seguridad/02-lab-pipeline-de-imagen.md)
  - [Escaneo de vulnerabilidades de imágenes y dependencias](labs/M06-publicacion-cicd-seguridad/03-lab-escaneo-de-vulnerabilidades.md)
  - [Usuario no privilegiado, imágenes base y reducción de superficie](labs/M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md)
  - [Credenciales y secretos: prácticas que deben evitarse en Dockerfiles e imágenes](labs/M06-publicacion-cicd-seguridad/05-lab-secretos-en-el-build.md)
- **[M07 — Arquitectura de microservicios e introducción a Kubernetes](labs/M07-microservicios-kubernetes/README.md)**
  - [Responsabilidades, contratos y comunicación entre servicios](labs/M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)
  - [Configuración y estado de una aplicación de varios servicios](labs/M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)
  - [Alcance de Docker Compose y necesidad de orquestación en entornos compartidos](labs/M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)
  - [Conceptos básicos de Kubernetes: Pods, Deployments y Services](labs/M07-microservicios-kubernetes/01-lab-primer-deployment.md)
  - [Relación entre la imagen construida durante el curso y su despliegue](labs/M07-microservicios-kubernetes/01-lab-primer-deployment.md)
<!-- /gen:temario -->

## Antes de empezar

1. Haz un **fork** de este repositorio en tu cuenta de GitHub (botón **Fork**, arriba a la derecha).
2. En tu fork, pulsa **Code → Codespaces → Create codespace on main**. Se abre VS Code en el navegador con Docker listo; la primera vez tarda unos minutos en prepararse.
3. Sigue la primera página del M01, que comprueba que el entorno funciona.

Todo lo que haces en los labs se queda en tu fork. Para guardarlo, haz un commit por lab:

```bash
# Guarda en tu fork lo que has cambiado en un lab
git add ejercicios/
git commit -m "Lab M02-01 terminado"
git push
```

Para recibir las correcciones que se publiquen en el curso, añade una sola vez el repositorio original como `upstream`:

```bash
# Registra el repositorio del curso como segundo remoto
git remote add upstream https://github.com/my-it-labs/docker-desarrolladores-101.git
```

Y cuando quieras traer los cambios:

```bash
# Trae y mezcla las novedades del curso en tu rama
git pull upstream main
```

Cada lab trabaja en su carpeta `ejercicios/Mxx-NN-…/` y su solución completa está en `solucion/` dentro de ella. Las imágenes, contenedores y volúmenes que crean los labs viven en el Docker del Codespace, no en Git.

## Glosario

Los conceptos del curso, con su ficha, comparativas y preguntas frecuentes: [labs/glosario](labs/glosario/README.md).

## Empieza aquí

<!-- gen:empieza -->
→ **[M01 — Contenedores e imágenes](labs/M01-fundamentos-contenedores/00-contenedores-e-imagenes.md)**
<!-- /gen:empieza -->
