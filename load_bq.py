import logging
import pandas as pd
from google.cloud import bigquery
from config import BASE_PATH, GCP_PROJECT, BQ_DATASET

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

def load_bq():
    files = (BASE_PATH / "data" / "clean").glob("*/air_weather.parquet")
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)

    client = bigquery.Client(project=GCP_PROJECT)
    table_id = f"{GCP_PROJECT}.{BQ_DATASET}.raw_air_weather"

    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()   # wait for the load to finish

    log.info("loaded %d rows into %s", client.get_table(table_id).num_rows, table_id)
    
if __name__ == "__main__": load_bq()