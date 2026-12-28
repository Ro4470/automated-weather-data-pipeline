
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import logging

import pg8000.dbapi

from fetch_weather import fetch_weather, transform_weather



def connect_database():
    return pg8000.dbapi.connect(
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        database="weather_db",
        user="weather_user",
        password=os.environ["POSTGRES_PASSWORD"]
    )


def create_tables(cursor):
    # Track every pipeline execution.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_runs (
            run_id BIGINT GENERATED ALWAYS AS IDENTITY
                PRIMARY KEY,
            started_at TIMESTAMPTZ NOT NULL,
            finished_at TIMESTAMPTZ,
            status TEXT NOT NULL,
            records_inserted INTEGER NOT NULL DEFAULT 0,
            error_message TEXT
        )
    """)

    # Preserve the existing forecasts table.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS weather_forecasts (
            id BIGINT GENERATED ALWAYS AS IDENTITY
                PRIMARY KEY,
            location TEXT NOT NULL,
            forecast_time TIMESTAMPTZ NOT NULL,
            collected_at TIMESTAMPTZ NOT NULL,
            temperature_c DOUBLE PRECISION,
            humidity_percent INTEGER,
            precipitation_mm DOUBLE PRECISION
        )
    """)

    # Add a nullable column to existing records.
    # Earlier records will have run_id = NULL.
    cursor.execute("""
        ALTER TABLE weather_forecasts
        ADD COLUMN IF NOT EXISTS run_id BIGINT
            REFERENCES pipeline_runs(run_id)
    """)

    # Prevent duplicate forecast hours inside one run.
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
            uq_weather_run_location_time
        ON weather_forecasts (
            run_id,
            location,
            forecast_time
        )
    """)


def load_weather(records):
    connection = connect_database()
    cursor = connection.cursor()
    run_id = None

    try:
        create_tables(cursor)
        connection.commit()

        # Register the beginning of a run.
        cursor.execute("""
            INSERT INTO pipeline_runs (
                started_at,
                status
            )
            VALUES (%s, %s)
            RETURNING run_id
        """, (
            datetime.now(timezone.utc),
            "running"
        ))

        run_id = cursor.fetchone()[0]
        connection.commit()

        print(f"Starting pipeline run {run_id}")

        collected_at = datetime.now(timezone.utc)
        inserted = 0

        for record in records:
            forecast_time = datetime.fromisoformat(
                record["timestamp"]
            ).replace(
                tzinfo=ZoneInfo("America/St_Johns")
            )

            cursor.execute("""
                INSERT INTO weather_forecasts (
                    run_id,
                    location,
                    forecast_time,
                    collected_at,
                    temperature_c,
                    humidity_percent,
                    precipitation_mm
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s
                )
                ON CONFLICT (
                    run_id,
                    location,
                    forecast_time
                ) DO NOTHING
            """, (
                run_id,
                "St. John's",
                forecast_time,
                collected_at,
                record["temperature_c"],
                record["humidity_percent"],
                record["precipitation_mm"]
            ))

            inserted += cursor.rowcount

        # Mark the execution as successful.
        cursor.execute("""
            UPDATE pipeline_runs
            SET finished_at = %s,
                status = %s,
                records_inserted = %s
            WHERE run_id = %s
        """, (
            datetime.now(timezone.utc),
            "success",
            inserted,
            run_id
        ))

        connection.commit()

        print(f"Run {run_id} completed.")
        print(f"Inserted {inserted} records.")

    except Exception as error:
        connection.rollback()

        if run_id is not None:
            try:
                cursor.execute("""
                    UPDATE pipeline_runs
                    SET finished_at = %s,
                        status = %s,
                        error_message = %s
                    WHERE run_id = %s
                """, (
                    datetime.now(timezone.utc),
                    "failed",
                    str(error),
                    run_id
                ))
                connection.commit()
            except Exception:
                connection.rollback()

        raise

    finally:
        cursor.close()
        connection.close()


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )
    weather_data = fetch_weather()
    records = transform_weather(weather_data)
    load_weather(records)


if __name__ == "__main__":
    main()
