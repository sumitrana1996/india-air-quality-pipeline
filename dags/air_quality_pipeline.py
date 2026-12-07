from datetime import timedelta
import pendulum
from airflow.sdk import dag, task

DAY = "{{ macros.ds_add(ds, -1) }}"   # yesterday, relative to the run

@dag(
    schedule="0 6 * * *",                                  # 6 AM...
    start_date=pendulum.datetime(2026, 12, 4, tz="Asia/Kolkata"),  # ...IST
    catchup=True,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["air_quality"],
)
def air_quality_pipeline():

    @task
    def extract_task(day: str):
        from main import extract
        extract(day)

    @task
    def transform_task(day: str):
        from transform import transform
        transform(day)

    @task
    def load_task():
        from load import load
        load()
    
    @task
    def load_bq_task():
        from load_bq import load_bq
        load_bq()

    @task.bash
    def dbt_build_task():
        return ("cd /opt/airflow/project/air_quality_dbt && "
                "/home/airflow/dbt_venv/bin/dbt build")

    (extract_task(DAY) >> transform_task(DAY) >> load_task()
        >> load_bq_task() >> dbt_build_task())

air_quality_pipeline()