# C:\Projects\tradesense\scripts\prepare_test_data.py

import os
import asyncio
import pandas as pd
import argparse
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from typing import Tuple
from src.async_import_data import async_import_candles, async_import_indicators

async def prepare_backtest_data(
    train_start_date: str,
    train_end_date: str,
    test_end_date: str,
    interval: str = "5m",
    db_start_date: str = "2020-04-06 00:00:00"
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Łączy dane z bazy (wskaźników i świecowych) oraz generuje dodatkowe cechy (lagi, rolling mean)
    przy użyciu asynchronicznych funkcji importujących dane. Dane są pobierane od db_start_date,
    aby zapewnić wystarczający kontekst historyczny do generacji lagów.
    
    Następnie zbiór danych jest przycinany do obserwacji od train_start_date i dzielony na:
      - zbiór treningowy: dane od train_start_date do train_end_date,
      - zbiór testowy: dane od train_end_date do test_end_date.
    
    W zbiorze testowym dodatkowo zachowujemy oryginalne wartości:
      - 'close_raw' (z kolumny 'close' z danych świecowych),
      - 'rsi_raw' (z kolumny 'rsi_14' z danych wskaźnikowych).
    
    Returns:
        Tuple[pd.DataFrame, pd.DataFrame]: (train_df, test_df) – przygotowane zbiory danych.
    """
    # Pobierz dane asynchronicznie z bazy
    df_indicators = await async_import_indicators(interval=interval, start_date=db_start_date)
    df_candles = await async_import_candles(interval=interval, start_date=db_start_date)
    
    # Diagnostyka: wypisz kolumny
    print("df_indicators.columns.tolist():", df_indicators.columns.tolist())
    print("df_candles.columns.tolist():", df_candles.columns.tolist())

    # Wybieramy tylko kolumny świecowe
    df_candles = df_candles[["ts", "open", "high", "low", "close", "volume"]]
    
    # Używamy wariantu 1, który nie zmienia indeksu
    train_df, test_df = preprocess_variant2(
        df_candles,
        df_indicators,
        train_start_date,
        train_end_date,
        test_end_date
    )
    
    # Wyświetl podgląd zbiorów
    print("Train data preview:")
    print(train_df.head(2))
    print(train_df.tail(2))
    
    print("\nTest data preview:")
    print(test_df.head(2))
    print(test_df.tail(2))
    
    return train_df, test_df

def preprocess_variant1(
        df_candles: pd.DataFrame,
        df_indicators: pd.DataFrame,
        train_start_date: str,
        train_end_date: str,
        test_end_date: str ) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Wariant 1:
      - Łączy dane świec i wskaźników po kolumnie 'ts'.
      - Zachowuje kolumny 'close', 'rsi_14', 'macd', 'macds', 'macdh' i dodaje krótkie lagi oraz rolling mean.
      - Nie zmienia indeksu, dzięki czemu kolumna 'ts' pozostaje dostępna do filtrowania.
      - Podział danych na zbiór treningowy i testowy według dat.
      - Normalizacja cech metodą StandardScaler.
    """
    # Scalanie danych na podstawie 'ts'
    df = pd.merge(df_candles, df_indicators, on='ts', how='inner').sort_values('ts')
    # Nie ustawiamy 'ts' jako indeks, aby móc filtrować po niej
    # Wybieramy kolumny, które nas interesują:
    features = ['close', 'rsi_14', 'macd', 'macds', 'macdh']
    df = df[features].copy()
    
    # Dodajemy lagi dla 'close' oraz 'rsi_14'
    for lag in range(1, 4):
        df[f'close_lag{lag}'] = df['close'].shift(lag)
        df[f'rsi_14_lag{lag}'] = df['rsi_14'].shift(lag)
    # Obliczamy 6-okresową średnią ruchomą dla 'close'
    df['close_ma_6'] = df['close'].rolling(window=6).mean()
    # Usuwamy NaN wygenerowane przez funkcje shift/rolling
    df.dropna(inplace=True)
    
    # Przywracamy kolumnę 'ts' z oryginalnych danych świecowych
    # Ponieważ scalanie mogło usunąć niektóre kolumny, wczytujemy ponownie z df_candles
    df_reset = df.merge(df_candles[['ts']], left_index=True, right_index=True, how='left')
    
    # Podział na zbiory treningowy i testowy według dat (używamy kolumny 'ts')
    train_df = df_reset[
        (df_reset["ts"] >= pd.to_datetime(train_start_date)) & 
        (df_reset["ts"] <= pd.to_datetime(train_end_date))
    ].copy()
    test_df = df_reset[
        (df_reset["ts"] > pd.to_datetime(train_end_date)) & 
        (df_reset["ts"] <= pd.to_datetime(test_end_date))
    ].copy()
    
    # Normalizacja – wyłączamy kolumny 'ts'
    exclude_normalize = {"ts"}
    normalize_cols = [col for col in df_reset.columns if col not in exclude_normalize and pd.api.types.is_numeric_dtype(df_reset[col])]
    
    scaler = StandardScaler()
    if normalize_cols:
        train_df.loc[:, normalize_cols] = scaler.fit_transform(train_df[normalize_cols])
        test_df.loc[:, normalize_cols] = scaler.transform(test_df[normalize_cols])
    else:
        print("Ostrzeżenie: Brak kolumn numerycznych do normalizacji.")
    
    return train_df, test_df

def preprocess_variant2(
        df_candles: pd.DataFrame,
        df_indicators: pd.DataFrame,
        train_start_date: str,
        train_end_date: str,
        test_end_date: str ) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Wariant 2:
      - Łączy dane świec i wskaźników po kolumnie 'ts'.
      - Zachowuje kolumny 'close', 'rsi_14', 'macd', 'macds', 'macdh' i dodaje bardziej rozbudowane cechy:
        - Dłuższe lagi (do 10 okresów),
        - Rolling mean, rolling std, rolling max, rolling min,
        - Zmiany procentowe (rate of change).
      - Nie zmienia indeksu, dzięki czemu kolumna 'ts' pozostaje dostępna do filtrowania.
      - Podział danych na zbiór treningowy i testowy według dat.
      - Normalizacja cech metodą StandardScaler.
    """
    # Scalanie danych na podstawie 'ts'
    df = pd.merge(df_candles, df_indicators, on='ts', how='inner').sort_values('ts')
    
    # Wybieramy kolumny, które nas interesują:
    features = ['close', 'rsi_14', 'macd', 'macds', 'macdh']
    df = df[features].copy()
    
    # Dodajemy lagi dla 'close' oraz 'rsi_14' (do 10 okresów)
    for lag in range(1, 11):
        df[f'close_lag{lag}'] = df['close'].shift(lag)
        df[f'rsi_14_lag{lag}'] = df['rsi_14'].shift(lag)
        df[f'macd_lag{lag}'] = df['macd'].shift(lag)
        df[f'macds_lag{lag}'] = df['macds'].shift(lag)
        df[f'macdh_lag{lag}'] = df['macdh'].shift(lag)

    # Obliczamy rolling statistics dla 'close'
    rolling_windows = [6, 12, 24]
    for window in rolling_windows:
        df[f'close_ma_{window}'] = df['close'].rolling(window=window).mean()
        df[f'close_std_{window}'] = df['close'].rolling(window=window).std()
        df[f'close_max_{window}'] = df['close'].rolling(window=window).max()
        df[f'close_min_{window}'] = df['close'].rolling(window=window).min()
    
    # Dodajemy zmiany procentowe (rate of change)
    df['close_roc'] = df['close'].pct_change()
    df['rsi_14_roc'] = df['rsi_14'].pct_change()
    
    # Usuwamy NaN wygenerowane przez funkcje shift/rolling
    df.dropna(inplace=True)
    
    # Przywracamy kolumnę 'ts' z oryginalnych danych świecowych
    df_reset = df.merge(df_candles[['ts']], left_index=True, right_index=True, how='left')
    
    # Podział na zbiory treningowy i testowy według dat (używamy kolumny 'ts')
    train_df = df_reset[
        (df_reset["ts"] >= pd.to_datetime(train_start_date)) & 
        (df_reset["ts"] <= pd.to_datetime(train_end_date))
    ].copy()
    test_df = df_reset[
        (df_reset["ts"] > pd.to_datetime(train_end_date)) & 
        (df_reset["ts"] <= pd.to_datetime(test_end_date))
    ].copy()
    
    # Normalizacja – wyłączamy kolumny 'ts'
    exclude_normalize = {"ts"}
    normalize_cols = [col for col in df_reset.columns if col not in exclude_normalize and pd.api.types.is_numeric_dtype(df_reset[col])]
    
    scaler = StandardScaler()
    if normalize_cols:
        train_df.loc[:, normalize_cols] = scaler.fit_transform(train_df[normalize_cols])
        test_df.loc[:, normalize_cols] = scaler.transform(test_df[normalize_cols])
    else:
        print("Ostrzeżenie: Brak kolumn numerycznych do normalizacji.")
    
    return train_df, test_df

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare backtest data from DB")
    parser.add_argument("--train", type=str, default="train_data_normalized_v2", help="Output file name for training data (without extension)")
    parser.add_argument("--test", type=str, default="test_data_backtest_v2", help="Output file name for test data (without extension)")
    args = parser.parse_args()
    
    os.makedirs("data", exist_ok=True)
    
    train_df, test_df = asyncio.run(prepare_backtest_data(
        train_start_date="2024-05-01",
        train_end_date="2025-02-01",
        test_end_date="2025-03-31",
        interval="5m",
        db_start_date="2020-04-06 00:00:00"
    ))
    
    train_df.to_csv(f"data/{args.train}.csv", index=False)
    test_df.to_csv(f"data/{args.test}.csv", index=False)
    print("Backtest data prepared and saved to:")
    print(f" - data/{args.train}.csv")
    print(f" - data/{args.test}.csv")
