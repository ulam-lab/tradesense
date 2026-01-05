import psycopg2
from psycopg2.extras import execute_values
import pandas as pd
from datetime import timedelta
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ==============================
# KONFIGURACJA BAZY
# ==============================
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "55432"))
DB_NAME = os.getenv("DB_NAME", "trading_data")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")

TABLE_NAME = "candles_5m"  # Tabela z danymi 5-minutowymi

# ==============================
# FUNKCJA SNAP_Timestamps
# ==============================
def snap_timestamps(ts, interval_minutes=5, tolerance_minutes=2.5):
    """
    Przetwarza posortowaną serię timestampów (pd.Timestamp) i zwraca nową serię,
    w której każdy timestamp jest "przypięty" do siatki interwału.
    
    - Pierwszy timestamp zaokrąglany do najbliższej granicy.
    - Dla kolejnych ustalamy oczekiwany czas = poprzednio przypięty + interwał.
      Jeśli różnica między surowym a oczekiwanym mieści się w tolerancji,
      używamy oczekiwanego. W przeciwnym razie zaokrąglamy surowy timestamp.
    - Zapewniamy monotoniczność (jeśli snapping cofałby się, wymuszamy timestamp > poprzedni).
    """
    if ts.empty:
        return ts
    new_ts = []

    # Zaokrąglamy pierwszy timestamp do najbliższego interwału
    current = ts.iloc[0].round(f'{interval_minutes}T')
    new_ts.append(current)

    for t in ts.iloc[1:]:
        expected = current + timedelta(minutes=interval_minutes)
        diff_sec = abs((t - expected).total_seconds())
        if diff_sec <= tolerance_minutes * 60:
            snapped = expected
        else:
            snapped = t.round(f'{interval_minutes}T')
            # Zapewniamy, że nowy timestamp nie będzie wcześniejszy niż poprzedni
            if snapped <= current:
                snapped = current + timedelta(minutes=interval_minutes)
        new_ts.append(snapped)
        current = snapped

    return pd.Series(new_ts, index=ts.index)

# ==============================
# POMOCNICZE FUNKCJE
# ==============================
def read_data_from_db():
    """
    Łączy się z bazą i czyta wszystkie rekordy z tabeli candles_5m do Pandas DataFrame.
    Zwraca DataFrame, gdzie ts jest kolumną datetime.
    """
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    try:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT 
                    ts,
                    open,
                    high,
                    low,
                    close,
                    volume,
                    closetime,
                    quoteassetvolume,
                    numberoftrades,
                    takerbuyvolume,
                    takerbuyquotevolume
                FROM {TABLE_NAME}
                ORDER BY ts;
            """)
            rows = cur.fetchall()
            columns = [
                "ts","open","high","low","close","volume",
                "closetime","quoteassetvolume","numberoftrades",
                "takerbuyvolume","takerbuyquotevolume"
            ]
            df = pd.DataFrame(rows, columns=columns)
        return df
    finally:
        conn.close()

def truncate_table():
    """
    Czyści (TRUNCATE) tabelę candles_5m.
    """
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    try:
        with conn.cursor() as cur:
            cur.execute(f"TRUNCATE TABLE {TABLE_NAME} RESTART IDENTITY;")
            conn.commit()
            print(f"Tabela {TABLE_NAME} została wyczyszczona.")
    finally:
        conn.close()

def reinsert_data(df):
    """
    Wstawia rekordy z df do tabeli candles_5m (po TRUNCATE).
    Zakładamy, że df zawiera te same kolumny co oryginalnie (ts, open, high, ...).
    """
    rows_to_insert = []
    for _, row in df.iterrows():
        rows_to_insert.append((
            row["ts"],
            row["open"],
            row["high"],
            row["low"],
            row["close"],
            row["volume"],
            row["closetime"],
            row["quoteassetvolume"],
            row["numberoftrades"],
            row["takerbuyvolume"],
            row["takerbuyquotevolume"]
        ))

    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    try:
        insert_sql = f"""
            INSERT INTO {TABLE_NAME} (
                ts,
                open,
                high,
                low,
                close,
                volume,
                closetime,
                quoteassetvolume,
                numberoftrades,
                takerbuyvolume,
                takerbuyquotevolume
            ) VALUES %s
            ON CONFLICT (ts) DO NOTHING
        """
        with conn.cursor() as cur:
            execute_values(cur, insert_sql, rows_to_insert, page_size=2000)
        conn.commit()
        print(f"Wstawiono {len(rows_to_insert)} rekordów do tabeli {TABLE_NAME}.")
    finally:
        conn.close()

# ==============================
# GŁÓWNY SKRYPT
# ==============================
def main():
    print("1) Wczytywanie danych z bazy...")
    df = read_data_from_db()
    print(f"  Odczytano {len(df)} rekordów.")
    if df.empty:
        print("Brak danych w tabeli.")
        return

    # Sortujemy po ts (powinno już być posortowane, ale na wszelki wypadek)
    df.sort_values("ts", inplace=True)
    df.reset_index(drop=True, inplace=True)

    print("2) Sprawdzanie i korygowanie timestampów (resampling) do interwału 5m...")
    original_ts = df["ts"].copy()
    snapped_ts = snap_timestamps(original_ts, interval_minutes=5, tolerance_minutes=2.5)
    df["ts"] = snapped_ts

    # Jeżeli chcesz też zaktualizować closetime (np. ustawić go na ts + 5min), możesz dodać analogiczną korektę.
    # Tutaj - w przykładzie - pozostawiamy closetime bez zmian.

    # Sprawdźmy, ile rekordów zmieniło timestamp
    changed = (original_ts != snapped_ts).sum()
    print(f"  Zmienionych timestampów: {changed} (z {len(df)})")

    print("3) TRUNCATE i ponowne wstawienie do bazy (z ujednoliconymi timestamps)...")
    truncate_table()
    reinsert_data(df)
    print("Zakończono.")

if __name__ == "__main__":
    main()
