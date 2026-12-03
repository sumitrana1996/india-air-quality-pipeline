# India Air Quality Pipeline

Daily pipeline that collects hourly air quality (PM2.5, PM10) and weather data
for 5 Indian cities (Delhi, Mumbai, Bengaluru, Kolkata, Chennai) from the free Open-Meteo APIs.

## Architecture
Open-Meteo API → raw JSON → staging CSV → clean Parquet
`data/raw/<date>/` → `data/staging/<date>/` → `data/clean/<date>/`

## How to run
    pip install -r requirements.txt
    python main.py        # extract: fetch API data
    python transform.py   # transform + load: merge, clean, write Parquet
    python analysis.py    # explore the results

## Findings (first run)
- Wind speed vs PM2.5: -0.61 (windier hours are cleaner)
- Temperature vs PM2.5: -0.65 (colder hours are more polluted, from winter inversions)
- Caveat: these combine all cities. Per-city correlations separate the weather effect from city differences.

## Next steps
BigQuery, dbt models, Airflow scheduling, dashboard