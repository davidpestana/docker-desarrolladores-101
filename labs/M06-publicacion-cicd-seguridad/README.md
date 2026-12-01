# M06 — Publicación, CI/CD y seguridad

[← Página anterior](../M05-desarrollo-pruebas-diagnostico/04-lab-codigos-de-salida-y-apagado.md) · [Siguiente página →](00-de-la-imagen-al-registro.md)

Hasta aquí, las imágenes se construían y se usaban en el mismo Codespace. Este módulo las saca de
ahí: publicarlas en un [registro](../glosario/01-contenedores.md#registro) con autenticación, hacerlo desde un [pipeline](../glosario/06-publicacion-seguridad.md#pipeline) que prueba y [escanea](../glosario/06-publicacion-seguridad.md#escaneo)
antes de publicar, y que lo publicado sea [trazable](../glosario/06-publicacion-seguridad.md#trazabilidad) hasta su commit, corra sin root y no lleve
[secretos](../glosario/03-datos-red-configuracion.md#secreto) dentro. Es el tramo «Publicación, CI/CD y seguridad» del temario: de un commit a una imagen
verificable.

## Qué aprenderás

- Montar un [registro privado](../glosario/06-publicacion-seguridad.md#registro-privado), [iniciar sesión](../glosario/06-publicacion-seguridad.md#docker-login), publicar y descargar imágenes, y saber dónde guarda el
  cliente tus credenciales.
- Nombrar y etiquetar una imagen para que diga su versión y su commit, y distinguir una [etiqueta](../glosario/01-contenedores.md#etiqueta) que se
  mueve de un [digest](../glosario/02-imagenes.md#digest) que no.
- Leer y adaptar un workflow de [GitHub Actions](../glosario/06-publicacion-seguridad.md#github-actions) que solo publica en [GHCR](../glosario/06-publicacion-seguridad.md#ghcr) si las pruebas y el escaneo pasan.
- Interpretar un informe de [Trivy](../glosario/06-publicacion-seguridad.md#trivy) y convertirlo en una [puerta](../glosario/06-publicacion-seguridad.md#puerta-de-escaneo) razonable para el pipeline.
- Hacer que tu imagen corra con un usuario propio y resolver los problemas de permisos que aparecen.
- Pasar credenciales a un build sin que acaben en ninguna [capa](../glosario/02-imagenes.md#capa), y comprobarlo.

## Teoría

La página [00 — De la imagen al registro](00-de-la-imagen-al-registro.md) desarrolla los conceptos;
aquí van los imprescindibles para situarse.

| Concepto | Qué es | Dónde se practica |
|----------|--------|-------------------|
| Registro | Servidor que guarda capas y [manifiestos](../glosario/06-publicacion-seguridad.md#manifiesto) y les asigna etiquetas | Lab 01 |
| [Nombre completo](../glosario/06-publicacion-seguridad.md#nombre-completo) | `registro/espacio/repositorio:etiqueta@digest` | Lab 01 |
| Digest | Hash del manifiesto: identifica un contenido exacto y no cambia | Lab 01 |
| [Etiquetas OCI](../glosario/02-imagenes.md#etiqueta-oci) | Metadatos estándar dentro de la imagen (`revision`, `source`, `version`) | Labs 01 y 02 |
| Pipeline de imagen | Pruebas → build → escaneo → publicación, automático en cada commit | Lab 02 |
| Escaneo | Inventario de paquetes cruzado con [vulnerabilidades](../glosario/06-publicacion-seguridad.md#cve) conocidas | Lab 03 |
| [Mínimo privilegio](../glosario/06-publicacion-seguridad.md#minimo-privilegio) | `USER` propio, datos en [volúmenes](../glosario/03-datos-red-configuracion.md#volumen), [sistema de ficheros de solo lectura](../glosario/06-publicacion-seguridad.md#read-only) | Lab 04 |
| [Secreto de construcción](../glosario/06-publicacion-seguridad.md#secreto-de-construccion) | Credencial que el build necesita y la imagen no debe llevar | Lab 05 |

> [!NOTE]
> **Etiqueta de imagen** (`1.0.0`, `main`) y **etiqueta OCI** (`org.opencontainers.image.revision`)
> se llaman igual en español, pero son cosas distintas: la primera es un nombre que apunta a una imagen
> en el registro; la segunda, un metadato que viaja dentro de la imagen.

> [!NOTE]
> **Borrar no es quitar.** Un fichero borrado en un `RUN` posterior sigue en la capa donde se creó, y un
> `ARG` queda en el historial. Lo que entra en una imagen se va con ella al registro.

> [!NOTE]
> **Contenedor aislado no es contenedor sin privilegios.** Sin `USER`, el proceso es root dentro del
> contenedor y escribe como root en todo lo que se le monte.

## Páginas

<!-- gen:paginas -->
| # | Página | Qué hay |
|---|--------|---------|
| 00 | [De la imagen al registro](00-de-la-imagen-al-registro.md) | Registros públicos y privados, autenticación, etiquetas y la cadena commit → imagen → despliegue |
| 01 | [Lab — Registro y publicación](01-lab-registro-y-publicacion.md) | Publicas en un registro privado local, la descargas desde cero y la rastreas hasta su commit |
| 02 | [Lab — Pipeline de imagen](02-lab-pipeline-de-imagen.md) | Un workflow de GitHub Actions prueba, construye, etiqueta con el commit y publica en GHCR |
| 03 | [Lab — Escaneo de vulnerabilidades](03-lab-escaneo-de-vulnerabilidades.md) | Trivy encuentra CVE en una imagen antigua; actualizas la base y haces que el escaneo bloquee |
| 04 | [Lab — Usuario no privilegiado](04-lab-usuario-no-privilegiado.md) | Compruebas qué puede hacer root dentro del contenedor y ejecutas la API con un usuario propio |
| 05 | [Lab — Secretos en el build](05-lab-secretos-en-el-build.md) | Recuperas un token «borrado» de una capa y lo sustituyes por un [secreto de BuildKit](../glosario/06-publicacion-seguridad.md#secreto-de-buildkit) |

→ Empieza por **[00 — De la imagen al registro](00-de-la-imagen-al-registro.md)**.
<!-- /gen:paginas -->

## Conclusiones del módulo

| Pregunta | Respuesta del módulo |
|----------|----------------------|
| ¿Dónde vive una imagen para que otros la usen? | En un registro con acceso autenticado; el nombre completo dice en cuál |
| ¿Cómo sé qué código lleva una imagen desplegada? | Por su digest y su etiqueta OCI `revision`, no por su etiqueta de nombre |
| ¿Quién construye y publica? | Un pipeline, a partir de un commit, con un [token de corta duración](../glosario/06-publicacion-seguridad.md#github-token) |
| ¿Qué impide publicar algo roto o vulnerable? | El orden de los pasos y las puertas con [código de salida](../glosario/05-diagnostico.md#codigo-de-salida): pruebas y escaneo antes del push |
| ¿Con qué usuario corre? | Uno propio, declarado en número con `USER`, con solo las carpetas que necesita escribir |
| ¿Dónde van las credenciales del build? | En un secreto de [BuildKit](../glosario/02-imagenes.md#buildkit) montado durante un `RUN`; nunca en `COPY`, `ARG` ni `ENV` |

> 🔑 Una imagen lista para desplegar no es la que funciona, sino la que se puede rastrear hasta su
> commit, ha pasado pruebas y escaneo antes de publicarse, corre sin root y no lleva secretos dentro.
