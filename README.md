# TradeSense - AI-Powered Cryptocurrency Trading System

> **⚠️ Project Status: Experimental / Research Phase**
> 
> This is a **research and development project** focused on machine learning and algorithmic trading.
> See [Current Status](#-current-status) section for details.

[![Python](https://img.shields.io/badge/python-3.9+-blue)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.1.2-red)](https://pytorch.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

An advanced cryptocurrency trading system combining reinforcement learning, genetic algorithms, and technical analysis with real-time monitoring and time-series optimization.

**Primary Trading Pair:** XRPUSDT (Long strategy) | **Main Timeframe:** 5m

---

## 🎯 Current Status

### ✅ **Implemented & Working**

- ✅ **Binance API Integration** - Historical data fetching and processing
- ✅ **Multi-timeframe Analysis** - 5m, 30m, 4h, 1d candle aggregation
- ✅ **Technical Indicators** - 50+ indicators via pandas_ta (RSI, MACD, EMA, SMA, Bollinger Bands)
- ✅ **TimescaleDB Integration** - Optimized time-series database with Docker
- ✅ **ETL Pipeline** - Async data processing and validation
- ✅ **FastAPI REST API** - Async endpoints with OpenAPI documentation
- ✅ **Monitoring Stack** - Prometheus metrics + Grafana dashboards
- ✅ **DQN Agent** - Deep Q-Network for reinforcement learning
- ✅ **Knowledge Distillation** - Student-teacher model architecture
- ✅ **Genetic Algorithms** - Strategy parameter optimization
- ✅ **Test Suite** - Comprehensive testing framework

### 🚧 **In Development**

- 🚧 **Live Trading** - Paper trading and backtesting infrastructure
- 🚧 **Strategy Refinement** - Continuous optimization and validation
- 🚧 **Risk Management** - Advanced position sizing and stop-loss mechanisms
- 🚧 **Model Deployment** - Production-ready model serving

### 📋 **Planned Features**

- 📋 Multi-symbol support (expanding beyond XRPUSDT)
- 📋 Short strategies (currently long-only)
- 📋 Portfolio management algorithms
- 📋 Sentiment analysis integration
- 📋 Advanced deep learning models (Transformers, LSTM)
- 📋 Real-time alert system

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Docker & Docker Compose
- Git
- 8GB+ RAM (for ML training)
- PostgreSQL compatible environment

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/ulam-lab/tradesense.git
cd tradesense
```

2. **Configure environment variables**

```bash
# Copy the sample environment file
cp env.example .env

# Edit .env with your credentials
# REQUIRED: BINANCE_API_KEY, BINANCE_API_SECRET, DB_PASS
# Use testnet keys for safe development: https://testnet.binance.vision/
```

3. **Create and activate virtual environment**

```bash
# Create virtual environment
python -m venv agent-env

# Activate (Windows)
agent-env\Scripts\activate

# Activate (Linux/Mac)
source agent-env/bin/activate
```

4. **Install dependencies**

```bash
pip install -r requirements.txt
```

5. **Start services with Docker**

```bash
# Start TimescaleDB, Prometheus, and Grafana
docker-compose up -d

# Verify services are running
docker-compose ps
```

6. **Initialize database**

```bash
python download_prepare_data/setup_db.py
```

7. **Verify setup**

```bash
# Run tests
pytest

# Test database connection
python utils/test_db_connection.py
```

📖 **Detailed guide:** [README_SETUP.md](README_SETUP.md)

---

## 📁 Project Structure

```
tradesense/
├── src/                          # Main application code
│   ├── main.py                   # Entry point
│   ├── config.py                 # Configuration management
│   ├── database.py               # Database connections
│   ├── trading_env.py            # RL trading environment
│   ├── train_rl_agent.py         # DQN agent training
│   ├── train_student.py          # Knowledge distillation
│   ├── evaluate_rl_agent.py      # Model evaluation
│   ├── api/                      # FastAPI REST API
│   │   ├── app.py               # API application
│   │   └── endpoints.py         # API endpoints
│   ├── algorithms/               # Trading algorithms
│   │   ├── genetic_algo.py      # Genetic optimization
│   │   └── strategy_long.py     # Long trading strategy
│   ├── experiments/              # ML experiments
│   └── modules/                  # Reusable components
├── download_prepare_data/        # Data ETL pipeline
│   ├── setup_db.py              # Database initialization
│   ├── fetch_missing_futures_intervals.py  # Data fetching
│   ├── aggregate_5m_to_higher_timeframes.py  # Aggregation
│   ├── generate_indicators_xx.py  # Technical indicators
│   ├── validate_data.py         # Data validation
│   └── validate_gaps_and_volumes.py  # Quality checks
├── scripts/                      # Training & analysis
│   ├── train_model.py           # Genetic algorithm training
│   ├── backtest.py              # Backtesting engine
│   ├── normalize_data.py        # Data normalization
│   └── eda_analysis.py          # Exploratory analysis
├── __tests__/                    # Comprehensive test suite
├── __docs__/                     # Project documentation
│   ├── 01_project_overview.md   # Project overview
│   ├── 04_architecture.md       # System architecture
│   ├── 06_database_configuration.md  # Database setup
│   ├── 08_data_integration_etl.md    # ETL documentation
│   ├── 10_ml_experiments.md     # ML experiments guide
│   ├── 12_api_usage.md          # API documentation
│   └── 15_deployment.md         # Deployment guide
├── monitoring/                   # Monitoring configs
│   ├── prometheus.yml           # Prometheus config
│   └── grafana.ini              # Grafana config
├── docker-compose.yml            # Docker services
├── requirements.txt              # Python dependencies
├── env.example                   # Environment template
├── pytest.ini                    # Test configuration
└── README.md                     # This file
```

---

## 🔑 Key Features

### Trading & Strategy
- **Multi-timeframe Analysis** - 5m (primary), 30m, 4h, 1d candles
- **Technical Indicators** - 50+ indicators via pandas_ta
- **Long Strategy** - XRPUSDT focused with optimized parameters
- **Genetic Algorithms** - Automated strategy parameter optimization

### Machine Learning
- **Reinforcement Learning** - DQN (Deep Q-Network) agent with PyTorch 2.1.2
- **Knowledge Distillation** - Teacher-student architecture for model compression
- **Experiment Tracking** - MLflow integration for experiment management
- **TensorBoard** - Real-time training visualization

### Infrastructure
- **TimescaleDB** - Optimized PostgreSQL extension for time-series data
- **FastAPI** - Modern async REST API with automatic documentation
- **Async Processing** - Efficient ETL pipeline with asyncio
- **Docker Compose** - One-command service orchestration

### Monitoring & Observability
- **Prometheus** - Metrics collection and monitoring
- **Grafana** - Real-time dashboards and visualization
- **Comprehensive Logging** - Structured logging throughout

---

## 💻 Usage

### Access Services

Once running, access:
- **API Documentation**: http://localhost:8000/docs (interactive OpenAPI)
- **Prometheus**: http://localhost:9090 (metrics)
- **Grafana**: http://localhost:3300 (dashboards)
  - Username: `admin`
  - Password: (set in `.env`)

### Data Pipeline

```bash
# 1. Fetch historical data from Binance
python download_prepare_data/fetch_missing_futures_intervals.py

# 2. Aggregate to multiple timeframes
python download_prepare_data/aggregate_5m_to_higher_timeframes.py

# 3. Generate technical indicators
python download_prepare_data/generate_indicators_xx.py

# 4. Validate data quality
python download_prepare_data/validate_data.py
python download_prepare_data/validate_gaps_and_volumes.py
```

### Training Models

```bash
# Train DQN reinforcement learning agent
python src/train_rl_agent.py

# Train student model (knowledge distillation)
python src/train_student.py

# Run genetic algorithm optimization
python scripts/train_model.py

# Evaluate trained agent
python src/evaluate_rl_agent.py
```

### Running the API

```bash
# Development mode with auto-reload
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload

# Production mode
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --workers 4
```

### Programmatic Usage

```python
from src.trading_env import TradingEnvironment
from src.algorithms.strategy_long import StrategyLong

# Create trading environment
env = TradingEnvironment(
    symbol="XRPUSDT",
    timeframe="5m",
    initial_balance=10000
)

# Initialize strategy
strategy = StrategyLong(
    rsi_period=14,
    ema_fast=12,
    ema_slow=26
)

# Run strategy
signals = strategy.generate_signals(env.data)
```

---

## 🛠️ Development

### Code Quality Tools

```bash
# Run all tests
pytest

# Run specific test file
pytest __tests__/test_api.py

# Run with coverage
pytest --cov=src __tests__/

# Run async tests
pytest __tests__/test_async_etl_pipeline_e2e.py -v
```

### Data Exploration

```bash
# Exploratory data analysis
python scripts/eda_analysis.py

# Normalize data for training
python scripts/normalize_data.py

# Split train/test data
python scripts/split_data.py
```

### Performance Testing

```bash
# Run performance tests
python scripts/performance_test.py

# Test ETL pipeline performance
pytest __tests__/test_load_performance.py
```

---

## 🔧 Configuration

### Environment Variables

Copy `env.example` to `.env` and configure:

```bash
# Binance API (use testnet for development)
BINANCE_API_KEY=your_binance_api_key
BINANCE_API_SECRET=your_binance_api_secret

# Database Configuration
DB_HOST=localhost
DB_PORT=55432
DB_NAME=trading_data
DB_USER=admin
DB_PASS=your_secure_password
POSTGRES_PASSWORD=your_secure_password

# Grafana
GRAFANA_ADMIN_PASSWORD=your_grafana_password

# Trading Parameters
TRADING_SYMBOL=XRPUSDT
TIMEFRAME=5m
INITIAL_BALANCE=10000

# Logging
LOG_LEVEL=INFO
```

**Security Notes:**
- ✅ `.env` is automatically gitignored
- ✅ Use Binance testnet for development: https://testnet.binance.vision/
- ✅ Never commit real API keys
- ✅ Use read-only API permissions for data collection
- ✅ Enable IP whitelist on production API keys

---

## 📚 Documentation

Comprehensive documentation in the `__docs__/` directory:

- [📖 Project Overview](__docs__/01_project_overview.md) - System overview and goals
- [🏗️ Architecture](__docs__/04_architecture.md) - System design and patterns
- [🗄️ Database Configuration](__docs__/06_database_configuration.md) - TimescaleDB setup
- [🔄 Data Integration & ETL](__docs__/08_data_integration_etl.md) - Data pipeline
- [🤖 ML Experiments](__docs__/10_ml_experiments.md) - Machine learning guide
- [🚀 API Usage](__docs__/12_api_usage.md) - API reference
- [📦 Deployment](__docs__/15_deployment.md) - Production deployment

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test categories
pytest __tests__/test_api.py
pytest __tests__/test_async_etl_pipeline_e2e.py
pytest __tests__/test_genetic_algo.py
pytest __tests__/test_metrics.py

# Run with coverage report
pytest --cov=src --cov-report=term --cov-report=html
```

---

## ⚠️ Important Warnings

### Trading Risks

- **This is NOT financial advice** - Educational/research purposes only
- **Cryptocurrency trading is highly risky** - You can lose all your capital
- **No profitability guarantees** - Past performance ≠ future results
- **Test thoroughly** - Use testnet and paper trading before real funds
- **Start small** - Never risk more than you can afford to lose
- **Understand the code** - Don't trade with systems you don't understand

### Software Status

- **Research phase** - Not production-ready for live trading
- **Active development** - Features and APIs may change
- **Experimental ML models** - Require thorough validation
- **No warranties** - Use at your own risk

### What This Is NOT

- ❌ Not a get-rich-quick scheme
- ❌ Not production-ready trading software
- ❌ Not financial advice or recommendations
- ❌ Not guaranteed to be profitable
- ❌ Not suitable for inexperienced traders

### What This IS

- ✅ A research and learning project
- ✅ An exploration of ML in trading
- ✅ A foundation for algorithmic trading experiments
- ✅ A demonstration of modern Python architecture
- ✅ A comprehensive data pipeline for crypto analysis

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

Please ensure:
- ✅ All tests pass
- ✅ Code follows project style
- ✅ New features include tests
- ✅ Documentation is updated

---

## 🗺️ Roadmap

### Short-term

- [ ] Complete backtesting engine with historical validation
- [ ] Implement paper trading mode
- [ ] Add more technical indicators and strategies
- [ ] Improve risk management system
- [ ] Enhanced monitoring dashboards

### Medium-term

- [ ] Multi-symbol support (expand beyond XRPUSDT)
- [ ] Short trading strategies
- [ ] Advanced ML models (LSTM, Transformers)
- [ ] Sentiment analysis integration
- [ ] Real-time alert system

### Long-term

- [ ] Portfolio management algorithms
- [ ] Multi-exchange support
- [ ] Automated strategy discovery
- [ ] Web dashboard for monitoring
- [ ] Mobile app for alerts
- [ ] Cloud deployment infrastructure

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Binance** - Market data API
- **TimescaleDB** - Time-series database optimization
- **PyTorch** - Deep learning framework
- **FastAPI** - Modern API framework
- **Stable-Baselines3** - RL algorithms
- **pandas_ta** - Technical analysis indicators
- **MLflow** - Experiment tracking
- **Prometheus & Grafana** - Monitoring stack

---

## 📧 Contact

- **GitHub**: [@ulam-lab](https://github.com/ulam-lab)
- **Issues**: [Report bugs or request features](https://github.com/ulam-lab/tradesense/issues)

---

**TradeSense** - AI-Powered Cryptocurrency Trading Research Platform 📈

*Built with modern Python, reinforcement learning, and honest documentation* ⚡

**Remember:** This is a research project. Trade responsibly, test thoroughly, and never risk more than you can afford to lose. Cryptocurrency trading is extremely risky and this software comes with absolutely no guarantees. 🎯

