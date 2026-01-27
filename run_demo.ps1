$ErrorActionPreference = "Stop"

Write-Host "Starting Service Dependency Graph Demo..." -ForegroundColor Green

# 1. Port Forwarding
Write-Host "`n[1/4] Starting Port Forwarding..." -ForegroundColor Cyan

# Edge Service (Local 8000 -> K8s 80)
Write-Host "Forwarding Edge Service (8000)..."
Start-Process -FilePath "kubectl" -ArgumentList "port-forward svc/edge-service -n service-graph 8000:8000" -WindowStyle Minimized

# Frontend (Local 3000 -> K8s 3000)
Write-Host "Forwarding Frontend (3000)..."
Start-Process -FilePath "kubectl" -ArgumentList "port-forward svc/frontend -n service-graph 3000:3000" -WindowStyle Minimized

# Grafana (Local 3001 -> K8s 3000)
Write-Host "Forwarding Grafana (3001)..."
Start-Process -FilePath "kubectl" -ArgumentList "port-forward svc/grafana -n service-graph 3001:3000" -WindowStyle Minimized

Write-Host "Waiting for Edge Service to be ready..."
$maxRetries = 30
$retryCount = 0
while ($retryCount -lt $maxRetries) {
    try {
        $tcp = New-Object System.Net.Sockets.TcpClient
        $tcp.Connect("localhost", 8000)
        $tcp.Close()
        Write-Host "Edge Service is ready!" -ForegroundColor Green
        break
    } catch {
        Write-Host "Waiting..."
        Start-Sleep -Seconds 1
        $retryCount++
    }
}

# 2. Load Generator Setup
Write-Host "`n[2/4] Setting up Load Generator..." -ForegroundColor Cyan
# Using a virtual env would be better, but assuming user has python installed
# Install requests if not present (simple check)
try {
    python -c "import requests" 2>$null
} catch {
    Write-Host "Installing python requests library..."
    pip install requests
}

# 3. Start Load Generator
Write-Host "`n[3/4] Starting Load Generator..." -ForegroundColor Cyan
Start-Process -FilePath "python" -ArgumentList "load_gen.py" -WindowStyle Minimized
Write-Host "Load Generator running in background."

# 4. Open Browser
Write-Host "`n[4/4] Opening Frontend..." -ForegroundColor Cyan
Start-Process "http://localhost:3000"

Write-Host "`nDemo is running!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000"
Write-Host "Grafana: http://localhost:3001"
Write-Host "Trace & Metrics are being generated."
Write-Host "Run 'taskkill /IM kubectl.exe /F' and 'taskkill /IM python.exe /F' to stop background processes if needed."
