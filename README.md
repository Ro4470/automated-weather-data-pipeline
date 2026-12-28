
# Automated Weather Data Ingestion & Analytics Pipeline

A Python-based Data Engineering project that collects hourly
weather forecasts for St. John's, Newfoundland and Labrador,
transforms API responses into structured records, stores
them in PostgreSQL, and orchestrates ingestion using
Apache Airflow.

## Architecture

Open-Meteo API
      |
      v
Python Extraction and Transformation
      |
      v
PostgreSQL Database
      ^
      |
Apache Airflow Orchestration
      |
      v
Pipeline Run Verification

## Technologies

- Python 3.12
- Open-Meteo Weather API
- PostgreSQL 17
- pg8000
- Docker and Docker Compose
- Apache Airflow
- Python unittest
- GitHub Actions

## Features

- Weather data extraction from a public REST API
- API retry handling with exponential backoff
- Hourly forecast transformation
- PostgreSQL storage
- Pipeline execution history
- Containerized deployment
- Airflow orchestration and daily scheduling
- Per-run ingestion verification
- Automated unit tests
- CI testing with GitHub Actions

## Project Structure

- src/fetch_weather.py: Fetches and transforms weather data
- src/load_weather.py: Creates tables and loads PostgreSQL
- src/verify_pipeline.py: Verifies successful ingestion runs
- tests/: Automated Python tests
- airflow-local/dags/: Apache Airflow DAG definitions
- compose.yaml: PostgreSQL and ETL services
- Dockerfile: Weather ETL application image
- requirements.txt: Python dependencies

## Local Setup

### 1. Clone the repository

git clone <YOUR-REPOSITORY-URL>
cd <YOUR-REPOSITORY-NAME>

### 2. Configure environment variables

Create a .env file containing:

POSTGRES_PASSWORD=<YOUR_PRIVATE_PASSWORD>

Never commit this file to Git.

### 3. Start PostgreSQL

docker compose up -d db

### 4. Run the ETL application

docker compose run --rm weather-etl

### 5. View stored forecasts

docker compose exec db psql -U weather_user -d weather_db \
  -c "SELECT COUNT(*) FROM weather_forecasts;"

### 6. Run automated tests

python -m unittest discover -s tests -v

## Apache Airflow

The project includes a separate local Airflow Docker Compose
environment in the airflow-local directory.

The weather_pipeline DAG performs:

1. Capture the previous pipeline run ID.
2. Execute the Python weather ingestion application.
3. Verify a newer successful run.
4. Check the PostgreSQL database, if enabled in the DAG.

The Airflow worker uses a customized Docker image with
pg8000 installed and connects to the weather database
through a shared Docker network.

See airflow-local for configuration files.

## Example Analytics Queries

Total forecast records:

SELECT COUNT(*) FROM weather_forecasts;

Latest pipeline runs:

SELECT run_id, status, records_inserted, started_at
FROM pipeline_runs
ORDER BY run_id DESC
LIMIT 10;

Average temperature by forecast date:

SELECT
    DATE(forecast_time) AS forecast_date,
    ROUND(AVG(temperature_c)::numeric, 2) AS avg_temperature_c
FROM weather_forecasts
GROUP BY DATE(forecast_time)
ORDER BY forecast_date;

## Engineering Lessons

- Working with HTTP APIs and JSON
- Designing repeatable ETL workflows
- Managing PostgreSQL data and pipeline metadata
- Container networking across Compose projects
- Handling environment variables and database credentials
- Debugging authentication and scheduling failures
- Orchestrating workflows with Airflow
- Automating Python tests through CI

## Operational Notes

Airflow runs locally in Docker Desktop.

Scheduled workflows execute only while the required
containers and scheduler are running.

The Windows Task Scheduler integration was disabled
to avoid duplicate automated ingestion.

The repository excludes local credentials and runtime
data. It does not include the existing PostgreSQL volume.

## Future Improvements

- Stronger concurrent-run verification
- Forecast freshness and quality checks
- Data visualization dashboard
- Cloud deployment
- Monitoring and alerting
- More comprehensive integration tests
