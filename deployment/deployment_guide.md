# Deployment Guide

This guide covers deployment options for the Copilot Ontology Firewall.

---

## Option A: Azure Container Apps (Recommended)

### Prerequisites

- Azure subscription
- Azure CLI (`az`) installed and logged in (`az login`)
- Docker installed

### Step-by-Step

1. **Clone and navigate to project**:
   ```bash
   git clone https://github.com/cloudbadal007/copilot-ontology-firewall.git
   cd copilot-ontology-firewall
   ```

2. **Set environment variables** (optional):
   ```bash
   export RESOURCE_GROUP=copilot-firewall-rg
   export LOCATION=eastus
   export APP_NAME=copilot-ontology-firewall
   ```

3. **Run deployment script**:
   ```bash
   chmod +x deployment/azure_container_apps.sh
   ./deployment/azure_container_apps.sh
   ```

4. **Get the URL**:
   ```bash
   az containerapp show --name copilot-ontology-firewall \
     --resource-group copilot-firewall-rg \
     --query properties.configuration.ingress.fqdn -o tsv
   ```

5. **Verify**:
   ```bash
   curl https://<your-fqdn>/health
   ```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ONTOLOGY_PATH` | Path to OWL file in container | `/app/ontology/enterprise_contracts.ttl` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `FIREWALL_API_KEY` | API key for auth (optional) | - |
| `CORS_ORIGINS` | Comma-separated origins | Copilot Studio domains |

### Scaling

- Min replicas: 1 (2 for HA)
- Max replicas: 10
- Scale on HTTP request count

### Monitoring

Connect Application Insights to the Container App environment for:
- Request/response metrics
- Exception tracking
- Custom metrics (validation counts)

---

## Option B: Docker Compose (Local/Dev)

### Run

```bash
docker-compose up
```

API available at `http://localhost:8000`.

### Custom Ontology

Mount your ontology:

```yaml
volumes:
  - ./my_ontology.ttl:/app/ontology/enterprise_contracts.ttl:ro
```

Or set `ONTOLOGY_PATH` in `docker-compose.yml`:

```yaml
environment:
  - ONTOLOGY_PATH=/app/ontology/my_ontology.ttl
```

---

## Option C: Kubernetes

### Deploy

```bash
kubectl apply -f deployment/k8s_deployment.yaml
```

### ConfigMap for Ontology

For production, avoid embedding the ontology in the ConfigMap. Instead:

1. **Azure Files CSI**: Mount ontology from Azure Files
2. **Init container**: Fetch from blob storage or Git
3. **External volume**: NFS or similar

Example with Azure Files (if CSI driver installed):

```yaml
volumes:
  - name: ontology
    azureFile:
      secretName: azure-file-secret
      shareName: ontology-share
      readOnly: true
```

### Ingress

Add an Ingress resource for external access:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: copilot-firewall
  namespace: copilot-firewall
spec:
  rules:
    - host: firewall.yourdomain.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: copilot-ontology-firewall
                port:
                  number: 80
```

---

## Production Checklist

- [ ] Ontology file stored in Azure Files / mounted volume (not in container image)
- [ ] `ONTOLOGY_PATH` set as environment variable
- [ ] API key authentication enabled (`FIREWALL_API_KEY`)
- [ ] Application Insights connected
- [ ] Min replicas set to 2 for HA
- [ ] Health check endpoint configured (`/health`)
- [ ] CORS configured for Copilot Studio domains
- [ ] Secrets in Azure Key Vault (not env vars for production)
