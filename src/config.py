# src/config.py
# Globalna konfiguracja projektu

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database configuration from environment variables
DB_USER = os.getenv("DB_USER", "admin")
DB_PASS = os.getenv("DB_PASS")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "55432")
DB_NAME = os.getenv("DB_NAME", "trading_data")

# URI bazy danych używane przez asynchroniczny silnik (asyncpg)
DATABASE_URI_ASYNC = f"postgresql+asyncpg://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Domyślna długość cache (w sekundach) – ustawienie, które może być wykorzystane przy dalszych optymalizacjach
DEFAULT_CACHE_DURATION = 300
