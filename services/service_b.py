import os
import time
import random
import requests
import logging
from fastapi import FastAPI
from shared.telemetry import setup_telemetry

app = FastAPI()
setup_telemetry(app, "service-b")

SERVICE_D_URL = os.getenv("SERVICE_D_URL", "http://service-d:8000")
SERVICE_E_URL = os.getenv("SERVICE_E_URL", "http://service-e:8000")

@app.get("/process")
def process_request():
    time.sleep(random.uniform(0.03, 0.1))
    
    results = {}
    
    # Call D
    try:
        resp_d = requests.get(f"{SERVICE_D_URL}/process")
        results["service_d"] = resp_d.json()
    except Exception as e:
        logging.error(f"Error calling Service D: {e}")
        results["service_d"] = "error"

    # Call E
    try:
        resp_e = requests.get(f"{SERVICE_E_URL}/process")
        results["service_e"] = resp_e.json()
    except Exception as e:
        logging.error(f"Error calling Service E: {e}")
        results["service_e"] = "error"

    return {"source": "service-b", "downstream": results}

@app.get("/health")
def health_check():
    return {"status": "ok"}
