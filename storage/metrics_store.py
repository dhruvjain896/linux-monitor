import json
import os
from datetime import datetime

DATA_DIR = "/var/lib/linux-monitor/data"
os.makedirs(DATA_DIR, exist_ok=True)

def save_metrics(data):
    date = datetime.now().strftime("%Y-%m-%d")
    path = f"{DATA_DIR}/{date}.json"

    with open(path, "w") as f:
        json.dump(data, f, indent=2)
