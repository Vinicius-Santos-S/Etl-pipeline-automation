
from database.connections import get_connection


def load_weather(df):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # 1. Inserir ou atualizar cidades
        city_merge = """
            MERGE INTO DIM_CITY target
            USING (
                SELECT
                    :city_name AS city_name,
                    :latitude AS latitude,
                    :longitude AS longitude
                FROM dual
            ) source
            ON (target.CITY_NAME = source.city_name)

            WHEN MATCHED THEN UPDATE SET
                target.LATITUDE = source.latitude,
                target.LONGITUDE = source.longitude

            WHEN NOT MATCHED THEN INSERT (
                CITY_NAME,
                LATITUDE,
                LONGITUDE
            )
            VALUES (
                source.city_name,
                source.latitude,
                source.longitude
            )
        """

        cities = df[
            ["city_name", "latitude", "longitude"]
        ].drop_duplicates()

        cursor.executemany(
            city_merge,
            cities.to_dict("records")
        )

        # 2. Recuperar IDs das cidades
        cursor.execute("""
            SELECT CITY_ID, CITY_NAME
            FROM DIM_CITY
        """)

        city_ids = {
            name: city_id
            for city_id, name in cursor.fetchall()
        }

        # 3. Preparar dados meteorológicos
        records = []

        for row in df.itertuples(index=False):

            records.append({
                "city_id": city_ids[row.city_name],
                "weather_date": row.weather_date.to_pydatetime(),
                "temp_max": row.temp_max,
                "temp_min": row.temp_min,
                "precipitation": row.precipitation,
                "wind_speed_max": row.wind_speed_max,
                "weather_code": (
                    int(row.weather_code)
                    if row.weather_code is not None
                    and row.weather_code == row.weather_code
                    else None
                )
            })

        # 4. Inserir ou atualizar os fatos
        fact_merge = """
            MERGE INTO FACT_WEATHER_DAILY target

            USING (
                SELECT
                    :city_id AS city_id,
                    :weather_date AS weather_date,
                    :temp_max AS temp_max,
                    :temp_min AS temp_min,
                    :precipitation AS precipitation,
                    :wind_speed_max AS wind_speed_max,
                    :weather_code AS weather_code
                FROM dual
            ) source

            ON (
                target.CITY_ID = source.city_id
                AND target.WEATHER_DATE = source.weather_date
            )

            WHEN MATCHED THEN UPDATE SET
                target.TEMP_MAX = source.temp_max,
                target.TEMP_MIN = source.temp_min,
                target.PRECIPITATION = source.precipitation,
                target.WIND_SPEED_MAX = source.wind_speed_max,
                target.WEATHER_CODE = source.weather_code,
                target.LOADED_AT = SYSTIMESTAMP

            WHEN NOT MATCHED THEN INSERT (
                CITY_ID,
                WEATHER_DATE,
                TEMP_MAX,
                TEMP_MIN,
                PRECIPITATION,
                WIND_SPEED_MAX,
                WEATHER_CODE
            )
            VALUES (
                source.city_id,
                source.weather_date,
                source.temp_max,
                source.temp_min,
                source.precipitation,
                source.wind_speed_max,
                source.weather_code
            )
        """

        cursor.executemany(
            fact_merge,
            records
        )

        connection.commit()

        print(f"Registros processados: {len(records)}")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()
