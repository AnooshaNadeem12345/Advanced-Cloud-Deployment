# Todo Chatbot Helm Chart

Helm chart for deploying the Todo Chatbot application (Frontend + Backend) on Kubernetes/Minikube.

## Prerequisites

- Kubernetes 1.19+
- Helm 3.0+
- Minikube (for local deployment)
- Docker images built and available

## Application Architecture

This chart deploys two components:

1. **Backend** (FastAPI)
   - REST API for task management
   - AI chatbot integration
   - PostgreSQL database (Neon Serverless)
   - Port: 8000

2. **Frontend** (Next.js)
   - Modern React application
   - Server-side rendering
   - Port: 3000 (exposed via NodePort 30001)

## Installation

### 1. Build Docker Images

```bash
# From project root
cd C:\Users\Admin\Desktop\clonedd\Hackathone-Todo-APP

# Build backend image
cd backend
docker build -t todo-backend:latest .

# Build frontend image
cd ../frontend
docker build -t todo-frontend:latest .
```

### 2. Start Minikube

```bash
minikube start
```

### 3. Load Docker Images into Minikube

```bash
# Load images into Minikube's Docker daemon
minikube image load todo-backend:latest
minikube image load todo-frontend:latest

# Verify images are available
minikube ssh -- docker images | grep todo
```

### 4. Configure Environment Variables

Edit `values.yaml` and update the following:

```yaml
backend:
  secretEnv:
    DATABASE_URL: "postgresql+asyncpg://user:password@host.neon.tech/dbname?sslmode=require"
    BETTER_AUTH_SECRET: "your-secure-secret-key"
    OPENROUTER_API_KEY: "your-openrouter-api-key"
```

**Important:** Replace the placeholder values with your actual configuration.

### 5. Install the Chart

```bash
# From the todo-chatbot directory
helm install todo-app .

# Or with a custom release name
helm install my-todo-app . --namespace todo-namespace --create-namespace
```

## Accessing the Application

### Get Application URLs

```bash
# View post-installation notes
helm status todo-app

# Get Minikube IP
minikube ip

# Access Frontend
# Using NodePort (default: 30001)
http://<minikube-ip>:30001

# Or use minikube service
minikube service todo-app-frontend
```

### Port Forwarding (Alternative)

```bash
# Backend API
kubectl port-forward svc/todo-app-backend 8000:8000

# Access backend
http://localhost:8000
http://localhost:8000/docs  # API documentation
```

## Monitoring

### Check Deployment Status

```bash
# View pods
kubectl get pods -l app.kubernetes.io/instance=todo-app

# View services
kubectl get svc -l app.kubernetes.io/instance=todo-app

# View detailed pod status
kubectl describe pod -l app.kubernetes.io/component=backend
kubectl describe pod -l app.kubernetes.io/component=frontend
```

### View Logs

```bash
# Backend logs
kubectl logs -l app.kubernetes.io/component=backend -f

# Frontend logs
kubectl logs -l app.kubernetes.io/component=frontend -f

# Specific pod
kubectl logs <pod-name> -f
```

### Health Checks

```bash
# Backend health
curl http://<minikube-ip>:8000/health

# Through port-forward
kubectl port-forward svc/todo-app-backend 8000:8000
curl http://localhost:8000/health
```

## Configuration

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `backend.enabled` | Enable backend deployment | `true` |
| `backend.image.repository` | Backend Docker image | `todo-backend` |
| `backend.image.tag` | Backend image tag | `latest` |
| `backend.service.port` | Backend service port | `8000` |
| `backend.replicaCount` | Number of backend replicas | `1` |
| `frontend.enabled` | Enable frontend deployment | `true` |
| `frontend.image.repository` | Frontend Docker image | `todo-frontend` |
| `frontend.image.tag` | Frontend image tag | `latest` |
| `frontend.service.type` | Frontend service type | `NodePort` |
| `frontend.service.nodePort` | Frontend NodePort | `30001` |
| `frontend.replicaCount` | Number of frontend replicas | `1` |

### Custom Values

Create a custom values file:

```bash
# Create custom-values.yaml
cat > custom-values.yaml << EOF
backend:
  secretEnv:
    DATABASE_URL: "your-database-url"
    BETTER_AUTH_SECRET: "your-secret"
    OPENROUTER_API_KEY: "your-api-key"

frontend:
  service:
    nodePort: 30002
EOF

# Install with custom values
helm install todo-app . -f custom-values.yaml
```

## Upgrading

```bash
# Update values.yaml or create new custom values file
helm upgrade todo-app . -f custom-values.yaml

# View upgrade history
helm history todo-app
```

## Uninstalling

```bash
# Remove the deployment
helm uninstall todo-app

# Verify cleanup
kubectl get pods
kubectl get svc
```

## Troubleshooting

### Image Pull Issues

```bash
# Check if images are loaded in Minikube
minikube ssh -- docker images | grep todo

# If images are missing, reload them
minikube image load todo-backend:latest
minikube image load todo-frontend:latest
```

### Pod Not Starting

```bash
# Check pod events
kubectl describe pod <pod-name>

# Check for image pull errors
kubectl get pods -o wide

# View pod logs
kubectl logs <pod-name> --previous
```

### Database Connection Issues

Ensure your `DATABASE_URL` in `values.yaml` is correct:

```yaml
backend:
  secretEnv:
    DATABASE_URL: "postgresql+asyncpg://user:password@host.neon.tech/dbname?sslmode=require"
```

### Service Not Accessible

```bash
# Check service endpoints
kubectl get endpoints todo-app-frontend
kubectl get endpoints todo-app-backend

# Verify NodePort
kubectl get svc todo-app-frontend -o jsonpath='{.spec.ports[0].nodePort}'
```

## Architecture Diagram

```
┌─────────────────┐
│   Minikube      │
│                 │
│  ┌──────────┐   │
│  │ Frontend │   │
│  │ (Next.js)│   │
│  │ :3000    │   │
│  └────┬─────┘   │
│       │         │
│  ┌────▼─────┐   │
│  │ Backend  │   │
│  │ (FastAPI)│   │
│  │ :8000    │   │
│  └────┬─────┘   │
│       │         │
│  ┌────▼─────┐   │
│  │  Neon    │   │
│  │PostgreSQL│   │
│  │ (Cloud)  │   │
│  └──────────┘   │
└─────────────────┘
```

## Security Notes

- **Never commit secrets to version control**
- Use Kubernetes Secrets for sensitive data (DATABASE_URL, API keys)
- Consider using external secret management (HashiCorp Vault, AWS Secrets Manager)
- Enable RBAC for production deployments
- Use network policies to restrict pod-to-pod communication

## Production Considerations

For production deployments, consider:

1. **Resource Limits**: Adjust CPU/memory limits in `values.yaml`
2. **Horizontal Pod Autoscaler**: Enable autoscaling for traffic spikes
3. **Ingress Controller**: Use NGINX or Traefik for external access
4. **TLS/SSL**: Enable HTTPS with cert-manager
5. **Database**: Use managed PostgreSQL with backups
6. **Monitoring**: Integrate with Prometheus/Grafana
7. **Logging**: Centralized logging with ELK or Loki
8. **Backup**: Regular database backups and disaster recovery

## Support

For issues or questions:
- Check the application logs: `kubectl logs -l app.kubernetes.io/instance=todo-app`
- Review Kubernetes events: `kubectl get events --sort-by='.lastTimestamp'`
- Consult the main project README for additional context

## License

This project is part of the Hackathon Todo App.
