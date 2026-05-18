from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

# Configuration de base
default_args = {
    'owner': 'admin',
    'depends_on_past': False,
    'start_date': datetime(2026, 5, 11),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'pipeline_actualites_maroc',
    default_args=default_args,
    description='Pipeline Ingestion -> Silver -> Gold',
    schedule_interval='@hourly', # S'exécute toutes les heures
    catchup=False
) as dag:

    # 1. Lancer le Scraper (Couche Bronze)
    task_ingestion = BashOperator(
        task_id='ingestion_bronze',
        bash_command='python /opt/airflow/scrapers/scraper_batch.py'
    )

    # 2. Nettoyage des données (Couche Silver)
    task_silver = BashOperator(
        task_id='transformation_silver',
        bash_command='python /opt/airflow/transformation/bronze_to_silver.py'
    )

    # 3. Analyse et insertion SQL (Couche Gold)
    task_gold = BashOperator(
        task_id='chargement_gold',
        bash_command='python /opt/airflow/transformation/silver_to_gold.py'
    )

    # L'ordre d'exécution : Ingestion d'abord, puis Silver, puis Gold
    task_ingestion >> task_silver >> task_gold