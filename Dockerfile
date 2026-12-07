FROM apache/airflow:3.1.0
COPY requirements-airflow.txt /
RUN pip install --no-cache-dir "apache-airflow==3.1.0" -r /requirements-airflow.txt
RUN python -m venv /home/airflow/dbt_venv && \
    /home/airflow/dbt_venv/bin/pip install --no-cache-dir dbt-bigquery==1.12.5