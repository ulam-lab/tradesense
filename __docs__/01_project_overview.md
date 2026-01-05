# Przegląd Projektu

## Cel projektu
Celem projektu jest stworzenie inteligentnego agenta giełdowego operującego na rynku kryptowalut, wykorzystującego strategię **long** dla symbolu `XRPUSDT` z głównym interwałem `5m`. Projekt obejmuje analizę danych historycznych oraz zastosowanie algorytmów ML (Genetic Algorithms, z opcją rozszerzenia o CMA-ES) w celu optymalizacji decyzji tradingowych.

## Zakres projektu
- **Import i walidacja danych:**  
  Import historycznych danych od `2020-04-06 00:00:00` do `2025-03-31 23:59:59`, wraz z obliczonymi wskaźnikami technicznymi (RSI, MACD, EMA, SMA, Bollinger Bands).
- **Implementacja strategii:**  
  Budowa modułu strategii long operującej na głównym interwale `5m`.
- **Modelowanie ML:**  
  Wdrożenie algorytmów Genetic Algorithms do optymalizacji strategii oraz eksperymenty z CMA-ES.
- **Monitorowanie i wdrożenie:**  
  Monitorowanie eksperymentów przy użyciu MLflow i TensorBoard, a także systemu za pomocą Prometheus + Grafana.
- **Architektura mikroserwisowa:**  
  Integracja komponentów systemu za pomocą REST/gRPC w środowisku Docker.

## Technologie
- **Baza Danych:** TimescaleDB (PostgreSQL) z konfiguracją Docker
- **Framework ML:** PyTorch 2.1.2
- **Monitorowanie:** MLflow, TensorBoard, Prometheus, Grafana
- **Konteneryzacja:** Docker, Docker Compose
- **Dokumentacja:** Markdown (folder __docs__)
