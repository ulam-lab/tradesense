import os
import pandas as pd
import pytest
from src.async_etl_pipeline import async_etl_pipeline

@pytest.mark.asyncio
async def test_async_etl_pipeline_e2e():
    """
    End-to-end test asynchronicznego ETL pipeline.
    Test sprawdza, czy pipeline:
      - Generuje plik wyjściowy (data/training_data.csv)
      - Plik nie jest pusty oraz zawiera wymagane kolumny
    """

    output_file = "data/training_data.csv"

    # Upewnij się, że plik nie istnieje przed testem (clean start)
    if os.path.exists(output_file):
        os.remove(output_file)

    # Uruchom asynchroniczny pipeline ETL
    await async_etl_pipeline()

    # Sprawdź, czy plik wyjściowy został utworzony
    assert os.path.exists(output_file), f"Output file {output_file} does not exist after running ETL pipeline."

    # Wczytaj dane z pliku CSV i wykonaj podstawową walidację
    df = pd.read_csv(output_file)
    assert not df.empty, "Output CSV is empty."
    
    # Spodziewane kolumny po transformacji (dane z indicators_5m)
    expected_columns = [
        "ts", "rsi_14", "ema_12", "ema_26",
        "sma_20", "sma_50", "macd", "macds", "macdh",
        "bbl_20_2_0", "bbm_20_2_0", "bbu_20_2_0"
    ]
    for col in expected_columns:
        assert col in df.columns, f"Column '{col}' not found in output CSV."

    # Opcjonalnie: usuń plik po teście, aby zachować czystość środowiska
    os.remove(output_file)
