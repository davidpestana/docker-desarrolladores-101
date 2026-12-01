# Solución M07-01

- `deployment.yaml` y `service.yaml`: el estado final de los pasos guiados.
- `reto/deployment.yaml`: el Deployment con la variable `MENSAJE` del reto.

Desde esta carpeta, con el clúster creado (`bash ../../../scripts/cluster-up.sh`):

```bash
docker build -t saludos:m07 .
kind load docker-image saludos:m07 --name curso-docker
kubectl apply -f deployment.yaml -f service.yaml
kubectl rollout status deployment/saludos
curl -s localhost:8071
```
