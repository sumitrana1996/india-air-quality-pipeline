# India Air Quality Pipeline

End-to-end data pipeline that tracks hourly air quality (PM2.5, PM10) and weather
for 5 Indian cities (Delhi, Mumbai, Bengaluru, Kolkata and Chennai): from a public API
to a tested star schema in BigQuery, orchestrated daily by Airflow.

**📊 [Live dashboard (Looker Studio)](https://datastudio.google.com/reporting/2f626121-f258-4e81-aa57-a3c52d59b071)**

## Architecture

```mermaid
flowchart LR
    subgraph airflow["Airflow DAG (daily, 6 AM IST)"]
    A[Open-Meteo APIs] -->|main.py| B[raw JSON]
    B --> C[staging CSV]
    C -->|transform.py| D[clean Parquet]
    D -->|load.py| E[(PostgreSQL<br/>star schema)]
    D -->|load_bq.py| F[(BigQuery<br/>raw table)]
    F -->|dbt build| G[(BigQuery<br/>star schema + tests)]
    end
    G --> H[Looker Studio<br/>dashboard]
```

Local files are stored in three layers and partitioned by date:
`data/raw/<date>/` (untouched API JSON) → `data/staging/<date>/` (flattened CSV) → `data/clean/<date>/` (merged Parquet).

## Tech stack

Python · pandas · PySpark · PostgreSQL · Docker Compose · Apache Airflow · Google BigQuery · dbt · Looker Studio

## Data model

A star schema with the grain **one row per city per hour**:

- `fact_air_quality_hourly`: PM2.5, PM10, temperature, humidity, wind speed
- `dim_city`: city name, state, latitude, longitude
- `dim_date`: date, day of week, month, weekend flag, season

Full design and reasoning: [docs/schema.md](docs/schema.md)

<!-- Add the dbt lineage screenshot here: dbt docs generate && dbt docs serve -->

## How to run

### Automated (Airflow)

```bash
docker compose up -d --build   # PostgreSQL + Airflow (UI at http://localhost:8080)
```

The `air_quality_pipeline` DAG runs every day at 6 AM IST and processes **yesterday** (a completed day):
`extract → transform → load (PostgreSQL) → load_bq (BigQuery) → dbt build`.
Missed days can be filled with an Airflow backfill. The Airflow container mounts your local
Google credentials (`~/.config/gcloud`) and dbt profile (`~/.dbt`) read-only, and runs dbt
in its own virtual environment.

### Manual

```bash
pip install -r requirements.txt
docker compose up -d        # start PostgreSQL (tables are created on first start)

python backfill.py          # extract + transform the last 30 days
python main.py              # or: extract today only
python transform.py         #     then transform today only

python load.py              # load Parquet into PostgreSQL (upsert)
python load_bq.py           # load Parquet into BigQuery (raw table)

cd air_quality_dbt
dbt build                   # seed, build the star schema and run the 13 tests
```

You need a `.env` file with `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB`, and a
Google Cloud project with BigQuery (the free sandbox is enough).

## Key findings (Nov 3 to Dec 3, 2026)

| City | Avg PM2.5 (µg/m³) | Unsafe days (daily avg > 60) |
|---|---|---|
| Delhi | 125.7 | 31 of 31 |
| Kolkata | 86.8 | 21 of 31 |
| Mumbai | 65.3 | 17 of 31 |
| Chennai | 30.1 | 3 of 31 |
| Bengaluru | 27.6 | 1 of 31 |

- **Worst hour of the day:** 10 PM in Delhi and Kolkata (cold night air traps pollution),
  7 AM in Bengaluru, and 5 to 6 PM in Mumbai and Chennai.
- **Weather:** PM2.5 correlates with wind speed at -0.61 and with temperature at -0.65,
  so calm, cold hours are the most polluted.
- **Caveats:** the correlations combine all cities, so part of the effect is the difference
  between cities rather than the weather. Correlation is not causation. One month includes only
  about 4 weekends, too few to say anything about a weekend effect. The current day's data
  includes forecast hours.

SQL for these results: [sql/analysis.sql](sql/analysis.sql)

## Design decisions

- **Layered, date-partitioned storage:** raw data is never changed, so any day can be re-processed.
- **Idempotent loads:** re-running gives the same result (upsert into PostgreSQL,
  `WRITE_TRUNCATE` into BigQuery, overwritten date folders).
- **ETL and ELT side by side:** Python transforms the data before loading it into PostgreSQL (ETL),
  while BigQuery receives raw data and dbt transforms it in the warehouse (ELT).
- **Data tests:** 13 dbt tests check keys, relationships, allowed values and the fact table's grain.
  A failing test stops the models built on top of it.
- **Orchestration with logical dates:** each Airflow run processes the day before its logical date,
  never `now()`, so any run can be re-run or backfilled with the same result. Tasks retry twice,
  and extraction fails loudly if any city fails.
- **Pinned dependencies:** the Airflow image pins the same pandas, NumPy and PyArrow versions as local
  development, after a version mismatch broke Parquet reads (environment drift).
- **pandas vs Spark:** `transform_spark.py` is a PySpark version of the transform step, for comparison.
  At this data size pandas is faster; Spark is there to scale if the data grows.
- **Config in one place:** paths, cities and connection settings live in `config.py`,
  and secrets stay in `.env`, outside Git.

## Next steps

- Store Airflow's metadata in PostgreSQL instead of the standalone container
- Add more cities and pollutants
- Alert on failed runs (email or Slack)
