from pathlib import Path
from datetime import datetime

BASE_PATH = Path(__file__).resolve().parent
RUN_DATE = datetime.now().strftime("%Y-%m-%d")
RAW_DIR = BASE_PATH / "data" / "raw" / RUN_DATE
STAGING_DIR = BASE_PATH / "data" / "staging" / RUN_DATE
CLEAN_DIR = BASE_PATH / "data" / "clean" / RUN_DATE

CITIES = {
    "delhi": (28.61, 77.21),
    "mumbai": (19.08, 72.88),
    "bengaluru": (12.97, 77.59),
    "kolkata": (22.57, 88.36),
    "chennai": (13.08, 80.27),
}