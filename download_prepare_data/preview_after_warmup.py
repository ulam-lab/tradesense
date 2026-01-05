# preview_after_warmup.py
from datetime import timedelta
from utils.db_utils import get_db_cursor

# 🛠️ Parametry edytowalne przez użytkownika
WARMUP_DAYS = 90  # <- Zmień w razie potrzeby (np. 60, 120 itd.)
TABLES = {
    "candles_5m": 5,
    "candles_30m": 30,
    "candles_4h": 240,
    "candles_1d": 1440,
}
SAMPLE_LIMIT_FIRST = 1
SAMPLE_LIMIT_LAST = 3

# Mapowanie tabel na odpowiadające im tabele z wskaźnikami
INDICATOR_TABLES = {
    "candles_5m": "indicators_5m",
    "candles_30m": "indicators_30m",
    "candles_4h": "indicators_4h",
    "candles_1d": "indicators_1d",
}

# Lista kolumn wskaźników do pobrania
INDICATOR_COLUMNS = [
    "rsi_14", "ema_12", "ema_26", "sma_20", "sma_50", "macd", "macds", "macdh",
    "bbl_20_2_0", "bbm_20_2_0", "bbu_20_2_0"
]


def main():
    with get_db_cursor() as cur:
        print(f"=== Podgląd danych po warm-upie ({WARMUP_DAYS} dni) ===\n")

        for table, minutes_per_candle in TABLES.items():
            warmup_minutes = WARMUP_DAYS * 24 * 60
            warmup_offset = warmup_minutes // minutes_per_candle

            cur.execute(f"SELECT COUNT(*) FROM {table};")
            total = cur.fetchone()[0]

            if total < warmup_offset:
                print(f"⚠️  {table}: za mało danych ({total} < {warmup_offset})")
                continue

            print(f"→ {table}: pomijam pierwsze {warmup_offset} rekordów ({WARMUP_DAYS} dni warm-up)")

            # Sprawdź które kolumny istnieją w tabeli indicators_XX
            indicator_table = INDICATOR_TABLES[table]
            cur.execute(f"""
                SELECT column_name FROM information_schema.columns
                WHERE table_name = %s AND column_name != 'ts';
            """, (indicator_table,))
            available_cols = set(row[0] for row in cur.fetchall())
            selected_cols = [col for col in INDICATOR_COLUMNS if col in available_cols]

            if not selected_cols:
                print(f"  ⚠️  Brak wskaźników w tabeli {indicator_table}. Upewnij się, że zostały wyliczone.")
                continue

            print(f"  ✓ Wczytane wskaźniki: {', '.join(selected_cols)}")

            selected_cols_sql = ", ".join([f"i.{col}" for col in selected_cols])
            all_fields = f"c.ts, c.open, c.high, c.low, c.close, c.volume"
            if selected_cols_sql:
                all_fields += ", " + selected_cols_sql

            # --- 1 rekord tuż po warm-up ---
            cur.execute(f"""
                SELECT {all_fields}
                FROM {table} c
                LEFT JOIN {indicator_table} i ON c.ts = i.ts
                ORDER BY c.ts
                OFFSET %s LIMIT %s;
            """, (warmup_offset, SAMPLE_LIMIT_FIRST))

            rows = cur.fetchall()
            print("  ▶ Przykład z początku po warm-up:")
            for row in rows:
                ts, o, h, l, c_, v, *indicators = row
                ind_str = " ".join([f"{col.upper()}:{val:.4f}" if val is not None else f"{col.upper()}:None" for col, val in zip(selected_cols, indicators)])
                print(f"    {ts} | O:{o:.4f} H:{h:.4f} L:{l:.4f} C:{c_:.4f} V:{v:.2f} | {ind_str}")

            # --- ostatnie 3 rekordy ---
            cur.execute(f"""
                SELECT {all_fields}
                FROM {table} c
                LEFT JOIN {indicator_table} i ON c.ts = i.ts
                ORDER BY c.ts DESC
                LIMIT %s;
            """, (SAMPLE_LIMIT_LAST,))

            rows = cur.fetchall()[::-1]
            print("  ▶ Ostatnie przykłady:")
            for row in rows:
                ts, o, h, l, c_, v, *indicators = row
                ind_str = " ".join([f"{col.upper()}:{val:.4f}" if val is not None else f"{col.upper()}:None" for col, val in zip(selected_cols, indicators)])
                print(f"    {ts} | O:{o:.4f} H:{h:.4f} L:{l:.4f} C:{c_:.4f} V:{v:.2f} | {ind_str}")
            print()


if __name__ == "__main__":
    main()
