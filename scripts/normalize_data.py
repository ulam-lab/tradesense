# scripts\normalize_data.py

import pandas as pd
from sklearn.preprocessing import StandardScaler

def normalize_data(input_csv: str, output_csv: str) -> None:
    """
    Wczytuje dane z pliku input_csv, normalizuje cechy (wszystkie kolumny poza 'ts')
    przy użyciu StandardScaler, a następnie zapisuje wynik do output_csv.
    
    Args:
        input_csv (str): Ścieżka do pliku wejściowego z danymi.
        output_csv (str): Ścieżka do pliku wyjściowego z znormalizowanymi danymi.
    """
    # Wczytaj dane
    df = pd.read_csv(input_csv)
    
    # Jeśli kolumna 'ts' istnieje, przekształć ją do datetime
    if 'ts' in df.columns:
        df['ts'] = pd.to_datetime(df['ts'])
    
    # Wybierz kolumny do skalowania (pomijamy kolumnę 'ts')
    feature_columns = [col for col in df.columns if col != "ts"]
    
    scaler = StandardScaler()
    df[feature_columns] = scaler.fit_transform(df[feature_columns])
    
    # Zapisz wynikowy DataFrame do pliku CSV
    df.to_csv(output_csv, index=False)
    print(f"Znormalizowane dane zapisane do {output_csv}")

if __name__ == "__main__":
    # Przykładowe użycie:
    input_file = "data/training_data.csv"
    output_file = "data/training_data_normalized.csv"
    normalize_data(input_file, output_file)
