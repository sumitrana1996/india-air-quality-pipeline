import logging
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from config import BASE_PATH, DB

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

def load():
    files = (BASE_PATH / "data" / "clean").glob("*/air_weather.parquet")
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    df["date_id"] = df["time"].dt.strftime("%Y%m%d").astype(int)
    df["hour"] = df["time"].dt.hour

    with psycopg2.connect(**DB) as conn, conn.cursor() as cur:
        cur.execute("SELECT city_name, city_id FROM dim_city")
        df["city_id"] = df["city"].map(dict(cur.fetchall()))

        cols = ["city_id", "date_id", "hour", "pm2_5", "pm10",
                "temperature_2m", "relative_humidity_2m", "wind_speed_10m"]
        rows = df[cols].astype(object).where(df[cols].notna(), None).values.tolist()

        execute_values(cur, """
            INSERT INTO fact_air_quality_hourly
                (city_id, date_id, hour, pm2_5, pm10, temperature, humidity, wind_speed)
            VALUES %s
            ON CONFLICT (city_id, date_id, hour) DO UPDATE SET
                pm2_5 = EXCLUDED.pm2_5, pm10 = EXCLUDED.pm10,
                temperature = EXCLUDED.temperature, humidity = EXCLUDED.humidity,
                wind_speed = EXCLUDED.wind_speed
        """, rows)
        log.info("loaded %d rows", len(rows))
        
if __name__ == "__main__": load()