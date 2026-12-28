
from datetime import timedelta

import pendulum
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator


with DAG(
    dag_id="weather_pipeline",
    description="Automated weather ingestion with run verification",
    start_date=pendulum.datetime(
    2026, 12, 27, tz="America/St_Johns"
    ),
    schedule="0 9 * * *",
    catchup=False,
    max_active_runs=1,
    default_args={
        "retries": 1,
        "retry_delay": timedelta(minutes=2),
    },
    tags=["weather", "data-engineering", "portfolio"],
) as dag:

    capture_baseline = BashOperator(
        task_id="capture_baseline",
        bash_command=(
            "python /opt/airflow/weather_src/"
            "verify_pipeline.py baseline"
        ),
        do_xcom_push=True,
    )

    ingest_weather = BashOperator(
        task_id="ingest_weather",
        bash_command=(
            "python /opt/airflow/weather_src/"
            "load_weather.py"
        ),
    )

    verify_ingestion = BashOperator(
        task_id="verify_ingestion",
        bash_command=(
            "python /opt/airflow/weather_src/"
            "verify_pipeline.py verify "
            "{{ ti.xcom_pull(task_ids='capture_baseline') }}"
        ),
    )

    capture_baseline >> ingest_weather >> verify_ingestion
