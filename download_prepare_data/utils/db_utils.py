# db_utils.py
import psycopg2
from contextlib import contextmanager
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Parametry połączenia z bazą
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "55432")),
    "dbname": os.getenv("DB_NAME", "trading_data"),
    "user": os.getenv("DB_USER", "admin"),
    "password": os.getenv("DB_PASS")
}

@contextmanager
def get_db_connection():
    """Kontekstowy manager połączenia z bazą danych."""
    conn = psycopg2.connect(**DB_CONFIG)
    try:
        yield conn
    finally:
        conn.close()

@contextmanager
def get_db_cursor(commit=False):
    """Kontekstowy manager kursora z automatycznym commitem (jeśli commit=True)."""
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            yield cur
            if commit:
                conn.commit()

# Funkcja pomocnicza do sprawdzania, czy tabela istnieje
def table_exists(table_name: str) -> bool:
    with get_db_cursor() as cur:
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = %s
            );
        """, (table_name,))
        return cur.fetchone()[0]
