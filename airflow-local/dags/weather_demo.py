
from datetime import timedelta

import pendulum

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


with DAG(
    dag_id="weather_pipeline_demo",
    description="First Airflow workflow for Project 02",
    start_date=pendulum.datetime(2026, 12, 1, tz="UTC"),
    schedule=None,
    catchup=False,
    default_args={
        "retries": 1,
        "retry_delay": timedelta(seconds=30),
    },
    tags=["portfolio", "weather"],
) as dag:

    extract = BashOperator(
        task_id="extract",
        bash_command="echo 'Extracting weather data'"
    )

    transform = BashOperator(
        task_id="transform",
        bash_command="echo 'Transforming weather records'"
    )

    load = BashOperator(
        task_id="load",
        bash_command="echo 'Loading weather records'"
    )

    extract >> transform >> load
