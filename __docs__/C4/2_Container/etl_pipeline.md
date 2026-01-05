# ETL Pipeline Container

## Characteristics
- **Type**: Data Processing Service
- **Tech**: Python + AsyncIO + Pandas
- **Deployment**: Kubernetes CronJob

## Responsibilities
1. Extract: Binance API → Raw DB
2. Validate: Data quality checks
3. Transform: Feature engineering
4. Load: Training datasets

## Interactions
```mermaid
graph LR
    ETL -->|SQL| DB[(PostgreSQL)]
    ETL -->|HTTP| BinanceAPI
    ETL -->|CSV| TrainingData
```

## Tech Justification
| Technology | Reason | Alternatives |
|------------|--------|-------------|
| AsyncIO | High I/O parallelism | Celery |
| Pandas | Tabular data ops | Polars |
