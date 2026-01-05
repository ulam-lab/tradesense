# TradeSense Trading System - Context

## System Overview
Automated trading system combining:
- Reinforcement learning for short-term strategies
- Genetic algorithms for parameter optimization
- Binance market data integration

## External Entities

### Users
| Role | Description | Interaction |
|------|-------------|-------------|
| Quant Researcher | Develops strategies | Jupyter/API |
| Trader | Monitors execution | Web Dashboard |

### External Systems
| System | Purpose | Integration |
|--------|---------|------------|
| Binance API | Market data/execution | REST/WebSocket |
| PostgreSQL | Tick data storage | SQL |
| MLflow | Experiment tracking | HTTP |

## Key Interactions
```mermaid
graph TD
    TradeSense[TradeSense Trading System] -->|Binance API| Exchange
    TradeSense -->|PostgreSQL| Database
    Trader -->|Web UI| TradeSense
    TradeSense -->|MLflow| ExperimentTracker
```

## Decision Log
| Date | Decision | Rationale |
|------|----------|-----------|
| 2023-01-15 | Use Binance API | Liquidity & reliability |
