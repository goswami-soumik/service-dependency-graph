import time
import random
from fastapi import FastAPI
from shared.telemetry import setup_telemetry

app = FastAPI()
setup_telemetry(app, "service-e")

@app.get("/process")
def process_request():
    time.sleep(random.uniform(0.02, 0.05))
    return {"source": "service-e", "status": "processed"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
