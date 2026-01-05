# System Diagrams

## Use Case Diagram
```mermaid
flowchart TD
    A[User] --> B[REST API]
    B --> C[Asynchronous Strategy Module]
    C --> D[Asynchronous ETL Pipeline]
    D --> E[TimescaleDB]
    B --> F[Metrics Endpoint (/metrics)]
    F --> G[Prometheus]
    G --> H[Grafana]
```

## UML Class Diagram
```mermaid
classDiagram
    class Config {
      +DATABASE_URI_ASYNC: str
      +DEFAULT_CACHE_DURATION: int
    }
    class Database {
      +get_async_engine() : AsyncEngine
    }
    class AsyncImportData {
      +async_import_candles(interval: str, start_date: str) : DataFrame
      +async_import_indicators(interval: str, start_date: str) : DataFrame
    }
    class AsyncStrategyLong {
      +async_strategy_long() : str
    }
    class GeneticAlgorithm {
      +run() : tuple
    }
    
    Config <|-- Database
    Database <.. AsyncImportData : uses
    AsyncImportData ..> AsyncStrategyLong : data for signal
    GeneticAlgorithm ..> AsyncStrategyLong : optimization (optional)
```

## Sequence Diagram
```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant AS as AsyncStrategyLong
    participant ETL as AsyncETLPipeline
    participant DB as TimescaleDB
    participant M as Metrics (/metrics)

    U->>API: GET /signal
    API->>AS: await async_strategy_long()
    AS->>ETL: await async_import_indicators()
    ETL->>DB: SELECT * FROM indicators_5m WHERE ts >= '2020-04-06...'
    DB-->>ETL: DataFrame
    AS->>ETL: await async_import_candles()
    DB-->>ETL: DataFrame
    AS-->>API: Return signal ("BUY"/"HOLD")
    API-->>U: JSON { trading_signal: "BUY" }
    API->>M: /metrics endpoint call
    M->>Prometheus: Data collection
```

---

Niniejsze diagramy ilustrują:
- Główny przepływ między użytkownikiem, API, modułem strategii i bazą danych.
- Spójność architektury, gdzie globalna konfiguracja, centralny silnik oraz moduły asynchroniczne współpracują.
- Przepływ danych w czasie rzeczywistym oraz integrację z systemem monitorowania.