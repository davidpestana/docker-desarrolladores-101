# Glosario 7 — Microservicios y orquestación

[← Hoja anterior](06-publicacion-seguridad.md) · [Índice del glosario](README.md)

Conceptos para pasar de una máquina a un entorno compartido: servicios con contrato y dueño de sus
datos, contenedores sustituibles, el orquestador y las piezas de Kubernetes que usa un desarrollador
(Pod, Deployment, Service, probes y rollout). Se presentan en M07.

---

<a id="mapa"></a>
## 1. El mapa de familias

✔ = lo usas en el curso · ○ = hermano que no usamos, para que sepas que existe y cuándo se elige.

```text
Orquestadores de contenedores
├── ✔ Kubernetes ........................................ M07
│   ├── En local
│   │   ├── ✔ kind (Kubernetes dentro de contenedores Docker) ... M07-01
│   │   ├── ○ minikube (en una VM o en Docker, con complementos)
│   │   └── ○ k3d / k3s (Kubernetes ligero)
│   └── Gestionado
│       └── ○ EKS, AKS, GKE (el proveedor de nube administra el clúster)
├── ○ Docker Swarm (integrado en Docker, usa el formato de Compose)
└── ○ Nomad (de HashiCorp; contenedores y también procesos sin contenedor)

Objetos de Kubernetes del lab
├── ✔ Deployment → ReplicaSet → Pod ........ deployment.yaml
├── ✔ Service (NodePort) ................... service.yaml
└── ○ Ingress, ConfigMap, Secret, PersistentVolume (administración, fuera del curso)
```

<a id="comparacion-orquestadores"></a>
### Comparación: Compose o un orquestador

| | ✔ Docker Compose | ✔ Kubernetes | ○ Docker Swarm | ○ Nomad |
|--|--|--|--|--|
| **Cómo funciona** | Un fichero y `docker compose up` en una máquina, cuando tú lo lanzas | Estado deseado en manifiestos; controladores que lo mantienen en un clúster | Modo clúster de Docker; despliega ficheros de Compose como *stacks* | Un planificador que reparte trabajos (contenedores u otros) entre nodos |
| **Cuándo se elige** | Desarrollo, pruebas, CI y demos | Entornos compartidos: preproducción y producción | Clúster sencillo sin salir de las herramientas de Docker | Equipos que ya usan HashiCorp o mezclan contenedores y binarios |
| **Qué cuesta** | Sin varias máquinas, sin reparto entre réplicas ni sustitución gradual | Muchas piezas nuevas; administrar el clúster es otro oficio | Ecosistema y comunidad mucho menores | Menos integraciones que Kubernetes |
| **En el curso** | Toda la aplicación de M04 y M05 | Tres réplicas de `saludos:m07` en kind, en `localhost:8071` (M07-01) | — | — |

---

## 2. Los conceptos

<a id="contrato"></a>
### Contrato (de API)

**Qué es:** lo que un servicio promete a quien le llama: rutas, campos y códigos de respuesta. Un
cambio incompatible va en una versión nueva (`/v2/…`) mientras la antigua siga en uso.

**En el curso:** el ejemplo de M07-00, `GET /v1/productos/42` devuelve `{"id": 42, "precio": 9.95}` o
`404`; la API del lab promete `/` y `/salud`.

**Dónde se rompe:** compartir la base de datos no es un contrato: un cambio de esquema rompe a los dos
servicios a la vez y ya no se pueden desplegar por separado.

**Lo usas en:** <!--usos:contrato-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)<!--/usos-->

Relacionado: [dueño de los datos](#dueno-de-los-datos)

<a id="dueno-de-los-datos"></a>
### Dueño de los datos

**Qué es:** el único servicio que lee y escribe un dato, con su propia base de datos; los demás lo
piden por su API.

**En el curso:** en M07-00, `pedidos` no lee la tabla de precios de `catalogo`: le llama.

**Dónde se rompe:** varios servicios sobre las mismas tablas: en la práctica vuelven a ser uno solo.

**Lo usas en:** <!--usos:dueno-de-los-datos-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)<!--/usos-->

Relacionado: [contrato](#contrato), [contenedor sustituible](#contenedor-sustituible)

<a id="contenedor-sustituible"></a>
### Contenedor sustituible

**Qué es:** un contenedor sin estado propio (código en la imagen, configuración en el entorno, datos
en una base de datos o un volumen) que se puede borrar y recrear en cualquier máquina sin perder
nada. Es lo que necesita un orquestador para mover, replicar y actualizar.

**En el curso:** al borrar un Pod en M07-01, el nuevo tiene otro nombre y otra IP y la API sigue
respondiendo igual.

**Dónde se rompe:** un servicio que guarda estado en su propio disco: el orquestador no lo arregla
(capa escribible, M01-03).

**Lo usas en:** <!--usos:contenedor-sustituible-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)<!--/usos-->

Relacionado: [capa escribible](01-contenedores.md#capa-escribible), [volumen con nombre](03-datos-red-configuracion.md#volumen)

<a id="orquestador"></a>
### Orquestador

**Qué es:** el sistema que mantiene en un clúster el estado deseado de una aplicación: réplicas,
salud, acceso, actualizaciones. Sus controladores comparan sin parar lo que hay con lo pedido y
corrigen la diferencia.

**En el curso:** Kubernetes en kind (M07-01); `replicas: 3`, uno muere → crea uno nuevo.

**Dónde se rompe:** no arregla una imagen mal hecha: da por hecho imágenes pequeñas, configuración
externa, comprobación de salud y usuario sin privilegios.

**Lo usas en:** <!--usos:orquestador-->[05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md) · [M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [comparación Compose u orquestador](#comparacion-orquestadores), [estado deseado](04-compose.md#estado-deseado)

<a id="kubernetes"></a>
### Kubernetes

**Qué es:** el orquestador de contenedores de referencia. Se le habla con manifiestos YAML a través
de su API; ejecuta la misma imagen que construyes con `docker build`.

**En el curso:** un clúster kind `curso-docker` de un nodo en M07-01, con un Deployment y un Service
para la API `saludos:m07`. La administración (instalación, almacenamiento, ingress, permisos, Helm)
queda fuera del curso.

**Dónde se rompe:** la imagen no está donde el nodo la busca: `ErrImagePull` / `ErrImageNeverPull`.

**Lo usas en:** <!--usos:kubernetes-->[05-lab](../M03-persistencia-redes-configuracion/05-lab-credenciales.md) · [M05](../M05-desarrollo-pruebas-diagnostico/README.md) · [03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md) · [04-lab](../M06-publicacion-cicd-seguridad/04-lab-usuario-no-privilegiado.md) · [M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [kind](#kind), [kubectl](#kubectl), [Pod](#pod)

<a id="kind"></a>
### kind

**Qué es:** *Kubernetes in Docker*: un clúster de Kubernetes cuyos nodos son contenedores Docker. Para
desarrollo y pruebas en local.

**En el curso:** `curso-docker`; `kind load docker-image saludos:m07 --name curso-docker` copia la
imagen al nodo (mismo hash en `docker build`, `kind load` y `crictl images`).

**Dónde se rompe:** olvidar el `kind load`: el nodo no ve las imágenes de tu Docker. En un proyecto
real, la imagen se toma de un registro.

**Lo usas en:** <!--usos:kind-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [nodo](#nodo), [registro](01-contenedores.md#registro)

<a id="kubectl"></a>
### kubectl

**Qué es:** la herramienta de línea de comandos para hablar con la API de un clúster de Kubernetes.

**En el curso:** `kubectl apply -f deployment.yaml`, `kubectl get pods -o wide`, `kubectl rollout
status deployment/saludos`, `kubectl scale deployment saludos --replicas=5`, `kubectl get endpoints
saludos` (M07-01).

**Dónde se rompe:** usar comandos imperativos (`scale`) y luego `apply`: el fichero manda y deshace el
cambio.

**Lo usas en:** <!--usos:kubectl-->[01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [manifiesto](#manifiesto-k8s), [estado deseado](04-compose.md#estado-deseado)

<a id="nodo"></a>
### Nodo

**Qué es:** una máquina del clúster que ejecuta Pods. En kind, un contenedor Docker.

**En el curso:** el único nodo de `curso-docker`; `kubectl get nodes` y `kubectl wait --for=condition=Ready nodes`.

**Dónde se rompe:** con un solo nodo, si cae la máquina cae todo: la alta disponibilidad real pide
varios.

**Lo usas en:** <!--usos:nodo-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [kind](#kind), [NodePort](#nodeport)

<a id="manifiesto-k8s"></a>
### Manifiesto (de Kubernetes)

**Qué es:** el fichero YAML que describe un objeto de Kubernetes (`kind: Deployment`, `kind: Service`…)
en su estado deseado. No confundir con el [manifiesto de una imagen](06-publicacion-seguridad.md#manifiesto).

**En el curso:** `deployment.yaml` y `service.yaml` en `ejercicios/M07-01-primer-deployment/`; la
variable `MENSAJE` se cambia ahí sin reconstruir la imagen (reto).

**Dónde se rompe:** el clúster y el fichero se contradicen si se cambia uno sin el otro.

**Lo usas en:** <!--usos:manifiesto-k8s-->[M07](../M07-microservicios-kubernetes/README.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [Deployment](#deployment), [Service](#service)

<a id="pod"></a>
### Pod

**Qué es:** la unidad que ejecuta Kubernetes: uno (o pocos) contenedores con una IP propia y un
nombre efímero. Equivale al contenedor de `docker run`.

**En el curso:** tres Pods `app=saludos` en M07-01; la API responde con el nombre del Pod que atendió.

**Dónde se rompe:** contar con su nombre o su IP: al borrar uno (`kubectl delete $(kubectl get pods -o
name | head -n 1)`), el sustituto tiene otros.

**Lo usas en:** <!--usos:pod-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [Deployment](#deployment), [contenedor](01-contenedores.md#contenedor)

<a id="deployment"></a>
### Deployment

**Qué es:** el objeto que mantiene N Pods iguales a partir de una plantilla (imagen, variables,
probes) y los sustituye de forma gradual cuando la plantilla cambia. Equivale a un servicio de
Compose con su `restart` y sus réplicas.

**En el curso:** `replicas: 3` con `saludos:m07` en M07-01; `kubectl scale … --replicas=5` arranca
dos más.

**Dónde se rompe:** la probe de la plantilla apunta a una ruta que no existe: `0/1` en `READY` y un
rollout que no termina.

**Lo usas en:** <!--usos:deployment-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [ReplicaSet](#replicaset), [rollout](#rollout), [servicio de Compose](04-compose.md#servicio)

<a id="replicaset"></a>
### ReplicaSet

**Qué es:** el conjunto de Pods de una versión de la plantilla de un Deployment. Cada cambio de
plantilla crea un ReplicaSet nuevo; el antiguo se queda a cero réplicas para poder volver atrás.

**En el curso:** `kubectl get replicaset` tras cambiar la plantilla en M07-01.

**Dónde se rompe:** editarlo a mano: el Deployment lo vuelve a dejar como dice su plantilla.

**Lo usas en:** <!--usos:replicaset-->[01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [Deployment](#deployment), [rollout](#rollout)

<a id="service"></a>
### Service

**Qué es:** el punto de entrada estable (nombre, IP y puerto) delante de los Pods que llevan una
etiqueta y están listos; reparte el tráfico entre ellos. Equivale al nombre y los `ports:` de un
servicio de Compose.

**En el curso:** `service.yaml` en M07-01, `selector: app=saludos`; `kubectl get endpoints saludos`
enseña las IP de los Pods listos.

**Dónde se rompe:** un selector que no coincide con las etiquetas de los Pods: el Service no tiene
endpoints y no responde.

**Lo usas en:** <!--usos:service-->[M07](../M07-microservicios-kubernetes/README.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [etiqueta y selector](#etiqueta-selector), [NodePort](#nodeport)

<a id="nodeport"></a>
### NodePort

**Qué es:** el tipo de Service que publica un puerto (30000–32767) en cada nodo del clúster.

**En el curso:** `nodePort: 30080`, que la configuración de kind lleva a `localhost:8071` (M07-01).

**Dónde se rompe:** para producción se usa un Ingress o un balanceador, no `NodePort`; eso ya es
administración del clúster.

**Lo usas en:** [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)

Relacionado: [Service](#service), [publicación de puertos](01-contenedores.md#publicacion-de-puertos)

<a id="etiqueta-selector"></a>
### Etiqueta y selector (Kubernetes)

**Qué es:** pares `clave=valor` en los objetos (`app=saludos`) y la condición con la que un Service o
un Deployment elige los suyos. No confundir con la etiqueta de una imagen ni con la etiqueta OCI.

**En el curso:** `kubectl get pods --show-labels` y `selector: app=saludos` en M07-01.

**Dónde se rompe:** una errata en la etiqueta o en el selector deja al Service sin Pods.

**Lo usas en:** <!--usos:etiqueta-selector-->[01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [Service](#service), [etiqueta de imagen](01-contenedores.md#etiqueta)

<a id="readiness-probe"></a>
### `readinessProbe`

**Qué es:** la comprobación que decide si un Pod está listo para recibir tráfico. Si falla, el Service
lo saca del reparto, pero no lo reinicia (eso es la `livenessProbe`). Equivale al `healthcheck` de
Compose usado para esperar.

**En el curso:** `readinessProbe` a `/salud` en el Deployment de M07-01; `kubectl describe pod -l
app=saludos | grep -i readiness`.

**Dónde se rompe:** apuntar a una ruta que no existe: `404` en `describe`, `0/1` en `READY` y el
rollout atascado (la versión anterior sigue atendiendo). Sin probe, el Pod recibe tráfico antes de
estar listo.

**Lo usas en:** <!--usos:readiness-probe-->[03-lab](../M05-desarrollo-pruebas-diagnostico/03-lab-iniciado-frente-a-disponible.md) · [00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md) · [01-lab](../M07-microservicios-kubernetes/01-lab-primer-deployment.md)<!--/usos-->

Relacionado: [health check](04-compose.md#health-check), [rollout](#rollout)

<a id="rollout"></a>
### Rollout (despliegue gradual)

**Qué es:** la sustitución de los Pods de un Deployment por los de la nueva plantilla, poco a poco: los
nuevos entran cuando están listos y los viejos salen después, sin cortar el servicio.

**En el curso:** `kubectl rollout status deployment/saludos` tras cada `apply` en M07-01.

**Dónde se rompe:** probar antes de que termine: respuestas vacías de `curl` mientras un Pod viejo
sale (se evita con una espera `preStop`); una probe rota lo deja a medias con `--timeout=30s`.

**Lo usas en:** <!--usos:rollout-->[00-de-](../M07-microservicios-kubernetes/00-de-compose-a-orquestacion.md)<!--/usos-->

Relacionado: [Deployment](#deployment), [readinessProbe](#readiness-probe), [plazo de parada](05-diagnostico.md#plazo-de-parada)
