import os
import time
import random
import requests
import logging
from fastapi import FastAPI, HTTPException
from shared.telemetry import setup_telemetry

app = FastAPI()
setup_telemetry(app, "edge-service")

SERVICE_A_URL = os.getenv("SERVICE_A_URL", "http://service-a:8000")
SERVICE_B_URL = os.getenv("SERVICE_B_URL", "http://service-b:8000")

@app.get("/")
def read_root():
    return {"message": "Hello from Edge Service"}

@app.get("/process")
def process_request():
    # Simulate processing time
    time.sleep(random.uniform(0.01, 0.05))
    
    results = {}
    
    # Fan-out to A
    try:
        resp_a = requests.get(f"{SERVICE_A_URL}/process")
        results["service_a"] = resp_a.json()
    except Exception as e:
        logging.error(f"Error calling Service A: {e}")
        results["service_a"] = "error"

    # Fan-out to B
    try:
        resp_b = requests.get(f"{SERVICE_B_URL}/process")
        results["service_b"] = resp_b.json()
    except Exception as e:
        logging.error(f"Error calling Service B: {e}")
        results["service_b"] = "error"

    return {
        "source": "edge-service",
        "downstream": results
    }

@app.get("/health")
def health_check():
    return {"status": "ok"}
