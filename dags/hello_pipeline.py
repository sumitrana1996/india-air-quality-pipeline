from datetime import datetime
from airflow.sdk import dag, task

@dag(schedule="@daily", start_date=datetime(2026, 12, 1), catchup=False)
def hello_pipeline():

    @task
    def extract():
        print("fetching data...")

    @task
    def transform():
        print("cleaning data...")

    extract() >> transform()   # >> means "run this, then that"

hello_pipeline()