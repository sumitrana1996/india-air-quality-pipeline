import logging
import pandas as pd
from config import STAGING_DIR, CLEAN_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

air = pd.concat([pd.read_csv(f) for f in STAGING_DIR.glob("*_air.csv")], ignore_index=True)
weather = pd.concat([pd.read_csv(f) for f in STAGING_DIR.glob("*_weather.csv")], ignore_index=True)
df = air.merge(weather, on=["city", "time"], how="inner")
log.info("air=%d weather=%d merged=%d", len(air), len(weather), len(df))

df["time"] = pd.to_datetime(df["time"])
df = df.dropna(subset=["pm2_5"])
df["date"] = df["time"].dt.date

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
df.to_parquet(CLEAN_DIR / "air_weather.parquet", index=False)
log.info("saved %d rows to %s", len(df), CLEAN_DIR)