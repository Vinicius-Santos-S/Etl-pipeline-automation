
import requests
import pandas as pd
import os

from dotenv import load_dotenv

load_dotenv()

CITIES = [
    {
        "city_name": "Sao Paulo",
        "latitude": -23.55,
        "longitude": -46.63
    },
    {
        "city_name": "Rio de Janeiro",
        "latitude": -22.91,
        "longitude": -43.17
    },
    {
        "city_name": "Brasilia",
        "latitude": -15.79,
        "longitude": -47.88
    },
    {
        "city_name": "Curitiba",
        "latitude": -25.43,
        "longitude": -49.27
    },
    {
        "city_name": "Recife",
        "latitude": -8.05,
        "longitude": -34.88
    }
]

def extract_weather():

    all_data = []

    start_date = os.getenv("START_DATE") 
    end_date = os.getenv("END_DATE")

    url = "https://archive-api.open-meteo.com/v1/archive"

    for city in CITIES:

        params = {
            "latitude": city["latitude"],
            "longitude": city["longitude"],
            "start_date": start_date,
            "end_date": end_date,
            "daily": [
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_sum",
                "wind_speed_10m_max",
                "weather_code"
            ],
            "timezone": "America/Sao_Paulo"
        }

        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        result = response.json()

        city_data = pd.DataFrame(result["daily"])

        city_data["city_name"] = city["city_name"]
        city_data["latitude"] = city["latitude"]
        city_data["longitude"] = city["longitude"]

        all_data.append(city_data)

        print(f"Dados extraidos: {city['city_name']}")

    return pd.concat(all_data, ignore_index=True)
