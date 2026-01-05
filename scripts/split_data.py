# C:\Projects\tradesense\scripts\split_data.py

import pandas as pd

def split_data(filepath: str, train_end_date: str, test_end_date: str):
    """
    Wczytuje dane, a następnie dzieli je na zbiór treningowy oraz testowy według podanych dat.
    
    Args:
        filepath (str): Ścieżka do pliku CSV z danymi.
        train_end_date (str): Data kończąca zbiór treningowy, np. '2021-06-30'.
        test_end_date (str): Data kończąca zbiór testowy, np. '2021-09-30'.
        
    Returns:
        tuple: (training_df, testing_df)
    """
    df = pd.read_csv(filepath, parse_dates=['ts'])
    training_df = df[df['ts'] <= train_end_date]
    testing_df = df[(df['ts'] > train_end_date) & (df['ts'] <= test_end_date)]
    return training_df, testing_df

if __name__ == "__main__":
    train_df, test_df = split_data("data/training_data_normalized.csv", "2021-06-30", "2021-09-30")    
    print("Rozmiar zbioru treningowego:", train_df.shape)
    print("Rozmiar zbioru testowego:", test_df.shape)
    
    train_df.to_csv("data/train_data_normalized.csv", index=False)
    test_df.to_csv("data/test_data_normalized.csv", index=False)
    print("Dane podzielone: train_data_normalized.csv i test_data_normalized.csv")
