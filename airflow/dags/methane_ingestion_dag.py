from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


default_args = {
    "owner": "methanewatch",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="methane_carbon_mapper_ingestion",
    default_args=default_args,
    description="Daily incremental methane data ingestion",
    start_date=datetime(2026, 12, 25),
    schedule="0 6 * * *",
    catchup=False,
    tags=["methane", "bigquery", "ingestion"],
) as dag:

    ingest_methane_data = BashOperator(
        task_id="run_incremental_ingestion",
        bash_command="python /opt/airflow/scripts/carbon_mapper_ingestion.py",
    )