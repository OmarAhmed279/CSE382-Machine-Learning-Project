import pandas as pd

def preprocess(dataset: pd.DataFrame):
    dataset = dataset.dropna()
    dataset = dataset.drop_duplicates(keep='first').reset_index(drop=True)
    return dataset

def cleanADR(dataset: pd.DataFrame):
    mask = (dataset['ADR'] > 0) & (dataset['ADR'] <= dataset['ADR'].quantile(0.99))
    return dataset[mask].copy()