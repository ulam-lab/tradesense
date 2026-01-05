import psycopg2
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Konfiguracja połączenia
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "55432"))
DB_NAME = os.getenv("DB_NAME", "trading_data")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")
TABLE = "candles_5m"
FULL_DAY_COUNT = 288  # liczba świec 5m na 1 dzień

def main():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    try:
        with conn.cursor() as cur:
            # 1. Liczba rekordów
            cur.execute(f"SELECT COUNT(*) FROM {TABLE};")
            total = cur.fetchone()[0]
            print(f"Liczba rekordów w {TABLE}: {total}")

            # 2. Oblicz ile trzeba usunąć
            to_remove = total % FULL_DAY_COUNT
            print(f"Świec do usunięcia z początku: {to_remove}")

            if to_remove > 0:
                # 3. Pobierz graniczny timestamp (czyli timestamp rekordu, od którego zostawiamy dane)
                cur.execute(f"""
                    SELECT ts FROM {TABLE}
                    ORDER BY ts
                    OFFSET %s LIMIT 1;
                """, (to_remove,))
                ts_limit = cur.fetchone()[0]

                # 4. Usuń wszystkie rekordy wcześniejsze niż ts_limit
                cur.execute(f"DELETE FROM {TABLE} WHERE ts < %s;", (ts_limit,))
                conn.commit()
                print(f"Usunięto {to_remove} rekordów starszych niż {ts_limit}.")

            # 5. Wyświetl pierwszy i ostatni timestamp po przycięciu
            cur.execute(f"SELECT MIN(ts), MAX(ts) FROM {TABLE};")
            ts_min, ts_max = cur.fetchone()
            print(f"\nZakres danych po przycięciu:")
            print(f"  Pierwszy rekord: {ts_min}")
            print(f"  Ostatni rekord : {ts_max}")

            # 6. Finalna walidacja
            cur.execute(f"SELECT COUNT(*) FROM {TABLE};")
            final_total = cur.fetchone()[0]
            if final_total % FULL_DAY_COUNT == 0:
                print(f"✅ Nowa liczba rekordów ({final_total}) jest podzielna przez 288.")
            else:
                print(f"❌ Błąd: liczba rekordów po przycięciu nadal nie jest poprawna.")

    finally:
        conn.close()

if __name__ == "__main__":
    main()
