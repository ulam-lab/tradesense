import pytest
import pandas as pd
from src.async_import_data import async_import_candles, async_import_indicators

@pytest.mark.asyncio
async def test_async_import_candles_returns_dataframe():
    df = await async_import_candles()
    assert isinstance(df, pd.DataFrame), "Oczekiwano, że wynik będzie DataFrame"
    assert not df.empty, "DataFrame z candles_5m jest pusty"
    assert "ts" in df.columns, "Kolumna 'ts' nie została znaleziona w candles_5m"

@pytest.mark.asyncio
async def test_async_import_indicators_returns_dataframe():
    df = await async_import_indicators()
    assert isinstance(df, pd.DataFrame), "Oczekiwano, że wynik będzie DataFrame"
    assert not df.empty, "DataFrame z indicators_5m jest pusty"
    assert "ts" in df.columns, "Kolumna 'ts' nie została znaleziona w indicators_5m"
