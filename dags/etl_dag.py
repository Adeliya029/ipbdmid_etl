from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys

# supaya Airflow bisa akses project kamu
sys.path.insert(0, "/opt/airflow/project")

# import function ETL
from etl_pipeline import extract_data, transform_data, load_data


default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="etl_pipeline",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,  
    catchup=False,
    tags=["etl", "project"],
) as dag:

    # TASKS
    extract = PythonOperator(
        task_id="extract",
        python_callable=extract_data
    )

    transform = PythonOperator(
        task_id="transform",
        python_callable=transform_data
    )

    load = PythonOperator(
        task_id="load",
        python_callable=load_data
    )

    # FLOW
    extract >> transform >> load