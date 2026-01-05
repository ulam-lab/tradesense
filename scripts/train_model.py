# C:\Projects\tradesense\scripts\train_model.py

import os
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
import joblib

def train_model(filepath: str) -> None:
    # Wczytaj dane z pliku CSV
    df = pd.read_csv(filepath, parse_dates=["ts"])
    
    # Przykładowa etykieta: sygnał BUY, gdy RSI < 40, w przeciwnym razie HOLD
    df['signal'] = df['rsi_14'].apply(lambda x: 1 if x < 40 else 0)
    
    # Wybierz cechy (pomijamy kolumny 'ts' oraz 'signal')
    features = [col for col in df.columns if col not in ['ts', 'signal']]
    X = df[features]
    y = df['signal']
    
    # Podział danych bez mieszania (ważna kolejność czasowa)
    X_train, X_test, y_train, y_test = train_test_split(X, y, shuffle=False, test_size=0.2)
    
    # Inicjalizacja i trenowanie klasyfikatora RandomForest
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    predictions = clf.predict(X_test)
    acc = accuracy_score(y_test, predictions)
    print("Dokładność modelu:", acc)
    
    # Upewnij się, że katalog "models" istnieje
    os.makedirs("models", exist_ok=True)
    
    # Zapis modelu
    joblib.dump(clf, "models/trading_model.pkl")
    print("Model zapisany w 'models/trading_model.pkl'.")

if __name__ == "__main__":
    train_model("data/train_data_normalized.csv")
