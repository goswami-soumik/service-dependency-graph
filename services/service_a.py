import os
import time
import random
import requests
import logging
from fastapi import FastAPI
from shared.telemetry import setup_telemetry

app = FastAPI()
setup_telemetry(app, "service-a")

SERVICE_C_URL = os.getenv("SERVICE_C_URL", "http://service-c:8000")
SERVICE_D_URL = os.getenv("SERVICE_D_URL", "http://service-d:8000")

@app.get("/process")
def process_request():
    time.sleep(random.uniform(0.02, 0.08))
    
    results = {}
    
    # Randomly call downstream C (80% chance)
    if random.random() < 0.8:
        try:
            resp_c = requests.get(f"{SERVICE_C_URL}/process")
            results["service_c"] = resp_c.json()
        except Exception as e:
            logging.error(f"Error calling Service C: {e}")
            results["service_c"] = "error"
            
    # Always call D
    try:
        resp_d = requests.get(f"{SERVICE_D_URL}/process")
        results["service_d"] = resp_d.json()
    except Exception as e:
        logging.error(f"Error calling Service D: {e}")
        results["service_d"] = "error"

    return {"source": "service-a", "downstream": results}

@app.get("/health")
def health_check():
    return {"status": "ok"}
