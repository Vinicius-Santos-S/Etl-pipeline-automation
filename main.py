
import uuid

from datetime import datetime

from database.connections import get_connection

from etl.extract import extract_weather
from etl.transform import transform_weather
from etl.load import load_weather


def register_log(run_id, status, extracted=0,
                 processed=0, error=None):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE ETL_LOG
            SET
                END_TIME = SYSTIMESTAMP,
                STATUS = :status,
                ROWS_EXTRACTED = :extracted,
                ROWS_PROCESSED = :processed,
                ERROR_MESSAGE = :error
            WHERE RUN_ID = :run_id
        """, {
            "status": status,
            "extracted": extracted,
            "processed": processed,
            "error": str(error)[:4000] if error else None,
            "run_id": run_id
        })

        connection.commit()

    finally:
        cursor.close()
        connection.close()


def run_pipeline():

    run_id = str(uuid.uuid4())

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO ETL_LOG (
            RUN_ID,
            STATUS
        )
        VALUES (
            :run_id,
            'RUNNING'
        )
    """, {"run_id": run_id})

    connection.commit()
    cursor.close()
    connection.close()

    extracted = 0
    processed = 0

    try:

        print("Iniciando ETL...")

        # EXTRACT
        raw_data = extract_weather()
        extracted = len(raw_data)

        print("Extracao concluida.")

        # TRANSFORM
        transformed_data = transform_weather(raw_data)
        processed = len(transformed_data)

        print("Transformacao concluida.")

        # LOAD
        load_weather(transformed_data)

        print("Carregamento concluido.")

        register_log(
            run_id,
            "SUCCESS",
            extracted,
            processed
        )

        print("Pipeline executado com sucesso!")

    except Exception as error:

        register_log(
            run_id,
            "FAILED",
            extracted,
            processed,
            error
        )

        print(f"Erro no pipeline: {error}")

        raise


if __name__ == "__main__":
    run_pipeline()
