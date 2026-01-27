import time
import random
from fastapi import FastAPI
from shared.telemetry import setup_telemetry

app = FastAPI()
setup_telemetry(app, "service-d")

@app.get("/process")
def process_request():
    # Simulate heavier work
    time.sleep(random.uniform(0.05, 0.15))
    return {"source": "service-d", "status": "processed"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
