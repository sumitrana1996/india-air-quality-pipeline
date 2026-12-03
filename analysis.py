import pandas as pd
from config import CLEAN_DIR

df = pd.read_parquet(CLEAN_DIR / "air_weather.parquet")

daily = df.groupby(["city", "date"])["pm2_5"].mean().round(1)
print(daily.unstack("city"))
worst_idx = df.groupby("city")["pm2_5"].idxmax()
worst = df.loc[worst_idx, ["city", "time", "pm2_5"]]
print(worst.sort_values("pm2_5", ascending=False))

# New: does weather affect pollution?
print(df[["pm2_5", "wind_speed_10m", "relative_humidity_2m", "temperature_2m"]].corr().round(2))

print(df.groupby("city")[["pm2_5", "wind_speed_10m"]].corr().round(2))

