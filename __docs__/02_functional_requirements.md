# Wymagania Funkcjonalne

## Strategia Tradingowa
- **Long Only:** Operacje wyłącznie w pozycji long, bez użycia short czy margin.
- **Symbol:** `XRPUSDT`

## Interwały Czasowe
- **Główny interwał:** `5m`
- **Dodatkowe interwały:** `30m`, `4h`, `1d`

## Dane i Wskaźniki
- **Zakres danych:**  
  Dane historyczne od `2020-04-06 00:00:00` do `2025-03-31 23:59:59`
- **Źródła danych:**  
  Dane rynkowe wraz z obliczonymi wskaźnikami technicznymi:
  - `rsi_14`, `macd`, `macds`, `macdh`, `ema_12`, `ema_26`, `sma_20`, `sma_50`, `bbl_20_2_0`, `bbm_20_2_0`, `bbu_20_2_0`.

## Przetwarzanie i Walidacja Danych
- **Import danych do bazy:**  
  Dane importowane do TimescaleDB w dedykowanych tabelach (`candles_5m`, `candles_30m`, `candles_4h`, `candles_1d`, `indicators_5m`, `indicators_30m`, `indicators_4h`, `indicators_1d`).
- **Wstępna walidacja:**  
  Sprawdzenie integralności i poprawności formatu danych.
