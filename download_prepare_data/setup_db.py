# setup_db.py

import psycopg2
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Parametry połączenia dla docelowej bazy
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "55432")
DB_NAME = os.getenv("DB_NAME", "trading_data")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")

# Parametry połączenia jako superużytkownik (wymagane do tworzenia usera i bazy)
SUPERUSER = os.getenv("SUPERUSER", DB_USER)
SUPERUSER_PASS = os.getenv("SUPERUSER_PASS", DB_PASS)

TABLES = ["candles_5m", "candles_30m", "candles_4h", "candles_1d"]

def create_user_and_database():
    """
    Łączy się z domyślną bazą 'postgres' jako superużytkownik,
    a następnie weryfikuje istnienie użytkownika i bazy.
    Jeśli nie istnieją, tworzy je.
    """
    try:
        super_conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database="postgres",
            user=SUPERUSER,
            password=SUPERUSER_PASS
        )
    except Exception as e:
        print("Błąd przy połączeniu jako superużytkownik:", e)
        return

    try:
        super_conn.autocommit = True  # Umożliwia wykonanie poleceń DDL bez commitowania
        with super_conn.cursor() as cur:
            # Sprawdzenie istnienia użytkownika
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (DB_USER,))
            if cur.fetchone() is None:
                print(f"Tworzenie użytkownika '{DB_USER}'...")
                cur.execute("CREATE USER {} WITH PASSWORD %s".format(DB_USER), (DB_PASS,))
            else:
                print(f"Użytkownik '{DB_USER}' już istnieje.")

            # Sprawdzenie istnienia bazy danych
            cur.execute("SELECT 1 FROM pg_database WHERE datname=%s", (DB_NAME,))
            if cur.fetchone() is None:
                print(f"Tworzenie bazy danych '{DB_NAME}'...")
                cur.execute("CREATE DATABASE {} OWNER {}".format(DB_NAME, DB_USER))
            else:
                print(f"Baza danych '{DB_NAME}' już istnieje.")
    except Exception as e:
        print("Błąd podczas tworzenia użytkownika lub bazy danych:", e)
    finally:
        super_conn.close()

def create_tables_and_hypertables(cursor):
    """
    Tworzy tabele docelowe oraz konfiguruje je jako hypertable.
    """
    cursor.execute("CREATE EXTENSION IF NOT EXISTS timescaledb;")
    for table_name in TABLES:
        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            ts TIMESTAMP WITHOUT TIME ZONE NOT NULL,
            open NUMERIC(18,8),
            high NUMERIC(18,8),
            low NUMERIC(18,8),
            close NUMERIC(18,8),
            volume NUMERIC(24,10),
            closetime TIMESTAMP WITHOUT TIME ZONE,
            quoteassetvolume NUMERIC(24,10),
            numberoftrades BIGINT,
            takerbuyvolume NUMERIC(24,10),
            takerbuyquotevolume NUMERIC(24,10),
            PRIMARY KEY (ts)
        );
        """
        cursor.execute(create_table_sql)

        create_hypertable_sql = f"""
        SELECT create_hypertable('{table_name}', 'ts', if_not_exists => TRUE);
        """
        cursor.execute(create_hypertable_sql)

def main():
    # Krok 1: Utworzenie użytkownika i bazy, jeśli nie istnieją
    create_user_and_database()
    
    # Krok 2: Połączenie z docelową bazą jako użytkownik docelowy
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
    except Exception as e:
        print("Błąd przy połączeniu z bazą danych:", e)
        return

    try:
        with conn:
            with conn.cursor() as cur:
                create_tables_and_hypertables(cur)
        print("Tabele i hypertable zostały utworzone/zmodyfikowane.")
    except Exception as e:
        print("Błąd podczas tworzenia tabel:", e)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
