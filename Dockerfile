FROM apache/airflow:3.1.0
COPY requirements-airflow.txt /
RUN pip install --no-cache-dir "apache-airflow==3.1.0" -r /requirements-airflow.txt