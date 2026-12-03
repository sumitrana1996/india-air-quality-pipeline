import pandas as pd
from config import STAGING_DIR, CLEAN_DIR

# 1. Combine all city files
air = pd.concat([pd.read_csv(f) for f in STAGING_DIR.glob("*_air.csv")], ignore_index=True)
weather = pd.concat([pd.read_csv(f) for f in STAGING_DIR.glob("*_weather.csv")], ignore_index=True)

df = air.merge(weather, on=["city", "time"], how="inner")
print(len(air), len(weather), len(df))

# 3. Make 'time' a real datetime so you can filter and group by date
df["time"] = pd.to_datetime(df["time"])
print(df.isna().sum())
# 5. Drop rows with no PM2.5 reading
df = df.dropna(subset=["pm2_5"])
df["date"] = df["time"].dt.date   # 2026-11-26 14:00 becomes 2026-11-26

# 6. Your first insight: average pollution per city, worst first
summary = df.groupby("city")[["pm2_5", "pm10"]].mean().round(1)
print(summary.sort_values("pm2_5", ascending=False))

# Create folder if it doesn't exist
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

# File path
file_path = CLEAN_DIR / "air_weather.parquet"

# Save file to parquet
df.to_parquet(file_path)

daily = df.groupby(["city", "date"])["pm2_5"].mean().round(1)
print(daily)

worst_idx = df.groupby("city")["pm2_5"].idxmax()
worst = df.loc[worst_idx, ["city", "time", "pm2_5"]]
print(worst.sort_values("pm2_5", ascending=False))

# New: does weather affect pollution?
print(df[["pm2_5", "wind_speed_10m", "relative_humidity_2m", "temperature_2m"]].corr().round(2))

print(df.groupby("city")[["pm2_5", "wind_speed_10m"]].corr().round(2))

