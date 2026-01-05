# C:\Projects\tradesense\scripts\backtest.py

import pandas as pd
import joblib
from sklearn.metrics import accuracy_score
import argparse

def backtest_model(model_path: str, test_data_path: str) -> None:
    """
    Ładuje wytrenowany model i dane testowe, a następnie przeprowadza backtesting.
    
    1. Oblicza dokładność modelu (accuracy).
    2. Jeśli dostępna jest kolumna 'close', symuluje zwrot strategii na podstawie
       generowanych sygnałów.
    
    Args:
        model_path (str): Ścieżka do wytrenowanego modelu (pickle).
        test_data_path (str): Ścieżka do pliku CSV z danymi testowymi.
    """
    # Ładowanie modelu
    model = joblib.load(model_path)
    
    # Wczytanie danych testowych
    df = pd.read_csv(test_data_path, parse_dates=['ts'])
    
    # Sprawdź, czy dane zawierają kolumnę docelową 'signal'
    if 'signal' not in df.columns:
        print("Kolumna 'signal' nie została znaleziona w danych testowych. Upewnij się, że dane zawierają wartość docelową.")
        return
    
    # Przyjmujemy, że cechy to wszystkie kolumny oprócz 'ts' oraz 'signal'
    feature_columns = [col for col in df.columns if col not in ['ts', 'signal', 'close', 'rsi_raw']]
    X_test = df[feature_columns]
    y_test = df['signal']
    
    # Predykcja oraz obliczenie dokładności
    predictions = model.predict(X_test)
    acc = accuracy_score(y_test, predictions)
    print("Dokładność modelu na zbiorze testowym:", acc)
    
    # Prostą symulację backtestingu wykonamy, o ile dostępna jest kolumna 'close'
    if 'close' in df.columns:
        # Interpretujemy predykcje (1 = BUY, 0 = HOLD) jako pozycję, przesuniętą o jeden okres
        df['position'] = predictions
        df['return'] = df['close'].pct_change()
        # Strategia: wykorzystywanie sygnału z poprzedniego okresu
        df['strategy_return'] = df['position'].shift(1) * df['return']
        total_return = (1 + df['strategy_return'].fillna(0)).prod() - 1
        print("Total strategy return:", total_return)
    else:
        print("Brak kolumny 'close' w danych testowych. Nie można przeprowadzić symulacji zwrotu.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backtest trained trading model.")
    parser.add_argument("--model", type=str, default="models/trading_model.pkl", help="Ścieżka do wytrenowanego modelu (pickle).")
    parser.add_argument("--test_data", type=str, default="data/test_data_normalized.csv", help="Ścieżka do pliku CSV z danymi testowymi.")
    args = parser.parse_args()
    
    backtest_model(args.model, args.test_data)
