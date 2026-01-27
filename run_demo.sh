#!/bin/bash
set -e

# Cleanup function to kill background processes
cleanup() {
    echo -e "\n\033[0;33mStopping background processes...\033[0m"
    kill $(jobs -p) 2>/dev/null || true
}
trap cleanup EXIT

echo -e "\033[0;32mStarting Service Dependency Graph Demo...\033[0m"

# 1. Port Forwarding
echo -e "\n\033[0;36m[1/4] Starting Port Forwarding...\033[0m"

# Edge Service (Local 8000 -> K8s 80)
echo "Forwarding Edge Service (8000)..."
kubectl port-forward svc/edge-service -n service-graph 8000:8000 > /dev/null 2>&1 &

# Frontend (Local 3000 -> K8s 3000)
echo "Forwarding Frontend (3000)..."
kubectl port-forward svc/frontend -n service-graph 3000:3000 > /dev/null 2>&1 &

# Grafana (Local 3001 -> K8s 3000)
echo "Forwarding Grafana (3001)..."
kubectl port-forward svc/grafana -n service-graph 3001:3000 > /dev/null 2>&1 &

echo "Waiting for Edge Service to be ready..."
# Wait up to 30 seconds
for i in {1..30}; do
    if python3 -c "import socket; s = socket.socket(); s.connect(('localhost', 8000)); s.close()" 2>/dev/null; then
        echo "Edge Service is ready!"
        break
    fi
    echo "Waiting..."
    sleep 1
done

# 2. Load Generator Setup
echo -e "\n\033[0;36m[2/4] Setting up Load Generator...\033[0m"
if ! python3 -c "import requests" 2>/dev/null; then
    echo "Installing python requests library..."
    pip3 install requests
fi

# 3. Start Load Generator
echo -e "\n\033[0;36m[3/4] Starting Load Generator...\033[0m"
python3 load_gen.py &
LOAD_GEN_PID=$!
echo "Load Generator running (PID: $LOAD_GEN_PID)"

# 4. Open Browser
echo -e "\n\033[0;36m[4/4] Opening Frontend...\033[0m"
if [[ "$OSTYPE" == "darwin"* ]]; then
    open "http://localhost:3000"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    xdg-open "http://localhost:3000" || echo "Please open http://localhost:3000 in your browser"
else
    echo "Please open http://localhost:3000 in your browser"
fi

echo -e "\n\033[0;32mDemo is running!\033[0m"
echo "Frontend: http://localhost:3000"
echo "Grafana: http://localhost:3001"
echo "Press Ctrl+C to stop."

# Keep script running to maintain background jobs
wait $LOAD_GEN_PID
