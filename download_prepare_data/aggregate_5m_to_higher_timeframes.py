import psycopg2
from psycopg2.extras import execute_values
import pandas as pd
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "55432"))
DB_NAME = os.getenv("DB_NAME", "trading_data")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")

TABLE_5M   = "candles_5m"
TABLE_30M  = "candles_30m"
TABLE_4H   = "candles_4h"
TABLE_1D   = "candles_1d"

NUMERIC_SAFE_LIMIT = 99999999999999.9999999999  # max for NUMERIC(18,8)                    

def truncate_tables():
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, database=DB_NAME, user=DB_USER, password=DB_PASS)
    try:
        with conn.cursor() as cur:
            cur.execute(f"TRUNCATE TABLE {TABLE_30M} RESTART IDENTITY;")
            cur.execute(f"TRUNCATE TABLE {TABLE_4H} RESTART IDENTITY;")
            cur.execute(f"TRUNCATE TABLE {TABLE_1D} RESTART IDENTITY;")
        conn.commit()
        print("Wyczyszczono tabele docelowe (30m, 4h, 1d).")
    finally:
        conn.close()

def read_5m_data():
    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, database=DB_NAME, user=DB_USER, password=DB_PASS)
    try:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT ts, open, high, low, close, volume,
                       closetime, quoteassetvolume, numberoftrades,
                       takerbuyvolume, takerbuyquotevolume
                FROM {TABLE_5M}
                ORDER BY ts;
            """)
            rows = cur.fetchall()
            columns = [
                "ts", "open", "high", "low", "close", "volume",
                "closetime", "quoteassetvolume", "numberoftrades",
                "takerbuyvolume", "takerbuyquotevolume"
            ]
            return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()

def aggregate_to_interval(df, rule: str):
    df = df.copy()
    df["ts"] = pd.to_datetime(df["ts"])
    df.set_index("ts", inplace=True)

    agg_dict = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
        "volume": "sum",
        "quoteassetvolume": "sum",
        "numberoftrades": "sum",
        "takerbuyvolume": "sum",
        "takerbuyquotevolume": "sum",
        "closetime": "last"
    }

    df_resampled = df.resample(rule, origin="start").agg(agg_dict).dropna(subset=["open", "close"])
    df_resampled.reset_index(inplace=True)
    df_resampled.rename(columns={"ts": "interval_ts"}, inplace=True)

    # Clip numeric columns to avoid overflow on insert
    for col in ["volume", "quoteassetvolume", "takerbuyvolume", "takerbuyquotevolume"]:
        df_resampled[col] = df_resampled[col].clip(upper=NUMERIC_SAFE_LIMIT)

    return df_resampled

def insert_data_to_db(df, target_table):
    rows_to_insert = []
    for _, row in df.iterrows():
        rows_to_insert.append((
            row["interval_ts"],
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

    conn = psycopg2.connect(host=DB_HOST, port=DB_PORT, database=DB_NAME, user=DB_USER, password=DB_PASS)
    try:
        insert_sql = f"""
            INSERT INTO {target_table} (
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
            ON CONFLICT (ts) DO NOTHING;
        """
        with conn.cursor() as cur:
            execute_values(cur, insert_sql, rows_to_insert, page_size=20000)
        conn.commit()
        print(f"Wstawiono {len(rows_to_insert)} rekordów do tabeli {target_table}.")
    finally:
        conn.close()

def main():
    print("1) Truncate docelowych tabel (30m, 4h, 1d)...")
    truncate_tables()

    print("2) Wczytanie danych z candles_5m...")
    df_5m = read_5m_data()
    print(f"   Odczytano {len(df_5m)} rekordów 5m.")
    if df_5m.empty:
        print("Brak danych w tabeli 5m.")
        return

    print("3) Agregacja do 30m...")
    df_30m = aggregate_to_interval(df_5m, "30min")
    print(f"   Otrzymano {len(df_30m)} rekordów.")
    insert_data_to_db(df_30m, TABLE_30M)

    print("4) Agregacja do 4h...")
    df_4h = aggregate_to_interval(df_5m, "4H")
    print(f"   Otrzymano {len(df_4h)} rekordów.")
    insert_data_to_db(df_4h, TABLE_4H)

    print("5) Agregacja do 1d...")
    df_1d = aggregate_to_interval(df_5m, "1D")
    print(f"   Otrzymano {len(df_1d)} rekordów.")
    insert_data_to_db(df_1d, TABLE_1D)

    print("Zakończono.")

if __name__ == "__main__":
    main()
