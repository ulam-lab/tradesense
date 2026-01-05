import os
import sys
import zipfile
import psycopg2
from psycopg2.extras import execute_values
import pandas as pd
import datetime
from glob import glob
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# === KONFIGURACJA BAZY ===
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "55432"))
DB_NAME = os.getenv("DB_NAME", "trading_data")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")

# === PARAMETRY DANYCH ===
SYMBOL = "XRPUSDT"
INTERVAL = "5m"  # można rozszerzyć o inne interwały
DATA_DIR = "binance_data"
TABLE_NAME = "candles_5m"

# Zakres dat nie jest używany bezpośrednio przy rozpakowywaniu – 
# zakładamy, że w nazwie pliku mamy rok i miesiąc.
# Jeśli chcesz filtrować pliki, możesz użyć dodatkowych warunków.

# Kolumny zgodnie z danymi Binance Data Vision (CSV nie zawiera nagłówka)
COLUMNS = [
    "OpenTime", "Open", "High", "Low", "Close", "Volume",
    "CloseTime", "QuoteAssetVolume", "NumberOfTrades",
    "TakerBuyVolume", "TakerBuyQuoteVolume", "Ignore"
]

def clear_table(conn, table_name):
    with conn.cursor() as cur:
        cur.execute(f"TRUNCATE TABLE {table_name} RESTART IDENTITY;")
    conn.commit()
    print(f"✔️  Tabela {table_name} wyczyszczona.")

def process_zip_file(zip_path):
    """
    Wypakowuje plik ZIP, wczytuje zawarty CSV do DataFrame.
    Zakłada, że plik ZIP zawiera jeden plik CSV.
    Jeśli pierwszy wiersz zawiera nagłówek, zostanie on pominięty.
    """
    print(f"Przetwarzanie pliku: {zip_path}")
    with zipfile.ZipFile(zip_path, 'r') as z:
        file_list = z.namelist()
        if not file_list:
            print(f"  -> Brak plików w {zip_path}")
            return None

        csv_filename = file_list[0]
        with z.open(csv_filename) as f:
            # Wczytujemy CSV z założeniem, że nie ma nagłówka
            df = pd.read_csv(f, header=None, names=COLUMNS)
    
    # Jeśli pierwszy wiersz zawiera tekst (np. "open_time"), pomijamy go
    try:
        # Próba konwersji pierwszej wartości na float – jeśli nie uda się, to mamy nagłówek
        float(df.iloc[0, 0])
    except ValueError:
        df = df.iloc[1:].reset_index(drop=True)
    
    # Usuń kolumnę "Ignore"
    df.drop(columns=["Ignore"], inplace=True)
    
    # Konwersja kolumn czasowych oraz numerycznych
    df["OpenTime"] = pd.to_datetime(df["OpenTime"].astype("int64"), unit="ms", utc=True).dt.tz_convert(None)
    df["CloseTime"] = pd.to_datetime(df["CloseTime"].astype("int64"), unit="ms", utc=True).dt.tz_convert(None)
    numeric_cols = ["Open", "High", "Low", "Close", "Volume", "QuoteAssetVolume", "TakerBuyVolume", "TakerBuyQuoteVolume"]
    df[numeric_cols] = df[numeric_cols].astype(float)
    df["NumberOfTrades"] = df["NumberOfTrades"].astype(int)
    
    return df


def insert_df_to_db(conn, df, table_name):
    rows = []
    for _, row in df.iterrows():
        rows.append((
            row["OpenTime"],
            row["Open"],
            row["High"],
            row["Low"],
            row["Close"],
            row["Volume"],
            row["CloseTime"],
            row["QuoteAssetVolume"],
            row["NumberOfTrades"],
            row["TakerBuyVolume"],
            row["TakerBuyQuoteVolume"]
        ))
    insert_sql = f"""
        INSERT INTO {table_name} (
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
        )
        VALUES %s
        ON CONFLICT (ts) DO NOTHING;
    """
    with conn.cursor() as cur:
        execute_values(cur, insert_sql, rows, page_size=1000)
    conn.commit()
    print(f"  -> Wstawiono {len(rows)} rekordów do tabeli {table_name}.")

def main():
    # Połącz z bazą TimescaleDB
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
    except Exception as e:
        print(f"Nie można połączyć z bazą: {e}")
        sys.exit(1)

    # 1. Wyczyszczenie tabeli
    clear_table(conn, TABLE_NAME)

    # 2. Znalezienie wszystkich plików ZIP dla danego symbolu i interwału
    pattern = os.path.join(DATA_DIR, f"{SYMBOL}-{INTERVAL}-*.zip")
    zip_files = sorted(glob(pattern))
    if not zip_files:
        print(f"Nie znaleziono plików pasujących do wzorca {pattern}")
        conn.close()
        sys.exit(0)

    total_inserted = 0
    # 3. Przetwarzanie każdego pliku ZIP
    for zip_path in zip_files:
        df = process_zip_file(zip_path)
        if df is not None and not df.empty:
            insert_df_to_db(conn, df, TABLE_NAME)
            total_inserted += len(df)
        else:
            print(f"  -> Brak danych w {zip_path}")

    conn.close()
    print(f"\n✅ Całość zakończona. Łącznie wstawiono {total_inserted} rekordów.")

if __name__ == "__main__":
    main()
