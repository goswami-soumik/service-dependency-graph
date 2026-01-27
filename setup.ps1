$ErrorActionPreference = "Stop"

Write-Host "Starting Service Dependency Graph Setup..." -ForegroundColor Green

# 1. Build Docker Images
Write-Host "`n[1/3] Building Docker Images..." -ForegroundColor Cyan

Write-Host "Building service-simulation..."
docker build -t service-simulation:latest services/
if ($LASTEXITCODE -ne 0) { Write-Error "Failed to build service-simulation"; exit 1 }

Write-Host "Building analysis-backend..."
docker build -t analysis-backend:latest backend/
if ($LASTEXITCODE -ne 0) { Write-Error "Failed to build analysis-backend"; exit 1 }

Write-Host "Building service-graph-frontend..."
docker build -t service-graph-frontend:latest frontend/
if ($LASTEXITCODE -ne 0) { Write-Error "Failed to build service-graph-frontend"; exit 1 }

# 2. Deploy to Kubernetes
Write-Host "`n[2/3] Deploying to Kubernetes..." -ForegroundColor Cyan

Write-Host "Applying Namespace..."
kubectl apply -f k8s/namespace.yaml

Write-Host "Applying Observability Configs..."
kubectl apply -f k8s/observability/configs/

Write-Host "Applying Observability Stack..."
kubectl apply -f k8s/observability/

Write-Host "Applying Applications..."
kubectl apply -f k8s/app/

# 3. Wait for Rollout (Basic check)
Write-Host "`n[3/3] Waiting for resources to be ready..." -ForegroundColor Cyan
Write-Host "Waiting 30 seconds for pods to initialize..."
Start-Sleep -Seconds 30

kubectl get pods -n service-graph

# 4. Port Forwarding (Background)
Write-Host "`n[4/4] Setting up Port Forwarding in background..." -ForegroundColor Cyan
Start-Process kubectl -ArgumentList "port-forward svc/frontend -n service-graph 3000:3000" -NoNewWindow -ErrorAction SilentlyContinue
Start-Process kubectl -ArgumentList "port-forward svc/analysis-backend -n service-graph 8080:8080" -NoNewWindow -ErrorAction SilentlyContinue
Start-Process kubectl -ArgumentList "port-forward svc/minio -n service-graph 9001:9001" -NoNewWindow -ErrorAction SilentlyContinue

Write-Host "`nSetup Complete!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000"
Write-Host "Minio Console: http://localhost:9001"
Write-Host "`nTo run the demo, execute: .\run_demo.ps1" -ForegroundColor Green
