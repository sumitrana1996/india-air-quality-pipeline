import requests
import csv
import json
import logging
from config import STAGING_DIR, CITIES, RAW_DIR

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

def save_raw(data, city, kind):
    # Create folder if it doesn't exist
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # File path
    file = RAW_DIR / f"{city}_{kind}_raw.json"
    with open(file, "w") as json_file:
        json.dump(data, json_file, indent=4)
        
def save_csv(data, city, kind):
    # Create folder if it doesn't exist
    STAGING_DIR.mkdir(parents=True, exist_ok=True)

    # File path
    file_path = STAGING_DIR / f"{city}_{kind}.csv"
    columns = list(data["hourly"].keys())
    columns.append("city")

    rows = []
    for values in zip(*data["hourly"].values()):
        # values.
        row = dict(zip(columns, values))
        row["city"] = city
        rows.append(row)

    with open(file_path, "w", newline="") as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        writer.writerows(rows)

def fetch(url, lat, lon, hourly):
    params = {"latitude": lat, "longitude": lon,
              "hourly": hourly, "timezone": "Asia/Kolkata"}
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()

if __name__ == "__main__":

    for city, (lat, lon) in CITIES.items():
        try:
            air = fetch(AIR_URL, lat, lon, "pm2_5,pm10")
            weather = fetch(WEATHER_URL, lat, lon,
                "temperature_2m,relative_humidity_2m,wind_speed_10m")
            save_raw(air, city, "air")
            save_raw(weather, city, "weather")
            save_csv(weather, city, "weather")
            save_csv(air, city, "air")
            log.info("%s: saved", city)
        except requests.RequestException as e:
            log.error("%s: FAILED - %s", city, e)  