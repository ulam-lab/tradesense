# TradeSense - Setup Instructions

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/tradesense.git
cd tradesense
```

### 2. Environment Configuration

**IMPORTANT:** This project requires a `.env` file with your credentials.

```bash
# Copy the example environment file
cp env.example .env
```

Edit `.env` and fill in your actual values:

```bash
# Required: Binance API credentials
BINANCE_API_KEY=your_actual_api_key_here
BINANCE_API_SECRET=your_actual_api_secret_here

# Required: Database password
DB_PASS=choose_a_secure_password

# Required: PostgreSQL password (use the same as DB_PASS)
POSTGRES_PASSWORD=same_as_db_pass

# Required: Grafana admin password
GRAFANA_ADMIN_PASSWORD=choose_a_secure_password

# Optional: Override defaults if needed
# DB_HOST=localhost
# DB_PORT=55432
# DB_NAME=trading_data
# DB_USER=admin
```

### 3. Install Dependencies

```bash
# Create virtual environment
python -m venv agent-env

# Activate virtual environment
# On Windows:
agent-env\Scripts\activate
# On Linux/Mac:
source agent-env/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Start Services with Docker

```bash
# Start TimescaleDB, Prometheus, and Grafana
docker-compose up -d

# Verify services are running
docker-compose ps
```

### 5. Initialize Database

```bash
# Run database setup script
python download_prepare_data/setup_db.py
```

### 6. Access Services

- **API Documentation**: http://localhost:8000/docs (when running the API)
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3300
  - Username: admin
  - Password: (the value you set in GRAFANA_ADMIN_PASSWORD)

## Project Structure

```
tradesense/
├── __docs__/              # Documentation
├── __tests__/             # Test files
├── data/                  # Training and test data
├── download_prepare_data/ # Data ETL scripts
├── models/                # Trained ML models
├── monitoring/            # Prometheus & Grafana configs
├── scripts/               # Utility scripts
├── src/                   # Main application source
│   ├── api/              # FastAPI application
│   ├── algorithms/       # Trading algorithms
│   ├── experiments/      # ML experiments
│   └── modules/          # Reusable modules
├── utils/                 # Utility functions
├── docker-compose.yml     # Docker services configuration
├── env.example           # Environment variables template
├── requirements.txt       # Python dependencies
└── README_SETUP.md       # This file
```

## Data Pipeline

1. **Download Data**: Use scripts in `download_prepare_data/` to fetch historical data from Binance
2. **Prepare Data**: Process and validate data
3. **Train Models**: Use scripts in `scripts/` or `src/` to train ML models
4. **Run Backtests**: Test strategies against historical data
5. **Deploy**: Run the trading system

## Security Notes

⚠️ **NEVER commit your `.env` file to Git!**

The `.env` file contains sensitive credentials and is already listed in `.gitignore`.

### Binance API Security

- Use API keys with **minimal required permissions**
- For data collection, you only need **read** permissions
- Enable **IP whitelist** on your Binance API key
- Regularly rotate your API keys
- Monitor API key usage in Binance dashboard

## Troubleshooting

### Database Connection Issues

```bash
# Check if TimescaleDB is running
docker-compose ps timescaledb

# View logs
docker-compose logs timescaledb

# Restart services
docker-compose restart
```

### Missing Environment Variables

If you see errors about missing environment variables:
1. Verify `.env` file exists
2. Check all required variables are set
3. Restart your terminal/IDE after creating `.env`
4. Ensure you activated the virtual environment

### Import Errors

```bash
# Make sure you're in the project root
cd /path/to/tradesense

# Verify virtual environment is activated
which python  # Should point to agent-env/bin/python

# Reinstall dependencies
pip install -r requirements.txt
```

## Development Workflow

1. **Make Changes**: Edit code in your branch
2. **Test Locally**: Run tests with `pytest`
3. **Run Linters**: Ensure code quality
4. **Commit**: Commit your changes (secrets are blocked by .gitignore)
5. **Push**: Push to your branch
6. **Pull Request**: Create PR for review

## Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest __tests__/test_api.py

# Run with coverage
pytest --cov=src __tests__/
```

## Additional Documentation

- See `__docs__/` folder for detailed documentation
- `01_project_overview.md` - Project overview
- `06_database_configuration.md` - Database setup details
- `15_deployment.md` - Production deployment guide

## Support

For issues or questions:
1. Check existing documentation in `__docs__/`
2. Review `SECURITY_CHECKLIST.md` for security-related issues
3. Create an issue in the GitHub repository

## License

[Add your license information here]

## Contributors

[Add contributors information here]

