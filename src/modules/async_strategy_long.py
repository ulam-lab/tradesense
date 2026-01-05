import asyncio
import pandas as pd
from src.async_import_data import async_import_candles, async_import_indicators

async def async_get_ml_signal(indicators_df: pd.DataFrame) -> str:
    """
    Asynchroniczna funkcja symulująca wywołanie modelu ML trenowanego na indicators_5m.
    Przykładowa logika: jeżeli średni RSI < 50, zwraca "BUY", w przeciwnym razie "HOLD".
    """
    # Można tu dodać dowolne, bardziej złożone operacje asynchroniczne
    avg_rsi = indicators_df['rsi_14'].mean()
    return "BUY" if avg_rsi < 50 else "HOLD"

async def async_verify_signal_with_candles(candles_df: pd.DataFrame, signal: str) -> str:
    """
    Asynchronicznie weryfikuje sygnał na podstawie danych świecowych.
    Przykładowa logika: sprawdza, czy ostatnia cena przekracza średnią z ostatnich 5 świec.
    """
    if signal != "BUY":
        return "HOLD"
    # Upewnij się, że mamy wystarczająco dużo danych
    if candles_df.shape[0] < 5:
        return "HOLD"
    recent_close = candles_df['close'].iloc[-1]
    recent_avg = candles_df['close'].tail(5).mean()
    return "BUY" if recent_close > recent_avg else "HOLD"

async def async_strategy_long() -> str:
    """
    Asynchronicznie generuje sygnał tradingowy, pobierając dane asynchronicznie z
    bazy dla tabel indicators_5m oraz candles_5m, a następnie łącząc wyniki modelu ML
    z aktualnymi danymi świecowymi.
    """
    # Asynchronicznie pobierz dane
    indicators_df = await async_import_indicators()
    candles_df = await async_import_candles()
    
    # Generuj wstępny sygnał przy użyciu danych wskaźnikowych
    ml_signal = await async_get_ml_signal(indicators_df)
    
    # Weryfikacja sygnału przy użyciu danych świecowych
    final_signal = await async_verify_signal_with_candles(candles_df, ml_signal)
    
    print("Asynchroniczny sygnał z modelu:", ml_signal)
    print("Asynchroniczny ostateczny sygnał:", final_signal)
    
    return final_signal

# Przykładowe wywołanie dla testów lub lokalnego uruchomienia
if __name__ == "__main__":
    result = asyncio.run(async_strategy_long())
    print("Finalny asynchroniczny sygnał:", result)
