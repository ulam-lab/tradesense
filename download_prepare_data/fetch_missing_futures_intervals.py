import psycopg2
from psycopg2.extras import execute_values
import datetime
import time
from binance.client import Client
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ======================
# KONFIGURACJA BAZY
# ======================
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "55432"))
DB_NAME = os.getenv("DB_NAME", "trading_data")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")

TABLE_NAME = "candles_5m"

# ======================
# KONFIGURACJA BINANCE
# ======================
API_KEY = os.getenv("BINANCE_API_KEY")
API_SECRET = os.getenv("BINANCE_API_SECRET")
SYMBOL = "XRPUSDT"
INTERVAL = "5m"

# ======================
# PRZEDZIAŁY DO UZUPEŁNIENIA
# ======================
MISSING_RANGES = [
    (
        datetime.datetime(2022, 2, 26, 0, 0, 0).replace(tzinfo=datetime.timezone.utc),
        datetime.datetime(2022, 3, 1, 0, 0, 0).replace(tzinfo=datetime.timezone.utc)
    ),
    (
        datetime.datetime(2022, 4, 1, 0, 0, 0).replace(tzinfo=datetime.timezone.utc),
        datetime.datetime(2022, 4, 3, 0, 0, 0).replace(tzinfo=datetime.timezone.utc)
    )
]

def interval_to_minutes(interval_str):
    """Mapowanie interwału (np. '5m', '15m') na liczbę minut."""
    mapper = {
        "1m": 1, "3m": 3, "5m": 5, "15m": 15, "30m": 30,
        "1h": 60, "2h": 120, "4h": 240, "6h": 360, "8h": 480, "12h": 720,
        "1d": 1440
    }
    return mapper[interval_str]

def fetch_futures_klines(client, symbol, interval, start_dt, end_dt):
    """
    Pobiera klines z Binance Futures w partiach (limit=1500).
    Zwraca listę klines w formacie surowym (patrz binance futures_klines).
    """
    print(f"  -> Start fetch_futures_klines: {start_dt} -> {end_dt}, interval={interval}")
    all_klines = []
    current = start_dt
    limit = 1500

    while current < end_dt:
        start_ms = int(current.timestamp() * 1000)
        end_ms = int(end_dt.timestamp() * 1000)

        print(f"     Pobieranie partii: {current} -> limit {limit}")
        klines = client.futures_klines(
            symbol=symbol,
            interval=interval,
            startTime=start_ms,
            endTime=end_ms,
            limit=limit
        )

        if not klines:
            print("     Brak dalszych klines (puste). Koniec.")
            break

        print(f"     Otrzymano {len(klines)} klines w tej partii.")
        all_klines.extend(klines)

        last_open_ms = klines[-1][0]
        last_open_dt = datetime.datetime.fromtimestamp(last_open_ms / 1000, tz=datetime.timezone.utc)

        add_minutes = interval_to_minutes(interval)
        current = last_open_dt + datetime.timedelta(minutes=add_minutes)

        print(f"     Przesunięcie current do {current}")
        time.sleep(0.25)  # krótka pauza, by nie przekraczać limitów API

    print(f"  -> Zakończono pobieranie. Łącznie zebrano {len(all_klines)} klines.")
    return all_klines

def klines_to_rows(klines):
    """
    Konwersja surowej listy klines do krotek:
    (ts, open, high, low, close, volume, closetime, quoteassetvolume,
     numberoftrades, takerbuyvolume, takerbuyquotevolume)
    """
    print(f"  -> Rozpoczęto konwersję klines do wierszy. Liczba klines: {len(klines)}")
    rows = []
    for k in klines:
        # k = [OpenTime(ms), Open, High, Low, Close, Volume, CloseTime(ms), 
        #      QuoteAssetVolume, NumberOfTrades, TakerBuyBaseAssetVolume, TakerBuyQuoteAssetVolume, Ignore?]
        open_time_ms = k[0]
        open_val = float(k[1])
        high_val = float(k[2])
        low_val = float(k[3])
        close_val = float(k[4])
        volume_val = float(k[5])
        close_time_ms = k[6]
        quote_asset_vol = float(k[7])
        trades_count = int(k[8])
        taker_buy_base = float(k[9])
        taker_buy_quote = float(k[10])

        open_time_dt = datetime.datetime.fromtimestamp(open_time_ms / 1000, tz=datetime.timezone.utc)
        close_time_dt = datetime.datetime.fromtimestamp(close_time_ms / 1000, tz=datetime.timezone.utc)

        row = (
            open_time_dt,
            open_val,
            high_val,
            low_val,
            close_val,
            volume_val,
            close_time_dt,
            quote_asset_vol,
            trades_count,
            taker_buy_base,
            taker_buy_quote
        )
        rows.append(row)

    print(f"  -> Konwersja zakończona. Uzyskano {len(rows)} wierszy.")
    return rows

def insert_rows_to_db(rows):
    """
    Wstawia rekordy do tabeli candles_5m. ON CONFLICT (ts) DO NOTHING.
    """
    if not rows:
        print("  -> Brak wierszy do wstawienia.")
        return 0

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
            )
            VALUES %s
            ON CONFLICT (ts) DO NOTHING
        """
        from psycopg2.extras import execute_values
        print(f"  -> Rozpoczęto wstawianie {len(rows)} rekordów do bazy...")
        with conn.cursor() as cur:
            execute_values(cur, insert_sql, rows, page_size=1000)
        conn.commit()
        print(f"  -> Wstawianie zakończone.")
        return len(rows)
    finally:
        conn.close()

def main():
    client = Client(api_key=API_KEY, api_secret=API_SECRET)

    print(f"Start pobierania brakujących zakresów dla {SYMBOL}, interwał={INTERVAL}")
    total_inserted = 0
    for (start_dt, end_dt) in MISSING_RANGES:
        print(f"\nPrzedział do uzupełnienia: {start_dt} -> {end_dt}")
        klines = fetch_futures_klines(client, SYMBOL, INTERVAL, start_dt, end_dt)
        print(f"Pobrano {len(klines)} klines w tym przedziale.")
        
        rows = klines_to_rows(klines)
        inserted = insert_rows_to_db(rows)
        print(f"Zapisano w bazie: {inserted} rekordów.")
        total_inserted += inserted

    print(f"\nZakończono. Łącznie wstawiono {total_inserted} nowych rekordów do {TABLE_NAME}.")

if __name__ == "__main__":
    main()
