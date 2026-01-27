import time
import random
from fastapi import FastAPI
from shared.telemetry import setup_telemetry

app = FastAPI()
setup_telemetry(app, "service-c")

@app.get("/process")
def process_request():
    # Simulate work
    time.sleep(random.uniform(0.01, 0.03))
    return {"source": "service-c", "status": "processed"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
