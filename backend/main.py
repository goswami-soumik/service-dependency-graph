from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, List, Any
from graph_builder import DependencyGraphBuilder
import uvicorn
import os

app = FastAPI(title="Service Dependency Graph API")

# Initialize Graph Builder
# In a real app, this might be a singleton or dependency injected
builder = DependencyGraphBuilder()

class SimulationRequest(BaseModel):
    service_id: str
    target_rps: float

@app.get("/graph")
def get_graph(window: str = Query("5m", description="Time window for graph data (e.g. 5m, 1h, 24h)")):
    """Returns the current dependency graph with request rates over the specified window."""
    # Refresh graph from Prometheus with the window
    # Note: build_graph now takes window
    builder.build_graph(window)
    data = builder.get_graph_json(window)
    return data

@app.get("/search")
def search_downstream(service_id: str, depth: int = Query(..., gt=0)):
    """Finds all downstream services within the specified depth."""
    # Ensure graph is built
    if builder.graph.number_of_nodes() == 0:
        builder.build_graph()
        
    downstream = builder.find_downstream(service_id, depth)
    return {"service_id": service_id, "depth": depth, "downstream": downstream}

@app.post("/simulate")
def simulate_scaling(request: SimulationRequest):
    """Simulates the impact of scaling a service."""
    # Ensure graph is built
    if builder.graph.number_of_nodes() == 0:
        builder.build_graph()
        
    # Get current RPS for the service from graph
    if request.service_id not in builder.graph:
        raise HTTPException(status_code=404, detail=f"Service {request.service_id} not found")
    
    # Check if node has any incoming edges to determine its own current RPS (sum of incoming weights)
    # OR we can assume the user provides the "current" RPS from UI, but better to fetch from graph.
    # For source nodes (Edge), it might not have incoming edges in the graph if it's external traffic.
    # We'll use the 'weight' of outgoing edges to sum up? No, that's load ON downstream.
    
    # For simulation, we need the *scaling factor*.
    # Pass 'current_rps' as well?
    # Let's derive current RPS from the graph if possible, or just require user to know it?
    # The UI will likely show the current RPS.
    
    # Let's fetch the total outgoing RPS from this node to estimate "current load processed" 
    # (assuming 1:1 input/output for simplicity, or just use what we have).
    
    # Better: The user interaction is "Scale from X to Y".
    # We need X. X is the current RPS.
    # We can try to get it from the graph if we have metrics for "requests received".
    # But our graph edges are "requests sent from A to B".
    # So "Requests processed by A" ~= Sum(Requests sent by A to all children) if it's purely transit.
    # Or Sum(Requests received by A from all parents).
    
    # Let's calculate current incoming RPS from parents.
    in_edges = builder.graph.in_edges(request.service_id, data=True)
    current_rps = sum(d.get('weight', 0) for u, v, d in in_edges)
    
    # If no incoming edges (e.g. Edge Service), we can't estimate from graph easily unless we have "ingress" metric.
    # fallback to 1000 if 0 (just for simulation math to work if it's a source)
    if current_rps == 0:
        # Check outgoing
        out_edges = builder.graph.out_edges(request.service_id, data=True)
        current_outgoing = sum(d.get('weight', 0) for u, v, d in in_edges)
        if current_outgoing > 0:
            current_rps = current_outgoing
        else:
            current_rps = 1000.0 # Default fallback
            
    impact = builder.simulate_scaling(request.service_id, current_rps, request.target_rps)
    return impact

@app.post("/ingest")
def trigger_ingestion():
    """Manually triggers a Parquet snapshot ingestion."""
    builder.ingest_snapshot()
    return {"status": "Ingestion triggered"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
