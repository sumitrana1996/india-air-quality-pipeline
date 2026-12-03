import pandas as pd
from config import BASE_PATH

files = (BASE_PATH / "data" / "clean").glob("*/air_weather.parquet")
df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)