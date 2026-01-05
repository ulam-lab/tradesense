# scripts\eda_analysis.py

import pandas as pd
import matplotlib.pyplot as plt

def load_data(filepath: str) -> pd.DataFrame:
    """
    Wczytuje dane z pliku CSV i konwertuje kolumnę 'ts' do typu datetime.

    Args:
        filepath (str): Ścieżka do pliku CSV z danymi.
        
    Returns:
        pd.DataFrame: Wczytany DataFrame.
    """
    df = pd.read_csv(filepath)
    if 'ts' in df.columns:
        df['ts'] = pd.to_datetime(df['ts'])
    return df

def print_statistics(df: pd.DataFrame, columns: list) -> None:
    """
    Drukuje statystyki opisowe dla podanych kolumn.
    
    Args:
        df (pd.DataFrame): DataFrame z danymi.
        columns (list): Lista kolumn, dla których mają być wyświetlone statystyki.
    """
    stats = df[columns].describe()
    print("Statystyki opisowe:")
    print(stats)

def plot_histograms(df: pd.DataFrame, columns: list) -> None:
    """
    Generuje histogramy dla podanych kolumn.
    
    Args:
        df (pd.DataFrame): DataFrame z danymi.
        columns (list): Lista kolumn, dla których mają być wygenerowane histogramy.
    """
    for col in columns:
        plt.figure(figsize=(8, 4))
        plt.hist(df[col].dropna(), bins=50, alpha=0.75, edgecolor='black')
        plt.title(f'Histogram dla {col}')
        plt.xlabel(col)
        plt.ylabel('Liczba wystąpień')
        plt.grid(True)
        plt.show()

def plot_density(df: pd.DataFrame, columns: list) -> None:
    """
    Generuje wykresy gęstości (density plots) dla podanych kolumn.
    
    Args:
        df (pd.DataFrame): DataFrame z danymi.
        columns (list): Lista kolumn, dla których mają być wygenerowane wykresy gęstości.
    """
    for col in columns:
        plt.figure(figsize=(8, 4))
        df[col].plot(kind='density', title=f'Wykres gęstości dla {col}')
        plt.xlabel(col)
        plt.grid(True)
        plt.show()

def main() -> None:
    # Ścieżka do pliku z danymi
    data_file = "data/training_data.csv"
    
    # Wczytaj dane
    df = load_data(data_file)
    
    # Lista kolumn cech do analizy (pomijamy kolumnę "ts")
    feature_columns = [col for col in df.columns if col != "ts"]
    
    # Wyświetl statystyki opisowe
    print_statistics(df, feature_columns)
    
    # Generuj i wyświetl histogramy dla cech
    plot_histograms(df, feature_columns)
    
    # Generuj i wyświetl wykresy gęstości dla cech
    plot_density(df, feature_columns)

if __name__ == "__main__":
    main()
