# Service Dependency Graph & Analytical Data Lake

A production-grade platform for visualizing microservice dependencies, simulating scaling impact, and performing historical traffic analysis using a distributed data lake architecture.

## 🚀 Key Features

- **Cytoscape.js Visualization**: interactive, top-down DAG layout with weighted link labels and dynamic styling.
- **Scaling Simulator**: Predict the cascading RPS impact on downstream services before you deploy.
- **Deep Search**: Recursive downstream dependency discovery at any depth.
- **Distributed Data Lake**:
  - **Minio**: Persistent S3 storage for Parquet traffic snapshots.
  - **DuckDB**: Embedded analytical engine for ultra-fast historical queries over S3.
- **Full Observability**: Integrated with Tempo (Traces), Prometheus (Metrics), and Grafana.

## 🏗️ Architecture

```mermaid
graph TD
    Client[Load Generator] --> Edge[Edge Service]
    Edge --> SA[Service A]
    Edge --> SB[Service B]
    SA --> SC[Service C]
    SA --> SD[Service D]
    SB --> SD
    SB --> SE[Service E]

    subgraph Observability
        Traces[OTel Collector] --> Tempo
        Metrics[OTel Collector] --> Prometheus
    end

    subgraph Data Lake
        Backend[Analysis Backend] --> Prometheus
        Backend --> Minio[(Minio / Parquet)]
        Backend -- DuckDB --> Minio
    end

    subgraph UI
        Frontend[Next.js + Cytoscape.js] --> Backend
    end
```

## 🛠️ Prerequisites

- **Kubernetes**: Minikube, Kind, or Docker Desktop K8s.
- **Docker**: For building service images.
- **Python 3.9+**: For local simulation scripts.

## 📥 Setup & Deployment

The system is fully automated for both Linux/macOS and Windows.

### 1. Initialize Infrastructure
This script builds all images, applies K8s manifests, and sets up background port-forwarding.

**Windows (PowerShell):**
```powershell
.\setup.ps1
```

**Linux / macOS (Bash):**
```bash
chmod +x *.sh
./setup.sh
```

### 2. Run Traffic Simulation
Start generating traffic to populate the graph and traces.

**Windows (PowerShell):**
```powershell
.\run_demo.ps1
```

**Linux / macOS (Bash):**
```bash
./run_demo.sh
```

### 3. Access the Dashboard
- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **Minio Console**: [http://localhost:9001](http://localhost:9001) (Credentials: `root` / `rootpassword`)
- **Grafana**: `kubectl port-forward svc/grafana -n service-graph 3001:80` -> [http://localhost:3001](http://localhost:3001)

## 📊 Usage Guide

### Historical Analysis
Use the dropdown in the UI to select a time range (e.g., "Last 24 Hours"). The backend will switch from real-time Prometheus data to aggregating Parquet snapshots from the Minio Data Lake via DuckDB.

### Manual Data Ingestion
Force an immediate Parquet snapshot upload to Minio:
```bash
curl -X POST http://localhost:8080/ingest
```

### Scaling Simulation
Click any node in the graph, enter a "Target RPS," and see the calculated required capacity for every downstream service in the dependency chain.

## 📁 Project Structure

- `/services`: Python/FastAPI microservices with OpenTelemetry.
- `/backend`: FastAPI analysis engine with NetworkX, DuckDB, and Boto3.
- `/frontend`: Next.js dashboard with Cytoscape.js.
- `/k8s`: Kubernetes manifests for app, storage, and observability.
