import requests
import time
import threading
import random
import os

EDGE_SERVICE_URL = os.getenv("EDGE_SERVICE_URL", "http://localhost:8000")

def send_traffic():
    while True:
        try:
            # Randomly hit different endpoints
            endpoints = ["/process", "/health"]
            weights = [0.9, 0.1]
            endpoint = random.choices(endpoints, weights=weights)[0]
            
            url = f"{EDGE_SERVICE_URL}{endpoint}"
            resp = requests.get(url)
            # print(f"Status: {resp.status_code}")
        except Exception as e:
            print(f"Error: {e}")
            
        # Random sleep to vary load
        time.sleep(random.uniform(0.1, 0.5))

def start_load_gen(threads=5):
    print(f"Starting load generation to {EDGE_SERVICE_URL} with {threads} threads...")
    pool = []
    for _ in range(threads):
        t = threading.Thread(target=send_traffic)
        t.daemon = True
        t.start()
        pool.append(t)
        
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping load generation.")

if __name__ == "__main__":
    start_load_gen(threads=10)
