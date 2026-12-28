
import os
import sys
import pg8000.dbapi


def connect():
    return pg8000.dbapi.connect(
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        user="weather_user",
        password=os.environ["POSTGRES_PASSWORD"],
        database="weather_db",
    )


def latest_run_id():
    connection = connect()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT COALESCE(MAX(run_id), 0) FROM pipeline_runs"
        )
        return cursor.fetchone()[0]
    finally:
        connection.close()


def verify_new_run(previous_run_id):
    connection = connect()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT run_id, status, records_inserted
            FROM pipeline_runs
            WHERE run_id > %s
            ORDER BY run_id DESC
            LIMIT 1
            """,
            (previous_run_id,),
        )

        result = cursor.fetchone()

        if result is None:
            raise RuntimeError(
                "No new pipeline run was recorded"
            )

        run_id, status, records_inserted = result

        if status != "success":
            raise RuntimeError(
                f"Pipeline run {run_id} has status {status}"
            )

        if records_inserted is None or records_inserted <= 0:
            raise RuntimeError(
                f"Pipeline run {run_id} inserted no records"
            )

        print(
            f"VERIFIED: run_id={run_id}, "
            f"status={status}, "
            f"records_inserted={records_inserted}"
        )
    finally:
        connection.close()


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "baseline":
        print(latest_run_id())

    elif len(sys.argv) == 3 and sys.argv[1] == "verify":
        verify_new_run(int(sys.argv[2]))

    else:
        raise SystemExit(
            "Usage: verify_pipeline.py baseline "
            "OR verify_pipeline.py verify RUN_ID"
        )
