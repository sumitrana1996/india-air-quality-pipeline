import logging
import pandas as pd
from config import staging_dir, clean_dir

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

def transform(day):
    air = pd.concat([pd.read_csv(f) for f in staging_dir(day).glob("*_air.csv")], ignore_index=True)
    weather = pd.concat([pd.read_csv(f) for f in staging_dir(day).glob("*_weather.csv")], ignore_index=True)
    df = air.merge(weather, on=["city", "time"], how="inner")
    log.info("air=%d weather=%d merged=%d", len(air), len(weather), len(df))

    df["time"] = pd.to_datetime(df["time"])
    df = df.dropna(subset=["pm2_5"])
    df["date"] = df["time"].dt.date

    clean_dir(day).mkdir(parents=True, exist_ok=True)
    df.to_parquet(clean_dir(day) / "air_weather.parquet", index=False)
    log.info("saved %d rows to %s", len(df), clean_dir(day))
    
if __name__ == "__main__":
    from config import RUN_DATE
    transform(RUN_DATE)