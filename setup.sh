#!/bin/bash
set -e

echo -e "\033[0;32mStarting Service Dependency Graph Setup...\033[0m"

# 1. Build Docker Images
echo -e "\n\033[0;36m[1/3] Building Docker Images...\033[0m"

echo "Building service-simulation..."
docker build -t service-simulation:latest services/

echo "Building analysis-backend..."
docker build -t analysis-backend:latest backend/

echo "Building service-graph-frontend..."
docker build -t service-graph-frontend:latest frontend/

# 2. Deploy to Kubernetes
echo -e "\n\033[0;36m[2/3] Deploying to Kubernetes...\033[0m"

echo "Applying Namespace..."
kubectl apply -f k8s/namespace.yaml

echo "Applying Observability Configs..."
kubectl apply -f k8s/observability/configs/

echo "Applying Observability Stack..."
kubectl apply -f k8s/observability/

echo "Applying Applications..."
kubectl apply -f k8s/app/

# 3. Wait for Rollout
echo -e "\n\033[0;36m[3/3] Waiting for resources to be ready...\033[0m"
echo "Waiting 30 seconds for pods to initialize..."
sleep 30

kubectl get pods -n service-graph

# 4. Port Forwarding (Background)
echo -e "\n\033[0;36m[4/4] Setting up Port Forwarding in background...\033[0m"
kubectl port-forward svc/frontend -n service-graph 3000:3000 > /dev/null 2>&1 &
kubectl port-forward svc/analysis-backend -n service-graph 8080:8080 > /dev/null 2>&1 &
kubectl port-forward svc/minio -n service-graph 9001:9001 > /dev/null 2>&1 &

echo -e "\n\033[0;32mSetup Complete!\033[0m"
echo -e "Frontend: http://localhost:3000"
echo -e "Minio Console: http://localhost:9001"
echo -e "\nTo run the demo, execute: ./run_demo.sh"
