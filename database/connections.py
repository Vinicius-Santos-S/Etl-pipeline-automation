import os
import oracledb
from dotenv import load_dotenv

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_SERVICE = os.getenv("DB_SERVICE")

connection_string = (
    f"{DB_HOST}:{DB_PORT}/{DB_SERVICE}"
)

def get_connection():
    try:
        connection = oracledb.connect(
            user=DB_USER,
            password=DB_PASSWORD,
            dsn=connection_string
        )

        print("Conexão com Oracle estabelecida!")
        return connection

    except oracledb.Error as error:
        print(f"Erro na conexão: {error}")
        raise