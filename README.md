# ETL Pipeline Automation — Weather Data

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Oracle](https://img.shields.io/badge/Oracle-Database%20XE-F80000?style=for-the-badge&logo=oracle&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Processing-150458?style=for-the-badge&logo=pandas&logoColor=white)
![API](https://img.shields.io/badge/REST-API-009688?style=for-the-badge)
![Status](https://img.shields.io/badge/Project-In%20Development-orange?style=for-the-badge)

## Overview

ETL Pipeline Automation is a data engineering project designed to collect, transform, validate, and store historical weather data from multiple Brazilian cities.

The pipeline consumes data from the Open-Meteo Historical Weather API, processes the information using Python and Pandas, and loads the resulting records into an Oracle Database.

The project demonstrates the implementation of an ETL architecture (Extract, Transform, Load), relational database modeling, data validation, and automated data loading.

## Business Objective

The main objective is to build a reliable and reusable data pipeline capable of consolidating weather information from different locations into a centralized database.

The solution aims to:

- Automate data collection from an external API.
- Standardize and validate incoming records.
- Store historical weather information in Oracle Database.
- Prevent duplicate records during repeated executions.
- Maintain an execution history for pipeline monitoring.
- Provide structured data for future analytical applications.

## Architecture

```text
        Open-Meteo Historical API
                  |
                  v
           EXTRACT
             Python
           Requests
                  |
                  v
           TRANSFORM
             Python
             Pandas
                  |
                  v
             LOAD
          python-oracledb
                  |
                  v
          ORACLE DATABASE
                  |
          +-------+-------+
          |       |       |
          v       v       v
       DIM_CITY  FACT_   ETL_LOG
                WEATHER
```

## Technologies

| Technology | Purpose |
|---|---|
| Python | Pipeline development and orchestration |
| Requests | API consumption |
| Pandas | Data transformation and validation |
| python-oracledb | Oracle database connectivity |
| Oracle Database XE | Relational data storage |
| SQL Developer | Database administration and queries |
| Git / GitHub | Version control and documentation |

## Data Source

**Open-Meteo — Historical Weather API**

Documentation: https://open-meteo.com/en/docs/historical-weather-api

The API provides historical meteorological information, including:

- Maximum temperature.
- Minimum temperature.
- Daily precipitation.
- Maximum wind speed.
- Weather condition codes.

### Monitored Locations

The initial implementation monitors five Brazilian cities:

| City | State |
|---|---|
| São Paulo | SP |
| Rio de Janeiro | RJ |
| Brasília | DF |
| Curitiba | PR |
| Recife | PE |

The collection period is configurable through environment variables.

## Database Design

The Oracle database contains three main tables.

### 1. DIM_CITY

Stores the geographical information of monitored cities.

| Column | Description |
|---|---|
| CITY_ID | Unique city identifier (Primary Key) |
| CITY_NAME | City name |
| LATITUDE | Geographic latitude |
| LONGITUDE | Geographic longitude |

### 2. FACT_WEATHER_DAILY

Stores daily meteorological observations.

| Column | Description |
|---|---|
| CITY_ID | City identifier (Foreign Key) |
| WEATHER_DATE | Observation date |
| TEMP_MAX | Maximum daily temperature |
| TEMP_MIN | Minimum daily temperature |
| PRECIPITATION | Daily accumulated precipitation |
| WIND_SPEED_MAX | Maximum wind speed |
| WEATHER_CODE | Weather condition code |
| LOADED_AT | Database loading timestamp |

A unique constraint on CITY_ID and WEATHER_DATE prevents duplicate daily records for the same city.

### 3. ETL_LOG

Stores pipeline execution information.

| Column | Description |
|---|---|
| RUN_ID | Unique execution identifier |
| START_TIME | Execution start timestamp |
| END_TIME | Execution completion timestamp |
| STATUS | Execution status |
| ROWS_EXTRACTED | Number of extracted records |
| ROWS_PROCESSED | Number of processed records |
| ERROR_MESSAGE | Error details, when applicable |

## Project Structure

```text
etl-pipeline-automation/
│
├── config/
│   └── settings.py
│
├── database/
│   ├── connection.py
│   └── create_tables.sql
│
├── etl/
│   ├── extract.py
│   ├── transform.py
│   └── load.py
│
├── logs/
│
├── main.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ETL Process

### Extract

The extraction module sends HTTP requests to the Open-Meteo Historical Weather API.

It retrieves daily weather observations for each configured city and combines the results into a Pandas DataFrame.

### Transform

The transformation module:

- Renames columns according to the database naming convention.
- Converts dates into datetime objects.
- Converts numeric fields into appropriate data types.
- Removes invalid records with missing essential information.
- Eliminates duplicate city/date combinations.
- Validates temperature consistency and precipitation values.

### Load

The loading module connects to Oracle Database and performs two main operations:

1. Inserts or updates city records in DIM_CITY.
2. Inserts or updates daily weather records in FACT_WEATHER_DAILY.

Oracle MERGE statements are used to implement an upsert strategy, allowing repeated executions without generating duplicate city/date records.

### Monitoring

Each pipeline execution receives a unique UUID.

The ETL_LOG table records:

- Execution start and end timestamps.
- Execution status.
- Number of extracted records.
- Number of processed records.
- Error information.

## Installation

### Prerequisites

- Python 3.11 or later.
- Oracle Database XE.
- Oracle SQL Developer.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/etl-pipeline-automation.git

cd etl-pipeline-automation
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Oracle Database

Create the ETL_USER account in Oracle Database and execute the SQL statements available in:

```text
database/create_tables.sql
```

Ensure that the database service is accessible.

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
ORACLE_USER=ETL_USER
ORACLE_PASSWORD=your_password
ORACLE_DSN=localhost:1521/XEPDB1

START_DATE=2025-01-01
END_DATE=2025-01-31
```

Never commit your `.env` file to GitHub.

### 6. Run the pipeline

```bash
python main.py
```

## Data Validation

After execution, use SQL Developer to verify the records.

### Check monitored cities

```sql
SELECT *
FROM DIM_CITY;
```

### Check weather records

```sql
SELECT
    C.CITY_NAME,
    F.WEATHER_DATE,
    F.TEMP_MAX,
    F.TEMP_MIN,
    F.PRECIPITATION
FROM FACT_WEATHER_DAILY F
INNER JOIN DIM_CITY C
    ON F.CITY_ID = C.CITY_ID
ORDER BY F.WEATHER_DATE;
```

### Check execution history

```sql
SELECT *
FROM ETL_LOG
ORDER BY START_TIME DESC;
```

### Check duplicate records

```sql
SELECT
    CITY_ID,
    WEATHER_DATE,
    COUNT(*)
FROM FACT_WEATHER_DAILY
GROUP BY CITY_ID, WEATHER_DATE
HAVING COUNT(*) > 1;
```

## Idempotency

The pipeline uses Oracle MERGE statements and unique constraints to prevent duplicate records when the same dataset is processed multiple times.

Running the pipeline repeatedly should update existing records instead of inserting duplicate city/date combinations.

## Future Improvements

- Implement incremental data extraction.
- Add automatic retries for API failures.
- Implement structured logging.
- Add data quality metrics.
- Implement email notifications for failed executions.
- Schedule automatic pipeline execution.
- Build a monitoring dashboard using Power BI.
- Add automated tests with Pytest.
- Improve transaction management and bulk loading performance.

## Author

**Vinicius Santos Silva**

Data Analytics | Python | SQL | Oracle Database | Data Engineering

This project was developed as part of a personal Data Analytics and Data Engineering portfolio.
