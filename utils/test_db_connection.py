import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "55432")),
    "dbname": os.getenv("DB_NAME", "trading_data"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASS")
}

try:
    conn = psycopg2.connect(**DB_CONFIG)
    print("Połączenie z TimescaleDB powiodło się!")
    conn.close()
except Exception as e:
    print("Błąd podczas łączenia z bazą:", e)
