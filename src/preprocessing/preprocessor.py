import pandas as pd

def preprocess(dataset: pd.DataFrame):
    dataset = dataset.dropna(how="all").dropna(how="all", axis=1).drop_duplicates(keep='first').reset_index(drop=True)
    return dataset

def clean_adr(dataset: pd.DataFrame):
    mask = (dataset['ADR'] > 0) & (dataset['ADR'] <= dataset['ADR'].quantile(0.99))
    return dataset[mask].copy()