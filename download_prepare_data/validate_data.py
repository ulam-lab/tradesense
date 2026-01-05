import psycopg2
import pandas as pd
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Konfiguracja połączenia z bazą danych
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "55432")),
    "dbname": os.getenv("DB_NAME", "trading_data"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASS")
}

def fetch_data(query):
    with psycopg2.connect(**DB_CONFIG) as conn:
        return pd.read_sql(query, conn)

# Pobranie przykładowych danych z tabeli candles_5m
query_candles = "SELECT * FROM candles_5m WHERE ts >= '2020-04-06 00:00:00' LIMIT 10;"
df_candles = fetch_data(query_candles)
print("Przykładowe dane z candles_5m:")
print(df_candles.head())

# Pobranie przykładowych danych z tabeli indicators_5m
query_indicators = "SELECT * FROM indicators_5m WHERE ts >= '2020-04-06 00:00:00' LIMIT 10;"
df_indicators = fetch_data(query_indicators)
print("\nPrzykładowe dane z indicators_5m:")
print(df_indicators.head())

# Walidacja: Sprawdzenie brakujących wartości
print("\nBrakujące wartości w candles_5m:")
print(df_candles.isnull().sum())

print("\nBrakujące wartości w indicators_5m:")
print(df_indicators.isnull().sum())
