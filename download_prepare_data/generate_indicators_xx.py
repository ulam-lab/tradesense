# generate_indicators_xx.py
import pandas as pd
import pandas_ta as ta
from utils.db_utils import get_db_connection

# 🔧 Parametry – zmieniaj interwał według potrzeby
INTERVAL = "4h"  # Możliwe: '5m', '30m', '4h', '1d'
SOURCE_TABLE = f"candles_{INTERVAL}"
TARGET_TABLE = f"indicators_{INTERVAL}"


# Oblicz wskaźniki techniczne
def compute_indicators(df):
    df_out = pd.DataFrame()
    df_out["ts"] = df["ts"]

    # RSI
    df_out["rsi_14"] = ta.rsi(df["close"], length=14)

    # EMA
    df_out["ema_12"] = ta.ema(df["close"], length=12)
    df_out["ema_26"] = ta.ema(df["close"], length=26)

    # SMA
    df_out["sma_20"] = ta.sma(df["close"], length=20)
    df_out["sma_50"] = ta.sma(df["close"], length=50)

    # MACD
    macd_df = ta.macd(df["close"], fast=12, slow=26, signal=9)
    if macd_df is not None:
        df_out["macd"] = macd_df["MACD_12_26_9"]
        df_out["macds"] = macd_df["MACDs_12_26_9"]
        df_out["macdh"] = macd_df["MACDh_12_26_9"]

    # Bollinger Bands
    bb = ta.bbands(df["close"], length=20, std=2)
    if bb is not None:
        bb.columns = [c.replace(".", "_") for c in bb.columns]
        df_out["BBL_20_2_0"] = bb["BBL_20_2_0"]
        df_out["BBM_20_2_0"] = bb["BBM_20_2_0"]
        df_out["BBU_20_2_0"] = bb["BBU_20_2_0"]

    return df_out


# Wczytaj dane OHLCV z bazy
def load_price_data():
    with get_db_connection() as conn:
        query = f"""
            SELECT ts, open, high, low, close, volume
            FROM {SOURCE_TABLE}
            ORDER BY ts
        """
        df = pd.read_sql(query, conn)
        return df


# Zapisz dane do bazy
def write_to_database(df):
    with get_db_connection() as conn:
        cur = conn.cursor()
        print(f"Tworzę tabelę {TARGET_TABLE}...")
        cur.execute(f"DROP TABLE IF EXISTS {TARGET_TABLE};")

        columns_sql = ",\n                ".join(
            [f"{col} NUMERIC(24,10)" for col in df.columns if col != "ts"]
        )
        cur.execute(f"""
            CREATE TABLE {TARGET_TABLE} (
                ts TIMESTAMP PRIMARY KEY,
                {columns_sql}
            );
        """)

        print(f"Wstawiam {len(df)} rekordów do {TARGET_TABLE}...")
        for i in range(0, len(df), 10000):
            chunk = df.iloc[i:i+10000]
            args = [tuple(x) for x in chunk.to_numpy()]
            placeholders = ", ".join(["%s"] * len(chunk.columns))
            colnames = ", ".join(df.columns)
            insert_sql = f"INSERT INTO {TARGET_TABLE} ({colnames}) VALUES ({placeholders})"
            cur.executemany(insert_sql, args)
        conn.commit()
        cur.close()

    print("\nPrzykładowe dane wskaźników:")
    print(df.tail(5).to_string(index=False))


# === MAIN ===
def main():
    print(f"=== Liczenie wskaźników dla interwału: {INTERVAL} ===")
    df_prices = load_price_data()
    df_ind = compute_indicators(df_prices)
    write_to_database(df_ind)


if __name__ == "__main__":
    main()
