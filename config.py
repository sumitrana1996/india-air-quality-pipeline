from pathlib import Path
from datetime import datetime
import os

BASE_PATH = Path(__file__).resolve().parent
RUN_DATE = datetime.now().strftime("%Y-%m-%d")

CITIES = {
    "delhi": (28.61, 77.21),
    "mumbai": (19.08, 72.88),
    "bengaluru": (12.97, 77.59),
    "kolkata": (22.57, 88.36),
    "chennai": (13.08, 80.27),
}

def raw_dir(day): return BASE_PATH / "data" / "raw" / day
def staging_dir(day): return BASE_PATH / "data" / "staging" / day
def clean_dir(day): return BASE_PATH / "data" / "clean" / day

DB = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": 5432,
    "dbname": "air_quality",
    "user": "aq", "password": os.getenv("PGPASSWORD", "aq")
}

GCP_PROJECT = "india-air-quality-516611"
BQ_DATASET = "air_quality"