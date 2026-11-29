
import pandas as pd

def transform_weather(df):

    # Renomear colunas
    df = df.rename(columns={
        "time": "weather_date",
        "temperature_2m_max": "temp_max",
        "temperature_2m_min": "temp_min",
        "precipitation_sum": "precipitation",
        "wind_speed_10m_max": "wind_speed_max",
        "weather_code": "weather_code"
    })

    # Converter datas
    df["weather_date"] = pd.to_datetime(
        df["weather_date"],
        errors="coerce"
    )

    # Converter valores numéricos
    numeric_columns = [
        "temp_max",
        "temp_min",
        "precipitation",
        "wind_speed_max",
        "weather_code"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remover registros sem informações essenciais
    df = df.dropna(
        subset=["weather_date", "city_name"]
    )

    # Remover duplicidades
    df = df.drop_duplicates(
        subset=["city_name", "weather_date"]
    )

    # Validar temperaturas
    invalid = df["temp_max"] < df["temp_min"]

    if invalid.any():
        raise ValueError(
            "Existem registros com temperaturas inconsistentes."
        )

    # Validar valores negativos
    if (df["precipitation"].dropna() < 0).any():
        raise ValueError(
            "Precipitacao negativa identificada."
        )

    # Retornar dados tratados
    return df
