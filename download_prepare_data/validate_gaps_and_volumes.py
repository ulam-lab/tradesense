import psycopg2
import sys
from datetime import timedelta
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "55432"))
DB_NAME = os.getenv("DB_NAME", "trading_data")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")

def main():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
    except Exception as e:
        print(f"Nie można połączyć z bazą danych: {e}")
        sys.exit(1)

    ### 1. SPRAWDZENIE LUK DLA 5M ###
    check_5m_gaps(conn)

    ### 2. SUMARYCZNE PORÓWNANIE WOLUMENU 5M vs 1D ###
    compare_daily_volumes(conn)

    conn.close()

def check_5m_gaps(conn):
    """
    Sprawdza, czy w tabeli 'candles_5m' nie występują braki w ciągłości.
    Każdy kolejny rekord powinien być o dokładnie 5 minut dalszy od poprzedniego (w obrębie całego zakresu).
    """
    print("\n=== Sprawdzanie luk w danych 5m ===")

    # Pobieramy wszystkie ts z 5m w kolejności rosnącej
    # Ograniczamy się do zakresu 2020-01-01 do 2024-12-31 (jak w założeniach)
    query_5m = """
        SELECT ts
        FROM candles_5m
        WHERE ts >= '2010-01-01 00:00:00'
          AND ts <= '2025-03-31 23:59:59'
        ORDER BY ts;
    """

    with conn.cursor() as cur:
        cur.execute(query_5m)
        rows = cur.fetchall()  # lista krotek [(ts,), (ts,), ...]

    # Przechodzimy po kolejnych timestampach i sprawdzamy różnicę
    missing_count = 0
    missing_intervals = []
    five_minutes = timedelta(minutes=5)

    # Jeżeli nie mamy danych albo mamy tylko 1 wiersz, nie ma co sprawdzać
    if len(rows) < 2:
        print("  -> Zbyt mało danych, by sprawdzać luki w 5m.")
        return

    for i in range(len(rows) - 1):
        current_ts = rows[i][0]
        next_ts = rows[i + 1][0]
        if next_ts - current_ts != five_minutes:
            missing_count += 1
            # Zachowaj info o tym, jaki zakres czasowy jest "dziurawy"
            # Na przykład next_ts - current_ts mogło być 10 minut, 15, itp.
            delta = (next_ts - current_ts)
            missing_intervals.append((current_ts, next_ts, str(delta)))

    if missing_count == 0:
        print("  -> Brak luk: każda świeca jest oddalona o dokładnie 5 minut.")
    else:
        print(f"  -> Wykryto {missing_count} miejsc, gdzie odstęp != 5 min.")
        print("     Przykład(y):")
        for i in range(min(5, len(missing_intervals))):
            cur_ts, nxt_ts, delta_str = missing_intervals[i]
            print(f"       - TS {cur_ts} -> {nxt_ts}, różnica = {delta_str}")
        print("     (Wyświetlono maks. 5 przykładów)")

def compare_daily_volumes(conn):
    """
    Porównanie dziennych wolumenów w 5m vs 1d.
    Dla każdego dnia zdefiniowanego w danych 1d pobieramy:
      - sum(Volume) z tabeli candles_5m
      - volume z candles_1d
    Następnie obliczamy różnicę i raportujemy.
    """
    print("\n=== Porównanie dziennych wolumenów: 5m vs 1d ===")

    # 1. Zbierz sumy wolumenów z 5m, pogrupowane po dniu (date(ts)).
    query_5m_volume = """
        SELECT
            DATE(ts) as day,
            SUM(volume) as sum_vol_5m
        FROM candles_5m
        WHERE ts >= '2020-01-01 00:00:00'
          AND ts <= '2024-12-31 23:59:59'
        GROUP BY 1
        ORDER BY 1;
    """

    # 2. Zbierz wolumen z 1d, pogrupowany po dniu
    # (może być 1 świeca na dzień, więc sum(volume) = volume, ale użyjemy sum i group by spójnie)
    query_1d_volume = """
        SELECT
            DATE(ts) as day,
            SUM(volume) as sum_vol_1d
        FROM candles_1d
        WHERE ts >= '2020-01-01 00:00:00'
          AND ts <= '2024-12-31 23:59:59'
        GROUP BY 1
        ORDER BY 1;
    """

    # Słowniki day->sum_volume
    daily_vol_5m = {}
    daily_vol_1d = {}

    with conn.cursor() as cur:
        cur.execute(query_5m_volume)
        res_5m = cur.fetchall()
        for day, sum_vol_5m in res_5m:
            daily_vol_5m[day] = float(sum_vol_5m) if sum_vol_5m else 0.0

        cur.execute(query_1d_volume)
        res_1d = cur.fetchall()
        for day, sum_vol_1d in res_1d:
            daily_vol_1d[day] = float(sum_vol_1d) if sum_vol_1d else 0.0

    # 3. Porównanie – przechodzimy po dniach obecnych w 1d lub 5m
    all_days = sorted(set(daily_vol_5m.keys()) | set(daily_vol_1d.keys()))

    differences = []
    for d in all_days:
        vol_5m = daily_vol_5m.get(d, 0.0)
        vol_1d = daily_vol_1d.get(d, 0.0)
        if vol_5m == 0 and vol_1d == 0:
            diff_ratio = 0
        elif vol_5m > 0 and vol_1d > 0:
            # Możemy np. policzyć procentową różnicę
            diff_ratio = abs(vol_1d - vol_5m) / vol_1d
        else:
            # jeden z nich 0, drugi nie
            diff_ratio = 1.0

        # Zachowaj do raportu
        differences.append((d, vol_5m, vol_1d, diff_ratio))

    # 4. Wyświetlamy kilka przykładowych dni z największym rozjazdem
    # (lub w ogóle wyświetlamy wszystkie, jeśli wolisz)
    # Tu w formie: sortujemy malejąco po diff_ratio
    differences.sort(key=lambda x: x[3], reverse=True)

    print("  -> Największe różnice wolumenów (top 5):")
    for i in range(min(5, len(differences))):
        day, v5, v1, ratio = differences[i]
        print(f"     {day} | sum_vol_5m={v5:.2f}, sum_vol_1d={v1:.2f}, różnica(%%)={ratio*100:.2f}")

    # Możemy też wypisać średnią różnicę
    if differences:
        avg_diff = sum(d[3] for d in differences) / len(differences)
        print(f"  -> Średni procentowy rozjazd dziennych wolumenów: {avg_diff*100:.2f}%")
    else:
        print("  -> Brak danych do porównania.")

if __name__ == "__main__":
    main()
