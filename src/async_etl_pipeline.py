import asyncio
import os
import pandas as pd
from typing import List
from src.async_import_data import async_import_candles, async_import_indicators
from src.logger import get_logger

logger = get_logger(__name__)

def validate_data(df: pd.DataFrame, required_columns: List[str]) -> pd.Series:
    """
    Sprawdza, czy DataFrame zawiera wszystkie wymagane kolumny.
    """
    missing: List[str] = [col for col in required_columns if col not in df.columns]
    if missing:
        logger.error("Brakujące kolumny w danych: %s", missing)
        raise ValueError(f"Missing columns: {missing}")
    logger.info("Walidacja danych przebiegła pomyślnie")
    return df.isnull().sum()

def transform_data(candles_df: pd.DataFrame, indicators_df: pd.DataFrame) -> pd.DataFrame:
    """
    Transformuje dane – zwraca dane wskaźnikowe (indicators_5m) jako dane wejściowe do modelu ML.
    """
    logger.info("Transformacja danych zakończona")
    return indicators_df

async def load_data(df: pd.DataFrame, output_path: str = "data/training_data.csv") -> None:
    """
    Asynchronicznie zapisuje dane do pliku CSV przy użyciu asyncio.to_thread.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    try:
        await asyncio.to_thread(df.to_csv, output_path, index=False)
        logger.info("Dane zapisane do %s", output_path)
    except Exception as e:
        logger.error("Błąd przy zapisie do pliku %s: %s", output_path, e)
        raise

async def async_etl_pipeline() -> None:
    """
    Asynchroniczny ETL pipeline:
      1. Extract: asynchroniczne pobranie danych z tabeli candles_5m i indicators_5m.
      2. Validate: walidacja danych.
      3. Transform: wybór danych wskaźnikowych dla modelu ML.
      4. Load: asynchroniczny zapis danych do pliku CSV.
    """
    try:
        logger.info("Starting asynchronous ETL process...")
        
        # Extract
        candles_df: pd.DataFrame = await async_import_candles()
        indicators_df: pd.DataFrame = await async_import_indicators()
        
        # Validate
        required_candles: List[str] = [
            "ts", "open", "high", "low", "close", "volume",
            "closetime", "quoteassetvolume", "numberoftrades",
            "takerbuyvolume", "takerbuyquotevolume"
        ]
        required_indicators: List[str] = [
            "ts", "rsi_14", "ema_12", "ema_26", "sma_20",
            "sma_50", "macd", "macds", "macdh",
            "bbl_20_2_0", "bbm_20_2_0", "bbu_20_2_0"
        ]
        logger.info("Validating candles_5m data...")
        validate_data(candles_df, required_candles)
        logger.info("Validating indicators_5m data...")
        validate_data(indicators_df, required_indicators)
        
        # Transform
        training_data: pd.DataFrame = transform_data(candles_df, indicators_df)
        
        # Load
        await load_data(training_data)
        
        logger.info("Asynchronous ETL process completed successfully.")
    except Exception as e:
        logger.error("ETL pipeline failed: %s", e)
        raise

if __name__ == "__main__":
    asyncio.run(async_etl_pipeline())
