# Integracja i Przygotowanie Danych (ETL)

## Cel
W ramach tego etapu dokonujemy walidacji, eksploracji oraz przygotowania danych do treningu modelu ML. Projekt operuje na danych historycznych od **2020-04-06 00:00:00** do **2025-03-31 23:59:59**. 
- **Trening modelu ML:** wykorzystujemy dane z tabeli **indicators_5m**.
- **Decyzje agenta:** opieramy na bieżącej cenie pobieranej z tabeli **candles_5m**.

## Import Danych
- **Źródło:** Baza TimescaleDB
- **Tabele:**  
  - `candles_5m` – zawiera dane świecowe (ts, open, high, low, close, volume, closetime, quoteassetvolume, numberoftrades, takerbuyvolume, takerbuyquotevolume)
  - `indicators_5m` – zawiera obliczone wskaźniki (rsi_14, ema_12, ema_26, sma_20, sma_50, macd, macds, macdh, bbl_20_2_0, bbm_20_2_0, bbu_20_2_0)
- **Zakres dat:** Wszystkie zapytania muszą uwzględniać warunek:  
  `WHERE ts >= '2020-04-06 00:00:00'`

## Walidacja Danych
- **Cele walidacyjne:**
  - Sprawdzenie kompletności danych (brak brakujących wartości).
  - Potwierdzenie, że wszystkie rekordy pochodzą od daty `2020-04-06 00:00:00`.
- **Przykładowe zapytania SQL:**  
  ```sql
  SELECT * FROM candles_5m WHERE ts >= '2020-04-06 00:00:00' LIMIT 10;
  SELECT * FROM indicators_5m WHERE ts >= '2020-04-06 00:00:00' LIMIT 10;
