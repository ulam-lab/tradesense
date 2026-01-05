import sys
import asyncio

# Na Windowsie przełączamy event loop na WindowsSelectorEventLoopPolicy,
# aby uniknąć problemów związanych z ProactorEventLoop.
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import datetime
import pandas as pd
from sqlalchemy import text
from src.database import get_async_engine  # Korzystamy z centralnego silnika
from src.logger import get_logger       # Import loggera

logger = get_logger(__name__)

async def async_import_candles(interval: str = "5m", start_date: str = "2020-04-06 00:00:00") -> pd.DataFrame:
    """
    Asynchronicznie pobiera dane z tabeli candles_{interval} od podanej daty.
    Konwertuje parametr start_date z napisu na obiekt datetime.
    """
    try:
        table_name = f"candles_{interval}"
        start_dt = datetime.datetime.strptime(start_date, "%Y-%m-%d %H:%M:%S")
        query = text(f"SELECT * FROM {table_name} WHERE ts >= :start_date")
        
        engine = get_async_engine()
        async with engine.begin() as conn:
            result = await conn.execute(query, {"start_date": start_dt})
            rows = result.fetchall()
            columns = result.keys()
        logger.info(f"Pobrano {len(rows)} rekordów z {table_name}")
        return pd.DataFrame(rows, columns=columns)
    except Exception as e:
        logger.error("Błąd podczas pobierania danych z candles: %s", e)
        raise

async def async_import_indicators(interval: str = "5m", start_date: str = "2020-04-06 00:00:00") -> pd.DataFrame:
    """
    Asynchronicznie pobiera dane z tabeli indicators_{interval} od podanej daty.
    Konwertuje parametr start_date z napisu na obiekt datetime.
    """
    try:
        table_name = f"indicators_{interval}"
        start_dt = datetime.datetime.strptime(start_date, "%Y-%m-%d %H:%M:%S")
        query = text(f"SELECT * FROM {table_name} WHERE ts >= :start_date")
        
        engine = get_async_engine()
        async with engine.connect() as conn:
            result = await conn.execute(query, {"start_date": start_dt})
            rows = result.fetchall()
            columns = result.keys()
        logger.info(f"Pobrano {len(rows)} rekordów z {table_name}")
        return pd.DataFrame(rows, columns=columns)
    except Exception as e:
        logger.error("Błąd podczas pobierania danych z indicators: %s", e)
        raise

async def main():
    logger.info("Starting asynchronous data import...")
    candles_df = await async_import_candles()
    indicators_df = await async_import_indicators()
    logger.info(f"Imported {len(candles_df)} records from candles_5m")
    logger.info(f"Imported {len(indicators_df)} records from indicators_5m")

if __name__ == "__main__":
    asyncio.run(main())
